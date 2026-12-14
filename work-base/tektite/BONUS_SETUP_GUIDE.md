# Bonus Challenge Setup Guide

## Track Configuration

### Fixed Can (Supervisor's Can)
- **Position:** -1.0 meters (1 meter LEFT of center)
- **Cannot be moved**

### Your Can
- **Position:** You decide (must be 1.0m from supervisor's can)
- **Gap width:** Distance between the two cans

---

## Visual Layout

```
                    Center Line
                         │
                         │
        -1.0m ───────────●───────── Supervisor's Can (FIXED)
                         │
                         │ 1.0m gap requirement
                         │
        Your Can ────────●───────── You place here
                         │
                         │
═════════════════════════╪═══════════════════════════
Start                    │                        End
                    Halfway Point
```

---

## Gap Width Strategies

### Wide Gap (Easy) - 0.7 to 1.0 meters

**Your can position:** 0.0m to -0.3m (at or near center)

**Example 1: Maximum Gap (1.0m)**
```
Supervisor's can: -1.0m (fixed)
Your can:          0.0m (at center)
Gap width:         1.0m
Target offset:    (-1.0 + 0.0) / 2 = -0.5m

Configuration:
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.5;
```

**Example 2: Wide Gap (0.7m)**
```
Supervisor's can: -1.0m (fixed)
Your can:         -0.3m (slightly left of center)
Gap width:         0.7m
Target offset:    (-1.0 + -0.3) / 2 = -0.65m

Configuration:
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.65;
```

---

### Medium Gap (Moderate) - 0.5 to 0.7 meters

**Your can position:** -0.3m to -0.5m

**Example 3: Medium Gap (0.5m)**
```
Supervisor's can: -1.0m (fixed)
Your can:         -0.5m
Gap width:         0.5m
Target offset:    (-1.0 + -0.5) / 2 = -0.75m

Configuration:
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.75;
```

---

### Narrow Gap (Hard) - 0.3 to 0.5 meters

**Your can position:** -0.5m to -0.7m

**Example 4: Narrow Gap (0.3m)**
```
Supervisor's can: -1.0m (fixed)
Your can:         -0.7m
Gap width:         0.3m
Target offset:    (-1.0 + -0.7) / 2 = -0.85m

Configuration:
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.85;
```

---

## Quick Calculation Formula

```
Target Offset = (Supervisor's Can + Your Can) / 2
Target Offset = (-1.0 + Your Can Position) / 2
```

### Quick Reference Table

| Your Can Position | Gap Width | Target Offset | Difficulty |
|-------------------|-----------|---------------|------------|
| 0.0m (center) | 1.0m | -0.5m | Very Easy |
| -0.2m | 0.8m | -0.6m | Easy |
| -0.3m | 0.7m | -0.65m | Easy-Medium |
| -0.4m | 0.6m | -0.7m | Medium |
| -0.5m | 0.5m | -0.75m | Medium-Hard |
| -0.6m | 0.4m | -0.8m | Hard |
| -0.7m | 0.3m | -0.85m | Very Hard |
| -0.8m | 0.2m | -0.9m | Extreme |

---

## Competition Day Workflow

### Step 1: Observe Track
- Confirm supervisor's can is at -1.0m (should be standard)
- Measure to verify if needed

### Step 2: Decide Your Strategy

**Conservative (Recommended for first attempt):**
- Place your can at -0.3m
- Gap = 0.7m (comfortable)
- Target offset = -0.65m

**Aggressive (For maximum points):**
- Place your can at -0.6m
- Gap = 0.4m (tight!)
- Target offset = -0.8m

### Step 3: Calculate and Configure

```cpp
// Example: Your can at -0.4m
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.7;  // (-1.0 + -0.4) / 2
```

### Step 4: Upload and Test

1. Upload code
2. Wait for gyro calibration (blue LED)
3. LED turns purple (bonus mode)
4. Single click GO to start
5. Vehicle should drive straight but offset -0.7m to the left
6. Should pass between cans at halfway point

---

## Important Notes

### Vehicle Width
- Measure your vehicle width
- Ensure gap is wider than vehicle + safety margin
- Typical vehicle: 10-15cm wide
- Minimum safe gap: 25-30cm (0.25-0.30m)

### Coordinate System
```
        Left (-)
            ↑
            │
    ────────┼──────── Forward
            │
            ↓
        Right (+)
```
- Negative values = LEFT of center
- Positive values = RIGHT of center
- Supervisor's can at -1.0m = 1 meter LEFT

### Testing Progression

**Phase 1: Test straight line first**
```cpp
const bool BONUS_MODE = false;
const float TARGET_LATERAL_OFFSET_M = 0.0;
```
Ensure vehicle goes straight and hits distance/time accurately.

**Phase 2: Test small lateral offset**
```cpp
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.2;  // Just 20cm left
```
Verify lateral control works.

**Phase 3: Test with wide gap**
```cpp
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.5;  // Your can at center
```
Set up cans, verify vehicle passes between them.

**Phase 4: Gradually narrow gap**
Once reliable, move your can closer to supervisor's can.

---

## Troubleshooting

### Vehicle doesn't reach target offset
**Symptom:** Stays too close to center, doesn't go left enough

**Solutions:**
1. Increase lateral PID gains:
   ```cpp
   float Kp_lateral = 1.0;   // Increase from 0.8
   float Ki_lateral = 0.03;  // Increase from 0.02
   ```
2. Verify odometry is tracking lateral position correctly
3. Check Serial output: "Y:" should show lateral position

### Vehicle overshoots offset
**Symptom:** Goes too far left, past target

**Solutions:**
1. Decrease lateral PID gains:
   ```cpp
   float Kp_lateral = 0.6;   // Decrease from 0.8
   float Kd_lateral = 0.08;  // Increase damping
   ```

### Vehicle oscillates left-right
**Symptom:** Weaves back and forth

**Solutions:**
1. Decrease Kp_lateral
2. Increase Kd_lateral (damping)
3. Check that heading control isn't fighting lateral control

### Hits supervisor's can (left can)
**Symptom:** Vehicle too far left

**Possible causes:**
1. TARGET_LATERAL_OFFSET_M set too negative
2. Recalculate: Should be (-1.0 + YourCanPos) / 2
3. Vehicle width not accounted for

### Hits your can (right can)
**Symptom:** Vehicle not far enough left

**Possible causes:**
1. TARGET_LATERAL_OFFSET_M not negative enough
2. Lateral control not strong enough
3. Check Kp_lateral gain

---

## Example Competition Scenario

**Given:**
- Track distance: 9.0 meters
- Target time: 16.0 seconds
- Supervisor's can: -1.0m (fixed)
- You decide: Place can at -0.4m (0.6m gap)

**Calculate:**
```
Target offset = (-1.0 + -0.4) / 2 = -0.7m
```

**Configuration:**
```cpp
const float TARGET_DISTANCE_M = 9.0;
const float TOTAL_RUN_WINDOW_S = 16.0;
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.7;
```

**Expected behavior:**
1. Vehicle waits calculated time
2. Drives forward at 0.5 power
3. Simultaneously steers to maintain -0.7m lateral position
4. At 4.5m (halfway), passes between cans
5. Continues to 9.0m while maintaining -0.7m offset
6. Stops at target distance

---

## Safety Tips

1. **Start with wide gap** - Don't go for maximum points on first attempt
2. **Test without cans first** - Verify lateral offset is correct
3. **Measure carefully** - Use tape measure to place your can accurately
4. **Account for vehicle width** - Ensure gap is wide enough
5. **Have backup plan** - Be ready to switch to straight mode if bonus fails

---

## Quick Reference: Common Configurations

### Conservative (High Success Rate)
```cpp
// Your can at -0.3m, gap = 0.7m
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.65;
```

### Balanced (Good Points, Moderate Risk)
```cpp
// Your can at -0.5m, gap = 0.5m
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.75;
```

### Aggressive (Maximum Points, High Risk)
```cpp
// Your can at -0.7m, gap = 0.3m
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_M = -0.85;
```

---

**Remember: A successful straight run is better than a failed bonus run!**

**Good luck! 🎯**
