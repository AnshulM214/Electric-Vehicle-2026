# Science Olympiad EV - Bonus Challenge Explained

## Official Track Layout

Based on the Science Olympiad rules, here's the actual track configuration:

```
                        BONUS LINE (Vertical)
                        At Halfway Point
                              │
                              │
        Supervisor's Can ─────●───── Fixed position
                              │
                              │ 1.0 meter
                              │ gap
                              │
        Your Can ─────────────●───── You choose position
                              │
                              │
═══════════════════════════════╪═══════════════════════════
Start Point              Halfway Point              Target Point
   (0,0)                                           (7-10m, 0)
                              │
                    Imaginary Center Line
                    (Not marked on floor)
```

---

## How the Bonus Challenge Works

### The Setup

1. **Track Distance:** 7.0 to 10.0 meters (you choose)
2. **Halfway Point:** Exactly half of your chosen distance
   - Example: 8.0m track → halfway = 4.0m
3. **Bonus Line:** Vertical line perpendicular to the track at halfway point
4. **Two Cans:** Both placed on the Bonus Line
   - **Supervisor's Can:** Placed by event supervisor (fixed)
   - **Your Can:** Placed by you (adjustable)
   - **Gap:** 1.0 meter apart on the Bonus Line

### The Challenge

**Goal:** Drive straight from Start to Target, passing **between the two cans** at the halfway point.

**Scoring:**
- Closer the cans = narrower gap = more difficult = MORE BONUS POINTS
- Wider gap = easier = FEWER BONUS POINTS

---

## Understanding Lateral Offset

### Coordinate System

```
                    +Y (Right)
                        ↑
                        │
                        │
        ←───────────────┼───────────────→ X (Forward)
                        │
                        │
                        ↓
                    -Y (Left)
```

- **X-axis:** Forward direction (Start → Target)
- **Y-axis:** Lateral direction (Left ← → Right)
- **Origin (0,0):** Start point, centered on imaginary center line

### Example Scenarios

#### Scenario 1: Cans Centered Around Track

```
Supervisor's Can at: +500mm (right of center)
Your Can at:         -500mm (left of center)
Gap width:           1000mm

Target lateral offset: 0mm (centered)
```

**Configuration:**
```cpp
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;
```

---

#### Scenario 2: Cans Both on Right Side

```
Supervisor's Can at: +800mm (far right)
Your Can at:         -200mm (slightly left)
Gap width:           1000mm

Target lateral offset: +300mm (aim for midpoint)
```

**Configuration:**
```cpp
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = 300.0f;
```

---

#### Scenario 3: Cans Both on Left Side

```
Supervisor's Can at: -200mm (slightly left)
Your Can at:         -1200mm (far left)
Gap width:           1000mm

Target lateral offset: -700mm (aim for midpoint)
```

**Configuration:**
```cpp
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = -700.0f;
```

---

## How to Calculate Target Lateral Offset

### Step 1: Measure Can Positions

At competition, measure where the supervisor places their can:
- Measure distance from imaginary center line
- Note if it's left (-) or right (+)

### Step 2: Decide Your Can Position

You control where to place your can (must be 1.0m from supervisor's can):

**Strategy Options:**

**Conservative (Wide Gap):**
- Place your can far from center
- Easier to pass through
- Fewer bonus points

**Aggressive (Narrow Gap):**
- Place your can close to center
- Harder to pass through
- More bonus points

### Step 3: Calculate Midpoint

```
Target Offset = (Supervisor's Can Position + Your Can Position) / 2
```

**Example:**
- Supervisor's can: +400mm
- Your can: -600mm
- Target offset: (+400 + -600) / 2 = -100mm

### Step 4: Set in Code

```cpp
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = -100.0f;
```

---

## Strategy Guide

### Conservative Approach (Recommended for Beginners)

**Goal:** Maximize reliability, accept fewer bonus points

1. **If supervisor places can on right (+):**
   - Place your can far left (e.g., -1000mm)
   - Wide gap, easy to pass through
   - Target offset will be slightly left

2. **If supervisor places can on left (-):**
   - Place your can far right (e.g., +1000mm)
   - Wide gap, easy to pass through
   - Target offset will be slightly right

**Example:**
```cpp
// Supervisor at +300mm, you at -700mm
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = -200.0f;  // Midpoint
```

---

### Aggressive Approach (For Experienced Teams)

**Goal:** Maximize bonus points, accept higher risk

1. **If supervisor places can far from center:**
   - Place your can close to center
   - Creates narrow gap
   - Requires precise control

2. **Practice extensively before attempting**

**Example:**
```cpp
// Supervisor at +800mm, you at -200mm (narrow gap)
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = 300.0f;  // Midpoint
```

---

## Testing and Calibration

### Phase 1: Straight Line Mastery

**Before attempting bonus, master straight lines:**

```cpp
const bool BONUS_MODE = false;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;
```

**Goals:**
- ✅ Distance accuracy: ±1cm
- ✅ Time accuracy: ±0.1s
- ✅ Lateral drift: <2cm over entire run
- ✅ Success rate: 90%+

**Don't proceed to bonus until straight lines are reliable!**

---

### Phase 2: Lateral Offset Testing

**Test lateral offset control:**

1. **Set small offset:**
   ```cpp
   const bool BONUS_MODE = true;
   const float TARGET_LATERAL_OFFSET_MM = 100.0f;  // 10cm right
   ```

2. **Run and measure:**
   - Does vehicle end up 10cm to the right?
   - Is the offset consistent throughout the run?
   - Does it maintain distance and time accuracy?

3. **Test both directions:**
   - Try +100mm (right)
   - Try -100mm (left)
   - Verify symmetry

4. **Increase gradually:**
   - Test +200mm, +300mm, +400mm
   - Test -200mm, -300mm, -400mm
   - Find maximum reliable offset

---

### Phase 3: Simulated Bonus Run

**Set up practice cans:**

1. **Place two cans 1.0m apart at halfway point**
2. **Calculate midpoint offset**
3. **Set in code:**
   ```cpp
   const bool BONUS_MODE = true;
   const float TARGET_LATERAL_OFFSET_MM = [calculated_midpoint];
   ```
4. **Run and verify vehicle passes between cans**
5. **Gradually narrow gap as confidence increases**

---

## Tuning Parameters

### If Vehicle Doesn't Reach Target Offset

**Symptom:** Vehicle aims for offset but doesn't get there

**Solutions:**
1. Increase `LATERAL_CORRECTION_GAIN`:
   ```cpp
   const float LATERAL_CORRECTION_GAIN = 0.025f;  // Increase from 0.020
   ```

2. Check `TRIM_BIAS` - may be fighting lateral correction

3. Verify `WHEELBASE_MM` is accurate

---

### If Vehicle Oscillates Side-to-Side

**Symptom:** Vehicle weaves left and right

**Solutions:**
1. Decrease `LATERAL_CORRECTION_GAIN`:
   ```cpp
   const float LATERAL_CORRECTION_GAIN = 0.015f;  // Decrease from 0.020
   ```

2. Decrease `CORRECTION_GAIN`:
   ```cpp
   const float CORRECTION_GAIN = 0.025f;  // Decrease from 0.035
   ```

3. Increase `PID_KD` for more damping:
   ```cpp
   const float PID_KD = 0.020f;  // Increase from 0.015
   ```

---

### If Vehicle Overshoots Offset

**Symptom:** Vehicle goes past target offset and oscillates

**Solutions:**
1. Decrease `MAX_LATERAL_CORRECTION`:
   ```cpp
   const float MAX_LATERAL_CORRECTION = 0.15f;  // Decrease from 0.20
   ```

2. Make corrections more gradual

---

## Competition Day Workflow

### Before Competition

1. ✅ Master straight lines (BONUS_MODE = false)
2. ✅ Test lateral offsets at ±100mm, ±200mm, ±300mm
3. ✅ Practice with simulated cans
4. ✅ Document successful settings
5. ✅ Prepare both straight and bonus configurations

### At Competition

1. **Measure track distance** (will be announced)
2. **Observe supervisor placing their can**
3. **Measure supervisor's can position** (distance from center)
4. **Decide your strategy:**
   - Conservative: Wide gap, fewer points, high reliability
   - Aggressive: Narrow gap, more points, higher risk

5. **Calculate your can position** (1.0m from supervisor's)
6. **Calculate target offset** (midpoint between cans)
7. **Update code:**
   ```cpp
   const float TARGET_DISTANCE_MM = [measured_distance];
   const uint32_t TARGET_TIME_MS = [chosen_time];
   const bool BONUS_MODE = true;
   const float TARGET_LATERAL_OFFSET_MM = [calculated_offset];
   ```

8. **Upload and test** (if practice run allowed)
9. **Adjust if needed**
10. **Official run**

---

## Common Mistakes

### Mistake 1: Attempting Bonus Without Mastering Straight Lines

**Problem:** If you can't drive straight reliably, you can't hit a lateral offset reliably.

**Solution:** Master straight lines first. Get 90%+ success rate before attempting bonus.

---

### Mistake 2: Wrong Sign on Lateral Offset

**Problem:** Vehicle goes opposite direction from cans.

**Solution:** 
- Positive (+) = right of center
- Negative (-) = left of center
- Double-check your calculation

---

### Mistake 3: Not Accounting for Vehicle Width

**Problem:** Vehicle hits cans even though aimed correctly.

**Solution:** 
- Measure your vehicle width
- Ensure gap is wider than vehicle + safety margin
- Typical vehicle: 10-15cm wide
- Minimum gap: 20cm for safety

---

### Mistake 4: Forgetting to Enable BONUS_MODE

**Problem:** Set TARGET_LATERAL_OFFSET_MM but vehicle stays centered.

**Solution:**
```cpp
const bool BONUS_MODE = true;  // Don't forget this!
```

---

## Advanced Tips

### Tip 1: Start Conservative

Even if you can navigate narrow gaps in practice, start with a wider gap at competition:
- Competition pressure affects performance
- Track surface may be different
- Better to get some bonus points than risk hitting cans

### Tip 2: Watch Other Teams

- Observe where supervisor places cans
- See which gaps other teams attempt
- Learn from their successes and failures

### Tip 3: Have Backup Plans

Prepare multiple configurations:
1. **Straight run** (no bonus) - safest
2. **Conservative bonus** (wide gap) - moderate risk
3. **Aggressive bonus** (narrow gap) - high risk

Upload the appropriate one based on:
- How your straight runs are performing
- Competition standings
- Risk tolerance

### Tip 4: Practice Lateral Offset Estimation

Before competition:
- Practice estimating lateral distances by eye
- Use tape measure to verify
- Get good at quickly calculating midpoints

---

## Troubleshooting

### Vehicle Passes Cans But Misses Target Distance

**Problem:** Bonus successful but distance inaccurate.

**Solution:** Lateral corrections may be affecting forward speed. Adjust `SPEED_CALIBRATION`:
```cpp
const float SPEED_CALIBRATION = 2.1f;  // Increase slightly
```

---

### Vehicle Hits One Can Consistently

**Problem:** Always hits left can or always hits right can.

**Solution:** 
1. Check `TRIM_BIAS` - may need adjustment
2. Verify `TARGET_LATERAL_OFFSET_MM` calculation
3. Measure actual can positions again

---

### Vehicle Path Looks Good But Time Is Off

**Problem:** Passes between cans, hits distance, but time is wrong.

**Solution:** Lateral movements don't significantly affect time. Adjust `SPEED_CALIBRATION` as normal.

---

## Summary

**Key Points:**
1. ✅ Bonus challenge = pass between two cans at halfway point
2. ✅ Both cans on vertical line (Bonus Line)
3. ✅ You control gap width by placing your can
4. ✅ Narrower gap = more points but harder
5. ✅ Calculate midpoint between cans = target lateral offset
6. ✅ Master straight lines before attempting bonus
7. ✅ Start conservative, increase difficulty gradually

**Success Formula:**
```
1. Master straight lines (90%+ success)
2. Test lateral offsets (±100mm to ±400mm)
3. Practice with simulated cans
4. Start with wide gap at competition
5. Document everything
6. Stay calm and methodical
```

---

**Good luck with the bonus challenge! 🎯**
