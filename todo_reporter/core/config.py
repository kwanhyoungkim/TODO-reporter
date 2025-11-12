import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    def __init__(self):
        self.NOTION_TOKEN = os.getenv("NOTION_TOKEN")
        self.NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")
        self.DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

        self.SCHEDULE_DAY = os.getenv("SCHEDULE_DAY")
        self.SCHEDULE_TIME = os.getenv("SCHEDULE_TIME")

        #출력되는 담당자 순서
        self.MANAGER_ORDER = os.getenv("MANAGER_ORDER")

        # 재시도 설정
        self.MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
        self.RETRY_DELAY = int(os.getenv("RETRY_DELAY", "60"))

    def validate(self):
        """필수 환경 변수 검증"""
        required = {
            "NOTION_TOKEN": self.NOTION_TOKEN,
            "NOTION_DATABASE_ID": self.NOTION_DATABASE_ID,
            "DISCORD_WEBHOOK_URL": self.DISCORD_WEBHOOK_URL
        }
        
        missing = []
        for key, value in required.items():
            if not value or value.startswith("your_") or value.startswith("secret_your"):
                missing.append(key)
        
        if missing:
            raise ValueError(
                f"❌ 누락되거나 기본값인 변수: {', '.join(missing)}\n"
                f"   config.py에서 실제 값을 입력해주세요."
            )
        
        return True
    
    def print_config(self):
        print("📋 Configuration")
        if self.NOTION_TOKEN:
            token_display = self.NOTION_TOKEN[:10] + "..." + self.NOTION_TOKEN[-4:]
        else:
            token_display = "❌ Not Set"
        print(f"Notion Token    : {token_display}")

        db_display = self.NOTION_DATABASE_ID or "❌ Not Set"
        print(f"Database ID     : {db_display}")

        if self.DISCORD_WEBHOOK_URL:
            parts = self.DISCORD_WEBHOOK_URL.split('/')
            webhook_display = f"{parts[0]}//{parts[2]}/.../{parts[-1][:10]}..."
        else:
            webhook_display = "❌ Not Set"
        print(f"Discord Webhook : {webhook_display}")
        
        print("-"*60)

        print(f"Schedule        : Every {self.SCHEDULE_DAY} at {self.SCHEDULE_TIME}")
        print(f"Max Retries     : {self.MAX_RETRIES}")
        print(f"Retry Delay     : {self.RETRY_DELAY}s")
        
        print("="*60 + "\n")