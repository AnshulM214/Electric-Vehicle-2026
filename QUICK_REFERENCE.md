# Science Olympiad EV - Quick Reference Card

## Competition Day Checklist

### Before Each Run

1. **Set target parameters:**
   ```cpp
   TARGET_DISTANCE_M = ?.??f;  // 7.00 to 10.00
   TARGET_TIME_S = ??.?f;      // 10.0 to 20.0
   ```

2. **Choose mode:**
   ```cpp
   BONUS_CURVE_MODE = false;  // or true
   ```

3. **Upload code** (Ctrl+U / Cmd+U)

4. **Place vehicle at start line**

5. **Press GO button**

---

## Quick Settings Reference

| Parameter | Straight Run | Easy Bonus | Hard Bonus |
|-----------|-------------|------------|------------|
| BONUS_CURVE_MODE | `false` | `true` | `true` |
| BONUS_CAN2_OFFSET_MM | N/A | `750.0f` | `500.0f` |
| BONUS_CURVE_TIGHTNESS | N/A | `0.6f` | `0.85f` |

---

## Common Adjustments

### Vehicle curves LEFT
```cpp
TRIM_BIAS = 0.04f;  // Increase
```

### Vehicle curves RIGHT
```cpp
TRIM_BIAS = 0.02f;  // Decrease
```

### Finishes too EARLY
```cpp
SPEED_CALIBRATION = 1.8f;  // Decrease
```

### Finishes too LATE
```cpp
SPEED_CALIBRATION = 2.2f;  // Increase
```

---

## LED Status

- 🟣 Purple (startup) = Bonus mode
- 🔵 Blue (startup) = Straight mode
- 🟣 Magenta (waiting) = Ready
- 🔵 Cyan (running) = Active
- 🟢 Green (stopped) = Complete

---

## Emergency Stops

- **STOP button** = Immediate halt
- **Time limit** = Auto-stop at target time
- **Distance limit** = Auto-stop at target distance

---

## Distance/Time Examples

### Valid Distances (meters)
7.00, 7.01, 7.02, ..., 9.98, 9.99, 10.00

### Valid Times (seconds)
10.0, 10.5, 11.0, 11.5, ..., 19.5, 20.0

---

## Bonus Curve Layout

```
                    Can 1 (1000mm out)
                         ●
                        /│\
                       / │ \
                      /  │  \
Start ────────────────●──┼──●──────────── End
(0,0)            Can 2   │   (Target, 0)
                   (You place)
                         │
                    Halfway Point
```

---

## Pre-Run Verification

- [ ] Correct distance entered
- [ ] Correct time entered
- [ ] Bonus mode set correctly
- [ ] Code uploaded
- [ ] Battery charged
- [ ] Vehicle at start line
- [ ] Track is clear

---

## Scoring Reminder

**Straight Run:**
- Points based on distance + time accuracy
- ±1cm and ±0.1s = excellent

**Bonus Run:**
- Base points (distance + time)
- Bonus points for navigating cans
- Narrower gap = more points
- Must still hit target distance/time

---

## Troubleshooting (30 seconds or less)

| Problem | Quick Fix |
|---------|-----------|
| Won't start | Check battery, press GO again |
| Goes wrong direction | Check motor wiring |
| Curves badly | Adjust TRIM_BIAS ±0.02 |
| Wrong distance | Check TARGET_DISTANCE_M |
| Wrong time | Check TARGET_TIME_S |

---

## Competition Strategy

1. **First run:** Straight line, conservative time (15-18s)
2. **If successful:** Try bonus or harder target
3. **If failed:** Adjust TRIM_BIAS, try again
4. **Always:** Double-check settings before upload

---

## Remember

- Measure track conditions (surface, slope)
- Account for battery voltage changes
- Practice with competition wheels/surface
- Have backup settings ready
- Stay calm and methodical

**Good luck! 🏆**
