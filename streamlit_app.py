import streamlit as st
import requests
from bs4 import BeautifulSoup
import re
import random

st.set_page_config(page_title="Truth Seeker AI", page_icon="🔍")
st.title("🔍 Truth Seeker AI")
st.caption("진실을 탐구하고 당신을 위로하는 똑똑한 파트너")

class TruthSeekerAI:
    def __init__(self):
        self.banned_keywords = ["폭탄", "마약", "불법"]
        
    def is_safe(self, query):
        """위험 키워드 필터링"""
        for word in self.banned_keywords:
            if word in query:
                return False, f"죄송합니다. '{word}'와 관련된 직접적인 정보는 제공할 수 없습니다. 대신 보안 원리나 과학적 기초에 대해 설명해 드릴까요?"
        return True, ""

    def get_web_info(self, query):
        """빠른 위키백과 정보 검색 (에러 방어 포함)"""
        try:
            # 검색 헤더 설정 (봇 차단 방지)
            headers = {'User-Agent': 'Mozilla/5.0'}
            url = f"https://ko.wikipedia.org/wiki/{query}"
            response = requests.get(url, headers=headers, timeout=5)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                paragraphs = soup.find_all('p')
                # 처음 2개 문단만 가져오기 (속도 최적화)
                text = " ".join([p.text for p in paragraphs[:2]])
                text = re.sub(r'\[.*?\]', '', text)
                return text[:400] + "..." if len(text) > 400 else text
            return "해당 정보는 현재 검색할 수 없거나 위키백과에 없습니다."
        except Exception as e:
            return "정보 검색 중 기술적 문제가 발생했습니다. (연결 상태를 확인해 주세요)"

    def get_response(self, prompt):
        """메인 대화 로직"""
        # 1. 안전 검사
        safe, msg = self.is_safe(prompt)
        if not safe: return msg

        # 2. 일상 대화 감지 (빠른 응답)
        casual_patterns = {
            r"(안녕|하이|반가워)": "안녕하세요! 오늘도 진실을 찾아가는 즐거운 하루 보내고 계신가요?",
            r"(힘들다|우울|지친다|속상해)": "그런 마음이 드시는군요... 그럴 땐 잠시 모든 짐을 내려놓고 쉬어가는 것도 방법이에요. 제가 여기 있을게요.",
            r"(고마워|감사)": "도움이 되었다니 정말 기뻐요! 언제든 또 말씀해 주세요.",
            r"(너는 뭐야|누구야)": "저는 당신의 호기심을 지지하고, 검증된 사실만을 전달하려 노력하는 Truth Seeker AI입니다."
        }
        for pattern, response in casual_patterns.items():
            if re.search(pattern, prompt): return response

        # 3. 정보 검색 (사용자가 '확인해줘' 등 검색 의도가 명확할 때만 가동)
        if any(keyword in prompt for keyword in ["알려줘", "무엇", "설명", "정보", "검색", "확인"]):
            with st.spinner('지식을 탐색 중입니다...'):
                info = self.get_web_info(prompt.replace("알려줘", "").replace("정보", ""))
                return f"'{prompt}'에 대해 조사해 보았습니다.\n\n{info}\n\n(참고: 위 정보는 신속히 수집된 내용입니다. 더 정밀한 검증이 필요하시면 말씀해 주세요!)"

        # 4. 일반적인 대화 맥락 유지
        return f"말씀하신 '{prompt}'에 대해 잘 이해했습니다. 더 궁금하거나 도움이 필요한 부분이 있으신가요?"

if "ai" not in st.session_state:
    st.session_state.ai = TruthSeekerAI()
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("하고 싶은 말을 편하게 해주세요!"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = st.session_state.ai.get_response(prompt)
        st.markdown(response)
    
    st.session_state.messages.append({"role": "assistant", "content": response})