"""Parent Portal API with Strict IDOR Ownership Prevention, Child Linking, Analytics, AI Logs, Assignments & Real-World Rewards."""
from datetime import datetime
from typing import Literal, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles, verify_parent_owns_student
from app.core.exceptions import QMathError
from app.core.security import hash_password, utc_now
from app.db.session import get_db
from app.models.ai_admin import ChatMessage, ChatSession
from app.models.curriculum import Grade, Lesson, Question, Topic
from app.models.gamification import (
    DailyStreak,
    ParentReward,
    RewardRedemption,
)
from app.models.learning import ExamSession, ExamTemplate, QuestionAttempt, UserLessonProgress
from app.models.user import ParentAssignment, ParentStudentLink, StudentProfile, User
from app.services.gamification import refund_stars

router = APIRouter(prefix="/parent", tags=["Parent Portal"])


class CreateChildIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    username: str = Field(min_length=3, max_length=40, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=4, max_length=100)
    preferred_textbook: Literal["KNTT", "CTST", "CD"] = "KNTT"


class LinkChildByCodeIn(BaseModel):
    invite_code: str = Field(min_length=6, max_length=10)


class CreateAssignmentIn(BaseModel):
    student_id: str
    assignment_type: Literal["lesson", "exam_template"]
    target_lesson_id: Optional[int] = None
    target_exam_template_id: Optional[int] = None
    target_difficulty: Optional[Literal["basic", "supplementary", "advanced"]] = "basic"
    title: str = Field(min_length=3, max_length=200)
    note: Optional[str] = Field(default=None, max_length=500)
    reward_bonus_stars: int = Field(default=20, ge=0, le=500)
    due_at: Optional[datetime] = None


class CreateParentRewardIn(BaseModel):
    student_id: Optional[str] = None
    title: str = Field(min_length=2, max_length=150)
    description: Optional[str] = Field(default=None, max_length=300)
    icon: str = Field(default="gift", max_length=32)
    star_cost: int = Field(ge=10, le=10000)


class UpdateParentRewardIn(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=150)
    description: Optional[str] = Field(default=None, max_length=300)
    icon: Optional[str] = Field(default=None, max_length=32)
    star_cost: Optional[int] = Field(default=None, ge=10, le=10000)
    is_active: Optional[bool] = None


class ResolveRedemptionIn(BaseModel):
    decision: Literal["approve", "reject"]
    parent_note: Optional[str] = Field(default=None, max_length=255)


@router.get("/children")
async def list_linked_children(
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ParentStudentLink, User, StudentProfile)
        .join(User, User.id == ParentStudentLink.student_id)
        .outerjoin(StudentProfile, StudentProfile.user_id == User.id)
        .where(ParentStudentLink.parent_id == parent.id, ParentStudentLink.status == "active")
    )
    children = []
    for link, child, prof in res.all():
        pending_red = await db.execute(
            select(func.count(RewardRedemption.id)).where(
                RewardRedemption.parent_id == parent.id,
                RewardRedemption.student_id == child.id,
                RewardRedemption.status == "pending",
            )
        )
        children.append(
            {
                "student_id": child.id,
                "username": child.username,
                "full_name": child.full_name,
                "linked_at": link.linked_at,
                "preferred_textbook": prof.preferred_textbook if prof else "KNTT",
                "total_xp": prof.total_xp if prof else 0,
                "level": prof.level if prof else 1,
                "star_balance": prof.star_balance if prof else 0,
                "current_streak": prof.current_streak if prof else 0,
                "pending_redemptions": int(pending_red.scalar() or 0),
            }
        )
    return children


@router.post("/children/create", status_code=201)
async def create_child_account(
    payload: CreateChildIn,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    uname = payload.username.strip().lower()
    exists = await db.execute(select(User).where(func.lower(User.username) == uname))
    if exists.scalar_one_or_none():
        raise QMathError("USERNAME_ALREADY_EXISTS", "Tên đăng nhập này đã có học sinh sử dụng.", 409)

    grade_res = await db.execute(select(Grade.id).where(Grade.code == "grade-5"))
    grade_id = grade_res.scalar_one_or_none()

    child = User(
        role="student",
        username=uname,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
    )
    db.add(child)
    await db.flush()

    db.add(
        StudentProfile(
            user_id=child.id,
            grade_id=grade_id,
            preferred_textbook=payload.preferred_textbook,
            star_balance=30,
        )
    )
    db.add(
        ParentStudentLink(
            parent_id=parent.id,
            student_id=child.id,
            status="active",
            linked_at=utc_now(),
        )
    )
    await db.commit()
    return {
        "student_id": child.id,
        "username": child.username,
        "full_name": child.full_name,
        "message": f"Đã tạo và liên kết tài khoản '{child.username}' cho bé {child.full_name}!",
    }


@router.post("/children/link")
async def link_child_by_invite_code(
    payload: LinkChildByCodeIn,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    code = payload.invite_code.strip().upper()
    res = await db.execute(
        select(ParentStudentLink).where(
            ParentStudentLink.invite_code == code,
            ParentStudentLink.status == "pending_invite",
        )
    )
    link = res.scalar_one_or_none()
    now = utc_now()
    if not link:
        raise QMathError("INVITE_CODE_INVALID", "Mã mời không tồn tại hoặc đã được sử dụng.", 400)

    exp = link.invite_expires_at
    if exp and exp.tzinfo is None:
        exp = exp.replace(tzinfo=now.tzinfo)
    if exp and exp < now:
        link.status = "revoked"
        await db.commit()
        raise QMathError("INVITE_CODE_EXPIRED", "Mã mời đã hết hạn (24 giờ). Hãy bảo bé tạo mã mời mới nhé!", 400)

    # Check if already linked
    dup = await db.execute(
        select(ParentStudentLink).where(
            ParentStudentLink.parent_id == parent.id,
            ParentStudentLink.student_id == link.student_id,
            ParentStudentLink.status == "active",
        )
    )
    if dup.scalar_one_or_none():
        raise QMathError("ALREADY_LINKED", "Tài khoản bé này đã được liên kết với bạn rồi.", 409)

    link.parent_id = parent.id
    link.status = "active"
    link.linked_at = now
    link.invite_code = None  # Single-use invite code
    await db.commit()

    child_res = await db.execute(select(User).where(User.id == link.student_id))
    child = child_res.scalar_one()
    return {"student_id": child.id, "full_name": child.full_name, "message": f"Liên kết thành công với bé {child.full_name}!"}


@router.get("/children/{student_id}/dashboard")
async def get_child_dashboard(
    student_id: str,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    # Strict IDOR guard
    await verify_parent_owns_student(db, parent.id, student_id)

    child_res = await db.execute(select(User).where(User.id == student_id))
    child = child_res.scalar_one()
    prof_res = await db.execute(select(StudentProfile).where(StudentProfile.user_id == student_id))
    prof = prof_res.scalar_one_or_none()

    # Completed lessons count
    total_lessons_res = await db.execute(select(func.count(Lesson.id)).where(Lesson.is_published == True))
    total_lessons = int(total_lessons_res.scalar() or 0)
    done_lessons_res = await db.execute(
        select(func.count(UserLessonProgress.id)).where(
            UserLessonProgress.student_id == student_id,
            UserLessonProgress.stars_earned >= 1,
        )
    )
    completed_lessons = int(done_lessons_res.scalar() or 0)

    # Topic mastery (strengths / weaknesses) from QuestionAttempt
    topics_res = await db.execute(select(Topic).where(Topic.is_published == True).order_by(Topic.order_index))
    topics = list(topics_res.scalars().all())
    att_res = await db.execute(select(QuestionAttempt).where(QuestionAttempt.student_id == student_id))
    att_by_topic = {}
    for a in att_res.scalars().all():
        rec = att_by_topic.setdefault(a.topic_id, {"correct": 0, "total": 0})
        rec["total"] += 1
        if a.is_correct:
            rec["correct"] += 1

    topic_mastery = []
    for t in topics:
        rec = att_by_topic.get(t.id, {"correct": 0, "total": 0})
        acc = round((rec["correct"] / rec["total"]) * 100.0, 1) if rec["total"] > 0 else None
        level_label = (
            "Chưa luyện"
            if acc is None
            else ("Mạnh" if acc >= 85 else ("Khá" if acc >= 70 else "Cần ôn thêm"))
        )
        topic_mastery.append(
            {
                "topic_id": t.id,
                "code": t.code,
                "title": t.title,
                "color_hex": t.color_hex,
                "attempts": rec["total"],
                "accuracy_pct": acc,
                "status_label": level_label,
            }
        )

    # Recent 14 days activity
    streak_res = await db.execute(
        select(DailyStreak)
        .where(DailyStreak.user_id == student_id)
        .order_by(desc(DailyStreak.study_date))
        .limit(14)
    )
    recent_activity = [
        {
            "date": str(s.study_date),
            "xp_earned": s.xp_earned,
            "questions_answered": s.questions_answered,
            "lessons_completed": s.lessons_completed,
        }
        for s in reversed(list(streak_res.scalars().all()))
    ]

    # Recent exams
    exam_res = await db.execute(
        select(ExamSession, ExamTemplate)
        .join(ExamTemplate, ExamTemplate.id == ExamSession.template_id)
        .where(ExamSession.student_id == student_id, ExamSession.status != "in_progress")
        .order_by(desc(ExamSession.submitted_at))
        .limit(8)
    )
    recent_exams = [
        {
            "session_id": es.id,
            "title": et.title,
            "tier": et.tier,
            "score": es.score,
            "correct_count": es.correct_count,
            "total_questions": es.total_questions,
            "submitted_at": es.submitted_at,
            "weak_topics": (es.analytics_json or {}).get("weak_topics", []),
        }
        for es, et in exam_res.all()
    ]
    avg_exam_score = round(sum(e["score"] for e in recent_exams) / len(recent_exams), 2) if recent_exams else None

    return {
        "student": {
            "id": child.id,
            "username": child.username,
            "full_name": child.full_name,
            "preferred_textbook": prof.preferred_textbook if prof else "KNTT",
            "total_xp": prof.total_xp if prof else 0,
            "level": prof.level if prof else 1,
            "star_balance": prof.star_balance if prof else 0,
            "current_streak": prof.current_streak if prof else 0,
            "longest_streak": prof.longest_streak if prof else 0,
        },
        "kpi": {
            "completed_lessons": completed_lessons,
            "total_lessons": total_lessons,
            "avg_exam_score": avg_exam_score,
            "total_exams_taken": len(recent_exams),
        },
        "topic_mastery": topic_mastery,
        "recent_activity": recent_activity,
        "recent_exams": recent_exams,
    }


@router.get("/children/{student_id}/ai-logs")
async def get_child_ai_logs(
    student_id: str,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    await verify_parent_owns_student(db, parent.id, student_id)

    cs_res = await db.execute(
        select(ChatSession, Question)
        .join(Question, Question.id == ChatSession.question_id)
        .where(ChatSession.student_id == student_id)
        .order_by(desc(ChatSession.updated_at))
        .limit(20)
    )
    sessions = cs_res.all()
    out = []
    for cs, q in sessions:
        m_res = await db.execute(
            select(ChatMessage).where(ChatMessage.session_id == cs.id).order_by(ChatMessage.created_at)
        )
        msgs = list(m_res.scalars().all())
        out.append(
            {
                "session_id": cs.id,
                "context_type": cs.context_type,
                "question_prompt": q.prompt_md,
                "current_socratic_tier": cs.current_socratic_tier,
                "has_off_topic_flag": any(m.flagged_off_topic for m in msgs),
                "updated_at": cs.updated_at,
                "messages": [
                    {
                        "id": m.id,
                        "sender": m.sender,
                        "content": m.content,
                        "socratic_tier": m.socratic_tier,
                        "student_wrong_answer": m.student_wrong_answer_snapshot,
                        "provider": m.provider,
                        "flagged_off_topic": m.flagged_off_topic,
                        "created_at": m.created_at,
                    }
                    for m in msgs
                ],
            }
        )
    return out


@router.get("/assignments")
async def list_parent_assignments(
    student_id: Optional[str] = Query(default=None),
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(ParentAssignment, User).join(User, User.id == ParentAssignment.student_id).where(
        ParentAssignment.parent_id == parent.id
    )
    if student_id:
        await verify_parent_owns_student(db, parent.id, student_id)
        stmt = stmt.where(ParentAssignment.student_id == student_id)
    stmt = stmt.order_by(desc(ParentAssignment.created_at))
    res = await db.execute(stmt)
    return [
        {
            "id": a.id,
            "student_id": a.student_id,
            "student_name": u.full_name,
            "assignment_type": a.assignment_type,
            "target_lesson_id": a.target_lesson_id,
            "target_exam_template_id": a.target_exam_template_id,
            "target_difficulty": a.target_difficulty,
            "title": a.title,
            "note": a.note,
            "reward_bonus_stars": a.reward_bonus_stars,
            "due_at": a.due_at,
            "status": a.status,
            "completed_at": a.completed_at,
            "created_at": a.created_at,
        }
        for a, u in res.all()
    ]


@router.post("/assignments", status_code=201)
async def create_parent_assignment(
    payload: CreateAssignmentIn,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    await verify_parent_owns_student(db, parent.id, payload.student_id)
    if payload.assignment_type == "lesson" and not payload.target_lesson_id:
        raise QMathError("MISSING_LESSON_ID", "Vui lòng chọn bài học cần giao.", 400)
    if payload.assignment_type == "exam_template" and not payload.target_exam_template_id:
        raise QMathError("MISSING_EXAM_ID", "Vui lòng chọn đề kiểm tra cần giao.", 400)

    a = ParentAssignment(
        parent_id=parent.id,
        student_id=payload.student_id,
        assignment_type=payload.assignment_type,
        target_lesson_id=payload.target_lesson_id,
        target_exam_template_id=payload.target_exam_template_id,
        target_difficulty=payload.target_difficulty,
        title=payload.title.strip(),
        note=payload.note,
        reward_bonus_stars=payload.reward_bonus_stars,
        due_at=payload.due_at,
        status="assigned",
    )
    db.add(a)
    await db.commit()
    return {"id": a.id, "message": "Đã giao bài thành công! Bé sẽ thấy huy hiệu 'Ba/Mẹ giao' ngay trên bản đồ."}


@router.delete("/assignments/{assignment_id}")
async def delete_parent_assignment(
    assignment_id: str,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ParentAssignment).where(ParentAssignment.id == assignment_id, ParentAssignment.parent_id == parent.id)
    )
    a = res.scalar_one_or_none()
    if not a:
        raise QMathError("ASSIGNMENT_NOT_FOUND", "Không tìm thấy bài đã giao.", 404)
    await db.delete(a)
    await db.commit()
    return {"deleted": True}


@router.get("/rewards")
async def list_parent_rewards(
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ParentReward).where(ParentReward.parent_id == parent.id).order_by(ParentReward.star_cost)
    )
    return [
        {
            "id": r.id,
            "student_id": r.student_id,
            "title": r.title,
            "description": r.description,
            "icon": r.icon,
            "star_cost": r.star_cost,
            "is_active": r.is_active,
        }
        for r in res.scalars().all()
    ]


@router.post("/rewards", status_code=201)
async def create_parent_reward(
    payload: CreateParentRewardIn,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    if payload.student_id:
        await verify_parent_owns_student(db, parent.id, payload.student_id)
    reward = ParentReward(
        parent_id=parent.id,
        student_id=payload.student_id,
        title=payload.title.strip(),
        description=payload.description,
        icon=payload.icon,
        star_cost=payload.star_cost,
        is_active=True,
    )
    db.add(reward)
    await db.commit()
    return {"id": reward.id, "title": reward.title, "star_cost": reward.star_cost}


@router.patch("/rewards/{reward_id}")
async def update_parent_reward(
    reward_id: str,
    payload: UpdateParentRewardIn,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ParentReward).where(ParentReward.id == reward_id, ParentReward.parent_id == parent.id)
    )
    reward = res.scalar_one_or_none()
    if not reward:
        raise QMathError("REWARD_NOT_FOUND", "Không tìm thấy phần quà này.", 404)
    for field in ("title", "description", "icon", "star_cost", "is_active"):
        val = getattr(payload, field)
        if val is not None:
            setattr(reward, field, val)
    await db.commit()
    return {"id": reward.id, "updated": True}


@router.delete("/rewards/{reward_id}")
async def delete_parent_reward(
    reward_id: str,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ParentReward).where(ParentReward.id == reward_id, ParentReward.parent_id == parent.id)
    )
    reward = res.scalar_one_or_none()
    if not reward:
        raise QMathError("REWARD_NOT_FOUND", "Không tìm thấy phần quà này.", 404)
    await db.delete(reward)
    await db.commit()
    return {"deleted": True}


@router.get("/redemptions")
async def list_reward_redemptions(
    status: Optional[str] = Query(default=None, pattern="^(pending|approved|rejected)$"),
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(RewardRedemption, User)
        .join(User, User.id == RewardRedemption.student_id)
        .where(RewardRedemption.parent_id == parent.id)
    )
    if status:
        stmt = stmt.where(RewardRedemption.status == status)
    stmt = stmt.order_by(desc(RewardRedemption.requested_at))
    res = await db.execute(stmt)
    return [
        {
            "id": r.id,
            "student_id": r.student_id,
            "student_name": u.full_name,
            "reward_title": r.reward_title_snapshot,
            "stars_spent": r.stars_spent,
            "status": r.status,
            "student_note": r.student_note,
            "parent_note": r.parent_note,
            "requested_at": r.requested_at,
            "resolved_at": r.resolved_at,
        }
        for r, u in res.all()
    ]


@router.post("/redemptions/{redemption_id}/resolve")
async def resolve_reward_redemption(
    redemption_id: str,
    payload: ResolveRedemptionIn,
    parent: User = Depends(require_roles("parent")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(RewardRedemption).where(
            RewardRedemption.id == redemption_id,
            RewardRedemption.parent_id == parent.id,
        )
    )
    redemption = res.scalar_one_or_none()
    if not redemption:
        raise QMathError("REDEMPTION_NOT_FOUND", "Không tìm thấy yêu cầu đổi quà này.", 404)

    await verify_parent_owns_student(db, parent.id, redemption.student_id)
    if redemption.status != "pending":
        raise QMathError("REDEMPTION_ALREADY_RESOLVED", "Yêu cầu đổi quà này đã được xử lý rồi.", 400)

    redemption.resolved_at = utc_now()
    redemption.parent_note = payload.parent_note

    if payload.decision == "approve":
        redemption.status = "approved"
        msg = f"Đã xác nhận trao quà '{redemption.reward_title_snapshot}' cho bé!"
    else:
        redemption.status = "rejected"
        # Atomic star refund!
        await refund_stars(
            db,
            user_id=redemption.student_id,
            amount=redemption.stars_spent,
            reference_id=redemption.id,
            note=f"Hoàn Sao từ yêu cầu đổi quà: {redemption.reward_title_snapshot}",
        )
        msg = f"Đã từ chối yêu cầu và hoàn lại {redemption.stars_spent} Sao Vàng cho bé."

    await db.commit()
    return {"id": redemption.id, "status": redemption.status, "message": msg}
