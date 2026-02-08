from langchain.tools import tool
from app.services.groupware_embedding_service import run_groupware_embedding_process
from app.scheduler import GROUPWARE_FOLDER_ID # 스케줄러에 설정된 폴더 ID를 사용합니다.
from app.services.rag_with_search import get_retrieved_answer # 새로 추가

@tool
def update_groupware_documents() -> str:
    """그룹웨어 문서를 최신 내용으로 업데이트하고 ChromaDB에 임베딩을 갱신합니다.
    사용자가 최신 정보를 요청하거나 문서 업데이트를 명시적으로 요청할 때 사용하세요.
    이 도구는 인자를 받지 않습니다.
    """
    return run_groupware_embedding_process(GROUPWARE_FOLDER_ID)

@tool
def retrieve_and_answer_with_rag(query: str) -> str:
    """사용자의 질문과 연관된 데이터를 ChromaDB에서 가져와 LLM에 함께 제공한 다음 답변을 얻습니다.
    HR 관련 질문에 답변하거나 지식 검색이 필요한 질문에 사용하세요.
    입력은 사용자 질문(문자열)이어야 합니다.
    """
    return get_retrieved_answer(query)

tools = [update_groupware_documents, retrieve_and_answer_with_rag]
