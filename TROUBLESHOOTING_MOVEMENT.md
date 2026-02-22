# Troubleshooting: Vehicle Only Moves 5cm

## Quick Fixes (Try These First)

### Fix 1: Increase Speed Parameters

The default speeds may be too conservative. Try these settings:

```cpp
const float MIN_SPEED = 0.30f;              // Increased from 0.25
const float MAX_SPEED = 1.0f;               // Full power
const float SPEED_CALIBRATION = 0.8f;       // Increased from 0.5
```

### Fix 2: Start with Short Test Distance

Don't test with 8 meters right away! Start small:

```cpp
const float TARGET_DISTANCE_MM = 500.0f;    // Just 50cm for testing
const uint32_t TARGET_TIME_MS = 3000;       // 3 seconds
```

### Fix 3: Check Motor Connections

1. Are motors connected correctly?
2. Is battery voltage sufficient? (should be 7-12V)
3. Are motor drivers enabled?

### Fix 4: Test Motors Directly

Add this to the top of your code to test if motors work at all:

```cpp
void testMotors() {
  rotev.motorEnable(true);
  rotev.motorWrite1(0.5f);   // Left motor at 50%
  rotev.motorWrite2(0.5f);   // Right motor at 50%
  delay(2000);               // Run for 2 seconds
  rotev.motorEnable(false);
}

// In setup(), call testMotors() before anything else
```

---

## Detailed Diagnosis

### Issue: Speed Calculation May Be Too Low

The current code calculates speed based on distance and time:

```cpp
// For 8000mm in 15000ms:
distM = 8.0 meters
timeS = 15.0 seconds
requiredSpeed = 8.0 / 15.0 = 0.533 m/s
baseSpeed = 0.5 × 0.533 = 0.267

// This is the motor power (0.0 to 1.0)
// 0.267 might be too low to overcome friction!
```

### Solution: Increase SPEED_CALIBRATION

```cpp
const float SPEED_CALIBRATION = 1.0f;  // Try 1.0 instead of 0.5
```

This will double the motor power.

---

## Step-by-Step Debugging

### Step 1: Verify Hardware

**Check motors:**
```cpp
void setup() {
  rotev.begin();
  rotev.motorEnable(true);
  
  // Test left motor
  rotev.motorWrite1(0.5f);
  rotev.motorWrite2(0.0f);
  delay(2000);
  
  // Test right motor
  rotev.motorWrite1(0.0f);
  rotev.motorWrite2(0.5f);
  delay(2000);
  
  // Both motors
  rotev.motorWrite1(0.5f);
  rotev.motorWrite2(0.5f);
  delay(2000);
  
  rotev.motorEnable(false);
  // Continue with normal setup...
}
```

**Expected behavior:**
- Left motor runs alone for 2s
- Right motor runs alone for 2s
- Both motors run for 2s
- Vehicle should move forward about 1-2 meters total

**If this doesn't work:**
- Check battery voltage
- Check motor wiring
- Check motor driver connections
- Verify motors aren't mechanically stuck

---

### Step 2: Test with Simple Settings

Replace your configuration with these test settings:

```cpp
// SIMPLE TEST CONFIGURATION
const float TARGET_DISTANCE_MM = 500.0f;    // Just 50cm
const uint32_t TARGET_TIME_MS = 2000;       // 2 seconds
const bool BONUS_MODE = false;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;

const float MIN_SPEED = 0.40f;              // Higher minimum
const float MAX_SPEED = 1.0f;               // Full power
const float SPEED_CALIBRATION = 1.5f;       // Much higher
```

**Expected behavior:**
- Vehicle should move forward about 50cm in 2 seconds
- Should be clearly visible movement

**If this works:**
- Hardware is fine
- Speed calibration needs adjustment for longer distances

**If this still doesn't work:**
- Hardware issue (see Step 1)

---

### Step 3: Check Encoder Readings

Add Serial output to see what's happening:

```cpp
void loop() {
  // ... existing code ...
  
  if (going) {
    // Add this to see what's happening
    if (millis() % 200 == 0) {  // Print every 200ms
      Serial.print("Dist: ");
      Serial.print(distanceMM);
      Serial.print(" Speed: ");
      Serial.print(currentSpeed);
      Serial.print(" Enc1: ");
      Serial.print(enc1Total);
      Serial.print(" Enc2: ");
      Serial.println(enc2Total);
    }
  }
}
```

**What to look for:**
- Are encoders changing? (enc1Total, enc2Total should increase)
- Is distance accumulating? (distanceMM should grow)
- Is speed reasonable? (currentSpeed should be 0.3-1.0)

---

### Step 4: Bypass Speed Profile (Test)

Temporarily use constant speed to test:

```cpp
// In loop(), replace this line:
float currentSpeed = getTrapezoidalSpeed(distanceMM, TARGET_DISTANCE_MM, baseSpeed);

// With this:
float currentSpeed = 0.60f;  // Constant 60% power
```

**If this works:**
- Speed profile calculation is the issue
- Use simpler acceleration profile

**If this doesn't work:**
- Motor power issue
- Check battery voltage

---

## Common Causes

### Cause 1: Speed Too Low
**Symptom:** Vehicle barely moves or moves very slowly

**Solution:**
```cpp
const float SPEED_CALIBRATION = 1.5f;  // Increase significantly
const float MIN_SPEED = 0.35f;         // Higher minimum
const float MAX_SPEED = 1.0f;          // Full power
```

### Cause 2: Acceleration Phase Too Long
**Symptom:** Vehicle spends entire run accelerating, never reaches cruise speed

**Solution:**
```cpp
// In setup(), after line 152, add:
ACCEL_DISTANCE_MM = TARGET_DISTANCE_MM * 0.15f;  // 15% of distance
DECEL_DISTANCE_MM = TARGET_DISTANCE_MM * 0.20f;  // 20% of distance
```

### Cause 3: Battery Voltage Too Low
**Symptom:** Motors don't have enough power

**Solution:**
- Charge battery fully
- Check battery voltage (should be 7-12V)
- Try fresh batteries

### Cause 4: Mechanical Friction
**Symptom:** Motors run but vehicle doesn't move

**Solution:**
- Check wheels aren't stuck
- Verify vehicle rolls freely when pushed
- Check for mechanical binding
- Reduce vehicle weight

### Cause 5: Motor Wiring Reversed
**Symptom:** One motor fights the other

**Solution:**
- Check motor polarity
- Swap wires on one motor if needed

---

## Recommended Test Configuration

Use this configuration for initial testing:

```cpp
// ========== TEST CONFIGURATION ==========
const float TARGET_DISTANCE_MM = 1000.0f;   // 1 meter
const uint32_t TARGET_TIME_MS = 5000;       // 5 seconds
const bool BONUS_MODE = false;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;

const float TRIM_BIAS = 0.0f;               // Start at zero
const float WHEEL_DIAMETER_MM = 53.0f;
const float WHEELBASE_MM = 120.0f;

const float CORRECTION_GAIN = 0.035f;
const float PID_KP = 0.020f;
const float PID_KI = 0.0002f;
const float PID_KD = 0.015f;
const float PID_MAX_CORRECTION = 0.25f;

const float LATERAL_CORRECTION_GAIN = 0.020f;
const float MAX_LATERAL_CORRECTION = 0.20f;

const float MIN_SPEED = 0.35f;              // Higher for testing
const float MAX_SPEED = 1.0f;               // Full power
const float SPEED_CALIBRATION = 1.0f;       // Start at 1.0
```

**Expected behavior:**
- Vehicle should move forward about 1 meter
- Should take about 5 seconds
- Movement should be clearly visible

**Once this works, gradually:**
1. Increase distance to 2m, 3m, 5m, 8m
2. Adjust SPEED_CALIBRATION for time accuracy
3. Calibrate TRIM_BIAS for straight line
4. Test with competition distances

---

## Alternative: Simplified Code

If the complex speed profile is causing issues, here's a simplified version:

```cpp
// Replace getTrapezoidalSpeed() with simple version:
float getTrapezoidalSpeed(float currentDistance, float targetDistance, float maxSpeed) {
  // Simple linear ramp up and down
  float accelDist = 300.0f;  // 30cm to accelerate
  float decelDist = 400.0f;  // 40cm to decelerate
  
  if (currentDistance < accelDist) {
    // Linear acceleration
    return MIN_SPEED + (maxSpeed - MIN_SPEED) * (currentDistance / accelDist);
  } else if (currentDistance > (targetDistance - decelDist)) {
    // Linear deceleration
    float remaining = targetDistance - currentDistance;
    return MIN_SPEED + (maxSpeed - MIN_SPEED) * (remaining / decelDist);
  } else {
    // Cruise
    return maxSpeed;
  }
}
```

---

## Emergency: Just Make It Move!

If nothing else works, use this minimal code:

```cpp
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
  }

  if (!going) {
    rotev.ledWrite(0.3f, 0.0f, 0.3f);
    delay(10);
    return;
  }

  rotev.ledWrite(0.0f, 0.4f, 0.4f);
  rotev.motorEnable(true);
  
  uint32_t elapsed = millis() - runStartMs;
  
  if (elapsed >= 5000) {  // Stop after 5 seconds
    rotev.motorEnable(false);
    going = false;
    rotev.ledWrite(0.0f, 0.5f, 0.0f);
  } else {
    // Just drive straight at constant speed
    rotev.motorWrite1(-0.60f);  // Left motor
    rotev.motorWrite2(0.60f);   // Right motor
  }
  
  delay(10);
}
```

**This should definitely make it move!** If this doesn't work, it's a hardware issue.

---

## Checklist

Before asking for more help, verify:

- [ ] Battery is charged (measure voltage: should be >7V)
- [ ] Motors are connected to motor drivers
- [ ] Motor drivers are connected to Tektite board
- [ ] Encoders are connected (code won't stop motors if encoders don't work)
- [ ] Vehicle wheels roll freely when pushed
- [ ] Code uploads without errors
- [ ] GO button is pressed (not just touched)
- [ ] STOP button hasn't been pressed
- [ ] Motors aren't mechanically stuck

---

## What to Report

If still not working, provide:

1. **Battery voltage:** _____ V
2. **What happens when GO pressed:** (nothing / LED changes / motors hum / wheels turn slightly / etc.)
3. **LED color when running:** (magenta / cyan / other)
4. **Encoder readings changing?** (yes / no / don't know)
5. **Motors make sound?** (yes / no)
6. **Wheels can spin freely by hand?** (yes / no)
7. **Which test configuration tried:** (original / test / simplified / emergency)

---

## Most Likely Causes (in order)

1. **Speed calibration too low** (90% probability)
   - Solution: Increase SPEED_CALIBRATION to 1.0 or higher

2. **MIN_SPEED too low** (80% probability)
   - Solution: Increase MIN_SPEED to 0.35 or higher

3. **Battery voltage low** (50% probability)
   - Solution: Charge or replace battery

4. **Acceleration phase too long** (40% probability)
   - Solution: Reduce ACCEL_DISTANCE_MM

5. **Motor wiring issue** (20% probability)
   - Solution: Check connections

---

**Try the updated code I just pushed - it has much higher default speeds! 🚀**
