from fastapi import APIRouter, Depends
from app.dependencies import get_current_user
from app.schemas import User

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=User)
def get_me(user: User = Depends(get_current_user)):
    return user
