from datetime import datetime
from pathlib import Path
from src import config


def generate_html_report(items: list[dict], output_path: Path | None = None) -> Path:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    target = output_path or (config.REPORTS_DIR / "daily_report.html")

    total = len(items)
    urgent = sum(1 for x in items if x.get("priority") == "긴급")
    important = sum(1 for x in items if x.get("priority") == "중요")
    need_reply = sum(1 for x in items if x.get("reply_required"))

    rows_html = []
    for x in items:
        actions = ", ".join(x.get("action_required") or []) or "-"
        deadline = x.get("deadline") or "-"
        draft = x.get("reply_draft") or "-"
        rows_html.append(
            f"""
            <tr>
              <td><strong>{x.get("priority", "")}</strong></td>
              <td>{x.get("category", "")}</td>
              <td>{x.get("subject", "")}<br><small>{x.get("sender", "")}</small></td>
              <td>{x.get("summary", "")}</td>
              <td>{deadline}</td>
              <td>{actions}</td>
              <td>{draft}</td>
            </tr>
            """
        )

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>MailPilot AI 일일 리포트</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 24px; color: #222; }}
  .summary {{ display: flex; gap: 16px; margin-bottom: 20px; }}
  .card {{ border: 1px solid #ddd; border-radius: 8px; padding: 12px 18px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; vertical-align: top; }}
  th {{ background: #f4f6f9; }}
</style>
</head>
<body>
  <h1>MailPilot AI 일일 요약 리포트</h1>
  <p>생성 시각: {now_str}</p>
  <div class="summary">
    <div class="card">전체 메일: <strong>{total}</strong>건</div>
    <div class="card">긴급: <strong>{urgent}</strong>건</div>
    <div class="card">중요: <strong>{important}</strong>건</div>
    <div class="card">회신 필요: <strong>{need_reply}</strong>건</div>
  </div>
  <table>
    <thead>
      <tr>
        <th>중요도</th><th>유형</th><th>제목/발신자</th><th>핵심 요약</th><th>기한</th><th>필요 조치</th><th>회신 초안</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows_html)}
    </tbody>
  </table>
</body>
</html>
"""
    target.write_text(html, encoding="utf-8")
    return target