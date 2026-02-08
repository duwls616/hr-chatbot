from fastapi import APIRouter
from pydantic import BaseModel # 요청 본문을 위한 Pydantic 모델 임포트
from app.services.embedding_chroma import get_embedding
from app.services.chat import chat_invoke
from app.services.rag_with_search import get_retrieved_answer
from app.agent.chatbot_agent import get_chatbot_response # 새로 추가된 챗봇 에이전트 임포트

router = APIRouter(prefix="/chat")

# 챗봇 요청 본문을 위한 Pydantic 모델 정의
class ChatbotRequest(BaseModel):
    query: str

@router.get("/")
def chat_api(q: str):
    return chat_invoke(q)

@router.get("/embedding")
def embedding_api():
    return get_embedding()

@router.get("/search")
def search_api(q: str):
    return get_retrieved_answer(q)

@router.post("/chatbot")
async def chatbot_api(request: ChatbotRequest):
    """
    챗봇 에이전트와 상호작용하기 위한 엔드포인트입니다.
    사용자 쿼리를 받아 에이전트의 응답을 반환합니다.
    """
    response = get_chatbot_response(request.query)
    return {"response": response}

