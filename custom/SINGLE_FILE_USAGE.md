# Single File Usage Guide

You now have **`electric_vehicle.py`** - a complete, single-file implementation of the Science Olympiad Electric Vehicle system!

---

## 📥 Installation (Super Simple!)

### Step 1: Upload to Pico 2

**Using Thonny:**
1. Open Thonny IDE
2. Connect your Raspberry Pi Pico 2 via USB
3. Select: **MicroPython (Raspberry Pi Pico)** interpreter
4. Open `electric_vehicle.py`
5. Click: **File → Save As → Raspberry Pi Pico**
6. Save as: **`main.py`** (so it runs on boot) or **`electric_vehicle.py`**

**Done!** That's the only file you need! 🎉

---

## ▶️ Running the Vehicle

### In Thonny (Connected via USB):

```python
# If saved as electric_vehicle.py:
import electric_vehicle
electric_vehicle.main()

# If saved as main.py, just press the green Run button!
```

### On Standalone Pico (No USB):

If you saved as `main.py`, it will run automatically on power-up!

---

## ⚙️ Configuration

All settings are at the **top of the file** in the `Config` class (starting around line 30).

### Most Important Settings to Change:

```python
class Config:
    # MEASURE YOUR WHEEL DIAMETER ACCURATELY!
    WHEEL_DIAMETER_MM = 48.0  # <-- Change this!
    
    # If motors run backward, change these to -1
    MOTOR_L_DIRECTION = 1   # <-- Change to -1 if left motor backwards
    MOTOR_R_DIRECTION = 1   # <-- Change to -1 if right motor backwards
    
    # Adjust power if too fast/slow
    MAX_MOTOR_POWER = 0.85  # <-- Lower = slower, Higher = faster
    
    # PID Tuning (usually keep defaults)
    PID_DISTANCE_KP = 0.5
    PID_HEADING_KP = 1.0
```

Just edit these values in Thonny and save!

---

## 🧪 Quick Test

### Test 1: Check I2C Devices

Add this function to the file or run in Thonny shell:

```python
def quick_test_i2c():
    from machine import Pin, I2C
    i2c0 = I2C(0, scl=Pin(1), sda=Pin(0), freq=100000)
    i2c1 = I2C(1, scl=Pin(3), sda=Pin(2), freq=100000)
    print(f"I2C0: {[hex(a) for a in i2c0.scan()]}")
    print(f"I2C1: {[hex(a) for a in i2c1.scan()]}")

quick_test_i2c()
```

**Expected:**
```
I2C0: ['0x70']  # TCA9548A Multiplexer
I2C1: ['0x68']  # MPU6050 IMU
```

### Test 2: Quick Run

```python
import electric_vehicle
electric_vehicle.main()
```

Then:
1. Configure: 2.00m in 4.0s (short test)
2. Calibrate (keep still)
3. Press start button
4. Watch it go!

---

## 📖 How to Use During Competition

### 1. Power On & Connect
- Power on vehicle
- Connect USB to laptop with Thonny
- Open `electric_vehicle.py` (or run `main.py`)

### 2. Run the Program
```python
import electric_vehicle
electric_vehicle.main()
```

### 3. Configure Parameters
The program will ask you:
```
Run Mode: 
  1. straight
  2. bonus
Select: 1

Target Distance (7.00m - 10.00m): 8.50
Target Time (10.0s - 20.0s): 15.0
```

### 4. Calibrate
- Keep vehicle completely still
- IMU will calibrate (takes 2-3 seconds)
- Encoders will zero

### 5. Start Run
- Place vehicle at start line
- Press the physical start button
- Vehicle runs automatically
- Results displayed when complete

### 6. Repeat
- Press start button again for another run
- Or press Ctrl+C to reconfigure

---

## 🔧 Troubleshooting

### "Module not found" error
- Make sure file is saved to Pico (not your computer)
- Check filename is exactly `electric_vehicle.py`

### Motors don't move
- Check battery is charged (>7V)
- Verify power switch is ON
- Check wiring to motor drivers

### Motors run backwards
- Change `MOTOR_L_DIRECTION = -1` (or `MOTOR_R_DIRECTION = -1`)
- In the `Config` class at top of file

### I2C devices not found
- Check wiring (see WIRING.md)
- Verify power to sensors (3.3V)
- Check I2C pull-up resistors (2.2kΩ-4.7kΩ)

### Distance inaccurate
- Measure wheel diameter with calipers
- Update `WHEEL_DIAMETER_MM` in Config class
- Re-test

### Vehicle veers left/right
- Make sure IMU is calibrated (keep still during calibration)
- Check wheels are aligned
- Adjust `PID_HEADING_KP` (increase if veers too much)

---

## 🎯 Tuning Tips

All in the `Config` class at the top:

**Too Slow:**
```python
MAX_MOTOR_POWER = 0.95  # Increase from 0.85
```

**Too Fast:**
```python
MAX_MOTOR_POWER = 0.70  # Decrease from 0.85
```

**Overshoots Distance:**
```python
PID_DISTANCE_KP = 0.4  # Decrease from 0.5
```

**Undershoots Distance:**
```python
PID_DISTANCE_KP = 0.6  # Increase from 0.5
```

**Veers Off Course:**
```python
PID_HEADING_KP = 1.5  # Increase from 1.0
```

---

## 📱 Editing in Thonny

### To Modify Settings:
1. Open `electric_vehicle.py` in Thonny
2. Find the `Config` class (around line 30)
3. Edit the values you want to change
4. Save (Ctrl+S or Cmd+S)
5. Run again

### To Add Debug Output:
Change this line in Config:
```python
DEBUG_ENABLED = True   # Shows detailed info during run
DEBUG_ENABLED = False  # Silent mode
```

---

## 🎓 Competition Checklist

**Before Competition:**
- [ ] `electric_vehicle.py` saved as `main.py` on Pico
- [ ] Battery fully charged
- [ ] Wheel diameter measured and set correctly
- [ ] Motor directions tested and corrected
- [ ] Tested at 8m distance, 15s time
- [ ] All wiring secure (check for vibration)

**At Competition:**
- [ ] Laptop with Thonny
- [ ] USB cable
- [ ] Spare battery
- [ ] Copy of `electric_vehicle.py` on laptop
- [ ] Tape measure (to verify competition distance)
- [ ] This guide!

**Before Each Run:**
- [ ] Battery charged
- [ ] Configure distance/time
- [ ] Calibrate (keep still!)
- [ ] Place at start line
- [ ] Press start when ready

---

## 💡 Pro Tips

1. **Name it `main.py`** - Runs automatically on power-up (no USB needed)
2. **Test with USB first** - See debug output, easier to troubleshoot
3. **Calibrate every time** - IMU drift is real
4. **Keep a backup** - Save copy of `electric_vehicle.py` on your computer
5. **Document your changes** - Add comments when you tune PID values
6. **Practice!** - Run 10+ times at each distance to verify consistency

---

## 📚 What's Included in the File?

Everything you need:
- ✅ Configuration (all settings in one place)
- ✅ PID Controllers (3 controllers for distance, heading, path)
- ✅ I2C Multiplexer driver
- ✅ AS5600 Encoder drivers
- ✅ MPU6050 IMU driver
- ✅ DRV8871 Motor drivers
- ✅ Path planner (straight and bonus curves)
- ✅ User interface (console configuration)
- ✅ Main control loop (100Hz)
- ✅ Odometry and navigation
- ✅ Safety features and error handling

**All in 1 file = Easy to manage! 🎉**

---

## 🆘 Need Help?

1. Check **WIRING.md** for connection diagrams
2. Check **README.md** for detailed documentation
3. Try running the separate test utilities (if you uploaded them):
   - `i2c_scan.py` - Check I2C devices
   - `test_motors.py` - Test motors
   - `test_sensors.py` - Test sensors

---

## ✅ You're Ready!

With just this **one file**, you have a complete Science Olympiad Electric Vehicle controller!

**Good luck with your competition! 🏆**

---

*Single file version - January 2026*
