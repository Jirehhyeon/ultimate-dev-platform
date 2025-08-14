"""
Ultimate Developer Platform - All-in-One Programming Environment
비주얼 자동화 + 인터랙티브 교육 + 디버깅 시뮬레이터 통합 플랫폼
"""

import pygame
import sys
import json
import time
import random
import ast
import threading
import queue
from typing import List, Dict, Any, Optional, Tuple, Union
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict

# Pygame 초기화
pygame.init()

# 화면 설정
SCREEN_WIDTH = 1600
SCREEN_HEIGHT = 900
FPS = 60

# 색상 정의
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 128, 0)
RED = (200, 0, 0)
BLUE = (0, 0, 200)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (200, 200, 200)

class PlatformMode(Enum):
    """플랫폼 모드"""
    VISUAL_AUTOMATION = "Visual Automation"
    INTERACTIVE_EDUCATION = "Interactive Education"
    DEBUG_SIMULATOR = "Debug Simulator"
    INTEGRATED = "Integrated Mode"

# ============= SHARED COMPONENTS =============

@dataclass
class SharedData:
    """모듈 간 공유 데이터"""
    user_code: str = ""
    current_challenge: Optional[Any] = None
    bugs_found: List[Dict] = None
    knowledge_points: int = 0
    completed_challenges: List[str] = None
    generated_flow: Optional[Dict] = None
    
    def __init__(self):
        self.bugs_found = []
        self.completed_challenges = []

class CodeBlock:
    """공통 코드 블록 클래스"""
    def __init__(self, block_type: str, code: str, x: int, y: int, color: Tuple = BLUE):
        self.type = block_type
        self.code = code
        self.x = x
        self.y = y
        self.width = 150
        self.height = 40
        self.color = color
        self.connected_to: Optional['CodeBlock'] = None
        self.is_dragging = False
        self.params = {}
        
    def draw(self, screen, font):
        """블록 그리기"""
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, BLACK, (self.x, self.y, self.width, self.height), 2)
        
        text = font.render(self.code[:20], True, WHITE)
        text_rect = text.get_rect(center=(self.x + self.width//2, self.y + self.height//2))
        screen.blit(text, text_rect)
        
        if self.connected_to:
            start_pos = (self.x + self.width//2, self.y + self.height)
            end_pos = (self.connected_to.x + self.connected_to.width//2, self.connected_to.y)
            pygame.draw.line(screen, YELLOW, start_pos, end_pos, 3)
            
    def contains_point(self, x: int, y: int) -> bool:
        """점이 블록 내부에 있는지 확인"""
        return (self.x <= x <= self.x + self.width and 
                self.y <= y <= self.y + self.height)
                
    def to_code(self) -> str:
        """블록을 코드로 변환"""
        code_map = {
            "READ": f"data = read_input('{self.params.get('source', 'input')}')",
            "WRITE": f"write_output('{self.params.get('target', 'output')}', data)",
            "OPERATION": f"result = {self.params.get('operation', 'data')}",
            "CONTROL": f"if {self.params.get('condition', 'True')}:",
            "LOOP": f"for i in range({self.params.get('count', '10')})):",
            "FUNCTION": f"def {self.params.get('name', 'func')}():",
            "PRINT": f"print({self.params.get('message', 'result')})",
            "SENSOR": f"sensor_value = get_sensor('{self.params.get('type', 'default')}')",
            "PROCESSOR": f"processed = process({self.params.get('data', 'input')})",
            "WAIT": f"time.sleep({self.params.get('duration', '1')})"
        }
        return code_map.get(self.type, f"# {self.type}")

# ============= MODULE 1: VISUAL AUTOMATION =============

class VisualAutomationModule:
    """비주얼 자동화 모듈"""
    def __init__(self, shared_data: SharedData):
        self.shared_data = shared_data
        self.blocks: List[CodeBlock] = []
        self.connections: List[Tuple[CodeBlock, CodeBlock]] = []
        self.selected_block: Optional[CodeBlock] = None
        self.drag_offset = (0, 0)
        
        # 블록 팔레트
        self.block_types = [
            ("READ", GREEN, "📖 Read"),
            ("WRITE", BLUE, "✍️ Write"),
            ("OPERATION", ORANGE, "⚙️ Operation"),
            ("CONTROL", PURPLE, "🔀 Control"),
            ("LOOP", CYAN, "🔄 Loop"),
            ("FUNCTION", RED, "📦 Function"),
            ("PRINT", GRAY, "🖨️ Print"),
            ("SENSOR", YELLOW, "📡 Sensor"),
        ]
        
        # 자연어 입력
        self.nl_input = ""
        self.input_active = False
        
    def parse_natural_language(self, text: str) -> List[Dict]:
        """자연어를 블록으로 파싱"""
        blocks = []
        
        # 간단한 파싱 규칙
        if "읽" in text or "read" in text.lower():
            blocks.append({"type": "READ", "params": {"source": "file"}})
        if "반복" in text or "loop" in text.lower() or "for" in text.lower():
            blocks.append({"type": "LOOP", "params": {"count": "10"}})
        if "조건" in text or "if" in text.lower():
            blocks.append({"type": "CONTROL", "params": {"condition": "x > 0"}})
        if "출력" in text or "print" in text.lower():
            blocks.append({"type": "PRINT", "params": {"message": "result"}})
        if "처리" in text or "process" in text.lower():
            blocks.append({"type": "PROCESSOR", "params": {"data": "input"}})
        if "저장" in text or "save" in text.lower() or "write" in text.lower():
            blocks.append({"type": "WRITE", "params": {"target": "output"}})
            
        # 기본 블록 세트
        if not blocks:
            blocks = [
                {"type": "READ", "params": {"source": "input"}},
                {"type": "PROCESSOR", "params": {"data": "data"}},
                {"type": "PRINT", "params": {"message": "result"}}
            ]
            
        return blocks
        
    def create_flow_from_nl(self):
        """자연어에서 플로우 생성"""
        if not self.nl_input:
            return
            
        parsed = self.parse_natural_language(self.nl_input)
        self.blocks.clear()
        self.connections.clear()
        
        x, y = 100, 200
        prev_block = None
        
        for i, block_data in enumerate(parsed):
            color = next((c for t, c, _ in self.block_types if t == block_data["type"]), BLUE)
            block = CodeBlock(block_data["type"], block_data["type"], x, y, color)
            block.params = block_data.get("params", {})
            
            if prev_block:
                prev_block.connected_to = block
                self.connections.append((prev_block, block))
                
            self.blocks.append(block)
            prev_block = block
            
            x += 180
            if (i + 1) % 5 == 0:
                x = 100
                y += 80
                
        # 생성된 플로우를 공유 데이터에 저장
        self.shared_data.generated_flow = {
            "blocks": [{"type": b.type, "params": b.params} for b in self.blocks],
            "connections": len(self.connections)
        }
        
    def generate_code(self) -> str:
        """플로우를 코드로 변환"""
        if not self.blocks:
            return "# No blocks to generate code from"
            
        code_lines = [
            "# Auto-generated code from visual flow",
            "import time",
            "",
            "def execute_flow():"
        ]
        
        for block in self.blocks:
            code = block.to_code()
            if block.type in ["CONTROL", "LOOP", "FUNCTION"]:
                code_lines.append(f"    {code}")
                code_lines.append("        pass  # Add logic here")
            else:
                code_lines.append(f"    {code}")
                
        code_lines.extend([
            "",
            "if __name__ == '__main__':",
            "    execute_flow()"
        ])
        
        code = "\n".join(code_lines)
        self.shared_data.user_code = code
        return code
        
    def handle_event(self, event):
        """이벤트 처리"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos
            
            # 블록 선택/드래그 시작
            for block in self.blocks:
                if block.contains_point(x, y):
                    self.selected_block = block
                    self.drag_offset = (x - block.x, y - block.y)
                    block.is_dragging = True
                    return
                    
            # 입력 필드 클릭
            if 100 <= x <= 700 and 100 <= y <= 130:
                self.input_active = True
            else:
                self.input_active = False
                
        elif event.type == pygame.MOUSEBUTTONUP:
            if self.selected_block:
                self.selected_block.is_dragging = False
                self.selected_block = None
                
        elif event.type == pygame.MOUSEMOTION:
            if self.selected_block and self.selected_block.is_dragging:
                x, y = event.pos
                self.selected_block.x = x - self.drag_offset[0]
                self.selected_block.y = y - self.drag_offset[1]
                
        elif event.type == pygame.KEYDOWN:
            if self.input_active:
                if event.key == pygame.K_RETURN:
                    self.create_flow_from_nl()
                    self.generate_code()
                elif event.key == pygame.K_BACKSPACE:
                    self.nl_input = self.nl_input[:-1]
                else:
                    self.nl_input += event.unicode
                    
    def draw(self, screen, font):
        """모듈 그리기"""
        # 배경
        screen.fill((30, 30, 40))
        
        # 제목
        title = font.render("🏭 Visual Flow Automation", True, WHITE)
        screen.blit(title, (50, 20))
        
        # 자연어 입력 필드
        input_rect = pygame.Rect(100, 100, 600, 30)
        pygame.draw.rect(screen, WHITE if self.input_active else GRAY, input_rect, 2)
        
        placeholder = "Enter natural language command..." if not self.nl_input else self.nl_input
        input_text = font.render(placeholder, True, WHITE)
        screen.blit(input_text, (105, 105))
        
        # 생성 버튼
        gen_button = pygame.Rect(720, 100, 100, 30)
        pygame.draw.rect(screen, GREEN, gen_button)
        btn_text = font.render("Generate", True, WHITE)
        screen.blit(btn_text, (735, 105))
        
        # 블록 팔레트
        palette_y = 150
        for block_type, color, label in self.block_types:
            rect = pygame.Rect(50, palette_y, 120, 30)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, WHITE, rect, 1)
            
            label_text = font.render(label, True, WHITE)
            screen.blit(label_text, (55, palette_y + 5))
            palette_y += 35
            
        # 플로우 영역
        flow_area = pygame.Rect(200, 150, 1000, 500)
        pygame.draw.rect(screen, DARK_GRAY, flow_area)
        pygame.draw.rect(screen, WHITE, flow_area, 2)
        
        # 블록 그리기
        for block in self.blocks:
            block.draw(screen, font)
            
        # 생성된 코드 표시
        if self.shared_data.user_code:
            code_area = pygame.Rect(1250, 150, 300, 500)
            pygame.draw.rect(screen, BLACK, code_area)
            pygame.draw.rect(screen, GREEN, code_area, 2)
            
            code_title = font.render("Generated Code:", True, GREEN)
            screen.blit(code_title, (1260, 155))
            
            lines = self.shared_data.user_code.split('\n')[:20]
            y_offset = 180
            small_font = pygame.font.Font(None, 14)
            for line in lines:
                code_line = small_font.render(line[:35], True, GREEN)
                screen.blit(code_line, (1255, y_offset))
                y_offset += 15

# ============= MODULE 2: INTERACTIVE EDUCATION =============

class Bug:
    """교육 모듈의 버그 (적)"""
    def __init__(self, bug_type: str, x: int, y: int):
        self.type = bug_type
        self.x = x
        self.y = y
        self.health = 50
        self.max_health = 50
        self.speed = 1
        self.color = RED if bug_type == "syntax" else ORANGE if bug_type == "logic" else YELLOW
        self.size = 15
        
    def move_towards(self, target_x: int, target_y: int):
        """타겟을 향해 이동"""
        dx = target_x - self.x
        dy = target_y - self.y
        distance = (dx**2 + dy**2) ** 0.5
        
        if distance > 0:
            self.x += int(dx / distance * self.speed)
            self.y += int(dy / distance * self.speed)
            
    def draw(self, screen, font):
        """버그 그리기"""
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.size)
        bug_text = font.render(self.type[:3].upper(), True, WHITE)
        screen.blit(bug_text, (self.x - 10, self.y - 5))

class Tower:
    """교육 모듈의 타워"""
    def __init__(self, x: int, y: int, tower_type: str):
        self.x = x
        self.y = y
        self.type = tower_type
        self.damage = 10
        self.range = 100
        self.color = CYAN
        self.last_shot = 0
        self.fire_rate = 1000
        
    def can_shoot(self, bug: Bug) -> bool:
        """버그를 공격할 수 있는지 확인"""
        distance = ((bug.x - self.x)**2 + (bug.y - self.y)**2) ** 0.5
        current_time = pygame.time.get_ticks()
        return distance <= self.range and current_time - self.last_shot > self.fire_rate
        
    def shoot(self, bug: Bug) -> bool:
        """버그 공격"""
        bug.health -= self.damage
        self.last_shot = pygame.time.get_ticks()
        return bug.health <= 0
        
    def draw(self, screen):
        """타워 그리기"""
        pygame.draw.rect(screen, self.color, (self.x-15, self.y-15, 30, 30))
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.range, 1)

class InteractiveEducationModule:
    """인터랙티브 교육 모듈"""
    def __init__(self, shared_data: SharedData):
        self.shared_data = shared_data
        
        # 게임 요소
        self.player_x = 400
        self.player_y = 300
        self.player_health = 100
        self.bugs: List[Bug] = []
        self.towers: List[Tower] = []
        
        # 학습 요소
        self.challenges = [
            {"title": "Variables", "description": "Declare a variable x = 10", "solution": "x = 10"},
            {"title": "Loops", "description": "Print 1 to 10", "solution": "for i in range(1, 11):\n    print(i)"},
            {"title": "Functions", "description": "Create an add function", "solution": "def add(a, b):\n    return a + b"},
        ]
        self.current_challenge_index = 0
        self.show_editor = False
        self.user_input = ""
        
    def spawn_bug(self):
        """버그 생성"""
        bug_types = ["syntax", "logic", "runtime"]
        x = random.randint(100, 1400)
        y = random.randint(200, 700)
        self.bugs.append(Bug(random.choice(bug_types), x, y))
        
    def check_solution(self) -> bool:
        """솔루션 체크"""
        if self.current_challenge_index < len(self.challenges):
            challenge = self.challenges[self.current_challenge_index]
            if self.user_input.strip() == challenge["solution"].strip():
                self.shared_data.knowledge_points += 100
                self.shared_data.completed_challenges.append(challenge["title"])
                return True
        return False
        
    def handle_event(self, event):
        """이벤트 처리"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.player_x -= 20
            elif event.key == pygame.K_RIGHT:
                self.player_x += 20
            elif event.key == pygame.K_UP:
                self.player_y -= 20
            elif event.key == pygame.K_DOWN:
                self.player_y += 20
            elif event.key == pygame.K_SPACE:
                # 타워 배치
                self.towers.append(Tower(self.player_x, self.player_y, "debugger"))
            elif event.key == pygame.K_e:
                self.show_editor = not self.show_editor
            elif self.show_editor:
                if event.key == pygame.K_RETURN:
                    if self.check_solution():
                        self.current_challenge_index += 1
                        self.user_input = ""
                elif event.key == pygame.K_BACKSPACE:
                    self.user_input = self.user_input[:-1]
                else:
                    self.user_input += event.unicode
                    
    def update(self):
        """게임 상태 업데이트"""
        # 버그 이동
        for bug in self.bugs[:]:
            bug.move_towards(self.player_x, self.player_y)
            
            # 플레이어와 충돌
            distance = ((bug.x - self.player_x)**2 + (bug.y - self.player_y)**2) ** 0.5
            if distance < 30:
                self.player_health -= 1
                self.bugs.remove(bug)
                
        # 타워 공격
        for tower in self.towers:
            for bug in self.bugs[:]:
                if tower.can_shoot(bug):
                    if tower.shoot(bug):
                        self.bugs.remove(bug)
                        self.shared_data.knowledge_points += 10
                        
        # 새 버그 생성
        if random.random() < 0.01:
            self.spawn_bug()
            
    def draw(self, screen, font):
        """모듈 그리기"""
        # 배경
        screen.fill((20, 20, 30))
        
        # 제목
        title = font.render("📚 Interactive Programming Education", True, WHITE)
        screen.blit(title, (50, 20))
        
        # 게임 필드
        game_area = pygame.Rect(50, 100, 1100, 600)
        pygame.draw.rect(screen, DARK_GRAY, game_area)
        pygame.draw.rect(screen, WHITE, game_area, 2)
        
        # 플레이어
        pygame.draw.circle(screen, GREEN, (self.player_x, self.player_y), 20)
        
        # 버그
        for bug in self.bugs:
            bug.draw(screen, font)
            
        # 타워
        for tower in self.towers:
            tower.draw(screen)
            
        # 상태 표시
        health_text = font.render(f"Health: {self.player_health}", True, RED)
        screen.blit(health_text, (50, 60))
        
        points_text = font.render(f"Knowledge: {self.shared_data.knowledge_points}", True, YELLOW)
        screen.blit(points_text, (200, 60))
        
        # 현재 챌린지
        if self.current_challenge_index < len(self.challenges):
            challenge = self.challenges[self.current_challenge_index]
            challenge_rect = pygame.Rect(1200, 100, 350, 200)
            pygame.draw.rect(screen, PURPLE, challenge_rect, 2)
            
            ch_title = font.render(f"Challenge: {challenge['title']}", True, YELLOW)
            screen.blit(ch_title, (1210, 110))
            
            ch_desc = font.render(challenge['description'][:30], True, WHITE)
            screen.blit(ch_desc, (1210, 140))
            
        # 코드 에디터
        if self.show_editor:
            editor_rect = pygame.Rect(300, 250, 600, 300)
            pygame.draw.rect(screen, BLACK, editor_rect)
            pygame.draw.rect(screen, GREEN, editor_rect, 2)
            
            editor_title = font.render("Code Editor (Press E to toggle)", True, GREEN)
            screen.blit(editor_title, (310, 260))
            
            # 사용자 입력
            lines = self.user_input.split('\n')
            y_offset = 290
            for line in lines[:10]:
                line_text = font.render(line[:50], True, GREEN)
                screen.blit(line_text, (310, y_offset))
                y_offset += 20
                
        # 조작법
        controls = [
            "Arrow Keys: Move",
            "Space: Place Tower",
            "E: Toggle Editor"
        ]
        y_offset = 720
        small_font = pygame.font.Font(None, 16)
        for control in controls:
            ctrl_text = small_font.render(control, True, GRAY)
            screen.blit(ctrl_text, (50, y_offset))
            y_offset += 20

# ============= MODULE 3: DEBUG SIMULATOR =============

class DebugBug:
    """디버그 시뮬레이터의 버그"""
    def __init__(self, bug_type: str, line_number: int = 0):
        self.type = bug_type
        self.line_number = line_number
        self.x = 50
        self.y = 400
        self.health = 100
        self.max_health = 100
        self.speed = 2
        self.path_index = 0
        self.alive = True
        
        # 버그 타입별 색상
        self.colors = {
            "SYNTAX_ERROR": RED,
            "LOGIC_ERROR": ORANGE,
            "RUNTIME_ERROR": YELLOW,
            "MEMORY_LEAK": PURPLE,
            "NULL_POINTER": CYAN
        }
        self.color = self.colors.get(bug_type, RED)
        
    def move_along_path(self, path: List[Tuple[int, int]]):
        """경로를 따라 이동"""
        if self.path_index < len(path) - 1:
            target = path[self.path_index + 1]
            dx = target[0] - self.x
            dy = target[1] - self.y
            distance = (dx**2 + dy**2) ** 0.5
            
            if distance < self.speed:
                self.path_index += 1
                if self.path_index < len(path):
                    self.x, self.y = path[self.path_index]
            else:
                self.x += (dx / distance) * self.speed
                self.y += (dy / distance) * self.speed
                
    def take_damage(self, damage: int):
        """데미지 받기"""
        self.health -= damage
        if self.health <= 0:
            self.alive = False
            
    def draw(self, screen, font):
        """버그 그리기"""
        if not self.alive:
            return
            
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 20)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), 20, 2)
        
        # 버그 타입 표시
        type_text = font.render(self.type[:5], True, WHITE)
        screen.blit(type_text, (self.x - 20, self.y - 5))
        
        # 체력바
        if self.health < self.max_health:
            bar_width = 40
            bar_height = 4
            bar_x = self.x - bar_width // 2
            bar_y = self.y - 30
            
            pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
            health_percent = self.health / self.max_health
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, bar_width * health_percent, bar_height))

class DebugTower:
    """디버그 시뮬레이터의 타워"""
    def __init__(self, x: int, y: int, tower_type: str):
        self.x = x
        self.y = y
        self.type = tower_type
        self.damage = 20
        self.range = 150
        self.last_shot = 0
        self.fire_rate = 1000
        
        # 타워 타입별 속성
        self.tower_stats = {
            "DEBUGGER": {"damage": 25, "range": 150, "color": BLUE},
            "LINTER": {"damage": 15, "range": 100, "color": GREEN},
            "PROFILER": {"damage": 10, "range": 200, "color": YELLOW},
            "UNIT_TEST": {"damage": 30, "range": 120, "color": CYAN}
        }
        
        stats = self.tower_stats.get(tower_type, self.tower_stats["DEBUGGER"])
        self.damage = stats["damage"]
        self.range = stats["range"]
        self.color = stats["color"]
        
    def can_attack(self, bug: DebugBug) -> bool:
        """버그를 공격할 수 있는지 확인"""
        distance = ((bug.x - self.x)**2 + (bug.y - self.y)**2) ** 0.5
        return distance <= self.range and bug.alive
        
    def attack(self, bugs: List[DebugBug]):
        """버그 공격"""
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot < self.fire_rate:
            return None
            
        for bug in bugs:
            if self.can_attack(bug):
                bug.take_damage(self.damage)
                self.last_shot = current_time
                if not bug.alive:
                    return bug
        return None
        
    def draw(self, screen, font):
        """타워 그리기"""
        pygame.draw.rect(screen, self.color, (self.x - 20, self.y - 20, 40, 40))
        pygame.draw.rect(screen, BLACK, (self.x - 20, self.y - 20, 40, 40), 2)
        pygame.draw.circle(screen, (*self.color, 50), (self.x, self.y), self.range, 1)
        
        # 타워 이름
        name_text = font.render(self.type[:6], True, WHITE)
        screen.blit(name_text, (self.x - 25, self.y - 35))

class DebugSimulatorModule:
    """디버그 시뮬레이터 모듈"""
    def __init__(self, shared_data: SharedData):
        self.shared_data = shared_data
        
        # 게임 상태
        self.bugs: List[DebugBug] = []
        self.towers: List[DebugTower] = []
        self.money = 500
        self.lives = 20
        self.wave = 1
        self.score = 0
        
        # 경로
        self.path = [
            (50, 400), (200, 400), (200, 200), (400, 200),
            (400, 600), (600, 600), (600, 300), (800, 300),
            (800, 500), (1000, 500), (1000, 400), (1150, 400)
        ]
        
        # 코드 분석
        self.sample_code = """
def buggy_function():
    # TODO: Fix this
    array = [1, 2, 3]
    print(array[10])  # Index error
    
    while True:  # Infinite loop
        pass
        
    eval(input())  # Security issue
"""
        self.analyze_code()
        
        # 타워 배치
        self.selected_tower_type = None
        self.tower_types = ["DEBUGGER", "LINTER", "PROFILER", "UNIT_TEST"]
        
    def analyze_code(self):
        """코드 분석"""
        bugs_found = []
        lines = self.sample_code.split('\n')
        
        for i, line in enumerate(lines):
            if 'TODO' in line:
                bugs_found.append({"type": "LOGIC_ERROR", "line": i + 1})
            if 'array[10]' in line:
                bugs_found.append({"type": "RUNTIME_ERROR", "line": i + 1})
            if 'while True' in line:
                bugs_found.append({"type": "LOGIC_ERROR", "line": i + 1})
            if 'eval(' in line:
                bugs_found.append({"type": "RUNTIME_ERROR", "line": i + 1})
                
        self.shared_data.bugs_found = bugs_found
        
    def spawn_bug(self):
        """버그 생성"""
        if self.shared_data.bugs_found:
            bug_info = random.choice(self.shared_data.bugs_found)
            bug = DebugBug(bug_info["type"], bug_info.get("line", 0))
            self.bugs.append(bug)
        else:
            bug_types = ["SYNTAX_ERROR", "LOGIC_ERROR", "RUNTIME_ERROR", "MEMORY_LEAK"]
            bug = DebugBug(random.choice(bug_types))
            self.bugs.append(bug)
            
    def place_tower(self, x: int, y: int):
        """타워 배치"""
        if self.selected_tower_type and self.money >= 100:
            # 배치 가능 확인
            for tower in self.towers:
                if abs(tower.x - x) < 50 and abs(tower.y - y) < 50:
                    return
                    
            tower = DebugTower(x, y, self.selected_tower_type)
            self.towers.append(tower)
            self.money -= 100
            
    def handle_event(self, event):
        """이벤트 처리"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos
            
            # 타워 타입 선택
            if y < 100:
                for i, tower_type in enumerate(self.tower_types):
                    if 50 + i * 130 <= x <= 170 + i * 130:
                        self.selected_tower_type = tower_type
                        return
                        
            # 타워 배치
            if self.selected_tower_type and y >= 100:
                self.place_tower(x, y)
                
    def update(self):
        """게임 상태 업데이트"""
        # 버그 이동
        for bug in self.bugs[:]:
            bug.move_along_path(self.path)
            
            # 끝에 도달
            if bug.path_index >= len(self.path) - 1:
                self.lives -= 1
                self.bugs.remove(bug)
                
        # 타워 공격
        for tower in self.towers:
            killed_bug = tower.attack(self.bugs)
            if killed_bug:
                self.bugs.remove(killed_bug)
                self.money += 50
                self.score += 100
                
        # 웨이브 관리
        if random.random() < 0.02:
            self.spawn_bug()
            
    def draw(self, screen, font):
        """모듈 그리기"""
        # 배경
        screen.fill((25, 25, 35))
        
        # 제목
        title = font.render("🔧 Bug Tower Defense Simulator", True, WHITE)
        screen.blit(title, (50, 20))
        
        # 게임 정보
        info = f"Wave: {self.wave} | Lives: {self.lives} | Money: ${self.money} | Score: {self.score}"
        info_text = font.render(info, True, WHITE)
        screen.blit(info_text, (50, 60))
        
        # 타워 선택 메뉴
        for i, tower_type in enumerate(self.tower_types):
            stats = {"DEBUGGER": BLUE, "LINTER": GREEN, "PROFILER": YELLOW, "UNIT_TEST": CYAN}
            color = stats.get(tower_type, BLUE)
            
            rect = pygame.Rect(50 + i * 130, 90, 120, 30)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, WHITE, rect, 1)
            
            tower_text = font.render(f"{tower_type} $100", True, WHITE)
            screen.blit(tower_text, (55 + i * 130, 95))
            
        # 게임 필드
        game_area = pygame.Rect(50, 130, 1150, 550)
        pygame.draw.rect(screen, DARK_GRAY, game_area)
        pygame.draw.rect(screen, WHITE, game_area, 2)
        
        # 경로 그리기
        for i in range(len(self.path) - 1):
            pygame.draw.line(screen, GRAY, self.path[i], self.path[i + 1], 3)
            
        # 버그
        for bug in self.bugs:
            bug.draw(screen, font)
            
        # 타워
        for tower in self.towers:
            tower.draw(screen, font)
            
        # 코드 분석 패널
        code_panel = pygame.Rect(1250, 130, 300, 400)
        pygame.draw.rect(screen, BLACK, code_panel)
        pygame.draw.rect(screen, RED, code_panel, 2)
        
        code_title = font.render("Code Analysis", True, RED)
        screen.blit(code_title, (1260, 140))
        
        # 발견된 버그
        y_offset = 170
        small_font = pygame.font.Font(None, 16)
        for bug_info in self.shared_data.bugs_found[:10]:
            bug_text = small_font.render(f"L{bug_info.get('line', '?')}: {bug_info['type'][:10]}", True, ORANGE)
            screen.blit(bug_text, (1260, y_offset))
            y_offset += 20

# ============= MAIN PLATFORM =============

class UltimateDeveloperPlatform:
    """통합 개발자 플랫폼"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("🚀 Ultimate Developer Platform - All-in-One")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 20)
        self.big_font = pygame.font.Font(None, 28)
        
        # 공유 데이터
        self.shared_data = SharedData()
        
        # 모듈 초기화
        self.modules = {
            PlatformMode.VISUAL_AUTOMATION: VisualAutomationModule(self.shared_data),
            PlatformMode.INTERACTIVE_EDUCATION: InteractiveEducationModule(self.shared_data),
            PlatformMode.DEBUG_SIMULATOR: DebugSimulatorModule(self.shared_data)
        }
        
        # 현재 모드
        self.current_mode = PlatformMode.VISUAL_AUTOMATION
        self.integrated_mode = False
        
        # 실행 상태
        self.running = True
        self.paused = False
        
    def draw_mode_selector(self):
        """모드 선택 UI"""
        # 탭 바
        tab_bar = pygame.Rect(0, 0, SCREEN_WIDTH, 40)
        pygame.draw.rect(self.screen, DARK_GRAY, tab_bar)
        
        # 각 모드 탭
        tab_width = SCREEN_WIDTH // 4
        for i, mode in enumerate(PlatformMode):
            x = i * tab_width
            rect = pygame.Rect(x, 0, tab_width, 40)
            
            # 현재 모드 하이라이트
            if mode == self.current_mode:
                pygame.draw.rect(self.screen, BLUE, rect)
            else:
                pygame.draw.rect(self.screen, GRAY, rect)
                
            pygame.draw.rect(self.screen, WHITE, rect, 1)
            
            # 모드 이름
            mode_text = self.font.render(mode.value, True, WHITE)
            text_rect = mode_text.get_rect(center=(x + tab_width // 2, 20))
            self.screen.blit(mode_text, text_rect)
            
    def draw_status_bar(self):
        """상태 바"""
        status_bar = pygame.Rect(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40)
        pygame.draw.rect(self.screen, DARK_GRAY, status_bar)
        
        # 상태 정보
        status_items = [
            f"Code Lines: {len(self.shared_data.user_code.split(chr(10)))}",
            f"Bugs Found: {len(self.shared_data.bugs_found)}",
            f"Knowledge: {self.shared_data.knowledge_points}",
            f"Challenges: {len(self.shared_data.completed_challenges)}",
        ]
        
        x_offset = 20
        for item in status_items:
            item_text = self.font.render(item, True, WHITE)
            self.screen.blit(item_text, (x_offset, SCREEN_HEIGHT - 30))
            x_offset += 200
            
    def draw_integrated_mode(self):
        """통합 모드 화면"""
        self.screen.fill((20, 20, 30))
        
        # 제목
        title = self.big_font.render("🎯 Integrated Mode - All Features Active", True, YELLOW)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - 200, 50))
        
        # 3개 모듈 미니 뷰
        # Visual Automation (좌상단)
        va_rect = pygame.Rect(50, 100, 500, 350)
        pygame.draw.rect(self.screen, DARK_GRAY, va_rect)
        pygame.draw.rect(self.screen, BLUE, va_rect, 2)
        va_title = self.font.render("Visual Automation", True, BLUE)
        self.screen.blit(va_title, (60, 110))
        
        # Interactive Education (우상단)
        ie_rect = pygame.Rect(600, 100, 500, 350)
        pygame.draw.rect(self.screen, DARK_GRAY, ie_rect)
        pygame.draw.rect(self.screen, GREEN, ie_rect, 2)
        ie_title = self.font.render("Interactive Education", True, GREEN)
        self.screen.blit(ie_title, (610, 110))
        
        # Debug Simulator (하단)
        ds_rect = pygame.Rect(300, 480, 500, 350)
        pygame.draw.rect(self.screen, DARK_GRAY, ds_rect)
        pygame.draw.rect(self.screen, RED, ds_rect, 2)
        ds_title = self.font.render("Debug Simulator", True, RED)
        self.screen.blit(ds_title, (310, 490))
        
        # 데이터 플로우 연결선
        # VA -> IE
        pygame.draw.line(self.screen, YELLOW, (550, 275), (600, 275), 3)
        # IE -> DS
        pygame.draw.line(self.screen, YELLOW, (850, 450), (550, 480), 3)
        # DS -> VA
        pygame.draw.line(self.screen, YELLOW, (300, 655), (300, 450), 3)
        
        # 중앙 정보 패널
        info_rect = pygame.Rect(1150, 100, 400, 700)
        pygame.draw.rect(self.screen, BLACK, info_rect)
        pygame.draw.rect(self.screen, WHITE, info_rect, 2)
        
        info_title = self.big_font.render("Shared Data", True, WHITE)
        self.screen.blit(info_title, (1250, 120))
        
        # 공유 데이터 표시
        y_offset = 160
        if self.shared_data.user_code:
            code_preview = self.font.render("Code Generated ✓", True, GREEN)
            self.screen.blit(code_preview, (1170, y_offset))
            y_offset += 30
            
        if self.shared_data.bugs_found:
            bugs_text = self.font.render(f"Bugs: {len(self.shared_data.bugs_found)} found", True, ORANGE)
            self.screen.blit(bugs_text, (1170, y_offset))
            y_offset += 30
            
        points_text = self.font.render(f"Knowledge: {self.shared_data.knowledge_points} pts", True, YELLOW)
        self.screen.blit(points_text, (1170, y_offset))
        y_offset += 30
        
        if self.shared_data.completed_challenges:
            for challenge in self.shared_data.completed_challenges[-5:]:
                ch_text = self.font.render(f"✓ {challenge}", True, CYAN)
                self.screen.blit(ch_text, (1170, y_offset))
                y_offset += 25
                
    def handle_events(self):
        """이벤트 처리"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.paused = not self.paused
                    
                # 모드 전환 (1-4 키)
                elif event.key == pygame.K_1:
                    self.current_mode = PlatformMode.VISUAL_AUTOMATION
                elif event.key == pygame.K_2:
                    self.current_mode = PlatformMode.INTERACTIVE_EDUCATION
                elif event.key == pygame.K_3:
                    self.current_mode = PlatformMode.DEBUG_SIMULATOR
                elif event.key == pygame.K_4:
                    self.current_mode = PlatformMode.INTEGRATED
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # 탭 클릭
                if event.pos[1] < 40:
                    tab_width = SCREEN_WIDTH // 4
                    tab_index = event.pos[0] // tab_width
                    modes = list(PlatformMode)
                    if tab_index < len(modes):
                        self.current_mode = modes[tab_index]
                        
            # 현재 모듈에 이벤트 전달
            if self.current_mode in self.modules and not self.paused:
                self.modules[self.current_mode].handle_event(event)
                
    def update(self):
        """상태 업데이트"""
        if self.paused:
            return
            
        # 현재 모듈 업데이트
        if self.current_mode in self.modules:
            module = self.modules[self.current_mode]
            if hasattr(module, 'update'):
                module.update()
                
    def draw(self):
        """화면 그리기"""
        self.screen.fill(BLACK)
        
        # 모드 선택 탭
        self.draw_mode_selector()
        
        # 메인 컨텐츠 영역
        content_area = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT - 80))
        
        if self.current_mode == PlatformMode.INTEGRATED:
            self.draw_integrated_mode()
        elif self.current_mode in self.modules:
            # 모듈별 화면 그리기
            module = self.modules[self.current_mode]
            module.draw(self.screen, self.font)
            
        # 상태 바
        self.draw_status_bar()
        
        # 일시정지 오버레이
        if self.paused:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            pause_text = self.big_font.render("PAUSED - Press ESC to resume", True, WHITE)
            text_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(pause_text, text_rect)
            
            # 조작법
            controls = [
                "1-4: Switch Modes",
                "ESC: Pause/Resume",
                "Mode-specific controls vary"
            ]
            y_offset = SCREEN_HEIGHT // 2 + 50
            for control in controls:
                ctrl_text = self.font.render(control, True, GRAY)
                ctrl_rect = ctrl_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
                self.screen.blit(ctrl_text, ctrl_rect)
                y_offset += 25
                
        pygame.display.flip()
        
    def run(self):
        """메인 루프"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    platform = UltimateDeveloperPlatform()
    platform.run()