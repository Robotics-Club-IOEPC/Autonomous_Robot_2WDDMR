//AGV Machine - Vinay Lanka

//Import Motor - Cytron SPG30E-30K
#include "Motor.h"
// #include <ros.h>
// #include <geometry_msgs/Twist.h>
#include<PID_v1.h>
// #include <geometry_msgs/Vector3Stamped.h>
// #include <ros/time.h>
#include <SharpIR.h>
#define sensor A0
// Define model and input pin:
#define IRPin A1
#define model 430
// Create variable to store the distance:
float ir_scan;
/* Model :
GP2Y0A02YK0F --> 20150
GP2Y0A21YK0F --> 1080
GP2Y0A710K0F --> 100500
GP2YA41SK0F --> 430
*/
// Create a new instance of the SharpIR class:
SharpIR mySensor = SharpIR(IRPin, model);

// ros::NodeHandle  nh;

#define LOOPTIME 10
#define limit_open 51
#define limit_close0 53
#define limit_close1 40
#define gripper_open 6
#define gripper_close 7
// #define gripper_close1 40

Motor right(4,11,9,20,21);
Motor left(3,10,8,18,19);

volatile long encoder0Pos = 0;    // encoder 1
volatile long encoder1Pos = 0;    // encoder 2

double left_kp = 3.8 , left_ki = 0 , left_kd = 0.0;             // modify for optimal performance
double right_kp = 4 , right_ki = 0 , right_kd = 0.0;

double right_input = 0, right_output = 0, right_setpoint = 0;
PID rightPID(&right_input, &right_output, &right_setpoint, right_kp, right_ki, right_kd, DIRECT);  

double left_input = 0, left_output = 0, left_setpoint = 0;
PID leftPID(&left_input, &left_output, &left_setpoint, left_kp, left_ki, left_kd, DIRECT);  

float demandx=0;
float demandz=0;

double demand_speed_left;
double demand_speed_right;

unsigned long currentMillis;
unsigned long prevMillis;

float encoder0Diff;
float encoder1Diff;

float encoder0Error;
float encoder1Error;

float encoder0Prev;
float encoder1Prev;


void cmd_vel_cb( float x, float z){
  demandx = x;
  demandz = z;
}

// ros::Subscriber<geometry_msgs::Twist> sub("cmd_vel", cmd_vel_cb );
// geometry_msgs::Vector3Stamped speed_msg;                                //create a "speed_msg" ROS message
// ros::Publisher speed_pub("speed", &speed_msg);                          //create a publisher to ROS topic "speed" using the "speed_msg" type

double speed_act_left = 0;                    //Actual speed for left wheel in m/s
double speed_act_right = 0;                    //Command speed for left wheel in m/s 

void setup() {
  // nh.initNode();
  // nh.subscribe(sub);
  // nh.advertise(speed_pub);                  //prepare to publish speed in ROS topic
 Serial.begin(9600);
  // pinMode(A0, OUTPUT);
  // pinMode(A1, OUTPUT);
  // pinMode(2, OUTPUT);
  // pinMode(3, OUTPUT);
  pinMode(limit_open,INPUT_PULLUP);
  pinMode(limit_close0,INPUT_PULLUP);
  pinMode(limit_close1,INPUT_PULLUP);
  pinMode(gripper_open,OUTPUT);
  pinMode(gripper_close,OUTPUT);

  digitalWrite(gripper_open, HIGH);
  digitalWrite(gripper_close, HIGH);
  
  // digitalWrite(A0, HIGH);
  // digitalWrite(A1, HIGH);
  rightPID.SetMode(AUTOMATIC);
  rightPID.SetSampleTime(1);
  rightPID.SetOutputLimits(-100, 100);

  leftPID.SetMode(AUTOMATIC);
  leftPID.SetSampleTime(1);
  leftPID.SetOutputLimits(-100, 100);
  
//  Serial.println("Basic Encoder Test:");
  attachInterrupt(digitalPinToInterrupt(left.en_a), change_left_a, CHANGE);
  attachInterrupt(digitalPinToInterrupt(left.en_b), change_left_b, CHANGE);
  attachInterrupt(digitalPinToInterrupt(right.en_a), change_right_a, CHANGE);
  attachInterrupt(digitalPinToInterrupt(right.en_b), change_right_b, CHANGE);
  // delay(20000);
}

void loop() {
  if (Serial.available() > 0) {
    // Read the incoming byte
    char command = Serial.read();

    // Check the command and adjust motor speeds accordingly
    if (command == 'X') {
      demandx =  Serial.parseFloat();  // Set left motor speed using PWM
    } else if (command == 'Z') {
      demandz =  Serial.parseFloat();   // Set right motor speed using PWM
      // Serial.println(demandz);
    }else if (command == 'G') {
      int Gripper =  Serial.parseInt();   // Set right motor speed using PWM
      // Serial.println(demandz);
      if(Gripper == '1'){
      while(digitalRead(limit_open)){
        digitalWrite(gripper_open,LOW);
        digitalWrite(gripper_close,HIGH);
      }
      digitalWrite(gripper_open,HIGH);
      digitalWrite(gripper_close,HIGH);
    }
    if(Gripper == '0'){
      while(digitalRead(limit_close0) && digitalRead(limit_close1)){
        digitalWrite(gripper_open,HIGH);
        digitalWrite(gripper_close,LOW);
      }
      digitalWrite(gripper_open,HIGH);
      digitalWrite(gripper_close,HIGH);
    }
    }
  }
  // Serial.print("X: ");
  // Serial.println(demandx);
  // Serial.print("Z: ");
  // Serial.println(demandz);
  currentMillis = millis();
  if (currentMillis - prevMillis >= LOOPTIME){
    prevMillis = currentMillis;

    demand_speed_left = demandx - (demandz*0.1075);
    demand_speed_right = demandx + (demandz*0.1075);
    // Serial.print("left");
    // Serial.println(demand_speed_left);
    // Serial.print("right");
    // Serial.println(demand_speed_right);
    
  
    /*PID controller for speed control
      Base speed being 1 ms and the demand_speed variables controlling it at fractions of the base.
      The PID controller keeps trying to match the difference 
      in encoder counts to match with the required amount, hence controlling the speed. */
    encoder0Diff = encoder0Pos - encoder0Prev; // Get difference between ticks to compute speed
    encoder1Diff = encoder1Pos - encoder1Prev;
    
    speed_act_left = encoder0Diff/39.65;                    
    speed_act_right = encoder1Diff/39.65; 
  
    encoder0Error = (demand_speed_left*39.65)-encoder0Diff; // 3965 ticks in 1m = 39.65 ticks in 10ms, due to the 10 millis loop
    encoder1Error = (demand_speed_right*39.65)-encoder1Diff;
  
    encoder0Prev = encoder0Pos; // Saving values
    encoder1Prev = encoder1Pos;
  
    left_setpoint = demand_speed_left*39.65;  //Setting required speed as a mul/frac of 1 m/s
    right_setpoint = demand_speed_right*39.65;
  
    left_input = encoder0Diff;  //Input to PID controller is the current difference
    right_input = encoder1Diff;
    
    leftPID.Compute();
    // Serial.print("left_output: ");
    // Serial.println(left_output);
    left.rotate(left_output);
    // Serial.print("left_output: ");
    // Serial.println(left_output);
    rightPID.Compute();
    right.rotate(right_output);
    ir_scan = mySensor.distance();
    // Serial.print("right_output: ");
    // Serial.println(right_output);
//    Serial.print(encoder0Pos);
//    Serial.print(",");
//    Serial.println(encoder1Pos);
  }
  publishSpeed(LOOPTIME);
  // nh.spinOnce();
}


//Publish function for odometry, uses a vector type message to send the data (message type is not meant for that but that's easier than creating a specific message type)
void publishSpeed(double time) {
  // speed_msg.header.stamp = nh.now();      //timestamp for odometry data
  // speed_msg.vector.x = speed_act_left;    //left wheel speed (in m/s)
  // speed_msg.vector.y = speed_act_right;   //right wheel speed (in m/s)
  // speed_msg.vector.z = time/1000;         //looptime, should be the same as specified in LOOPTIME (in s)
  // speed_pub.publish(&speed_msg);
//  nh.loginfo("Publishing odometry");
  Serial.print(speed_act_left);
  Serial.print(",");
  Serial.print(speed_act_right);
  bool gripper_state;
  if(digitalRead(limit_close0 || limit_close1)){
    gripper_state = true;
  }
  else{
    gripper_state = false;
  }
  Serial.print(",");
  Serial.print(gripper_state);
  Serial.print(",");
  Serial.println(ir_scan);
  int gas_value = analogRead(sensor);
}


// ************** encoders interrupts **************

// ************** encoder 1 *********************


void change_left_a(){  

  // look for a low-to-high on channel A
  if (digitalRead(left.en_a) == HIGH) { 
    // check channel B to see which way encoder is turning
    if (digitalRead(left.en_b) == LOW) {  
      encoder0Pos = encoder0Pos + 1;         // CW
    } 
    else {
      encoder0Pos = encoder0Pos - 1;         // CCW
    }
  }
  else   // must be a high-to-low edge on channel A                                       
  { 
    // check channel B to see which way encoder is turning  
    if (digitalRead(left.en_b) == HIGH) {   
      encoder0Pos = encoder0Pos + 1;          // CW
    } 
    else {
      encoder0Pos = encoder0Pos - 1;          // CCW
    }
  }
 
}

void change_left_b(){  

  // look for a low-to-high on channel B
  if (digitalRead(left.en_b) == HIGH) {   
   // check channel A to see which way encoder is turning
    if (digitalRead(left.en_a) == HIGH) {  
      encoder0Pos = encoder0Pos + 1;         // CW
    } 
    else {
      encoder0Pos = encoder0Pos - 1;         // CCW
    }
  }
  // Look for a high-to-low on channel B
  else { 
    // check channel B to see which way encoder is turning  
    if (digitalRead(left.en_a) == LOW) {   
      encoder0Pos = encoder0Pos + 1;          // CW
    } 
    else {
      encoder0Pos = encoder0Pos - 1;          // CCW
    }
  }
  

}

// ************** encoder 2 *********************

void change_right_a(){  

  // look for a low-to-high on channel A
  if (digitalRead(right.en_a) == HIGH) { 
    // check channel B to see which way encoder is turning
    if (digitalRead(right.en_b) == LOW) {  
      encoder1Pos = encoder1Pos - 1;         // CW
    } 
    else {
      encoder1Pos = encoder1Pos + 1;         // CCW
    }
  }
  else   // must be a high-to-low edge on channel A                                       
  { 
    // check channel B to see which way encoder is turning  
    if (digitalRead(right.en_b) == HIGH) {   
      encoder1Pos = encoder1Pos - 1;          // CW
    } 
    else {
      encoder1Pos = encoder1Pos + 1;          // CCW
    }
  }
 
}

void change_right_b(){  

  // look for a low-to-high on channel B
  if (digitalRead(right.en_b) == HIGH) {   
   // check channel A to see which way encoder is turning
    if (digitalRead(right.en_a) == HIGH) {  
      encoder1Pos = encoder1Pos - 1;         // CW
    } 
    else {
      encoder1Pos = encoder1Pos + 1;         // CCW
    }
  }
  // Look for a high-to-low on channel B
  else { 
    // check channel B to see which way encoder is turning  
    if (digitalRead(right.en_a) == LOW) {   
      encoder1Pos = encoder1Pos - 1;          // CW
    } 
    else {
      encoder1Pos = encoder1Pos + 1;          // CCW
    }
  }
  

}
