"""3-Tier Exam Engine (15 / 30 / 45-60 min) with Server Clock Sync, Auto-Save & Post-Exam Analytics."""
import random
from datetime import timedelta
from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import QMathError
from app.core.security import utc_now
from app.math_engine.verifier import grade_question
from app.models.curriculum import Question, Topic
from app.models.learning import ExamAnswer, ExamSession, ExamTemplate, QuestionAttempt
from app.services.gamification import (
    award_xp_and_stars,
    check_and_award_badges,
    complete_matching_parent_assignments,
    progress_daily_quests,
    update_daily_streak,
)


async def has_active_exam(db: AsyncSession, student_id: str) -> Optional[ExamSession]:
    """Check if student currently has an open exam session (used to lock AI Chatbot)."""
    res = await db.execute(
        select(ExamSession).where(
            ExamSession.student_id == student_id,
            ExamSession.status == "in_progress",
        )
    )
    now = utc_now()
    for sess in res.scalars().all():
        deadline = sess.server_deadline_at
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=now.tzinfo)
        if deadline > now:
            return sess
    return None


async def start_exam_session(
    db: AsyncSession,
    student_id: str,
    template_id: int,
    assignment_id: Optional[str] = None,
) -> tuple[ExamSession, ExamTemplate, List[Question]]:
    tpl_res = await db.execute(
        select(ExamTemplate).where(ExamTemplate.id == template_id, ExamTemplate.is_published == True)
    )
    tpl = tpl_res.scalar_one_or_none()
    if not tpl:
        raise QMathError("EXAM_TEMPLATE_NOT_FOUND", "Không tìm thấy mẫu đề kiểm tra này.", 404)

    # Fetch published candidate questions matching template topics
    stmt = select(Question).where(Question.status == "published")
    if tpl.topic_ids_json:
        stmt = stmt.where(Question.topic_id.in_(tpl.topic_ids_json))
    q_res = await db.execute(stmt)
    pool = list(q_res.scalars().all())

    # If topic pool has fewer questions than needed, broaden to all published Grade 5 questions
    if len(pool) < tpl.total_questions:
        all_res = await db.execute(select(Question).where(Question.status == "published"))
        extra = [q for q in all_res.scalars().all() if q.id not in {p.id for p in pool}]
        pool.extend(extra)

    if not pool:
        raise QMathError("NO_QUESTIONS_AVAILABLE", "Ngân hàng câu hỏi chưa có đề sẵn sàng.", 400)

    by_diff = {"basic": [], "supplementary": [], "advanced": []}
    rich_types = {"inline_blank", "compare_sign", "table_fill", "word_bank", "matching", "ordering", "true_false"}
    for q in pool:
        by_diff.setdefault(q.difficulty_tier, []).append(q)
    for lst in by_diff.values():
        random.shuffle(lst)
        # Prioritize rich SGK interactive formats while keeping a natural mix
        lst.sort(key=lambda q: 0 if q.question_type in rich_types else 1)

    target_total = min(tpl.total_questions, len(pool))
    n_basic = round(target_total * tpl.basic_pct / 100)
    n_supp = round(target_total * tpl.supplementary_pct / 100)
    n_adv = max(0, target_total - n_basic - n_supp)

    selected: List[Question] = []
    used_ids = set()
    type_counts: Dict[str, int] = {}

    for tier_name, count in [("basic", n_basic), ("supplementary", n_supp), ("advanced", n_adv)]:
        tier_picked = 0
        # Pass 1: maximize format variety within each difficulty tier
        for q in by_diff[tier_name]:
            if tier_picked >= count:
                break
            if q.id in used_ids:
                continue
            max_same = max(2, target_total // 4)
            if type_counts.get(q.question_type, 0) < max_same:
                selected.append(q)
                used_ids.add(q.id)
                type_counts[q.question_type] = type_counts.get(q.question_type, 0) + 1
                tier_picked += 1
        # Pass 2: top up tier if strict variety cap left slots open
        for q in by_diff[tier_name]:
            if tier_picked >= count:
                break
            if q.id not in used_ids:
                selected.append(q)
                used_ids.add(q.id)
                type_counts[q.question_type] = type_counts.get(q.question_type, 0) + 1
                tier_picked += 1

    # Top up if any difficulty tier had fewer questions
    if len(selected) < target_total:
        remaining = [q for q in pool if q.id not in used_ids]
        random.shuffle(remaining)
        selected.extend(remaining[: target_total - len(selected)])

    # Sort gently from basic -> supplementary -> advanced to build exam confidence
    diff_order = {"basic": 0, "supplementary": 1, "advanced": 2}
    selected.sort(key=lambda q: diff_order.get(q.difficulty_tier, 1))

    now = utc_now()
    deadline = now + timedelta(minutes=tpl.duration_minutes)

    session = ExamSession(
        student_id=student_id,
        template_id=tpl.id,
        assignment_id=assignment_id,
        status="in_progress",
        server_started_at=now,
        server_deadline_at=deadline,
        total_questions=len(selected),
    )
    db.add(session)
    await db.flush()

    for idx, q in enumerate(selected, start=1):
        db.add(
            ExamAnswer(
                exam_session_id=session.id,
                question_id=q.id,
                question_order=idx,
            )
        )
    await db.commit()
    return session, tpl, selected


async def finalize_exam_session(
    db: AsyncSession,
    session: ExamSession,
    auto_submitted: bool = False,
) -> Dict[str, Any]:
    if session.status != "in_progress":
        return session.analytics_json

    tpl_res = await db.execute(select(ExamTemplate).where(ExamTemplate.id == session.template_id))
    tpl = tpl_res.scalar_one()

    ans_res = await db.execute(
        select(ExamAnswer)
        .where(ExamAnswer.exam_session_id == session.id)
        .order_by(ExamAnswer.question_order)
    )
    answers = list(ans_res.scalars().all())

    q_ids = [a.question_id for a in answers]
    q_res = await db.execute(select(Question).where(Question.id.in_(q_ids)))
    q_map = {q.id: q for q in q_res.scalars().all()}

    t_res = await db.execute(select(Topic))
    topic_map = {t.id: t for t in t_res.scalars().all()}

    correct_count = 0
    topic_stats: Dict[int, Dict[str, Any]] = {}
    total_time_sec = 0
    question_times: List[Dict[str, Any]] = []
    late_wrong_count = 0
    total_q = len(answers) or 1

    for a in answers:
        q = q_map[a.question_id]
        is_ok = False
        if a.submitted_answer_json:
            is_ok = grade_question(q.question_type, a.submitted_answer_json, q.answer_key_json)
        a.is_correct = is_ok
        if is_ok:
            correct_count += 1
        elif a.question_order > total_q * 0.7:
            late_wrong_count += 1

        total_time_sec += a.time_spent_sec
        question_times.append({"order": a.question_order, "time_spent_sec": a.time_spent_sec, "is_correct": is_ok})

        ts = topic_stats.setdefault(
            q.topic_id,
            {
                "topic_id": q.topic_id,
                "topic_title": topic_map[q.topic_id].title if q.topic_id in topic_map else f"Chương {q.topic_id}",
                "correct": 0,
                "total": 0,
            },
        )
        ts["total"] += 1
        if is_ok:
            ts["correct"] += 1

        # Record in QuestionAttempt for Parent Dashboard strength/weakness analytics
        db.add(
            QuestionAttempt(
                student_id=session.student_id,
                question_id=q.id,
                topic_id=q.topic_id,
                submitted_answer_json=a.submitted_answer_json or {},
                is_correct=is_ok,
                is_retry=False,
                time_spent_ms=a.time_spent_sec * 1000,
            )
        )

    score = round((correct_count / total_q) * 10.0, 2)
    accuracy_pct = round((correct_count / total_q) * 100.0, 1)
    avg_sec = round(total_time_sec / total_q, 1) if total_time_sec > 0 else 0.0

    topic_breakdown = []
    weak_topics = []
    strong_topics = []
    for ts in topic_stats.values():
        pct = round((ts["correct"] / ts["total"]) * 100.0, 1)
        ts["accuracy_pct"] = pct
        topic_breakdown.append(ts)
        if pct < 70.0:
            weak_topics.append(ts["topic_title"])
        elif pct >= 85.0:
            strong_topics.append(ts["topic_title"])

    habits: List[str] = []
    slowest = sorted(question_times, key=lambda x: x["time_spent_sec"], reverse=True)[:2]
    if slowest and slowest[0]["time_spent_sec"] > max(90, avg_sec * 2):
        habits.append(
            f"Con dừng hơi lâu ở Câu {slowest[0]['order']} ({slowest[0]['time_spent_sec']} giây). "
            "Lần sau hãy gắn cờ 'Xem lại sau' để làm câu dễ trước nhé!"
        )
    if late_wrong_count >= 2:
        habits.append("Các câu cuối đề con có vẻ làm hơi vội. Thử phân bổ đều thời gian ở nửa sau bài thi nhé!")
    if accuracy_pct >= 85:
        habits.append("Phong độ xuất sắc! Con phân bổ thời gian và giữ sự bình tĩnh rất tốt.")
    if not habits:
        habits.append("Con đã hoàn thành bài kiểm tra rất nghiêm túc! Hãy cùng Gấu Trúc Pipo chữa lại các câu chưa đúng nhé.")

    now = utc_now()
    session.status = "auto_submitted" if auto_submitted else "submitted"
    session.submitted_at = now
    session.score = score
    session.correct_count = correct_count
    session.analytics_json = {
        "score": score,
        "accuracy_pct": accuracy_pct,
        "correct_count": correct_count,
        "total_questions": total_q,
        "avg_time_per_question_sec": avg_sec,
        "topic_breakdown": topic_breakdown,
        "strong_topics": strong_topics,
        "weak_topics": weak_topics,
        "habit_insights": habits,
        "xp_earned": tpl.xp_reward,
        "stars_earned": max(10, round(tpl.star_reward * max(0.4, score / 10.0))),
    }

    # Gamification rewards
    earned_stars = session.analytics_json["stars_earned"]
    await award_xp_and_stars(
        db,
        user_id=session.student_id,
        xp=tpl.xp_reward,
        stars=earned_stars,
        source="exam",
        reference_id=session.id,
        note=f"Hoàn thành {tpl.title} ({score}/10 điểm)",
    )
    await update_daily_streak(
        db,
        user_id=session.student_id,
        xp_delta=tpl.xp_reward,
        questions_delta=total_q,
        lessons_delta=0,
    )
    await progress_daily_quests(db, session.student_id, "fix_mistakes", value_delta=1)
    new_badges = await check_and_award_badges(
        db,
        session.student_id,
        context={"exam_tier": tpl.tier, "exam_score": score},
    )
    bonus = await complete_matching_parent_assignments(db, session.student_id, exam_template_id=tpl.id)
    session.analytics_json["new_badges"] = new_badges
    session.analytics_json["parent_assignment_bonus_stars"] = bonus

    await db.commit()
    return session.analytics_json
