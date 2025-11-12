import requests
import time
from core.logger import log
from core.config import Config
from collections import defaultdict


class DiscordTool:
    """Discord 웹훅으로 메시지 전송"""
    MAX_DISCORD_MESSAGE_LENGTH = 2000

    def __init__(self):
        config = Config()
        self.webhook_url = config.DISCORD_WEBHOOK_URL
        self.manager_order = (
            [m.strip() for m in config.MANAGER_ORDER.split(",")]
            if config.MANAGER_ORDER
            else []
        )
        log.info("✅ DiscordTool 초기화 완료")

    def send_todo_notification(self, todos):
        """TODO 리스트를 Discord로 전송"""
        
        if not todos:
            return self.send_message("✅ **모든 TODO가 완료되었습니다!**")

        #그룹화
        grouped = defaultdict(list)
        for todo in todos:
            manager_str = todo.get('manager','미지정')
            if manager_str in ('', None, '미지정'):
                grouped['No 담당자'].append(todo)
            else:
                managers = [m.strip() for m in manager_str.split(',')]
                for manager_name in managers:
                    if manager_name:
                        grouped[manager_name].append(todo)

        multi_assigned = [t for t in todos if ',' in t.get('manager', '')]
        unique_count = len(todos)
        total_assigned = sum(len(items) for items in grouped.values())

        # 노션페이지 담당자 부분 실제 데이터 확인
        # print("📌 grouped.keys() =>", list(grouped.keys()))

        existing_managers = list(grouped.keys())
        sorted_managers = [m for m in self.manager_order if m in existing_managers]
        sorted_managers += [m for m in existing_managers if m not in self.manager_order]

        if multi_assigned:
            header = (
                f"📋 **미완료 TODO {unique_count}개** "
                f"(중복 담당 {len(multi_assigned)}개 포함, 총 할당 {total_assigned}건)\n"
            )
        else:
            header = f"📋 **미완료 TODO {unique_count}개 (담당자별로 분류)**\n"
        self.send_message(header)

        for manager in sorted_managers:
            if manager not in grouped:
                continue
            items = grouped[manager]

            multi_count = sum(1 for item in items if ',' in item.get('manager',''))

            self._send_manager_group(manager, items, multi_count)

    def _send_manager_group(self, manager, items, multi_count=0):
        if multi_count > 0:
            manager_header = (
                f"**👤 {manager} TODO {len(items)}개** "
                f"(단독 {len(items) - multi_count}개, 공통 {multi_count}개)\n"
            )
        else:
            manager_header = f"\n**👤 {manager} TODO {len(items)}개**\n"
        buffer = manager_header
    
        for i, todo in enumerate(items, 1):  
            title = todo.get('title', '제목 없음')
            status = todo.get('status', '미정')
            due_date = todo.get('due_date', '')
            work_area = todo.get('work_area', '미정')
            url = todo.get('url', '')
            priority = todo.get('priority', '미정')

            priority_text = f"[**{priority}**]"
            title_text = f"[{title}]({url})" if url else title

            if "," in todo.get("manager", ""):
                title_text += " 👥"

            line = (
                f"{i}. {priority_text} {title_text} │ "
                f"진행현황: {status} │ "
                f"마감일: {due_date or '미정'} │ "
                f"업무영역: {work_area or '미정'}\n"
            )

            if len(buffer) + len(line) > self.MAX_DISCORD_MESSAGE_LENGTH:
                self.send_message(buffer)
                buffer = f"{manager_header} (계속...){line}"
            else:
                buffer += line

        if buffer != manager_header:
            self.send_message(buffer)
    
    def _send_long_message(self, message):
        message = str(message)
        buffer = ""
        for line in message.split("\n"):
            if len(buffer) + len(line) + 1 > self.MAX_DISCORD_MESSAGE_LENGTH:
                self.send_message(buffer)
                buffer = line
            else:
                buffer += "\n" + line if buffer else line

        if buffer:
            self.send_message(buffer)

    def send_message(self, message):
        """Discord 웹훅으로 메시지 전송"""
        try:
            data = {"content": message}
            response = requests.post(self.webhook_url, json=data, timeout=10)
            response.raise_for_status()

            if response.status_code in (200,204):
                log.success("✅ Discord 전송 완료")
                time.sleep(0.3)
                return True

        except requests.exceptions.Timeout:
            log.warning("요청이 타임아웃 되었습니다.")
            return False

        except Exception as e:
            log.error(f"❌ Discord 전송 오류: {e}")
            return False

    def send_simple_message(self, message):
        """간단한 메시지 전송"""
        return self.send_message(message)