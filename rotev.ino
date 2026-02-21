/*
* Scioly EV — Straight only. Encoder-based correction for straight line.
* Two parameters: target distance, target time.
*/

#include <TektiteRotEv.h>

RotEv rotev;

// ---------- Only parameters you set ----------
const float TARGET_DISTANCE_MM = 7000.0f;   // mm (7 m)
const uint32_t TARGET_TIME_MS  = 20000;     // ms (20 s)

// Encoder-based correction
const float CORRECTION_GAIN = 0.035f;  // Increased for stronger correction

// Trim/Bias: Adjust if vehicle curves left or right
// Positive = corrects left curve (adds power to left motor)
// Negative = corrects right curve (adds power to right motor)
const float TRIM_BIAS = 0.03f;  // Start at 0.03, adjust in steps of ±0.01

// PID gains for gyro heading control (straight line)
const float PID_KP = 0.020f;   // Proportional - main correction
const float PID_KI = 0.0002f;  // Very low integral to prevent windup
const float PID_KD = 0.015f;   // Higher derivative to dampen oscillation
const float PID_MAX_CORRECTION = 0.25f;  // Higher max correction

// Trapezoidal profile parameters (adaptive based on target time)
float ACCEL_DISTANCE_MM = 1500.0f;         // Will be adjusted based on speed
float DECEL_DISTANCE_MM = 2000.0f;         // Will be adjusted based on speed
const float MIN_SPEED = 0.10f;             // Starting/ending speed (extremely low for imperceptible start)
const float MAX_SPEED = 0.75f;             // Cruise speed (will be calculated or capped)

// Overshoot compensation (mm) - dynamically calculated based on cruise speed
float overshootCompensation = 35.0f;

// ---------- Fixed ----------
const float WHEEL_DIAMETER_MM = 53.0f;
const float MM_PER_DEG        = (3.14159265f * WHEEL_DIAMETER_MM) / 360.0f;
const float SPEED_CALIBRATION = 2.0f;
float baseSpeed;

bool going = false;
bool goPressed = false;

float enc1Prev = 0, enc2Prev = 0;
float enc1Total = 0, enc2Total = 0;  // cumulative degrees per wheel
float distanceMM = 0;
uint32_t runStartMs = 0;

// Odometry state (track position on field)
float posX_mm = 0;        // Forward distance along track
float posY_mm = 0;        // Lateral position (0 = center, + = right, - = left)
float heading_deg = 0;    // Current heading angle (0 = straight forward)

// Lateral correction parameters
const float LATERAL_CORRECTION_GAIN = 0.015f;  // How aggressively to correct lateral drift
const float MAX_LATERAL_CORRECTION = 0.15f;    // Maximum correction for lateral position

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
  
  // Calculate cruise speed from distance/time
  if (TARGET_TIME_MS > 0) {
    float distM = TARGET_DISTANCE_MM / 1000.0f;
    float timeS = TARGET_TIME_MS / 1000.0f;
    baseSpeed = SPEED_CALIBRATION * (distM / timeS);
    baseSpeed = constrain(baseSpeed, MIN_SPEED, MAX_SPEED);
    
    // Adaptive acceleration/deceleration distances based on speed AND total distance
    float speedFactor = baseSpeed / MAX_SPEED;  // 0.0 to 1.0
    float accelBase = 800.0f + (1200.0f * speedFactor);  // 800mm to 2000mm
    float decelBase = 1200.0f + (1800.0f * speedFactor); // 1200mm to 3000mm
    
    // Limit accel+decel to max 70% of total distance (ensure cruise phase exists)
    float maxAccelDecel = TARGET_DISTANCE_MM * 0.35f;  // 35% each
    ACCEL_DISTANCE_MM = min(accelBase, maxAccelDecel);
    DECEL_DISTANCE_MM = min(decelBase, maxAccelDecel);
    
    // Dynamic overshoot compensation based on cruise speed
    // Higher speed = more momentum = more overshoot
    // Reduced by 52mm to compensate for undershoot
    overshootCompensation = max(0.0f, -37.0f + (baseSpeed * 80.0f));  // Adjusted for undershoot
  } else {
    baseSpeed = 0.45f;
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
  // If wheels travel different distances, vehicle is turning
  float deltaHeading_deg = (distRight_mm - distLeft_mm) / WHEEL_DIAMETER_MM * (180.0f / PI);
  heading_deg += deltaHeading_deg;
  
  // Update position using current heading
  float heading_rad = heading_deg * (PI / 180.0f);
  posX_mm += avgDist_mm * cos(heading_rad);  // Forward component
  posY_mm += avgDist_mm * sin(heading_rad);  // Lateral component (drift)
  
  distanceMM += avgDist_mm;

  uint32_t elapsed = millis() - runStartMs;
  // Stop early to account for momentum (dynamic compensation based on speed)
  // Add 50mm to compensate for consistent undershoot
  bool atDistance = (distanceMM >= (TARGET_DISTANCE_MM - overshootCompensation + 50.0f));
  bool atTime     = (TARGET_TIME_MS > 0 && elapsed >= TARGET_TIME_MS);

  if (atDistance || atTime) {
    rotev.motorEnable(false);
    going = false;
  } else {
    // Get current speed from trapezoidal profile
    float currentSpeed = getTrapezoidalSpeed(distanceMM, TARGET_DISTANCE_MM, baseSpeed);
    
    // Encoder-based correction (balance wheel rotations)
    float diff = enc1Total - enc2Total;  // positive = right ahead, negative = left ahead
    float encoderCorrection = diff * CORRECTION_GAIN;
    encoderCorrection = constrain(encoderCorrection, -0.30f, 0.30f);  // Higher limit
    
    // Lateral position correction (steer back to center if drifted)
    // Positive posY = drifted right, need to steer left (reduce right motor)
    float lateralCorrection = -posY_mm * LATERAL_CORRECTION_GAIN;
    lateralCorrection = constrain(lateralCorrection, -MAX_LATERAL_CORRECTION, MAX_LATERAL_CORRECTION);

    // PID correction using gyro (keep yaw rate at 0)
    float yawRate = rotev.readYawRateDegrees();
    float error = 0.0f - yawRate;  // target yaw rate is 0
    
    // Only accumulate integral if error is small (prevent windup during large errors)
    if (fabs(error) < 20.0f) {
      pidIntegral += error * dt;
    }
    pidIntegral = constrain(pidIntegral, -20.0f, 20.0f);  // Tighter anti-windup
    
    float derivative = (error - pidLastError) / dt;
    pidLastError = error;
    
    float pidCorrection = PID_KP * error + PID_KI * pidIntegral + PID_KD * derivative;
    pidCorrection = constrain(pidCorrection, -PID_MAX_CORRECTION, PID_MAX_CORRECTION);

    // Combine all corrections (encoder + PID + lateral position)
    float totalCorrection = encoderCorrection - pidCorrection + lateralCorrection;
    totalCorrection = constrain(totalCorrection, -0.50f, 0.50f);  // Higher total limit

    // Apply trim bias to correct constant drift
    float leftSpeed  = currentSpeed - totalCorrection + TRIM_BIAS;
    float rightSpeed = currentSpeed + totalCorrection - TRIM_BIAS;
    
    rotev.motorWrite1(-leftSpeed);
    rotev.motorWrite2(rightSpeed);
  }

  delay(2);  // Higher loop frequency (500Hz) for smoother control
}
