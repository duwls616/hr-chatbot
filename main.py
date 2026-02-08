from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routers import routers
from app.scheduler import start_scheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI 라이프스팬 컨텍스트 관리자입니다.
    애플리케이션 시작 및 종료 시 호출됩니다.
    """
    print("애플리케이션 시작: 스케줄러를 시작합니다...")
    start_scheduler()
    yield
    print("애플리케이션 종료: 스케줄러는 BackgroundScheduler에 의해 자동으로 중지됩니다.")

app = FastAPI(lifespan=lifespan)

app.include_router(routers.router)

@app.get("/")
async def root():
    return {"message": "HR 챗봇 API가 실행 중입니다!"}
