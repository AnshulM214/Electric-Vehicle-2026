# Science Olympiad EV - Calibration Worksheet

Print this worksheet and use it to record your calibration data during testing.

---

## Vehicle Measurements

| Measurement | Value | Units | Notes |
|------------|-------|-------|-------|
| Wheel Diameter | _______ | mm | Roll wheel 1 rotation, measure distance, divide by π |
| Wheelbase | _______ | mm | Center-to-center distance between left/right wheels |
| Vehicle Weight | _______ | g | With battery installed |
| Battery Voltage | _______ | V | Measure when fully charged |

---

## Straight Line Calibration

### Test Conditions
- **Surface:** _________________ (carpet, tile, wood, etc.)
- **Temperature:** _______ °C
- **Battery:** Fresh / Partially used (circle one)

### Test 1: Initial Baseline

**Settings:**
```
TARGET_DISTANCE_M = 8.00
TARGET_TIME_S = 15.0
TRIM_BIAS = 0.03
SPEED_CALIBRATION = 2.0
```

**Results:**
- Actual Distance: _______ m
- Actual Time: _______ s
- Drift: Left / Right / Straight (circle one)
- Drift Amount: _______ cm

**Adjustments Needed:**
- [ ] Increase TRIM_BIAS (curves left)
- [ ] Decrease TRIM_BIAS (curves right)
- [ ] Increase SPEED_CALIBRATION (too slow)
- [ ] Decrease SPEED_CALIBRATION (too fast)

---

### Test 2: After Trim Adjustment

**Settings:**
```
TARGET_DISTANCE_M = 8.00
TARGET_TIME_S = 15.0
TRIM_BIAS = _______
SPEED_CALIBRATION = 2.0
```

**Results:**
- Actual Distance: _______ m
- Actual Time: _______ s
- Drift: Left / Right / Straight (circle one)
- Drift Amount: _______ cm

**Notes:**
_________________________________________________________________

_________________________________________________________________

---

### Test 3: After Speed Adjustment

**Settings:**
```
TARGET_DISTANCE_M = 8.00
TARGET_TIME_S = 15.0
TRIM_BIAS = _______
SPEED_CALIBRATION = _______
```

**Results:**
- Actual Distance: _______ m
- Actual Time: _______ s
- Drift: Left / Right / Straight (circle one)
- Drift Amount: _______ cm

**Notes:**
_________________________________________________________________

_________________________________________________________________

---

### Test 4: Final Verification

**Settings:**
```
TARGET_DISTANCE_M = 8.00
TARGET_TIME_S = 15.0
TRIM_BIAS = _______
SPEED_CALIBRATION = _______
```

**Results:**
- Actual Distance: _______ m (Target: ±0.01m)
- Actual Time: _______ s (Target: ±0.1s)
- Drift: Left / Right / Straight (circle one)
- Drift Amount: _______ cm (Target: <2cm)

**Success?** Yes / No (circle one)

---

## Multiple Distance/Time Tests

### Test Set A: Short Distance, Medium Time

| Target Dist | Target Time | TRIM_BIAS | SPEED_CAL | Actual Dist | Actual Time | Pass? |
|------------|-------------|-----------|-----------|-------------|-------------|-------|
| 7.00 m | 15.0 s | _______ | _______ | _______ m | _______ s | ☐ |
| 7.50 m | 15.0 s | _______ | _______ | _______ m | _______ s | ☐ |

### Test Set B: Medium Distance, Various Times

| Target Dist | Target Time | TRIM_BIAS | SPEED_CAL | Actual Dist | Actual Time | Pass? |
|------------|-------------|-----------|-----------|-------------|-------------|-------|
| 8.00 m | 12.0 s | _______ | _______ | _______ m | _______ s | ☐ |
| 8.00 m | 15.0 s | _______ | _______ | _______ m | _______ s | ☐ |
| 8.00 m | 18.0 s | _______ | _______ | _______ m | _______ s | ☐ |

### Test Set C: Long Distance, Slow Time

| Target Dist | Target Time | TRIM_BIAS | SPEED_CAL | Actual Dist | Actual Time | Pass? |
|------------|-------------|-----------|-----------|-------------|-------------|-------|
| 9.00 m | 18.0 s | _______ | _______ | _______ m | _______ s | ☐ |
| 10.00 m | 20.0 s | _______ | _______ | _______ m | _______ s | ☐ |

---

## Bonus Curve Calibration

### Test Conditions
- **Can 1 Position:** 1000mm from centerline (fixed)
- **Can 2 Position:** _______ mm from centerline (you choose)
- **Gap Width:** _______ mm (Can 1 - Can 2)

### Test 1: Wide Gap (Easy)

**Settings:**
```
BONUS_CURVE_MODE = true
TARGET_DISTANCE_M = 8.00
TARGET_TIME_S = 16.0
BONUS_CAN2_OFFSET_MM = 800.0
BONUS_CURVE_TIGHTNESS = 0.6
TRIM_BIAS = _______
```

**Results:**
- Reached Can 2? Yes / No
- Reached Can 1? Yes / No
- Hit any cans? Yes / No
- Returned to center? Yes / No
- Final Distance: _______ m
- Final Time: _______ s

**Observations:**
_________________________________________________________________

_________________________________________________________________

---

### Test 2: Medium Gap

**Settings:**
```
BONUS_CURVE_MODE = true
TARGET_DISTANCE_M = 8.00
TARGET_TIME_S = 16.0
BONUS_CAN2_OFFSET_MM = 650.0
BONUS_CURVE_TIGHTNESS = 0.75
TRIM_BIAS = _______
```

**Results:**
- Reached Can 2? Yes / No
- Reached Can 1? Yes / No
- Hit any cans? Yes / No
- Returned to center? Yes / No
- Final Distance: _______ m
- Final Time: _______ s

**Observations:**
_________________________________________________________________

_________________________________________________________________

---

### Test 3: Narrow Gap (Hard)

**Settings:**
```
BONUS_CURVE_MODE = true
TARGET_DISTANCE_M = 8.00
TARGET_TIME_S = 16.0
BONUS_CAN2_OFFSET_MM = 500.0
BONUS_CURVE_TIGHTNESS = 0.85
TRIM_BIAS = _______
```

**Results:**
- Reached Can 2? Yes / No
- Reached Can 1? Yes / No
- Hit any cans? Yes / No
- Returned to center? Yes / No
- Final Distance: _______ m
- Final Time: _______ s

**Observations:**
_________________________________________________________________

_________________________________________________________________

---

## Final Competition Settings

### Straight Run Configuration

```cpp
const bool BONUS_CURVE_MODE = false;
const float TARGET_DISTANCE_M = _______;
const float TARGET_TIME_S = _______;
const float TRIM_BIAS = _______;
const float SPEED_CALIBRATION = _______;
```

**Confidence Level:** Low / Medium / High (circle one)

**Expected Accuracy:**
- Distance: ±_______ cm
- Time: ±_______ s

---

### Bonus Curve Configuration

```cpp
const bool BONUS_CURVE_MODE = true;
const float TARGET_DISTANCE_M = _______;
const float TARGET_TIME_S = _______;
const float BONUS_CAN2_OFFSET_MM = _______;
const float BONUS_CURVE_TIGHTNESS = _______;
const float TRIM_BIAS = _______;
const float SPEED_CALIBRATION = _______;
```

**Confidence Level:** Low / Medium / High (circle one)

**Expected Success Rate:** _______ % (based on practice runs)

---

## Environmental Factors

### Track Variations

| Condition | Effect on Vehicle | Adjustment Needed |
|-----------|------------------|-------------------|
| Smooth tile | Faster, less friction | Decrease SPEED_CALIBRATION |
| Rough carpet | Slower, more friction | Increase SPEED_CALIBRATION |
| Slight uphill | Slower | Increase SPEED_CALIBRATION |
| Slight downhill | Faster | Decrease SPEED_CALIBRATION |
| Cold temperature | Battery weaker | Increase SPEED_CALIBRATION |
| Warm temperature | Battery stronger | Decrease SPEED_CALIBRATION |

### Your Observations

**Practice Surface:** _________________

**Competition Surface:** _________________

**Adjustment Factor:** _______ (multiply SPEED_CALIBRATION by this)

---

## Troubleshooting Log

### Issue 1
**Problem:** _________________________________________________________________

**Attempted Fix:** _________________________________________________________________

**Result:** Success / Failed (circle one)

---

### Issue 2
**Problem:** _________________________________________________________________

**Attempted Fix:** _________________________________________________________________

**Result:** Success / Failed (circle one)

---

### Issue 3
**Problem:** _________________________________________________________________

**Attempted Fix:** _________________________________________________________________

**Result:** Success / Failed (circle one)

---

## Competition Day Checklist

### Pre-Competition (Night Before)
- [ ] All calibration tests completed
- [ ] Final settings documented
- [ ] Code uploaded and verified
- [ ] Battery fully charged
- [ ] Spare battery charged
- [ ] Vehicle mechanically sound
- [ ] Wheels secure and aligned
- [ ] Encoders properly mounted
- [ ] USB cable packed
- [ ] Laptop with Arduino IDE ready
- [ ] This worksheet printed and filled out

### At Competition (Before Run)
- [ ] Measured competition track
- [ ] Noted surface type
- [ ] Adjusted settings for surface (if needed)
- [ ] Verified target distance/time
- [ ] Uploaded correct code
- [ ] Tested GO/STOP buttons
- [ ] Battery voltage checked: _______ V
- [ ] Vehicle placed at start line
- [ ] Track is clear
- [ ] Team is ready

### After Each Run
- [ ] Recorded actual distance: _______ m
- [ ] Recorded actual time: _______ s
- [ ] Noted any issues: _________________________________________________________________
- [ ] Decided on next run strategy: _________________________________________________________________

---

## Notes and Observations

Use this space for any additional notes, observations, or insights:

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

---

## Team Information

**Team Name:** _________________________________________________________________

**School:** _________________________________________________________________

**Team Members:** _________________________________________________________________

**Competition Date:** _________________________________________________________________

**Competition Location:** _________________________________________________________________

---

**Good luck! 🏆**
