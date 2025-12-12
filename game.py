import pygame
from player import Player
from box import Box
from levels import Levels
import time
import json
import os
from heapq import heappush, heappop

class MessageBoard:
    def __init__(self, screen, font):
        self.screen = screen
        self.font = font
        self.messages = []
        self.max_messages = 5
        self.message_lifetime = 5
        self.last_update = time.time()
        self.padding = 10
        self.bg_color = (50, 50, 50, 200)
        self.border_color = (255, 255, 255)

    def add_message(self, text):
        current_time = time.time()
        self.messages.append((text, current_time))
        if len(self.messages) > self.max_messages:
            self.messages.pop(0)

    def update(self):
        current_time = time.time()
        self.messages = [(msg, timestamp) for msg, timestamp in self.messages
                         if current_time - timestamp < self.message_lifetime]
        self.last_update = current_time

    def draw(self):
        self.update()
        if not self.messages:
            return

        screen_width, screen_height = self.screen.get_size()
        max_width = 0
        line_height = self.font.get_linesize()
        total_height = len(self.messages) * line_height + 2 * self.padding

        rendered_texts = []
        for message, _ in self.messages:
            text_surface = self.font.render(message, True, (255, 255, 255))
            rendered_texts.append(text_surface)
            text_width = text_surface.get_width()
            max_width = max(max_width, text_width)

        total_width = max_width + 2 * self.padding
        # Hiển thị ở góc dưới bên phải
        x = screen_width - total_width - self.padding
        y = screen_height - total_height - self.padding

        bg_rect = pygame.Rect(x, y, total_width, total_height)
        pygame.draw.rect(self.screen, self.bg_color, bg_rect, border_radius=5)
        pygame.draw.rect(self.screen, self.border_color, bg_rect, 2, border_radius=5)

        for i, text_surface in enumerate(rendered_texts):
            self.screen.blit(text_surface, (x + self.padding, y + self.padding + i * line_height))

class Game:
    def __init__(self, screen, difficulty="medium", username="guest", initial_level_index=0):
        self.screen = screen
        self.levels = Levels()
        self.base_tile_size = 50
        self.font = pygame.font.SysFont("Arial", 24)
        self.message_board = MessageBoard(screen, self.font)
        self.difficulty = difficulty.lower()
        self.username = username
        
        self.game_mode = "player"
        
        self.game_state = "playing"  # <<< THÊM TRẠNG THÁI GAME
        
        self.level_start_time = None
        self.move_count = 0
        self.time_limit = None
        self.time_exceeded = False
        
        self.save_file = "game_progress.json"
        
        self.levels.current_level = initial_level_index 
        
        self.load_level()

    def is_box_at_deadlock_position(self, x, y):
        """
        Kiểm tra deadlock cơ bản (góc và tường) cho hộp tại (x, y).
        """
        if (x, y) in self.goals:
            return False
            
        grid = self.grid
        rows = len(grid)
        cols = len(grid[0])
        
        is_wall_north = y > 0 and grid[y - 1][x] == '#'
        is_wall_south = y < rows - 1 and grid[y + 1][x] == '#'
        is_wall_west = x > 0 and grid[y][x - 1] == '#'
        is_wall_east = x < cols - 1 and grid[y][x + 1] == '#'
        
        # 1. Corner Deadlock
        if (is_wall_north and is_wall_west) or \
           (is_wall_north and is_wall_east) or \
           (is_wall_south and is_wall_west) or \
           (is_wall_south and is_wall_east):
            return True

        # 2. Linear Deadlock 
        if (is_wall_north or is_wall_south) and (is_wall_west and is_wall_east):
            return True
        
        if (is_wall_west or is_wall_east) and (is_wall_north and is_wall_south):
            return True

        return False

    def check_for_deadlock(self):
        """Kiểm tra trạng thái deadlock cho tất cả các hộp."""
        for box in self.boxes:
            if self.is_box_at_deadlock_position(box.x, box.y):
                return True
        return False

    def get_time_limit(self):
        if self.difficulty == "easy":
            return None 
        elif self.difficulty == "medium":
            return 120
        elif self.difficulty == "hard":
            return 200
        else:
            return 300

    def load_level(self):
        level_data = self.levels.get_level_data(self.difficulty, self.levels.current_level)
        
        if level_data is None:
            self.message_board.add_message("Error: Level data not found!")
            return

        self.player = None
        self.boxes = []
        self.goals = []
        self.grid = []

        screen_width, screen_height = self.screen.get_size()
        grid_width = len(level_data[0])
        grid_height = len(level_data)
        self.TILE_SIZE = min(screen_width // (grid_width + 2), screen_height // (grid_height + 2))

        for y, row in enumerate(level_data):
            grid_row = []
            for x, cell in enumerate(row):
                if cell == "@":
                    self.player = Player(x, y, "assets/player.png")
                    self.player.TILE_SIZE = self.TILE_SIZE
                    grid_row.append(" ")
                elif cell == "$":
                    box = Box(x, y, "assets/box.png")
                    box.TILE_SIZE = self.TILE_SIZE
                    self.boxes.append(box)
                    grid_row.append(" ")
                elif cell == ".":
                    self.goals.append((x, y))
                    grid_row.append(" ")
                else:
                    grid_row.append(cell)
            self.grid.append(grid_row)

        screen_width, screen_height = self.screen.get_size()
        self.grid_width = len(self.grid[0]) * self.TILE_SIZE
        self.grid_height = len(self.grid) * self.TILE_SIZE
        self.offset_x = (screen_width - self.grid_width) // 2
        self.offset_y = (screen_height - self.grid_height) // 2

        self.level_start_time = time.time()
        self.move_count = 0
        self.time_exceeded = False
        self.time_limit = self.get_time_limit() 

        try:
            self.background = pygame.image.load("assets/background.png")
            self.background = pygame.transform.scale(self.background, (screen_width, screen_height))
        except:
            self.background = None

    def get_elapsed_time(self):
        if self.level_start_time is None:
            return 0
        return time.time() - self.level_start_time

    # def check_time_limit(self):
    #     if self.time_limit is None:
    #         return False
    #     elapsed = self.get_elapsed_time()
    #     if elapsed > self.time_limit:
    #         self.time_exceeded = True
    #         return True
    #     return False
    def check_time_limit(self):
        if self.time_limit is None or self.game_state != "playing":
            return False
        elapsed = self.get_elapsed_time()
        if elapsed > self.time_limit:
            self.time_exceeded = True
            self.game_state = "time_out" # Thua cuộc do hết giờ
            self.message_board.add_message("Time exceeded! Game Over!")
            return True
        return False

    def draw(self):
        screen_width, screen_height = self.screen.get_size()
        if self.background:
            scaled_background = pygame.transform.scale(self.background, (screen_width, screen_height))
            self.screen.blit(scaled_background, (0, 0))
        else:
            self.screen.fill((0, 0, 0))

        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                if cell == "#":
                    pygame.draw.rect(self.screen, (100, 100, 100),
                                     (self.offset_x + x * self.TILE_SIZE, self.offset_y + y * self.TILE_SIZE,
                                      self.TILE_SIZE, self.TILE_SIZE))
                    pygame.draw.rect(self.screen, (50, 50, 50),
                                     (self.offset_x + x * self.TILE_SIZE, self.offset_y + y * self.TILE_SIZE,
                                      self.TILE_SIZE, self.TILE_SIZE), 2)
        
        for goal_x, goal_y in self.goals:
            pygame.draw.circle(self.screen, (0, 255, 0),
                               (self.offset_x + goal_x * self.TILE_SIZE + self.TILE_SIZE // 2,
                                self.offset_y + goal_y * self.TILE_SIZE + self.TILE_SIZE // 2),
                               self.TILE_SIZE // 5)
        
        for box in self.boxes:
            box.draw(self.screen, self.offset_x, self.offset_y)
        self.player.draw(self.screen, self.offset_x, self.offset_y)

        # Hiển thị thông tin HUD ở góc trái
        info_start_y = 10
        info_padding = 30
        
        current_level_num_display = self.levels.current_level + 1
        level_text = self.font.render(f"Level: {current_level_num_display} ({self.difficulty.upper()})", True, (255, 255, 255))
        self.screen.blit(level_text, (10, info_start_y))

        moves_text = self.font.render(f"Moves: {self.move_count}", True, (255, 255, 255))
        self.screen.blit(moves_text, (10, info_start_y + info_padding))

        if self.time_limit is not None:
            elapsed = self.get_elapsed_time()
            remaining = max(0, self.time_limit - elapsed)
            time_color = (255, 0, 0) if remaining < 10 else (255, 255, 255)
            time_text = self.font.render(f"Time: {remaining:.1f}s", True, time_color)
            self.screen.blit(time_text, (screen_width - 200, info_start_y))

        self.draw_exit_button()
        self.message_board.draw()

    def draw_exit_button(self):
        screen_width, screen_height = self.screen.get_size()
        button_width, button_height = 100, 40
        button_x = screen_width - button_width - 10
        button_y = screen_height - button_height - 10
        
        self.exit_button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        
        mouse_pos = pygame.mouse.get_pos()
        color = (200, 50, 50) if self.exit_button_rect.collidepoint(mouse_pos) else (150, 50, 50)
        
        pygame.draw.rect(self.screen, color, self.exit_button_rect, border_radius=5)
        pygame.draw.rect(self.screen, (255, 255, 255), self.exit_button_rect, 2, border_radius=5)
        
        font = pygame.font.SysFont("Arial", 16, bold=True)
        text = font.render("Menu", True, (255, 255, 255))
        text_rect = text.get_rect(center=self.exit_button_rect.center)
        self.screen.blit(text, text_rect)

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.load_level()
            elif event.key == pygame.K_LEFT:
                self.move_player(-1, 0)
            elif event.key == pygame.K_RIGHT:
                self.move_player(1, 0)
            elif event.key == pygame.K_UP:
                self.move_player(0, -1)
            elif event.key == pygame.K_DOWN:
                self.move_player(0, 1)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if hasattr(self, 'exit_button_rect') and self.exit_button_rect.collidepoint(event.pos):
                self.save_progress()
                return "menu"
        return None

    # def move_player(self, dx, dy):
    #     if self.time_exceeded:
    #         self.message_board.add_message("Time exceeded! Game Over!")
    #         return

    #     new_x, new_y = self.player.x + dx, self.player.y + dy

    #     if self.grid[new_y][new_x] != "#":
    #         for box in self.boxes:
    #             if box.x == new_x and box.y == new_y:
    #                 box_new_x, box_new_y = box.x + dx, box.y + dy
    #                 if self.grid[box_new_y][box_new_x] == "#":
    #                     self.message_board.add_message(f"Can't push box - wall")
    #                     return
    #                 for other_box in self.boxes:
    #                     if other_box != box and other_box.x == box_new_x and other_box.y == box_new_y:
    #                         self.message_board.add_message(f"Can't push box - another box")
    #                         return
    #                 box.move(dx, dy)
    #                 break
    #         self.player.move(dx, dy)
    #         self.move_count += 1
    def move_player(self, dx, dy):
        if self.game_state != "playing":
            # Thông báo khi game đã kết thúc (win/deadlock/time_out)
            self.message_board.add_message(f"Game Over: {self.game_state.capitalize()}")
            return

        new_x, new_y = self.player.x + dx, self.player.y + dy

        if self.grid[new_y][new_x] != "#":
            box_pushed = False
            
            # 1. Kiểm tra và thực hiện đẩy hộp
            for box in self.boxes:
                if box.x == new_x and box.y == new_y:
                    box_new_x, box_new_y = box.x + dx, box.y + dy
                    
                    # A. Kiểm tra va chạm Tường
                    if self.grid[box_new_y][box_new_x] == "#":
                        return
                    
                    # B. Kiểm tra va chạm Hộp khác
                    for other_box in self.boxes:
                        if other_box != box and other_box.x == box_new_x and other_box.y == box_new_y:
                            return
                    
                    # Đẩy hộp thành công
                    box.move(dx, dy)
                    box_pushed = True
                    break
            
            # 2. Di chuyển người chơi
            self.player.move(dx, dy)
            self.move_count += 1
            
            # 3. KIỂM TRA DEADLOCK SAU KHI ĐẨY HỘP
            # if box_pushed and self.check_for_deadlock():
            #     self.game_state = "deadlock" # Thua cuộc do Deadlock
            #     self.message_board.add_message("DEADLOCK! The level is unsolvable. Game Over!")
            #     return
           
            
    def check_win(self):
        for goal_x, goal_y in self.goals:
            found = False
            for box in self.boxes:
                if box.x == goal_x and box.y == goal_y:
                    found = True
                    break
            if not found:
                return False
        
        elapsed_time = self.get_elapsed_time()
        self.message_board.add_message(f"Level {self.levels.current_level + 1} Complete!")
        return True

    def next_level(self, is_player_mode):
        next_index = self.levels.get_next_level_index(self.difficulty, self.levels.current_level)
    
        if next_index != -1:
            if is_player_mode:
                self.save_progress()
            
            self.levels.current_level += 1
            self.load_level()
            return True
        else:
            return False

    def save_progress(self):
        progress = {
            "current_level_index": self.levels.current_level,
            "move_count": self.move_count,
            "difficulty": self.difficulty
        }
        try:
            with open(self.save_file, 'w') as f:
                json.dump(progress, f)
        except:
            pass

    def load_progress(self):
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'r') as f:
                    progress = json.load(f)
                    self.levels.current_level = progress.get("current_level_index", 0)
                    self.difficulty = progress.get("difficulty", "medium")
        except:
            pass

    def save_score(self, elapsed_time):
        """Lưu điểm số vào ranking. CHỈ lưu nếu là chế độ chơi của người dùng (player_mode)"""
        
        current_level_num_in_difficulty = self.levels.current_level + 1
        
        score = {
            "username": self.username,
            "level": current_level_num_in_difficulty, 
            "moves": self.move_count,
            "time": elapsed_time,
            "difficulty": self.difficulty, 
            "timestamp": time.time()
        }
        
        scores_file = "scores.json"
        scores = []
        
        try:
            if os.path.exists(scores_file):
                with open(scores_file, 'r') as f:
                    scores = json.load(f)
        except:
            pass
        
        scores.append(score)
        
        # Lọc ra điểm tốt nhất theo thời gian (time), nếu bằng thì xét moves
        best_scores = {}
        for s in scores:
            key = (s['username'], s['difficulty'], s['level'])
            
            if key not in best_scores or s['time'] < best_scores[key]['time'] or \
               (s['time'] == best_scores[key]['time'] and s['moves'] < best_scores[key]['moves']):
                best_scores[key] = s

        scores = list(best_scores.values())

        try:
            with open(scores_file, 'w') as f:
                json.dump(scores, f, indent=2)
        except:
            pass