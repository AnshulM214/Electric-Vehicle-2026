# Science Olympiad Electric Vehicle

| Build | Code | Documentation |
| --- | --- | --- |
| Tektite kit | [Arduino sketch](rotev.ino) | [Guide index](INDEX.md) |
| Custom Raspberry Pi Pico 2 prototype | [Main program](custom/main.py) · [Single-file version](custom/electric_vehicle.py) | [Setup and wiring](custom/README.md) |

[Four builds and a scope on a Science Olympiad car](blog/four-builds.md) is a draft about the custom build, Pololu Zumo, LEGO EV3, and Tektite kit. This repository contains code for the first and fourth builds.

The [custom prototype](custom/) preserves the files from [EV_Code](https://github.com/AnshulM214/EV_Code/tree/18e658b71a89262180aa344eb5b5e5e60506143e). The instructions below cover the Tektite kit.

## Tektite Standard Kit - Precision Straight-Line Control

---

## Overview

This is a precision control system for Science Olympiad Electric Vehicle competition using the Tektite Standard Kit. The system supports straight-line runs with optional lateral offset targeting for the bonus challenge.

### Key Features

✅ **Precision Distance Control** - 7.00 to 10.00 meters in 0.01m increments  
✅ **Accurate Timing** - 10.0 to 20.0 seconds in 0.5s increments  
✅ **Bonus Mode** - Target specific lateral offset to pass between cans  
✅ **Multi-Sensor Fusion** - Encoders + IMU + odometry for maximum accuracy  
✅ **Smooth Motion Profile** - 7th-order polynomial acceleration/deceleration  
✅ **Real-time Corrections** - PID control, encoder balancing, lateral tracking  
✅ **Easy Configuration** - Simple parameters for distance, time, and lateral offset  

---

## Hardware Requirements

### Tektite Standard Kit Includes:
- Raspberry Pi RP2350 Microcontroller (Pico 2)
- MPU-6500 IMU (6-axis gyro/accelerometer)
- 2× DRV8873 Motor Drivers (5A peak per motor)
- 2× MT6701 Magnetic Encoders (12-bit, 16,384 ticks)
- 2× Neodymium Magnets (4×2mm, diametrically magnetized)
- 2× FFC cables for encoders
- 5V regulator and servo port
- STOP/GO buttons, USB-C, RGB LED

### Additional Requirements:
- Motors (compatible with DRV8873)
- Wheels (measure diameter for calibration)
- Chassis/frame
- Battery (voltage compatible with motor drivers)
- USB-C cable for programming

---

## Software Requirements

- Arduino IDE (1.8.x or 2.x)
- TektiteRotEv library (install via Library Manager)
- USB-C cable for uploading code

---

## Understanding the Track Layout

```
                    Bonus Line (at halfway point)
                         │
    Supervisor's Can ────●──── 1.0m apart
                         │
                         │
    Your Can ────────────●
                         │
                         │
Start ═══════════════════╪═══════════════════ Target
Point                    │                    Point
(0,0)              Halfway Point      (7-10m, centered)
                         │
                  Imaginary Center Line
```

**Key Points:**
- Drive straight from Start to Target (7-10 meters)
- At the halfway point, there's a vertical "Bonus Line"
- Two cans are placed on this line, 1.0m apart
- **Bonus Challenge:** Pass between the cans at the halfway point
- Narrower gap = more bonus points

---

## Quick Start

### 1. Install Arduino IDE and Library

1. Download Arduino IDE from [arduino.cc](https://www.arduino.cc/)
2. Open Arduino IDE
3. Go to **Tools → Manage Libraries**
4. Search for "TektiteRotEv"
5. Click Install

### 2. Configure Your Run

Open `rotev.ino` and set these parameters:

```cpp
// Set your target distance and time
const float TARGET_DISTANCE_MM = 8000.0f;  // 7000 to 10000 mm
const uint32_t TARGET_TIME_MS = 15000;     // 10000 to 20000 ms

// For straight run (centered):
const bool BONUS_MODE = false;
const float TARGET_LATERAL_OFFSET_MM = 0.0f;

// For bonus run (pass between cans):
const bool BONUS_MODE = true;
const float TARGET_LATERAL_OFFSET_MM = -200.0f;  // Adjust based on can positions
```

### 3. Upload and Run

1. Connect Tektite board via USB-C
2. Select board: **Tools → Board → Raspberry Pi Pico 2**
3. Select port: **Tools → Port → (your port)**
4. Click **Upload** button
5. Place vehicle at start line
6. Press **GO** button on Tektite board

---

## Documentation

### 📘 [Configuration Guide](CONFIGURATION_GUIDE.md)
Complete guide to all parameters, tuning, and calibration

### 📄 [Quick Reference](QUICK_REFERENCE.md)
Competition day cheat sheet with common settings

---

## How It Works

### Control Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     SENSOR INPUTS                            │
├─────────────────────────────────────────────────────────────┤
│  • Encoders (wheel rotation)                                 │
│  • IMU (gyroscope yaw rate)                                  │
│  • Odometry (calculated position)                            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  PATH PLANNING                               │
├─────────────────────────────────────────────────────────────┤
│  • Waypoint generation (straight or curve)                   │
│  • Target position calculation                               │
│  • Speed profile (trapezoidal with smooth S-curves)          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  CONTROL CORRECTIONS                         │
├─────────────────────────────────────────────────────────────┤
│  • Encoder balancing (equal wheel rotation)                  │
│  • Lateral tracking (follow target path)                     │
│  • Heading control (maintain direction)                      │
│  • PID control (gyro-based stabilization)                    │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   MOTOR OUTPUTS                              │
├─────────────────────────────────────────────────────────────┤
│  • Left motor speed                                          │
│  • Right motor speed                                         │
│  • Trim bias compensation                                    │
└─────────────────────────────────────────────────────────────┘
```

### Key Algorithms

#### 1. Odometry
Tracks vehicle position on the field using wheel encoder data:
- Forward distance (X)
- Lateral position (Y)
- Heading angle

#### 2. Waypoint Navigation
Generates smooth path through bonus cans:
- Curves out to Can 2 (closer)
- Navigates between cans
- Reaches Can 1 (1m out)
- Returns to center line
- Ends at target distance

#### 3. Speed Profile
7th-order polynomial (septic smoothstep) for imperceptible motion:
- Smooth acceleration phase
- Constant cruise speed
- Smooth deceleration phase
- Continuous derivatives up to 4th order

#### 4. Multi-Layer Corrections
- **Encoder correction:** Balances wheel rotations
- **Lateral correction:** Steers toward target path
- **Heading correction:** Maintains proper orientation
- **PID correction:** Stabilizes using gyroscope
- **Trim bias:** Compensates for mechanical asymmetry

---

## Bonus Curve Strategy

### Understanding the Layout

The bonus curve challenge requires navigating around two cans:

```
                    ┌─── 1000mm ───┐
                    │               │
Start ──────────────┼───────────────●── Can 1 (fixed, 1m out)
(0,0)               │              /│\
                    │             / │ \
                    │            /  │  \  Gap width
                    │           /   │   \ (you control)
                    │          /    │    \
                    ├─────────●─────┼─────────────── End
                    │      Can 2    │         (target distance)
                    │   (you place) │
                    │               │
              Halfway point    Centerline
```

### Adjusting for Gap Width

**Wide Gap (700-900mm):**
```cpp
const float BONUS_CAN2_OFFSET_MM = 800.0f;
const float BONUS_CURVE_TIGHTNESS = 0.6f;
```
- Easier to navigate
- Lower risk of hitting cans
- Fewer bonus points

**Medium Gap (550-700mm):**
```cpp
const float BONUS_CAN2_OFFSET_MM = 650.0f;
const float BONUS_CURVE_TIGHTNESS = 0.75f;
```
- Moderate difficulty
- Good balance of risk/reward

**Narrow Gap (400-550mm):**
```cpp
const float BONUS_CAN2_OFFSET_MM = 500.0f;
const float BONUS_CURVE_TIGHTNESS = 0.85f;
```
- Difficult to navigate
- High risk of hitting cans
- Maximum bonus points

---

## Calibration Process

### Step 1: Measure Vehicle Parameters

```cpp
const float WHEEL_DIAMETER_MM = 53.0f;   // Measure your wheels
const float WHEELBASE_MM = 120.0f;       // Distance between wheels
```

### Step 2: Straight Line Calibration

1. Set straight mode: `BONUS_CURVE_MODE = false`
2. Set test distance: `TARGET_DISTANCE_M = 8.00f`
3. Set test time: `TARGET_TIME_S = 15.0f`
4. Run and measure results
5. Adjust `TRIM_BIAS` if vehicle curves
6. Adjust `SPEED_CALIBRATION` if time is off

### Step 3: Bonus Curve Testing

1. Set curve mode: `BONUS_CURVE_MODE = true`
2. Start with wide gap: `BONUS_CAN2_OFFSET_MM = 800.0f`
3. Use gentle curves: `BONUS_CURVE_TIGHTNESS = 0.6f`
4. Test and verify can navigation
5. Gradually narrow gap and increase tightness

---

## Competition Tips

### Before Competition

- ✅ Test on similar surface as competition track
- ✅ Calibrate with competition wheels
- ✅ Practice with fresh batteries (voltage affects speed)
- ✅ Prepare multiple configurations (straight + bonus)
- ✅ Document successful settings
- ✅ Bring laptop with Arduino IDE
- ✅ Have spare USB cable

### During Competition

- ✅ Measure track carefully (distance, slope, surface)
- ✅ Account for environmental factors (temperature, humidity)
- ✅ Start with conservative settings
- ✅ Only attempt bonus if confident
- ✅ Double-check code before each upload
- ✅ Keep calm and methodical

### Strategy

1. **First run:** Straight line, medium distance (8m), medium time (15s)
2. **If successful:** Try more challenging target or bonus curve
3. **If failed:** Adjust trim/speed, retry straight run
4. **Always:** Verify settings match competition requirements

---

## Troubleshooting

### Vehicle doesn't start
- Check battery connection
- Verify code uploaded successfully
- Press GO button (not STOP)
- Check motor enable switch

### Goes wrong direction
- Check motor wiring polarity
- Verify motor driver connections
- Check encoder orientation

### Curves left or right
- Adjust `TRIM_BIAS` in steps of 0.01
- Positive = compensate for left curve
- Negative = compensate for right curve

### Wrong distance
- Verify `WHEEL_DIAMETER_MM` measurement
- Check encoder magnet alignment
- Adjust overshoot compensation

### Wrong time
- Adjust `SPEED_CALIBRATION`
- Check battery voltage (low = slower)
- Verify target time is set correctly

### Misses bonus cans
- Increase `BONUS_CURVE_TIGHTNESS`
- Verify `BONUS_CAN2_OFFSET_MM` matches setup
- Check `WHEELBASE_MM` measurement
- Test with wider gap first

---

## Advanced Customization

### Modifying Waypoints

Edit `generateBonusCurveWaypoints()` to customize the path:

```cpp
void generateBonusCurveWaypoints() {
  numWaypoints = 0;
  
  // Add waypoints: {forward_distance, lateral_offset}
  waypoints[numWaypoints++] = {0, 0};           // Start
  waypoints[numWaypoints++] = {1000, 200};      // Curve out
  waypoints[numWaypoints++] = {4000, 600};      // At Can 2
  waypoints[numWaypoints++] = {4400, 1000};     // At Can 1
  waypoints[numWaypoints++] = {7000, 100};      // Return
  waypoints[numWaypoints++] = {8000, 0};        // End
}
```

### Tuning PID Controller

```cpp
const float PID_KP = 0.020f;  // Increase for stronger correction
const float PID_KI = 0.0002f; // Keep low to prevent windup
const float PID_KD = 0.015f;  // Increase to reduce oscillation
```

### Adjusting Speed Profile

```cpp
const float MIN_SPEED = 0.10f;  // Lower = smoother start
const float MAX_SPEED = 0.75f;  // Higher = faster cruise
```

---

## Technical Specifications

### Sensor Resolution
- **Encoders:** 12-bit (4,096 counts per revolution)
- **Effective resolution:** 16,384 ticks per revolution (with quadrature)
- **Distance precision:** ~0.01mm per tick (with 53mm wheels)

### Control Loop Frequency
- **Main loop:** ~500 Hz (2ms cycle time)
- **PID update:** Every cycle
- **Odometry update:** Every cycle

### Motion Profile
- **Acceleration:** Septic smoothstep (7th-order polynomial)
- **Cruise:** Constant speed
- **Deceleration:** Septic smoothstep (7th-order polynomial)
- **Continuity:** Up to 4th derivative

---

## File Structure

```
RotEV/
├── rotev/
│   └── rotev.ino              # Main control code
├── README.md                   # This file
├── CONFIGURATION_GUIDE.md      # Detailed parameter guide
└── QUICK_REFERENCE.md          # Competition day cheat sheet
```

---

## License

This code is provided for educational purposes for Science Olympiad teams.

---

## Credits

Developed for Science Olympiad Electric Vehicle competition using the Tektite Standard Kit.

**Hardware:** Tektite Robotics  
**Control System:** Custom implementation with multi-sensor fusion and advanced path planning

---

## Support

For questions or issues:
1. Check the [Configuration Guide](CONFIGURATION_GUIDE.md)
2. Review the [Quick Reference](QUICK_REFERENCE.md)
3. Test with straight line mode first
4. Verify all hardware connections
5. Measure vehicle parameters accurately

---

## Version History

**v1.0** - Initial release
- Straight line runs with encoder + IMU fusion
- Bonus curve navigation with waypoint system
- Adaptive speed profiles
- Multi-layer correction system

---

**Good luck at competition! 🏆**
