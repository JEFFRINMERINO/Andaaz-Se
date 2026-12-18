from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.database.dynamodb import get_all_recipes
from app.services.auth_service import (
    authenticate_user,
    get_user_by_id,
    register_user,
    require_user,
    update_user_profile,
)

router = APIRouter(tags=["Auth & Contributors"])


class RegisterRequest(BaseModel):
    username: str
    password: str
    display_name: str
    region: Optional[str] = None
    bio: Optional[str] = None
    preferred_ui_language: Literal["en", "ta", "hi"] = "en"


class LoginRequest(BaseModel):
    username: str
    password: str


class ProfileUpdateRequest(BaseModel):
    display_name: Optional[str] = None
    region: Optional[str] = None
    bio: Optional[str] = None
    preferred_ui_language: Optional[Literal["en", "ta", "hi"]] = None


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
