"""Zero-Friction Interactive Practice API (No Hearts, Wrong Questions Queue to End)."""
import random
from typing import Any, Dict, List, Literal, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.exceptions import QMathError
from app.core.security import utc_now
from app.db.session import get_db
from app.math_engine.verifier import grade_question
from app.models.curriculum import Lesson, Question, QuestionReport, Topic
from app.models.learning import PracticeSession, QuestionAttempt, UserLessonProgress
from app.models.user import User
from app.services.gamification import (
    award_xp_and_stars,
    check_and_award_badges,
    complete_matching_parent_assignments,
    progress_daily_quests,
    update_daily_streak,
)

router = APIRouter(prefix="/practice", tags=["Practice (Zero-Friction)"])


class StartPracticeIn(BaseModel):
    lesson_id: int
    difficulty_tier: Literal["basic", "supplementary", "advanced"] = "basic"


class SubmitPracticeAnswerIn(BaseModel):
    question_id: str
    submitted_answer_json: Dict[str, Any]
    time_spent_ms: int = Field(default=0, ge=0)


class ReportQuestionIn(BaseModel):
    reason: str = Field(min_length=3, max_length=80)
    description: str = Field(default="", max_length=600)


def serialize_question_for_student(q: Question) -> Dict[str, Any]:
    """CRITICAL SECURITY: NEVER include answer_key_json or solution_steps_json before answering."""
    return {
        "id": q.id,
        "lesson_id": q.lesson_id,
        "topic_id": q.topic_id,
        "question_type": q.question_type,
        "difficulty_tier": q.difficulty_tier,
        "source_type": q.source_type,
        "prompt_md": q.prompt_md,
        "content_json": q.content_json,
        "svg_spec_json": q.svg_spec_json,
    }


@router.post("/sessions/start")
async def start_practice_session(
    payload: StartPracticeIn,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    l_res = await db.execute(select(Lesson).where(Lesson.id == payload.lesson_id, Lesson.is_published == True))
    lesson = l_res.scalar_one_or_none()
    if not lesson:
        raise QMathError("LESSON_NOT_FOUND", "Không tìm thấy bài học này.", 404)

    # Pick questions: lesson + tier -> lesson any tier -> topic + tier -> topic any tier
    candidates: List[Question] = []
    seen = set()

    queries = [
        select(Question).where(
            Question.lesson_id == lesson.id,
            Question.difficulty_tier == payload.difficulty_tier,
            Question.status == "published",
        ),
        select(Question).where(
            Question.lesson_id == lesson.id,
            Question.status == "published",
        ),
        select(Question).where(
            Question.topic_id == lesson.topic_id,
            Question.difficulty_tier == payload.difficulty_tier,
            Question.status == "published",
        ),
        select(Question).where(
            Question.topic_id == lesson.topic_id,
            Question.status == "published",
        ),
    ]
    for stmt in queries:
        if len(candidates) >= 24:
            break
        res = await db.execute(stmt)
        rows = list(res.scalars().all())
        random.shuffle(rows)
        for r in rows:
            if r.id not in seen:
                candidates.append(r)
                seen.add(r.id)
                if len(candidates) >= 24:
                    break

    # Prioritize SGK interactive format variety (cap mcq <= 1 & fill_blank <= 1 whenever rich formats exist)
    if len(candidates) > 6:
        rich_types = {"inline_blank", "compare_sign", "table_fill", "word_bank", "matching", "ordering", "true_false"}
        picked: List[Question] = []
        used_types: Dict[str, int] = {}
        # Pass 1: take 1 of each distinct rich SGK interactive format (preferring same lesson first)
        candidates_ordered = sorted(
            candidates,
            key=lambda q: (0 if q.lesson_id == lesson.id else 1, 0 if q.question_type in rich_types else 1),
        )
        for q in candidates_ordered:
            if q.question_type in rich_types and used_types.get(q.question_type, 0) == 0:
                picked.append(q)
                used_types[q.question_type] = 1
                if len(picked) >= 6:
                    break
        # Pass 2: allow up to 2 of any rich type, and max 1 mcq / 1 fill_blank
        picked_ids = {q.id for q in picked}
        for q in candidates_ordered:
            if len(picked) >= 6:
                break
            if q.id in picked_ids:
                continue
            cap = 2 if q.question_type in rich_types else 1
            if used_types.get(q.question_type, 0) < cap:
                picked.append(q)
                picked_ids.add(q.id)
                used_types[q.question_type] = used_types.get(q.question_type, 0) + 1
        # Pass 3: fallback fill if pool is very small
        for q in candidates_ordered:
            if len(picked) >= 6:
                break
            if q.id not in picked_ids:
                picked.append(q)
                picked_ids.add(q.id)
        random.shuffle(picked)
        candidates = picked
    else:
        candidates = candidates[:6]

    if not candidates:
        raise QMathError("NO_QUESTIONS", "Chưa có câu hỏi cho bài học này.", 404)

    queue_ids = [q.id for q in candidates]
    session = PracticeSession(
        student_id=user.id,
        lesson_id=lesson.id,
        difficulty_tier=payload.difficulty_tier,
        question_queue_json=queue_ids,
        failed_once_ids_json=[],
        current_index=0,
        initial_total=len(queue_ids),
        status="in_progress",
    )
    db.add(session)
    await db.commit()

    t_res = await db.execute(select(Topic).where(Topic.id == lesson.topic_id))
    topic = t_res.scalar_one()

    return {
        "session_id": session.id,
        "lesson": {"id": lesson.id, "title": lesson.title, "topic_title": topic.title, "color_hex": topic.color_hex},
        "difficulty_tier": session.difficulty_tier,
        "current_index": 0,
        "queue_length": len(queue_ids),
        "initial_total": session.initial_total,
        "current_combo": 0,
        "status": session.status,
        "current_question": serialize_question_for_student(candidates[0]),
    }


@router.get("/sessions/{session_id}")
async def get_practice_session(
    session_id: str,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(PracticeSession).where(PracticeSession.id == session_id, PracticeSession.student_id == user.id)
    )
    session = res.scalar_one_or_none()
    if not session:
        raise QMathError("SESSION_NOT_FOUND", "Không tìm thấy phiên học này.", 404)

    l_res = await db.execute(select(Lesson).where(Lesson.id == session.lesson_id))
    lesson = l_res.scalar_one()
    t_res = await db.execute(select(Topic).where(Topic.id == lesson.topic_id))
    topic = t_res.scalar_one()

    current_q = None
    if session.status == "in_progress" and session.current_index < len(session.question_queue_json):
        qid = session.question_queue_json[session.current_index]
        q_res = await db.execute(select(Question).where(Question.id == qid))
        q = q_res.scalar_one_or_none()
        if q:
            current_q = serialize_question_for_student(q)

    return {
        "session_id": session.id,
        "lesson": {"id": lesson.id, "title": lesson.title, "topic_title": topic.title, "color_hex": topic.color_hex},
        "difficulty_tier": session.difficulty_tier,
        "current_index": session.current_index,
        "queue_length": len(session.question_queue_json),
        "initial_total": session.initial_total,
        "current_combo": session.current_combo,
        "max_combo": session.max_combo,
        "status": session.status,
        "is_retry_round": session.current_index >= session.initial_total,
        "current_question": current_q,
    }


@router.post("/sessions/{session_id}/answer")
async def submit_practice_answer(
    session_id: str,
    payload: SubmitPracticeAnswerIn,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(PracticeSession).where(PracticeSession.id == session_id, PracticeSession.student_id == user.id)
    )
    session = res.scalar_one_or_none()
    if not session:
        raise QMathError("SESSION_NOT_FOUND", "Không tìm thấy phiên học này.", 404)
    if session.status != "in_progress":
        raise QMathError("SESSION_COMPLETED", "Phiên học này đã hoàn thành rồi!", 400)

    queue = list(session.question_queue_json)
    if session.current_index >= len(queue):
        raise QMathError("SESSION_QUEUE_EMPTY", "Đã hết câu hỏi, hãy bấm Hoàn thành bài học!", 400)

    expected_qid = queue[session.current_index]
    if payload.question_id != expected_qid:
        raise QMathError("QUESTION_MISMATCH", "Câu hỏi gửi lên không khớp câu hiện tại.", 400)

    q_res = await db.execute(select(Question).where(Question.id == expected_qid))
    q = q_res.scalar_one()

    is_retry = expected_qid in set(session.failed_once_ids_json)
    is_correct = grade_question(q.question_type, payload.submitted_answer_json, q.answer_key_json)

    db.add(
        QuestionAttempt(
            student_id=user.id,
            question_id=q.id,
            topic_id=q.topic_id,
            practice_session_id=session.id,
            submitted_answer_json=payload.submitted_answer_json,
            is_correct=is_correct,
            is_retry=is_retry,
            time_spent_ms=payload.time_spent_ms,
        )
    )

    failed_ids = list(session.failed_once_ids_json)
    if is_correct:
        session.current_combo += 1
        session.max_combo = max(session.max_combo, session.current_combo)
        if is_retry:
            session.retry_fixed_count += 1
            await progress_daily_quests(db, user.id, "fix_mistakes", value_delta=1)
        else:
            session.correct_first_try_count += 1
        await progress_daily_quests(db, user.id, "correct_streak", set_max_value=session.current_combo)
        feedback_msg = (
            "Tuyệt vời! Con đã chinh phục lại câu vừa sai thật bản lĩnh!"
            if is_retry
            else (
                f"Đỉnh quá! Combo {session.current_combo} câu đúng liên tiếp!"
                if session.current_combo >= 3
                else "Chính xác rồi! Gấu Trúc Pipo tặng con một tràng pháo tay!"
            )
        )
    else:
        # Zero-Friction: NEVER deduct hearts! Append to end of queue so child can master it.
        session.current_combo = 0
        if expected_qid not in failed_ids:
            failed_ids.append(expected_qid)
            session.failed_once_ids_json = failed_ids
        # Re-queue at the end (limit max 2 retries per question so child never gets stuck forever)
        if queue.count(expected_qid) < 3:
            queue.append(expected_qid)
            session.question_queue_json = queue
        feedback_msg = (
            "Chưa chính xác ở lần thử này — con có thể hỏi **Gia sư Pipo** để được gợi mở từng bước, "
            "rồi làm lại câu này ở cuối bài nhé!"
        )

    session.current_index += 1
    has_next = session.current_index < len(session.question_queue_json)
    next_q = None
    if has_next:
        next_res = await db.execute(select(Question).where(Question.id == session.question_queue_json[session.current_index]))
        nq = next_res.scalar_one_or_none()
        if nq:
            next_q = serialize_question_for_student(nq)

    await db.commit()

    return {
        "is_correct": is_correct,
        "is_retry": is_retry,
        "feedback_message": feedback_msg,
        "current_combo": session.current_combo,
        "max_combo": session.max_combo,
        "current_index": session.current_index,
        "queue_length": len(session.question_queue_json),
        "initial_total": session.initial_total,
        "ready_to_complete": not has_next,
        "solution_steps": q.solution_steps_json if is_correct else [],
        "hint_l1": q.cached_hint_l1 if not is_correct else None,
        "next_question": next_q,
    }


@router.post("/sessions/{session_id}/complete")
async def complete_practice_session(
    session_id: str,
    user: User = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(PracticeSession).where(PracticeSession.id == session_id, PracticeSession.student_id == user.id)
    )
    session = res.scalar_one_or_none()
    if not session:
        raise QMathError("SESSION_NOT_FOUND", "Không tìm thấy phiên học này.", 404)

    if session.status == "completed":
        return {
            "session_id": session.id,
            "already_completed": True,
            "xp_awarded": session.xp_awarded,
            "stars_awarded": session.stars_awarded,
            "max_combo": session.max_combo,
            "new_badges": [],
        }

    l_res = await db.execute(select(Lesson).where(Lesson.id == session.lesson_id))
    lesson = l_res.scalar_one()

    total_init = max(1, session.initial_total)
    accuracy = round((session.correct_first_try_count / total_init) * 100.0, 1)

    combo_bonus_xp = min(20, session.max_combo * 3)
    tier_mult = {"basic": 1.0, "supplementary": 1.25, "advanced": 1.5}.get(session.difficulty_tier, 1.0)
    xp_awarded = round((lesson.xp_reward + combo_bonus_xp) * tier_mult)
    stars_awarded = round(lesson.star_reward * tier_mult) + (5 if session.retry_fixed_count > 0 else 0)

    session.status = "completed"
    session.completed_at = utc_now()
    session.xp_awarded = xp_awarded
    session.stars_awarded = stars_awarded

    # Update lesson progress
    prog_res = await db.execute(
        select(UserLessonProgress).where(
            UserLessonProgress.student_id == user.id,
            UserLessonProgress.lesson_id == lesson.id,
        )
    )
    prog = prog_res.scalar_one_or_none()
    if not prog:
        prog = UserLessonProgress(student_id=user.id, lesson_id=lesson.id)
        db.add(prog)

    if session.difficulty_tier == "basic":
        prog.basic_completed = True
    elif session.difficulty_tier == "supplementary":
        prog.supplementary_completed = True
    elif session.difficulty_tier == "advanced":
        prog.advanced_completed = True

    prog.stars_earned = int(prog.basic_completed) + int(prog.supplementary_completed) + int(prog.advanced_completed)
    prog.best_accuracy = max(prog.best_accuracy or 0.0, accuracy)
    prog.attempts_count = (prog.attempts_count or 0) + 1
    prog.last_practiced_at = utc_now()

    prof = await award_xp_and_stars(
        db,
        user_id=user.id,
        xp=xp_awarded,
        stars=stars_awarded,
        source="lesson_complete",
        reference_id=session.id,
        note=f"Hoàn thành bài {lesson.title} ({session.difficulty_tier})",
    )
    await update_daily_streak(db, user.id, xp_delta=xp_awarded, questions_delta=len(session.question_queue_json), lessons_delta=1)
    await progress_daily_quests(db, user.id, "complete_lesson", value_delta=1)
    if xp_awarded >= 40:
        await progress_daily_quests(db, user.id, "fix_mistakes", value_delta=1)

    new_badges = await check_and_award_badges(
        db,
        user.id,
        context={"max_combo": session.max_combo, "retry_fixed": session.retry_fixed_count},
    )
    bonus_parent_stars = await complete_matching_parent_assignments(db, user.id, lesson_id=lesson.id)

    await db.commit()
    return {
        "session_id": session.id,
        "accuracy_pct": accuracy,
        "correct_first_try": session.correct_first_try_count,
        "retry_fixed_count": session.retry_fixed_count,
        "max_combo": session.max_combo,
        "xp_awarded": xp_awarded,
        "stars_awarded": stars_awarded,
        "parent_assignment_bonus_stars": bonus_parent_stars,
        "new_total_xp": prof.total_xp,
        "new_level": prof.level,
        "new_star_balance": prof.star_balance,
        "current_streak": prof.current_streak,
        "new_badges": new_badges,
    }


@router.post("/questions/{question_id}/report", status_code=201)
async def report_question(
    question_id: str,
    payload: ReportQuestionIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q_res = await db.execute(select(Question).where(Question.id == question_id))
    if not q_res.scalar_one_or_none():
        raise QMathError("QUESTION_NOT_FOUND", "Không tìm thấy câu hỏi.", 404)

    rep = QuestionReport(
        question_id=question_id,
        reporter_id=user.id,
        reason=payload.reason,
        description=payload.description,
    )
    db.add(rep)
    await db.commit()
    return {"id": rep.id, "message": "Cảm ơn con đã báo lỗi! Thầy cô Admin sẽ kiểm tra ngay nhé."}
