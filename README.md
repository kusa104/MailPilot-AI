# MailPilot AI

교육·연구 및 사업 운영 이메일을 자동으로 분류·요약하고, 마감 기한·필요 조치·회신 초안을 생성하는 지능형 이메일 트리아지(Triage) 시스템입니다.

## 주요 기능
- **HTML/텍스트 전처리 (`src/email_parser.py`)**: 불필요한 태그 제거 및 본문 길이 정규화
- **구조화 분석 (`src/llm_analyzer.py`)**: Pydantic 스키마 기반 4단계 중요도(`긴급`, `중요`, `일반`, `낮음`) 및 8개 업무 유형 분류, 요약, 마감일 추출, 회신 초안 생성 (`DEMO` 모드 및 Gemini API 지원)
- **영속화 및 리포트 (`src/database.py`, `src/report_generator.py`)**: SQLite 저장 및 HTML 일일 리포트 생성
- **웹 대시보드 (`app.py`)**: Streamlit 기반 필터링, 상세 조회, 회신 초안 확인 및 리포트 생성

## 실행 방법

```bash
# 1. 가상환경 활성화 후 샘플 분석 및 HTML 리포트 생성 (DEMO 모드)
python main.py --mode DEMO

# 2. Streamlit 대시보드 실행
streamlit run app.py

# 3. 단위 테스트 실행
python -m pytest -v