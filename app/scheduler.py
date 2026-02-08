from apscheduler.schedulers.background import BackgroundScheduler
import time
import os
from datetime import datetime
from .services.groupware_embedding_service import run_groupware_embedding_process

# 처리할 폴더 ID를 구성합니다.
# 이는 단일 ID 또는 ID 목록일 수 있으며, 그룹웨어 API 구조 및 임베딩하려는 내용에 따라 달라집니다.
# 데모를 위해 플레이스홀더를 사용합니다.
# 실제 애플리케이션에서는 환경 변수나 구성 파일에서 로드하는 것을 고려하십시오.
GROUPWARE_FOLDER_ID = os.environ.get("GROUPWARE_FOLDER_ID", "your_actual_folder_id_here") # 중요: "your_actual_folder_id_here"를 실제 폴더 ID로 교체하거나 환경 변수를 설정하십시오.

def scheduled_embedding_job():
    """
    이 함수는 스케줄러에 의해 호출됩니다.
    그룹웨어 문서를 가져오고, 변환하고, 임베딩하고, 저장하는 과정을 총괄합니다.
    """
    print(f"[{datetime.now()}] 폴더 ID: {GROUPWARE_FOLDER_ID}에 대한 그룹웨어 임베딩 작업을 실행합니다.")
    try:
        run_groupware_embedding_process(GROUPWARE_FOLDER_ID)
    except Exception as e:
        print(f"[{datetime.now()}] 예약된 임베딩 작업 중 오류 발생: {e}")

def start_scheduler():
    """
    APScheduler를 초기화하고 시작합니다.
    """
    scheduler = BackgroundScheduler()

    # 작업을 매일 오전 1시에 실행하도록 예약합니다.
    # 'cron' 트리거는 정확한 스케줄링을 허용합니다.
    # hour=1, minute=0은 매일 오전 01:00을 의미합니다.
    scheduler.add_job(
        scheduled_embedding_job,
        'cron',
        hour=1,
        minute=0,
        id='groupware_doc_embedding_job',
        replace_existing=True
    )
    print("스케줄러가 시작되었습니다. 그룹웨어 문서 임베딩 작업은 매일 오전 01:00에 예약되었습니다.")
    scheduler.start()

    # 이 스크립트가 독립 실행형인 경우 메인 스레드를 유지합니다.
    # FastAPI와 같은 웹 프레임워크와의 통합의 경우, 이 부분은 필요하지 않을 수 있습니다.
    # 웹 서버의 메인 스레드가 프로세스를 유지하기 때문입니다.
    # try:
    #     while True:
    #         time.sleep(2)
    # except (KeyboardInterrupt, SystemExit):
    #     scheduler.shutdown()

if __name__ == "__main__":
    # 테스트 목적으로 독립 실행형 스크립트로 실행될 때
    print("테스트를 위해 스케줄러를 독립 실행형 모드로 실행합니다...")
    start_scheduler()
    # 실제 애플리케이션에서는 이 sleep을 제거하거나 웹 서버와 통합하여
    # 스케줄러가 백그라운드에서 계속 실행되도록 할 수 있습니다.
    try:
        while True:
            time.sleep(2)
    except (KeyboardInterrupt, SystemExit):
        print("스케줄러가 중지되었습니다.")
        scheduler.shutdown()
