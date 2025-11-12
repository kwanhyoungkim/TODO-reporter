import requests
from core.config import Config
from core.logger import log


class NotionClient:
    """Notion API 클라이언트"""
    EXCLUDED_STATUSES = ["배포완료", "종료", "중단"]

    PRIORITY_ORDER = {
        "P0": 0,
        "P1": 1,
        "P2": 2,
        "P3": 3,
        "P4": 4,
        "P5": 5,
        "미정": 99,
    }

    def __init__(self):
        config = Config()
        self.token = config.NOTION_TOKEN
        self.database_id = config.NOTION_DATABASE_ID
        self.base_headers = {
            "Authorization": f"Bearer {self.token}",
            "Notion-Version": "2022-06-28",
        }
        log.info("✅ NotionClient 초기화 완료")

    def get_pending_todos(self):
        """Notion 데이터베이스에서 TODO 항목 가져오기"""
        url = f"https://api.notion.com/v1/databases/{self.database_id}/query"
      
        headers = {
            **self.base_headers,
            "Content-Type": "application/json"
        }

        # 미완료 TODO 필터링 조건. 속성 이름 "진행현황" 사용.
        payload = {}

        todos = []
        
        try:
            log.info("📡 Notion API 요청 중... (단일 요청, 필터링 적용)")
            response = requests.post(url, headers=headers, json=payload)

            if response.status_code != 200:
                log.error(f"❌ Notion API 오류: {response.status_code}")
                raise Exception(f"❌ Notion API 오류: {response.text}")

            data = response.json()

            for result in data.get("results", []):
                todo_item = self._parse_todo_item(result)
                if todo_item:
                    todos.append(todo_item)

            todos = self._sort_by_priority(todos)

            log.success(f"🎉 총 {len(todos)}개의 TODO 수집 완료")
            return todos
        
        except Exception as e:
            log.error(f"❌ Notion 조회 실패: {e}")
            raise
    
    def _sort_by_priority(self, todos):
        def get_priority_value(todo):
            priority = todo.get("priority", "미정")
            return self.PRIORITY_ORDER.get(priority, 99)
        
        sorted_todos = sorted(todos, key=get_priority_value)

        log.info("우선순위별 정렬 결과: ")
        for idx, todo in enumerate(sorted_todos, 1):
            priority = todo.get("priority", "미정")
            log.info(f" {idx}. [{priority}] {todo['title']}")

        return sorted_todos

    def _parse_todo_item(self, result):
        props = result.get("properties", {})

        #테스트코드
        #log.info(f"🔍 사용 가능한 속성들: {list(props.keys())}")

        title = "제목 없음"
        description = ""
        status = "미정"
        due_date = None
        manager = "미지정"
        work_area = "미정"
        priority = "미정"
        item_url = result.get("url", "")

        # 1. 기본 title
        title_data = props.get("업무 항목", {}).get("title", [])
        if title_data:
            title = title_data[0].get("plain_text") or title_data[0].get("text", {}).get("content", "제목 없음")
                
            # Description
            desc_data = props.get("설명", {}).get("rich_text", [])        
            description = desc_data[0].get("plain_text", "") if desc_data else ""

            #우선순위
            priority_key = next((k for k in props.keys() if "우선순위" in k), None)
            if priority_key:
                priority_field = props[priority_key]

                if priority_field.get("type") == "select" and priority_field.get("select"):
                    priority = priority_field["select"].get("name", "미정")

                elif priority_field.get("type") == "status":
                    priority_data = priority_field.get("status")
                    if priority_data and "name" in priority_data:
                        priority = priority_data["name"]

            # 진행현황
            status_key = next((k for k in props.keys() if "진행현황" in k), None)
            if status_key:
                status_field = props[status_key]
                # status 타입인지 확인
                if status_field.get("type") == "status":
                    status_data = status_field.get("status")
                    if status_data and "name" in status_data:
                        status = status_data["name"]

            if status and any(excluded in status for excluded in self.EXCLUDED_STATUSES):
                log.info(f"제외: {title} (상태: {status})")
                return None

            # 마감일
            due_data = props.get("마감일",{}).get("date", {})
            if due_data:
                due_date = due_data.get("start", None)

            # 담당자
            manager_data = props.get("담당자", {}).get("people", [])
            if manager_data:
                manager_names = [p.get("name", "이름 없음") for p in manager_data]
                manager = ", ".join(manager_names)
            else:
                manager = "미지정"


            #업무 영역
            work_area_key = next((k for k in props.keys() if "업무" in k and "영역" in k), None)
            if work_area_key:
                work_area_field = props[work_area_key]

                if work_area_field.get("type") == "select" and work_area_field.get("select"):
                    work_area = work_area_field["select"].get("name", "미정")

                elif work_area_field.get("type") == "multi_select":
                    multi_data = work_area_field.get("multi_select", [])
                    if multi_data:
                        work_area = ",".join(item["name"] for item in multi_data if item.get("name"))        

            todo_item = {
                "title": title,
                "status": status,
                "priority": priority,
                "work_area": work_area,
                "url": item_url,
                **({"description": description} if description else {}),
                **({"due_date": due_date} if due_date else {}),
                **({"manager": manager} if manager else {})
            }

            log.info(f"✅ TODO: {title} - {status} - url={item_url or '없음'}")

            return todo_item