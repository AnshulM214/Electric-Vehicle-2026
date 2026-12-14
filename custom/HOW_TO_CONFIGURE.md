# How to Configure Your Electric Vehicle

## 🎯 Quick Configuration Guide

**No more UI prompts!** Just edit variables at the top of `electric_vehicle.py` in Thonny!

---

## ⚙️ Step-by-Step Configuration

### 1. Open `electric_vehicle.py` in Thonny

### 2. Find the Configuration Section (around line 123):

```python
# ===== RUN PARAMETERS - EDIT THESE IN THONNY! =====
# Change these values and upload to Pico to configure your run
TARGET_DISTANCE_M = 8.50    # Target distance: 7.00 to 10.00 meters
TARGET_TIME_S = 15.0        # Target time: 10.0 to 20.0 seconds
RUN_MODE = "straight"       # Mode: "straight" or "bonus"
BONUS_GAP_M = 0.5           # Bonus gap width (only used in bonus mode)
```

### 3. Edit the Values:

#### For a 9.5m run in 18 seconds (straight):
```python
TARGET_DISTANCE_M = 9.50
TARGET_TIME_S = 18.0
RUN_MODE = "straight"
```

#### For a 8m run in 15 seconds (with bonus curve):
```python
TARGET_DISTANCE_M = 8.00
TARGET_TIME_S = 15.0
RUN_MODE = "bonus"
BONUS_GAP_M = 0.6  # Gap between bonus cans
```

### 4. Save (Ctrl+S or Cmd+S)

### 5. Upload to Pico
- **If saved as `main.py`**: Just power on Pico (auto-runs)
- **If saved as `electric_vehicle.py`**: Run `import electric_vehicle; electric_vehicle.main()`

---

## 🔧 Other Important Settings

### Motor Directions (if motors run backwards):
```python
# Around line 62:
MOTOR_L_DIRECTION = 1   # Change to -1 if left motor backwards
MOTOR_R_DIRECTION = -1  # Change to -1 if right motor backwards
```

### Wheel Size (CRITICAL - measure accurately!):
```python
# Around line 52:
WHEEL_DIAMETER_MM = 48.0  # Your wheel diameter in mm
```

### Speed Limits:
```python
# Around line 97:
MAX_MOTOR_POWER = 1.0   # 0.0 to 1.0 (1.0 = full power)
MIN_MOTOR_POWER = 0.20  # Minimum power to start moving
```

---

## 🚀 Running Your Vehicle

### Method 1: Quick Run
```python
import electric_vehicle
electric_vehicle.main()
```

### Method 2: Auto-run on Boot
Save file as `main.py` - runs automatically when powered on!

---

## 📊 What Changed from Before

### ❌ OLD Way (Interactive UI):
```
Run Mode:
  1. straight
  2. bonus
Select [1-2]: 1

Target Distance (7.00m - 10.00m): 8.50
Target Time (10.0s - 20.0s): 15.0
```

### ✅ NEW Way (Edit Config):
```python
# Edit in Thonny:
TARGET_DISTANCE_M = 8.50
TARGET_TIME_S = 15.0
RUN_MODE = "straight"

# Save, upload, done!
```

**Much faster for competition!**

---

## ⏱️ Time Control Improvements

### Fixed Issues:
- ✅ **Vehicle now reaches target speed faster**
- ✅ **10% speed buffer** to account for accel/decel
- ✅ **Auto-boost** if falling behind schedule
- ✅ **Better PID gains** for aggressive timing
- ✅ **Increased max power** to 100% (was 85%)

### How It Works Now:
1. Calculates **required speed** to hit target time
2. Adds **10% buffer** for safety
3. **Boosts power** if velocity falls below 80% of required
4. **Stops immediately** when target distance reached

---

## 🎯 Competition Workflow

### Before Competition:
1. **Edit Config** with your target distance/time
2. **Save** in Thonny
3. **Upload** to Pico (File → Save to Raspberry Pi Pico)

### At Competition:
1. **Place vehicle** at start line
2. **Press GREEN button** (GP14)
3. Vehicle **calibrates automatically** (keep still!)
4. **Press GREEN again** to start run
5. **Press RED** (GP15) for emergency stop anytime

### After Run:
- **View results** on serial console
- **Change Config** for next run
- **Upload** new settings
- **Repeat!**

---

## 📝 Quick Reference Card

```
=== CONFIGURATION VARIABLES ===
TARGET_DISTANCE_M  = 7.00 to 10.00 (0.01m increments)
TARGET_TIME_S      = 10.0 to 20.0 (0.5s increments)
RUN_MODE          = "straight" or "bonus"
BONUS_GAP_M       = 0.1 to 2.0 (bonus mode only)

=== MOTOR CORRECTIONS ===
MOTOR_L_DIRECTION = 1 or -1
MOTOR_R_DIRECTION = 1 or -1

=== PHYSICAL PARAMETERS ===
WHEEL_DIAMETER_MM = Your wheel size
MAX_MOTOR_POWER   = 0.0 to 1.0

=== PID TUNING (advanced) ===
PID_DISTANCE_KP = 1.0   (higher = faster response)
PID_HEADING_KP  = 1.0   (higher = straighter)
```

---

## 💡 Pro Tips

### For Accurate Timing:
- **Measure wheel diameter** with calipers
- **Fully charge battery** before each run
- **Test at target distance/time** multiple times
- **Adjust MAX_MOTOR_POWER** if too fast/slow

### For Straight Runs:
- Increase `PID_HEADING_KP` if vehicle veers
- Check wheel alignment
- Ensure IMU is level and secure

### For Bonus Curves:
- Start with **wider gaps** (0.8m)
- Gradually **narrow gap** as you improve
- Tune `PID_PATH_KP` for tighter curves

---

## 🔍 Troubleshooting

### Time Still Exceeding:
1. **Check battery voltage** (low battery = slow)
2. **Increase `MAX_MOTOR_POWER`** to 1.0
3. **Verify wheel diameter** is correct
4. **Check for wheel slip** on floor surface

### Distance Inaccurate:
1. **Re-measure wheel diameter**
2. **Check encoder magnets** (0.5-3mm from sensor)
3. **Test encoders** with `test_new_config.py`

### Vehicle Veering:
1. **Calibrate IMU** before each run (keep still!)
2. **Check wheel alignment**
3. **Increase `PID_HEADING_KP`**

---

## ✅ Summary

**Old way:** Interactive prompts every run  
**New way:** Edit config once, run many times

**Benefits:**
- ⚡ **Faster** setup at competition
- 🎯 **More consistent** (no typos in prompts)
- 🔧 **Easier** to fine-tune
- 📝 **Simple** to document your settings

**Your vehicle now has aggressive time control and simple configuration!** 🏆

---

*Last updated: 2026-01-13*
