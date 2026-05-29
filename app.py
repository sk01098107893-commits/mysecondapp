import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 페이지 기본 설정 및 디자인 (교사용 전문적인 톤 앤 매너)
st.set_page_config(
    page_title="수업 활동 점검 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS 스타일링 (교사 대시보드 컨셉: 블루, 그린, 오렌지 포인트)
st.markdown("""
    <style>
    .main { backgroundColor: #F8F9FA; }
    h1 { color: #1E3A8A; font-weight: 700; }
    h2, h3 { color: #0F172A; }
    .stMetric { background-color: #FFFFFF; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    div[data-testid="stMetricValue"] { color: #2563EB; }
    .warning-box { background-color: #FFF7ED; border-left: 5px solid #EA580C; padding: 15px; border-radius: 5px; color: #9A3412; }
    </style>
""", unsafe_index=True)

# 2. 사이드바 - 파일 업로드 및 설정
st.sidebar.title("🛠️ 대시보드 설정")
st.sidebar.markdown("---")

# 개인정보 보호 및 안전 원칙 안내
st.sidebar.info("🔒 **보안 안내**\n본 앱은 서버에 데이터를 저장하지 않고 브라우저 메모리상에서만 처리됩니다. 민감한 개인정보가 포함된 파일은 업로드에 유의해 주세요.")

uploaded_file = st.sidebar.file_uploader("학생 활동 결과 CSV 파일을 업로드하세요", type=["csv"])

# 개인정보 보호 옵션 (학생 이름 숨기기 수치화)
mask_name = st.sidebar.checkbox("🔒 학생 이름 숨기기 (student_id만 표시)", value=False)

st.sidebar.markdown("---")
st.sidebar.caption("💡 향후 추가 예정: 여러 차시 비교 기능, 요약 문장 다운로드")

# 3. 메인 화면 레이아웃
st.title("📊 수업 활동 점검 대시보드")
st.markdown("학생들의 모둠별 참여도와 미제출 현황을 직관적으로 확인하고 피드백을 준비하세요.")
st.markdown("---")

if uploaded_file is not None:
    # 데이터 로드 (인코딩 에러 방지 처리)
    try:
        df = pd.read_csv(uploaded_file, encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(uploaded_file, encoding='cp949')
    
    # 데이터 전처리 및 이름 마스킹 옵션 적용
    if mask_name:
        if '이름' in df.columns:
            df['이름'] = df['학번'].astype(str) + " (비공개)"
            
    # 필수 열 존재 여부 체크
    required_cols = ['학번', '이름', '반', '모둠', '점수', '제출여부']
    missing_cols = [col for col in required_cols if col not in df.columns]
    
    if missing_cols:
        st.error(f"⚠️ CSV 파일에 다음 열이 부족합니다: {', '.join(missing_cols)}. 파일을 확인해 주세요.")
    else:
        # 4. 필터 기능 (반 / 모둠 선택)
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            all_classes = ["전체"] + sorted(list(df['반'].unique()))
            selected_class = st.selectbox("🏫 반 선택", all_classes)
        with col_f2:
            all_teams = ["전체"] + sorted(list(df['모둠'].unique()))
            selected_team = st.selectbox("👥 모둠 선택", all_teams)
            
        # 필터링 적용
        filtered_df = df.copy()
        if selected_class != "전체":
            filtered_df = filtered_df[filtered_df['반'] == selected_class]
        if selected_team != "전체":
            filtered_df = filtered_df[filtered_df['모둠'] == selected_team]
            
        # 5. 핵심 지표 (Metrics) 표시
        total_students = len(filtered_df)
        submitted_students = len(filtered_df[filtered_df['제출여부'] == '제출'])
        unsubmitted_students = total_students - submitted_students
        
        submission_rate = (submitted_students / total_students * 100) if total_students > 0 else 0
        avg_score = filtered_df['점수'].mean() if submitted_students > 0 else 0
        
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        with m_col1:
            st.metric(label="📊 총원", value=f"{total_students} 명")
        with m_col2:
            st.metric(label="✅ 제출률", value=f"{submission_rate:.1f} %")
        with m_col3:
            st.metric(label="💯 평균 점수", value=f"{avg_score:.1f} 점")
        with m_col4:
            # 미제출자가 있을 경우 주황색 경고 느낌을 주기 위해 가독성 확보
            st.metric(label="⚠️ 미제출 수", value=f"{unsubmitted_students} 명")
            
        st.markdown("---")
        
        # 6. 시각화 및 상세 명단 (2단 레이아웃)
        chart_col, list_col = st.columns([3, 2])
        
        with chart_col:
            st.subheader("👥 모둠별 평균 점수 및 제출 현황")
            
            # 모둠별 데이터 집계
            team_summary = filtered_df.groupby('모둠').agg(
                평균점수=('점수', 'mean'),
                제출자수=('제출여부', lambda x: (x == '제출').sum())
            ).reset_index()
            
            # Plotly 막대그래프 (전문적인 블루/그린 톤 적용)
            fig = px.bar(
                team_summary, 
                x='모둠', 
                y='평균점수',
                text_auto='.1f',
                title="모둠별 활동 평균 점수",
                labels={'평균점수': '평균 점수 (점)', '모둠': '모둠 명'},
                color_discrete_sequence=['#2563EB'] # 메인 블루
            )
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
            
        with list_col:
            st.subheader("🚨 집중 피드백 대상자 명단")
            
            # 미제출 학생 필터링
            unsubmitted_list = filtered_df[filtered_df['제출여부'] == '미제출'][['반', '모둠', '학번', '이름']]
            
            if not unsubmitted_list.empty:
                st.markdown(
                    f"<div class='warning-box'><strong>미제출 학생이 {len(unsubmitted_list)}명 있습니다.</strong><br>수업 후 즉시 확인 및 독려가 필요합니다.</div>", 
                    unsafe_allow_html=True
                )
                st.dataframe(unsubmitted_list, use_container_width=True, hide_index=True)
            else:
                st.success("🎉 모든 학생이 과제를 제출했습니다!")
                
            # 추가로 보완이 필요한 학생 (예: 점수가 60점 미만인 학생)
            low_score_list = filtered_df[(filtered_df['제출여부'] == '제출') & (filtered_df['점수'] < 60)][['반', '모둠', '학번', '이름', '점수']]
            if not low_score_list.empty:
                st.markdown("💡 **추가 피드백 필요 대상 (60점 미만)**")
                st.dataframe(low_score_list, use_container_width=True, hide_index=True)

        st.markdown("---")
        
        # 7. 회의용 요약 기능 (User Journey 5단계)
        st.subheader("📝 교과협의회 및 회의용 요약 브리핑")
        
        # 동적 요약 텍스트 생성
        summary_text = f"""[수업 활동 점검 브리핑]
- 대상 학급: {selected_class if selected_class != '전체' else '전체 학급'}, {selected_team if selected_team != '전체' else '전체 모둠'}
- 총 제출률은 {submission_rate:.1f}% 이며, 평균 점수는 {avg_score:.1f}점입니다.
- 현재 미제출 학생은 총 {unsubmitted_students}명입니다.
- 모둠별 분석 결과, 가장 보완이 필요한 모둠에 대한 확인 및 미제출자 중심의 방과 후 피드백을 진행할 예정입니다."""

        st.text_area("아래 내용을 복사하여 회의록이나 보고서에 활용하세요.", value=summary_text, height=150)
        
        if st.button("💾 요약본 텍스트 다운로드"):
            st.download_button(
                label="클릭하여 파일 다운로드",
                data=summary_text,
                file_name=f"수업활동_요약_{selected_class}.txt",
                mime="text/plain"
            )

else:
    # 최초 접속 시 안내 화면 (Clean UI)
    st.info("👋 안녕하세요, 선생님! 좌측 사이드바에서 학생들의 활동 결과 CSV 파일을 업로드해 주세요.")
    
    # 샘플 데이터 가이드 다운로드 제공 가능 영역
    st.markdown("""
        ### 📋 올바른 CSV 예시 형태
        파일을 업로드하기 전, 아래와 같은 열 구조를 가지고 있는지 확인해 주세요.
    """)
    sample_data = pd.DataFrame({
        '학번': [10101, 10102, 10103],
        '이름': ['홍길동', '김철수', '이영희'],
        '반': ['1반', '1반', '1반'],
        '모둠': ['1모둠', '1모둠', '2모둠'],
        '점수': [85, None, 92],
        '제출여부': ['제출', '미제출', '제출']
    })
    st.table(sample_data)
