from constants import *
import random


def draw_grid(screen):
    screen.fill(WHITE)
    # Draw grid lines (modify this to draw your grid with obstacles and objects)
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(screen, RED, (x, 0), (x, HEIGHT))

    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, RED, (0, y), (WIDTH, y))

def draw_obstacles(screen):
    # Draw obstacles (modify this to draw your obstacles)
    obstacle_positions = []  # List to store obstacle positions

    for _ in range(num_obstacles):
        obstacle_x = random.randint(0, GRID_SIZE - 1)  # Random x-coordinate within the grid
        obstacle_y = random.randint(0, GRID_SIZE - 1)  # Random y-coordinate within the grid

        # Store the obstacle position
        obstacle_positions.append((obstacle_x, obstacle_y))

        # Draw blue squares for obstacles on the grid
        pygame.draw.rect(screen, BLUE, (obstacle_x * CELL_SIZE, obstacle_y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Update the display after drawing all obstacles
    pygame.display.flip() 