import streamlit as st
import pandas as pd
import os
from datetime import datetime

# ---------------------------------------------------------
# 1. 초기 설정 및 데이터 관리 함수
# ---------------------------------------------------------
DATA_FILE = 'student_records.csv'

# 데이터 불러오기
def load_data():
    if not os.path.exists(DATA_FILE):
        # 파일이 없으면 빈 데이터프레임 생성 (컬럼 설정)
        df = pd.DataFrame(columns=['시간', '학생이름', '활동제목', '컴퓨팅사고과정', '성찰', '교사피드백'])
        df.to_csv(DATA_FILE, index=False)
        return df
    return pd.read_csv(DATA_FILE)

# 데이터 저장하기
def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# 페이지 기본 설정
st.set_page_config(page_title="학생 프로젝트 기록 시스템", layout="wide")

# ---------------------------------------------------------
# 2. 사이드바 (교사 제어 패널)
# ---------------------------------------------------------
with st.sidebar:
    st.header("👨‍🏫 교사 제어 패널")
    
    # 비밀번호 기능 (선택사항) 대신 간단한 토글 스위치
    example_mode = st.toggle("💡 예시 제시 모드 (ON/OFF)", value=False)
    
    st.markdown("---")
    st.info("학생들이 입력을 마치면 '기록 보기' 탭에서 피드백을 입력하고 인쇄할 수 있습니다.")

# ---------------------------------------------------------
# 3. 메인 화면 구성 (탭)
# ---------------------------------------------------------
tab1, tab2 = st.tabs(["📝 프로젝트 과정 입력", "🗂 기록 보기 및 피드백"])

# =========================================================
# [Tab 1] 학생 입력 화면
# =========================================================
with tab1:
    st.title("학습 활동 과정 기록")
    
    with st.form("input_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("학생 이름", placeholder="이름을 입력하세요")
        with col2:
            activity = st.selectbox("활동 제목", 
                                  ["활동을 선택하세요", "엔트리 게임 만들기", "파이썬 데이터 분석", "아두이노 신호등 제작"])
        
        # 교사가 예시 모드를 켰을 때만 보이는 구역
        if example_mode and activity != "활동을 선택하세요":
            with st.container():
                st.markdown("#### 💡 입력 도우미")
                if activity == "엔트리 게임 만들기":
                    st.info("**예시)** [분해] 게임을 시작, 플레이, 종료 장면으로 나누었다. [알고리즘] 점수 변수가 10이 되면 성공 신호를 보낸다.")
                elif activity == "파이썬 데이터 분석":
                    st.info("**예시)** [추상화] 불필요한 날짜 데이터를 지우고 기온만 남겼다. [패턴인식] 여름마다 온도가 올라가는 그래프 모양을 찾았다.")
                elif activity == "아두이노 신호등 제작":
                    st.info("**예시)** [알고리즘] 빨강(3초)-노랑(1초)-초록(3초) 순서로 켜지도록 반복문을 구성했다.")
        
        ct_process = st.text_area("컴퓨팅 사고 과정 (분해, 패턴인식, 추상화, 알고리즘)", 
                                height=150, placeholder="문제를 해결하기 위해 어떤 과정을 거쳤나요?")
        
        reflection = st.text_area("성찰 (배운 점, 어려웠던 점)", 
                                height=100, placeholder="이번 활동을 통해 느낀 점을 적어주세요.")
        
        submitted = st.form_submit_button("제출하기")
        
        if submitted:
            if name and activity != "활동을 선택하세요":
                new_data = {
                    '시간': datetime.now().strftime("%Y-%m-%d %H:%M"),
                    '학생이름': name,
                    '활동제목': activity,
                    '컴퓨팅사고과정': ct_process,
                    '성찰': reflection,
                    '교사피드백': "" # 초기값 빈칸
                }
                df = load_data()
                df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
                save_data(df)
                st.success(f"{name} 학생의 기록이 저장되었습니다!")
            else:
                st.error("이름과 활동 제목을 정확히 입력해주세요.")

# =========================================================
# [Tab 2] 기록 보기 및 피드백 (출력용)
# =========================================================
with tab2:
    st.title("학생 포트폴리오 관리")
    
    # 검색 및 필터
    search_name = st.text_input("🔍 학생 이름 검색", placeholder="전체 보기는 비워두세요")
    
    # 인쇄 모드 토글 (화면을 단순하게 만듦)
    print_view = st.checkbox("🖨 인쇄용 보기 (이 체크박스를 켜고 브라우저 인쇄 [Ctrl+P]를 누르세요)")
    
    df = load_data()
    
    if search_name:
        df = df[df['학생이름'].str.contains(search_name)]
    
    # 최신순 정렬
    df = df.iloc[::-1]

    if df.empty:
        st.write("저장된 기록이 없습니다.")
    else:
        # 각 기록별 카드로 보여주기
        for index, row in df.iterrows():
            with st.container(border=True):
                # 헤더
                st.markdown(f"### 👤 {row['학생이름']} - {row['활동제목']}")
                st.caption(f"제출 시간: {row['시간']}")
                
                # 내용 표시
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("**💻 컴퓨팅 사고 과정**")
                    st.info(row['컴퓨팅사고과정'])
                with col_b:
                    st.markdown("**🤔 성찰**")
                    st.warning(row['성찰'])
                
                # 피드백 영역
                st.markdown("---")
                
                if print_view:
                    # 인쇄 모드일 때는 텍스트로만 표시
                    st.markdown("**👩‍🏫 선생님 피드백:**")
                    if row['교사피드백']:
                        st.markdown(f"> {row['교사피드백']}")
                    else:
                        st.markdown("(피드백이 아직 입력되지 않았습니다.)")
                else:
                    # 편집 모드일 때는 입력창 표시
                    new_feedback = st.text_area(f"피드백 입력 ({row['학생이름']} - {row['시간']})", 
                                              value=str(row['교사피드백']), 
                                              key=f"fb_{index}")
                    
                    if st.button("피드백 저장", key=f"btn_{index}"):
                        # 원본 데이터프레임의 해당 인덱스 업데이트 (역순 정렬 전 원래 인덱스 찾아야 함)
                        original_idx = index 
                        df.at[original_idx, '교사피드백'] = new_feedback
                        save_data(df)
                        st.toast("피드백이 저장되었습니다!", icon="✅")
                        st.rerun() # 화면 새로고침