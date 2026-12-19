import base64
from datetime import datetime, timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
from threading import Lock
from typing import Optional
from uuid import uuid4

import jwt
from jwt import PyJWKClient
from fastapi import Depends, HTTPException, Header


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
USERS_FILE = DATA_DIR / "users.json"
_lock = Lock()

TOKEN_TTL_SECONDS = 7 * 24 * 3600
GOOGLE_CERTS_URL = "https://www.googleapis.com/oauth2/v3/certs"
VALID_UI_LANGUAGES = {"en", "ta", "hi", "te", "ml", "kn", "bn"}
VALID_RECIPE_LANGUAGES = {
    "original",
    "en-IN",
    "ta-IN",
    "hi-IN",
    "te-IN",
    "ml-IN",
    "kn-IN",
    "bn-IN",
}
_jwk_client: Optional[PyJWKClient] = None


def _get_google_client_id() -> str:
    return os.getenv("GOOGLE_CLIENT_ID", "").strip()


def _get_jwk_client() -> PyJWKClient:
    global _jwk_client
    if _jwk_client is None:
        _jwk_client = PyJWKClient(GOOGLE_CERTS_URL, cache_keys=True)
    return _jwk_client


def get_google_oauth_config() -> dict:
    client_id = _get_google_client_id()
    return {
        "configured": bool(client_id),
        "client_id": client_id or None,
    }


def _get_auth_secret() -> bytes:
    secret = os.getenv(
        "ANDAAZ_AUTH_SECRET",
        "andaazse-local-dev-secret-change-in-production",
    )
    return secret.encode("utf-8")


def _ensure_users_file():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text("{}", encoding="utf-8")


def _hash_password(password: str, salt: Optional[str] = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_hex.encode("utf-8"),
        120_000,
    )
    return f"{salt_hex}${dk.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, expected_hex = stored_hash.split("$", 1)
    except ValueError:
        return False
    actual = _hash_password(password, salt=salt_hex)
    return hmac.compare_digest(actual, stored_hash)


def create_access_token(user_id: str, username: str) -> str:
    exp = int(datetime.now(timezone.utc).timestamp()) + TOKEN_TTL_SECONDS
    payload = {"sub": user_id, "username": username, "exp": exp}
    payload_b64 = base64.urlsafe_b64encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    ).decode("ascii")
    sig = hmac.new(
        _get_auth_secret(),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    return f"{payload_b64}.{sig}"


def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload_b64, sig = token.split(".", 1)
    except ValueError:
        return None
    expected_sig = hmac.new(
        _get_auth_secret(),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(sig, expected_sig):
        return None
    try:
        padded = payload_b64 + "=" * (-len(payload_b64) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
    except Exception:
        return None
    if int(payload.get("exp", 0)) < int(datetime.now(timezone.utc).timestamp()):
        return None
    return payload


def _public_user_dict(user: dict) -> dict:
    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "display_name": user["display_name"],
        "email": user.get("email"),
        "region": user.get("region"),
        "bio": user.get("bio"),
        "avatar_url": user.get("avatar_url"),
        "auth_provider": user.get("auth_provider", "local"),
        "preferred_ui_language": user.get("preferred_ui_language", "en"),
        "preferred_recipe_language": user.get("preferred_recipe_language", "original"),
        "onboarding_completed": bool(user.get("onboarding_completed", False)),
        "created_at": user.get("created_at"),
    }


def register_user(
    username: str,
    password: str,
    display_name: str,
    region: Optional[str] = None,
    bio: Optional[str] = None,
    preferred_ui_language: str = "en",
    preferred_recipe_language: str = "original",
    onboarding_completed: bool = False,
) -> dict:
    clean_username = username.strip().lower()
    if len(clean_username) < 3:
        raise ValueError("Username must be at least 3 characters.")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")
    if not display_name.strip():
        raise ValueError("Display name is required.")

    ui_lang = preferred_ui_language if preferred_ui_language in VALID_UI_LANGUAGES else "en"
    rec_lang = (
        preferred_recipe_language
        if preferred_recipe_language in VALID_RECIPE_LANGUAGES
        else "original"
    )

    _ensure_users_file()
    with _lock:
        users = json.loads(USERS_FILE.read_text(encoding="utf-8"))
        if any(u["username"] == clean_username for u in users.values()):
            raise ValueError("Username is already registered.")

        user_id = f"user_{uuid4().hex[:10]}"
        user_record = {
            "user_id": user_id,
            "username": clean_username,
            "display_name": display_name.strip(),
            "password_hash": _hash_password(password),
            "region": region.strip() if region else None,
            "bio": bio.strip() if bio else None,
            "auth_provider": "local",
            "preferred_ui_language": ui_lang,
            "preferred_recipe_language": rec_lang,
            "onboarding_completed": bool(onboarding_completed),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        users[user_id] = user_record
        USERS_FILE.write_text(
            json.dumps(users, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )

    token = create_access_token(user_id, clean_username)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _public_user_dict(user_record),
    }


def authenticate_user(username: str, password: str) -> Optional[dict]:
    clean_username = username.strip().lower()
    _ensure_users_file()
    with _lock:
        users = json.loads(USERS_FILE.read_text(encoding="utf-8"))

    matched = next(
        (u for u in users.values() if u["username"] == clean_username),
        None,
    )
    if not matched or not _verify_password(password, matched["password_hash"]):
        return None

    token = create_access_token(matched["user_id"], matched["username"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _public_user_dict(matched),
    }


def get_user_by_id(user_id: str) -> Optional[dict]:
    _ensure_users_file()
    with _lock:
        users = json.loads(USERS_FILE.read_text(encoding="utf-8"))
    user = users.get(user_id)
    return _public_user_dict(user) if user else None


def update_user_profile(
    user_id: str,
    display_name: Optional[str] = None,
    region: Optional[str] = None,
    bio: Optional[str] = None,
    preferred_ui_language: Optional[str] = None,
    preferred_recipe_language: Optional[str] = None,
    onboarding_completed: Optional[bool] = None,
) -> Optional[dict]:
    _ensure_users_file()
    with _lock:
        users = json.loads(USERS_FILE.read_text(encoding="utf-8"))
        user = users.get(user_id)
        if not user:
            return None
        if display_name is not None and display_name.strip():
            user["display_name"] = display_name.strip()
        if region is not None:
            user["region"] = region.strip() or None
        if bio is not None:
            user["bio"] = bio.strip() or None
        if preferred_ui_language in VALID_UI_LANGUAGES:
            user["preferred_ui_language"] = preferred_ui_language
        if preferred_recipe_language in VALID_RECIPE_LANGUAGES:
            user["preferred_recipe_language"] = preferred_recipe_language
        if onboarding_completed is not None:
            user["onboarding_completed"] = bool(onboarding_completed)
        users[user_id] = user
        USERS_FILE.write_text(
            json.dumps(users, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )
    return _public_user_dict(user)


def verify_and_login_google_token(
    id_token: str,
    preferred_ui_language: str = "en",
    preferred_recipe_language: str = "original",
) -> dict:
    """Verify Google OAuth ID token cryptographically via Google JWKS and sign in user."""
    client_id = _get_google_client_id()
    if not client_id:
        raise RuntimeError(
            "Google OAuth is not configured on this backend. Set GOOGLE_CLIENT_ID in backend environment."
        )
    if not id_token or not id_token.strip():
        raise ValueError("Google ID token is required.")

    try:
        signing_key = _get_jwk_client().get_signing_key_from_jwt(id_token.strip())
        claims = jwt.decode(
            id_token.strip(),
            signing_key.key,
            algorithms=["RS256"],
            audience=client_id,
            issuer=["https://accounts.google.com", "accounts.google.com"],
        )
    except Exception as exc:
        raise ValueError(f"Google ID token verification failed: {exc}") from exc

    if not claims.get("email_verified"):
        raise ValueError("Google account email is not verified.")

    sub = str(claims.get("sub") or "").strip()
    email = str(claims.get("email") or "").strip().lower()
    if not sub or not email:
        raise ValueError("Google token did not contain required identity claims.")

    display_name = str(claims.get("name") or email.split("@")[0]).strip()
    picture = claims.get("picture")
    ui_lang = preferred_ui_language if preferred_ui_language in VALID_UI_LANGUAGES else "en"
    rec_lang = (
        preferred_recipe_language
        if preferred_recipe_language in VALID_RECIPE_LANGUAGES
        else "original"
    )

    _ensure_users_file()
    with _lock:
        users = json.loads(USERS_FILE.read_text(encoding="utf-8"))
        matched = next(
            (
                u
                for u in users.values()
                if u.get("google_sub") == sub or u.get("email", "").lower() == email
            ),
            None,
        )
        if matched:
            matched["google_sub"] = sub
            matched["email"] = email
            if picture and not matched.get("avatar_url"):
                matched["avatar_url"] = picture
            users[matched["user_id"]] = matched
            user_record = matched
        else:
            base_username = email.split("@")[0]
            candidate = base_username
            while any(u["username"] == candidate for u in users.values()):
                candidate = f"{base_username}_{uuid4().hex[:4]}"
            user_id = f"user_{uuid4().hex[:10]}"
            user_record = {
                "user_id": user_id,
                "username": candidate,
                "email": email,
                "display_name": display_name,
                "password_hash": None,
                "google_sub": sub,
                "auth_provider": "google",
                "avatar_url": picture,
                "region": None,
                "bio": None,
                "preferred_ui_language": ui_lang,
                "preferred_recipe_language": rec_lang,
                "onboarding_completed": False,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            users[user_id] = user_record

        USERS_FILE.write_text(
            json.dumps(users, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )

    token = create_access_token(user_record["user_id"], user_record["username"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": _public_user_dict(user_record),
    }


def get_optional_user(authorization: Optional[str] = Header(None)) -> Optional[dict]:
    if not authorization:
        return None
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid authorization header.")
    payload = decode_access_token(parts[1].strip())
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")
    user = get_user_by_id(payload["sub"])
    if not user:
        raise HTTPException(status_code=401, detail="User account no longer exists.")
    return user


def require_user(user: Optional[dict] = Depends(get_optional_user)) -> dict:
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    return user


def can_view_recipe(recipe: dict, current_user: Optional[dict]) -> bool:
    """Enforce public, private, and shared family recipe visibility."""
    visibility = recipe.get("visibility", "public")
    if visibility == "public":
        return True
    if not current_user:
        return False
    if recipe.get("contributor_id") == current_user["user_id"]:
        return True
    if visibility == "shared":
        shared = {
            str(entry).strip().lower()
            for entry in (recipe.get("shared_with") or [])
            if str(entry).strip()
        }
        return (
            current_user.get("username", "").strip().lower() in shared
            or str(current_user.get("user_id", "")).strip().lower() in shared
        )
    return False


def can_modify_recipe(existing: dict, current_user: Optional[dict]) -> bool:
    """Enforce owner permissions and protect unowned curated recipes."""
    owner_id = existing.get("contributor_id")
    if owner_id is None:
        return existing.get("provenance") != "curated_collection"
    if not current_user:
        return False
    return owner_id == current_user["user_id"]
