from Position_of_bot import Bot_Position
import numpy as np
import matplotlib.pyplot as plt
from Mapping import mapping
from threading import Thread

front_distance = np.arange(1000,2,-1)
# print(front_distance)
back_distance = np.arange(2,1000)
# print(back_distance)
angle = np.arange(0,192,0.2)
# print(angle)
x = np.zeros(960)
y = np.zeros(960)
position = Bot_Position(0,0,0,front_distance[0],back_distance[0])
map = mapping(361,361)
def pose():
    for i in range(960): #since we provide 960 data
        x_,y_ = position.find_position(front_distance[i],back_distance[i],angle[i]) #finding the position of the bot
        map.plot_pixel(x_,y_,(255,255,255))
        # print("#")
 
if __name__ == '__main__':
    Thread(target = map.create_map).start()
    Thread(target = pose).start()
    
# print(x)
# print(y)  
# plt.plot(x,y)
# plt.show()