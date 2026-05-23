from fastapi import Header, HTTPException, Depends
from app.schemas import User
from app.storage import TaskStorage, storage

def get_current_user(
    x_user_id: str = Header(None, alias="X-User-Id"),
    x_user_role: str = Header("user", alias="X-User-Role")
) -> User:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Missing X-User-Id header")
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id format")
    return User(id=user_id, role=x_user_role)

def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

def get_storage() -> TaskStorage:
    return storage
