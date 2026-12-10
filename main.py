import argparse
import json
from src import config
from src.database import fetch_all_analyses, init_db, save_analysis
from src.email_parser import parse_email
from src.llm_analyzer import analyze_email
from src.report_generator import generate_html_report


def load_sample_emails() -> list[dict]:
    sample_path = config.DATA_DIR / "sample_emails.json"
    return json.loads(sample_path.read_text(encoding="utf-8"))


def run_pipeline(mode: str = "DEMO") -> None:
    init_db()
    raw_emails = load_sample_emails()

    for raw in raw_emails:
        parsed = parse_email(raw)
        analysis = analyze_email(parsed, mode=mode)
        save_analysis(parsed, analysis)

    all_items = fetch_all_analyses()
    report_path = generate_html_report(all_items)
    print(f"분석 완료: 총 {len(all_items)}건 저장됨")
    print(f"리포트 생성 완료: {report_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MailPilot AI Runner")
    parser.add_argument("--mode", default=config.EXECUTION_MODE, help="DEMO | SAMPLE | LIVE")
    args = parser.parse_args()
    run_pipeline(mode=args.mode)