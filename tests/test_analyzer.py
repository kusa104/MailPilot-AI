from src.llm_analyzer import analyze_email


def test_analyze_email_demo_mode_schema():
    sample = {
        "id": "t_001",
        "sender": "OO교육청 <test@example.com>",
        "subject": "[긴급] 제안서 제출 요청",
        "received_at": "2026-12-10T09:00:00+09:00",
        "body": "오늘 17시까지 제안서 제출 부탁드립니다.",
        "ground_truth": {
            "priority": "긴급",
            "category": "사업·계약",
            "reply_required": True,
            "has_deadline": True,
        },
    }
    res = analyze_email(sample, mode="DEMO")
    assert res["priority"] == "긴급"
    assert res["category"] == "사업·계약"
    assert res["reply_required"] is True
    assert isinstance(res["action_required"], list)