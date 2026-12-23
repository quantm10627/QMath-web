"""AI Socratic Math Tutor SSE Streaming API with Exam Lock & Daily Quota."""
from typing import Literal, Optional
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.core.config import get_settings
from app.core.exceptions import QMathError
from app.core.security import vn_today
from app.db.session import get_db
from app.models.ai_admin import AIRateLimit, ChatMessage, ChatSession
from app.models.curriculum import Question
from app.models.user import User
from app.services.exams import has_active_exam
from app.services.gamification import check_and_award_badges
from app.services.tutor import stream_socratic_response

router = APIRouter(prefix="/tutor", tags=["AI Socratic Tutor (SSE)"])
settings = get_settings()


class TutorChatIn(BaseModel):
    question_id: str
    context_type: Literal["practice", "exam_review"] = "practice"
    exam_session_id: Optional[str] = None
    session_id: Optional[str] = None
    student_wrong_answer: Optional[str] = Field(default=None, max_length=200)
    message: str = Field(default="Pipo gợi ý giúp con bài này nhé!", min_length=1, max_length=800)
    requested_tier: Optional[int] = Field(default=None, ge=1, le=3)


@router.post("/chat/stream")
async def tutor_chat_stream(
    payload: TutorChatIn,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    # CRITICAL GUARD: Lock AI Tutor while student has an active timed exam!
    active_exam = await has_active_exam(db, user.id)
    if active_exam:
        raise QMathError(
            "EXAM_LOCKED_TUTOR",
            "Gia sư Gấu Trúc Pipo đang tạm nghỉ trong giờ làm bài kiểm tra. Con nộp bài xong sẽ được mở khóa chữa chi tiết nhé!",
            403,
        )

    q_res = await db.execute(select(Question).where(Question.id == payload.question_id))
    question = q_res.scalar_one_or_none()
    if not question:
        raise QMathError("QUESTION_NOT_FOUND", "Không tìm thấy câu hỏi để gia sư hỗ trợ.", 404)

    # Award curious_owl badge on first tutor interaction
    await check_and_award_badges(db, user.id, context={"tutor_chats": 1})

    generator = stream_socratic_response(
        db=db,
        student_id=user.id,
        question=question,
        context_type=payload.context_type,
        exam_session_id=payload.exam_session_id,
        session_id=payload.session_id,
        student_message=payload.message,
        student_wrong_answer=payload.student_wrong_answer,
        requested_tier=payload.requested_tier,
    )
    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/sessions")
async def list_tutor_sessions(
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    today = vn_today()
    rl_res = await db.execute(
        select(AIRateLimit).where(AIRateLimit.user_id == user.id, AIRateLimit.usage_date == today)
    )
    rl = rl_res.scalar_one_or_none()
    used = rl.request_count if rl else 0
    limit = rl.daily_limit if rl else settings.AI_DAILY_LIMIT_DEFAULT

    s_res = await db.execute(
        select(ChatSession, Question)
        .join(Question, Question.id == ChatSession.question_id)
        .where(ChatSession.student_id == user.id)
        .order_by(desc(ChatSession.updated_at))
        .limit(20)
    )
    return {
        "quota": {"used_today": used, "daily_limit": limit, "remaining_today": max(0, limit - used)},
        "sessions": [
            {
                "id": cs.id,
                "question_id": cs.question_id,
                "question_preview": q.prompt_md[:120],
                "context_type": cs.context_type,
                "current_socratic_tier": cs.current_socratic_tier,
                "created_at": cs.created_at,
                "updated_at": cs.updated_at,
            }
            for cs, q in s_res.all()
        ],
    }


@router.get("/sessions/{session_id}")
async def get_tutor_session_messages(
    session_id: str,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    cs_res = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id, ChatSession.student_id == user.id)
    )
    cs = cs_res.scalar_one_or_none()
    if not cs:
        raise QMathError("CHAT_SESSION_NOT_FOUND", "Không tìm thấy phiên hội thoại này.", 404)

    m_res = await db.execute(
        select(ChatMessage).where(ChatMessage.session_id == cs.id).order_by(ChatMessage.created_at)
    )
    return {
        "session_id": cs.id,
        "question_id": cs.question_id,
        "current_socratic_tier": cs.current_socratic_tier,
        "messages": [
            {
                "id": m.id,
                "sender": m.sender,
                "content": m.content,
                "socratic_tier": m.socratic_tier,
                "provider": m.provider,
                "sympy_verified": m.sympy_verified,
                "created_at": m.created_at,
            }
            for m in m_res.scalars().all()
        ],
    }
