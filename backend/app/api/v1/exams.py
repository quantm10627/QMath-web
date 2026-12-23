"""3-Tier Exam API (15 / 30 / 45-60 min) with Server Clock Sync, Auto-Save, Flagging & Post-Exam Analytics."""
from datetime import timedelta
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_optional_user, require_roles
from app.api.v1.practice import serialize_question_for_student
from app.core.exceptions import QMathError
from app.core.security import utc_now
from app.db.session import get_db
from app.models.curriculum import Question
from app.models.learning import ExamAnswer, ExamSession, ExamTemplate
from app.models.user import User
from app.services.exams import finalize_exam_session, start_exam_session

router = APIRouter(prefix="/exams", tags=["Exams (15/30/45-60 min)"])


class StartExamIn(BaseModel):
    template_id: int
    assignment_id: Optional[str] = None


class SaveExamAnswerIn(BaseModel):
    submitted_answer_json: Optional[Dict[str, Any]] = None
    is_flagged: Optional[bool] = None
    time_spent_sec: Optional[int] = Field(default=None, ge=0)


def _remaining_seconds(deadline) -> int:
    now = utc_now()
    if deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=now.tzinfo)
    return max(0, int((deadline - now).total_seconds()))


@router.get("/templates")
async def list_exam_templates(
    tier: Optional[str] = Query(default=None, pattern="^(15m|30m|60m)$"),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(ExamTemplate).where(ExamTemplate.is_published == True).order_by(ExamTemplate.duration_minutes, ExamTemplate.id)
    if tier:
        stmt = stmt.where(ExamTemplate.tier == tier)
    res = await db.execute(stmt)
    templates = list(res.scalars().all())

    best_scores: Dict[int, float] = {}
    attempts_count: Dict[int, int] = {}
    if user and user.role == "student":
        s_res = await db.execute(
            select(ExamSession).where(
                ExamSession.student_id == user.id,
                ExamSession.status != "in_progress",
            )
        )
        for s in s_res.scalars().all():
            attempts_count[s.template_id] = attempts_count.get(s.template_id, 0) + 1
            best_scores[s.template_id] = max(best_scores.get(s.template_id, 0.0), s.score)

    return [
        {
            "id": t.id,
            "slug": t.slug,
            "title": t.title,
            "description": t.description,
            "tier": t.tier,
            "duration_minutes": t.duration_minutes,
            "total_questions": t.total_questions,
            "basic_pct": t.basic_pct,
            "supplementary_pct": t.supplementary_pct,
            "advanced_pct": t.advanced_pct,
            "xp_reward": t.xp_reward,
            "star_reward": t.star_reward,
            "best_score": best_scores.get(t.id),
            "attempts_count": attempts_count.get(t.id, 0),
        }
        for t in templates
    ]


@router.post("/sessions/start", status_code=201)
async def api_start_exam(
    payload: StartExamIn,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    session, tpl, questions = await start_exam_session(
        db,
        student_id=user.id,
        template_id=payload.template_id,
        assignment_id=payload.assignment_id,
    )
    return {
        "session_id": session.id,
        "template": {
            "id": tpl.id,
            "title": tpl.title,
            "tier": tpl.tier,
            "duration_minutes": tpl.duration_minutes,
        },
        "status": session.status,
        "server_started_at": session.server_started_at,
        "server_deadline_at": session.server_deadline_at,
        "remaining_seconds": _remaining_seconds(session.server_deadline_at),
        "ai_tutor_locked": True,
        "questions": [
            {
                "order": idx,
                "question": serialize_question_for_student(q),
                "submitted_answer_json": None,
                "is_flagged": False,
                "time_spent_sec": 0,
            }
            for idx, q in enumerate(questions, start=1)
        ],
    }


@router.get("/sessions/{session_id}")
async def get_exam_session(
    session_id: str,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ExamSession).where(ExamSession.id == session_id, ExamSession.student_id == user.id)
    )
    session = res.scalar_one_or_none()
    if not session:
        raise QMathError("EXAM_SESSION_NOT_FOUND", "Không tìm thấy phiên kiểm tra này.", 404)

    # Auto-submit if server deadline passed
    rem = _remaining_seconds(session.server_deadline_at)
    if session.status == "in_progress" and rem <= 0:
        await finalize_exam_session(db, session, auto_submitted=True)

    tpl_res = await db.execute(select(ExamTemplate).where(ExamTemplate.id == session.template_id))
    tpl = tpl_res.scalar_one()

    ans_res = await db.execute(
        select(ExamAnswer)
        .where(ExamAnswer.exam_session_id == session.id)
        .order_by(ExamAnswer.question_order)
    )
    answers = list(ans_res.scalars().all())
    q_res = await db.execute(select(Question).where(Question.id.in_([a.question_id for a in answers] or ["none"])))
    q_map = {q.id: q for q in q_res.scalars().all()}

    return {
        "session_id": session.id,
        "template": {
            "id": tpl.id,
            "title": tpl.title,
            "tier": tpl.tier,
            "duration_minutes": tpl.duration_minutes,
        },
        "status": session.status,
        "server_now_utc": utc_now(),
        "server_started_at": session.server_started_at,
        "server_deadline_at": session.server_deadline_at,
        "remaining_seconds": _remaining_seconds(session.server_deadline_at) if session.status == "in_progress" else 0,
        "ai_tutor_locked": session.status == "in_progress",
        "questions": [
            {
                "order": a.question_order,
                "question": serialize_question_for_student(q_map[a.question_id]),
                "submitted_answer_json": a.submitted_answer_json,
                "is_flagged": a.is_flagged,
                "time_spent_sec": a.time_spent_sec,
            }
            for a in answers
            if a.question_id in q_map
        ],
    }


@router.put("/sessions/{session_id}/answers/{question_id}")
async def autosave_exam_answer(
    session_id: str,
    question_id: str,
    payload: SaveExamAnswerIn,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ExamSession).where(ExamSession.id == session_id, ExamSession.student_id == user.id)
    )
    session = res.scalar_one_or_none()
    if not session:
        raise QMathError("EXAM_SESSION_NOT_FOUND", "Không tìm thấy phiên kiểm tra.", 404)
    if session.status != "in_progress":
        raise QMathError("EXAM_ALREADY_SUBMITTED", "Bài kiểm tra này đã nộp rồi.", 400)

    # Allow 10s network grace period on server deadline
    now = utc_now()
    deadline = session.server_deadline_at
    if deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=now.tzinfo)
    if now > deadline + timedelta(seconds=10):
        await finalize_exam_session(db, session, auto_submitted=True)
        raise QMathError("EXAM_TIME_EXPIRED", "Đã hết giờ làm bài! Hệ thống đã tự động nộp bài cho con.", 400)

    ans_res = await db.execute(
        select(ExamAnswer).where(
            ExamAnswer.exam_session_id == session.id,
            ExamAnswer.question_id == question_id,
        )
    )
    ans = ans_res.scalar_one_or_none()
    if not ans:
        raise QMathError("EXAM_QUESTION_NOT_FOUND", "Câu hỏi không thuộc đề kiểm tra này.", 404)

    if payload.submitted_answer_json is not None:
        ans.submitted_answer_json = payload.submitted_answer_json
    if payload.is_flagged is not None:
        ans.is_flagged = payload.is_flagged
    if payload.time_spent_sec is not None:
        ans.time_spent_sec = payload.time_spent_sec

    await db.commit()
    return {
        "saved": True,
        "question_id": question_id,
        "is_flagged": ans.is_flagged,
        "remaining_seconds": _remaining_seconds(session.server_deadline_at),
    }


@router.post("/sessions/{session_id}/submit")
async def submit_exam_session(
    session_id: str,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ExamSession).where(ExamSession.id == session_id, ExamSession.student_id == user.id)
    )
    session = res.scalar_one_or_none()
    if not session:
        raise QMathError("EXAM_SESSION_NOT_FOUND", "Không tìm thấy phiên kiểm tra.", 404)

    analytics = await finalize_exam_session(db, session, auto_submitted=False)
    return {
        "session_id": session.id,
        "status": session.status,
        "score": session.score,
        "correct_count": session.correct_count,
        "total_questions": session.total_questions,
        "ai_tutor_unlocked_for_review": True,
        "analytics": analytics,
    }


@router.get("/sessions/{session_id}/report")
async def get_exam_report(
    session_id: str,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ExamSession).where(ExamSession.id == session_id, ExamSession.student_id == user.id)
    )
    session = res.scalar_one_or_none()
    if not session:
        raise QMathError("EXAM_SESSION_NOT_FOUND", "Không tìm thấy phiên kiểm tra.", 404)
    if session.status == "in_progress":
        raise QMathError("EXAM_STILL_IN_PROGRESS", "Con cần nộp bài kiểm tra trước khi xem đáp án và báo cáo nhé!", 403)

    tpl_res = await db.execute(select(ExamTemplate).where(ExamTemplate.id == session.template_id))
    tpl = tpl_res.scalar_one()

    ans_res = await db.execute(
        select(ExamAnswer)
        .where(ExamAnswer.exam_session_id == session.id)
        .order_by(ExamAnswer.question_order)
    )
    answers = list(ans_res.scalars().all())
    q_res = await db.execute(select(Question).where(Question.id.in_([a.question_id for a in answers] or ["none"])))
    q_map = {q.id: q for q in q_res.scalars().all()}

    review_items = []
    for a in answers:
        q = q_map.get(a.question_id)
        if not q:
            continue
        review_items.append(
            {
                "order": a.question_order,
                "question_id": q.id,
                "question_type": q.question_type,
                "difficulty_tier": q.difficulty_tier,
                "prompt_md": q.prompt_md,
                "content_json": q.content_json,
                "svg_spec_json": q.svg_spec_json,
                "submitted_answer_json": a.submitted_answer_json,
                "answer_key_json": q.answer_key_json,
                "solution_steps_json": q.solution_steps_json,
                "is_correct": bool(a.is_correct),
                "is_flagged": a.is_flagged,
                "time_spent_sec": a.time_spent_sec,
            }
        )

    return {
        "session_id": session.id,
        "template": {"id": tpl.id, "title": tpl.title, "tier": tpl.tier, "duration_minutes": tpl.duration_minutes},
        "status": session.status,
        "submitted_at": session.submitted_at,
        "score": session.score,
        "correct_count": session.correct_count,
        "total_questions": session.total_questions,
        "analytics": session.analytics_json,
        "items": review_items,
    }


@router.get("/history")
async def get_exam_history(
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(ExamSession, ExamTemplate)
        .join(ExamTemplate, ExamTemplate.id == ExamSession.template_id)
        .where(ExamSession.student_id == user.id)
        .order_by(desc(ExamSession.server_started_at))
        .limit(20)
    )
    return [
        {
            "session_id": s.id,
            "template_title": t.title,
            "tier": t.tier,
            "status": s.status,
            "score": s.score,
            "correct_count": s.correct_count,
            "total_questions": s.total_questions,
            "started_at": s.server_started_at,
            "submitted_at": s.submitted_at,
        }
        for s, t in res.all()
    ]
