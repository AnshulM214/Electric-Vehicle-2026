# Quick Start Guide

Get your Science Olympiad Electric Vehicle running in 30 minutes!

---

## ⚡ Prerequisites

- [ ] Hardware assembled (see WIRING.md)
- [ ] MicroPython installed on Pico 2
- [ ] All Python files uploaded to Pico 2
- [ ] Battery charged
- [ ] USB cable connected to Pico for serial console

---

## 🚀 Quick Setup (5 Steps)

### Step 1: Test I2C Connections (2 min)

```python
import i2c_scan
i2c_scan.main()
```

**Expected Output:**
```
I2C0: [0x70]
  Channel 0: [0x36]  <- Left Encoder
  Channel 1: [0x36]  <- Right Encoder
I2C1: [0x68]         <- IMU
```

✅ If all devices found, proceed to Step 2  
❌ If missing devices, check wiring and power

---

### Step 2: Test Motors (3 min)

⚠️ **IMPORTANT**: Elevate vehicle off ground!

```python
import test_motors
test_motors.main()
```

**Watch for:**
- Both motors should spin
- Check if directions are correct (both forward, both reverse)

**If motors spin in wrong direction:**
1. Note which motor is wrong
2. Edit `config.py`:
   ```python
   MOTOR_L_DIRECTION = -1  # Flip this if left motor wrong
   MOTOR_R_DIRECTION = -1  # Flip this if right motor wrong
   ```
3. Retest

---

### Step 3: Test Sensors (2 min)

```python
import test_sensors
test_sensors.main()
```

**Verify:**
- Encoder values change when wheels rotate (0-4095)
- IMU shows ~1g on Z-axis when level
- Gyro ~0 when stationary

---

### Step 4: Calibrate Wheel Diameter (10 min)

**Option A - Quick (Measure with calipers):**
1. Measure wheel diameter in mm
2. Edit `config.py`:
   ```python
   WHEEL_DIAMETER_MM = 48.0  # Your measurement
   ```

**Option B - Accurate (Measure actual travel):**
```python
import calibrate
calibrate.main()
# Select: 2. Wheel Diameter Calibration
# Follow instructions
```

---

### Step 5: First Test Run (5 min)

```python
import main
main.main()
```

**Configuration Menu:**
```
Run Mode: 1 (straight)
Distance: 2.00 m  (short test first!)
Time: 4.0 s
```

1. Place vehicle at start
2. Press start button when ready
3. Watch it go!

**Evaluate:**
- Does it go roughly 2 meters?
- Does it take roughly 4 seconds?
- Does it go straight?

✅ If yes → You're ready for competition distances!  
⚠️ If distance off by >10% → Re-calibrate wheel diameter  
⚠️ If veers left/right → Check wheel alignment, IMU calibration

---

## 🎯 Competition Setup

### Before Each Run

1. **Charge battery fully**
2. **Place on start line**
3. **Run main program**:
   ```python
   import main
   main.main()
   ```
4. **Configure target** (e.g., 8.50m in 15.0s)
5. **Calibrate** (keep still during IMU calibration)
6. **Press start button** when ready

### Practice Runs

Test these common scenarios:
- 7.00 m in 15.0 s
- 8.00 m in 15.0 s
- 8.50 m in 15.0 s
- 9.00 m in 16.0 s
- 10.00 m in 20.0 s

**Goal**: Within ±1cm distance, ±0.2s time

---

## 🔧 Quick Troubleshooting

### Vehicle doesn't move
- Check battery voltage (should be >7V)
- Check power switch
- Run motor test again

### Distance inaccurate
- Re-measure wheel diameter
- Check for wheel slippage
- Verify encoders read changing values

### Time inaccurate  
- Check battery charge (low battery = slower)
- Adjust `MAX_MOTOR_POWER` in config.py

### Vehicle veers left/right
- Calibrate IMU before each run
- Check wheel alignment
- Verify both encoders working

### Encoders read zero
- Check magnet position (0.5-3mm from sensor)
- Verify magnet is diametrically magnetized
- Run `i2c_scan.py` to verify detection

---

## 📈 Tuning for Competition

Start with defaults, then adjust only if needed:

**If overshoots distance:**
```python
PID_DISTANCE_KP = 0.4  # Reduce from 0.5
```

**If undershoots distance:**
```python
PID_DISTANCE_KP = 0.6  # Increase from 0.5
```

**If veers off course:**
```python
PID_HEADING_KP = 1.5  # Increase from 1.0
```

**If too slow/fast:**
```python
MAX_MOTOR_POWER = 0.7  # Reduce from 0.85 (slower)
MAX_MOTOR_POWER = 0.95 # Increase from 0.85 (faster)
```

---

## 🏆 Competition Day Checklist

**Bring:**
- [ ] Fully charged battery
- [ ] Spare battery
- [ ] USB cable
- [ ] Laptop with Thonny
- [ ] Tape measure
- [ ] Screwdriver set
- [ ] Wire strippers
- [ ] Spare fuses/connectors
- [ ] Multimeter
- [ ] This documentation

**At Competition:**
- [ ] Arrive early
- [ ] Test on practice track
- [ ] Calibrate with official distance
- [ ] Practice at competition distances
- [ ] Log results
- [ ] Keep battery charged between runs

---

## 💡 Pro Tips

1. **Calibrate before every run** - IMU drift is real
2. **Use same battery** - Voltage affects speed
3. **Practice pressure** - Test with timers/observers
4. **Log everything** - Track what works
5. **Start conservative** - Use wider bonus gaps initially
6. **Check connections** - Vibration loosens things
7. **Bring backups** - Extra wires, connectors, etc.

---

## 🆘 Need Help?

1. Check [Troubleshooting](README.md#troubleshooting) in README
2. Review [WIRING.md](WIRING.md) for connection issues
3. Run diagnostic scripts (`i2c_scan.py`, `test_motors.py`, `test_sensors.py`)

---

## 🎓 Next Steps

Once basic runs work:

1. **Try bonus mode** - Start with 0.8m gap
2. **Fine-tune PID** - Optimize for your vehicle
3. **Practice variety** - All distances and times
4. **Track results** - Find patterns in errors
5. **Optimize weight** - Lighter = more efficient

---

## ✅ Quick Start Complete!

You should now have:
- ✅ All devices detected
- ✅ Motors working correctly
- ✅ Sensors reading properly
- ✅ Vehicle completing test runs
- ✅ Ready for competition practice!

**Good luck with your competition! 🏆**

---

*For detailed information, see [README.md](README.md) and [WIRING.md](WIRING.md)*
