import pygame
import math
from constants import *
from functions import draw_grid


class Bot:
    def __init__(self, x, y, bot_image):
        self.x = x
        self.y = y
        self.angle = 0  # Starting angle for laser rotation
        self.bot_image = pygame.transform.scale(
            pygame.image.load(bot_image), (CELL_SIZE, CELL_SIZE))
        self.screen = None

    def set_screen(self, screen):
        self.screen = screen

    def draw(self, surface):
        rotated_image = pygame.transform.rotate(self.bot_image, self.angle)
        surface.blit(rotated_image, (self.x * CELL_SIZE, self.y * CELL_SIZE))

    def rotate(self):
        self.angle += 10  # Change the angle of rotation

    def shoot_laser(self):
        bot_center_x = self.x * CELL_SIZE + CELL_SIZE // 2  # X-coordinate of bot center
        bot_center_y = self.y * CELL_SIZE + CELL_SIZE // 2  # Y-coordinate of bot center
        # Loop to animate the laser rotation
        for angle in range(0, 360, 10):  # Increment angle by 10 degrees per frame
            # Draw grid lines
            draw_grid(self.screen)
            # Draw the bot on the screen
            rotated_image = pygame.transform.rotate(self.bot_image, self.angle)
            self.screen.blit(
                rotated_image, (self.x * CELL_SIZE, self.y * CELL_SIZE))
            # Draw a single laser beam at the current angle on the screen
            end_x = bot_center_x + math.cos(math.radians(angle)) * WIDTH
            end_y = bot_center_y + math.sin(math.radians(angle)) * HEIGHT

            pygame.draw.line(self.screen, GREEN, (bot_center_x, bot_center_y),
                             (end_x, end_y), 1)

            pygame.display.flip()  # Update the display for each frame
            # Delay between frames (adjust as needed for speed)
            pygame.time.delay(50)
