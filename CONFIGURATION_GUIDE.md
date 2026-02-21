# Science Olympiad Electric Vehicle - Configuration Guide
## Tektite Standard Kit Control System

---

## Quick Start

### 1. Set Your Target Parameters

```cpp
const float TARGET_DISTANCE_M = 8.50f;  // 7.00 to 10.00 m (0.01m increments)
const float TARGET_TIME_S = 15.0f;      // 10.0 to 20.0 s (0.5s increments)
```

### 2. Choose Run Mode

**For straight-line runs:**
```cpp
const bool BONUS_CURVE_MODE = false;
```

**For bonus curve runs:**
```cpp
const bool BONUS_CURVE_MODE = true;
```

---

## Science Olympiad Rules Summary

### Distance Requirements
- **Range:** 7.00 m to 10.00 m
- **Increments:** 0.01 m (1 cm precision)
- **Examples:** 7.00m, 7.53m, 8.25m, 9.99m, 10.00m

### Time Requirements
- **Range:** 10.0 s to 20.0 s
- **Increments:** 0.5 s
- **Valid times:** 10.0s, 10.5s, 11.0s, ..., 19.5s, 20.0s

### Bonus Curve Challenge
- **Bonus Can Location:** Exact halfway point of target distance
  - Example: If target is 8.00m, bonus can is at 4.00m
- **Can 1 (Fixed):** 1000mm (1m) outward from halfway point
- **Can 2 (Your Choice):** You place this can closer to the halfway point
- **Gap Width:** Distance between Can 1 and Can 2 determines difficulty
  - Wider gap = easier = fewer bonus points
  - Narrower gap = harder = more bonus points

---

## Configuration Parameters Explained

### Main Configuration

#### TARGET_DISTANCE_M
```cpp
const float TARGET_DISTANCE_M = 8.50f;
```
- Set this to your target distance in meters
- Must be between 7.00 and 10.00
- Use 0.01m increments (e.g., 7.53, 8.25, 9.99)

#### TARGET_TIME_S
```cpp
const float TARGET_TIME_S = 15.0f;
```
- Set this to your target time in seconds
- Must be between 10.0 and 20.0
- Use 0.5s increments (e.g., 10.0, 12.5, 15.0, 18.5)

#### BONUS_CURVE_MODE
```cpp
const bool BONUS_CURVE_MODE = false;  // or true
```
- `false` = Straight line only (fastest, most accurate)
- `true` = Navigate bonus curve (attempt bonus points)

---

## Bonus Curve Configuration

### Understanding the Bonus Curve

The vehicle will navigate in this pattern:
```
Start (0,0) → Curve Out → Can 2 (closer) → Between Cans → Can 1 (1m out) → Curve Back → End (target distance, 0)
```

### BONUS_CAN2_OFFSET_MM
```cpp
const float BONUS_CAN2_OFFSET_MM = 600.0f;
```
- Distance from the halfway point to Can 2 (the can YOU place)
- **Recommended ranges based on gap width:**
  - **Wide gap (easy):** 700-900mm → Easier to navigate, fewer points
  - **Medium gap:** 500-700mm → Moderate difficulty
  - **Narrow gap (hard):** 400-500mm → Difficult, maximum points
  
**How to set this:**
1. Measure the gap between Can 1 (1000mm) and Can 2
2. If Can 2 is at 600mm, gap = 400mm
3. Set `BONUS_CAN2_OFFSET_MM = 600.0f`

### BONUS_CURVE_TIGHTNESS
```cpp
const float BONUS_CURVE_TIGHTNESS = 0.8f;
```
- Controls how aggressively the vehicle curves
- **Recommended values:**
  - `0.5` = Gentle, wide curves (use for narrow gaps)
  - `0.7` = Moderate curves (balanced)
  - `0.9` = Tight, aggressive curves (use for wide gaps)
  - `1.0` = Maximum tightness

**Tuning tip:** If vehicle overshoots cans, reduce this value. If it doesn't reach cans, increase it.

---

## Vehicle Calibration

### TRIM_BIAS
```cpp
const float TRIM_BIAS = 0.03f;
```
- Corrects for vehicle pulling left or right
- **If vehicle curves LEFT:** Increase value (try 0.04, 0.05)
- **If vehicle curves RIGHT:** Decrease value (try 0.02, 0.01, 0.00, -0.01)
- Adjust in steps of ±0.01
- Typical range: -0.05 to +0.05

### WHEEL_DIAMETER_MM
```cpp
const float WHEEL_DIAMETER_MM = 53.0f;
```
- Measure your wheel diameter in millimeters
- **How to measure:**
  1. Mark a point on the wheel
  2. Roll wheel exactly one rotation
  3. Measure distance traveled
  4. Distance = π × diameter, so diameter = distance / π

### WHEELBASE_MM
```cpp
const float WHEELBASE_MM = 120.0f;
```
- Distance between left and right wheels (center to center)
- Measure in millimeters
- Critical for accurate turning calculations

---

## Advanced Tuning

### Speed Calibration

#### SPEED_CALIBRATION
```cpp
const float SPEED_CALIBRATION = 2.0f;
```
- Adjusts overall speed to match target time
- **If vehicle finishes too early:** Decrease (try 1.8, 1.6)
- **If vehicle finishes too late:** Increase (try 2.2, 2.4)
- Fine-tune in steps of 0.1

#### MIN_SPEED and MAX_SPEED
```cpp
const float MIN_SPEED = 0.10f;
const float MAX_SPEED = 0.75f;
```
- `MIN_SPEED`: Starting/ending speed (lower = smoother start/stop)
- `MAX_SPEED`: Maximum cruise speed (higher = faster, but less control)
- Keep MIN_SPEED low (0.08-0.12) for imperceptible starts
- Adjust MAX_SPEED if vehicle is too fast/slow (0.60-0.85)

### Control Tuning

#### CORRECTION_GAIN
```cpp
const float CORRECTION_GAIN = 0.035f;
```
- Encoder-based correction strength
- **If vehicle oscillates side-to-side:** Decrease (try 0.025)
- **If vehicle doesn't correct drift:** Increase (try 0.045)

#### PID Gains
```cpp
const float PID_KP = 0.020f;  // Proportional
const float PID_KI = 0.0002f; // Integral
const float PID_KD = 0.015f;  // Derivative
```
- **PID_KP:** Main correction strength
  - Too high = oscillation
  - Too low = slow correction
- **PID_KI:** Eliminates steady-state error
  - Keep very low (0.0001-0.0005)
- **PID_KD:** Dampens oscillation
  - Increase if vehicle oscillates
  - Decrease if response is too sluggish

---

## Testing Procedure

### Initial Calibration (Straight Line)

1. **Set to straight mode:**
   ```cpp
   const bool BONUS_CURVE_MODE = false;
   const float TARGET_DISTANCE_M = 8.00f;
   const float TARGET_TIME_S = 15.0f;
   ```

2. **Upload and test:**
   - Press GO button
   - Observe if vehicle goes straight
   - Measure final distance and time

3. **Adjust TRIM_BIAS if needed:**
   - Vehicle curves left → increase TRIM_BIAS
   - Vehicle curves right → decrease TRIM_BIAS

4. **Adjust SPEED_CALIBRATION:**
   - Finishes early → decrease
   - Finishes late → increase

5. **Repeat until accurate within ±1cm and ±0.1s**

### Bonus Curve Testing

1. **Start with conservative settings:**
   ```cpp
   const bool BONUS_CURVE_MODE = true;
   const float BONUS_CAN2_OFFSET_MM = 700.0f;  // Wide gap
   const float BONUS_CURVE_TIGHTNESS = 0.6f;   // Gentle
   ```

2. **Test and observe:**
   - Does vehicle reach both cans?
   - Does it return to center at the end?
   - Does it finish at target distance/time?

3. **Adjust curve parameters:**
   - If misses cans: increase BONUS_CURVE_TIGHTNESS
   - If overshoots cans: decrease BONUS_CURVE_TIGHTNESS
   - If doesn't return to center: check waypoint generation

4. **Gradually narrow the gap:**
   - Once reliable, decrease BONUS_CAN2_OFFSET_MM
   - Test at 650mm, 600mm, 550mm, etc.
   - Find the narrowest gap you can reliably navigate

---

## LED Indicators

The RGB LED provides status feedback:

- **Purple (startup):** Bonus curve mode enabled
- **Blue (startup):** Straight line mode enabled
- **Magenta (waiting):** Ready, waiting for GO button
- **Cyan (running):** Vehicle is running
- **Green (finished):** Run complete

---

## Troubleshooting

### Vehicle doesn't go straight
- **Symptom:** Curves left or right
- **Solution:** Adjust TRIM_BIAS in steps of 0.01

### Finishes too early or late
- **Symptom:** Time is off by >1 second
- **Solution:** Adjust SPEED_CALIBRATION

### Finishes too short or long
- **Symptom:** Distance is off by >5cm
- **Solution:** 
  1. Check WHEEL_DIAMETER_MM measurement
  2. Adjust overshoot compensation (in code)

### Vehicle oscillates side-to-side
- **Symptom:** Weaving motion
- **Solution:** 
  1. Decrease CORRECTION_GAIN
  2. Decrease PID_KP
  3. Increase PID_KD

### Misses bonus cans
- **Symptom:** Doesn't navigate close to cans
- **Solution:**
  1. Increase BONUS_CURVE_TIGHTNESS
  2. Verify BONUS_CAN2_OFFSET_MM matches your setup
  3. Check WHEELBASE_MM measurement

### Doesn't return to center after curve
- **Symptom:** Ends off-center
- **Solution:**
  1. Decrease BONUS_CURVE_TIGHTNESS
  2. Increase lateral correction gain (in code)

---

## Competition Strategy

### Distance Selection
- **Easy targets:** 7.00m, 8.00m, 9.00m, 10.00m (round numbers)
- **Medium targets:** 7.50m, 8.50m, 9.50m (half meters)
- **Hard targets:** 7.23m, 8.67m, 9.91m (arbitrary)

**Recommendation:** Practice with 2-3 specific distances thoroughly rather than trying to be ready for all possibilities.

### Time Selection
- **Slower times (15-20s):** More accurate, easier control
- **Faster times (10-12s):** Higher risk, less precision

**Recommendation:** Start with 15-18 second times for reliability.

### Bonus Curve Strategy

**Conservative approach (recommended for beginners):**
- Wide gap (700-900mm)
- BONUS_CURVE_TIGHTNESS = 0.6-0.7
- Focus on reliability over maximum points

**Aggressive approach (for experienced teams):**
- Narrow gap (400-600mm)
- BONUS_CURVE_TIGHTNESS = 0.8-0.9
- Practice extensively before competition

**Key insight:** A successful straight run is better than a failed bonus run. Only attempt bonus if you're confident.

---

## Pre-Competition Checklist

### Hardware
- [ ] Batteries fully charged
- [ ] Wheels secure and aligned
- [ ] Encoders properly mounted
- [ ] Magnets aligned with encoders
- [ ] Vehicle moves freely (no friction issues)

### Software
- [ ] TARGET_DISTANCE_M set correctly
- [ ] TARGET_TIME_S set correctly
- [ ] BONUS_CURVE_MODE set correctly
- [ ] TRIM_BIAS calibrated
- [ ] WHEEL_DIAMETER_MM measured
- [ ] Code uploaded successfully

### Testing
- [ ] Straight line run within ±1cm
- [ ] Time accuracy within ±0.1s
- [ ] Bonus curve tested (if applicable)
- [ ] Multiple successful runs completed
- [ ] LED indicators working

---

## Example Configurations

### Example 1: Conservative Straight Run
```cpp
const bool BONUS_CURVE_MODE = false;
const float TARGET_DISTANCE_M = 8.00f;
const float TARGET_TIME_S = 15.0f;
const float TRIM_BIAS = 0.03f;
```
**Use case:** First run, building confidence, maximum accuracy needed

### Example 2: Fast Straight Run
```cpp
const bool BONUS_CURVE_MODE = false;
const float TARGET_DISTANCE_M = 7.50f;
const float TARGET_TIME_S = 11.0f;
const float TRIM_BIAS = 0.03f;
const float MAX_SPEED = 0.80f;  // Increase max speed
```
**Use case:** Short distance, fast time, need higher speed

### Example 3: Easy Bonus Curve
```cpp
const bool BONUS_CURVE_MODE = true;
const float TARGET_DISTANCE_M = 8.00f;
const float TARGET_TIME_S = 16.0f;
const float BONUS_CAN2_OFFSET_MM = 750.0f;
const float BONUS_CURVE_TIGHTNESS = 0.6f;
```
**Use case:** First bonus attempt, wide gap, gentle curves

### Example 4: Aggressive Bonus Curve
```cpp
const bool BONUS_CURVE_MODE = true;
const float TARGET_DISTANCE_M = 9.00f;
const float TARGET_TIME_S = 17.5f;
const float BONUS_CAN2_OFFSET_MM = 500.0f;
const float BONUS_CURVE_TIGHTNESS = 0.85f;
```
**Use case:** Experienced team, maximum points, narrow gap

---

## Support and Further Help

### Understanding the Code Structure

1. **Setup Phase:**
   - Initializes hardware
   - Generates waypoints (straight or curve)
   - Calculates speed profile

2. **Main Loop:**
   - Updates encoders and odometry
   - Calculates corrections (encoder, lateral, heading, PID)
   - Applies motor commands
   - Checks stop conditions

3. **Key Functions:**
   - `getTrapezoidalSpeed()`: Smooth acceleration/deceleration
   - `getTargetLateralPosition()`: Path following for curves
   - `generateBonusCurveWaypoints()`: Creates curve path

### Modifying Waypoints

If you want to customize the curve path, edit `generateBonusCurveWaypoints()`:
- Each waypoint has X (forward) and Y (lateral) coordinates
- Waypoints are interpolated smoothly
- More waypoints = smoother but more complex path

---

## Good Luck!

Remember:
- **Practice makes perfect** - Test extensively before competition
- **Start simple** - Master straight runs before attempting curves
- **Document your settings** - Write down what works
- **Stay calm** - The vehicle is precise, trust your calibration

**Science Olympiad is about learning and problem-solving. Have fun!**
