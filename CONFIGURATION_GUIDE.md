# Science Olympiad Electric Vehicle - Configuration Guide
## Tektite Standard Kit Control System

---

## Quick Start

### 1. Set Your Target Parameters

```cpp
const float TARGET_DISTANCE_MM = 8000.0f;  // 7000 to 10000 mm
const uint32_t TARGET_TIME_MS = 15000;     // 10000 to 20000 ms
```

### 2. Choose Run Mode

**For straight-line runs (centered):**
```cpp
const bool BONUS_MODE = false;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;
```

**For bonus runs (pass between cans):**
```cpp
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = -200.0f;  // Calculate based on can positions
```

---

## Science Olympiad Rules Summary

### Distance Requirements
- **Range:** 7.00 m to 10.00 m
- **Increments:** 0.01 m (10 mm precision)
- **Examples:** 7.00m (7000mm), 8.25m (8250mm), 10.00m (10000mm)

### Time Requirements
- **Range:** 10.0 s to 20.0 s
- **Increments:** 0.5 s (500 ms)
- **Examples:** 10.0s (10000ms), 15.5s (15500ms), 20.0s (20000ms)

### Bonus Challenge
- **Track:** Straight line from Start to Target
- **Bonus Line:** Vertical line at exact halfway point
- **Two Cans:** Both on Bonus Line, 1.0m apart
  - Supervisor's can: Placed by event supervisor
  - Your can: You choose where to place (1.0m from supervisor's)
- **Challenge:** Drive straight, pass between the cans at halfway point
- **Scoring:** Narrower gap = more bonus points

---

## Understanding the Track Layout

```
                    BONUS LINE
                    (at halfway)
                         │
    Supervisor's Can ────●──── 1.0m
                         │    apart
    Your Can ────────────●
                         │
                         │
Start ═══════════════════╪═══════════════════ Target
Point                    │                    Point
(0,0)              Halfway Point      (7000-10000mm, 0)
                         │
                  Imaginary Center Line
```

**Key Points:**
- Vehicle drives straight from Start to Target
- At halfway point, two cans are on a vertical line
- Vehicle must pass between the cans
- You control gap width by choosing where to place your can

---

## Configuration Parameters Explained

### Main Configuration

#### TARGET_DISTANCE_MM
```cpp
const float TARGET_DISTANCE_MM = 8000.0f;
```
- Set this to your target distance in **millimeters**
- Must be between 7000 and 10000 (7.0m to 10.0m)
- Use 10mm increments for 0.01m precision
- **Examples:** 7000 (7.0m), 8250 (8.25m), 10000 (10.0m)

#### TARGET_TIME_MS
```cpp
const uint32_t TARGET_TIME_MS = 15000;
```
- Set this to your target time in **milliseconds**
- Must be between 10000 and 20000 (10.0s to 20.0s)
- Use 500ms increments for 0.5s precision
- **Examples:** 10000 (10.0s), 15500 (15.5s), 20000 (20.0s)

#### BONUS_MODE
```cpp
const bool BONUS_MODE = false;  // or true
```
- `false` = Drive centered on imaginary center line
- `true` = Drive to specific lateral offset (for passing between cans)

#### TARGET_LATERAL_OFFSET_MM
```cpp
const float TARGET_LATERAL_OFFSET_MM = 0.0f;
```
- Lateral position to aim for (only used if BONUS_MODE = true)
- **Positive (+):** Right of center
- **Negative (-):** Left of center
- **Zero (0):** Centered
- **How to calculate:** Midpoint between the two cans

**Example calculations:**
```
Cans at +500mm and -500mm:  Offset = 0mm (centered)
Cans at +400mm and -600mm:  Offset = -100mm
Cans at -200mm and -1200mm: Offset = -700mm
```

---

## Vehicle Calibration

### TRIM_BIAS
```cpp
const float TRIM_BIAS = 0.03f;
```
- Corrects for vehicle pulling left or right
- **If vehicle curves LEFT:** Increase value (try 0.04, 0.05)
- **If vehicle curves RIGHT:** Decrease value (try 0.02, 0.01, 0.00)
- Adjust in steps of ±0.01
- Typical range: -0.05 to +0.05

**Calibration procedure:**
1. Set BONUS_MODE = false, TARGET_LATERAL_OFFSET_MM = 0.0f
2. Run straight line test
3. Measure lateral drift at end
4. Adjust TRIM_BIAS
5. Repeat until drift < 2cm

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
- Critical for accurate distance measurement

### WHEELBASE_MM
```cpp
const float WHEELBASE_MM = 120.0f;
```
- Distance between left and right wheels (center to center)
- Measure in millimeters
- Critical for accurate turning and lateral calculations
- Affects odometry accuracy

---

## Control Tuning

### CORRECTION_GAIN
```cpp
const float CORRECTION_GAIN = 0.035f;
```
- Encoder-based correction strength
- Balances left and right wheel rotations
- **If vehicle oscillates:** Decrease (try 0.025)
- **If vehicle doesn't correct drift:** Increase (try 0.045)
- Typical range: 0.02 to 0.05

### PID Gains
```cpp
const float PID_KP = 0.020f;  // Proportional
const float PID_KI = 0.0002f; // Integral
const float PID_KD = 0.015f;  // Derivative
```

**PID_KP (Proportional):**
- Main correction strength
- Higher = stronger, faster correction (may oscillate)
- Lower = gentler, slower correction
- Typical range: 0.015 to 0.030

**PID_KI (Integral):**
- Eliminates steady-state error
- Keep very low to prevent windup
- Typical range: 0.0001 to 0.0005

**PID_KD (Derivative):**
- Dampens oscillation
- Higher = smoother, less oscillation
- Lower = more responsive but may oscillate
- Typical range: 0.010 to 0.025

### Lateral Tracking (for Bonus Mode)

#### LATERAL_CORRECTION_GAIN
```cpp
const float LATERAL_CORRECTION_GAIN = 0.020f;
```
- How aggressively vehicle steers toward target lateral offset
- **If doesn't reach offset:** Increase (try 0.025, 0.030)
- **If oscillates side-to-side:** Decrease (try 0.015, 0.010)
- Only active when BONUS_MODE = true

#### MAX_LATERAL_CORRECTION
```cpp
const float MAX_LATERAL_CORRECTION = 0.20f;
```
- Maximum lateral correction allowed
- Prevents excessive steering
- **If overshoots offset:** Decrease (try 0.15)
- **If can't reach offset fast enough:** Increase (try 0.25)

---

## Speed Calibration

### SPEED_CALIBRATION
```cpp
const float SPEED_CALIBRATION = 2.0f;
```
- Adjusts overall speed to match target time
- **If vehicle finishes too EARLY:** Decrease (try 1.8, 1.6)
- **If vehicle finishes too LATE:** Increase (try 2.2, 2.4)
- Fine-tune in steps of 0.1
- Typical range: 1.5 to 2.5

**Calibration procedure:**
1. Run with default value (2.0)
2. Measure actual time
3. Calculate adjustment: new = old × (target / actual)
4. Example: Finishes in 14.0s, want 15.0s → 2.0 × (15/14) = 2.14
5. Test and fine-tune

### MIN_SPEED and MAX_SPEED
```cpp
const float MIN_SPEED = 0.10f;
const float MAX_SPEED = 0.75f;
```

**MIN_SPEED:**
- Starting and ending speed
- Lower = smoother start/stop (less noticeable)
- Higher = faster start/stop (may be jerky)
- Typical range: 0.08 to 0.15

**MAX_SPEED:**
- Maximum cruise speed
- Higher = faster runs (less control)
- Lower = slower runs (more control)
- Typical range: 0.60 to 0.85

---

## Testing Procedure

### Phase 1: Initial Straight Line Calibration

**Goal:** Get vehicle to drive straight and hit target distance/time

1. **Set conservative parameters:**
   ```cpp
   const float TARGET_DISTANCE_MM = 8000.0f;
   const uint32_t TARGET_TIME_MS = 15000;
   const bool BONUS_MODE = false;
   const float TARGET_LATERAL_OFFSET_MM = 0.0f;
   ```

2. **Upload and test:**
   - Press GO button
   - Observe if vehicle goes straight
   - Measure final distance and time
   - Measure lateral drift

3. **Adjust TRIM_BIAS:**
   - If curves left → increase TRIM_BIAS
   - If curves right → decrease TRIM_BIAS
   - Repeat until lateral drift < 2cm

4. **Adjust SPEED_CALIBRATION:**
   - If finishes early → decrease
   - If finishes late → increase
   - Repeat until time accuracy < 0.2s

5. **Verify accuracy:**
   - Distance: ±1cm
   - Time: ±0.1s
   - Lateral drift: <2cm
   - Success rate: 90%+

**Don't proceed until straight lines are reliable!**

---

### Phase 2: Lateral Offset Testing

**Goal:** Verify vehicle can hit specific lateral offsets

1. **Test small offset:**
   ```cpp
   const bool BONUS_MODE = true;
   const float TARGET_LATERAL_OFFSET_MM = 100.0f;  // 10cm right
   ```

2. **Run and measure:**
   - Does vehicle end 10cm to the right?
   - Is offset consistent throughout run?
   - Does distance/time accuracy remain good?

3. **Test both directions:**
   - Try +100mm, +200mm, +300mm (right)
   - Try -100mm, -200mm, -300mm (left)
   - Verify symmetry

4. **Tune if needed:**
   - If doesn't reach offset: increase LATERAL_CORRECTION_GAIN
   - If oscillates: decrease LATERAL_CORRECTION_GAIN

5. **Find maximum reliable offset:**
   - Test progressively larger offsets
   - Note where performance degrades
   - Typical reliable range: ±400mm

---

### Phase 3: Simulated Bonus Challenge

**Goal:** Practice passing between cans

1. **Set up practice cans:**
   - Place two cans 1.0m apart at halfway point
   - Example: 8.0m track → cans at 4.0m forward
   - Start with wide gap (cans at ±500mm)

2. **Calculate midpoint:**
   - Can 1 at +500mm, Can 2 at -500mm
   - Midpoint = (500 + -500) / 2 = 0mm

3. **Configure code:**
   ```cpp
   const bool BONUS_MODE = true;
   const float TARGET_LATERAL_OFFSET_MM = 0.0f;
   ```

4. **Test:**
   - Does vehicle pass between cans?
   - Does it hit target distance/time?
   - Measure clearance on each side

5. **Gradually narrow gap:**
   - Move cans closer: ±400mm, ±300mm, ±250mm
   - Find narrowest reliable gap
   - Document successful settings

---

## Troubleshooting

### Vehicle doesn't go straight
**Symptom:** Curves left or right consistently  
**Solution:** Adjust TRIM_BIAS in steps of 0.01

### Finishes too early or late
**Symptom:** Time is off by >0.5 seconds  
**Solution:** Adjust SPEED_CALIBRATION

### Distance is wrong
**Symptom:** Stops short or overshoots  
**Solutions:**
1. Verify WHEEL_DIAMETER_MM measurement
2. Check encoder magnet alignment
3. Adjust overshoot compensation (in code, line ~130)

### Vehicle oscillates side-to-side
**Symptom:** Weaving motion  
**Solutions:**
1. Decrease CORRECTION_GAIN
2. Decrease PID_KP
3. Increase PID_KD

### Doesn't reach lateral offset (bonus mode)
**Symptom:** Aims for offset but doesn't get there  
**Solutions:**
1. Increase LATERAL_CORRECTION_GAIN
2. Verify WHEELBASE_MM measurement
3. Check TRIM_BIAS isn't fighting lateral correction

### Oscillates in bonus mode
**Symptom:** Weaves left-right when aiming for offset  
**Solutions:**
1. Decrease LATERAL_CORRECTION_GAIN
2. Decrease CORRECTION_GAIN
3. Increase PID_KD

### Hits cans in bonus mode
**Symptom:** Collides with one or both cans  
**Solutions:**
1. Recalculate TARGET_LATERAL_OFFSET_MM
2. Widen gap between cans
3. Verify vehicle width < gap width
4. Check TRIM_BIAS calibration

---

## Competition Strategy

### Distance Selection
- **Easy:** 7.00m, 8.00m, 9.00m, 10.00m (round numbers)
- **Medium:** 7.50m, 8.50m, 9.50m (half meters)
- **Hard:** 7.23m, 8.67m, 9.91m (arbitrary)

**Recommendation:** Practice 2-3 specific distances thoroughly

### Time Selection
- **Slower (15-20s):** More accurate, easier control
- **Faster (10-12s):** Higher risk, less precision

**Recommendation:** Start with 15-18 second times

### Bonus Challenge Strategy

**Conservative (Recommended for beginners):**
- Wide gap (800-1000mm between cans)
- Easy to pass through
- Fewer bonus points
- High reliability

**Aggressive (Experienced teams):**
- Narrow gap (400-600mm between cans)
- Requires precision
- More bonus points
- Higher risk

**Key insight:** Successful straight run > failed bonus run

---

## Pre-Competition Checklist

### Hardware
- [ ] Batteries fully charged
- [ ] Wheels secure and aligned
- [ ] Encoders properly mounted
- [ ] Magnets aligned with encoders
- [ ] Vehicle moves freely
- [ ] Measure vehicle width (for bonus clearance)

### Software
- [ ] TARGET_DISTANCE_MM set correctly (in mm!)
- [ ] TARGET_TIME_MS set correctly (in ms!)
- [ ] BONUS_MODE set correctly
- [ ] TARGET_LATERAL_OFFSET_MM calculated (if bonus)
- [ ] TRIM_BIAS calibrated
- [ ] WHEEL_DIAMETER_MM measured
- [ ] WHEELBASE_MM measured
- [ ] Code uploaded successfully

### Testing
- [ ] Straight line within ±1cm distance
- [ ] Time accuracy within ±0.1s
- [ ] Lateral drift < 2cm
- [ ] Lateral offset tested (if attempting bonus)
- [ ] Multiple successful runs completed
- [ ] LED indicators working

---

## Example Configurations

### Example 1: Conservative Straight Run
```cpp
const float TARGET_DISTANCE_MM = 8000.0f;
const uint32_t TARGET_TIME_MS = 15000;
const bool BONUS_MODE = false;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;
const float TRIM_BIAS = 0.03f;
```
**Use case:** First run, maximum accuracy, building confidence

---

### Example 2: Fast Straight Run
```cpp
const float TARGET_DISTANCE_MM = 7500.0f;
const uint32_t TARGET_TIME_MS = 11000;
const bool BONUS_MODE = false;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;
const float TRIM_BIAS = 0.03f;
const float MAX_SPEED = 0.80f;  // Increase max speed
```
**Use case:** Short distance, fast time

---

### Example 3: Easy Bonus Challenge
```cpp
const float TARGET_DISTANCE_MM = 8000.0f;
const uint32_t TARGET_TIME_MS = 16000;
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;  // Cans at ±500mm
const float TRIM_BIAS = 0.03f;
```
**Use case:** First bonus attempt, cans centered, wide gap

---

### Example 4: Aggressive Bonus Challenge
```cpp
const float TARGET_DISTANCE_MM = 9000.0f;
const uint32_t TARGET_TIME_MS = 17500;
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = -200.0f;  // Cans at +300/-700
const float TRIM_BIAS = 0.03f;
```
**Use case:** Experienced team, narrow gap, maximum points

---

## Advanced Tips

### Tip 1: Document Everything
- Keep detailed notes of all test runs
- Record settings that work
- Note environmental conditions (surface, temperature)
- Use the CALIBRATION_WORKSHEET.md

### Tip 2: Practice on Competition Surface
- Different surfaces affect friction and speed
- Test on similar surface before competition
- Adjust SPEED_CALIBRATION for surface differences

### Tip 3: Battery Management
- Fresh batteries = faster runs
- Partially discharged = slower runs
- Test with battery at expected competition charge level
- Bring spare fully-charged batteries

### Tip 4: Have Backup Configurations
Prepare and test multiple configurations:
1. **Safe straight run** - highest reliability
2. **Conservative bonus** - wide gap
3. **Aggressive bonus** - narrow gap

Upload appropriate one based on competition situation

### Tip 5: Start Conservative at Competition
- First run: Straight line, medium distance/time
- Build confidence before attempting bonus
- Observe other teams' strategies
- Adjust based on performance

---

## Units Conversion Reference

### Distance
| Meters | Millimeters | Code Value |
|--------|-------------|------------|
| 7.00 m | 7000 mm | `7000.0f` |
| 7.50 m | 7500 mm | `7500.0f` |
| 8.00 m | 8000 mm | `8000.0f` |
| 8.25 m | 8250 mm | `8250.0f` |
| 9.00 m | 9000 mm | `9000.0f` |
| 10.00 m | 10000 mm | `10000.0f` |

### Time
| Seconds | Milliseconds | Code Value |
|---------|--------------|------------|
| 10.0 s | 10000 ms | `10000` |
| 12.5 s | 12500 ms | `12500` |
| 15.0 s | 15000 ms | `15000` |
| 17.5 s | 17500 ms | `17500` |
| 20.0 s | 20000 ms | `20000` |

---

## Summary

**Key Parameters to Remember:**
1. **TARGET_DISTANCE_MM** - Set every run (in mm)
2. **TARGET_TIME_MS** - Set every run (in ms)
3. **BONUS_MODE** - true/false for bonus challenge
4. **TARGET_LATERAL_OFFSET_MM** - Midpoint between cans
5. **TRIM_BIAS** - Calibrate once for straight line
6. **SPEED_CALIBRATION** - Calibrate once for timing

**Success Formula:**
1. Master straight lines (90%+ success)
2. Test lateral offsets (±100mm to ±400mm)
3. Practice with simulated cans
4. Start conservative at competition
5. Document everything
6. Stay calm and methodical

---

**Good luck at competition! 🏆**
