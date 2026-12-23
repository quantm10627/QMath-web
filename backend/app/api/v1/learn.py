from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_optional_user
from app.core.exceptions import QMathError
from app.db.session import get_db
from app.models.curriculum import CurriculumMapping, Grade, Lesson, Question, Topic
from app.models.learning import UserLessonProgress
from app.models.user import ParentAssignment, StudentProfile, User

router = APIRouter(prefix="/learn", tags=["Curriculum & Learning Path"])


@router.get("/grades")
async def list_grades(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Grade).order_by(Grade.order_index))
    return [
        {"id": g.id, "code": g.code, "name": g.name, "order_index": g.order_index, "is_active": g.is_active}
        for g in res.scalars().all()
    ]


@router.get("/grade-5/map")
async def get_grade_5_learning_map(
    textbook: Optional[str] = Query(default=None, pattern="^(KNTT|CTST|CD)$"),
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    grade_res = await db.execute(select(Grade).where(Grade.code == "grade-5"))
    grade = grade_res.scalar_one_or_none()
    if not grade:
        raise QMathError("GRADE_NOT_FOUND", "Chưa khởi tạo dữ liệu Toán Lớp 5.", 404)

    selected_tb = textbook
    progress_map: Dict[int, UserLessonProgress] = {}
    assigned_lesson_ids = set()

    if user and user.role == "student":
        prof_res = await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))
        prof = prof_res.scalar_one_or_none()
        if not selected_tb and prof:
            selected_tb = prof.preferred_textbook

        p_res = await db.execute(
            select(UserLessonProgress).where(UserLessonProgress.student_id == user.id)
        )
        for p in p_res.scalars().all():
            progress_map[p.lesson_id] = p

        a_res = await db.execute(
            select(ParentAssignment).where(
                ParentAssignment.student_id == user.id,
                ParentAssignment.assignment_type == "lesson",
                ParentAssignment.status != "completed",
            )
        )
        for a in a_res.scalars().all():
            if a.target_lesson_id:
                assigned_lesson_ids.add(a.target_lesson_id)

    selected_tb = selected_tb or "KNTT"

    topics_res = await db.execute(
        select(Topic)
        .where(Topic.grade_id == grade.id, Topic.is_published == True)
        .order_by(Topic.order_index)
    )
    topics = list(topics_res.scalars().all())

    lessons_res = await db.execute(
        select(Lesson).where(Lesson.is_published == True).order_by(Lesson.topic_id, Lesson.order_index)
    )
    lessons_by_topic: Dict[int, List[Lesson]] = {}
    lesson_ids: List[int] = []
    for l in lessons_res.scalars().all():
        lessons_by_topic.setdefault(l.topic_id, []).append(l)
        lesson_ids.append(l.id)

    # Textbook mappings
    map_res = await db.execute(
        select(CurriculumMapping).where(
            CurriculumMapping.lesson_id.in_(lesson_ids or [-1]),
            CurriculumMapping.textbook == selected_tb,
        )
    )
    tb_map = {m.lesson_id: m for m in map_res.scalars().all()}

    # Question counts per lesson
    q_counts_res = await db.execute(
        select(Question.lesson_id, func.count(Question.id))
        .where(Question.status == "published")
        .group_by(Question.lesson_id)
    )
    q_counts = {lid: int(cnt) for lid, cnt in q_counts_res.all()}

    topic_payloads = []
    for t in topics:
        t_lessons = lessons_by_topic.get(t.id, [])
        completed_count = 0
        lesson_items = []
        for l in t_lessons:
            prog = progress_map.get(l.id)
            stars = prog.stars_earned if prog else 0
            if stars > 0:
                completed_count += 1
            cm = tb_map.get(l.id)
            lesson_items.append(
                {
                    "id": l.id,
                    "slug": l.slug,
                    "title": l.title,
                    "summary": l.summary,
                    "order_index": l.order_index,
                    "estimated_minutes": l.estimated_minutes,
                    "xp_reward": l.xp_reward,
                    "star_reward": l.star_reward,
                    "textbook_label": cm.lesson_label if cm else l.title,
                    "question_count": q_counts.get(l.id, 0),
                    "is_parent_assigned": l.id in assigned_lesson_ids,
                    "progress": {
                        "basic_completed": prog.basic_completed if prog else False,
                        "supplementary_completed": prog.supplementary_completed if prog else False,
                        "advanced_completed": prog.advanced_completed if prog else False,
                        "stars_earned": stars,
                        "best_accuracy": prog.best_accuracy if prog else 0.0,
                    },
                }
            )
        topic_payloads.append(
            {
                "id": t.id,
                "code": t.code,
                "slug": t.slug,
                "title": t.title,
                "description": t.description,
                "color_hex": t.color_hex,
                "icon_key": t.icon_key,
                "order_index": t.order_index,
                "completed_lessons": completed_count,
                "total_lessons": len(t_lessons),
                "lessons": lesson_items,
            }
        )

    return {
        "grade": {"id": grade.id, "code": grade.code, "name": grade.name},
        "textbook": selected_tb,
        "topics": topic_payloads,
    }


@router.get("/topics/{topic_slug}")
async def get_topic_seo_detail(topic_slug: str, db: AsyncSession = Depends(get_db)):
    t_res = await db.execute(select(Topic).where(Topic.slug == topic_slug, Topic.is_published == True))
    topic = t_res.scalar_one_or_none()
    if not topic:
        raise QMathError("TOPIC_NOT_FOUND", "Không tìm thấy chương học này.", 404)

    l_res = await db.execute(
        select(Lesson).where(Lesson.topic_id == topic.id, Lesson.is_published == True).order_by(Lesson.order_index)
    )
    lessons = list(l_res.scalars().all())
    l_ids = [l.id for l in lessons]

    cm_res = await db.execute(select(CurriculumMapping).where(CurriculumMapping.lesson_id.in_(l_ids or [-1])))
    mappings_by_lesson: Dict[int, Dict[str, str]] = {}
    for m in cm_res.scalars().all():
        mappings_by_lesson.setdefault(m.lesson_id, {})[m.textbook] = m.lesson_label

    return {
        "id": topic.id,
        "code": topic.code,
        "slug": topic.slug,
        "title": topic.title,
        "description": topic.description,
        "color_hex": topic.color_hex,
        "lessons": [
            {
                "id": l.id,
                "slug": l.slug,
                "title": l.title,
                "summary": l.summary,
                "estimated_minutes": l.estimated_minutes,
                "mappings": mappings_by_lesson.get(l.id, {}),
            }
            for l in lessons
        ],
    }


@router.get("/lessons/{lesson_id}")
async def get_lesson_detail(
    lesson_id: int,
    user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    l_res = await db.execute(select(Lesson).where(Lesson.id == lesson_id, Lesson.is_published == True))
    lesson = l_res.scalar_one_or_none()
    if not lesson:
        raise QMathError("LESSON_NOT_FOUND", "Không tìm thấy bài học này.", 404)

    t_res = await db.execute(select(Topic).where(Topic.id == lesson.topic_id))
    topic = t_res.scalar_one()

    # Count questions per tier in this lesson (and topic fallback)
    q_res = await db.execute(
        select(Question.difficulty_tier, func.count(Question.id))
        .where(Question.lesson_id == lesson.id, Question.status == "published")
        .group_by(Question.difficulty_tier)
    )
    tier_counts = {tier: int(cnt) for tier, cnt in q_res.all()}

    prog = None
    if user and user.role == "student":
        p_res = await db.execute(
            select(UserLessonProgress).where(
                UserLessonProgress.student_id == user.id,
                UserLessonProgress.lesson_id == lesson.id,
            )
        )
        prog = p_res.scalar_one_or_none()

    return {
        "id": lesson.id,
        "slug": lesson.slug,
        "title": lesson.title,
        "summary": lesson.summary,
        "topic": {"id": topic.id, "slug": topic.slug, "title": topic.title, "color_hex": topic.color_hex},
        "xp_reward": lesson.xp_reward,
        "star_reward": lesson.star_reward,
        "tier_question_counts": {
            "basic": tier_counts.get("basic", 0),
            "supplementary": tier_counts.get("supplementary", 0),
            "advanced": tier_counts.get("advanced", 0),
        },
        "progress": {
            "basic_completed": prog.basic_completed if prog else False,
            "supplementary_completed": prog.supplementary_completed if prog else False,
            "advanced_completed": prog.advanced_completed if prog else False,
            "stars_earned": prog.stars_earned if prog else 0,
            "best_accuracy": prog.best_accuracy if prog else 0.0,
        },
    }
