# TODO reporter
## 프로젝트 소개
**Notion**에서 관리하는 TODO 리스트를 **정해진 시간에 자동으로 Discord로 전송**하는 워크플로우 자동화 시스템입니다.  
Notion API Token으로 연결된 데이터베이스에서 TODO를 수집하여, Discord Webhook을 통해 팀원들에게 자동으로 전달합니다.

## 🎯 핵심 기능

- 노션페이지의 todo 항목 자동수집
- 우선순위 순서로 자동정렬
- 담당자별 TODO 자동 분류
- 개인별로 필요한 정보만 표시되어 가독성 향상
- 팀 전체 업무 현황을 한눈에 파악 가능

## 빠른 시작
### 1단계: 시스템 요구사항
- Python 3.8 이상
- pip 최신 버전

### 2단계: 프로젝트 다운로드
```bash
git clone https://github.com/SellpartnerLabs/mcp.git
cd mcp
```

### 3단계: README 확인
```bash
cat README.md
```

### 4단계: 의존성 설치
```bash
pip install -r requirements.txt
```

### 5단계: 환경변수 설정
```bash
# 환경변수 파일 복사
cp .env.example .env

# .env 파일 편집
nano .env
```

## 환경별 설정
### 1. Notion 설정
#### 1.1 Integration 생성

- Notion Integrations 접속

- New integration 클릭

- Integration 이름 입력 및 생성

- Internal Integration Token 복사

#### 1.2 데이터베이스 연결

- Notion 데이터베이스 페이지 열기

- 우측 상단 ••• 메뉴 → Connections

- 생성한 Integration 추가

- 데이터베이스 URL에서 Database ID 복사

#### 1.3 필수 데이터베이스 속성

| 속성 이름 | 타입                    | 설명               |
| ----- | --------------------- | ---------------- |
| 업무 항목 | Title                 | TODO 제목          |
| 진행현황  | Status                | 상태 (예: 진행중, 대기중) |
| 우선순위  | Select / Status       | P0 ~ P5          |
| 담당자   | People                | 담당자 지정           |
| 마감일   | Date                  | YYYY-MM-DD 형식    |
| 업무 영역 | Select / Multi-select | Backend, Infra 등 |


### 2. Discord Webhook URL 설정
- 1️⃣ Discord 알림받을 채널 → 채널 설정

- 2️⃣ 통합 → 웹후크 → 새 웹후크 생성

- 3️⃣ Webhook URL 복사

### 3. 환경변수 설정(.env)

# Notion 설정
NOTION_TOKEN=ntn_으로_시작하는_your_notion_token
NOTION_DATABASE_ID=your_database_id
NOTION_PAGE_URL=https://www.notion.so/your_notion_page_url

# Discord 설정
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/your_discord_webhook_url
MAX_DISCORD_MESSAGE_LENGTH=2000

# 담당자 순서 설정 (쉼표로 구분)
MANAGER_ORDER=원하는,todo,담당자,순서대로

# 스케줄 설정
SCHEDULE_DAY=monday
SCHEDULE_TIME=09:50


### 🧠 주요 기능
#### 1️⃣ 자동 TODO 수집

- 연결된 Notion 데이터베이스에서 TODO 자동 수집

- 완료/중단/배포완료 상태는 자동 필터링

- 모든 필드 자동 파싱 (제목, 상태, 우선순위, 담당자, 마감일, 업무영역)

#### 2️⃣ 우선순위 기반 정렬

- P0 ~ P5 순으로 자동 정렬

- 긴급한 작업(P0)이 최상단

- 미지정 항목은 하단 배치

#### 3️⃣ 다중 담당자 지원

- 여러 명이 태그된 TODO는 각 담당자에게 개별 전송

- 👥 아이콘으로 공동 작업 표시

#### 4️⃣ 간결한 메시지 구성

- 한 줄 형식으로 가독성 향상

- 제목 클릭 시 Notion 페이지로 이동

- 날짜 포맷 간소화 (2025-11-05 → 11/05)

#### 5️⃣ 담당자 지정 순서별 출력

- .env에 정의된 순서대로 출력

- 새로운 담당자는 자동으로 하단에 추가

#### 6️⃣ 자동화 워크플로우

- 지정된 시간에 GitHub Actions 자동 실행

- 실패 시 MAX_RETRIES 만큼 재시도

### 🧩 사용 방법
즉시실행
```bash
python3 main_runner.py
```

GitHub Actions 자동화
.github/workflows/weekly_report.yml 설정:
```bash
on:
  workflow_dispatch:  # 수동 실행 가능
  schedule:
    - cron: '50 0 * * 1'  # 매주 월요일 09:50 (UTC 기준)
```
워크플로우 실행:

- GitHub → Actions 탭

- 해당 워크플로우 선택

- Run workflow 클릭


### 🗂️ 프로젝트 구조
```bash
todo_reporter/
├── core/
│   ├── __init__.py
│   ├── config.py          # 환경 변수 관리
│   └── logger.py          # 로깅 설정
│
├── tools/
│   ├── __init__.py
│   ├── discord_tool.py    # Discord 웹훅 전송
│   ├── notion_client.py   # Notion API 클라이언트
│   └── orchestrator.py    # 워크플로우 오케스트레이션
│
├── main_runner.py         # 메인 실행 파일
├── .env                   # 환경 변수
├── .gitignore
├── requirements.txt       # 의존성 패키지
└── .github/
    └── workflows/
        └── weekly_report.yml   # GitHub Actions 워크플로우
```

### 🧰 기술 스택
- Language : Python 3.8+
- APIs : Notion API, Discord Webhook
- Libraries : requests, python-dotenv, urllib3
- Design Patterns : Client Pattern, Tool Pattern, Config Pattern, Orchestrator Pattern

### 🔒 보안 주의사항
❌ 절대 커밋 금지 파일
- .env
- 개인 토큰 / 인증 정보

✅ 환경 변수 관리 예시
```bash
from core.config import Config
config = Config()
token = config.NOTION_TOKEN
```

