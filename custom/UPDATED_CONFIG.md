# Updated Configuration - No Multiplexer! 🎉

**Date:** 2026-01-13  
**Status:** Updated with tested working configuration

---

## ✅ What Changed

Your `electric_vehicle.py` has been updated to match your **tested and working** sample code!

### Key Improvements:

1. **❌ Removed I2C Multiplexer (TCA9548A)**
   - Simpler hardware setup
   - Fewer points of failure
   - One less component to debug

2. **✅ Dual I2C Bus Configuration**
   ```
   I2C0 (GP0/GP1) → Left Encoder (0x36) ONLY
   I2C1 (GP2/GP3) → Right Encoder (0x36) + MPU6050 (0x68)
   ```

3. **⚡ Faster I2C Speed**
   - Changed from 100kHz to **400kHz** (your tested speed)
   - Faster sensor reads = better control

4. **🎯 Better Encoder Reading**
   - Uses register **0x0E** (filtered angle) instead of 0x0C
   - Improved wrap-around detection (2048 threshold)
   - More reliable tick counting

5. **🔇 Gyro Noise Gate**
   - Filters out small gyro drift
   - Cleaner heading data

---

## 🔌 Updated Wiring

### No Changes Needed to Physical Wiring!

Your current wiring already works:

```
Left Encoder:
  SDA → GP0 (I2C0 SDA)
  SCL → GP1 (I2C0 SCL)
  VCC → 3.3V or 5V
  GND → GND

Right Encoder:
  SDA → GP2 (I2C1 SDA)
  SCL → GP3 (I2C1 SCL)
  VCC → 3.3V or 5V
  GND → GND

MPU6050 IMU:
  SDA → GP2 (I2C1 SDA) ← Shares bus with right encoder
  SCL → GP3 (I2C1 SCL) ← Shares bus with right encoder
  VCC → 3.3V
  GND → GND
```

**Important:** No multiplexer needed! The encoders can share address 0x36 because they're on separate I2C buses.

---

## 🧪 Testing the Update

### Quick Test Script

Upload and run `test_new_config.py`:

```python
import test_new_config
```

**Expected Output:**
```
I2C0 devices: ['0x36']
I2C1 devices: ['0x36', '0x68']
L Ticks: changing values
R Ticks: changing values
✓ MPU6050 initialized
```

### Full System Test

```python
import electric_vehicle
electric_vehicle.main()
```

Configure a short test run:
- Distance: 2.00m
- Time: 4.0s
- Mode: straight

---

## 📋 What You DON'T Need Anymore

### Hardware:
- ❌ TCA9548A I2C Multiplexer
- ❌ Multiplexer wiring
- ❌ Extra I2C pull-up resistors for multiplexer

### Software:
- ❌ Multiplexer configuration
- ❌ Channel selection code
- ❌ Multiplexer delays

---

## 🎯 Benefits of This Update

### 1. **Simpler Hardware**
- Fewer components
- Less wiring complexity
- Lower cost

### 2. **More Reliable**
- Direct I2C connections
- No multiplexer switching delays
- Fewer failure points

### 3. **Faster**
- 400kHz I2C (4x faster than before)
- No multiplexer channel switching overhead
- Better control loop performance

### 4. **Easier Debugging**
- Can test each I2C bus independently
- Clearer error messages
- Simpler troubleshooting

---

## 🔧 Configuration Settings

All in the `Config` class at the top of `electric_vehicle.py`:

```python
class Config:
    # I2C Configuration (TESTED AND WORKING)
    I2C_FREQUENCY = 400000  # 400kHz
    I2C_ENCODER_ADDR = 0x36
    I2C_IMU_ADDR = 0x68
    
    # Pin assignments (no changes)
    PIN_I2C0_SDA = 0  # Left Encoder
    PIN_I2C0_SCL = 1  # Left Encoder
    PIN_I2C1_SDA = 2  # Right Encoder + IMU
    PIN_I2C1_SCL = 3  # Right Encoder + IMU
    
    # Still need to adjust these for your vehicle:
    WHEEL_DIAMETER_MM = 48.0  # Measure accurately!
    MOTOR_L_DIRECTION = 1     # Change to -1 if backwards
    MOTOR_R_DIRECTION = 1     # Change to -1 if backwards
```

---

## 🚀 Running Your Vehicle

No changes to the usage! Everything works the same:

### 1. Upload Files
- `electric_vehicle.py` → Save as `main.py` on Pico 2

### 2. Run
```python
import electric_vehicle
electric_vehicle.main()
```

### 3. Configure
- Enter distance (7.00-10.00m)
- Enter time (10.0-20.0s)
- Choose mode (straight/bonus)

### 4. Calibrate & Run
- Keep still during calibration
- Press start button
- Vehicle runs!

---

## 📊 Expected I2C Scan Results

Run this to verify your setup:

```python
from machine import Pin, I2C

i2c0 = I2C(0, sda=Pin(0), scl=Pin(1), freq=400000)
i2c1 = I2C(1, sda=Pin(2), scl=Pin(3), freq=400000)

print(f"I2C0: {[hex(a) for a in i2c0.scan()]}")
print(f"I2C1: {[hex(a) for a in i2c1.scan()]}")
```

**Should show:**
```
I2C0: ['0x36']          ← Left Encoder
I2C1: ['0x36', '0x68']  ← Right Encoder + IMU
```

---

## ⚠️ Troubleshooting

### I2C0 shows no devices
- Check left encoder wiring to GP0/GP1
- Verify power to left encoder
- Check magnet position (0.5-3mm from sensor)

### I2C1 shows only 0x36 (no 0x68)
- Check MPU6050 wiring to GP2/GP3
- Verify 3.3V power to IMU
- Check AD0 pin on MPU6050 (should be GND for 0x68)

### I2C1 shows only 0x68 (no 0x36)
- Check right encoder wiring to GP2/GP3
- Verify power to right encoder
- Check magnet position

### Encoders not counting
- Rotate wheels slowly - values should change
- Check magnet polarity (diametrically magnetized)
- Verify using register 0x0E (code now uses this)

---

## 💡 What's the Same

These features haven't changed:
- ✅ All PID controllers
- ✅ Path planning (straight and bonus modes)
- ✅ Motor control
- ✅ User interface
- ✅ Competition parameters
- ✅ Safety features
- ✅ All functionality!

Only the encoder interface was improved!

---

## 📚 Documentation

- **electric_vehicle.py** - Main code (updated)
- **SINGLE_FILE_USAGE.md** - How to use the single file
- **README.md** - Complete documentation
- **WIRING.md** - Wiring diagrams (multiplexer section now optional)
- **test_new_config.py** - Quick hardware test

---

## ✅ Summary

**You now have:**
- ✅ Simpler hardware (no multiplexer)
- ✅ Tested and working I2C configuration
- ✅ Faster sensor reading (400kHz)
- ✅ Better encoder reliability
- ✅ All the same features as before

**Your working sample code is now integrated into the full system!**

---

## 🎯 Next Steps

1. **Test the hardware:**
   ```python
   import test_new_config
   ```

2. **Run a test:**
   ```python
   import electric_vehicle
   electric_vehicle.main()
   ```

3. **Tune if needed:**
   - Adjust `WHEEL_DIAMETER_MM`
   - Fix motor directions
   - Tune PID if necessary

4. **Competition ready!** 🏆

---

*Updated: 2026-01-13 - Based on your tested working configuration*
