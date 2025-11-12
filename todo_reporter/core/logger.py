import logging
import sys
from pathlib import Path

SUCCESS = 25
logging.addLevelName(SUCCESS, "SUCCESS")

def success(self, message, *args, **kwargs):
    if self.isEnabledFor(SUCCESS):
        self._log(SUCCESS, message, args, **kwargs)

logging.Logger.success = success

class CustomFormatter(logging.Formatter):

    FORMATS = {
        logging.DEBUG: "🔍",
        logging.INFO: "ℹ️",
        SUCCESS: "✅",
        logging.WARNING: "⚠️",
        logging.ERROR: "❌",
        logging.CRITICAL: "🔥",
    }

    def format(self, record):
        emoji = self.FORMATS.get(record.levelno, "")
        log_fmt = f"[%(asctime)s] {emoji} %(message)s"
        formatter = logging.Formatter(log_fmt, datefmt='%Y-%m-%d %H:%M:%S')
        return formatter.format(record)

class Logger:

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_logger()
        return cls._instance

    def _init_logger(self):
        self._logger = logging.getLogger('todo_reporter')
        self._logger.setLevel(logging.DEBUG)

        # 중복 핸들러 방지
        if self._logger.handlers:
            return

        # 콘솔 핸들러
        console = logging.StreamHandler(sys.stdout)
        console.setLevel(logging.INFO)
        console.setFormatter(CustomFormatter())
        self._logger.addHandler(console)

        # 파일 핸들러
        Path('logs').mkdir(exist_ok=True)
        file = logging.FileHandler('logs/app.log', encoding='utf-8')
        file.setLevel(logging.DEBUG)
        file.setFormatter(logging.Formatter(
            '[%(asctime)s] %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        ))
        self._logger.addHandler(file)

    def info(self, message):
        self._logger.info(message)

    def success(self, message):
        self._logger.log(SUCCESS, message)

    def warning(self, message):
        self._logger.warning(message)

    def error(self, message):
        self._logger.error(message)

    def exception(self, message):
        self._logger.exception(message)

    def debug(self, message):
        self._logger.debug(message)

    def header(self, message):
        print("\n" + "="*60)
        print(f"🤖 {message}")
        print("="*60 + "\n")

    def separator(self):
        """구분선"""
        print("="*60)

# 전역 로거 인스턴스
log = Logger()