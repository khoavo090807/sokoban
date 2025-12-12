import pygame
import time

class MessageBoard:
    def __init__(self, width=300, height=200):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Message Board")
        self.font = pygame.font.SysFont("Arial", 20)
        self.messages = []
        self.max_messages = 5
        self.message_lifetime = 5
        self.last_update = time.time()
        self.bg_color = (50, 50, 50, 255)
        self.border_color = (255, 255, 255)
        self.padding = 10
        self.running = True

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
        self.screen.fill(self.bg_color)

        if not self.messages:
            pygame.display.flip()
            return

        line_height = self.font.get_linesize()
        total_height = len(self.messages) * line_height + 2 * self.padding
        max_width = 0

        rendered_texts = []
        for message, _ in self.messages:
            text_surface = self.font.render(message, True, (255, 255, 255))
            rendered_texts.append(text_surface)
            text_width = text_surface.get_width()
            max_width = max(max_width, text_width)

        total_width = max_width + 2 * self.padding
        x = (self.width - total_width) // 2
        y = (self.height - total_height) // 2

        bg_rect = pygame.Rect(x, y, total_width, total_height)
        pygame.draw.rect(self.screen, self.bg_color, bg_rect, border_radius=5)
        pygame.draw.rect(self.screen, self.border_color, bg_rect, 2, border_radius=5)

        for i, text_surface in enumerate(rendered_texts):
            self.screen.blit(text_surface, (x + self.padding, y + self.padding + i * line_height))

        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                pygame.quit()
                return False
        return True

    def run(self):
        while self.running:
            self.handle_events()
            self.draw()