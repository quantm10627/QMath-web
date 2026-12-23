from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.exceptions import QMathError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_invite_code,
    hash_password,
    hash_token,
    utc_now,
    verify_password,
)
from app.db.session import get_db
from app.models.curriculum import Grade
from app.models.gamification import ShopItem
from app.models.user import ParentStudentLink, RefreshToken, StudentProfile, User
from app.schemas.auth import (
    ForgotPasswordIn,
    InviteCodeOut,
    LoginIn,
    ParentRegisterIn,
    PreferencesUpdateIn,
    RefreshIn,
    StudentProfileOut,
    StudentRegisterIn,
    TokenResponseOut,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


async def build_user_out(db: AsyncSession, user: User) -> UserOut:
    profile_out: Optional[StudentProfileOut] = None
    if user.role == "student":
        res = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))
        prof = res.scalar_one_or_none()
        if prof:
            item_ids = [
                x
                for x in [
                    prof.equipped_hat_id,
                    prof.equipped_glasses_id,
                    prof.equipped_outfit_id,
                    prof.equipped_frame_id,
                ]
                if x is not None
            ]
            item_map = {}
            if item_ids:
                ires = await db.execute(select(ShopItem).where(ShopItem.id.in_(item_ids)))
                for it in ires.scalars().all():
                    item_map[it.id] = it.svg_asset_key
            profile_out = StudentProfileOut(
                grade_id=prof.grade_id,
                preferred_textbook=prof.preferred_textbook,
                total_xp=prof.total_xp,
                weekly_xp=prof.weekly_xp,
                level=prof.level,
                star_balance=prof.star_balance,
                current_streak=prof.current_streak,
                longest_streak=prof.longest_streak,
                equipped_hat_key=item_map.get(prof.equipped_hat_id),
                equipped_glasses_key=item_map.get(prof.equipped_glasses_id),
                equipped_outfit_key=item_map.get(prof.equipped_outfit_id),
                equipped_frame_key=item_map.get(prof.equipped_frame_id),
            )
    return UserOut(
        id=user.id,
        role=user.role,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        avatar_url=user.avatar_url,
        is_active=user.is_active,
        student_profile=profile_out,
    )


async def issue_tokens(db: AsyncSession, user: User) -> TokenResponseOut:
    access_token = create_access_token(user.id, user.role)
    raw_refresh, token_hash, expires_at = create_refresh_token()
    db.add(RefreshToken(user_id=user.id, token_hash=token_hash, expires_at=expires_at))
    await db.commit()
    user_out = await build_user_out(db, user)
    return TokenResponseOut(
        access_token=access_token,
        refresh_token=raw_refresh,
        user=user_out,
    )


async def get_default_grade_5_id(db: AsyncSession) -> Optional[int]:
    res = await db.execute(select(Grade.id).where(Grade.code == "grade-5"))
    return res.scalar_one_or_none()


@router.post("/register/parent", response_model=TokenResponseOut, status_code=201)
async def register_parent(payload: ParentRegisterIn, db: AsyncSession = Depends(get_db)):
    email_norm = payload.email.strip().lower()
    existing = await db.execute(select(User).where(func.lower(User.email) == email_norm))
    if existing.scalar_one_or_none():
        raise QMathError("EMAIL_ALREADY_EXISTS", "Email này đã được đăng ký. Vui lòng đăng nhập!", 409)

    user = User(
        role="parent",
        email=email_norm,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
    )
    db.add(user)
    await db.flush()
    return await issue_tokens(db, user)


@router.post("/register/student", response_model=TokenResponseOut, status_code=201)
async def register_student(payload: StudentRegisterIn, db: AsyncSession = Depends(get_db)):
    username_norm = payload.username.strip().lower()
    existing = await db.execute(select(User).where(func.lower(User.username) == username_norm))
    if existing.scalar_one_or_none():
        raise QMathError("USERNAME_ALREADY_EXISTS", "Tên đăng nhập này đã có bạn dùng rồi, chọn tên khác nhé!", 409)

    user = User(
        role="student",
        username=username_norm,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
    )
    db.add(user)
    await db.flush()

    grade_id = await get_default_grade_5_id(db)
    profile = StudentProfile(
        user_id=user.id,
        grade_id=grade_id,
        preferred_textbook=payload.preferred_textbook,
        star_balance=30,  # Welcome gift stars to encourage kids
    )
    db.add(profile)
    await db.flush()
    return await issue_tokens(db, user)


@router.post("/login", response_model=TokenResponseOut)
async def login(payload: LoginIn, db: AsyncSession = Depends(get_db)):
    ident = payload.identifier.strip().lower()
    if "@" in ident:
        res = await db.execute(select(User).where(func.lower(User.email) == ident))
    else:
        res = await db.execute(select(User).where(func.lower(User.username) == ident))

    user = res.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise QMathError(
            "AUTH_INVALID_CREDENTIALS",
            "Tên đăng nhập/email hoặc mật khẩu chưa đúng. Thử kiểm tra lại nhé!",
            401,
        )
    if not user.is_active:
        raise QMathError("AUTH_USER_INACTIVE", "Tài khoản này đang bị tạm khóa.", 403)

    return await issue_tokens(db, user)


@router.post("/refresh", response_model=TokenResponseOut)
async def refresh_tokens(payload: RefreshIn, db: AsyncSession = Depends(get_db)):
    token_h = hash_token(payload.refresh_token)
    res = await db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_h))
    record = res.scalar_one_or_none()
    now = utc_now()
    if not record or record.revoked_at is not None:
        raise QMathError("AUTH_INVALID_REFRESH", "Refresh token không hợp lệ hoặc đã đăng xuất.", 401)

    exp = record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=now.tzinfo)
    if exp < now:
        raise QMathError("AUTH_REFRESH_EXPIRED", "Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.", 401)

    ures = await db.execute(select(User).where(User.id == record.user_id))
    user = ures.scalar_one_or_none()
    if not user or not user.is_active:
        raise QMathError("AUTH_USER_INACTIVE", "Tài khoản không khả dụng.", 401)

    record.revoked_at = now
    await db.flush()
    return await issue_tokens(db, user)


@router.post("/logout")
async def logout(payload: RefreshIn, db: AsyncSession = Depends(get_db)):
    token_h = hash_token(payload.refresh_token)
    res = await db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_h))
    record = res.scalar_one_or_none()
    if record and record.revoked_at is None:
        record.revoked_at = utc_now()
        await db.commit()
    return {"message": "Đăng xuất thành công!"}


@router.get("/me", response_model=UserOut)
async def get_me(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await build_user_out(db, user)


@router.patch("/me/preferences", response_model=UserOut)
async def update_preferences(
    payload: PreferencesUpdateIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if user.role == "student" and payload.preferred_textbook is not None:
        res = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))
        prof = res.scalar_one_or_none()
        if prof:
            prof.preferred_textbook = payload.preferred_textbook
    await db.commit()
    return await build_user_out(db, user)


@router.post("/student/invite-code", response_model=InviteCodeOut)
async def create_student_invite_code(
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    # Expire old pending codes from this student
    old_res = await db.execute(
        select(ParentStudentLink).where(
            ParentStudentLink.student_id == user.id,
            ParentStudentLink.status == "pending_invite",
        )
    )
    for old in old_res.scalars().all():
        old.status = "revoked"

    code = generate_invite_code()
    expires_at = utc_now() + timedelta(hours=24)
    link = ParentStudentLink(
        student_id=user.id,
        invite_code=code,
        invite_expires_at=expires_at,
        status="pending_invite",
    )
    db.add(link)
    await db.commit()
    return InviteCodeOut(invite_code=code, expires_at=expires_at)


@router.post("/forgot-password")
async def forgot_password(payload: ForgotPasswordIn):
    # Safe response that does not reveal whether an email exists
    return {
        "message": "Nếu email tồn tại trong hệ thống, hướng dẫn đặt lại mật khẩu đã được gửi đi (ở môi trường local hãy liên hệ Admin hoặc tạo tài khoản mới).",
        "email": payload.email,
    }
