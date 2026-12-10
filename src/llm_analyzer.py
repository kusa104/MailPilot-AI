import json
from typing import Literal, Optional
from pydantic import BaseModel, Field
from src import config

PriorityType = Literal["긴급", "중요", "일반", "낮음"]
CategoryType = Literal[
    "강의·교육",
    "사업·계약",
    "행정·서류",
    "학업·연구",
    "일정·회의",
    "결제·정산",
    "일반",
    "광고·홍보",
]


class EmailAnalysisResult(BaseModel):
    priority: PriorityType = Field(description="중요도: 긴급, 중요, 일반, 낮음")
    category: CategoryType = Field(description="업무 유형")
    reason: str = Field(description="중요도 판단 근거")
    summary: str = Field(description="핵심 용건 요약")
    deadline: Optional[str] = Field(default=None, description="마감 기한 또는 일정")
    action_required: list[str] = Field(default_factory=list, description="필요 조치 목록")
    reply_required: bool = Field(default=False, description="회신 필요 여부")
    reply_draft: str = Field(default="", description="회신 초안")


def load_prompt_template() -> str:
    prompt_path = config.PROMPTS_DIR / "email_analysis.txt"
    return prompt_path.read_text(encoding="utf-8")


def _demo_analyze(email: dict) -> dict:
    gt = email.get("ground_truth") or {}
    priority = gt.get("priority", "일반")
    category = gt.get("category", "일반")
    reply_req = bool(gt.get("reply_required", False))
    has_dl = bool(gt.get("has_deadline", False))
    subject = email.get("subject", "")

    return EmailAnalysisResult(
        priority=priority,
        category=category,
        reason=f"샘플 기준({priority} / {category})에 따라 분류되었습니다.",
        summary=f"'{subject}' 관련 안내 및 확인 요청 메일입니다.",
        deadline="2026-12-15 17:00" if has_dl else None,
        action_required=["메일 내용 확인 및 관련 자료 검토"] + (["회신 작성"] if reply_req else []),
        reply_required=reply_req,
        reply_draft="안녕하세요. 보내주신 메일 확인했습니다. 검토 후 회신드리겠습니다." if reply_req else "",
    ).model_dump()


def analyze_email(email: dict, mode: Optional[str] = None) -> dict:
    run_mode = (mode or config.EXECUTION_MODE).upper()
    if run_mode == "DEMO" or not config.GEMINI_API_KEY:
        return _demo_analyze(email)

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    system_instruction = load_prompt_template()
    content = (
        f"발신자: {email.get('sender', '')}\n"
        f"제목: {email.get('subject', '')}\n"
        f"수신일: {email.get('received_at', '')}\n"
        f"본문:\n{email.get('body', '')}"
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=content,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=EmailAnalysisResult,
            temperature=0.2,
        ),
    )
    parsed = json.loads(response.text)
    return EmailAnalysisResult(**parsed).model_dump()