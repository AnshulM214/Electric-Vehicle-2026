# Bonus Curve Navigation - Detailed Explanation

## Overview

The bonus curve challenge requires your vehicle to navigate around two cans placed off the centerline while still reaching the target distance at the target time.

---

## Track Layout

### Top View Diagram

```
                        LATERAL OFFSET (Y-axis)
                              ↑
                              │
                    +1000mm ──┤── Can 1 (Fixed, 1m from center)
                              │      ●
                              │     /│\
                              │    / │ \
                              │   /  │  \
                              │  /   │   \
                    +800mm  ──┤ /    │    \  ← Example: Wide gap
                              │/     │     \
                    +600mm  ──●──────┼──────\  ← Can 2 (You place)
                              │      │       \
                              │      │        \
                    +400mm  ──┤      │         \  ← Example: Narrow gap
                              │      │          \
                              │      │           \
                       0mm  ──┼──────┼────────────●──────────
    START                     │      │                    END
      ●─────────────────────────────┼──────────────────────●
    (0,0)                     │  Halfway                (Target, 0)
                              │   Point
                              │
                              └────────────────────────────────→
                                  FORWARD DISTANCE (X-axis)
```

---

## Key Concepts

### 1. Halfway Point
- The bonus can is placed at **exactly half** the target distance
- Example: If target is 8.00m, halfway = 4.00m
- This is where the curve reaches maximum lateral offset

### 2. Can Positions
- **Can 1 (Fixed):** Always 1000mm from centerline
- **Can 2 (Your choice):** You decide how close to center (400-900mm typical)
- **Gap width:** Distance between Can 1 and Can 2

### 3. Gap Width Strategy
```
┌─────────────────────────────────────────────────────────┐
│  Gap Width = Can 1 offset - Can 2 offset               │
│                                                          │
│  Wide gap (600-800mm):                                  │
│    • Easier to navigate                                 │
│    • Lower risk                                         │
│    • Fewer bonus points                                 │
│                                                          │
│  Medium gap (400-600mm):                                │
│    • Moderate difficulty                                │
│    • Balanced risk/reward                               │
│    • Good bonus points                                  │
│                                                          │
│  Narrow gap (200-400mm):                                │
│    • Very difficult                                     │
│    • High risk of hitting cans                          │
│    • Maximum bonus points                               │
└─────────────────────────────────────────────────────────┘
```

---

## Waypoint System

The vehicle follows a series of waypoints to create a smooth curve:

### Waypoint Sequence

```
Waypoint 0: Start
  Position: (0mm, 0mm)
  Purpose: Starting point on centerline
  
Waypoint 1: Initial curve out
  Position: (25% of distance, slight offset)
  Purpose: Begin gentle curve outward
  
Waypoint 2: Approach Can 2
  Position: (Halfway - 300mm, Can 2 offset)
  Purpose: Line up for Can 2
  
Waypoint 3: At Can 2
  Position: (Halfway, Can 2 offset)
  Purpose: Pass close to Can 2
  
Waypoint 4: Between cans
  Position: (Halfway + 200mm, midpoint between cans)
  Purpose: Navigate gap between Can 2 and Can 1
  
Waypoint 5: At Can 1
  Position: (Halfway + 400mm, 1000mm)
  Purpose: Pass close to Can 1
  
Waypoint 6: Start return
  Position: (Halfway + 800mm, 700mm)
  Purpose: Begin curving back to center
  
Waypoint 7: Return curve
  Position: (75% of distance, 300mm)
  Purpose: Continue returning to centerline
  
Waypoint 8: Near end
  Position: (90% of distance, 50mm)
  Purpose: Almost back to center
  
Waypoint 9: End
  Position: (Target distance, 0mm)
  Purpose: Finish on centerline at target distance
```

### Visual Path

```
     ●───────────────────────────────────────────────────────●
   Start                                                    End
     │                                                        │
     │                                                        │
     └──●                                              ●──────┘
         \                                            /
          \                                          /
           \                                        /
            ●                                      ●
             \                                    /
              \                                  /
               ●─────────●─────────●            /
                  Can 2   Gap    Can 1         /
                                              /
                                             ●
```

---

## Configuration Parameters

### BONUS_CAN2_OFFSET_MM

This sets where Can 2 is placed (the can you control).

**Example Scenarios:**

```cpp
// Scenario 1: Wide gap (easy)
const float BONUS_CAN2_OFFSET_MM = 800.0f;
// Gap = 1000 - 800 = 200mm
// Easy to navigate, fewer points

// Scenario 2: Medium gap
const float BONUS_CAN2_OFFSET_MM = 650.0f;
// Gap = 1000 - 650 = 350mm
// Moderate difficulty, good points

// Scenario 3: Narrow gap (hard)
const float BONUS_CAN2_OFFSET_MM = 500.0f;
// Gap = 1000 - 500 = 500mm
// Difficult, maximum points
```

### BONUS_CURVE_TIGHTNESS

This controls how aggressively the vehicle curves.

```cpp
// Gentle curves (for narrow gaps or cautious approach)
const float BONUS_CURVE_TIGHTNESS = 0.5f;

// Moderate curves (balanced)
const float BONUS_CURVE_TIGHTNESS = 0.7f;

// Aggressive curves (for wide gaps or tight schedules)
const float BONUS_CURVE_TIGHTNESS = 0.9f;
```

**Effect on path:**

```
Tightness = 0.5 (Gentle)
     ●─────────────────────────────────────────●
      \                                       /
       \                                     /
        \                                   /
         ●─────────●─────────●             /
            Can 2   Gap    Can 1          /

Tightness = 0.9 (Aggressive)
     ●─────────────────────────────────────────●
      \                                       /
       \___                               ___/
           \___                       ___/
               ●─────────●─────────●
                  Can 2   Gap    Can 1
```

---

## How the Vehicle Navigates

### 1. Odometry Tracking

The vehicle constantly tracks its position:
- **X position:** Forward distance traveled
- **Y position:** Lateral offset from centerline
- **Heading:** Direction vehicle is facing

### 2. Target Position Calculation

At each moment, the vehicle calculates:
- Where it should be (target X, target Y)
- Where it actually is (current X, current Y)
- The error between target and actual

### 3. Path Following

The vehicle uses multiple corrections:

```
┌─────────────────────────────────────────────────────────┐
│  Lateral Error Correction                               │
│  • Calculates: Target Y - Current Y                     │
│  • If positive: Need to move right                      │
│  • If negative: Need to move left                       │
│  • Adjusts motor speeds to steer toward target          │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  Heading Correction                                      │
│  • Looks ahead to next waypoint                         │
│  • Calculates desired heading angle                     │
│  • Adjusts motors to point in right direction           │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  Encoder Balancing                                       │
│  • Ensures both wheels rotate equally                   │
│  • Prevents one wheel from getting ahead                │
│  • Maintains straight motion when on centerline         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  PID Stabilization                                       │
│  • Uses gyroscope to detect rotation                    │
│  • Allows controlled turning in curves                  │
│  • Prevents unwanted spinning                           │
└─────────────────────────────────────────────────────────┘
```

---

## Smooth Interpolation

The vehicle doesn't just jump from waypoint to waypoint. It smoothly interpolates between them:

### Linear Interpolation (Basic)
```
Between Waypoint A and Waypoint B:
  Position = A + (B - A) × progress
  Where progress = 0.0 to 1.0
```

### Cubic Smoothing (What we use)
```
Between Waypoint A and Waypoint B:
  smoothProgress = progress² × (3 - 2 × progress)
  Position = A + (B - A) × smoothProgress
```

This creates an S-curve that's smoother and more natural.

**Visual comparison:**

```
Linear:
  A ────────────────────────────────── B
    \                                  /
     \                                /
      \                              /
       \____________________________/

Cubic (Smooth):
  A ────────────────────────────────── B
    \                                  /
     \___                          ___/
         \___                  ___/
             \________________/
```

---

## Tuning for Different Gaps

### Wide Gap (600-800mm)

**Settings:**
```cpp
const float BONUS_CAN2_OFFSET_MM = 750.0f;
const float BONUS_CURVE_TIGHTNESS = 0.6f;
```

**Strategy:**
- Gentle curves reduce risk
- More time to correct errors
- Good for first attempts
- Reliable but fewer points

**Expected behavior:**
- Smooth, wide arcs
- Easy to stay clear of cans
- Minimal risk of collision

---

### Medium Gap (500-600mm)

**Settings:**
```cpp
const float BONUS_CAN2_OFFSET_MM = 600.0f;
const float BONUS_CURVE_TIGHTNESS = 0.75f;
```

**Strategy:**
- Balanced approach
- Moderate curves
- Good risk/reward ratio
- Recommended for competition

**Expected behavior:**
- Tighter curves than wide gap
- Passes closer to cans
- Requires good calibration

---

### Narrow Gap (400-500mm)

**Settings:**
```cpp
const float BONUS_CAN2_OFFSET_MM = 500.0f;
const float BONUS_CURVE_TIGHTNESS = 0.85f;
```

**Strategy:**
- Aggressive curves
- Maximum points
- High precision required
- Only for well-calibrated vehicles

**Expected behavior:**
- Sharp, tight curves
- Very close to cans
- Small margin for error
- Requires perfect tuning

---

## Common Issues and Solutions

### Issue 1: Misses Can 2 (doesn't curve out enough)

**Symptoms:**
- Vehicle stays too close to centerline
- Doesn't reach Can 2
- Path is too straight

**Solutions:**
1. Increase `BONUS_CURVE_TIGHTNESS` by 0.1
2. Verify `BONUS_CAN2_OFFSET_MM` matches your setup
3. Check `WHEELBASE_MM` measurement

---

### Issue 2: Overshoots Can 1 (curves too far)

**Symptoms:**
- Vehicle goes beyond 1000mm offset
- Misses Can 1 on wrong side
- Path is too aggressive

**Solutions:**
1. Decrease `BONUS_CURVE_TIGHTNESS` by 0.1
2. Reduce lateral correction gain (in code)
3. Check for mechanical issues (wheel slip)

---

### Issue 3: Doesn't return to center

**Symptoms:**
- Vehicle ends run off centerline
- Final position is not at (target, 0)
- Curves out but doesn't curve back

**Solutions:**
1. Decrease `BONUS_CURVE_TIGHTNESS`
2. Increase deceleration distance (more time to correct)
3. Verify waypoint 7-9 are properly set

---

### Issue 4: Hits cans

**Symptoms:**
- Physical contact with cans
- Vehicle knocked off course
- Run fails

**Solutions:**
1. Start with wider gap
2. Decrease `BONUS_CURVE_TIGHTNESS`
3. Improve straight-line calibration first
4. Check for mechanical play in wheels

---

## Testing Progression

### Phase 1: Straight Line Mastery
1. Get straight runs working perfectly
2. Achieve ±1cm distance accuracy
3. Achieve ±0.1s time accuracy
4. **Don't proceed until this is reliable**

### Phase 2: Gentle Curve
1. Set wide gap (800mm)
2. Set gentle tightness (0.5)
3. Verify vehicle curves out and back
4. Don't worry about hitting waypoints yet

### Phase 3: Waypoint Accuracy
1. Keep wide gap
2. Increase tightness gradually
3. Verify vehicle reaches Can 2
4. Verify vehicle reaches Can 1
5. Verify vehicle returns to center

### Phase 4: Gap Narrowing
1. Once reliable at wide gap
2. Decrease Can 2 offset by 50mm
3. Test thoroughly
4. Repeat until desired gap width

### Phase 5: Competition Ready
1. Practice with competition surface
2. Test with fresh batteries
3. Verify time accuracy maintained
4. Document final settings

---

## Advanced: Custom Waypoints

If the default waypoints don't work for your setup, you can customize them:

```cpp
void generateBonusCurveWaypoints() {
  numWaypoints = 0;
  
  float halfwayPoint = TARGET_DISTANCE_MM / 2.0f;
  
  // Customize these waypoints:
  waypoints[numWaypoints++] = {0, 0};                    // Start
  waypoints[numWaypoints++] = {1000, 100};               // Gentle start
  waypoints[numWaypoints++] = {halfwayPoint - 500, 400}; // Approach Can 2
  waypoints[numWaypoints++] = {halfwayPoint, BONUS_CAN2_OFFSET_MM}; // At Can 2
  waypoints[numWaypoints++] = {halfwayPoint + 300, 800}; // Toward Can 1
  waypoints[numWaypoints++] = {halfwayPoint + 500, 1000}; // At Can 1
  waypoints[numWaypoints++] = {halfwayPoint + 1000, 500}; // Return
  waypoints[numWaypoints++] = {TARGET_DISTANCE_MM - 1000, 200}; // Near end
  waypoints[numWaypoints++] = {TARGET_DISTANCE_MM - 300, 50}; // Almost there
  waypoints[numWaypoints++] = {TARGET_DISTANCE_MM, 0};   // End
}
```

**Tips for custom waypoints:**
- More waypoints = smoother but more complex
- Fewer waypoints = simpler but less control
- Always start at (0, 0) and end at (target, 0)
- Space waypoints evenly for smooth curves
- Test incrementally after each change

---

## Summary

The bonus curve system uses:
1. **Waypoints** to define the desired path
2. **Odometry** to track actual position
3. **Interpolation** to smooth between waypoints
4. **Multi-layer corrections** to follow the path accurately

**Key to success:**
- Master straight lines first
- Start with wide gaps
- Gradually increase difficulty
- Document what works
- Practice extensively

**Remember:** A successful straight run is better than a failed bonus run. Only attempt bonus curves when you're confident in your calibration and have practiced extensively.

---

**Good luck navigating those cans! 🎯**
