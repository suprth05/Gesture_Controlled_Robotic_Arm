#include <Servo.h>
int top=0;
Servo myservo;
void setup() {
  Serial.begin(9600);
  myservo.attach(9);
  
  // put your setup code here, to run once:

}

void loop() {
  
  myservo.write(0);
  if(top==180) 
  top=0;
  // put your main code here, to run repeatedly:
  delay(50); 

}
