#We have distance sensor and compass
import math

class Bot_Position:
    x = 0   #bot x coordinate
    y = 0   #bot y coordinate
    theta = 0   #angle of bot
    previous_front_distance = 100
    previous_back_distance = 2
    
    def __init__(self, x, y, angle, front_distance, back_distance):
        self.x = x
        self.y = y
        self.theta = angle
        self.previous_front_distance = front_distance
        self.previous_back_distance = back_distance
        pass
    
    def find_position(self, front_distance, back_distance, theta):
        self.theta = theta
        front_distace_moved = self.previous_front_distance - front_distance
        back_distance_moved = back_distance - self.previous_back_distance
        #if there is displacement
        if(front_distace_moved**2 >= 4 or back_distance_moved**2 >= 4):
            if(front_distace_moved == 0 or back_distance_moved == 0):
                delta_distance = front_distace_moved + back_distance_moved
            else:
                delta_distance = (front_distace_moved+back_distance_moved)/2    #average of distance moved
        #if there is no actual displacement
        else:
            return (self.x,self.y)
        delta_x = delta_distance*math.cos(theta)
        delta_y = delta_distance*math.sin(theta)
        
        self.x += int(delta_x)
        self.y += int(delta_y)
        self.previous_front_distance = front_distance
        self.previous_back_distance = back_distance
        return (self.x,self.y)