# Science Olympiad EV - Quick Reference Card

## Competition Day Checklist

### Before Each Run

1. **Set target parameters:**
   ```cpp
   TARGET_DISTANCE_MM = ????;  // 7000 to 10000 mm
   TARGET_TIME_MS = ?????;     // 10000 to 20000 ms
   ```

2. **Choose mode:**
   ```cpp
   BONUS_MODE = false;  // or true for bonus
   TARGET_LATERAL_OFFSET_MM = 0.0f;  // Adjust for bonus
   ```

3. **Upload code** (Ctrl+U / Cmd+U)

4. **Place vehicle at start line**

5. **Press GO button**

---

## Track Layout Quick Reference

```
         Bonus Line (at halfway)
               │
    Sup Can ───●─── 1.0m apart
               │
    Your Can ──●
               │
Start ═════════╪═════════ Target
              Mid
```

- **Straight mode:** Drive centered (offset = 0)
- **Bonus mode:** Drive to pass between cans

---

## Quick Settings Reference

| Run Type | BONUS_MODE | TARGET_LATERAL_OFFSET_MM |
|----------|------------|--------------------------|
| Straight (centered) | `false` | `0.0f` |
| Bonus (cans at ±500mm) | `true` | `0.0f` |
| Bonus (cans at +400/-600) | `true` | `-100.0f` |
| Bonus (cans at -200/-1200) | `true` | `-700.0f` |

---

## Calculate Lateral Offset

```
Target Offset = (Can 1 Position + Can 2 Position) / 2

Example:
  Supervisor's can: +300mm
  Your can: -700mm
  Target: (+300 + -700) / 2 = -200mm
```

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

### Doesn't reach lateral offset
```cpp
LATERAL_CORRECTION_GAIN = 0.025f;  // Increase
```

### Oscillates side-to-side
```cpp
LATERAL_CORRECTION_GAIN = 0.015f;  // Decrease
CORRECTION_GAIN = 0.025f;  // Decrease
```

---

## LED Status

- 🟣 Purple (startup) = Bonus mode enabled
- 🔵 Blue (startup) = Straight mode
- 🟣 Magenta (waiting) = Ready for GO
- 🔵 Cyan (running) = Active run
- 🟢 Green (stopped) = Run complete

---

## Emergency Stops

- **STOP button** = Immediate halt
- **Time limit** = Auto-stop at target time
- **Distance limit** = Auto-stop at target distance

---

## Distance/Time Examples

### Valid Distances (mm)
7000, 7010, 7020, ..., 9980, 9990, 10000

### Valid Times (ms)
10000, 10500, 11000, 11500, ..., 19500, 20000

---

## Bonus Challenge Strategy

### Conservative (Recommended)
- Wide gap (800-1000mm between cans)
- Easy to pass through
- Fewer bonus points
- High reliability

### Aggressive (Experienced Teams)
- Narrow gap (400-600mm between cans)
- Requires precision
- More bonus points
- Higher risk

**Remember:** Successful straight run > failed bonus run

---

## Pre-Run Verification

- [ ] Correct distance entered (in mm!)
- [ ] Correct time entered (in ms!)
- [ ] Bonus mode set correctly
- [ ] Lateral offset calculated (if bonus)
- [ ] Code uploaded successfully
- [ ] Battery charged
- [ ] Vehicle at start line
- [ ] Track is clear

---

## Troubleshooting (30 seconds or less)

| Problem | Quick Fix |
|---------|-----------|
| Won't start | Check battery, press GO again |
| Goes wrong direction | Check motor wiring |
| Curves badly | Adjust TRIM_BIAS ±0.02 |
| Wrong distance | Check TARGET_DISTANCE_MM |
| Wrong time | Check TARGET_TIME_MS |
| Misses cans | Recalculate lateral offset |
| Hits cans | Widen gap or disable bonus |

---

## Competition Strategy

### First Run
- Straight line, conservative time (15-18s)
- Goal: Establish baseline performance

### If Successful
- Try bonus with wide gap
- Or try more challenging distance/time

### If Failed
- Adjust TRIM_BIAS or SPEED_CALIBRATION
- Retry straight line
- Don't attempt bonus until straight is reliable

---

## Bonus Mode Workflow

1. **Observe** supervisor place their can
2. **Measure** position from center (±mm)
3. **Decide** your can position (1.0m away)
4. **Calculate** midpoint:
   ```
   Offset = (Can1 + Can2) / 2
   ```
5. **Set in code:**
   ```cpp
   BONUS_MODE = true;
   TARGET_LATERAL_OFFSET_MM = [calculated];
   ```
6. **Upload and run**

---

## Units Reference

**Distance:**
- Code uses: millimeters (mm)
- Rules specify: meters (m)
- Conversion: 1m = 1000mm
- Example: 8.5m = 8500mm

**Time:**
- Code uses: milliseconds (ms)
- Rules specify: seconds (s)
- Conversion: 1s = 1000ms
- Example: 15.5s = 15500ms

---

## Remember

- ✅ Master straight lines first (90%+ success)
- ✅ Test lateral offsets before attempting bonus
- ✅ Start with wide gap at competition
- ✅ Measure carefully, calculate correctly
- ✅ Double-check code before upload
- ✅ Have backup straight-line config ready
- ✅ Stay calm and methodical

**Good luck! 🏆**
