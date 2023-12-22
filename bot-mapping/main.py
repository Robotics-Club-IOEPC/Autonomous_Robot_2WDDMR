"""
developing a map grid that has obstacles and the 2 objects within the grid with all black box initially unknown to the bot. The bot must explore the grid to find out which is obstacle and which is object. The bot must also find the shortest path to the object and return to the starting point.
Steps:- 
1. Create a grid with obstacles and objects
   - Make it all black box so that the bot won't know what is what
    - Make the bot start from a random position
    - The obstacle must be randomly placed and it should be of color blue
2. Create a bot that can move in the grid
    - The bot must be able to move in all 4 directions
    - The bot must be able to sense the object through like a lidar beam that must give the direction and distance of the obstacle from the bot
    - The bot then maps the directions and distance and round offs to the nearest grid and moves that way
3. Create a map that shows the bot's movement
    - Finally the bot will create a map that shows the obstacles and the objects
    - The bot will also show the shortest path to the object

"""
import pygame
from bot import Bot
from constants import *

# Initialize Pygame
pygame.init()

# Create the window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Grid Example")

bot = Bot(5, 2, 'robot.png')
bot.set_screen(screen)

# Main loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(BLACK)  # Fill the screen with black

    # Draw grid lines (modify this to draw your grid with obstacles and objects)
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(screen, RED, (x, 0), (x, HEIGHT))

    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, RED, (0, y), (WIDTH, y))

    bot.draw(screen)
    bot.shoot_laser()
    pygame.display.flip()

pygame.quit()
