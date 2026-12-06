import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="WHEN 2 MEET | 모두의 시간표",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* 전체 배경 및 폰트 여백 최적화 */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1100px;
    }
    /* 상단 배너 헤더 */
    .hero-box {
        background: linear-gradient(135deg, #4F46E5 0%, #3B82F6 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 14px rgba(59, 130, 246, 0.25);
    }
    .hero-title {
        font-size: 1.9rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-sub {
        font-size: 0.98rem;
        opacity: 0.92;
        margin-top: 0.4rem;
    }
    /* 요약 카드 */
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        text-align: center;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #64748B;
        font-weight: 600;
    }
    .metric-value {
        font-size: 1.4rem;
        font-weight: 800;
        color: #1E293B;
        margin-top: 0.2rem;
    }
    /* 추천 시간 배지 */
    .slot-badge {
        display: inline-block;
        background-color: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
        padding: 0.5rem 0.9rem;
        border-radius: 10px;
        font-weight: 700;
        margin: 0.25rem;
        font-size: 0.95rem;
    }
    /* 버튼 스타일 다듬기 */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
</style>
""", unsafe_allow_html=True)

DAYS = ["월", "화", "수", "목", "금", "토", "일"]
TIMES = [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]

def create_empty_schedule():
    # True = 가능 시간, False = 불가능(바쁜/수면) 시간 -> 기본값은 모두 가능(True)으로 시작해 바쁜 시간만 체크
    return pd.DataFrame(True, index=TIMES, columns=DAYS)

if "participants" not in st.session_state:
    st.session_state.participants = ["참여자 1", "참여자 2"]

if "schedules" not in st.session_state:
    st.session_state.schedules = {
        name: create_empty_schedule() for name in st.session_state.participants
    }

def sync_schedules():
    for name in st.session_state.participants:
        if name not in st.session_state.schedules:
            st.session_state.schedules[name] = create_empty_schedule()
    
    to_remove = [k for k in st.session_state.schedules if k not in st.session_state.participants]
    for k in to_remove:
        del st.session_state.schedules[k]

with st.sidebar:
    st.header("👥 참여자 및 조건 설정")
    st.caption("참여자 이름을 수정하거나 새 인원을 추가하세요.")

  
    new_name = st.text_input("새 참여자 이름 입력", placeholder="예: 김민수")
    if st.button("➕ 참여자 추가", use_container_width=True):
        clean_name = new_name.strip()
        if clean_name and clean_name not in st.session_state.participants:
            st.session_state.participants.append(clean_name)
            sync_schedules()
            st.rerun()
        elif clean_name in st.session_state.participants:
            st.warning("이미 등록된 이름입니다.")

    st.divider()

  
    updated_participants = []
    for idx, p_name in enumerate(st.session_state.participants):
        col1, col2 = st.columns([4, 1])
        with col1:
            edited = st.text_input(
                f"참여자 {idx+1}",
                value=p_name,
                key=f"name_input_{p_name}",
                label_visibility="collapsed"
            ).strip()
            final_name = edited if edited else p_name
            if final_name != p_name and final_name in st.session_state.schedules:
                st.warning("이미 사용 중인 이름입니다.")
                final_name = p_name
            # 이름이 변경된 경우 스케줄 데이터 이전
            if final_name != p_name and final_name not in st.session_state.schedules:
                st.session_state.schedules[final_name] = st.session_state.schedules.pop(p_name)
            updated_participants.append(final_name)
        with col2:
            if len(st.session_state.participants) > 1:
                if st.button("🗑️", key=f"del_{idx}", help="참여자 삭제"):
                    st.session_state.participants.pop(idx)
                    sync_schedules()
                    st.rerun()

    st.session_state.participants = list(dict.fromkeys(updated_participants))
    sync_schedules()

    st.divider()
    st.subheader("⏱️ 최소 만남 시간")
    min_duration_hours = st.select_slider(
        "연속으로 비어 있어야 하는 최소 시간",
        options=[0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0],
        value=1.0,
        format_func=lambda x: f"{x:.1f}시간 ({int(x*60)}분)"
    )
    min_slots = int(min_duration_hours * 2)


st.markdown("""
<div class="hero-box">
    <div class="hero-title">📅 WHEN 2 MEET</div>
    <div class="hero-sub">각자의 안 되는 시간(바쁜 시간·수면 시간)만 빠르게 제외하고, 모두가 만날 수 있는 최적의 시간을 찾아보세요.</div>
</div>
""", unsafe_allow_html=True)


tab1, tab2 = st.tabs(["📝 1. 내 일정 입력 (불가능 시간 제외)", "✨ 2. 만날 수 있는 시간 찾기"])

# ==========================================

# ==========================================
with tab1:
    sel_col1, sel_col2 = st.columns([1.2, 2])
    with sel_col1:
        selected_user = st.selectbox(
            "일정을 입력할 참여자 선택",
            options=st.session_state.participants,
            index=0
        )
    with sel_col2:
        st.info("💡 **체크(✅) = 만날 수 있는 시간** / **체크 해제(⬜) = 바쁜·수면 시간**\n\n일일이 한 칸씩 누르지 말고 아래 **빠른 일괄 설정 버튼**을 먼저 활용해 보세요!")

    df_current = st.session_state.schedules[selected_user].copy()

    # [UX 최적화] 원클릭 빠른 설정 프리셋 & 범위 일괄 적용
    with st.expander("⚡ 빠른 일괄 설정 (수면 시간 제외 / 요일별 일괄 처리)", expanded=True):
        p_col1, p_col2, p_col3, p_col4 = st.columns(4)
        with p_col1:
            if st.button("🌙 수면시간 제외 (00~08시)", use_container_width=True):
                sleep_times = [t for t in TIMES if int(t.split(":")[0]) < 8]
                df_current.loc[sleep_times, :] = False
                st.session_state.schedules[selected_user] = df_current
                st.rerun()
        with p_col2:
            if st.button("💼 평일 낮 제외 (월~금 09~18시)", use_container_width=True):
                work_times = [t for t in TIMES if 9 <= int(t.split(":")[0]) < 18]
                df_current.loc[work_times, ["월", "화", "수", "목", "금"]] = False
                st.session_state.schedules[selected_user] = df_current
                st.rerun()
        with p_col3:
            if st.button("✅ 전체 가능으로 초기화", use_container_width=True):
                st.session_state.schedules[selected_user] = create_empty_schedule()
                st.rerun()
        with p_col4:
            if st.button("🚫 전체 불가능으로 초기화", use_container_width=True):
                st.session_state.schedules[selected_user] = pd.DataFrame(False, index=TIMES, columns=DAYS)
                st.rerun()

        st.markdown("---")
        
        r_col1, r_col2, r_col3, r_col4, r_col5 = st.columns([1.5, 1, 1, 1.2, 1])
        with r_col1:
            target_days = st.multiselect("요일 선택", DAYS, default=["월", "수", "금"])
        with r_col2:
            start_t = st.selectbox("시작 시간", TIMES, index=18)  # 09:00
        with r_col3:
            end_t = st.selectbox("종료 시간", TIMES + ["24:00"], index=24)    # 12:00
        with r_col4:
            action_type = st.selectbox("변경 상태", ["불가능(바쁨) 처리", "가능 처리"])
        with r_col5:
            st.write("")
            st.write("")
            if st.button("적용", type="primary", use_container_width=True):
                if target_days:
                    s_idx = TIMES.index(start_t)
                    e_idx = 48 if end_t == "24:00" else TIMES.index(end_t)
                    if s_idx == e_idx:
                        st.warning("시작과 종료 시간을 다르게 선택해 주세요.")
                    else:
                        available = action_type == "가능 처리"
                        if s_idx < e_idx:
                            df_current.loc[TIMES[s_idx:e_idx], target_days] = available
                        else:
                            next_days = [DAYS[(DAYS.index(day) + 1) % 7] for day in target_days]
                            df_current.loc[TIMES[s_idx:], target_days] = available
                            df_current.loc[TIMES[:e_idx], next_days] = available
                        st.session_state.schedules[selected_user] = df_current
                        st.rerun()

    view_mode = st.radio(
        "표시할 시간대 범위",
        ["주요 활동 시간 (08:00 ~ 23:30)", "전체 24시간 (00:00 ~ 23:30)"],
        horizontal=True
    )
    visible_times = TIMES[16:] if "주요 활동" in view_mode else TIMES

    
    editor_key = f"grid_{selected_user}_{len(visible_times)}"

    def save_cells():
        schedule = st.session_state.schedules[selected_user]
        for row, changes in st.session_state[editor_key]["edited_rows"].items():
            for day, available in changes.items():
                schedule.at[visible_times[int(row)], day] = bool(available)

    st.data_editor(
        df_current.loc[visible_times],
        key=editor_key,
        on_change=save_cells,
        disabled=["_index"],
        use_container_width=True,
        height=520,
        column_config={
            day: st.column_config.CheckboxColumn(
                label=f"{day}요일",
                help=f"{day}요일 가능 여부 체크",
                default=True
            ) for day in DAYS
        }
    )

    
with tab2:
    num_people = len(st.session_state.participants)

    
    availability_count = pd.DataFrame(0, index=TIMES, columns=DAYS)
    for name in st.session_state.participants:
        availability_count += st.session_state.schedules[name].astype(int)

    
    all_free = (availability_count == num_people)

    
    recommended_blocks = []
    for day in DAYS:
        col_vals = all_free[day].values
        streak = 0
        start_idx = None
        for idx, is_ok in enumerate(col_vals):
            if is_ok:
                if streak == 0:
                    start_idx = idx
                streak += 1
            else:
                if streak >= min_slots:
                    end_hour_idx = idx
                    end_label = TIMES[end_hour_idx] if end_hour_idx < len(TIMES) else "24:00"
                    recommended_blocks.append((day, TIMES[start_idx], end_label, streak * 0.5))
                streak = 0
        if streak >= min_slots:
            recommended_blocks.append((day, TIMES[start_idx], "24:00", streak * 0.5))

    
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">총 참여 인원</div>
            <div class="metric-value">{num_people}명</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">조건 충족 추천 구간</div>
            <div class="metric-value">{len(recommended_blocks)}개</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">설정된 최소 만남 시간</div>
            <div class="metric-value">{min_duration_hours:.1f}시간</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.subheader("🎯 추천 만남 시간대 (전원 가능 & 최소 시간 충족)")

    if recommended_blocks:
        badges_html = ""
        for day, s_t, e_t, dur in recommended_blocks:
            badges_html += f'<span class="slot-badge">✅ {day}요일 {s_t} ~ {e_t} ({dur:.1f}시간)</span>'
        st.markdown(badges_html, unsafe_allow_html=True)
    else:
        st.warning(f"못 만나요 힝… 현재 모든 참여자({num_people}명)가 연속으로 {min_duration_hours:.1f}시간 이상 만날 수 있는 시간이 없습니다. 왼쪽 사이드바에서 최소 만남 시간을 줄이거나 일정을 조정해 보세요.")

    st.divider()
    st.subheader("🗓️ 주간 통합 가능 인원 히트맵 (08:00 ~ 23:30)")
    st.caption("진한 초록색일수록 많은 인원이 가능한 시간대입니다. (숫자 = 가능한 인원 수)")

    
    def highlight_availability(val):
        if val == num_people:
            return "background-color: #10B981; color: white; font-weight: bold;"
        elif val >= max(1, num_people - 1) and num_people > 1:
            return "background-color: #A7F3D0; color: #065F46;"
        elif val > 0:
            return "background-color: #FEF3C7; color: #92400E;"
        else:
            return "background-color: #F1F5F9; color: #94A3B8;"

    display_heatmap = availability_count.loc[TIMES[16:]]
    styled_df = display_heatmap.style.map(highlight_availability)
    st.dataframe(styled_df, use_container_width=True, height=550)
