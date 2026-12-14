# Science Olympiad Electric Vehicle

A precision electric vehicle control system for Science Olympiad competition, featuring:
- **Raspberry Pi Pico 2** (RP2350) microcontroller
- **Dual I2C buses** for independent sensor control
- **PID control** for accurate distance and time targeting
- **Magnetic encoders** for precise odometry
- **IMU** for heading correction
- **Path planning** for bonus can navigation

---

## 📋 Table of Contents

- [Hardware Requirements](#hardware-requirements)
- [Software Requirements](#software-requirements)
- [Wiring Guide](#wiring-guide)
- [Installation](#installation)
- [Configuration](#configuration)
- [Testing](#testing)
- [Usage](#usage)
- [Competition Rules](#competition-rules)
- [Tuning Guide](#tuning-guide)
- [Troubleshooting](#troubleshooting)

---

## 🔧 Hardware Requirements

### Core Components

| Component | Specification | Quantity | Notes |
|-----------|--------------|----------|-------|
| Raspberry Pi Pico 2 | RP2350 | 1 | Microcontroller |
| DRV8871 Motor Driver | 3.6A | 2 | One per motor |
| DC Motors | 500 RPM | 2 | With 1:1 gear ratio |
| AS5600 Encoder | 12-bit magnetic | 2 | One per wheel |
| TCA9548A | I2C Multiplexer | 1 | For dual encoders |
| MPU6050 (GY521) | 6-axis IMU | 1 | Accelerometer + Gyro |
| Wheels | 48mm diameter | 2 | Adjust in config |
| Magnets | 6mm diametric | 2 | For AS5600 encoders |
| Momentary Button | Push button | 1 | Start trigger |
| LED | 5mm | 1 | Status indicator |
| Battery | 7.4V Li-Po 2S | 1 | 2000+ mAh recommended |
| Power Switch | SPST | 1 | For battery control |

### Additional Components

- **PCBs**: 2 stacked boards (custom or perfboard)
- **Resistors**: 220Ω (LED), 2.2kΩ-4.7kΩ (I2C pull-ups)
- **Capacitors**: 100nF, 10µF, 100µF (decoupling)
- **Standoffs**: 10-15mm for PCB stacking
- **Wire**: 22-24 AWG for power, 26-28 AWG for signals
- **Connectors**: JST or Molex for motors/battery

---

## 💻 Software Requirements

### On Your Computer

1. **Python 3.8+** for flashing firmware
2. **Thonny IDE** (recommended) or **mpremote**
3. **MicroPython firmware** for Raspberry Pi Pico 2

### Download Links

- [Thonny IDE](https://thonny.org/)
- [MicroPython for Pico 2](https://micropython.org/download/rp2-pico2/)
- [mpremote tool](https://docs.micropython.org/en/latest/reference/mpremote.html)

---

## 🔌 Wiring Guide

See **[WIRING.md](WIRING.md)** for complete wiring diagrams and pin assignments.

### Quick Reference

```
Raspberry Pi Pico 2 Pin Assignments:
├─ GP0  → I2C0 SDA (Encoders via Multiplexer)
├─ GP1  → I2C0 SCL (Encoders via Multiplexer)
├─ GP2  → I2C1 SDA (IMU)
├─ GP3  → I2C1 SCL (IMU)
├─ GP4  → Motor Left PWM
├─ GP5  → Motor Left Direction
├─ GP6  → Motor Right PWM
├─ GP7  → Motor Right Direction
├─ GP8  → Start Button (with pull-up)
└─ GP9  → Status LED
```

### I2C Device Addresses

- **TCA9548A Multiplexer**: `0x70`
- **AS5600 Encoders** (both): `0x36` (via multiplexer channels 0 and 1)
- **MPU6050 IMU**: `0x68` (AD0=GND) or `0x69` (AD0=VCC)

---

## 📥 Installation

### Step 1: Flash MicroPython

1. Download MicroPython firmware for Pico 2 (`.uf2` file)
2. Hold BOOTSEL button on Pico 2 while connecting USB
3. Drag `.uf2` file to RPI-RP2 drive that appears
4. Pico will reboot with MicroPython installed

### Step 2: Upload Project Files

**Using Thonny:**

1. Open Thonny IDE
2. Select **MicroPython (Raspberry Pi Pico)** interpreter
3. Connect Pico 2 via USB
4. Upload all `.py` files to Pico:
   - `config.py`
   - `main.py`
   - `pid_controller.py`
   - `sensors.py`
   - `motor_driver.py`
   - `path_planner.py`
   - `user_interface.py`
   - `i2c_scan.py` (utility)
   - `test_motors.py` (utility)
   - `test_sensors.py` (utility)

**Using mpremote:**

```bash
# Install mpremote
pip install mpremote

# Upload all files
mpremote connect /dev/ttyACM0 cp config.py :
mpremote connect /dev/ttyACM0 cp main.py :
mpremote connect /dev/ttyACM0 cp pid_controller.py :
mpremote connect /dev/ttyACM0 cp sensors.py :
mpremote connect /dev/ttyACM0 cp motor_driver.py :
mpremote connect /dev/ttyACM0 cp path_planner.py :
mpremote connect /dev/ttyACM0 cp user_interface.py :
mpremote connect /dev/ttyACM0 cp i2c_scan.py :
mpremote connect /dev/ttyACM0 cp test_motors.py :
mpremote connect /dev/ttyACM0 cp test_sensors.py :
```

### Step 3: Verify Installation

Run I2C scanner to verify all devices are connected:

```python
import i2c_scan
i2c_scan.main()
```

Expected output:
```
I2C0: [0x70]  (TCA9548A Multiplexer)
  Channel 0: [0x36]  (Left Encoder)
  Channel 1: [0x36]  (Right Encoder)
I2C1: [0x68]  (MPU6050 IMU)
```

---

## ⚙️ Configuration

Edit `config.py` to customize your vehicle:

### Critical Parameters

```python
# Wheel Parameters (MEASURE ACCURATELY!)
WHEEL_DIAMETER_MM = 48.0  # Your wheel diameter in mm
WHEEL_BASE_MM = 150.0     # Distance between wheel centers

# Motor Direction Correction
MOTOR_L_DIRECTION = 1   # Set to -1 if left motor runs backward
MOTOR_R_DIRECTION = 1   # Set to -1 if right motor runs backward

# Power Limits
MAX_MOTOR_POWER = 0.85  # 0.0 to 1.0 (adjust for speed control)
```

### PID Tuning (Start with defaults, adjust if needed)

```python
# Distance Control PID
PID_DISTANCE_KP = 0.5
PID_DISTANCE_KI = 0.05
PID_DISTANCE_KD = 0.1

# Heading Control PID
PID_HEADING_KP = 1.0
PID_HEADING_KI = 0.0
PID_HEADING_KD = 0.2
```

See [Tuning Guide](#tuning-guide) for detailed PID tuning instructions.

---

## 🧪 Testing

### 1. I2C Device Detection

```python
import i2c_scan
i2c_scan.main()
```

✅ Verify all devices are detected at correct addresses

### 2. Motor Test

```python
import test_motors
test_motors.main()
```

⚠️ **IMPORTANT**: Elevate vehicle off ground before running!

✅ Verify:
- Both motors spin in correct direction
- Forward/reverse work correctly
- No excessive noise or vibration

### 3. Sensor Test

```python
import test_sensors
test_sensors.main()
```

✅ Verify:
- Encoders change values when wheels rotate (0-4095)
- IMU reads ~1g on Z-axis when level
- Gyro reads ~0 when stationary

### 4. Quick Test Run

```python
import main
vehicle = main.ElectricVehicle()
vehicle.calibrate_sensors()

# Manual short test (without UI)
vehicle.target_distance = 1.0  # 1 meter
vehicle.target_time = 2.0      # 2 seconds
vehicle.run_mode = "straight"
vehicle.wait_for_start()
vehicle.execute_run()
```

---

## 🚀 Usage

### Running the Vehicle

1. **Power on** the vehicle
2. **Connect** Pico 2 via USB (for serial console)
3. **Run** main program:

```python
import main
main.main()
```

### Configuration Menu

The program will prompt you for run parameters:

```
CONFIGURE RUN PARAMETERS
========================

Run Mode:
  * 1. straight
    2. bonus
Select [1-2]: 1

Target Distance (7.00m - 10.00m):
  Increments: 0.01m
Enter distance (m) [8.50]: 8.50

Target Time (10.0s - 20.0s):
  Increments: 0.5s
Enter time (s) [15.0]: 15.0

RUN CONFIGURATION SUMMARY
========================
Mode: STRAIGHT
Target Distance: 8.50 m
Target Time: 15.0 s
Average Speed: 0.57 m/s
========================

Proceed with this configuration? (y/n): y
```

### Calibration

After configuration, the vehicle will calibrate automatically:
- **IMU calibration**: Keep vehicle stationary for 2-3 seconds
- **Encoder zeroing**: Encoders reset to zero position
- **Status LED** will blink during calibration

### Starting a Run

1. Place vehicle at start line
2. Press **start button** when ready
3. Vehicle will complete the run automatically
4. Results displayed on serial console

### Bonus Mode

For bonus can navigation:

1. Select **bonus** mode in configuration
2. Enter **target distance** and **time** as normal
3. Enter **bonus gap** width (gap between the two cans)
   - Smaller gap = more challenging but more points
   - Recommended starting gap: 0.5m

The vehicle will:
- Navigate straight until halfway point - 1m
- Execute smooth curve through the can gap
- Return to straight path after halfway point + 1m
- Complete at target distance and time

---

## 📏 Competition Rules

### Distance Requirements
- **Range**: 7.00m to 10.00m
- **Increments**: 0.01m
- **Target**: Hit exact distance as close as possible

### Time Requirements
- **Range**: 10.0s to 20.0s
- **Increments**: 0.5s
- **Target**: Complete as close to target time as possible

### Bonus Curve
- **Location**: Exact halfway point of target distance
- **Can 1**: Placed 1.0m outward from path at halfway point
- **Can 2**: Placed inward from Can 1 (you choose gap width)
- **Scoring**: Narrower gap = more bonus points

### Scoring Tips
- Distance and time accuracy both matter
- Practice at multiple distances and times
- Start with wider bonus gaps, narrow as you improve
- Log results to track performance trends

---

## 🎯 Tuning Guide

### Initial Setup

1. **Measure wheel diameter accurately** using a caliper
2. **Update** `WHEEL_DIAMETER_MM` in `config.py`
3. **Test motor directions** and correct if needed
4. **Verify encoder magnet positions** (0.5-3mm from sensor)

### PID Tuning Process

#### Step 1: Distance Control (Straight Line)

Start with conservative values:
```python
PID_DISTANCE_KP = 0.3
PID_DISTANCE_KI = 0.0
PID_DISTANCE_KD = 0.0
```

Test with 8m in 15s. Observe:
- **Undershoots**: Increase `KP`
- **Overshoots**: Decrease `KP`
- **Slow to reach target**: Increase `KP`
- **Oscillates at end**: Decrease `KP`, add `KD`

Once stable, add integral term for zero steady-state error:
```python
PID_DISTANCE_KI = 0.02  # Start small!
```

#### Step 2: Heading Control (Straight Line)

```python
PID_HEADING_KP = 0.5
PID_HEADING_KI = 0.0
PID_HEADING_KD = 0.1
```

Test straight run. Observe:
- **Veers left/right**: Increase `KP`
- **Oscillates side-to-side**: Decrease `KP`, increase `KD`
- **Gradual drift**: Add small `KI` (0.01)

#### Step 3: Path Following (Bonus Curve)

```python
PID_PATH_KP = 0.8
PID_PATH_KI = 0.0
PID_PATH_KD = 0.15
```

Test with large gap (0.8m) first. Gradually reduce gap width.

### Advanced Tuning

#### Speed Profile Tuning

```python
ACCEL_PHASE_DISTANCE = 0.5  # Distance to reach target speed
DECEL_PHASE_DISTANCE = 0.5  # Distance to decelerate to stop
```

- Increase for smoother starts/stops
- Decrease for quicker response

#### Power Limits

```python
MAX_MOTOR_POWER = 0.85  # Reduce if vehicle is too fast
MIN_MOTOR_POWER = 0.15  # Increase if motors don't start smoothly
```

### Tuning Checklist

- [ ] Wheel diameter measured and set correctly
- [ ] Motor directions corrected
- [ ] Encoders reading correctly
- [ ] Straight line run within ±1cm at 8m
- [ ] Time within ±0.2s at 15s
- [ ] Bonus curve navigates 0.5m gap successfully
- [ ] Consistent performance over 10 runs

---

## 🔍 Troubleshooting

### Vehicle Won't Start

**Problem**: No response when running main.py

**Solutions**:
- Check battery voltage (should be > 7V for 2S Li-Po)
- Verify power switch is ON
- Check VSYS connection to Pico
- Test motors individually with `test_motors.py`

### I2C Devices Not Detected

**Problem**: `i2c_scan.py` doesn't find devices

**Solutions**:
- Check I2C pull-up resistors (2.2kΩ-4.7kΩ to 3.3V)
- Verify SDA/SCL connections
- Check device power (3.3V or 5V depending on module)
- Try slower I2C frequency: `freq=50000`

### Encoders Reading Zero or Not Changing

**Problem**: Encoder values stuck at 0 or don't change

**Solutions**:
- Check magnet position (should be 0.5-3mm from sensor)
- Verify magnet is **diametrically magnetized**
- Check multiplexer channel selection
- Try reading raw angle register manually

### IMU Drifts During Run

**Problem**: Vehicle doesn't go straight

**Solutions**:
- Calibrate IMU before each run
- Keep vehicle stationary during calibration
- Add decoupling capacitor (100nF) near IMU
- Increase `PID_HEADING_KD` to reduce oscillation
- Check IMU mounting (should be secure)

### Distance Inaccurate

**Problem**: Vehicle stops too early or too late

**Solutions**:
- Re-measure wheel diameter accurately
- Verify encoder direction matches wheel rotation
- Check for encoder magnet slip on axle
- Calibrate with known distance (measure 5m, compare)
- Increase `PID_DISTANCE_KP` for more aggressive control

### Time Inaccurate

**Problem**: Run completes too fast or too slow

**Solutions**:
- Tune speed profile (`ACCEL_PHASE_DISTANCE`, `DECEL_PHASE_DISTANCE`)
- Adjust `MAX_MOTOR_POWER` to limit top speed
- Check that battery is fully charged
- Verify motor stall current isn't being reached

### Bonus Curve Hits Cans

**Problem**: Vehicle touches cans during bonus run

**Solutions**:
- Start with wider gap (0.8m)
- Increase `PID_PATH_KP` for tighter following
- Increase `CURVE_RADIUS_M` for smoother curve
- Reduce curve entry speed: `CURVE_ENTRY_SPEED_MPS = 0.6`

### Motor Runs at Full Speed Uncontrollably

**Problem**: Motor ignores PWM commands

**Solutions**:
- Check DRV8871 connections (IN1, IN2)
- Verify PWM frequency is reasonable (1000 Hz)
- Check for short circuit in motor driver
- Test with low power first: `motor.set_power(0.1)`

### Serial Console Shows Errors

**Problem**: Python exceptions during run

**Solutions**:
- Check all required files are uploaded
- Verify no typos in `config.py`
- Run `i2c_scan.py` to verify hardware
- Check for loose connections (vibration)

---

## 📊 Performance Optimization

### Maximizing Accuracy

1. **Measure everything precisely**
   - Wheel diameter with calipers
   - Wheelbase distance
   - Encoder magnet position

2. **Calibrate before every run**
   - IMU drift accumulates
   - Temperature affects sensors

3. **Use consistent battery voltage**
   - Fully charge before competition
   - Test at same voltage as competition

4. **Log and analyze data**
   - Track distance error over multiple runs
   - Identify systematic errors
   - Adjust PID gains accordingly

### Battery Life Tips

- Use efficient motor drivers (DRV8871 is good)
- Limit `MAX_MOTOR_POWER` to 80-85%
- Add sleep delays in main loop if needed
- Turn off debugging output for competition

### Weight Reduction

- Use lightweight chassis materials (balsa, carbon fiber)
- Minimize wire lengths
- Use smaller battery if sufficient
- Remove unnecessary components

---

## 📚 Additional Resources

### Documentation
- [WIRING.md](WIRING.md) - Complete wiring diagrams
- [config.py](../../custom/config.py) - Configuration reference

### Datasheets
- [Raspberry Pi Pico 2 Datasheet](https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf)
- [DRV8871 Motor Driver](https://www.ti.com/lit/ds/symlink/drv8871.pdf)
- [AS5600 Magnetic Encoder](https://ams.com/documents/20143/36005/AS5600_DS000365_5-00.pdf)
- [MPU6050 IMU](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6000-Datasheet1.pdf)
- [TCA9548A I2C Multiplexer](https://www.ti.com/lit/ds/symlink/tca9548a.pdf)

### MicroPython Resources
- [MicroPython Documentation](https://docs.micropython.org/)
- [Pico MicroPython SDK](https://datasheets.raspberrypi.com/pico/raspberry-pi-pico-python-sdk.pdf)

### Science Olympiad
- [Science Olympiad Electric Vehicle Rules](https://www.soinc.org/)

---

## 🤝 Support and Contributions

### Getting Help

If you encounter issues:
1. Check [Troubleshooting](#troubleshooting) section
2. Verify hardware connections with [WIRING.md](WIRING.md)
3. Run diagnostic utilities (`i2c_scan.py`, `test_motors.py`, `test_sensors.py`)

### Tips for Success

1. **Start Simple**: Test with straight runs before attempting bonus curves
2. **Practice**: Run multiple times at each distance/time combination
3. **Document**: Keep notes on PID values that work well
4. **Safety**: Always have a way to quickly stop the vehicle
5. **Competition**: Arrive early to calibrate and practice

---

## 📝 License

This project is provided as-is for educational purposes. Modify and use as needed for Science Olympiad competition.

---

## 🏆 Good Luck!

Remember:
- **Accuracy > Speed** - Hitting exact distance and time is more important than being fast
- **Consistency > Perfection** - Reliable performance beats occasional excellence
- **Test, Tune, Repeat** - Success comes from iterative improvement

**May your runs be straight and your timing be precise!** 🎯🚗💨
