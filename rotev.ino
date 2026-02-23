#include <TektiteRotEv.h>

RotEv rotev;

// ========== CONFIGURATION ==========

// --- Physical Constants ---
const float WHEEL_DIAMETER_M = 0.053; 
const float WHEELBASE_M = 0.120;           // Distance between left and right wheels
const float MAX_SPEED_MPS = 0.85;      
const float TARGET_DISTANCE_M = 10.0;      // 7.0 to 10.0 meters
const float TOTAL_RUN_WINDOW_S = 10.0;     // 10.0 to 20.0 seconds

// --- Motor Balancing ---
const float MOTOR_BIAS_RIGHT = 1.0;   
const float MOTOR_BIAS_LEFT = 1.0;   

// --- Bonus Challenge Configuration ---
const bool BONUS_MODE = false;             // true = aim for lateral offset, false = centered
const float TARGET_LATERAL_OFFSET_M = -0.5; // Lateral offset in meters (+ = right, - = left)
                                            // DEFAULT: -0.5m (for testing with cans at -1.0m and 0.0m)
                                           // SUPERVISOR'S CAN (FIXED): -1.0m (1m left of center)
                                           // YOUR CAN: You place it (must be 1.0m from supervisor's can)
                                           // 
                                           // Example calculations:
                                           // - Your can at 0.0m (center): Gap = 1.0m, Offset = (-1.0 + 0.0)/2 = -0.5m
                                           // - Your can at -0.5m: Gap = 0.5m, Offset = (-1.0 + -0.5)/2 = -0.75m
                                           // - Your can at -0.3m: Gap = 0.7m, Offset = (-1.0 + -0.3)/2 = -0.65m

// --- PID Gains (Heading Control) ---
float Kp_heading = 1.2;  
float Ki_heading = 0.04; 
float Kd_heading = 0.1;  

// --- Lateral Control Gain (Bonus Mode) ---
float LATERAL_HEADING_GAIN = 0.5;  // How much heading to apply per meter of lateral error

// ========== GLOBAL VARIABLES ==========
float currentHeading = 0;
float integralHeading = 0; 
float lastYawRate = 0;
float distanceTraveled = 0;
float lateralPosition = 0;      // Current lateral position (Y coordinate)
float lastEnc1 = 0;
float lastEnc2 = 0;
unsigned long lastUpdateTime = 0;
bool isRunning = false;
float gyroOffset = 0;

// ========== GYRO CALIBRATION ==========
void setupGyro() {
  rotev.ledWrite(0, 0, 1); // Blue for calibration
  Serial.println("Calibrating Gyro... DO NOT MOVE");
  float sum = 0;
  for(int i = 0; i < 200; i++) {
    sum += rotev.readYawRate();
    delay(10);
  }
  gyroOffset = sum / 200.0;
  Serial.print("Gyro Offset: "); Serial.println(gyroOffset);
  
  // Flash green to show calibration is done
  rotev.ledWrite(0, 1, 0);
  delay(300);
  
  // Show mode indicator
  if (BONUS_MODE) {
    rotev.ledWrite(0.5, 0, 0.5); // Purple = Bonus mode
  } else {
    rotev.ledWrite(0, 0.2, 0);   // Dim green = Straight mode
  }
}

void setup() {
  Serial.begin(115200);
  rotev.begin();
  setupGyro();
  
  Serial.println("=== Science Olympiad EV ===");
  Serial.print("Mode: ");
  if (BONUS_MODE) {
    Serial.println("*** BONUS CHALLENGE MODE ***");
    Serial.print("Target Lateral Offset: "); Serial.print(TARGET_LATERAL_OFFSET_M); Serial.println(" m");
    if (TARGET_LATERAL_OFFSET_M == 0.0) {
      Serial.println("WARNING: Lateral offset is 0.0m - same as straight mode!");
    }
  } else {
    Serial.println("STRAIGHT LINE MODE");
  }
  Serial.print("Target Distance: "); Serial.print(TARGET_DISTANCE_M); Serial.println(" m");
  Serial.print("Target Time: "); Serial.print(TOTAL_RUN_WINDOW_S); Serial.println(" s");
}

void loop() {
  // Check for button press
  if (rotev.goButtonPressed() && !isRunning) {
    unsigned long firstClickTime = millis();
    bool secondClickDetected = false;
    
    // Wait up to 400ms to see if a second click happens
    while (millis() - firstClickTime < 400) {
      delay(50);
      if (!rotev.goButtonPressed()) {
         while (millis() - firstClickTime < 400) {
           if (rotev.goButtonPressed()) {
             secondClickDetected = true;
             break;
           }
         }
      }
      if (secondClickDetected) break;
    }

    if (secondClickDetected) {
      // Double click: Reset Gyro
      setupGyro();
    } else {
      // Single click: Start Run
      executeTimedRun();
    }
  }

  if (rotev.stopButtonPressed()) {
    stopRobot();
  }
}

// ========== HELPER FUNCTIONS ==========
float handleRollover(float current, float last) {
  float diff = current - last;
  if (diff > PI) diff -= 2 * PI;
  if (diff < -PI) diff += 2 * PI;
  return diff;
}

float getCleanYawRate() {
  return rotev.readYawRate() - gyroOffset;
}

// ========== MAIN RUN FUNCTION ==========
void executeTimedRun() {
  // Calculate wait time to hit target time window
  float driveDuration = TARGET_DISTANCE_M / MAX_SPEED_MPS;
  float waitTime = TOTAL_RUN_WINDOW_S - driveDuration;
  if (waitTime < 0) waitTime = 0;

  // Wait period (yellow LED)
  rotev.ledWrite(1, 1, 0);
  Serial.print("Waiting "); Serial.print(waitTime); Serial.println(" seconds...");
  delay(waitTime * 1000);

  // Start driving
  resetOdometry();
  rotev.motorEnable(true);
  rotev.ledWrite(0, 1, 1); // Cyan = running
  isRunning = true;

  Serial.println("=== RUN STARTED ===");

  while (distanceTraveled < TARGET_DISTANCE_M) {
    if (rotev.stopButtonPressed()) break;
    updateOdometry();
    
    // ========== CALCULATE DESIRED HEADING ==========
    float desiredHeading = 0;  // Default: go straight (heading = 0)
    
    if (BONUS_MODE) {
      // Calculate lateral error (positive = need to go right, negative = need to go left)
      float lateralError = TARGET_LATERAL_OFFSET_M - lateralPosition;
      
      // To go left (negative lateral error), need negative heading (turn left)
      // Simple proportional control for desired heading
      desiredHeading = lateralError * LATERAL_HEADING_GAIN;
      desiredHeading = constrain(desiredHeading, -0.3, 0.3);
    }

    // ========== HEADING CONTROL (PID) ==========
    float headingError = desiredHeading - currentHeading;
    integralHeading += headingError;
    integralHeading = constrain(integralHeading, -2.0, 2.0);

    float totalCorrection = (headingError * Kp_heading) + 
                           (integralHeading * Ki_heading) - 
                           (getCleanYawRate() * Kd_heading);
    totalCorrection = constrain(totalCorrection, -0.5, 0.5);

    // ========== MOTOR CONTROL ==========
    float basePower = 0.50; 
    
    float leftPower = (basePower - totalCorrection) * MOTOR_BIAS_LEFT;
    float rightPower = (basePower + totalCorrection) * MOTOR_BIAS_RIGHT;

    rotev.motorWrite1(-constrain(rightPower, -1.0, 1.0));
    rotev.motorWrite2(constrain(leftPower, -1.0, 1.0));

    // ========== DEBUG OUTPUT ==========
    Serial.print("D:"); Serial.print(distanceTraveled, 3);
    Serial.print(" | H:"); Serial.print(currentHeading, 3);
    if (BONUS_MODE) {
      Serial.print(" | Y:"); Serial.print(lateralPosition, 3);
      Serial.print(" | Ytgt:"); Serial.print(TARGET_LATERAL_OFFSET_M, 3);
      Serial.print(" | Yerr:"); Serial.print(TARGET_LATERAL_OFFSET_M - lateralPosition, 3);
      Serial.print(" | Hdes:"); Serial.print(desiredHeading, 3);
    }
    Serial.println();
    
    delay(10); 
  }
  
  stopRobot();
  
  // Print final stats
  Serial.println("=== RUN COMPLETE ===");
  Serial.print("Final Distance: "); Serial.print(distanceTraveled); Serial.println(" m");
  Serial.print("Final Heading: "); Serial.print(currentHeading); Serial.println(" rad");
  if (BONUS_MODE) {
    Serial.print("Final Lateral: "); Serial.print(lateralPosition); Serial.println(" m");
    Serial.print("Lateral Error: "); Serial.print(TARGET_LATERAL_OFFSET_M - lateralPosition); Serial.println(" m");
  }
}

// ========== ODOMETRY UPDATE ==========
void updateOdometry() {
  unsigned long now = millis();
  float dt = (now - lastUpdateTime) / 1000.0;
  if (dt <= 0) return;

  // Read encoders
  float rawEnc1 = rotev.enc1Angle();
  float rawEnc2 = -rotev.enc2Angle();

  float deltaTheta1 = handleRollover(rawEnc1, lastEnc1);
  float deltaTheta2 = handleRollover(rawEnc2, lastEnc2);

  // Calculate wheel distances
  float distRight = deltaTheta1 * (WHEEL_DIAMETER_M / 2.0);
  float distLeft = deltaTheta2 * (WHEEL_DIAMETER_M / 2.0);
  float avgDist = (distRight + distLeft) / 2.0;
  
  // Update forward distance
  distanceTraveled += avgDist;
  
  // Update heading from gyro
  float currentYawRate = getCleanYawRate();
  float oldHeading = currentHeading;
  currentHeading += ((currentYawRate + lastYawRate) / 2.0) * dt;
  
  // Update lateral position using differential drive odometry
  // When wheels travel different distances, vehicle moves laterally
  float headingMid = (oldHeading + currentHeading) / 2.0;
  lateralPosition += avgDist * sin(headingMid);

  lastEnc1 = rawEnc1; 
  lastEnc2 = rawEnc2;
  lastYawRate = currentYawRate; 
  lastUpdateTime = now;
}

// ========== RESET ODOMETRY ==========
void resetOdometry() {
  currentHeading = 0; 
  integralHeading = 0;
  distanceTraveled = 0;
  lateralPosition = 0;
  lastEnc1 = rotev.enc1Angle(); 
  lastEnc2 = -rotev.enc2Angle();
  lastYawRate = getCleanYawRate(); 
  lastUpdateTime = millis();
}

// ========== STOP ROBOT ==========
void stopRobot() {
  rotev.motorWrite1(0); 
  rotev.motorWrite2(0);
  rotev.motorEnable(false); 
  rotev.ledWrite(0, 1, 0);  // Green = stopped
  isRunning = false;
  Serial.println("STOPPED");
}
