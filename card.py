import streamlit as st
import json
import os

# ==========================================
# 📁 데이터 저장/로드 관련 함수 (JSON 파일 사용)
# ==========================================
DATA_FILE = "cards.json"

def load_cards():
    """저장된 카드 리스트를 불러옵니다."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        # 파일이 없으면 기본 예시 카드 반환
        return [
            {"name": "신한 딥드림", "target": 300000},
            {"name": "삼성 탭탭오", "target": 500000}
        ]

def save_cards(cards):
    """카드 리스트를 파일에 저장합니다."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=4)

# ==========================================
# 🖥️ 메인 앱 코드
# ==========================================
def main():
    st.set_page_config(page_title="나만의 카드 매니저", page_icon="💳", layout="centered")
    
    # 세션 상태에 카드 데이터 로드
    if 'my_cards' not in st.session_state:
        st.session_state['my_cards'] = load_cards()

    st.title("💳 나만의 카드 실적 매니저")

    # 탭 분리: 실적 계산 / 카드 관리
    tab1, tab2 = st.tabs(["📊 실적 계산", "⚙️ 내 카드 리스트"])

    # -------------------------------------------------------
    # [탭 1] 실적 계산 대시보드
    # -------------------------------------------------------
    with tab1:
        st.markdown("### 📝 이번 달 실적 현황")
        
        if not st.session_state['my_cards']:
            st.warning("등록된 카드가 없습니다. '내 카드 리스트' 탭에서 카드를 추가해주세요.")
        else:
            total_target = 0
            total_current = 0
            
            # 카드별 입력 및 현황
            for index, card in enumerate(st.session_state['my_cards']):
                with st.container(): # 카드별 구역 구분
                    c1, c2 = st.columns([1, 2])
                    
                    with c1:
                        st.write(f"**💳 {card['name']}**")
                        st.caption(f"목표: {card['target']:,}원")
                    
                    with c2:
                        # 현재 사용금액 입력
                        val = st.number_input(
                            f"{card['name']} 사용금액", 
                            min_value=0, 
                            step=10000, 
                            key=f"input_{index}",
                            label_visibility="collapsed" # 라벨 숨김 (깔끔하게)
                        )
                    
                    # 계산 및 그래프
                    remaining = card['target'] - val
                    progress = min(val / card['target'], 1.0) if card['target'] > 0 else 0
                    
                    total_target += card['target']
                    total_current += val

                    if remaining <= 0:
                        st.progress(1.0)
                        st.success(f"🎉 달성 완료! ({abs(remaining):,}원 초과)")
                    else:
                        st.progress(progress)
                        st.caption(f"🔥 남은 금액: **{remaining:,}원**")
                    
                    st.markdown("---") # 구분선

            # 전체 요약
            st.info(f"💰 **전체 목표:** {total_target:,}원  |  💸 **현재 사용:** {total_current:,}원")

    # -------------------------------------------------------
    # [탭 2] 카드 관리 (추가/삭제)
    # -------------------------------------------------------
    with tab2:
        st.markdown("### ➕ 카드 추가하기")
        
        # 카드 추가 폼 (Form을 쓰면 엔터나 버튼 클릭시 한 번에 처리됨)
        with st.form("add_card_form", clear_on_submit=True):
            col_name, col_target = st.columns([2, 1])
            with col_name:
                new_name = st.text_input("카드 이름", placeholder="예: 현대 M카드")
            with col_target:
                new_target = st.number_input("목표 실적(원)", min_value=0, step=10000, value=300000)
            
            submitted = st.form_submit_button("카드 저장")
            
            if submitted:
                if new_name:
                    # 리스트에 추가하고 저장
                    new_card = {"name": new_name, "target": new_target}
                    st.session_state['my_cards'].append(new_card)
                    save_cards(st.session_state['my_cards'])
                    st.success(f"'{new_name}' 카드가 추가되었습니다!")
                    st.rerun() # 화면 새로고침
                else:
                    st.error("카드 이름을 입력해주세요.")

        st.markdown("### 🗑️ 등록된 카드 목록")
        
        # 삭제 기능이 있는 리스트
        if len(st.session_state['my_cards']) > 0:
            for i, card in enumerate(st.session_state['my_cards']):
                cols = st.columns([3, 2, 1])
                cols[0].write(f"**{card['name']}**")
                cols[1].write(f"목표: {card['target']:,}원")
                
                # 삭제 버튼
                if cols[2].button("삭제", key=f"del_{i}"):
                    del st.session_state['my_cards'][i]
                    save_cards(st.session_state['my_cards']) # 변경사항 파일 저장
                    st.rerun() # 화면 새로고침
        else:
            st.write("등록된 카드가 없습니다.")

if __name__ == "__main__":
    main()
