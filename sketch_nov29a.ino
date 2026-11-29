const short ledpin = 2;
const short cooldown = 1000;
unsigned long old_time = 0;
bool blinked = false;
void setup() {
  pinMode(ledpin,OUTPUT);

}

void loop() {
  unsigned long timer = millis();
  if(timer - old_time >= cooldown){
    blinked = !blinked;
    old_time = timer;
  }
  digitalWrite(ledpin, blinked);


}
