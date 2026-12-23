from datetime import date, datetime
from typing import Optional
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, new_uuid, utc_now


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    role: Mapped[str] = mapped_column(String(20), nullable=False, index=True)  # student | parent | admin
    username: Mapped[Optional[str]] = mapped_column(String(50), unique=True, nullable=True, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, nullable=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    __table_args__ = (
        CheckConstraint("role IN ('student', 'parent', 'admin')", name="ck_users_role"),
    )


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    __table_args__ = (
        Index("ix_refresh_tokens_user_revoked", "user_id", "revoked_at"),
    )


class StudentProfile(Base, TimestampMixin):
    __tablename__ = "student_profiles"

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    grade_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("grades.id", ondelete="SET NULL"), nullable=True)
    preferred_textbook: Mapped[str] = mapped_column(String(16), default="KNTT", nullable=False)  # KNTT | CTST | CD
    total_xp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    weekly_xp: Mapped[int] = mapped_column(Integer, default=0, nullable=False, index=True)
    level: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    star_balance: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    longest_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_study_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)

    equipped_hat_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("shop_items.id", ondelete="SET NULL"), nullable=True)
    equipped_glasses_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("shop_items.id", ondelete="SET NULL"), nullable=True)
    equipped_outfit_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("shop_items.id", ondelete="SET NULL"), nullable=True)
    equipped_frame_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("shop_items.id", ondelete="SET NULL"), nullable=True)

    __table_args__ = (
        CheckConstraint("star_balance >= 0", name="ck_student_star_balance_non_negative"),
        CheckConstraint("preferred_textbook IN ('KNTT', 'CTST', 'CD')", name="ck_student_textbook"),
    )


class ParentStudentLink(Base):
    __tablename__ = "parent_student_links"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    parent_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    invite_code: Mapped[Optional[str]] = mapped_column(String(10), unique=True, nullable=True, index=True)
    invite_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending_invite", nullable=False)  # pending_invite | active | revoked
    linked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    __table_args__ = (
        Index("ix_parent_student_active", "parent_id", "student_id", "status"),
    )


class ParentAssignment(Base):
    __tablename__ = "parent_assignments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    parent_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    assignment_type: Mapped[str] = mapped_column(String(24), nullable=False)  # lesson | exam_template
    target_lesson_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True)
    target_exam_template_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("exam_templates.id", ondelete="SET NULL"), nullable=True)
    target_difficulty: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reward_bonus_stars: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="assigned", nullable=False)  # assigned | in_progress | completed
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    __table_args__ = (
        Index("ix_parent_assignments_student_status", "student_id", "status"),
    )
