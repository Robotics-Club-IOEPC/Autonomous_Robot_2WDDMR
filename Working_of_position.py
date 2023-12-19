from Position_of_bot import Bot_Position
import numpy as np
import matplotlib.pyplot as plt

front_distance = np.arange(100,2,-1)
print(front_distance)
back_distance = np.arange(2,100)
print(back_distance)
flag = 1
x = np.zeros(96)
y = np.zeros(96)
position = Bot_Position(0,0,0,front_distance[0],back_distance[0])
for i in range(96): #since we provide 96 data
    x[i],y[i] = position.find_position(front_distance[i],back_distance[i],45)
    
print(x)
print(y)
plt.plot(x,y)
plt.show()