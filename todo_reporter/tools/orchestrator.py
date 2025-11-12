
import sys
import os

from core.logger import log
from tools.notion_client import NotionClient
from tools.discord_tool import DiscordTool

class orchestrator:
    """여러 도구를 조합하여 워크플로우를 실행하는 클래스"""
    
    def __init__(self):
        """도구 초기화"""
        self.notion = NotionClient()
        self.discord = DiscordTool()
    
    def run_weekly_report(self, send_to_discord: bool = False):
        """
        주간 TODO 리포트 워크플로우
        
        1. Notion에서 미완료 TODO 조회
        2. Discord로 알림 전송
        """
        log.header("주간 TODO 리포트 시작")
        
        try:
            # Step 1: Notion에서 TODO 가져오기
            log.info("Step 1: Notion TODO 조회")
            todos = self.notion.get_pending_todos()
            
            # Step 2: Discord로 전송
            if send_to_discord:
                log.info("Step 2: Discord 알림 전송")
                success = self.discord.send_todo_notification(todos)
            else: 
                log.info("Step 2: Discord 알림 전송 건너뛰기 (비활성화됨)")
                success = True
                
            if success:
                log.success("주간 리포트 완료!")
            else:
                log.error("Discord 전송 실패")
            
            log.separator()
            
            return success
            
        except Exception as e:
            log.error(f"워크플로우 실패: {e}")
            raise
    
    def run_manual_check(self):
        """
        수동 확인 모드 (대화형)
        
        TODO를 조회하고 사용자에게 Discord 전송 여부를 물어봄
        """
        log.header("수동 TODO 확인")
        
        try:
            # TODO 조회
            todos = self.notion.get_pending_todos()
            
            # 콘솔에 출력
            if todos:
                log.info(f"\n📋 미완료 TODO {len(todos)}개:\n")
                
                for i, todo in enumerate(todos, 1):
                    priority = todo.get('priority') or '우선순위 없음'
                    log.info(f"{i}. [{priority}] {todo['title']}")
                    log.info(f"   상태: {todo['status']}")
                    
                    if todo.get('due_date'):
                        log.info(f"   마감일: {todo['due_date']}")
                    
                    log.info(f"   링크: {todo['url']}\n")
            else:
                log.info("\n✅ 모든 TODO가 완료되었습니다!\n")
            
            # Discord 전송 여부 묻기
            response = input("Discord로 전송하시겠습니까? (y/n): ").strip().lower()
            
            if response == 'y':
                self.discord.send_todo_notification(todos)
                log.success("Discord 전송 완료!")
            else:
                log.info("전송을 취소했습니다.")
            
        except Exception as e:
            log.error(f"수동 확인 실패: {e}")
            raise
    
    def run_priority_report(self, priority: str):
        """
        특정 우선순위의 TODO만 리포트
        
        Args:
            priority: "High", "Medium", "Low"
        """
        log.header(f"{priority} 우선순위 TODO 리포트")
        
        try:
            todos = self.notion.get_todos_by_priority(priority)
            
            if todos:
                log.info(f"\n{priority} 우선순위 TODO {len(todos)}개:\n")
                for i, todo in enumerate(todos, 1):
                    log.info(f"{i}. {todo['title']}")
                    log.info(f"   상태: {todo['status']}")
                    if todo.get('due_date'):
                        log.info(f"   마감일: {todo['due_date']}")
                    log.info()
            else:
                log.info(f"\n{priority} 우선순위 TODO가 없습니다.\n")
            
        except Exception as e:
            log.error(f"우선순위 리포트 실패: {e}")
            raise
    
    def run_overdue_alert(self):
        """
        마감일 지난 TODO만 긴급 알림
        """
        log.header("마감일 지난 TODO 긴급 알림")
        
        try:
            overdue = self.notion.get_overdue_todos()
            
            if overdue:
                message = f"🚨 **긴급!** 마감일이 지난 TODO가 {len(overdue)}개 있습니다!\n\n"
                
                for todo in overdue[:5]:
                    message += f"• [{todo['title']}]({todo['url']}) - 마감: {todo['due_date']}\n"
                
                if len(overdue) > 5:
                    message += f"\n... 외 {len(overdue) - 5}개"
                
                self.discord.send_simple_message(message)
                log.success("긴급 알림 전송 완료!")
            else:
                log.info("마감일이 지난 TODO가 없습니다.")
            
        except Exception as e:
            log.error(f"긴급 알림 실패: {e}")
            raise