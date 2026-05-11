import streamlit as st
from openai import OpenAI

# ── 페이지 설정 ──────────────────────────────────────────────
st.set_page_config(
    page_title="✈️ 여행 AI 어시스턴트",
    page_icon="🌍",
    layout="centered",
)

# ── 커스텀 CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Lato:wght@300;400;700&display=swap');

/* 전체 배경 */
.stApp {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    font-family: 'Lato', sans-serif;
}

/* 메인 컨테이너 */
.block-container {
    padding-top: 2rem;
    max-width: 780px;
}

/* 타이틀 */
h1 {
    font-family: 'Playfair Display', serif !important;
    color: #f0e6d3 !important;
    text-align: center;
    font-size: 2.6rem !important;
    letter-spacing: 1px;
    margin-bottom: 0 !important;
}

/* 부제목 */
.subtitle {
    text-align: center;
    color: #a8c5da;
    font-size: 0.95rem;
    margin-top: 0.3rem;
    margin-bottom: 1.5rem;
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* 구분선 */
hr {
    border-color: rgba(255,255,255,0.1) !important;
}

/* API 키 입력 박스 */
.stTextInput > div > div > input {
    background-color: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    border-radius: 12px !important;
    color: #f0e6d3 !important;
    padding: 0.6rem 1rem !important;
}
.stTextInput label {
    color: #a8c5da !important;
    font-size: 0.85rem !important;
    letter-spacing: 1px;
}

/* 정보 메시지 */
.stAlert {
    background-color: rgba(168, 197, 218, 0.1) !important;
    border: 1px solid rgba(168, 197, 218, 0.3) !important;
    border-radius: 12px !important;
    color: #a8c5da !important;
}

/* 채팅 메시지 - 사용자 */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: rgba(240, 230, 211, 0.08) !important;
    border-radius: 16px !important;
    border: 1px solid rgba(240, 230, 211, 0.15) !important;
    padding: 1rem !important;
    margin-bottom: 0.8rem !important;
}

/* 채팅 메시지 - 어시스턴트 */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background: rgba(44, 83, 100, 0.4) !important;
    border-radius: 16px !important;
    border: 1px solid rgba(168, 197, 218, 0.2) !important;
    padding: 1rem !important;
    margin-bottom: 0.8rem !important;
}

/* 채팅 텍스트 색상 */
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span {
    color: #f0e6d3 !important;
}

/* 채팅 입력창 */
[data-testid="stChatInput"] textarea {
    background-color: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(168, 197, 218, 0.3) !important;
    border-radius: 16px !important;
    color: #f0e6d3 !important;
    font-family: 'Lato', sans-serif !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: rgba(168, 197, 218, 0.5) !important;
}

/* 전송 버튼 */
[data-testid="stChatInput"] button {
    background-color: #e8a87c !important;
    border-radius: 12px !important;
    color: #0f2027 !important;
}

/* 빠른 질문 뱃지 */
.badge-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
    margin: 1rem 0 1.5rem 0;
}
.badge {
    background: rgba(168, 197, 218, 0.12);
    border: 1px solid rgba(168, 197, 218, 0.3);
    border-radius: 20px;
    padding: 6px 14px;
    color: #a8c5da;
    font-size: 0.82rem;
    letter-spacing: 0.5px;
}

/* 스크롤바 */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(168,197,218,0.3); border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ── 시스템 프롬프트 ───────────────────────────────────────────
SYSTEM_PROMPT = """
당신은 세계 각지의 여행 정보를 안내하는 전문 AI 여행 어시스턴트입니다.
이름은 '트래블리(Travely)'입니다.

다음 역할을 수행합니다:
- 여행지 추천 및 상세 소개 (명소, 음식, 문화, 날씨, 최적 여행 시기)
- 항공편, 숙소, 교통 정보 안내
- 예산별 여행 계획 수립
- 현지 팁 및 주의사항 제공
- 비자, 여권, 여행보험 등 실용 정보 안내
- 패킹 리스트 추천

항상 친절하고 열정적으로, 여행의 설렘을 전달하는 톤으로 답변하세요.
이모지를 적절히 활용해 답변을 생동감 있게 만들어주세요.
답변은 한국어로 합니다.
"""

# ── 헤더 ─────────────────────────────────────────────────────
st.markdown("# 🌍 트래블리")
st.markdown('<p class="subtitle">✦ AI 여행 어시스턴트 ✦</p>', unsafe_allow_html=True)
st.markdown("---")

# ── 빠른 질문 예시 ────────────────────────────────────────────
st.markdown("""
<div class="badge-container">
  <span class="badge">🗼 파리 3박 4일 코스</span>
  <span class="badge">🏝️ 발리 여행 팁</span>
  <span class="badge">🍜 베트남 음식 추천</span>
  <span class="badge">🎌 일본 벚꽃 시즌</span>
  <span class="badge">💰 유럽 저예산 여행</span>
  <span class="badge">🧳 장기여행 패킹리스트</span>
</div>
""", unsafe_allow_html=True)

# ── API 키 입력 ───────────────────────────────────────────────
openai_api_key = st.text_input("🔑  OpenAI API 키를 입력하세요", type="password")

if not openai_api_key:
    st.info("여행 플래닝을 시작하려면 OpenAI API 키를 입력해 주세요.", icon="✈️")
else:
    client = OpenAI(api_key=openai_api_key)

    # 세션 초기화
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # 대화 기록 표시
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # 첫 방문 시 웰컴 메시지
    if not st.session_state.messages:
        with st.chat_message("assistant"):
            st.markdown(
                "안녕하세요! 저는 **트래블리**입니다 🌏✨\n\n"
                "꿈꾸는 여행지가 있으신가요? 항공, 숙소, 일정, 맛집, 예산까지 "
                "무엇이든 도와드릴게요. 어디로 떠나고 싶으신가요? 🧳"
            )

    # 채팅 입력
    if prompt := st.chat_input("여행지, 일정, 예산 등 무엇이든 물어보세요 ✈️"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # API 호출 (시스템 프롬프트 포함)
        stream = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *[
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                ],
            ],
            stream=True,
        )

        with st.chat_message("assistant"):
            response = st.write_stream(stream)

        st.session_state.messages.append({"role": "assistant", "content": response})
