
import time
import sys
from core.logger import log
from tools.orchestrator import orchestrator

MAX_RETRIES = 3
RETRY_DELAY = 60

def run_scheduled_job():
    log.header("GitHub Actions - TODO 리포트 실행")

    try:
        instance_orchestrator = orchestrator()
    except Exception as e:
        log.error(f"orchestrator 초기화실패: {e}")
        return False
    
    for attempt in range(1, MAX_RETRIES +1):
        try:
            log.info(f"작업시도 {attempt}/{MAX_RETRIES}")

            instance_orchestrator.run_weekly_report(send_to_discord=True)

            log.success("작업 실행 성공")
            return True
        
        except Exception as e:
            log.error(f"작업 실행 실패: {e}")

            if attempt < MAX_RETRIES:
                log.warning(f"{RETRY_DELAY}초 후 재시도합니다")
                time.sleep(RETRY_DELAY)
            else:
                log.error(f"모든 재시도 실패 ({MAX_RETRIES}회).")
                return False

if __name__ == "__main__":
    if not run_scheduled_job():
        sys.exit(1)


    sys.exit(0)
