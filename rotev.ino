/*
* Science Olympiad Electric Vehicle - Tektite Standard Kit
* 
* TRACK LAYOUT:
* - Straight run from Start Point to Target Point (7.0 to 10.0 meters)
* - Bonus Line at halfway point (perpendicular to track)
* - Two cans on Bonus Line, 1.0m apart vertically
* - Vehicle must pass between cans for bonus points
* 
* FEATURES:
* - Precision distance control (0.01m increments)
* - Precision timing (0.5s increments)
* - Straight-line mode: Drive centered
* - Bonus mode: Drive with lateral offset to pass between cans
*/

#include <TektiteRotEv.h>

RotEv rotev;

// ========== MAIN CONFIGURATION ==========

// TARGET PARAMETERS (Science Olympiad requirements)
const float TARGET_DISTANCE_MM = 10000.0f;  // 7000 to 10000 mm (7.0 to 10.0 m)
const uint32_t TARGET_TIME_MS  = 10000;     // 10000 to 20000 ms (10.0 to 20.0 s)

// BONUS MODE CONFIGURATION
const bool BONUS_MODE = false;              // true = aim for lateral offset, false = centered
const float TARGET_LATERAL_OFFSET_MM = 0.0f; // Lateral offset to aim for (+ = right, - = left)
                                             // Set this to pass between the bonus cans
                                             // Example: If cans are at +500mm and -500mm, set to 0
                                             // Example: If cans are at +300mm and -700mm, set to -200mm

// VEHICLE CALIBRATION
const float TRIM_BIAS = 0.00f;              // Adjust if vehicle curves consistently:
                                            // If curves LEFT: increase (try 0.02, 0.04, 0.06)
                                            // If curves RIGHT: decrease (try -0.02, -0.04, -0.06)
const float WHEEL_DIAMETER_MM = 53.0f;      // Measure your wheel diameter
const float WHEELBASE_MM = 120.0f;          // Distance between left and right wheels

// CONTROL TUNING
const float CORRECTION_GAIN = 0.08f;        // Encoder-based correction strength (increased for faster correction)
const float PID_KP = 0.045f;                // Proportional gain (increased significantly)
const float PID_KI = 0.0005f;               // Integral gain (increased to eliminate steady-state error)
const float PID_KD = 0.025f;                // Derivative gain (increased for better damping)
const float PID_MAX_CORRECTION = 0.40f;     // Maximum PID correction (increased)

// LATERAL TRACKING (for bonus mode)
const float LATERAL_CORRECTION_GAIN = 0.040f;  // How aggressively to reach target offset (doubled)
const float MAX_LATERAL_CORRECTION = 0.30f;    // Maximum lateral correction (increased)

// SPEED PROFILE
const float MIN_SPEED = 0.25f;              // Starting/ending speed (increased for actual movement)
const float MAX_SPEED = 1.0f;               // Maximum cruise speed (increased to full power)
const float SPEED_CALIBRATION = 0.5f;       // Speed multiplier for time accuracy (reduced to compensate)

// Adaptive parameters (calculated in setup)
float ACCEL_DISTANCE_MM = 1500.0f;
float DECEL_DISTANCE_MM = 2000.0f;
float overshootCompensation = 35.0f;

// ========== INTERNAL CONSTANTS ==========
const float MM_PER_DEG = (3.14159265f * WHEEL_DIAMETER_MM) / 360.0f;
float baseSpeed;

// ========== STATE VARIABLES ==========
bool going = false;
bool goPressed = false;

// Encoder state
float enc1Prev = 0, enc2Prev = 0;
float enc1Total = 0, enc2Total = 0;
float distanceMM = 0;
uint32_t runStartMs = 0;

// Odometry state (track position on field)
float posX_mm = 0;        // Forward distance along track
float posY_mm = 0;        // Lateral position (0 = center, + = right, - = left)
float heading_deg = 0;    // Current heading angle (0 = straight forward)

// PID state
float pidIntegral = 0;
float pidLastError = 0;
uint32_t lastTimeUs = 0;

float angleDelta(float now, float prev) {
  float d = now - prev;
  if (d > 180.0f)  d -= 360.0f;
  if (d < -180.0f) d += 360.0f;
  return d;
}

// Ultra-smooth septic (7th order) S-curve velocity profile
// Provides continuous derivatives up to 4th order for imperceptible motion
float getTrapezoidalSpeed(float currentDistance, float targetDistance, float maxSpeed) {
  float speedRange = maxSpeed - MIN_SPEED;
  
  // Acceleration phase - septic smoothstep (7th order polynomial)
  if (currentDistance < ACCEL_DISTANCE_MM) {
    float x = currentDistance / ACCEL_DISTANCE_MM;
    // Septic smoothstep: -20x^7 + 70x^6 - 84x^5 + 35x^4
    // Maximum smoothness with continuous 4th derivative
    float x2 = x * x;
    float x3 = x2 * x;
    float x4 = x3 * x;
    float smoothRatio = x4 * (35.0f - 84.0f * x + 70.0f * x2 - 20.0f * x3);
    return MIN_SPEED + speedRange * smoothRatio;
  }
  // Deceleration phase - septic smoothstep
  else if (currentDistance > (targetDistance - DECEL_DISTANCE_MM)) {
    float distRemaining = targetDistance - currentDistance;
    float x = distRemaining / DECEL_DISTANCE_MM;
    // Same septic smoothstep for deceleration
    float x2 = x * x;
    float x3 = x2 * x;
    float x4 = x3 * x;
    float smoothRatio = x4 * (35.0f - 84.0f * x + 70.0f * x2 - 20.0f * x3);
    return MIN_SPEED + speedRange * smoothRatio;
  }
  // Cruise phase
  else {
    return maxSpeed;
  }
}

void setup() {
  rotev.begin();
  rotev.ledWrite(0.0f, 0.0f, 0.0f);
  rotev.motorEnable(false);
  
  // Show mode on LED at startup
  if (BONUS_MODE) {
    rotev.ledWrite(0.5f, 0.0f, 0.5f);  // Purple = Bonus mode
  } else {
    rotev.ledWrite(0.0f, 0.0f, 0.5f);  // Blue = Straight mode
  }
  delay(500);
  rotev.ledWrite(0.0f, 0.0f, 0.0f);
  
  // Calculate cruise speed from distance/time
  if (TARGET_TIME_MS > 0) {
    float distM = TARGET_DISTANCE_MM / 1000.0f;
    float timeS = TARGET_TIME_MS / 1000.0f;
    // Calculate required average speed, then apply calibration
    float requiredSpeed = distM / timeS;
    baseSpeed = SPEED_CALIBRATION * requiredSpeed;
    baseSpeed = constrain(baseSpeed, MIN_SPEED, MAX_SPEED);
    
    // Adaptive acceleration/deceleration distances (shorter for responsiveness)
    float speedFactor = baseSpeed / MAX_SPEED;
    float accelBase = 400.0f + (800.0f * speedFactor);   // Shorter: 400-1200mm
    float decelBase = 600.0f + (1200.0f * speedFactor);  // Shorter: 600-1800mm
    
    // Limit accel+decel to max 60% of total distance
    float maxAccelDecel = TARGET_DISTANCE_MM * 0.30f;
    ACCEL_DISTANCE_MM = min(accelBase, maxAccelDecel);
    DECEL_DISTANCE_MM = min(decelBase, maxAccelDecel);
    
    // Dynamic overshoot compensation
    overshootCompensation = max(0.0f, 20.0f + (baseSpeed * 60.0f));
  } else {
    baseSpeed = 0.60f;
    overshootCompensation = 50.0f;
  }
  
  enc1Prev = rotev.enc1AngleDegrees();
  enc2Prev = rotev.enc2AngleDegrees();
  lastTimeUs = micros();
}

void loop() {
  if (rotev.goButtonPressed()) {
    goPressed = true;
  }
  if (rotev.stopButtonPressed()) {
    going = false;
    rotev.motorEnable(false);
  }
  if (!rotev.goButtonPressed() && goPressed) {
    goPressed = false;
    going = true;
    runStartMs = millis();
    distanceMM = 0;
    enc1Total = 0;
    enc2Total = 0;
    enc1Prev = rotev.enc1AngleDegrees();
    enc2Prev = rotev.enc2AngleDegrees();
    pidIntegral = 0;
    pidLastError = 0;
    lastTimeUs = micros();
    // Reset odometry
    posX_mm = 0;
    posY_mm = 0;
    heading_deg = 0;
  }

  if (!going) {
    rotev.ledWrite(0.3f, 0.0f, 0.3f);
    delay(10);
    return;
  }

  rotev.ledWrite(0.0f, 0.0f, 0.4f);
  rotev.motorEnable(true);

  // Calculate dt for PID
  uint32_t nowUs = micros();
  float dt = (nowUs - lastTimeUs) / 1000000.0f;
  if (dt <= 0 || dt > 0.1f) dt = 0.005f;
  lastTimeUs = nowUs;

  // Update encoders (enc1 = right, increases forward; enc2 = left, decreases forward)
  float e1 = rotev.enc1AngleDegrees();
  float e2 = rotev.enc2AngleDegrees();
  float d1 = angleDelta(e1, enc1Prev);   // right wheel delta (positive = forward)
  float d2 = -angleDelta(e2, enc2Prev);  // left wheel delta (INVERTED: negative reading = forward)
  enc1Prev = e1;
  enc2Prev = e2;
  enc1Total += d1;  // right wheel cumulative
  enc2Total += d2;  // left wheel cumulative
  
  // Calculate distance traveled by each wheel
  float distRight_mm = d1 * MM_PER_DEG;
  float distLeft_mm = d2 * MM_PER_DEG;
  float avgDist_mm = (distRight_mm + distLeft_mm) / 2.0f;
  
  // Update odometry - calculate position change
  float deltaHeading_deg = (distRight_mm - distLeft_mm) / WHEELBASE_MM * (180.0f / PI);
  heading_deg += deltaHeading_deg;
  
  // Update position using current heading
  float heading_rad = heading_deg * (PI / 180.0f);
  posX_mm += avgDist_mm * cos(heading_rad);  // Forward component
  posY_mm += avgDist_mm * sin(heading_rad);  // Lateral component
  
  distanceMM += avgDist_mm;

  uint32_t elapsed = millis() - runStartMs;
  bool atDistance = (distanceMM >= (TARGET_DISTANCE_MM - overshootCompensation));
  bool atTime = (TARGET_TIME_MS > 0 && elapsed >= TARGET_TIME_MS);

  if (atDistance || atTime) {
    rotev.motorEnable(false);
    going = false;
    rotev.ledWrite(0.0f, 0.5f, 0.0f);  // Green = finished
  } else {
    // Running - show cyan LED
    rotev.ledWrite(0.0f, 0.4f, 0.4f);
    
    // Get current speed from trapezoidal profile
    float currentSpeed = getTrapezoidalSpeed(distanceMM, TARGET_DISTANCE_MM, baseSpeed);
    
    // Encoder-based correction (balance wheel rotations)
    float diff = enc1Total - enc2Total;
    float encoderCorrection = diff * CORRECTION_GAIN;
    encoderCorrection = constrain(encoderCorrection, -0.30f, 0.30f);
    
    // Lateral position correction
    float targetLateral = BONUS_MODE ? TARGET_LATERAL_OFFSET_MM : 0.0f;
    float lateralError = targetLateral - posY_mm;  // positive = need to go right
    float lateralCorrection = lateralError * LATERAL_CORRECTION_GAIN;
    lateralCorrection = constrain(lateralCorrection, -MAX_LATERAL_CORRECTION, MAX_LATERAL_CORRECTION);

    // PID correction using gyro (keep yaw rate at 0 for straight line)
    float yawRate = rotev.readYawRateDegrees();
    float error = 0.0f - yawRate;
    
    if (fabs(error) < 20.0f) {
      pidIntegral += error * dt;
    }
    pidIntegral = constrain(pidIntegral, -20.0f, 20.0f);
    
    float derivative = (error - pidLastError) / dt;
    pidLastError = error;
    
    float pidCorrection = PID_KP * error + PID_KI * pidIntegral + PID_KD * derivative;
    pidCorrection = constrain(pidCorrection, -PID_MAX_CORRECTION, PID_MAX_CORRECTION);

    // Combine all corrections (increased max to allow stronger correction)
    float totalCorrection = encoderCorrection - pidCorrection + lateralCorrection;
    totalCorrection = constrain(totalCorrection, -0.70f, 0.70f);

    // Apply trim bias
    float leftSpeed = currentSpeed - totalCorrection + TRIM_BIAS;
    float rightSpeed = currentSpeed + totalCorrection - TRIM_BIAS;
    
    rotev.motorWrite1(-leftSpeed);
    rotev.motorWrite2(rightSpeed);
  }

  delay(2);  // Higher loop frequency (500Hz) for smoother control
}
