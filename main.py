import pygame
import os
import json
from game import Game
from ai import AI
from levels import Levels

ranking_buttons_rects = []
ranking_back_rect = None
show_login = False
show_register = False
logged_in_user = None 
input_box_user = ""
input_box_pass = ""
active_input = "user"  
login_message = ""
pygame.init()
selected_level_index = 0
show_congratulations_screen = False 
current_ranking_difficulty = "all"
game = None
ai = None
screen = pygame.display.set_mode((800, 600), pygame.RESIZABLE)
pygame.display.set_caption("Sokoban")
show_game_over_screen = False
running = True
show_menu = True
show_difficulty_menu = False
show_level_selection = False
show_mode_menu = False
show_ranking = False
show_confirm_dialog = False
confirm_dialog_type = None  
player_mode = False
current_ranking_difficulty = "all"
current_difficulty = "medium"
current_game_mode = "player"
selected_level_index = 0
show_congratulations_screen = False
game = None
ai = None
game_over_reason = "" # Biến mới để lưu lý do

try:
    font = pygame.font.SysFont("Arial", 48, bold=True)
    title_font = pygame.font.SysFont("Arial", 80, bold=True)
    sub_font = pygame.font.SysFont("Arial", 32)
    small_font = pygame.font.SysFont("Arial", 20)
    dialog_font = pygame.font.SysFont("Arial", 28, bold=True)
except:
    font = pygame.font.Font(None, 48)
    title_font = pygame.font.Font(None, 80)
    sub_font = pygame.font.Font(None, 32)
    small_font = pygame.font.Font(None, 20)
    dialog_font = pygame.font.Font(None, 28)

WHITE = (255, 255, 255)
GRAY = (150, 150, 150)
HOVER_COLOR = (180, 180, 180)
BG_COLOR = (50, 50, 50)
TITLE_BG_COLOR = (80, 80, 80)
GRADIENT_START = (70, 70, 120)
GRADIENT_END = (20, 20, 50)
RED = (200, 50, 50)
RED_HOVER = (220, 100, 100)
GREEN = (50, 200, 50)
GREEN_HOVER = (100, 220, 100)

background_path = os.path.join("assets", "menu_background.png")
menu_background = None
try:
    if os.path.exists(background_path):
        menu_background = pygame.image.load(background_path)
        menu_background = pygame.transform.scale(menu_background, (800, 600))
except:
    menu_background = None

def create_gradient_surface(width, height, start_color, end_color):
    surface = pygame.Surface((width, height))
    for y in range(height):
        ratio = y / height
        r = int(start_color[0] + (end_color[0] - start_color[0]) * ratio)
        g = int(start_color[1] + (end_color[1] - start_color[1]) * ratio)
        b = int(start_color[2] + (end_color[2] - start_color[2]) * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (width, y))
    return surface

def draw_background(screen_width, screen_height):
    if menu_background is not None:
        scaled_bg = pygame.transform.scale(menu_background, (screen_width, screen_height))
        screen.blit(scaled_bg, (0, 0))
    else:
        gradient = create_gradient_surface(screen_width, screen_height, GRADIENT_START, GRADIENT_END)
        screen.blit(gradient, (0, 0))

def draw_title(screen_width, screen_height, title_text):
    title = title_font.render(title_text, True, WHITE)
    title_rect = title.get_rect(center=(screen_width // 2, screen_height // 6))
    pygame.draw.rect(screen, TITLE_BG_COLOR,
                     (title_rect.x - 20, title_rect.y - 10, title_rect.width + 40, title_rect.height + 20),
                     border_radius=15)
    pygame.draw.rect(screen, WHITE,
                     (title_rect.x - 20, title_rect.y - 10, title_rect.width + 40, title_rect.height + 20), 3,
                     border_radius=15)
    screen.blit(title, title_rect)

def draw_button(x, y, width, height, text, is_hovered):
    color = HOVER_COLOR if is_hovered else GRAY
    pygame.draw.rect(screen, (30, 30, 30), (x + 5, y + 5, width, height), border_radius=15)
    pygame.draw.rect(screen, color, (x, y, width, height), border_radius=15)
    pygame.draw.rect(screen, WHITE, (x, y, width, height), 3, border_radius=15)
    
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect(center=(x + width // 2, y + height // 2))
    screen.blit(text_surface, text_rect)
    
    return pygame.Rect(x, y, width, height)

def draw_back_button(screen_width, screen_height):
    button_width, button_height = 120, 50
    button_x = 20
    button_y = screen_height - button_height - 20
    
    mouse_pos = pygame.mouse.get_pos()
    back_rect = pygame.Rect(button_x, button_y, button_width, button_height)
    is_hovered = back_rect.collidepoint(mouse_pos)
    
    color = HOVER_COLOR if is_hovered else GRAY
    pygame.draw.rect(screen, (30, 30, 30), (button_x + 5, button_y + 5, button_width, button_height), border_radius=10)
    pygame.draw.rect(screen, color, back_rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, back_rect, 2, border_radius=10)
    
    text_surface = sub_font.render("Back", True, WHITE)
    text_rect = text_surface.get_rect(center=back_rect.center)
    screen.blit(text_surface, text_rect)
    
    return back_rect

def draw_confirm_dialog(screen_width, screen_height, dialog_type):
    overlay = pygame.Surface((screen_width, screen_height))
    overlay.set_alpha(100)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))
    
    dialog_width, dialog_height = 450, 250
    dialog_x = (screen_width - dialog_width) // 2
    dialog_y = (screen_height - dialog_height) // 2
    
    pygame.draw.rect(screen, TITLE_BG_COLOR, (dialog_x, dialog_y, dialog_width, dialog_height), border_radius=15)
    pygame.draw.rect(screen, WHITE, (dialog_x, dialog_y, dialog_width, dialog_height), 3, border_radius=15)
    
    if dialog_type == "quit":
        text = dialog_font.render("Exit Game?", True, WHITE)
        sub_text = small_font.render("Do you want to exit?", True, GRAY)
    else:
        text = dialog_font.render("Back to Menu?", True, WHITE)
        sub_text = small_font.render("Current progress will be saved", True, GRAY)
    
    text_rect = text.get_rect(center=(dialog_x + dialog_width // 2, dialog_y + 50))
    sub_text_rect = sub_text.get_rect(center=(dialog_x + dialog_width // 2, dialog_y + 100))
    screen.blit(text, text_rect)
    screen.blit(sub_text, sub_text_rect)
    
    button_width, button_height = 150, 50
    button_y = dialog_y + dialog_height - 80
    
    yes_x = dialog_x + 50
    no_x = dialog_x + dialog_width - button_width - 50
    
    mouse_pos = pygame.mouse.get_pos()
    yes_rect = pygame.Rect(yes_x, button_y, button_width, button_height)
    no_rect = pygame.Rect(no_x, button_y, button_width, button_height)
    
    yes_color = RED_HOVER if yes_rect.collidepoint(mouse_pos) else RED
    pygame.draw.rect(screen, (100, 30, 30), (yes_x + 5, button_y + 5, button_width, button_height), border_radius=10)
    pygame.draw.rect(screen, yes_color, yes_rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, yes_rect, 2, border_radius=10)
    yes_text = sub_font.render("Yes", True, WHITE)
    yes_text_rect = yes_text.get_rect(center=yes_rect.center)
    screen.blit(yes_text, yes_text_rect)
    
    no_color = GREEN_HOVER if no_rect.collidepoint(mouse_pos) else GREEN
    pygame.draw.rect(screen, (30, 100, 30), (no_x + 5, button_y + 5, button_width, button_height), border_radius=10)
    pygame.draw.rect(screen, no_color, no_rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, no_rect, 2, border_radius=10)
    no_text = sub_font.render("No", True, WHITE)
    no_text_rect = no_text.get_rect(center=no_rect.center)
    screen.blit(no_text, no_text_rect)
    
    return yes_rect, no_rect

ACCOUNT_FILE = "accounts.json"

def draw_game_over_screen(screen_width, screen_height,reason):
    draw_background(screen_width, screen_height)
    draw_title(screen_width, screen_height, "GAME OVER")
    
    # --- LOGIC MỚI: TÙY CHỈNH THÔNG BÁO DỰA TRÊN LÝ DO THUA ---
    if reason == "time_out":
        message_text = "Time limit exceeded!"
    elif reason == "deadlock":
        message_text = "The box is stuck! Deadlock."
    else:
        message_text = "Game ended unexpectedly."
        
    message = sub_font.render(message_text, True, RED_HOVER)
    # message = sub_font.render("Time limit exceeded!", True, RED_HOVER)
    message_rect = message.get_rect(center=(screen_width // 2, screen_height // 3 + 50))
    screen.blit(message, message_rect)
    
    button_width, button_height = 250, 70
    button_x = (screen_width - button_width) // 2
    button_y = screen_height // 2 + 100
    
    mouse_pos = pygame.mouse.get_pos()
    menu_rect = draw_button(button_x, button_y, button_width, button_height, "Main Menu",
                           pygame.Rect(button_x, button_y, button_width, button_height).collidepoint(mouse_pos))
    
    return menu_rect

def load_accounts():
    try:
        if os.path.exists(ACCOUNT_FILE):
            with open(ACCOUNT_FILE, 'r') as f:
                return json.load(f)
    except:
        pass
    return {}

def save_accounts(accounts):
    try:
        with open(ACCOUNT_FILE, 'w') as f:
            json.dump(accounts, f, indent=2)
            return True
    except:
        return False

def draw_input_box(screen_width, y, prompt, current_text, is_active, is_password=False):
    box_width, box_height = 350, 50
    box_x = (screen_width - box_width) // 2
    
    prompt_surface = sub_font.render(prompt, True, WHITE)
    screen.blit(prompt_surface, (box_x, y - 30))
    
    box_rect = pygame.Rect(box_x, y, box_width, box_height)
    color = HOVER_COLOR if is_active else GRAY
    
    pygame.draw.rect(screen, (30, 30, 30), (box_x + 5, y + 5, box_width, box_height), border_radius=10)
    pygame.draw.rect(screen, color, box_rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, box_rect, 2, border_radius=10)
    
    display_text = current_text
    if is_password:
        display_text = "*" * len(current_text)
    
    text_surface = sub_font.render(display_text, True, WHITE)
    screen.blit(text_surface, (box_x + 10, y + 10))
    if is_active:
        blink_time = pygame.time.get_ticks()
        show_cursor = blink_time % 1000 < 500
        
        if show_cursor:
            cursor_x = box_x + 10 + text_surface.get_width()
            cursor_y = y + 5
            cursor_height = box_height - 10
            
            pygame.draw.line(screen, WHITE, (cursor_x, cursor_y), (cursor_x, cursor_y + cursor_height), 2)
    return box_rect

def draw_login_register_menu(screen_width, screen_height, is_login, message):
    draw_background(screen_width, screen_height)
    title_text = "Login" if is_login else "Register"
    draw_title(screen_width, screen_height, title_text)
    
    y_start = screen_height // 4 + 50
    
    mouse_pos = pygame.mouse.get_pos()
    
    user_rect = draw_input_box(screen_width, y_start, "Username", input_box_user, active_input == "user")
    
    pass_rect = draw_input_box(screen_width, y_start + 80, "Password", input_box_pass, active_input == "pass", is_password=True)
    
    button_width, button_height = 180, 50
    button_x = (screen_width - button_width) // 2
    button_y = y_start + 180
    
    main_button_rect = draw_button(button_x, button_y, button_width, button_height, title_text, 
                                   pygame.Rect(button_x, button_y, button_width, button_height).collidepoint(mouse_pos))
    
    if message:
        message_color = RED if "failed" in message.lower() or "error" in message.lower() else GREEN
        msg_surface = sub_font.render(message, True, message_color)
        msg_rect = msg_surface.get_rect(center=(screen_width // 2, button_y + 80))
        screen.blit(msg_surface, msg_rect)

    back_rect = draw_back_button(screen_width, screen_height)
    
    return user_rect, pass_rect, main_button_rect, back_rect

def draw_main_menu(screen_width, screen_height):
    draw_background(screen_width, screen_height)
    draw_title(screen_width, screen_height, "Sokoban")
    
    button_width, button_height = 280, 70
    button_x = (screen_width - button_width) // 2
    
    mouse_pos = pygame.mouse.get_pos()
    
    y_start = screen_height // 3
    y_step = 100
    
    if logged_in_user:
        user_text = sub_font.render(f"Welcome, {logged_in_user}!", True, RED)
        user_rect = user_text.get_rect(center=(screen_width // 2, y_start - 50))
        screen.blit(user_text, user_rect)
        
        play_text = "Play Game"
        play_rect = draw_button(button_x, y_start, button_width, button_height, play_text, 
                               pygame.Rect(button_x, y_start, button_width, button_height).collidepoint(mouse_pos))
        
        ranking_rect = draw_button(button_x, y_start + y_step, button_width, button_height, "Ranking",
                                  pygame.Rect(button_x, y_start + y_step, button_width, button_height).collidepoint(mouse_pos))
        
        logout_text = "Logout"
        logout_rect = draw_button(button_x, y_start + y_step * 2, button_width, button_height, logout_text,
                                 pygame.Rect(button_x, y_start + y_step * 2, button_width, button_height).collidepoint(mouse_pos))
        
        quit_rect = draw_button(button_x, y_start + y_step * 3, button_width, button_height, "Quit",
                               pygame.Rect(button_x, y_start + y_step * 3, button_width, button_height).collidepoint(mouse_pos))
        
        return play_rect, ranking_rect, logout_rect, quit_rect, None, None
    else:
        login_text = "Login"
        login_rect = draw_button(button_x, y_start, button_width, button_height, login_text, 
                                pygame.Rect(button_x, y_start, button_width, button_height).collidepoint(mouse_pos))
        
        register_text = "Register"
        register_rect = draw_button(button_x, y_start + y_step, button_width, button_height, register_text,
                                   pygame.Rect(button_x, y_start + y_step, button_width, button_height).collidepoint(mouse_pos))
        
        ranking_rect = draw_button(button_x, y_start + y_step * 2, button_width, button_height, "Ranking",
                                  pygame.Rect(button_x, y_start + y_step * 2, button_width, button_height).collidepoint(mouse_pos))
        
        quit_rect = draw_button(button_x, y_start + y_step * 3, button_width, button_height, "Quit",
                               pygame.Rect(button_x, y_start + y_step * 3, button_width, button_height).collidepoint(mouse_pos))
        
        return None, ranking_rect, None, quit_rect, login_rect, register_rect

def draw_difficulty_menu(screen_width, screen_height):
    draw_background(screen_width, screen_height)
    draw_title(screen_width, screen_height, "Select Difficulty")
    
    button_width, button_height = 220, 70
    button_x = (screen_width - button_width) // 2
    
    mouse_pos = pygame.mouse.get_pos()
    
    easy_rect = draw_button(button_x, screen_height // 3, button_width, button_height, "Easy",
                           pygame.Rect(button_x, screen_height // 3, button_width, button_height).collidepoint(mouse_pos))
    medium_rect = draw_button(button_x, screen_height // 3 + 100, button_width, button_height, "Medium",
                             pygame.Rect(button_x, screen_height // 3 + 100, button_width, button_height).collidepoint(mouse_pos))
    hard_rect = draw_button(button_x, screen_height // 3 + 200, button_width, button_height, "Hard",
                           pygame.Rect(button_x, screen_height // 3 + 200, button_width, button_height).collidepoint(mouse_pos))
    
    back_rect = draw_back_button(screen_width, screen_height)
    
    return easy_rect, medium_rect, hard_rect, back_rect

def draw_level_selection_menu(screen_width, screen_height, difficulty):
    draw_background(screen_width, screen_height)
    draw_title(screen_width, screen_height, f"{difficulty.upper()} Levels")
    
    levels_obj = Levels()
    level_count = levels_obj.get_level_count(difficulty)
    level_buttons = []
    
    button_size = 60
    padding = 20
    
    max_cols = 5
    cols = min(level_count, max_cols)
    rows = (level_count + max_cols - 1) // max_cols
    
    total_width = cols * button_size + (cols - 1) * padding
    start_x = (screen_width - total_width) // 2
    start_y = screen_height // 4 + 50
    
    mouse_pos = pygame.mouse.get_pos()

    for i in range(level_count):
        row = i // max_cols
        col = i % max_cols
        
        button_x = start_x + col * (button_size + padding)
        button_y = start_y + row * (button_size + padding)
        
        button_text = str(i + 1)
        
        rect = pygame.Rect(button_x, button_y, button_size, button_size)
        is_hovered = rect.collidepoint(mouse_pos)
        
        color = HOVER_COLOR if is_hovered else GRAY
        pygame.draw.rect(screen, (30, 30, 30), (button_x + 3, button_y + 3, button_size, button_size), border_radius=10)
        pygame.draw.rect(screen, color, rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)
        
        text_surface = sub_font.render(button_text, True, WHITE)
        text_rect = text_surface.get_rect(center=rect.center)
        screen.blit(text_surface, text_rect)
        
        level_buttons.append((rect, i))
        
    back_rect = draw_back_button(screen_width, screen_height)
    
    return level_buttons, back_rect

def draw_mode_menu(screen_width, screen_height):
    draw_background(screen_width, screen_height)
    draw_title(screen_width, screen_height, "Select Mode")
    
    level_info = sub_font.render(f"Level {selected_level_index + 1} ({current_difficulty.upper()})", True, WHITE)
    level_info_rect = level_info.get_rect(center=(screen_width // 2, screen_height // 4))
    screen.blit(level_info, level_info_rect)
    
    button_width, button_height = 220, 70
    button_x = (screen_width - button_width) // 2
    
    mouse_pos = pygame.mouse.get_pos()
    
    player_rect = draw_button(button_x, screen_height // 3 + 50, button_width, button_height, "Player",
                             pygame.Rect(button_x, screen_height // 3 + 50, button_width, button_height).collidepoint(mouse_pos))
    ai_rect = draw_button(button_x, screen_height // 3 + 150, button_width, button_height, "AI Solver",
                         pygame.Rect(button_x, screen_height // 3 + 150, button_width, button_height).collidepoint(mouse_pos))
    
    back_rect = draw_back_button(screen_width, screen_height)
    
    return player_rect, ai_rect, back_rect

def draw_congratulations_screen(screen_width, screen_height, difficulty):
    draw_background(screen_width, screen_height)
    draw_title(screen_width, screen_height, "CONGRATULATIONS! 🎉")
    
    message = sub_font.render(f"You have completed all {difficulty.upper()} levels!", True, RED_HOVER)
    message_rect = message.get_rect(center=(screen_width // 2, screen_height // 3 + 50))
    screen.blit(message, message_rect)
    
    button_width, button_height = 250, 70
    button_x = (screen_width - button_width) // 2
    button_y = screen_height // 2 + 100
    
    mouse_pos = pygame.mouse.get_pos()
    menu_rect = draw_button(button_x, button_y, button_width, button_height, "Main Menu",
                           pygame.Rect(button_x, button_y, button_width, button_height).collidepoint(mouse_pos))
    
    return menu_rect

def draw_ranking(screen_width, screen_height):
    global current_ranking_difficulty, ranking_buttons_rects, ranking_back_rect

    draw_background(screen_width, screen_height)
    draw_title(screen_width, screen_height, "Ranking")
    
    diff_buttons_labels = ["All", "Easy", "Medium", "Hard"]
    button_width, button_height = 100, 40
    padding = 10
    total_width = len(diff_buttons_labels) * button_width + (len(diff_buttons_labels) - 1) * padding
    start_x = (screen_width - total_width) // 2
    button_y = screen_height // 4 - 20
    
    ranking_buttons = []
    mouse_pos = pygame.mouse.get_pos()
    
    for i, diff_label in enumerate(diff_buttons_labels):
        diff_value = diff_label.lower()
        x = start_x + i * (button_width + padding)
        rect = pygame.Rect(x, button_y, button_width, button_height)
        
        is_selected = (diff_value == current_ranking_difficulty)
        is_hovered = rect.collidepoint(mouse_pos)
        
        color = GREEN_HOVER if is_selected else (HOVER_COLOR if is_hovered else GRAY)
        
        pygame.draw.rect(screen, (30, 30, 30), (x + 3, button_y + 3, button_width, button_height), border_radius=10)
        pygame.draw.rect(screen, color, rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)
        
        text_surface = sub_font.render(diff_label, True, WHITE)
        text_rect = text_surface.get_rect(center=rect.center)
        screen.blit(text_surface, text_rect)
        
        ranking_buttons.append((rect, diff_value))
        
    scores = []
    try:
        if os.path.exists("scores.json"):
            with open("scores.json", 'r') as f:
                scores = json.load(f)
    except:
        pass
    
    if current_ranking_difficulty != "all":
        scores = [s for s in scores if s.get("difficulty", "").lower() == current_ranking_difficulty]
    
    # SỬA: Sắp xếp theo Level, sau đó theo Time (nhanh nhất lên trên), nếu thời gian bằng thì xét moves
    scores.sort(key=lambda x: (x.get("level", 0), 
                               x.get("time", float('inf')), 
                               x.get("moves", float('inf'))))
    
    y_start_list = button_y + button_height + 30
    line_height = 30
    list_bg_width = screen_width - 100
    list_bg_height = screen_height - y_start_list - 80
    list_bg_x = 50
    list_bg_y = y_start_list
    
    list_surface = pygame.Surface((list_bg_width, list_bg_height), pygame.SRCALPHA)
    list_surface.fill((0, 0, 0, 150))
    screen.blit(list_surface, (list_bg_x, list_bg_y))
    
    pygame.draw.rect(screen, WHITE, (list_bg_x, list_bg_y, list_bg_width, list_bg_height), 2, border_radius=5)
    
    header = small_font.render("Level | Time (s) | Moves | Username", True, WHITE)
    header_x = list_bg_x + 10
    y_pos = list_bg_y + 10
    
    screen.blit(header, (header_x, y_pos))
    y_pos += line_height + 5
    
    for i, score in enumerate(scores[:50]):
        level = score.get("level", 0)
        moves = score.get("moves", 0)
        time_val = score.get("time", 0)
        username = score.get("username", "Guest")
        
        text = f"{level:>5} | {time_val:>7.2f} | {moves:>5} | {username}"
        text_surface = small_font.render(text, True, WHITE)
        screen.blit(text_surface, (header_x, y_pos))
        y_pos += line_height
        if y_pos > screen_height - 100:
            break
    
    if not scores and current_ranking_difficulty != "all":
        msg = f"No scores recorded for {current_ranking_difficulty.upper()} yet."
        no_score_text = sub_font.render(msg, True, GRAY)
        screen.blit(no_score_text, (screen_width // 2 - no_score_text.get_width() // 2, y_pos + 30))
    elif not scores:
        no_score_text = sub_font.render("No scores recorded yet.", True, GRAY)
        screen.blit(no_score_text, (screen_width // 2 - no_score_text.get_width() // 2, y_pos + 30))
    
    back_rect = draw_back_button(screen_width, screen_height)
    
    return ranking_buttons, back_rect

screen_width, screen_height = 800, 600

clock = pygame.time.Clock()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        elif event.type == pygame.VIDEORESIZE:
            screen_width, screen_height = event.w, event.h
            screen = pygame.display.set_mode((screen_width, screen_height), pygame.RESIZABLE)
            if game:
                game.screen = screen
                game.load_level()
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            
            if show_confirm_dialog:
                yes_rect, no_rect = draw_confirm_dialog(screen_width, screen_height, confirm_dialog_type)
                if yes_rect.collidepoint(event.pos):
                    show_confirm_dialog = False
                    if confirm_dialog_type == "quit":
                        running = False
                    elif confirm_dialog_type == "menu":
                        if game:
                            if player_mode:
                                game.save_progress()
                        show_menu = True
                        game = None
                elif no_rect.collidepoint(event.pos):
                    show_confirm_dialog = False
            
            elif show_login or show_register:
                user_rect, pass_rect, main_button_rect, back_rect = draw_login_register_menu(screen_width, screen_height, show_login, login_message)
                login_message = ""

                if back_rect.collidepoint(event.pos):
                    show_login = False
                    show_register = False
                    show_menu = True
                    input_box_user = ""
                    input_box_pass = ""
                    active_input = "user"
                elif user_rect.collidepoint(event.pos):
                    active_input = "user"
                elif pass_rect.collidepoint(event.pos):
                    active_input = "pass"
                elif main_button_rect.collidepoint(event.pos):
                    accounts = load_accounts()
                    username = input_box_user.strip()
                    password = input_box_pass.strip()

                    if not username or not password:
                        login_message = "Username and password cannot be empty."
                    elif show_register:
                        if username in accounts:
                            login_message = "Registration failed: Username already exists."
                        else:
                            accounts[username] = password
                            if save_accounts(accounts):
                                login_message = "Registration successful! You can now log in."
                                show_register = False
                                show_login = True
                            else:
                                login_message = "Error saving account data."
                    elif show_login:
                        if username in accounts and accounts[username] == password:
                            logged_in_user = username
                            show_login = False
                            show_menu = True
                            login_message = "Login successful!"
                        else:
                            login_message = "Login failed: Invalid username or password."
            
            elif show_menu:
                result = draw_main_menu(screen_width, screen_height)
                play_rect, ranking_rect, logout_rect, quit_rect, login_rect, register_rect = result

                if play_rect and play_rect.collidepoint(event.pos):
                    show_menu = False
                    show_difficulty_menu = True
                elif login_rect and login_rect.collidepoint(event.pos):
                    show_menu = False
                    show_login = True
                elif register_rect and register_rect.collidepoint(event.pos):
                    show_menu = False
                    show_register = True
                elif ranking_rect.collidepoint(event.pos):
                    show_ranking = True
                    show_menu = False
                elif logout_rect and logout_rect.collidepoint(event.pos):
                    logged_in_user = None
                    login_message = "Logged out successfully."
                elif quit_rect.collidepoint(event.pos):
                    show_confirm_dialog = True
                    confirm_dialog_type = "quit"
            
            elif show_difficulty_menu:
                easy_rect, medium_rect, hard_rect, back_rect = draw_difficulty_menu(screen_width, screen_height)
                
                def handle_difficulty_selection(difficulty):
                    global current_difficulty, show_difficulty_menu, show_level_selection
                    current_difficulty = difficulty
                    show_difficulty_menu = False
                    show_level_selection = True

                if easy_rect.collidepoint(event.pos):
                    handle_difficulty_selection("easy")
                elif medium_rect.collidepoint(event.pos):
                    handle_difficulty_selection("medium")
                elif hard_rect.collidepoint(event.pos):
                    handle_difficulty_selection("hard")
                elif back_rect.collidepoint(event.pos):
                    show_difficulty_menu = False
                    show_menu = True
            
            elif show_level_selection:
                level_buttons, back_rect = draw_level_selection_menu(screen_width, screen_height, current_difficulty)
                
                if back_rect.collidepoint(event.pos):
                    show_level_selection = False
                    show_difficulty_menu = True
                
                for rect, level_index in level_buttons:
                    if rect.collidepoint(event.pos):
                        selected_level_index = level_index
                        show_level_selection = False
                        show_mode_menu = True
                        break
            
            elif show_mode_menu:
                player_rect, ai_rect, back_rect = draw_mode_menu(screen_width, screen_height)
                
                if player_rect.collidepoint(event.pos):
                    game = Game(screen, current_difficulty, logged_in_user, initial_level_index=selected_level_index)
                    player_mode = True
                    show_mode_menu = False
                elif ai_rect.collidepoint(event.pos):
                    game = Game(screen, current_difficulty, logged_in_user, initial_level_index=selected_level_index)
                    ai = AI(game)
                    player_mode = False
                    show_mode_menu = False
                elif back_rect.collidepoint(event.pos):
                    show_mode_menu = False
                    show_level_selection = True

            elif show_congratulations_screen:
                menu_rect = draw_congratulations_screen(screen_width, screen_height, current_difficulty)
                if menu_rect.collidepoint(event.pos):
                    show_congratulations_screen = False
                    show_menu = True
            elif show_game_over_screen:
                menu_rect = draw_game_over_screen(screen_width, screen_height)
                if menu_rect.collidepoint(event.pos):
                    show_game_over_screen = False
                    show_menu = True
            elif show_ranking:
                ranking_buttons, back_rect = draw_ranking(screen_width, screen_height)
                
                if back_rect.collidepoint(event.pos):
                    show_ranking = False
                    show_menu = True
                for rect, diff in ranking_buttons:
                    if rect.collidepoint(event.pos):
                        current_ranking_difficulty = diff
                        break
            elif game and player_mode:
                result = game.handle_input(event)
                if result == "menu":
                    show_confirm_dialog = True
                    confirm_dialog_type = "menu"
        
        elif event.type == pygame.KEYDOWN:
            if show_login or show_register:
                if event.key == pygame.K_BACKSPACE:
                    if active_input == "user":
                        input_box_user = input_box_user[:-1]
                    elif active_input == "pass":
                        input_box_pass = input_box_pass[:-1]
                elif event.key == pygame.K_RETURN:
                    if active_input == "user":
                        active_input = "pass"
                    elif active_input == "pass":
                        pass
                elif event.unicode.isprintable():
                    if active_input == "user":
                        input_box_user += event.unicode
                    elif active_input == "pass":
                        input_box_pass += event.unicode
            
            elif game and player_mode:
                result = game.handle_input(event)
                if result == "menu":
                    show_confirm_dialog = True
                    confirm_dialog_type = "menu"
            
            elif event.key == pygame.K_ESCAPE:
                if show_confirm_dialog:
                    show_confirm_dialog = False
                elif show_congratulations_screen:
                    show_congratulations_screen = False
                    show_menu = True
                elif show_game_over_screen:
                    show_game_over_screen = False
                    show_menu = True
                elif show_level_selection:
                    show_level_selection = False
                    show_difficulty_menu = True
                elif show_difficulty_menu:
                    show_difficulty_menu = False
                    show_menu = True
                elif show_mode_menu:
                    show_mode_menu = False
                    show_level_selection = True
                elif show_ranking:
                    show_ranking = False
                    show_menu = True
                elif show_menu:
                    show_confirm_dialog = True
                    confirm_dialog_type = "quit"
                    
    if show_confirm_dialog:
        if show_menu:
            draw_main_menu(screen_width, screen_height)
        elif show_difficulty_menu:
            draw_difficulty_menu(screen_width, screen_height)
        elif show_level_selection:
            draw_level_selection_menu(screen_width, screen_height, current_difficulty)
        elif show_mode_menu:
            draw_mode_menu(screen_width, screen_height)
        elif show_ranking:
            draw_ranking(screen_width, screen_height)
        elif show_congratulations_screen:
             draw_congratulations_screen(screen_width, screen_height, current_difficulty)
        elif game:
            game.draw()
        
        draw_confirm_dialog(screen_width, screen_height, confirm_dialog_type)
    
    elif show_menu:
        draw_main_menu(screen_width, screen_height)
    elif show_login:
        draw_login_register_menu(screen_width, screen_height, is_login=True, message=login_message)
    elif show_register:
        draw_login_register_menu(screen_width, screen_height, is_login=False, message=login_message)
    
    elif show_difficulty_menu:
        draw_difficulty_menu(screen_width, screen_height)
    elif show_level_selection:
        draw_level_selection_menu(screen_width, screen_height, current_difficulty)
    elif show_mode_menu:
        draw_mode_menu(screen_width, screen_height)
    elif show_congratulations_screen:
        draw_congratulations_screen(screen_width, screen_height, current_difficulty)
    elif show_game_over_screen:
        draw_game_over_screen(screen_width, screen_height, game_over_reason)
    elif show_ranking:
        draw_ranking(screen_width, screen_height)
    elif game:
        if not player_mode:
            ai.solve()
        if game.game_state == "deadlock": # <<< PHẦN BẠN CẦN THÊM
            game.message_board.add_message("Deadlock! Game Over!")
            game_over_reason = "deadlock"  # LƯU LÝ DO
            show_game_over_screen = True 
            game = None # Xóa đối tượng game hiện tại
            continue
        elif game.check_time_limit():
            game.message_board.add_message("TIME LIMIT EXCEEDED! Game Over!")
            game_over_reason = "time_out" # LƯU LÝ DO
            show_game_over_screen = True 
            game = None
            continue
        elif game.check_win():
            # CHỈ LƯU SCORE KHI LÀ NGƯỜI CHƠI (KHÔNG LƯU AI)
            if player_mode:
                elapsed_time = game.get_elapsed_time()
                game.save_score(elapsed_time)
            
            if game.next_level(player_mode):
                pygame.time.wait(1000)
            else:
                game.message_board.add_message(f"ALL LEVELS in {game.difficulty.upper()} COMPLETE!")
                
                if player_mode: 
                    game.save_progress()
                
                show_congratulations_screen = True 
                game = None
          
        if game:
            game.draw()
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()