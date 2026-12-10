import streamlit as st
import pandas as pd
from src.database import fetch_all_analyses, init_db
from src.report_generator import generate_html_report

st.set_page_config(page_title="MailPilot AI", page_icon="📧", layout="wide")
init_db()

st.title("📧 MailPilot AI — 지능형 이메일 분류 및 요약 대시보드")

items = fetch_all_analyses()
if not items:
    st.warning("저장된 분석 데이터가 없습니다. 먼저 `python main.py --mode DEMO`를 실행해 주세요.")
    st.stop()

df = pd.DataFrame(items)

# 상단 요약 지표
col1, col2, col3, col4 = st.columns(4)
col1.metric("전체 메일", f"{len(df)}건")
col2.metric("긴급", f"{(df['priority'] == '긴급').sum()}건")
col3.metric("중요", f"{(df['priority'] == '중요').sum()}건")
col4.metric("회신 필요", f"{df['reply_required'].sum()}건")

# 사이드바 필터
st.sidebar.header("필터")
priorities = ["전체", "긴급", "중요", "일반", "낮음"]
categories = ["전체"] + sorted(df["category"].dropna().unique().tolist())

sel_priority = st.sidebar.selectbox("중요도", priorities)
sel_category = st.sidebar.selectbox("업무 유형", categories)
only_reply = st.sidebar.checkbox("회신 필요 메일만 보기")

filtered = df.copy()
if sel_priority != "전체":
    filtered = filtered[filtered["priority"] == sel_priority]
if sel_category != "전체":
    filtered = filtered[filtered["category"] == sel_category]
if only_reply:
    filtered = filtered[filtered["reply_required"]]

# 리포트 생성 버튼
if st.sidebar.button("HTML 일일 리포트 생성"):
    out = generate_html_report(filtered.to_dict(orient="records"))
    st.sidebar.success(f"생성됨: {out}")

st.subheader(f"분석 결과 ({len(filtered)}건)")
display_cols = ["priority", "category", "subject", "sender", "summary", "deadline", "reply_required"]
st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

# 상세 보기 및 회신 초안
st.subheader("상세 내용 및 회신 초안")
for _, row in filtered.iterrows():
    label = f"[{row['priority']} | {row['category']}] {row['subject']} — {row['sender']}"
    with st.expander(label):
        st.write("**판단 근거:**", row["reason"])
        st.write("**핵심 요약:**", row["summary"])
        st.write("**마감 기한:**", row["deadline"] or "-")
        actions = row["action_required"] or []
        st.write("**필요 조치:**", ", ".join(actions) if actions else "-")
        if row["reply_required"]:
            st.text_area(
                "회신 초안",
                value=row["reply_draft"] or "",
                height=90,
                key=f"draft_{row['email_id']}",
            )