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

from fastapi import Depends, HTTPException, Header


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
USERS_FILE = DATA_DIR / "users.json"
_lock = Lock()

TOKEN_TTL_SECONDS = 7 * 24 * 3600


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
        "region": user.get("region"),
        "bio": user.get("bio"),
        "preferred_ui_language": user.get("preferred_ui_language", "en"),
        "created_at": user.get("created_at"),
    }


def register_user(
    username: str,
    password: str,
    display_name: str,
    region: Optional[str] = None,
    bio: Optional[str] = None,
    preferred_ui_language: str = "en",
) -> dict:
    clean_username = username.strip().lower()
    if len(clean_username) < 3:
        raise ValueError("Username must be at least 3 characters.")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")
    if not display_name.strip():
        raise ValueError("Display name is required.")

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
            "preferred_ui_language": preferred_ui_language or "en",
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
        if preferred_ui_language in {"en", "ta", "hi"}:
            user["preferred_ui_language"] = preferred_ui_language
        users[user_id] = user
        USERS_FILE.write_text(
            json.dumps(users, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )
    return _public_user_dict(user)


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
