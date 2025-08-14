"""
Ultimate Developer Platform - Enhanced Edition
완벽한 학습과 작업을 위한 올인원 개발 플랫폼
GitHub: https://github.com/yourusername/ultimate-dev-platform
"""

import pygame
import sys
import json
import time
import random
import ast
import subprocess
import os
import datetime
from typing import List, Dict, Any, Optional, Tuple, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from collections import defaultdict
import pickle

# Pygame 초기화
pygame.init()

# 화면 설정
SCREEN_WIDTH = 1600
SCREEN_HEIGHT = 900
FPS = 60

# 색상 팔레트 (다크 테마)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (46, 204, 113)
RED = (231, 76, 60)
BLUE = (52, 152, 219)
YELLOW = (241, 196, 15)
PURPLE = (155, 89, 182)
ORANGE = (230, 126, 34)
CYAN = (26, 188, 156)
GRAY = (149, 165, 166)
DARK_GRAY = (44, 62, 80)
LIGHT_GRAY = (189, 195, 199)
DARK_BG = (28, 40, 51)

class PlatformMode(Enum):
    """플랫폼 모드"""
    VISUAL_AUTOMATION = "🏭 Visual Automation"
    INTERACTIVE_EDUCATION = "📚 Interactive Education"
    DEBUG_SIMULATOR = "🔧 Debug Simulator"
    INTEGRATED = "🎯 Integrated Mode"
    LEARNING_DASHBOARD = "📊 Learning Dashboard"

# ============= ENHANCED SHARED COMPONENTS =============

@dataclass
class UserProfile:
    """사용자 프로필 및 진행 상황"""
    username: str = "Developer"
    level: int = 1
    experience: int = 0
    total_time_played: float = 0
    achievements: List[str] = field(default_factory=list)
    statistics: Dict[str, int] = field(default_factory=dict)
    preferences: Dict[str, Any] = field(default_factory=dict)
    
    def add_experience(self, amount: int):
        """경험치 추가 및 레벨업"""
        self.experience += amount
        # 레벨업 체크 (100 * level 경험치 필요)
        while self.experience >= self.level * 100:
            self.experience -= self.level * 100
            self.level += 1
            return True  # 레벨업!
        return False
    
    def unlock_achievement(self, achievement: str):
        """업적 해제"""
        if achievement not in self.achievements:
            self.achievements.append(achievement)
            return True
        return False

@dataclass
class LearningProgress:
    """학습 진행 상황 추적"""
    topics_completed: Dict[str, float] = field(default_factory=dict)
    code_written: int = 0
    bugs_fixed: int = 0
    challenges_solved: int = 0
    time_per_mode: Dict[str, float] = field(default_factory=dict)
    daily_streak: int = 0
    last_login: str = ""
    
    def update_topic_progress(self, topic: str, progress: float):
        """토픽별 진행률 업데이트"""
        self.topics_completed[topic] = min(100, 
            self.topics_completed.get(topic, 0) + progress)

@dataclass
class SharedData:
    """모듈 간 공유 데이터 (향상된 버전)"""
    user_code: str = ""
    current_challenge: Optional[Any] = None
    bugs_found: List[Dict] = field(default_factory=list)
    knowledge_points: int = 0
    completed_challenges: List[str] = field(default_factory=list)
    generated_flow: Optional[Dict] = None
    
    # 새로운 필드들
    user_profile: UserProfile = field(default_factory=UserProfile)
    learning_progress: LearningProgress = field(default_factory=LearningProgress)
    saved_projects: List[Dict] = field(default_factory=list)
    hint_used_count: int = 0
    current_session_start: float = field(default_factory=time.time)
    
    def save_to_file(self, filename: str = "progress.json"):
        """진행 상황 저장"""
        data = {
            "user_profile": asdict(self.user_profile),
            "learning_progress": asdict(self.learning_progress),
            "knowledge_points": self.knowledge_points,
            "completed_challenges": self.completed_challenges,
            "saved_projects": self.saved_projects
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_from_file(self, filename: str = "progress.json"):
        """진행 상황 불러오기"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.user_profile = UserProfile(**data.get("user_profile", {}))
                self.learning_progress = LearningProgress(**data.get("learning_progress", {}))
                self.knowledge_points = data.get("knowledge_points", 0)
                self.completed_challenges = data.get("completed_challenges", [])
                self.saved_projects = data.get("saved_projects", [])
        except FileNotFoundError:
            pass  # 첫 실행시 파일 없음

class CodeExecutor:
    """안전한 코드 실행 환경"""
    @staticmethod
    def execute_python(code: str, timeout: int = 5) -> Dict[str, str]:
        """Python 코드 안전하게 실행"""
        try:
            # 임시 파일에 코드 저장
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # 서브프로세스로 실행
            result = subprocess.run(
                [sys.executable, temp_file],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            # 임시 파일 삭제
            os.unlink(temp_file)
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": "",
                "error": "Execution timeout (infinite loop?)"
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e)
            }

class HintSystem:
    """지능형 힌트 시스템"""
    def __init__(self):
        self.hints_db = {
            "variables": [
                "변수는 데이터를 저장하는 상자입니다",
                "변수명 = 값 형태로 할당합니다",
                "예: x = 10, name = 'Alice'",
                "변수명은 의미있게 지으세요"
            ],
            "loops": [
                "반복문은 같은 작업을 여러 번 수행합니다",
                "for i in range(n): 구조를 사용하세요",
                "while 조건: 으로 조건 기반 반복",
                "break로 루프 탈출, continue로 다음 반복"
            ],
            "functions": [
                "함수는 재사용 가능한 코드 블록입니다",
                "def 함수명(매개변수): 로 정의",
                "return으로 값을 반환합니다",
                "함수는 한 가지 일만 하도록 설계하세요"
            ],
            "debugging": [
                "print()로 중간 값을 확인하세요",
                "오류 메시지를 자세히 읽어보세요",
                "한 줄씩 실행하며 문제를 찾으세요",
                "변수 타입이 맞는지 확인하세요"
            ]
        }
        self.current_hint_index = defaultdict(int)
    
    def get_hint(self, topic: str, level: int = 1) -> str:
        """주제와 레벨에 맞는 힌트 제공"""
        if topic in self.hints_db:
            hints = self.hints_db[topic]
            index = self.current_hint_index[topic] % len(hints)
            self.current_hint_index[topic] += 1
            
            # 레벨에 따라 힌트 상세도 조정
            if level <= 2:
                return f"💡 힌트: {hints[index]}"
            else:
                return f"💡 {hints[index][:len(hints[index])//2]}..."  # 고레벨은 힌트 일부만
        return "💡 스스로 생각해보세요!"

class AchievementSystem:
    """업적 시스템"""
    def __init__(self):
        self.achievements = {
            "first_code": {"name": "첫 코드", "desc": "첫 코드를 작성했습니다", "xp": 10},
            "bug_hunter": {"name": "버그 헌터", "desc": "버그 10개 수정", "xp": 50},
            "flow_master": {"name": "플로우 마스터", "desc": "복잡한 플로우 생성", "xp": 30},
            "speed_coder": {"name": "스피드 코더", "desc": "1분 안에 챌린지 해결", "xp": 40},
            "persistent": {"name": "끈기왕", "desc": "7일 연속 접속", "xp": 100},
            "polyglot": {"name": "폴리글랏", "desc": "3가지 언어로 코드 작성", "xp": 75},
            "debugger": {"name": "디버거", "desc": "복잡한 버그 해결", "xp": 60},
            "teacher": {"name": "선생님", "desc": "다른 사람 도움", "xp": 80},
            "architect": {"name": "아키텍트", "desc": "대규모 프로젝트 설계", "xp": 150},
            "perfectionist": {"name": "완벽주의자", "desc": "100% 정확도 달성", "xp": 200}
        }
    
    def check_achievement(self, user_profile: UserProfile, 
                         learning_progress: LearningProgress) -> List[str]:
        """업적 달성 체크"""
        unlocked = []
        
        if learning_progress.code_written >= 1 and "first_code" not in user_profile.achievements:
            if user_profile.unlock_achievement("first_code"):
                unlocked.append("first_code")
                
        if learning_progress.bugs_fixed >= 10 and "bug_hunter" not in user_profile.achievements:
            if user_profile.unlock_achievement("bug_hunter"):
                unlocked.append("bug_hunter")
                
        if learning_progress.daily_streak >= 7 and "persistent" not in user_profile.achievements:
            if user_profile.unlock_achievement("persistent"):
                unlocked.append("persistent")
                
        return unlocked

# ============= ENHANCED VISUAL AUTOMATION MODULE =============

class EnhancedVisualAutomationModule:
    """향상된 비주얼 자동화 모듈"""
    def __init__(self, shared_data: SharedData):
        self.shared_data = shared_data
        self.blocks: List['CodeBlock'] = []
        self.connections: List[Tuple['CodeBlock', 'CodeBlock']] = []
        self.selected_block: Optional['CodeBlock'] = None
        self.drag_offset = (0, 0)
        
        # 코드 실행
        self.executor = CodeExecutor()
        self.execution_result = None
        
        # 템플릿 시스템
        self.templates = {
            "File I/O": [
                {"type": "READ", "params": {"source": "input.txt"}},
                {"type": "PROCESSOR", "params": {"operation": "process"}},
                {"type": "WRITE", "params": {"target": "output.txt"}}
            ],
            "Web Scraping": [
                {"type": "IMPORT", "params": {"module": "requests"}},
                {"type": "FETCH", "params": {"url": "https://api.example.com"}},
                {"type": "PARSE", "params": {"format": "json"}},
                {"type": "SAVE", "params": {"file": "data.json"}}
            ],
            "Data Analysis": [
                {"type": "IMPORT", "params": {"module": "pandas"}},
                {"type": "LOAD", "params": {"file": "data.csv"}},
                {"type": "ANALYZE", "params": {"method": "describe"}},
                {"type": "VISUALIZE", "params": {"chart": "bar"}}
            ]
        }
        
        # 자연어 입력
        self.nl_input = ""
        self.input_active = False
        self.suggestions = []
        
        # 코드 히스토리
        self.code_history = []
        self.history_index = -1
        
    def get_suggestions(self, text: str) -> List[str]:
        """자동완성 제안"""
        keywords = [
            "파일을 읽어서", "데이터를 처리하고", "결과를 저장",
            "반복문으로", "조건에 따라", "함수를 만들어",
            "API 호출", "데이터베이스 연결", "그래프 그리기"
        ]
        return [k for k in keywords if text.lower() in k.lower()][:5]
    
    def apply_template(self, template_name: str):
        """템플릿 적용"""
        if template_name in self.templates:
            self.blocks.clear()
            self.connections.clear()
            
            template = self.templates[template_name]
            x, y = 100, 200
            prev_block = None
            
            for block_data in template:
                block = CodeBlock(
                    block_data["type"], 
                    block_data["type"], 
                    x, y, 
                    self.get_block_color(block_data["type"])
                )
                block.params = block_data.get("params", {})
                
                if prev_block:
                    prev_block.connected_to = block
                    self.connections.append((prev_block, block))
                    
                self.blocks.append(block)
                prev_block = block
                x += 180
                
            self.generate_code()
            
    def get_block_color(self, block_type: str) -> Tuple:
        """블록 타입별 색상"""
        colors = {
            "READ": GREEN, "WRITE": BLUE, "OPERATION": ORANGE,
            "CONTROL": PURPLE, "LOOP": CYAN, "FUNCTION": RED,
            "PRINT": GRAY, "IMPORT": YELLOW, "FETCH": CYAN,
            "PARSE": GREEN, "SAVE": BLUE, "LOAD": GREEN,
            "ANALYZE": ORANGE, "VISUALIZE": PURPLE
        }
        return colors.get(block_type, GRAY)
    
    def generate_code(self) -> str:
        """플로우를 실행 가능한 코드로 변환"""
        if not self.blocks:
            return "# No blocks to generate code from"
            
        code_lines = [
            "#!/usr/bin/env python3",
            "# Auto-generated by Ultimate Developer Platform",
            f"# Generated at: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "import time",
            "import json",
            ""
        ]
        
        # 필요한 import 추가
        imports_needed = set()
        for block in self.blocks:
            if block.type == "IMPORT":
                imports_needed.add(f"import {block.params.get('module', 'os')}")
            elif block.type in ["FETCH"]:
                imports_needed.add("import requests")
            elif block.type in ["ANALYZE", "VISUALIZE"]:
                imports_needed.add("import pandas as pd")
                imports_needed.add("import matplotlib.pyplot as plt")
                
        for imp in sorted(imports_needed):
            code_lines.append(imp)
            
        if imports_needed:
            code_lines.append("")
            
        code_lines.append("def main():")
        
        # 블록을 코드로 변환
        indent_level = 1
        for i, block in enumerate(self.blocks):
            indent = "    " * indent_level
            
            if block.type == "READ":
                code_lines.append(f"{indent}with open('{block.params.get('source', 'input.txt')}', 'r') as f:")
                code_lines.append(f"{indent}    data = f.read()")
                
            elif block.type == "WRITE":
                code_lines.append(f"{indent}with open('{block.params.get('target', 'output.txt')}', 'w') as f:")
                code_lines.append(f"{indent}    f.write(str(result))")
                
            elif block.type == "OPERATION":
                code_lines.append(f"{indent}result = {block.params.get('operation', 'data')}")
                
            elif block.type == "CONTROL":
                code_lines.append(f"{indent}if {block.params.get('condition', 'True')}:")
                indent_level += 1
                
            elif block.type == "LOOP":
                code_lines.append(f"{indent}for i in range({block.params.get('count', '10')}):")
                indent_level += 1
                
            elif block.type == "FUNCTION":
                code_lines.append(f"{indent}def {block.params.get('name', 'process')}():")
                indent_level += 1
                
            elif block.type == "PRINT":
                code_lines.append(f"{indent}print({block.params.get('message', 'result')})")
                
            elif block.type == "FETCH":
                code_lines.append(f"{indent}response = requests.get('{block.params.get('url', '')}')")
                code_lines.append(f"{indent}data = response.json()")
                
            elif block.type == "PARSE":
                code_lines.append(f"{indent}parsed = json.loads(data)")
                
            elif block.type == "ANALYZE":
                code_lines.append(f"{indent}df = pd.DataFrame(data)")
                code_lines.append(f"{indent}result = df.describe()")
                
            elif block.type == "VISUALIZE":
                code_lines.append(f"{indent}plt.figure(figsize=(10, 6))")
                code_lines.append(f"{indent}plt.bar(range(len(data)), data)")
                code_lines.append(f"{indent}plt.show()")
                
        code_lines.extend([
            "",
            "if __name__ == '__main__':",
            "    main()"
        ])
        
        code = "\n".join(code_lines)
        self.shared_data.user_code = code
        
        # 코드 히스토리에 추가
        if not self.code_history or self.code_history[-1] != code:
            self.code_history.append(code)
            self.history_index = len(self.code_history) - 1
            
        return code
    
    def execute_code(self):
        """생성된 코드 실행"""
        if self.shared_data.user_code:
            self.execution_result = self.executor.execute_python(self.shared_data.user_code)
            
            # 학습 진행 상황 업데이트
            self.shared_data.learning_progress.code_written += 1
            
            if self.execution_result["success"]:
                self.shared_data.user_profile.add_experience(10)
            else:
                # 오류 분석하여 버그로 추가
                error_line = self.parse_error_line(self.execution_result["error"])
                if error_line:
                    self.shared_data.bugs_found.append({
                        "type": "RUNTIME_ERROR",
                        "line": error_line,
                        "message": self.execution_result["error"]
                    })
                    
    def parse_error_line(self, error_msg: str) -> Optional[int]:
        """에러 메시지에서 라인 번호 추출"""
        import re
        match = re.search(r'line (\d+)', error_msg)
        if match:
            return int(match.group(1))
        return None
    
    def undo(self):
        """실행 취소"""
        if self.history_index > 0:
            self.history_index -= 1
            self.shared_data.user_code = self.code_history[self.history_index]
            
    def redo(self):
        """다시 실행"""
        if self.history_index < len(self.code_history) - 1:
            self.history_index += 1
            self.shared_data.user_code = self.code_history[self.history_index]

class CodeBlock:
    """향상된 코드 블록"""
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
        self.is_highlighted = False
        self.animation_offset = 0
        
    def draw(self, screen, font):
        """블록 그리기 (애니메이션 포함)"""
        # 하이라이트 애니메이션
        if self.is_highlighted:
            self.animation_offset = (self.animation_offset + 1) % 20
            glow_size = 2 + self.animation_offset // 5
            glow_color = (*self.color, 100)
            for i in range(glow_size):
                pygame.draw.rect(screen, glow_color, 
                               (self.x - i, self.y - i, 
                                self.width + i*2, self.height + i*2), 1)
        
        # 블록 본체
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, WHITE if self.is_highlighted else BLACK, 
                        (self.x, self.y, self.width, self.height), 2)
        
        # 텍스트
        text_color = BLACK if self.color == YELLOW else WHITE
        text = font.render(self.code[:20], True, text_color)
        text_rect = text.get_rect(center=(self.x + self.width//2, self.y + self.height//2))
        screen.blit(text, text_rect)
        
        # 연결선
        if self.connected_to:
            start_pos = (self.x + self.width//2, self.y + self.height)
            end_pos = (self.connected_to.x + self.connected_to.width//2, self.connected_to.y)
            
            # 곡선 연결선
            import math
            mid_x = (start_pos[0] + end_pos[0]) // 2
            mid_y = (start_pos[1] + end_pos[1]) // 2 - 20
            
            # 베지어 곡선 근사
            points = []
            for t in range(0, 11):
                t = t / 10
                x = (1-t)**2 * start_pos[0] + 2*(1-t)*t * mid_x + t**2 * end_pos[0]
                y = (1-t)**2 * start_pos[1] + 2*(1-t)*t * mid_y + t**2 * end_pos[1]
                points.append((int(x), int(y)))
                
            for i in range(len(points) - 1):
                pygame.draw.line(screen, YELLOW, points[i], points[i+1], 3)
                
    def contains_point(self, x: int, y: int) -> bool:
        """점이 블록 내부에 있는지 확인"""
        return (self.x <= x <= self.x + self.width and 
                self.y <= y <= self.y + self.height)

# ============= ENHANCED EDUCATION MODULE =============

class Challenge:
    """프로그래밍 챌린지"""
    def __init__(self, title: str, description: str, difficulty: int, 
                 test_cases: List[Dict], solution: str, hints: List[str]):
        self.title = title
        self.description = description
        self.difficulty = difficulty
        self.test_cases = test_cases
        self.solution = solution
        self.hints = hints
        self.time_limit = 300 - (difficulty * 30)  # 난이도별 시간 제한
        self.start_time = time.time()
        self.attempts = 0
        self.hints_used = 0
        
    def check_solution(self, user_code: str) -> Dict:
        """솔루션 검증"""
        self.attempts += 1
        executor = CodeExecutor()
        
        passed_tests = 0
        total_tests = len(self.test_cases)
        results = []
        
        for test in self.test_cases:
            # 테스트 케이스로 코드 실행
            test_code = f"""
{user_code}

# Test case
input_data = {test.get('input', '')}
expected = {test.get('output', '')}
result = solution(input_data) if 'solution' in dir() else None
print(result == expected)
"""
            result = executor.execute_python(test_code, timeout=2)
            
            if result["success"] and "True" in result["output"]:
                passed_tests += 1
                results.append({"passed": True, "test": test})
            else:
                results.append({"passed": False, "test": test, "error": result.get("error", "")})
                
        return {
            "passed": passed_tests == total_tests,
            "score": (passed_tests / total_tests) * 100,
            "results": results,
            "time_taken": time.time() - self.start_time,
            "attempts": self.attempts
        }
    
    def get_hint(self) -> str:
        """힌트 제공"""
        if self.hints_used < len(self.hints):
            hint = self.hints[self.hints_used]
            self.hints_used += 1
            return hint
        return "더 이상 힌트가 없습니다. 스스로 해결해보세요!"

class EnhancedEducationModule:
    """향상된 교육 모듈"""
    def __init__(self, shared_data: SharedData):
        self.shared_data = shared_data
        self.hint_system = HintSystem()
        
        # 챌린지 데이터베이스
        self.challenges = self.load_challenges()
        self.current_challenge: Optional[Challenge] = None
        self.challenge_index = 0
        
        # 게임 요소
        self.player_x = 400
        self.player_y = 300
        self.player_health = 100
        self.player_energy = 100
        self.bugs: List['Bug'] = []
        self.towers: List['Tower'] = []
        self.projectiles: List['Projectile'] = []
        
        # 학습 통계
        self.session_stats = {
            "challenges_attempted": 0,
            "challenges_completed": 0,
            "hints_used": 0,
            "total_time": 0,
            "accuracy": 0
        }
        
        # UI 상태
        self.show_editor = False
        self.show_solution = False
        self.user_input = ""
        self.editor_feedback = ""
        
        # 파티클 효과
        self.particles: List['Particle'] = []
        
    def load_challenges(self) -> List[Challenge]:
        """챌린지 로드"""
        challenges = [
            Challenge(
                title="Hello World",
                description="Create a function that returns 'Hello, World!'",
                difficulty=1,
                test_cases=[
                    {"input": "", "output": "Hello, World!"}
                ],
                solution="def solution(input_data):\n    return 'Hello, World!'",
                hints=[
                    "함수를 정의하려면 def를 사용하세요",
                    "return 키워드로 값을 반환합니다",
                    "문자열은 따옴표로 감쌉니다"
                ]
            ),
            Challenge(
                title="Sum of Two",
                description="Create a function that returns the sum of two numbers",
                difficulty=1,
                test_cases=[
                    {"input": "[2, 3]", "output": "5"},
                    {"input": "[10, 20]", "output": "30"},
                    {"input": "[-5, 5]", "output": "0"}
                ],
                solution="def solution(input_data):\n    return sum(input_data)",
                hints=[
                    "입력은 리스트 형태입니다",
                    "sum() 함수를 사용하거나 직접 더하세요",
                    "input_data[0] + input_data[1]"
                ]
            ),
            Challenge(
                title="FizzBuzz",
                description="Return 'Fizz' for multiples of 3, 'Buzz' for 5, 'FizzBuzz' for both",
                difficulty=2,
                test_cases=[
                    {"input": "3", "output": "Fizz"},
                    {"input": "5", "output": "Buzz"},
                    {"input": "15", "output": "FizzBuzz"},
                    {"input": "7", "output": "7"}
                ],
                solution="""def solution(input_data):
    n = input_data
    if n % 15 == 0:
        return 'FizzBuzz'
    elif n % 3 == 0:
        return 'Fizz'
    elif n % 5 == 0:
        return 'Buzz'
    else:
        return str(n)""",
                hints=[
                    "나머지 연산자 %를 사용하세요",
                    "15의 배수를 먼저 체크해야 합니다",
                    "조건문 순서가 중요합니다"
                ]
            ),
            Challenge(
                title="Palindrome Check",
                description="Check if a string is a palindrome",
                difficulty=2,
                test_cases=[
                    {"input": "'racecar'", "output": "True"},
                    {"input": "'hello'", "output": "False"},
                    {"input": "'A man a plan a canal Panama'", "output": "True"}
                ],
                solution="""def solution(input_data):
    s = input_data.lower().replace(' ', '')
    return s == s[::-1]""",
                hints=[
                    "문자열을 뒤집으려면 [::-1]을 사용하세요",
                    "대소문자와 공백을 처리해야 합니다",
                    "lower()와 replace()를 활용하세요"
                ]
            ),
            Challenge(
                title="Prime Number",
                description="Check if a number is prime",
                difficulty=3,
                test_cases=[
                    {"input": "2", "output": "True"},
                    {"input": "17", "output": "True"},
                    {"input": "4", "output": "False"},
                    {"input": "1", "output": "False"}
                ],
                solution="""def solution(input_data):
    n = input_data
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True""",
                hints=[
                    "2부터 √n까지만 확인하면 됩니다",
                    "1과 자기 자신으로만 나누어지는 수",
                    "제곱근까지만 확인하는 이유를 생각해보세요"
                ]
            )
        ]
        return challenges
    
    def start_challenge(self, index: int = None):
        """챌린지 시작"""
        if index is not None:
            self.challenge_index = index
            
        if 0 <= self.challenge_index < len(self.challenges):
            self.current_challenge = self.challenges[self.challenge_index]
            self.session_stats["challenges_attempted"] += 1
            self.user_input = ""
            self.editor_feedback = ""
            
    def submit_solution(self):
        """솔루션 제출"""
        if not self.current_challenge or not self.user_input:
            return
            
        result = self.current_challenge.check_solution(self.user_input)
        
        if result["passed"]:
            # 성공!
            self.session_stats["challenges_completed"] += 1
            self.shared_data.completed_challenges.append(self.current_challenge.title)
            
            # 경험치 및 포인트 계산
            base_xp = 50 * self.current_challenge.difficulty
            time_bonus = max(0, 100 - int(result["time_taken"]))
            accuracy_bonus = int(result["score"])
            total_xp = base_xp + time_bonus + accuracy_bonus
            
            self.shared_data.user_profile.add_experience(total_xp)
            self.shared_data.knowledge_points += base_xp
            
            # 파티클 효과
            self.create_success_particles()
            
            self.editor_feedback = f"✅ 정답! +{total_xp} XP"
            
            # 다음 챌린지로
            self.challenge_index += 1
            
        else:
            # 실패
            self.editor_feedback = f"❌ {result['score']:.0f}% 통과\n"
            for r in result["results"]:
                if not r["passed"]:
                    self.editor_feedback += f"실패: {r['test']['input']} → {r['test']['output']}\n"
                    
    def create_success_particles(self):
        """성공 파티클 효과 생성"""
        for _ in range(20):
            self.particles.append(
                Particle(
                    self.player_x, self.player_y,
                    random.uniform(-5, 5), random.uniform(-5, 5),
                    random.choice([GREEN, YELLOW, BLUE]),
                    30
                )
            )

class Particle:
    """파티클 효과"""
    def __init__(self, x: float, y: float, vx: float, vy: float, color: Tuple, lifetime: int):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        
    def update(self):
        """파티클 업데이트"""
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.5  # 중력
        self.lifetime -= 1
        
    def draw(self, screen):
        """파티클 그리기"""
        if self.lifetime > 0:
            alpha = self.lifetime / self.max_lifetime
            size = int(5 * alpha)
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)

class Bug:
    """버그 (적)"""
    def __init__(self, bug_type: str, x: int, y: int, level: int = 1):
        self.type = bug_type
        self.x = x
        self.y = y
        self.level = level
        self.health = 50 * level
        self.max_health = self.health
        self.speed = 1 + level * 0.2
        self.color = self.get_color()
        self.size = 15 + level * 2
        self.value = 10 * level
        
    def get_color(self) -> Tuple:
        """버그 타입별 색상"""
        colors = {
            "syntax": RED,
            "logic": ORANGE,
            "runtime": YELLOW,
            "memory": PURPLE,
            "performance": CYAN
        }
        return colors.get(self.type, RED)
        
    def move_towards(self, target_x: int, target_y: int):
        """타겟을 향해 이동"""
        dx = target_x - self.x
        dy = target_y - self.y
        distance = (dx**2 + dy**2) ** 0.5
        
        if distance > 0:
            self.x += dx / distance * self.speed
            self.y += dy / distance * self.speed
            
    def take_damage(self, damage: int) -> bool:
        """데미지 받기"""
        self.health -= damage
        return self.health <= 0
        
    def draw(self, screen, font):
        """버그 그리기"""
        # 그림자
        pygame.draw.circle(screen, DARK_GRAY, 
                         (int(self.x + 2), int(self.y + 2)), self.size)
        
        # 본체
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.size, 2)
        
        # 타입 표시
        bug_text = font.render(self.type[:3].upper(), True, WHITE)
        screen.blit(bug_text, (self.x - 10, self.y - 5))
        
        # 체력바
        if self.health < self.max_health:
            bar_width = 30
            bar_height = 4
            bar_x = self.x - bar_width // 2
            bar_y = self.y - self.size - 10
            
            pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
            health_percent = self.health / self.max_health
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, bar_width * health_percent, bar_height))

class Tower:
    """타워 (디버깅 도구)"""
    def __init__(self, x: int, y: int, tower_type: str):
        self.x = x
        self.y = y
        self.type = tower_type
        self.level = 1
        self.damage = self.get_base_damage()
        self.range = self.get_base_range()
        self.fire_rate = 1000  # milliseconds
        self.last_shot = 0
        self.color = self.get_color()
        self.target = None
        self.rotation = 0
        
    def get_base_damage(self) -> int:
        """타워 타입별 기본 데미지"""
        damages = {
            "debugger": 20,
            "linter": 15,
            "profiler": 10,
            "tester": 25
        }
        return damages.get(self.type, 15)
        
    def get_base_range(self) -> int:
        """타워 타입별 기본 사거리"""
        ranges = {
            "debugger": 150,
            "linter": 100,
            "profiler": 200,
            "tester": 120
        }
        return ranges.get(self.type, 100)
        
    def get_color(self) -> Tuple:
        """타워 타입별 색상"""
        colors = {
            "debugger": BLUE,
            "linter": GREEN,
            "profiler": YELLOW,
            "tester": CYAN
        }
        return colors.get(self.type, GRAY)
        
    def can_shoot(self, bug: Bug) -> bool:
        """버그를 공격할 수 있는지 확인"""
        distance = ((bug.x - self.x)**2 + (bug.y - self.y)**2) ** 0.5
        current_time = pygame.time.get_ticks()
        return distance <= self.range and current_time - self.last_shot > self.fire_rate
        
    def shoot(self, bug: Bug) -> Optional['Projectile']:
        """발사체 생성"""
        if self.can_shoot(bug):
            self.last_shot = pygame.time.get_ticks()
            self.target = bug
            
            # 회전 각도 계산
            import math
            dx = bug.x - self.x
            dy = bug.y - self.y
            self.rotation = math.atan2(dy, dx)
            
            return Projectile(self.x, self.y, bug, self.damage, self.color)
        return None
        
    def upgrade(self):
        """타워 업그레이드"""
        self.level += 1
        self.damage = int(self.damage * 1.5)
        self.range = int(self.range * 1.2)
        self.fire_rate = int(self.fire_rate * 0.9)
        
    def draw(self, screen, font):
        """타워 그리기"""
        # 사거리 표시 (타겟팅 중일 때만)
        if self.target:
            pygame.draw.circle(screen, (*self.color, 30), 
                             (int(self.x), int(self.y)), self.range, 1)
            
        # 타워 본체
        tower_size = 20
        
        # 그림자
        pygame.draw.rect(screen, DARK_GRAY,
                        (self.x - tower_size + 2, self.y - tower_size + 2,
                         tower_size * 2, tower_size * 2))
        
        # 본체
        pygame.draw.rect(screen, self.color,
                        (self.x - tower_size, self.y - tower_size,
                         tower_size * 2, tower_size * 2))
        pygame.draw.rect(screen, BLACK,
                        (self.x - tower_size, self.y - tower_size,
                         tower_size * 2, tower_size * 2), 2)
                         
        # 포탑 (회전)
        if self.target:
            import math
            end_x = self.x + math.cos(self.rotation) * 25
            end_y = self.y + math.sin(self.rotation) * 25
            pygame.draw.line(screen, self.color, 
                           (self.x, self.y), (end_x, end_y), 5)
            
        # 레벨 표시
        if self.level > 1:
            level_text = font.render(f"Lv{self.level}", True, WHITE)
            screen.blit(level_text, (self.x - 10, self.y - 35))

class Projectile:
    """발사체"""
    def __init__(self, x: float, y: float, target: Bug, damage: int, color: Tuple):
        self.x = x
        self.y = y
        self.target = target
        self.damage = damage
        self.color = color
        self.speed = 10
        self.trail = []
        
    def update(self) -> bool:
        """발사체 이동"""
        if not self.target:
            return False
            
        # 이전 위치 저장 (트레일 효과)
        self.trail.append((self.x, self.y))
        if len(self.trail) > 5:
            self.trail.pop(0)
            
        # 타겟을 향해 이동
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        distance = (dx**2 + dy**2) ** 0.5
        
        if distance < self.speed:
            # 타겟에 도달
            return True
        else:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
            return False
            
    def draw(self, screen):
        """발사체 그리기"""
        # 트레일 효과
        for i, pos in enumerate(self.trail):
            alpha = (i + 1) / len(self.trail)
            size = int(3 * alpha)
            pygame.draw.circle(screen, self.color, 
                             (int(pos[0]), int(pos[1])), size)
            
        # 발사체 본체
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 5)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 5, 1)

# ============= LEARNING DASHBOARD =============

class LearningDashboard:
    """학습 대시보드"""
    def __init__(self, shared_data: SharedData):
        self.shared_data = shared_data
        self.achievement_system = AchievementSystem()
        
    def draw(self, screen, font, big_font):
        """대시보드 그리기"""
        screen.fill(DARK_BG)
        
        # 타이틀
        title = big_font.render("📊 Learning Dashboard", True, WHITE)
        screen.blit(title, (50, 30))
        
        # 프로필 섹션
        self.draw_profile_section(screen, font, 50, 100)
        
        # 진행 상황 섹션
        self.draw_progress_section(screen, font, 450, 100)
        
        # 업적 섹션
        self.draw_achievements_section(screen, font, 850, 100)
        
        # 통계 섹션
        self.draw_statistics_section(screen, font, 50, 400)
        
        # 스킬 트리
        self.draw_skill_tree(screen, font, 850, 400)
        
    def draw_profile_section(self, screen, font, x, y):
        """프로필 섹션"""
        profile = self.shared_data.user_profile
        
        # 배경
        pygame.draw.rect(screen, DARK_GRAY, (x, y, 350, 250))
        pygame.draw.rect(screen, CYAN, (x, y, 350, 250), 2)
        
        # 타이틀
        title = font.render("👤 Profile", True, CYAN)
        screen.blit(title, (x + 10, y + 10))
        
        # 정보
        info = [
            f"Name: {profile.username}",
            f"Level: {profile.level}",
            f"Experience: {profile.experience}/{profile.level * 100}",
            f"Total Time: {profile.total_time_played // 3600:.1f} hours",
            f"Achievements: {len(profile.achievements)}"
        ]
        
        y_offset = y + 50
        for line in info:
            text = font.render(line, True, WHITE)
            screen.blit(text, (x + 20, y_offset))
            y_offset += 30
            
        # 경험치 바
        bar_width = 310
        bar_height = 20
        bar_x = x + 20
        bar_y = y + 200
        
        pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        xp_percent = profile.experience / (profile.level * 100)
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, bar_width * xp_percent, bar_height))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)
        
        xp_text = font.render(f"{int(xp_percent * 100)}%", True, WHITE)
        screen.blit(xp_text, (bar_x + bar_width // 2 - 20, bar_y + 2))
        
    def draw_progress_section(self, screen, font, x, y):
        """진행 상황 섹션"""
        progress = self.shared_data.learning_progress
        
        # 배경
        pygame.draw.rect(screen, DARK_GRAY, (x, y, 350, 250))
        pygame.draw.rect(screen, GREEN, (x, y, 350, 250), 2)
        
        # 타이틀
        title = font.render("📈 Progress", True, GREEN)
        screen.blit(title, (x + 10, y + 10))
        
        # 토픽별 진행률
        topics = [
            ("Variables", progress.topics_completed.get("variables", 0)),
            ("Loops", progress.topics_completed.get("loops", 0)),
            ("Functions", progress.topics_completed.get("functions", 0)),
            ("Classes", progress.topics_completed.get("classes", 0)),
            ("Algorithms", progress.topics_completed.get("algorithms", 0))
        ]
        
        y_offset = y + 50
        for topic, completion in topics:
            # 레이블
            label = font.render(topic, True, WHITE)
            screen.blit(label, (x + 20, y_offset))
            
            # 진행 바
            bar_x = x + 150
            bar_width = 180
            bar_height = 15
            
            pygame.draw.rect(screen, DARK_GRAY, (bar_x, y_offset, bar_width, bar_height))
            pygame.draw.rect(screen, GREEN, (bar_x, y_offset, bar_width * (completion / 100), bar_height))
            pygame.draw.rect(screen, WHITE, (bar_x, y_offset, bar_width, bar_height), 1)
            
            # 퍼센트
            percent_text = font.render(f"{completion:.0f}%", True, WHITE)
            screen.blit(percent_text, (bar_x + bar_width - 35, y_offset))
            
            y_offset += 35
            
    def draw_achievements_section(self, screen, font, x, y):
        """업적 섹션"""
        # 배경
        pygame.draw.rect(screen, DARK_GRAY, (x, y, 350, 250))
        pygame.draw.rect(screen, YELLOW, (x, y, 350, 250), 2)
        
        # 타이틀
        title = font.render("🏆 Achievements", True, YELLOW)
        screen.blit(title, (x + 10, y + 10))
        
        # 업적 목록
        unlocked = self.shared_data.user_profile.achievements
        all_achievements = self.achievement_system.achievements
        
        y_offset = y + 50
        displayed = 0
        
        for ach_id, ach_data in all_achievements.items():
            if displayed >= 6:  # 최대 6개 표시
                break
                
            is_unlocked = ach_id in unlocked
            
            # 아이콘
            icon_color = YELLOW if is_unlocked else GRAY
            pygame.draw.circle(screen, icon_color, (x + 30, y_offset + 8), 8)
            
            # 이름
            name_color = WHITE if is_unlocked else GRAY
            name_text = font.render(ach_data["name"], True, name_color)
            screen.blit(name_text, (x + 50, y_offset))
            
            # XP
            xp_text = font.render(f"+{ach_data['xp']} XP", True, GREEN if is_unlocked else GRAY)
            screen.blit(xp_text, (x + 280, y_offset))
            
            y_offset += 30
            displayed += 1
            
    def draw_statistics_section(self, screen, font, x, y):
        """통계 섹션"""
        # 배경
        pygame.draw.rect(screen, DARK_GRAY, (x, y, 750, 200))
        pygame.draw.rect(screen, PURPLE, (x, y, 750, 200), 2)
        
        # 타이틀
        title = font.render("📊 Statistics", True, PURPLE)
        screen.blit(title, (x + 10, y + 10))
        
        # 통계 데이터
        progress = self.shared_data.learning_progress
        stats = [
            ("Code Written", f"{progress.code_written} lines"),
            ("Bugs Fixed", f"{progress.bugs_fixed}"),
            ("Challenges Solved", f"{progress.challenges_solved}"),
            ("Daily Streak", f"{progress.daily_streak} days"),
            ("Knowledge Points", f"{self.shared_data.knowledge_points}"),
            ("Projects Saved", f"{len(self.shared_data.saved_projects)}")
        ]
        
        # 2열로 표시
        col1_x = x + 20
        col2_x = x + 400
        y_offset = y + 50
        
        for i, (label, value) in enumerate(stats):
            if i < 3:
                stat_x = col1_x
                stat_y = y_offset + i * 40
            else:
                stat_x = col2_x
                stat_y = y_offset + (i - 3) * 40
                
            # 레이블
            label_text = font.render(f"{label}:", True, WHITE)
            screen.blit(label_text, (stat_x, stat_y))
            
            # 값
            value_text = font.render(value, True, CYAN)
            screen.blit(value_text, (stat_x + 200, stat_y))
            
    def draw_skill_tree(self, screen, font, x, y):
        """스킬 트리"""
        # 배경
        pygame.draw.rect(screen, DARK_GRAY, (x, y, 350, 200))
        pygame.draw.rect(screen, ORANGE, (x, y, 350, 200), 2)
        
        # 타이틀
        title = font.render("🌳 Skill Tree", True, ORANGE)
        screen.blit(title, (x + 10, y + 10))
        
        # 스킬 노드
        skills = [
            {"name": "Basic", "unlocked": True, "x": x + 50, "y": y + 100},
            {"name": "Loops", "unlocked": self.shared_data.user_profile.level >= 2, 
             "x": x + 130, "y": y + 80},
            {"name": "Functions", "unlocked": self.shared_data.user_profile.level >= 3,
             "x": x + 130, "y": y + 120},
            {"name": "OOP", "unlocked": self.shared_data.user_profile.level >= 5,
             "x": x + 210, "y": y + 100},
            {"name": "Advanced", "unlocked": self.shared_data.user_profile.level >= 7,
             "x": x + 290, "y": y + 100}
        ]
        
        # 연결선
        connections = [
            (0, 1), (0, 2), (1, 3), (2, 3), (3, 4)
        ]
        
        for start_idx, end_idx in connections:
            start = skills[start_idx]
            end = skills[end_idx]
            
            color = WHITE if start["unlocked"] and end["unlocked"] else GRAY
            pygame.draw.line(screen, color, 
                           (start["x"], start["y"]), 
                           (end["x"], end["y"]), 2)
            
        # 노드
        for skill in skills:
            color = GREEN if skill["unlocked"] else GRAY
            pygame.draw.circle(screen, color, (skill["x"], skill["y"]), 20)
            pygame.draw.circle(screen, WHITE, (skill["x"], skill["y"]), 20, 2)
            
            # 스킬 이름
            name_text = font.render(skill["name"], True, WHITE)
            text_rect = name_text.get_rect(center=(skill["x"], skill["y"] + 35))
            screen.blit(name_text, text_rect)

# ============= MAIN PLATFORM =============

class UltimateDeveloperPlatform:
    """Ultimate Developer Platform - 완벽한 학습/작업 도구"""
    def __init__(self):
        # 전체 화면 옵션
        self.fullscreen = False
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("🚀 Ultimate Developer Platform - Learn & Work")
        
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 18)
        self.big_font = pygame.font.Font(None, 26)
        self.small_font = pygame.font.Font(None, 14)
        
        # 공유 데이터
        self.shared_data = SharedData()
        self.shared_data.load_from_file()  # 이전 진행 상황 로드
        
        # 모듈 초기화
        self.modules = {
            PlatformMode.VISUAL_AUTOMATION: EnhancedVisualAutomationModule(self.shared_data),
            PlatformMode.INTERACTIVE_EDUCATION: EnhancedEducationModule(self.shared_data),
            PlatformMode.DEBUG_SIMULATOR: self.create_debug_module(),
            PlatformMode.LEARNING_DASHBOARD: LearningDashboard(self.shared_data)
        }
        
        # 현재 모드
        self.current_mode = PlatformMode.LEARNING_DASHBOARD
        
        # 실행 상태
        self.running = True
        self.paused = False
        self.show_help = False
        
        # 자동 저장 타이머
        self.last_save_time = time.time()
        self.auto_save_interval = 60  # 60초마다 자동 저장
        
        # 알림 시스템
        self.notifications: List[Dict] = []
        
        # 단축키 매핑
        self.shortcuts = {
            pygame.K_F1: lambda: self.show_help_toggle(),
            pygame.K_F5: lambda: self.execute_current_code(),
            pygame.K_s: lambda: self.save_progress() if pygame.key.get_mods() & pygame.KMOD_CTRL else None,
            pygame.K_z: lambda: self.undo() if pygame.key.get_mods() & pygame.KMOD_CTRL else None,
            pygame.K_y: lambda: self.redo() if pygame.key.get_mods() & pygame.KMOD_CTRL else None,
        }
        
    def create_debug_module(self):
        """디버그 시뮬레이터 모듈 생성 (간략화)"""
        # 기존 DebugSimulatorModule의 간략 버전
        class SimpleDebugModule:
            def __init__(self, shared_data):
                self.shared_data = shared_data
                
            def handle_event(self, event):
                pass
                
            def update(self):
                pass
                
            def draw(self, screen, font):
                screen.fill(DARK_BG)
                title = font.render("🔧 Debug Simulator", True, WHITE)
                screen.blit(title, (50, 50))
                
                # 발견된 버그 표시
                y_offset = 100
                for bug in self.shared_data.bugs_found[:10]:
                    bug_text = font.render(f"Line {bug.get('line', '?')}: {bug['type']}", True, RED)
                    screen.blit(bug_text, (50, y_offset))
                    y_offset += 25
                    
        return SimpleDebugModule(self.shared_data)
        
    def show_help_toggle(self):
        """도움말 토글"""
        self.show_help = not self.show_help
        
    def execute_current_code(self):
        """현재 코드 실행"""
        if self.current_mode == PlatformMode.VISUAL_AUTOMATION:
            self.modules[PlatformMode.VISUAL_AUTOMATION].execute_code()
            self.add_notification("Code executed!", GREEN)
            
    def save_progress(self):
        """진행 상황 저장"""
        self.shared_data.save_to_file()
        self.add_notification("Progress saved!", GREEN)
        
    def undo(self):
        """실행 취소"""
        if self.current_mode == PlatformMode.VISUAL_AUTOMATION:
            self.modules[PlatformMode.VISUAL_AUTOMATION].undo()
            
    def redo(self):
        """다시 실행"""
        if self.current_mode == PlatformMode.VISUAL_AUTOMATION:
            self.modules[PlatformMode.VISUAL_AUTOMATION].redo()
            
    def add_notification(self, message: str, color: Tuple = WHITE):
        """알림 추가"""
        self.notifications.append({
            "message": message,
            "color": color,
            "time": time.time(),
            "duration": 3
        })
        
    def draw_notifications(self):
        """알림 표시"""
        current_time = time.time()
        y_offset = 100
        
        for notif in self.notifications[:]:
            if current_time - notif["time"] < notif["duration"]:
                alpha = 1 - (current_time - notif["time"]) / notif["duration"]
                
                # 배경
                rect = pygame.Rect(SCREEN_WIDTH - 320, y_offset, 300, 30)
                pygame.draw.rect(self.screen, (*DARK_GRAY, int(200 * alpha)), rect)
                pygame.draw.rect(self.screen, notif["color"], rect, 2)
                
                # 텍스트
                text = self.font.render(notif["message"], True, notif["color"])
                self.screen.blit(text, (SCREEN_WIDTH - 310, y_offset + 7))
                
                y_offset += 35
            else:
                self.notifications.remove(notif)
                
    def draw_help_overlay(self):
        """도움말 오버레이"""
        if not self.show_help:
            return
            
        # 반투명 배경
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(220)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # 도움말 패널
        panel_width = 800
        panel_height = 600
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = (SCREEN_HEIGHT - panel_height) // 2
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(self.screen, CYAN, 
                        (panel_x, panel_y, panel_width, panel_height), 3)
        
        # 제목
        title = self.big_font.render("📖 Help & Shortcuts", True, CYAN)
        self.screen.blit(title, (panel_x + 20, panel_y + 20))
        
        # 단축키 목록
        shortcuts = [
            ("F1", "Toggle this help"),
            ("1-5", "Switch modes"),
            ("F5", "Execute code"),
            ("Ctrl+S", "Save progress"),
            ("Ctrl+Z/Y", "Undo/Redo"),
            ("ESC", "Pause/Resume"),
            ("", ""),
            ("Visual Mode:", ""),
            ("Enter", "Generate flow from text"),
            ("Drag", "Move blocks"),
            ("", ""),
            ("Education Mode:", ""),
            ("Arrow Keys", "Move character"),
            ("Space", "Place tower"),
            ("E", "Toggle editor"),
            ("H", "Get hint")
        ]
        
        y_offset = panel_y + 70
        for key, desc in shortcuts:
            if key:
                key_text = self.font.render(key, True, YELLOW)
                self.screen.blit(key_text, (panel_x + 30, y_offset))
                
                desc_text = self.font.render(desc, True, WHITE)
                self.screen.blit(desc_text, (panel_x + 150, y_offset))
            else:
                if desc:
                    section_text = self.font.render(desc, True, CYAN)
                    self.screen.blit(section_text, (panel_x + 30, y_offset))
                    
            y_offset += 25
            
        # 닫기 안내
        close_text = self.font.render("Press F1 to close", True, YELLOW)
        self.screen.blit(close_text, (panel_x + panel_width - 150, panel_y + panel_height - 30))
        
    def draw_mode_selector(self):
        """모드 선택 탭"""
        tab_height = 50
        pygame.draw.rect(self.screen, DARK_GRAY, (0, 0, SCREEN_WIDTH, tab_height))
        
        tab_width = SCREEN_WIDTH // len(PlatformMode)
        
        for i, mode in enumerate(PlatformMode):
            x = i * tab_width
            rect = pygame.Rect(x, 0, tab_width, tab_height)
            
            # 현재 모드 하이라이트
            if mode == self.current_mode:
                pygame.draw.rect(self.screen, BLUE, rect)
                pygame.draw.rect(self.screen, WHITE, rect, 2)
            else:
                pygame.draw.rect(self.screen, GRAY, rect)
                pygame.draw.rect(self.screen, DARK_GRAY, rect, 1)
                
            # 모드 아이콘과 이름
            mode_text = self.font.render(mode.value, True, WHITE)
            text_rect = mode_text.get_rect(center=(x + tab_width // 2, 25))
            self.screen.blit(mode_text, text_rect)
            
            # 단축키 표시
            shortcut_text = self.small_font.render(f"({i+1})", True, GRAY)
            self.screen.blit(shortcut_text, (x + tab_width // 2 - 10, 35))
            
    def draw_status_bar(self):
        """상태 바"""
        bar_height = 40
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (0, SCREEN_HEIGHT - bar_height, SCREEN_WIDTH, bar_height))
        
        # 상태 정보
        profile = self.shared_data.user_profile
        progress = self.shared_data.learning_progress
        
        status_items = [
            f"👤 {profile.username} Lv.{profile.level}",
            f"⭐ {profile.experience}/{profile.level * 100} XP",
            f"📝 {progress.code_written} lines",
            f"🐛 {progress.bugs_fixed} bugs fixed",
            f"🏆 {len(profile.achievements)} achievements",
            f"💡 {self.shared_data.knowledge_points} points"
        ]
        
        x_offset = 20
        for item in status_items:
            # 아이템별 색상
            if "XP" in item:
                color = GREEN
            elif "bugs" in item:
                color = RED
            elif "achievements" in item:
                color = YELLOW
            elif "points" in item:
                color = CYAN
            else:
                color = WHITE
                
            item_text = self.font.render(item, True, color)
            self.screen.blit(item_text, (x_offset, SCREEN_HEIGHT - 30))
            x_offset += len(item) * 8 + 30
            
        # 시간
        current_time = datetime.datetime.now().strftime("%H:%M")
        time_text = self.font.render(current_time, True, WHITE)
        self.screen.blit(time_text, (SCREEN_WIDTH - 60, SCREEN_HEIGHT - 30))
        
    def handle_events(self):
        """이벤트 처리"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.save_progress()
                self.running = False
                
            elif event.type == pygame.KEYDOWN:
                # 단축키 처리
                if event.key in self.shortcuts:
                    self.shortcuts[event.key]()
                    
                # 모드 전환 (1-5 키)
                elif pygame.K_1 <= event.key <= pygame.K_5:
                    mode_index = event.key - pygame.K_1
                    modes = list(PlatformMode)
                    if mode_index < len(modes):
                        self.current_mode = modes[mode_index]
                        self.add_notification(f"Switched to {self.current_mode.value}", CYAN)
                        
                elif event.key == pygame.K_ESCAPE:
                    if self.show_help:
                        self.show_help = False
                    else:
                        self.paused = not self.paused
                        
                elif event.key == pygame.K_F11:
                    # 전체 화면 토글
                    self.fullscreen = not self.fullscreen
                    if self.fullscreen:
                        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
                        
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # 탭 클릭
                if event.pos[1] < 50:
                    tab_width = SCREEN_WIDTH // len(PlatformMode)
                    tab_index = event.pos[0] // tab_width
                    modes = list(PlatformMode)
                    if tab_index < len(modes):
                        self.current_mode = modes[tab_index]
                        
            # 현재 모듈에 이벤트 전달
            if not self.paused and not self.show_help:
                if self.current_mode in self.modules:
                    module = self.modules[self.current_mode]
                    if hasattr(module, 'handle_event'):
                        module.handle_event(event)
                        
    def update(self):
        """상태 업데이트"""
        if self.paused:
            return
            
        # 자동 저장
        current_time = time.time()
        if current_time - self.last_save_time > self.auto_save_interval:
            self.save_progress()
            self.last_save_time = current_time
            
        # 세션 시간 업데이트
        session_time = current_time - self.shared_data.current_session_start
        self.shared_data.user_profile.total_time_played += session_time / 3600  # 시간 단위
        
        # 현재 모듈 업데이트
        if self.current_mode in self.modules:
            module = self.modules[self.current_mode]
            if hasattr(module, 'update'):
                module.update()
                
        # 업적 체크
        achievement_system = AchievementSystem()
        unlocked = achievement_system.check_achievement(
            self.shared_data.user_profile,
            self.shared_data.learning_progress
        )
        
        for ach_id in unlocked:
            ach_data = achievement_system.achievements[ach_id]
            self.add_notification(f"🏆 Achievement: {ach_data['name']}!", YELLOW)
            self.shared_data.user_profile.add_experience(ach_data['xp'])
            
    def draw(self):
        """화면 그리기"""
        self.screen.fill(DARK_BG)
        
        # 현재 모드 그리기
        if self.current_mode == PlatformMode.INTEGRATED:
            self.draw_integrated_mode()
        elif self.current_mode in self.modules:
            module = self.modules[self.current_mode]
            if self.current_mode == PlatformMode.LEARNING_DASHBOARD:
                module.draw(self.screen, self.font, self.big_font)
            else:
                module.draw(self.screen, self.font)
                
        # UI 요소
        self.draw_mode_selector()
        self.draw_status_bar()
        self.draw_notifications()
        
        # 오버레이
        if self.paused:
            self.draw_pause_overlay()
            
        if self.show_help:
            self.draw_help_overlay()
            
        pygame.display.flip()
        
    def draw_pause_overlay(self):
        """일시정지 오버레이"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.big_font.render("PAUSED", True, WHITE)
        text_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(pause_text, text_rect)
        
        resume_text = self.font.render("Press ESC to resume", True, GRAY)
        text_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(resume_text, text_rect)
        
        help_text = self.font.render("Press F1 for help", True, GRAY)
        text_rect = help_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(help_text, text_rect)
        
    def draw_integrated_mode(self):
        """통합 모드 화면"""
        # 화면을 4분할
        half_w = SCREEN_WIDTH // 2
        half_h = (SCREEN_HEIGHT - 90) // 2  # 탭과 상태바 제외
        
        # Visual Automation (좌상단)
        va_surface = pygame.Surface((half_w - 10, half_h - 10))
        va_module = self.modules[PlatformMode.VISUAL_AUTOMATION]
        # 간략 버전 그리기
        va_surface.fill(DARK_GRAY)
        title = self.font.render("Visual Automation", True, BLUE)
        va_surface.blit(title, (10, 10))
        if self.shared_data.user_code:
            lines = self.shared_data.user_code.split('\n')[:10]
            y_offset = 40
            for line in lines:
                code_text = self.small_font.render(line[:50], True, GREEN)
                va_surface.blit(code_text, (10, y_offset))
                y_offset += 15
        self.screen.blit(va_surface, (5, 55))
        
        # Education (우상단)
        ed_surface = pygame.Surface((half_w - 10, half_h - 10))
        ed_surface.fill(DARK_GRAY)
        title = self.font.render("Interactive Education", True, GREEN)
        ed_surface.blit(title, (10, 10))
        progress_text = self.font.render(f"Challenges: {len(self.shared_data.completed_challenges)}", True, WHITE)
        ed_surface.blit(progress_text, (10, 40))
        self.screen.blit(ed_surface, (half_w + 5, 55))
        
        # Debug (좌하단)
        db_surface = pygame.Surface((half_w - 10, half_h - 10))
        db_surface.fill(DARK_GRAY)
        title = self.font.render("Debug Simulator", True, RED)
        db_surface.blit(title, (10, 10))
        bugs_text = self.font.render(f"Bugs Found: {len(self.shared_data.bugs_found)}", True, WHITE)
        db_surface.blit(bugs_text, (10, 40))
        self.screen.blit(db_surface, (5, 55 + half_h))
        
        # Dashboard (우하단)
        dash_surface = pygame.Surface((half_w - 10, half_h - 10))
        dash_surface.fill(DARK_GRAY)
        title = self.font.render("Learning Dashboard", True, YELLOW)
        dash_surface.blit(title, (10, 10))
        level_text = self.font.render(f"Level {self.shared_data.user_profile.level}", True, WHITE)
        dash_surface.blit(level_text, (10, 40))
        xp_text = self.font.render(f"XP: {self.shared_data.user_profile.experience}", True, GREEN)
        dash_surface.blit(xp_text, (10, 60))
        self.screen.blit(dash_surface, (half_w + 5, 55 + half_h))
        
        # 구분선
        pygame.draw.line(self.screen, WHITE, (half_w, 50), (half_w, SCREEN_HEIGHT - 40), 2)
        pygame.draw.line(self.screen, WHITE, (0, 50 + half_h), (SCREEN_WIDTH, 50 + half_h), 2)
        
    def run(self):
        """메인 루프"""
        # 시작 알림
        self.add_notification("Welcome back! Press F1 for help", CYAN)
        
        # 일일 접속 체크
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        if self.shared_data.learning_progress.last_login != today:
            self.shared_data.learning_progress.daily_streak += 1
            self.shared_data.learning_progress.last_login = today
            self.add_notification(f"Daily Streak: {self.shared_data.learning_progress.daily_streak} days!", YELLOW)
            
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        # 종료시 저장
        self.save_progress()
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    platform = UltimateDeveloperPlatform()
    platform.run()