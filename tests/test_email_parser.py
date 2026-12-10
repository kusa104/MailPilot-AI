from src.email_parser import clean_email_body, parse_email


def test_clean_email_body_strips_html_and_scripts():
    raw = "<div><script>alert(1)</script><p>안녕&nbsp;<b>하세요</b></p></div>"
    cleaned = clean_email_body(raw)
    assert "<script>" not in cleaned
    assert "<p>" not in cleaned
    assert "안녕" in cleaned and "하세요" in cleaned


def test_parse_email_defaults():
    parsed = parse_email({"id": "m1", "body": "<p>본문</p>"})
    assert parsed["id"] == "m1"
    assert parsed["subject"] == "(제목 없음)"
    assert parsed["body"] == "본문"