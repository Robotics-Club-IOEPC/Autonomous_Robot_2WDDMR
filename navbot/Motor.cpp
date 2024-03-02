#include "Arduino.h"
#include "Motor.h"


Motor::Motor(int puls, int forward, int backward, int en_a, int en_b) {
  pinMode(puls,OUTPUT);
  pinMode(forward,OUTPUT);
  pinMode(backward,OUTPUT);
  pinMode(en_a,INPUT_PULLUP);
  pinMode(en_b,INPUT_PULLUP);
  Motor::puls = puls;
  Motor::forward = forward;
  Motor::backward = backward;
  Motor::en_a = en_a;
  Motor::en_b = en_b;
}

void Motor::rotate(int value) {
  if(value>0){
    //Max Voltage with 16V battery with 12V required
    //(12/16)*255 ~=190
//    Serial.println("called");
//    Serial.println(plus);
    // int out = map(value, 0, 100, 0, 255);

    analogWrite(puls,value);
    // Serial.println(out);
    digitalWrite(forward, HIGH);
    digitalWrite(backward, LOW);
  }else if(value < 0){
    //Max Voltage with 16V battery with 12V required
    //(12/16)*255 ~=190
    // int out = map(value, 0, -100, 0, 255);
    analogWrite(puls,abs(value));
    digitalWrite(forward, LOW);
    digitalWrite(backward, HIGH);
  }
  else{
    digitalWrite(forward, LOW);
    digitalWrite(backward, LOW);
  }
}
