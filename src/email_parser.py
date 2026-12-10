import re
from html import unescape


def clean_email_body(raw_body: str, max_length: int = 2000) -> str:
    if not raw_body:
        return ""
    text = unescape(raw_body)
    text = re.sub(r"<style.*?>.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<script.*?>.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()
    if len(text) > max_length:
        text = text[:max_length] + "...(이하 생략)"
    return text


def parse_email(raw_email: dict) -> dict:
    return {
        "id": raw_email.get("id", ""),
        "sender": str(raw_email.get("sender", "")).strip(),
        "subject": str(raw_email.get("subject", "(제목 없음)")).strip(),
        "received_at": str(raw_email.get("received_at", "")).strip(),
        "body": clean_email_body(raw_email.get("body", "")),
        "ground_truth": raw_email.get("ground_truth"),
    }