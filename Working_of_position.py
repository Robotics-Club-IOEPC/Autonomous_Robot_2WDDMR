from Position_of_bot import Bot_Position
import numpy as np
import matplotlib.pyplot as plt

front_distance = np.arange(1000,2,-1)
# print(front_distance)
back_distance = np.arange(2,1000)
# print(back_distance)
angle = np.arange(0,192,0.2)
# print(angle)
x = np.zeros(960)
y = np.zeros(960)
position = Bot_Position(0,0,0,front_distance[0],back_distance[0])
for i in range(960): #since we provide 960 data
    x[i],y[i] = position.find_position(front_distance[i],back_distance[i],angle[i]) #finding the position of the bot
    
# print(x)
# print(y)  
plt.plot(x,y)
plt.show()