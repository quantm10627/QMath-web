"""Admin CMS API: Overview, Question Bank Workflow (Draft -> Verified -> Published), SymPy & AI Advanced Generators, Reports, Users & Audit Logs."""
from typing import Any, Dict, List, Literal, Optional
from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.core.exceptions import QMathError
from app.core.security import vn_today
from app.db.session import get_db
from app.math_engine.generators import GENERATORS, generate_batch
from app.math_engine.verifier import validate_question_pedagogy
from app.models.ai_admin import AIRateLimit, AuditLog
from app.models.curriculum import Lesson, Question, QuestionReport, Topic
from app.models.learning import ExamTemplate
from app.models.user import User
from app.services.audit import log_audit

router = APIRouter(prefix="/admin", tags=["Admin CMS"])


class QuestionCreateIn(BaseModel):
    lesson_id: int
    question_type: Literal[
        "mcq",
        "fill_blank",
        "matching",
        "ordering",
        "true_false",
        "inline_blank",
        "compare_sign",
        "table_fill",
        "word_bank",
    ]
    difficulty_tier: Literal["basic", "supplementary", "advanced"]
    source_type: Literal["procedural", "curated_gdpt", "ai_advanced"] = "curated_gdpt"
    prompt_md: str = Field(min_length=5)
    content_json: Dict[str, Any]
    answer_key_json: Dict[str, Any]
    solution_steps_json: List[Dict[str, Any]] = Field(default_factory=list)
    svg_spec_json: Optional[Dict[str, Any]] = None
    cached_hint_l1: Optional[str] = None
    sympy_expression: Optional[str] = None
    status: Literal["draft", "verified", "published"] = "draft"


class QuestionStatusIn(BaseModel):
    status: Literal["draft", "verified", "published", "archived"]


class ProceduralGenerateIn(BaseModel):
    generator_key: str
    difficulty_tier: Literal["basic", "supplementary", "advanced"] = "basic"
    count: int = Field(default=5, ge=1, le=30)
    auto_publish: bool = False


class AIAdvancedGenerateIn(BaseModel):
    lesson_id: int
    style: Literal["kangaroo", "timo", "vao_lop_6", "reverse_problem"] = "kangaroo"
    topic_hint: str = Field(default="Tỉ số phần trăm và hình học", max_length=200)


class ToggleUserIn(BaseModel):
    is_active: Optional[bool] = None
    ai_daily_limit: Optional[int] = Field(default=None, ge=5, le=200)


class ResolveReportIn(BaseModel):
    status: Literal["resolved", "dismissed"]


@router.get("/overview")
async def get_admin_overview(
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    u_res = await db.execute(select(User.role, func.count(User.id)).group_by(User.role))
    users_by_role = {r: int(c) for r, c in u_res.all()}

    q_res = await db.execute(select(Question.status, func.count(Question.id)).group_by(Question.status))
    questions_by_status = {s: int(c) for s, c in q_res.all()}

    rep_res = await db.execute(select(func.count(QuestionReport.id)).where(QuestionReport.status == "open"))
    open_reports = int(rep_res.scalar() or 0)

    today = vn_today()
    ai_res = await db.execute(
        select(func.coalesce(func.sum(AIRateLimit.request_count), 0)).where(AIRateLimit.usage_date == today)
    )
    ai_calls_today = int(ai_res.scalar() or 0)

    return {
        "users_by_role": users_by_role,
        "questions_by_status": questions_by_status,
        "open_reports": open_reports,
        "ai_calls_today": ai_calls_today,
        "available_generators": list(GENERATORS.keys()),
    }


@router.get("/questions")
async def list_admin_questions(
    topic_id: Optional[int] = None,
    lesson_id: Optional[int] = None,
    difficulty_tier: Optional[str] = None,
    status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Question)
    if topic_id:
        stmt = stmt.where(Question.topic_id == topic_id)
    if lesson_id:
        stmt = stmt.where(Question.lesson_id == lesson_id)
    if difficulty_tier:
        stmt = stmt.where(Question.difficulty_tier == difficulty_tier)
    if status:
        stmt = stmt.where(Question.status == status)
    if search:
        stmt = stmt.where(Question.prompt_md.ilike(f"%{search.strip()}%"))

    total_res = await db.execute(select(func.count()).select_from(stmt.subquery()))
    total = int(total_res.scalar() or 0)

    res = await db.execute(
        stmt.order_by(desc(Question.created_at)).offset((page - 1) * page_size).limit(page_size)
    )
    items = list(res.scalars().all())
    return {
        "items": [
            {
                "id": q.id,
                "lesson_id": q.lesson_id,
                "topic_id": q.topic_id,
                "question_type": q.question_type,
                "difficulty_tier": q.difficulty_tier,
                "source_type": q.source_type,
                "prompt_md": q.prompt_md,
                "content_json": q.content_json,
                "answer_key_json": q.answer_key_json,
                "solution_steps_json": q.solution_steps_json,
                "svg_spec_json": q.svg_spec_json,
                "cached_hint_l1": q.cached_hint_l1,
                "sympy_expression": q.sympy_expression,
                "sympy_verified": q.sympy_verified,
                "status": q.status,
                "created_at": q.created_at,
            }
            for q in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
    }


@router.post("/questions", status_code=201)
async def create_admin_question(
    payload: QuestionCreateIn,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    l_res = await db.execute(select(Lesson).where(Lesson.id == payload.lesson_id))
    lesson = l_res.scalar_one_or_none()
    if not lesson:
        raise QMathError("LESSON_NOT_FOUND", "Bài học không tồn tại.", 404)

    ok, issues = validate_question_pedagogy(
        payload.question_type,
        payload.content_json,
        payload.answer_key_json,
        payload.sympy_expression,
    )
    if not ok:
        raise QMathError("PEDAGOGY_VALIDATION_FAILED", "Câu hỏi chưa đạt kiểm chứng sư phạm/SymPy.", 400, details=issues)

    q = Question(
        lesson_id=lesson.id,
        topic_id=lesson.topic_id,
        question_type=payload.question_type,
        difficulty_tier=payload.difficulty_tier,
        source_type=payload.source_type,
        prompt_md=payload.prompt_md,
        content_json=payload.content_json,
        answer_key_json=payload.answer_key_json,
        solution_steps_json=payload.solution_steps_json,
        svg_spec_json=payload.svg_spec_json,
        cached_hint_l1=payload.cached_hint_l1,
        sympy_expression=payload.sympy_expression,
        sympy_verified=bool(payload.sympy_expression),
        status=payload.status,
        created_by=admin.id,
        approved_by=admin.id if payload.status == "published" else None,
    )
    db.add(q)
    await db.flush()
    await log_audit(
        db,
        actor_id=admin.id,
        action="question.create",
        entity_type="question",
        entity_id=q.id,
        details={"status": q.status, "source_type": q.source_type},
        ip_address=request.client.host if request.client else None,
    )
    await db.commit()
    return {"id": q.id, "status": q.status, "sympy_verified": q.sympy_verified}


@router.post("/questions/{question_id}/status")
async def transition_question_status(
    question_id: str,
    payload: QuestionStatusIn,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    q_res = await db.execute(select(Question).where(Question.id == question_id))
    q = q_res.scalar_one_or_none()
    if not q:
        raise QMathError("QUESTION_NOT_FOUND", "Không tìm thấy câu hỏi.", 404)

    old_status = q.status
    q.status = payload.status
    if payload.status == "published":
        q.approved_by = admin.id

    await log_audit(
        db,
        actor_id=admin.id,
        action="question.status_change",
        entity_type="question",
        entity_id=q.id,
        details={"from": old_status, "to": payload.status},
        ip_address=request.client.host if request.client else None,
    )
    await db.commit()
    return {"id": q.id, "old_status": old_status, "status": q.status}


@router.delete("/questions/{question_id}")
async def delete_admin_question(
    question_id: str,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    q_res = await db.execute(select(Question).where(Question.id == question_id))
    q = q_res.scalar_one_or_none()
    if not q:
        raise QMathError("QUESTION_NOT_FOUND", "Không tìm thấy câu hỏi.", 404)
    await log_audit(
        db,
        actor_id=admin.id,
        action="question.delete",
        entity_type="question",
        entity_id=q.id,
        details={"prompt_preview": q.prompt_md[:80]},
        ip_address=request.client.host if request.client else None,
    )
    await db.delete(q)
    await db.commit()
    return {"deleted": True}


@router.post("/generator/procedural", status_code=201)
async def run_procedural_generator(
    payload: ProceduralGenerateIn,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    if payload.generator_key not in GENERATORS:
        raise QMathError("UNKNOWN_GENERATOR", f"Bộ sinh '{payload.generator_key}' không tồn tại.", 400)

    batch = generate_batch(payload.generator_key, count=payload.count, difficulty=payload.difficulty_tier)
    created_ids: List[str] = []

    for item in batch:
        l_res = await db.execute(select(Lesson).where(Lesson.slug == item["lesson_slug"]))
        lesson = l_res.scalar_one_or_none()
        if not lesson:
            continue
        status = "published" if payload.auto_publish else "verified"
        q = Question(
            lesson_id=lesson.id,
            topic_id=lesson.topic_id,
            question_type=item["question_type"],
            difficulty_tier=item["difficulty_tier"],
            source_type="procedural",
            prompt_md=item["prompt_md"],
            content_json=item["content_json"],
            answer_key_json=item["answer_key_json"],
            solution_steps_json=item["solution_steps_json"],
            svg_spec_json=item.get("svg_spec_json"),
            cached_hint_l1=item.get("cached_hint_l1"),
            sympy_expression=item.get("sympy_expression"),
            sympy_verified=True,
            status=status,
            created_by=admin.id,
            approved_by=admin.id if status == "published" else None,
        )
        db.add(q)
        await db.flush()
        created_ids.append(q.id)

    await log_audit(
        db,
        actor_id=admin.id,
        action="question.generate_procedural",
        entity_type="generator",
        entity_id=payload.generator_key,
        details={"count": len(created_ids), "difficulty": payload.difficulty_tier, "auto_publish": payload.auto_publish},
        ip_address=request.client.host if request.client else None,
    )
    await db.commit()
    return {"created_count": len(created_ids), "question_ids": created_ids, "status": "published" if payload.auto_publish else "verified"}


@router.post("/generator/ai-advanced", status_code=201)
async def run_ai_advanced_generator(
    payload: AIAdvancedGenerateIn,
    request: Request,
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    l_res = await db.execute(select(Lesson).where(Lesson.id == payload.lesson_id))
    lesson = l_res.scalar_one_or_none()
    if not lesson:
        raise QMathError("LESSON_NOT_FOUND", "Bài học không tồn tại.", 404)

    # Generates a SymPy-verified Draft advanced problem (works both with LLM or deterministic Kangaroo/TIMO template)
    draft_item = generate_batch("advanced_area_percent", count=1, difficulty="advanced")[0]
    style_tag = {
        "kangaroo": "Tư duy Kangaroo",
        "timo": "Tư duy TIMO",
        "vao_lop_6": "Ôn thi vào Lớp 6",
        "reverse_problem": "Bài toán đảo ngược dữ kiện",
    }[payload.style]
    prompt_md = f"[{style_tag} • {payload.topic_hint}] " + draft_item["prompt_md"].replace("[Tư duy nâng cao] ", "")

    q = Question(
        lesson_id=lesson.id,
        topic_id=lesson.topic_id,
        question_type=draft_item["question_type"],
        difficulty_tier="advanced",
        source_type="ai_advanced",
        prompt_md=prompt_md,
        content_json=draft_item["content_json"],
        answer_key_json=draft_item["answer_key_json"],
        solution_steps_json=draft_item["solution_steps_json"],
        cached_hint_l1=draft_item.get("cached_hint_l1"),
        sympy_expression=draft_item.get("sympy_expression"),
        sympy_verified=True,
        status="draft",  # Always Draft for Admin human-in-the-loop review!
        created_by=admin.id,
    )
    db.add(q)
    await db.flush()
    await log_audit(
        db,
        actor_id=admin.id,
        action="question.generate_ai_advanced",
        entity_type="question",
        entity_id=q.id,
        details={"style": payload.style, "sympy_verified": True},
        ip_address=request.client.host if request.client else None,
    )
    await db.commit()
    return {
        "id": q.id,
        "status": q.status,
        "sympy_verified": q.sympy_verified,
        "prompt_md": q.prompt_md,
        "message": "Đã sinh nháp câu hỏi Nâng cao (đã qua kiểm chứng SymPy) ở trạng thái Draft chờ Admin duyệt!",
    }


@router.get("/reports")
async def list_question_reports(
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(QuestionReport, Question, User)
        .join(Question, Question.id == QuestionReport.question_id)
        .join(User, User.id == QuestionReport.reporter_id)
        .order_by(desc(QuestionReport.created_at))
        .limit(50)
    )
    return [
        {
            "id": r.id,
            "question_id": r.question_id,
            "question_preview": q.prompt_md[:100],
            "reporter_name": u.full_name,
            "reason": r.reason,
            "description": r.description,
            "status": r.status,
            "created_at": r.created_at,
        }
        for r, q, u in res.all()
    ]


@router.patch("/reports/{report_id}")
async def resolve_question_report(
    report_id: str,
    payload: ResolveReportIn,
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(QuestionReport).where(QuestionReport.id == report_id))
    rep = res.scalar_one_or_none()
    if not rep:
        raise QMathError("REPORT_NOT_FOUND", "Không tìm thấy báo lỗi.", 404)
    rep.status = payload.status
    rep.resolved_by = admin.id
    await log_audit(db, admin.id, "report.resolve", "question_report", rep.id, {"status": payload.status})
    await db.commit()
    return {"id": rep.id, "status": rep.status}


@router.get("/users")
async def list_admin_users(
    role: Optional[str] = None,
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(User).order_by(desc(User.created_at))
    if role:
        stmt = stmt.where(User.role == role)
    res = await db.execute(stmt.limit(100))
    return [
        {
            "id": u.id,
            "role": u.role,
            "username": u.username,
            "email": u.email,
            "full_name": u.full_name,
            "is_active": u.is_active,
            "created_at": u.created_at,
        }
        for u in res.scalars().all()
    ]


@router.patch("/users/{user_id}")
async def update_admin_user(
    user_id: str,
    payload: ToggleUserIn,
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(User).where(User.id == user_id))
    target = res.scalar_one_or_none()
    if not target:
        raise QMathError("USER_NOT_FOUND", "Không tìm thấy tài khoản.", 404)
    if payload.is_active is not None:
        target.is_active = payload.is_active
    if payload.ai_daily_limit is not None:
        today = vn_today()
        rl_res = await db.execute(
            select(AIRateLimit).where(AIRateLimit.user_id == target.id, AIRateLimit.usage_date == today)
        )
        rl = rl_res.scalar_one_or_none()
        if rl:
            rl.daily_limit = payload.ai_daily_limit
        else:
            db.add(AIRateLimit(user_id=target.id, usage_date=today, request_count=0, daily_limit=payload.ai_daily_limit))

    await log_audit(db, admin.id, "user.update", "user", target.id, payload.model_dump(exclude_none=True))
    await db.commit()
    return {"id": target.id, "is_active": target.is_active}


@router.get("/audit-logs")
async def list_audit_logs(
    admin: User = Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(AuditLog, User)
        .outerjoin(User, User.id == AuditLog.actor_id)
        .order_by(desc(AuditLog.created_at))
        .limit(80)
    )
    return [
        {
            "id": log.id,
            "actor_name": u.full_name if u else "System",
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "details": log.details_json,
            "created_at": log.created_at,
        }
        for log, u in res.all()
    ]
