import pygame

class Player:
    def __init__(self, x, y, image_path):
        self.x = x
        self.y = y
        self.TILE_SIZE = 40
        self.original_image = pygame.image.load(image_path)  # Lưu trữ hình ảnh gốc
        self.image = pygame.transform.scale(self.original_image, (self.TILE_SIZE, self.TILE_SIZE))

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

    def draw(self, screen, offset_x=0, offset_y=0):
        # Chia tỷ lệ hình ảnh dựa trên TILE_SIZE hiện tại
        self.image = pygame.transform.scale(self.original_image, (self.TILE_SIZE, self.TILE_SIZE))
        screen.blit(self.image, (offset_x + self.x * self.TILE_SIZE, offset_y + self.y * self.TILE_SIZE))