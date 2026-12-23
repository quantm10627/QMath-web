"""3-Layer Positive Gamification Service (Zero-Friction, No Hearts)."""
from datetime import timedelta
from typing import Any, Dict, List, Optional
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import QMathError
from app.core.security import utc_now, vn_today
from app.models.gamification import (
    Badge,
    DailyQuest,
    DailyStreak,
    StarTransaction,
    UserBadge,
    XPTransaction,
)
from app.models.learning import UserLessonProgress
from app.models.user import ParentAssignment, StudentProfile


def calculate_level(total_xp: int) -> int:
    return max(1, 1 + (total_xp // 100))


async def get_or_create_student_profile(db: AsyncSession, user_id: str) -> StudentProfile:
    res = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user_id))
    prof = res.scalar_one_or_none()
    if not prof:
        prof = StudentProfile(user_id=user_id, star_balance=0)
        db.add(prof)
        await db.flush()
    return prof


async def award_xp_and_stars(
    db: AsyncSession,
    user_id: str,
    xp: int = 0,
    stars: int = 0,
    source: str = "practice",
    reference_id: Optional[str] = None,
    note: str = "",
) -> StudentProfile:
    prof = await get_or_create_student_profile(db, user_id)
    if xp > 0:
        prof.total_xp += xp
        prof.weekly_xp += xp
        prof.level = calculate_level(prof.total_xp)
        db.add(XPTransaction(user_id=user_id, amount=xp, source=source, reference_id=reference_id))
    if stars > 0:
        prof.star_balance += stars
        db.add(
            StarTransaction(
                user_id=user_id,
                amount=stars,
                balance_after=prof.star_balance,
                source=source,
                reference_id=reference_id,
                note=note or f"Thưởng Sao Vàng ({source})",
            )
        )
    await db.flush()
    return prof


async def spend_stars(
    db: AsyncSession,
    user_id: str,
    amount: int,
    source: str,
    reference_id: Optional[str] = None,
    note: str = "",
) -> StudentProfile:
    if amount <= 0:
        raise QMathError("INVALID_STAR_AMOUNT", "Số Sao cần đổi phải lớn hơn 0.", 400)
    prof = await get_or_create_student_profile(db, user_id)
    if prof.star_balance < amount:
        raise QMathError(
            "INSUFFICIENT_STARS",
            f"Con cần thêm {amount - prof.star_balance} Sao Vàng nữa để đổi món quà này nhé!",
            400,
        )
    prof.star_balance -= amount
    db.add(
        StarTransaction(
            user_id=user_id,
            amount=-amount,
            balance_after=prof.star_balance,
            source=source,
            reference_id=reference_id,
            note=note,
        )
    )
    await db.flush()
    return prof


async def refund_stars(
    db: AsyncSession,
    user_id: str,
    amount: int,
    reference_id: Optional[str] = None,
    note: str = "Hoàn lại Sao Vàng",
) -> StudentProfile:
    return await award_xp_and_stars(
        db,
        user_id=user_id,
        xp=0,
        stars=amount,
        source="reward_refund",
        reference_id=reference_id,
        note=note,
    )


async def update_daily_streak(
    db: AsyncSession,
    user_id: str,
    xp_delta: int = 0,
    questions_delta: int = 0,
    lessons_delta: int = 0,
) -> StudentProfile:
    today = vn_today()
    prof = await get_or_create_student_profile(db, user_id)

    res = await db.execute(
        select(DailyStreak).where(DailyStreak.user_id == user_id, DailyStreak.study_date == today)
    )
    streak_row = res.scalar_one_or_none()
    if not streak_row:
        streak_row = DailyStreak(
            user_id=user_id,
            study_date=today,
            xp_earned=xp_delta,
            questions_answered=questions_delta,
            lessons_completed=lessons_delta,
        )
        db.add(streak_row)
    else:
        streak_row.xp_earned += xp_delta
        streak_row.questions_answered += questions_delta
        streak_row.lessons_completed += lessons_delta

    if prof.last_study_date is None:
        prof.current_streak = 1
    elif prof.last_study_date == today:
        prof.current_streak = max(1, prof.current_streak)
    elif prof.last_study_date == today - timedelta(days=1):
        prof.current_streak += 1
    else:
        prof.current_streak = 1

    prof.last_study_date = today
    if prof.current_streak > prof.longest_streak:
        prof.longest_streak = prof.current_streak

    await db.flush()
    return prof


async def ensure_daily_quests(db: AsyncSession, user_id: str) -> List[DailyQuest]:
    today = vn_today()
    res = await db.execute(
        select(DailyQuest)
        .where(DailyQuest.user_id == user_id, DailyQuest.quest_date == today)
        .order_by(DailyQuest.id)
    )
    quests = list(res.scalars().all())
    if quests:
        return quests

    templates = [
        ("complete_lesson", "Hoàn thành 1 bài học Toán Lớp 5", 1, 20, 25),
        ("correct_streak", "Trả lời đúng 5 câu liên tiếp", 5, 25, 30),
        ("fix_mistakes", "Kiên trì sửa đúng 2 câu hoặc kiếm 40 XP", 2, 20, 25),
    ]
    created: List[DailyQuest] = []
    for q_type, title, target, r_stars, r_xp in templates:
        dq = DailyQuest(
            user_id=user_id,
            quest_date=today,
            quest_type=q_type,
            title=title,
            target_value=target,
            current_value=0,
            reward_stars=r_stars,
            reward_xp=r_xp,
            chest_claimed=False,
        )
        db.add(dq)
        created.append(dq)
    await db.flush()
    return created


async def progress_daily_quests(
    db: AsyncSession,
    user_id: str,
    quest_type: str,
    value_delta: int = 0,
    set_max_value: Optional[int] = None,
) -> List[DailyQuest]:
    quests = await ensure_daily_quests(db, user_id)
    for q in quests:
        if q.quest_type == quest_type:
            if set_max_value is not None:
                q.current_value = min(q.target_value, max(q.current_value, set_max_value))
            else:
                q.current_value = min(q.target_value, q.current_value + value_delta)
    await db.flush()
    return quests


async def check_and_award_badges(
    db: AsyncSession,
    user_id: str,
    context: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    ctx = context or {}
    prof = await get_or_create_student_profile(db, user_id)

    earned_res = await db.execute(select(UserBadge.badge_id).where(UserBadge.user_id == user_id))
    earned_ids = set(earned_res.scalars().all())

    all_badges_res = await db.execute(select(Badge))
    all_badges = list(all_badges_res.scalars().all())

    completed_lessons_res = await db.execute(
        select(func.count(UserLessonProgress.id)).where(
            UserLessonProgress.student_id == user_id,
            UserLessonProgress.stars_earned >= 1,
        )
    )
    completed_lessons = int(completed_lessons_res.scalar() or 0)

    newly_unlocked: List[Dict[str, Any]] = []
    for b in all_badges:
        if b.id in earned_ids:
            continue
        cond = b.condition_json or {}
        unlocked = False
        if "lessons_completed" in cond and completed_lessons >= int(cond["lessons_completed"]):
            unlocked = True
        elif "streak_days" in cond and prof.current_streak >= int(cond["streak_days"]):
            unlocked = True
        elif "combo" in cond and int(ctx.get("max_combo", 0)) >= int(cond["combo"]):
            unlocked = True
        elif "retry_fixed" in cond and int(ctx.get("retry_fixed", 0)) >= int(cond["retry_fixed"]):
            unlocked = True
        elif "total_stars_earned" in cond and prof.star_balance >= int(cond["total_stars_earned"]):
            unlocked = True
        elif "tutor_chats" in cond and int(ctx.get("tutor_chats", 0)) >= int(cond["tutor_chats"]):
            unlocked = True
        elif "exam_tier" in cond and ctx.get("exam_tier") == cond["exam_tier"]:
            min_score = float(cond.get("min_score", 0))
            if float(ctx.get("exam_score", 0)) >= min_score:
                unlocked = True

        if unlocked:
            db.add(UserBadge(user_id=user_id, badge_id=b.id))
            await award_xp_and_stars(
                db,
                user_id=user_id,
                xp=15,
                stars=b.reward_stars,
                source="badge",
                reference_id=b.code,
                note=f"Mở khóa huy hiệu: {b.name}",
            )
            newly_unlocked.append(
                {
                    "code": b.code,
                    "name": b.name,
                    "description": b.description,
                    "icon_key": b.icon_key,
                    "reward_stars": b.reward_stars,
                }
            )
    await db.flush()
    return newly_unlocked


async def complete_matching_parent_assignments(
    db: AsyncSession,
    student_id: str,
    lesson_id: Optional[int] = None,
    exam_template_id: Optional[int] = None,
) -> int:
    """Auto-complete active parent assignments and award bonus stars."""
    stmt = select(ParentAssignment).where(
        ParentAssignment.student_id == student_id,
        ParentAssignment.status != "completed",
    )
    if lesson_id is not None:
        stmt = stmt.where(
            ParentAssignment.assignment_type == "lesson",
            ParentAssignment.target_lesson_id == lesson_id,
        )
    elif exam_template_id is not None:
        stmt = stmt.where(
            ParentAssignment.assignment_type == "exam_template",
            ParentAssignment.target_exam_template_id == exam_template_id,
        )
    else:
        return 0

    res = await db.execute(stmt)
    bonus_total = 0
    for assignment in res.scalars().all():
        assignment.status = "completed"
        assignment.completed_at = utc_now()
        if assignment.reward_bonus_stars > 0:
            await award_xp_and_stars(
                db,
                user_id=student_id,
                xp=20,
                stars=assignment.reward_bonus_stars,
                source="parent_assignment",
                reference_id=assignment.id,
                note=f"Hoàn thành bài Ba/Mẹ giao: {assignment.title}",
            )
            bonus_total += assignment.reward_bonus_stars
    await db.flush()
    return bonus_total
