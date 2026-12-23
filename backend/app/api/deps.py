from typing import Callable, Optional
from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import QMathError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import ParentStudentLink, User

bearer_scheme = HTTPBearer(auto_error=False)


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    if not credentials or not credentials.credentials:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise QMathError("AUTH_TOKEN_EXPIRED", "Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.", 401)
    except Exception:
        raise QMathError("AUTH_INVALID_TOKEN", "Token đăng nhập không hợp lệ.", 401)

    user_id = payload.get("sub")
    if not user_id:
        raise QMathError("AUTH_INVALID_TOKEN", "Token thiếu thông tin tài khoản.", 401)

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise QMathError("AUTH_USER_INACTIVE", "Tài khoản không tồn tại hoặc đã bị tạm khóa.", 401)
    return user


async def get_current_user(user: Optional[User] = Depends(get_optional_user)) -> User:
    if not user:
        raise QMathError("AUTH_REQUIRED", "Vui lòng đăng nhập để sử dụng tính năng này.", 401)
    return user


def require_roles(*allowed_roles: str) -> Callable:
    async def _guard(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise QMathError(
                "FORBIDDEN_ROLE",
                "Tài khoản của bạn không có quyền truy cập khu vực này.",
                403,
            )
        return user

    return _guard


async def verify_parent_owns_student(
    db: AsyncSession,
    parent_id: str,
    student_id: str,
) -> ParentStudentLink:
    """IDOR prevention guard: verifies active link between parent and student."""
    result = await db.execute(
        select(ParentStudentLink).where(
            ParentStudentLink.parent_id == parent_id,
            ParentStudentLink.student_id == student_id,
            ParentStudentLink.status == "active",
        )
    )
    link = result.scalar_one_or_none()
    if not link:
        raise QMathError(
            "FORBIDDEN_NOT_LINKED_CHILD",
            "Bạn chỉ có thể xem hoặc thao tác với các tài khoản con đã liên kết.",
            403,
        )
    return link
