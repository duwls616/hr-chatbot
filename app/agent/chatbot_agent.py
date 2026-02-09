from langchain_openai import ChatOpenAI
from langchain import hub
from langchain.agents import create_agent
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import PromptTemplate

from app.agent.tools.groupware_tools import update_groupware_documents, retrieve_and_answer_with_rag

# tools 정의
tools = [update_groupware_documents, retrieve_and_answer_with_rag]

# LLM 초기화
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0) # gpt-4o-mini 또는 다른 적절한 모델 사용

# 사용자 정의 시스템 메시지
system_message = """당신은 HR 챗봇입니다. 사용자 질문에 답변하고, 필요한 경우 도구를 사용합니다.
"""

# 에이전트 생성
agent = create_agent(llm, tools, system_message)

def get_chatbot_response(user_query: str) -> str:
    """
    챗봇 에이전트를 실행하여 사용자 쿼리에 대한 응답을 생성합니다.
    """
    try:
        # 에이전트 실행
        response = agent.invoke({"messages": user_query}) # Use agent.invoke
        return response["output"]
    except Exception as e:
        return f"죄송합니다. 챗봇 처리 중 오류가 발생했습니다: {e}"

if __name__ == "__main__":
    print("챗봇 에이전트 테스트 시작...")
    # 테스트 쿼리 1: 일반 질문
    print("\n--- 테스트 1: 일반 질문 ---")
    res1 = get_chatbot_response("안녕하세요, HR 관련 질문이 있어요.")
    print("에이전트 응답:", res1)

    # 테스트 2: 문서 업데이트 요청
    print("\n--- 테스트 2: 문서 업데이트 요청 ---")
    res2 = get_chatbot_response("최신 문서로 업데이트 해주세요.")
    print("에이전트 응답:", res2)

    # 테스트 3: 문서 갱신 요청
    print("\n--- 테스트 3: 문서 갱신 요청 ---")
    res3 = get_chatbot_response("문서 갱신해줘.")
    print("에이전트 응답:", res3)

    # 테스트 4: RAG 질문
    print("\n--- 테스트 4: RAG 질문 ---")
    res4 = get_chatbot_response("소득세 관련 질문이 있어요.")
    print("에이전트 응답:", res4)

    print("\n--- 챗봇 에이전트 테스트 완료 ---")