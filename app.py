import streamlit as st


st.set_page_config(page_title="WHEN 2 MEET", page_icon="🗓️", layout="wide")

DAYS = ["월", "화", "수", "목", "금", "토", "일"]
SLOTS = [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]
DAY_LABELS = [f"{d}요일" for d in DAYS]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans','Noto Sans KR',sans-serif;}
.stApp {background:linear-gradient(145deg,#f8f8ff 0%,#f6f4ff 48%,#fff8f5 100%);}
.block-container {max-width:1180px;padding-top:2.2rem;padding-bottom:3rem;}
.hero {padding:28px 32px;border:1px solid #ebe8fa;border-radius:24px;background:rgba(255,255,255,.82);box-shadow:0 12px 40px #3020600d;margin-bottom:22px;}
.eyebrow {color:#7665c9;font-weight:800;font-size:12px;letter-spacing:.14em;text-transform:uppercase;}
.hero h1 {font-size:42px;letter-spacing:-.05em;margin:5px 0 2px;color:#24213a;}
.hero p {margin:0;color:#77738a;font-size:15px;}
.section-title {font-size:22px;font-weight:800;color:#29253c;margin:10px 0 2px;}
.subtle {color:#858197;font-size:13px;margin-bottom:14px;}
.person-card {background:#fff;border:1px solid #ebe8f4;border-radius:18px;padding:18px 20px;margin:8px 0;}
.result-card {background:linear-gradient(135deg,#f0edff,#fff1ec);border:1px solid #e5ddff;border-radius:22px;padding:24px;margin:12px 0;}
.result-card h3 {margin:0 0 5px;color:#4b3e99;font-size:20px;}
.result-card p {margin:0;color:#625d75;}
.stButton>button {border-radius:12px;border:1px solid #e6e1f3;font-weight:700;}
[data-testid="stMetric"] {background:white;border:1px solid #ebe8f4;padding:16px;border-radius:16px;}
div[data-testid="stDataFrame"] {border-radius:14px;overflow:hidden;}
</style>
<div class="hero"><div class="eyebrow">A little less scheduling, a little more meeting</div><h1>WHEN 2 MEET <span style="font-size:30px">🗓️</span></h1><p>우리 언제 만날까요? 각자의 시간을 표시하면 모두가 만날 수 있는 시간을 찾아드려요.</p></div>
""", unsafe_allow_html=True)

if "people" not in st.session_state:
    st.session_state.people = [{"name": "나", "busy": set(), "sleep": set()}]

people = st.session_state.people

with st.sidebar:
    st.markdown("### 👥 함께 일정 짜기")
    st.caption("한 컴퓨터에서 한 명씩 입력하면 돼요.")
    for i, person in enumerate(people):
        c1, c2 = st.columns([4, 1])
        with c1:
            person["name"] = st.text_input("이름", person["name"], key=f"name_{i}", label_visibility="collapsed", placeholder="이름")
        with c2:
            if len(people) > 1 and st.button("✕", key=f"remove_{i}", help="이 사람 삭제"):
                people.pop(i)
                st.rerun()
    if st.button("＋ 사람 추가", use_container_width=True):
        people.append({"name": f"친구 {len(people)}", "busy": set(), "sleep": set()})
        st.rerun()
    st.divider()
    st.markdown("### 🔎 만남 조건")
    duration = st.select_slider("최소 만남 시간", options=[30, 60, 90, 120, 150, 180, 240], value=60, format_func=lambda x: f"{x//60}시간" + (f" {x%60}분" if x%60 else ""))
    st.caption("일정은 이 브라우저 탭에서만 유지돼요. 새로고침하면 초기화됩니다.")

tab_edit, tab_result = st.tabs(["✍️ 일정 입력", "✨ 만날 시간 찾기"])
with tab_edit:
    st.markdown('<div class="section-title">이번 주 내 시간표</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtle">사람을 선택하고 요일/시간 칸을 눌러 바쁜 시간과 수면 시간을 표시해 주세요. 30분 단위로 가볍게 입력할 수 있어요.</div>', unsafe_allow_html=True)
    selected_name = st.selectbox("일정을 입력할 사람", options=list(range(len(people))), format_func=lambda i: people[i]["name"], label_visibility="collapsed")
    person = people[selected_name]
    mode = st.radio("표시할 내용", ["바쁜 시간", "수면 시간"], horizontal=True, label_visibility="collapsed")
    target = person["busy"] if mode == "바쁜 시간" else person["sleep"]
    st.caption("💤 잠자는 시간도 표시하면 만남 가능 시간에서 자동으로 제외돼요." if mode == "수면 시간" else "🟣 수업, 근무, 약속처럼 만날 수 없는 시간을 선택하세요.")
    values = {"시간": SLOTS}
    for day in DAYS:
        values[day] = [slot in target for slot in SLOTS]
    edited = st.data_editor(
        values,
        hide_index=True,
        use_container_width=True,
        height=520,
        column_config={
            "시간": st.column_config.TextColumn("시간", disabled=True, width="small"),
            **{d: st.column_config.CheckboxColumn(f"{d}요일", help="체크하여 시간 표시", default=False) for d in DAYS},
        },
        key=f"grid_{selected_name}_{mode}",
    )
    target.clear()
    for day in DAYS:
        for idx, marked in enumerate(edited[day]):
            if marked:
                target.add((day, idx))
    st.caption("요일별 체크박스를 누르면 해당 시간대가 표시돼요. 30분 단위로 입력할 수 있어요.")

with tab_result:
    st.markdown('<div class="section-title">모두가 만날 수 있는 시간</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtle">모든 사람의 바쁜 시간과 수면 시간을 제외하고, 선택한 최소 시간 이상 이어지는 구간을 찾아요.</div>', unsafe_allow_html=True)
    possible = []
    for day in DAYS:
        common = []
        for idx in range(len(SLOTS)):
            unavailable = any((day, idx) in p["busy"] or (day, idx) in p["sleep"] for p in people)
            common.append(not unavailable)
        idx = 0
        while idx < len(common):
            if common[idx]:
                start = idx
                while idx < len(common) and common[idx]:
                    idx += 1
                if (idx - start) * 30 >= duration:
                    possible.append((day, SLOTS[start], SLOTS[idx] if idx < len(SLOTS) else "24:00", (idx-start)*30))
            else:
                idx += 1
    if possible:
        st.markdown(f'<div class="result-card"><h3>🎉 {len(possible)}개의 만남 가능 시간!</h3><p>{", ".join(p["name"] for p in people)} 모두 시간이 맞아요. 마음에 드는 시간을 골라보세요.</p></div>', unsafe_allow_html=True)
        for day, start, end, mins in possible:
            end_display = "다음 날 00:00" if end == "24:00" else end
            with st.container(border=True):
                left, right = st.columns([4, 1])
                left.markdown(f"**{day}요일**　{start} — {end_display}")
                left.caption(f"연속 {mins//60}시간" + (f" {mins%60}분" if mins%60 else ""))
                right.success("만날 수 있어요!")
    else:
        st.markdown('<div class="result-card"><h3>🥺 이번 주엔 시간이 안 맞아요</h3><p>못 만나요 힝… 최소 만남 시간을 줄이거나 일정표를 다시 확인해 보세요.</p></div>', unsafe_allow_html=True)
    with st.expander("입력한 일정 요약"):
        for p in people:
            busy = len(p["busy"]) + len(p["sleep"])
            st.write(f"**{p['name']}** · 바쁜 시간 {len(p['busy'])}칸 · 수면 {len(p['sleep'])}칸")

st.divider()
st.caption("WHEN 2 MEET · 일정 데이터는 서버에 저장되지 않습니다. 함께 화면을 보며 입력하는 간편 일정 도우미예요.")
