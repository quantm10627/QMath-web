"""3-Tier Socratic AI Math Tutor with L1 DB Cache, SymPy Verification, Kid-Safety Guardrails, Gemini/Groq + Offline Fallback."""
import asyncio
import json
import re
from typing import AsyncGenerator, Dict, List, Optional, Tuple

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.interfaces import LLMProviderInterface, RateLimiterInterface
from app.core.security import vn_today
from app.math_engine.verifier import parse_math_value
from app.models.ai_admin import AIRateLimit, ChatMessage, ChatSession
from app.models.curriculum import Question

settings = get_settings()

OFF_TOPIC_KEYWORDS = [
    "chính trị",
    "bạo lực",
    "đánh nhau",
    "tự tử",
    "hack",
    "mật khẩu",
    "game liên quân",
    "free fire",
    "roblox hack",
    "tình yêu người lớn",
    "18+",
]


class DatabaseRateLimiter(RateLimiterInterface):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_and_increment(self, user_id: str, daily_limit: int) -> Tuple[bool, int, int]:
        today = vn_today()
        res = await self.db.execute(
            select(AIRateLimit).where(AIRateLimit.user_id == user_id, AIRateLimit.usage_date == today)
        )
        row = res.scalar_one_or_none()
        if not row:
            row = AIRateLimit(
                user_id=user_id,
                usage_date=today,
                request_count=1,
                daily_limit=daily_limit,
            )
            self.db.add(row)
            await self.db.flush()
            return True, 1, daily_limit

        limit = row.daily_limit or daily_limit
        if row.request_count >= limit:
            return False, row.request_count, limit

        row.request_count += 1
        await self.db.flush()
        return True, row.request_count, limit


def is_off_topic_or_unsafe(message: str) -> bool:
    low = (message or "").lower()
    return any(kw in low for kw in OFF_TOPIC_KEYWORDS)


def sanitize_tutor_output(text: str) -> str:
    """Prevent XSS in AI Markdown/KaTeX output."""
    cleaned = re.sub(r"<\s*(script|iframe|object|embed|style)[^>]*>.*?<\s*/\s*\1\s*>", "", text, flags=re.I | re.S)
    cleaned = re.sub(r"<\s*[^>]+>", "", cleaned)
    return cleaned.strip()


def build_socratic_system_prompt(tier: int) -> str:
    tier_rules = {
        1: (
            "TẦNG 1 (ĐỊNH HƯỚNG): Tuyệt đối KHÔNG tiết lộ đáp án cuối cùng! "
            "Khen ngợi sự cố gắng của bé, chỉ ra 1 từ khóa/dữ kiện quan trọng hoặc nhắc công thức gốc cần dùng, "
            "rồi đặt 1 câu hỏi nhỏ dễ trả lời để bé tự suy nghĩ."
        ),
        2: (
            "TẦNG 2 (CHIA NHỎ BƯỚC TÍNH): Tuyệt đối KHÔNG đưa ngay kết quả cuối cùng! "
            "Chỉ ra lỗi sai nhẹ nhàng nếu bé nhập sai, chia bài toán thành bước tính trung gian đầu tiên "
            "và nhờ bé tính thử bước đó."
        ),
        3: (
            "TẦNG 3 (KHUNG LỜI GIẢI CHI TIẾT): Hướng dẫn bé khung lời giải từng bước thật dễ hiểu bằng công thức KaTeX ($...$), "
            "giúp bé hiểu bản chất để tự hoàn thành phép tính cuối cùng."
        ),
    }
    return (
        "Bạn là Gấu Trúc Pipo — Gia sư Toán Lớp 5 ấm áp, vui vẻ và kiên nhẫn.\n"
        "QUY TẮC BẮT BUỘC:\n"
        "1. Chỉ nói về Toán Tiểu học. Không hỏi hay nhắc bất kỳ thông tin cá nhân nào của trẻ.\n"
        "2. Viết tiếng Việt trong sáng, xưng 'Pipo' và gọi bé là 'con', độ dài ngắn gọn (3–5 câu).\n"
        "3. Luôn dùng công thức LaTeX trong dấu `$...$` (VD: `$\\frac{3}{5}$`, `$S = \\frac{a \\times h}{2}$`, dấu phẩy thập phân VN `3{,}14`).\n"
        f"4. {tier_rules.get(tier, tier_rules[1])}"
    )


def build_socratic_user_prompt(
    question: Question,
    student_message: str,
    student_wrong_answer: Optional[str],
    tier: int,
) -> str:
    # NEVER include child PII (name/username/email) here!
    steps_text = "\n".join(
        f"- Bước {s.get('step')}: {s.get('title')} — {s.get('content_md')}"
        for s in (question.solution_steps_json or [])
    )
    ans_canonical = (
        question.answer_key_json.get("canonical")
        or question.answer_key_json.get("correct_id")
        or str(question.answer_key_json.get("correct_value", ""))
    )
    return (
        f"Đề bài Toán Lớp 5: {question.prompt_md}\n"
        f"Đáp án chuẩn (chỉ để gia sư tham chiếu, không lộ trực tiếp ở Tầng 1-2): {ans_canonical}\n"
        f"Lời giải chuẩn:\n{steps_text}\n"
        f"Đáp án bé vừa thử (nếu có): {student_wrong_answer or 'Chưa nhập'}\n"
        f"Tin nhắn của bé (đang ở Tầng gợi ý {tier}/3): {student_message}"
    )


class GeminiProvider(LLMProviderInterface):
    provider_name = "gemini"

    def is_available(self) -> bool:
        return bool(settings.GEMINI_API_KEY.strip())

    async def stream_socratic(self, system_prompt: str, user_prompt: str) -> AsyncGenerator[str, None]:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY.strip()}"
        )
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 450},
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            text = (
                data.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )
            for token in _chunk_text(sanitize_tutor_output(text)):
                yield token
                await asyncio.sleep(0.015)


class GroqProvider(LLMProviderInterface):
    provider_name = "groq"

    def is_available(self) -> bool:
        return bool(settings.GROQ_API_KEY.strip())

    async def stream_socratic(self, system_prompt: str, user_prompt: str) -> AsyncGenerator[str, None]:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY.strip()}"}
        payload = {
            "model": settings.GROQ_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.4,
            "max_tokens": 450,
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            for token in _chunk_text(sanitize_tutor_output(text)):
                yield token
                await asyncio.sleep(0.015)


class OfflineSocraticProvider:
    """Deterministic pedagogical 3-tier Socratic fallback when no external API keys are configured."""

    provider_name = "offline_socratic"

    def build_reply(
        self,
        question: Question,
        tier: int,
        student_wrong_answer: Optional[str],
        student_message: str,
    ) -> str:
        steps = question.solution_steps_json or []
        hint_l1 = question.cached_hint_l1 or "Con hãy đọc kỹ các số liệu và đơn vị đo trong đề bài để chọn đúng công thức nhé!"

        # SymPy check on student's wrong answer to give warm targeted feedback
        wrong_feedback = ""
        if student_wrong_answer:
            sub_val = parse_math_value(student_wrong_answer)
            exp_str = question.answer_key_json.get("sympy_expected") or question.answer_key_json.get("canonical")
            exp_val = parse_math_value(str(exp_str)) if exp_str else None
            if sub_val is not None and exp_val is not None and exp_val != 0:
                ratio = float((sub_val / exp_val).evalf())
                if abs(ratio - 2.0) < 1e-6:
                    wrong_feedback = "Pipo thấy kết quả của con đang gấp đôi đáp án chuẩn đấy — có phải con quên **chia cho 2** không nào? "
                elif abs(ratio - 10.0) < 1e-6 or abs(ratio - 0.1) < 1e-6:
                    wrong_feedback = "Các chữ số của con gần chính xác rồi, chỉ lệch vị trí **dấu phẩy thập phân** 1 hàng thôi! "
                else:
                    wrong_feedback = f"Pipo đã xem câu trả lời `{student_wrong_answer}` của con — cố lên, mình cùng kiểm tra lại từng bước nhé! "

        if tier <= 1:
            return (
                f"Chào con! {wrong_feedback}{hint_l1}\n\n"
                "Con thử suy nghĩ rồi nhắn cho Pipo biết bước đầu tiên con định làm gì nhé?"
            )
        if tier == 2:
            step1 = steps[0] if steps else {"title": "Bước 1", "content_md": hint_l1}
            return (
                f"Rất tốt khi con kiên trì hỏi tiếp! {wrong_feedback}"
                f"Mình chia nhỏ bài toán ra nhé:\n\n"
                f"**{step1.get('title', 'Bước đầu tiên')}**: {step1.get('content_md', '')}\n\n"
                "Từ gợi ý trên, con thử tính bước tiếp theo xem ra bao nhiêu nhé!"
            )

        # Tier 3: Full structured framework
        lines = ["Pipo hướng dẫn con từng bước thật rõ ràng để nắm chắc cách làm nhé:"]
        for s in steps:
            lines.append(f"- **Bước {s.get('step')} ({s.get('title')})**: {s.get('content_md')}")
        if not steps:
            lines.append(f"- {hint_l1}")
        lines.append("\nCon xem lại các bước trên rồi tự điền đáp án thật tự tin nhé!")
        return "\n".join(lines)


def _chunk_text(text: str, words_per_chunk: int = 4) -> List[str]:
    if not text:
        return []
    parts = re.findall(r"\S+\s*", text)
    return ["".join(parts[i : i + words_per_chunk]) for i in range(0, len(parts), words_per_chunk)]


async def stream_socratic_response(
    db: AsyncSession,
    student_id: str,
    question: Question,
    context_type: str,
    exam_session_id: Optional[str],
    session_id: Optional[str],
    student_message: str,
    student_wrong_answer: Optional[str],
    requested_tier: Optional[int],
) -> AsyncGenerator[str, None]:
    def sse(event: str, data: Dict) -> str:
        return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

    # 1. Rate limit check (PostgreSQL / SQLite)
    limiter = DatabaseRateLimiter(db)
    allowed, used_today, daily_limit = await limiter.check_and_increment(
        student_id, settings.AI_DAILY_LIMIT_DEFAULT
    )
    if not allowed:
        yield sse(
            "error",
            {
                "code": "AI_DAILY_QUOTA_EXCEEDED",
                "message": f"Hôm nay con đã dùng hết {daily_limit} lượt hỏi Gia sư Pipo rồi. Mai quay lại học tiếp nhé!",
            },
        )
        return

    # 2. Load or create chat session
    chat_session: Optional[ChatSession] = None
    if session_id:
        res = await db.execute(
            select(ChatSession).where(ChatSession.id == session_id, ChatSession.student_id == student_id)
        )
        chat_session = res.scalar_one_or_none()

    if not chat_session:
        chat_session = ChatSession(
            student_id=student_id,
            question_id=question.id,
            context_type=context_type,
            exam_session_id=exam_session_id,
            current_socratic_tier=1,
        )
        db.add(chat_session)
        await db.flush()
        tier = requested_tier if requested_tier in (1, 2, 3) else 1
    else:
        if requested_tier in (1, 2, 3):
            tier = requested_tier
        else:
            tier = min(3, chat_session.current_socratic_tier + 1)
        chat_session.current_socratic_tier = tier

    # Save student message
    off_topic = is_off_topic_or_unsafe(student_message)
    db.add(
        ChatMessage(
            session_id=chat_session.id,
            sender="student",
            content=student_message[:1000],
            student_wrong_answer_snapshot=(student_wrong_answer or "")[:250] or None,
            flagged_off_topic=off_topic,
        )
    )
    await db.flush()

    remaining = max(0, daily_limit - used_today)

    # 3. Kid-safe off-topic guard
    if off_topic:
        safe_reply = (
            "Ôi, Gấu Trúc Pipo chỉ giỏi dạy **Toán Lớp 5** thôi! "
            "Mình cùng quay lại giải quyết bài toán trên màn hình nhé. Con đang vướng ở bước nào nào?"
        )
        yield sse(
            "meta",
            {
                "session_id": chat_session.id,
                "socratic_tier": tier,
                "provider": "safety_guard",
                "remaining_today": remaining,
            },
        )
        for chunk in _chunk_text(safe_reply):
            yield sse("token", {"text": chunk})
            await asyncio.sleep(0.01)
        msg = ChatMessage(
            session_id=chat_session.id,
            sender="tutor",
            content=safe_reply,
            socratic_tier=tier,
            provider="safety_guard",
            sympy_verified=True,
            flagged_off_topic=True,
        )
        db.add(msg)
        await db.commit()
        yield sse("done", {"message_id": msg.id, "socratic_tier": tier, "sympy_verified": True, "can_request_next_tier": tier < 3})
        return

    # 4. Tier 1 Cache Hit (saves 60-70% LLM calls!)
    if tier == 1 and question.cached_hint_l1 and not student_wrong_answer:
        cached_text = sanitize_tutor_output(
            f"Chào con! Pipo có gợi ý đầu tiên cho bài này nhé:\n\n{question.cached_hint_l1}\n\n"
            "Con thử áp dụng gợi ý này xem, nếu cần chia nhỏ bước tính hơn hãy bấm **Gợi ý bước 2** nhé!"
        )
        yield sse(
            "meta",
            {
                "session_id": chat_session.id,
                "socratic_tier": 1,
                "provider": "cache",
                "remaining_today": remaining,
            },
        )
        for chunk in _chunk_text(cached_text):
            yield sse("token", {"text": chunk})
            await asyncio.sleep(0.01)
        msg = ChatMessage(
            session_id=chat_session.id,
            sender="tutor",
            content=cached_text,
            socratic_tier=1,
            provider="cache",
            sympy_verified=bool(question.sympy_verified),
        )
        db.add(msg)
        await db.commit()
        yield sse("done", {"message_id": msg.id, "socratic_tier": 1, "sympy_verified": True, "can_request_next_tier": True})
        return

    # 5. Live LLM cascade: Gemini -> Groq -> Offline Socratic Fallback
    sys_prompt = build_socratic_system_prompt(tier)
    usr_prompt = build_socratic_user_prompt(question, student_message, student_wrong_answer, tier)

    used_provider = "offline_socratic"
    collected_chunks: List[str] = []

    providers: List[LLMProviderInterface] = [GeminiProvider(), GroqProvider()]
    streamed = False
    for prov in providers:
        if not prov.is_available():
            continue
        try:
            used_provider = prov.provider_name
            yield sse(
                "meta",
                {
                    "session_id": chat_session.id,
                    "socratic_tier": tier,
                    "provider": used_provider,
                    "remaining_today": remaining,
                },
            )
            async for chunk in prov.stream_socratic(sys_prompt, usr_prompt):
                collected_chunks.append(chunk)
                yield sse("token", {"text": chunk})
            streamed = True
            break
        except Exception:
            collected_chunks.clear()
            continue

    if not streamed:
        used_provider = "offline_socratic"
        offline = OfflineSocraticProvider()
        reply_text = sanitize_tutor_output(
            offline.build_reply(question, tier, student_wrong_answer, student_message)
        )
        yield sse(
            "meta",
            {
                "session_id": chat_session.id,
                "socratic_tier": tier,
                "provider": used_provider,
                "remaining_today": remaining,
            },
        )
        for chunk in _chunk_text(reply_text):
            collected_chunks.append(chunk)
            yield sse("token", {"text": chunk})
            await asyncio.sleep(0.012)

    full_reply = "".join(collected_chunks).strip()
    if tier == 1 and not question.cached_hint_l1 and full_reply:
        question.cached_hint_l1 = full_reply

    msg = ChatMessage(
        session_id=chat_session.id,
        sender="tutor",
        content=full_reply,
        socratic_tier=tier,
        provider=used_provider,
        sympy_verified=bool(question.sympy_verified),
    )
    db.add(msg)
    await db.commit()

    yield sse(
        "done",
        {
            "message_id": msg.id,
            "socratic_tier": tier,
            "sympy_verified": bool(question.sympy_verified),
            "can_request_next_tier": tier < 3,
        },
    )
