import pygame
import pygame.gfxdraw
import threading as thread

class mapping:
    screen_width = 720
    screen_height = 450
    screen = pygame.display.set_mode((screen_width,screen_height))
    mutex = thread.Event()
    
    def __init__(self, width, height):
        self.screen_width = width
        self.screen_height = height
        pass
    
    def create_map(self):
        pygame.init()
        pygame.display.set_caption("Environment Map")
        self.screen = pygame.display.set_mode((self.screen_width,self.screen_height))
        self.screen.fill((128,128,128))
        running = True
        while(running):
            # print("#")
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            pygame.display.flip()
        pygame.quit()
    def plot_pixel(self, x, y, color):
        pygame.gfxdraw.pixel(self.screen,x,y,color)
        pygame.display.update()
    
    
# map = mapping(361, 361)

        
# if __name__ == '__main__':
#     thread.Thread(target = map.create_map).start()
#     thread.Thread(target = map.plot_pixel(50,50,(255,255,255))).start()