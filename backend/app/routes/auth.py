from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.database.dynamodb import get_all_recipes
from app.services.auth_service import (
    authenticate_user,
    get_google_oauth_config,
    get_user_by_id,
    register_user,
    require_user,
    update_user_profile,
    verify_and_login_google_token,
)

router = APIRouter(tags=["Auth & Contributors"])

UiLang = Literal["en", "ta", "hi", "te", "ml", "kn", "bn"]
RecipeLang = Literal[
    "original",
    "en-IN",
    "ta-IN",
    "hi-IN",
    "te-IN",
    "ml-IN",
    "kn-IN",
    "bn-IN",
]


class RegisterRequest(BaseModel):
    username: str
    password: str
    display_name: str
    region: Optional[str] = None
    bio: Optional[str] = None
    preferred_ui_language: UiLang = "en"
    preferred_recipe_language: RecipeLang = "original"
    onboarding_completed: bool = False


class LoginRequest(BaseModel):
    username: str
    password: str


class GoogleAuthRequest(BaseModel):
    id_token: str
    preferred_ui_language: UiLang = "en"
    preferred_recipe_language: RecipeLang = "original"


class ProfileUpdateRequest(BaseModel):
    display_name: Optional[str] = None
    region: Optional[str] = None
    bio: Optional[str] = None
    preferred_ui_language: Optional[UiLang] = None
    preferred_recipe_language: Optional[RecipeLang] = None
    onboarding_completed: Optional[bool] = None


@router.get("/api/auth/google/config")
def google_oauth_config():
    return get_google_oauth_config()


@router.post("/api/auth/google")
def google_login(request: GoogleAuthRequest):
    try:
        return verify_and_login_google_token(
            id_token=request.id_token,
            preferred_ui_language=request.preferred_ui_language,
            preferred_recipe_language=request.preferred_recipe_language,
        )
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=401, detail=str(error)) from error


@router.post("/api/auth/register")
def register(request: RegisterRequest):
    try:
        return register_user(
            username=request.username,
            password=request.password,
            display_name=request.display_name,
            region=request.region,
            bio=request.bio,
            preferred_ui_language=request.preferred_ui_language,
            preferred_recipe_language=request.preferred_recipe_language,
            onboarding_completed=request.onboarding_completed,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.post("/api/auth/login")
def login(request: LoginRequest):
    result = authenticate_user(request.username, request.password)
    if not result:
        raise HTTPException(status_code=401, detail="Invalid username or password.")
    return result


@router.get("/api/auth/me")
def get_my_profile(current_user: dict = Depends(require_user)):
    all_recipes = get_all_recipes()
    my_recipes = [
        r for r in all_recipes if r.get("contributor_id") == current_user["user_id"]
    ]
    return {
        "user": current_user,
        "stats": {
            "total_contributions": len(my_recipes),
            "public_contributions": sum(
                1 for r in my_recipes if r.get("visibility", "public") == "public"
            ),
            "private_contributions": sum(
                1 for r in my_recipes if r.get("visibility") == "private"
            ),
            "shared_contributions": sum(
                1 for r in my_recipes if r.get("visibility") == "shared"
            ),
        },
        "contributions": my_recipes,
    }


@router.put("/api/auth/me")
def update_my_profile(
    request: ProfileUpdateRequest,
    current_user: dict = Depends(require_user),
):
    updated = update_user_profile(
        user_id=current_user["user_id"],
        display_name=request.display_name,
        region=request.region,
        bio=request.bio,
        preferred_ui_language=request.preferred_ui_language,
        preferred_recipe_language=request.preferred_recipe_language,
        onboarding_completed=request.onboarding_completed,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Contributor profile not found.")
    return {"user": updated}


@router.get("/api/contributors/{user_id}")
def get_contributor_profile(user_id: str):
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Contributor not found.")

    public_recipes = [
        r
        for r in get_all_recipes()
        if r.get("contributor_id") == user_id
        and r.get("visibility", "public") == "public"
    ]
    return {
        "contributor": user,
        "public_contributions_count": len(public_recipes),
        "recipes": public_recipes,
    }
