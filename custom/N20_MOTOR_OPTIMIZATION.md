# N20 Motor Optimization Guide

## 🔧 Motor Specifications

**Model**: Bemonoc N20 Mini DC 6V Gear Motor  
**Speed**: 600 RPM  
**Voltage**: 6V rated  
**Type**: Geared DC motor with metal gearbox

---

## ⚡ What Changed for N20 Motors

### 1. **Motor Specifications Updated**
```python
MOTOR_MAX_RPM = 600  # Updated from 500 to 600 RPM
MOTOR_VOLTAGE = 6.0  # Added voltage spec
PWM_FREQUENCY = 20000  # Increased from 1000 Hz to 20 kHz
```

**Why**: N20 motors respond better to high-frequency PWM (20kHz is above human hearing and provides smoother control)

### 2. **Power Limits Increased**
```python
MAX_MOTOR_POWER = 1.0   # Full power (100%)
MIN_MOTOR_POWER = 0.35  # Increased from 0.20 to 0.35
```

**Why**: 
- N20 motors are small and need higher minimum power to overcome static friction
- ~35% is the threshold where N20 motors start moving reliably
- Full 100% power needed to achieve required speeds

### 3. **PID Gains Made More Aggressive**
```python
# Distance PID
PID_DISTANCE_KP = 1.5   # Increased from 1.0
PID_DISTANCE_KI = 0.15  # Increased from 0.1
PID_DISTANCE_KD = 0.3   # Increased from 0.2

# Speed PID
PID_SPEED_KP = 1.2      # Increased from 0.8
```

**Why**: Small motors need more aggressive control to compensate for lower torque

### 4. **Acceleration Phases Reduced**
```python
ACCEL_PHASE_DISTANCE = 0.3  # Reduced from 0.5m
DECEL_PHASE_DISTANCE = 0.3  # Reduced from 0.5m
```

**Why**: N20 motors need to get to speed quickly - can't waste time in slow acceleration

### 5. **Speed Buffer Increased**
```python
# In calculate_target_speed():
target_speed = target_speed * 1.2  # 20% buffer (was 10%)
```

**Why**: N20 motors are slower to respond, need more buffer to hit timing targets

### 6. **Aggressive Power Boosting**
```python
# In run_straight():
if self.velocity < required_speed * 0.75:  # If 25%+ too slow
    base_power += 0.2  # Large boost
elif self.velocity < required_speed * 0.9:  # If slightly slow
    base_power += 0.1  # Moderate boost
```

**Why**: Aggressively boost power if falling behind to compensate for low torque

### 7. **Minimum Power Enforcement**
```python
# Ensure motors always get enough power to move
if base_power > 0 and base_power < Config.MIN_MOTOR_POWER:
    base_power = Config.MIN_MOTOR_POWER
```

**Why**: Never let N20 motors drop below threshold where they stall

---

## 🧪 Motor Test Updates

### Test Power Levels Changed:
```python
# OLD (too conservative for N20):
30%, 60%

# NEW (appropriate for N20):
40%, 70%, 100%
```

### Added Full Power Test:
- Tests motors at **100% power**
- Should see **noticeable speed** at full power
- If not fast at 100%, motor/battery issue

---

## 🎯 Expected Performance

### At Different Power Levels:

| Power | Expected Behavior |
|-------|------------------|
| 0-34% | Motor stalls or barely moves |
| 35-40% | Motor starts reliably |
| 50-70% | Moderate speed |
| 80-100% | Fast speed (full RPM) |

### Timing:
- Vehicle should complete 7m run in ~15s
- More aggressive control compensates for small motors
- Higher speeds maintained throughout run

---

## ⚙️ Key Configuration Settings

### In `electric_vehicle.py` Config class:

```python
# === MOTOR SPECS ===
MOTOR_MAX_RPM = 600
PWM_FREQUENCY = 20000

# === POWER LIMITS ===
MAX_MOTOR_POWER = 1.0    # Use full power!
MIN_MOTOR_POWER = 0.35   # Don't go below 35%

# === AGGRESSIVE PID ===
PID_DISTANCE_KP = 1.5    # Very responsive
PID_SPEED_KP = 1.2       # Fast speed tracking

# === QUICK ACCEL ===
ACCEL_PHASE_DISTANCE = 0.3  # Get to speed fast
DECEL_PHASE_DISTANCE = 0.3  # Stop quickly
```

---

## 🔋 Battery Requirements

### For N20 6V Motors:
- **Minimum**: 6V (motors rated voltage)
- **Recommended**: 7.4V (2S Li-Po)
- **Maximum**: 8.4V (fully charged 2S Li-Po)

### Signs of Low Battery:
- Motors barely move at 40%
- Vehicle is very slow
- Can't reach target distance in time
- **Solution**: Charge or replace battery

---

## 🧪 Testing Your N20 Motors

### Test 1: Basic Motor Test
```python
import test_motors_updated
```

**What to expect:**
- ✅ Motors start moving around 40%
- ✅ Clear speed difference: 40% → 70% → 100%
- ✅ Motors FAST at 100% power
- ✅ Both motors spin same direction at 50%+

**Red flags:**
- ❌ Motors don't move at 40% → Battery low
- ❌ No speed change 40%→100% → Motor/driver issue
- ❌ Motors spin opposite directions → Wiring issue (should be fixed)

### Test 2: Full System Test
```python
import electric_vehicle
electric_vehicle.main()
```

**Configuration for testing:**
```python
TARGET_DISTANCE_M = 2.0  # Short test
TARGET_TIME_S = 4.0      # Quick test
RUN_MODE = "straight"
```

**What to expect:**
- ✅ Vehicle reaches 2m in ~4 seconds
- ✅ Goes straight (IMU compensation)
- ✅ Motors run at high power (60-100%)
- ✅ Stops at target distance

---

## 🐛 Troubleshooting N20 Motors

### Problem: Motors barely move
**Causes:**
- Battery voltage < 6V
- Loose motor connections
- Damaged gear box

**Solutions:**
1. Check battery voltage with multimeter
2. Charge/replace battery
3. Verify all motor connections tight
4. Test motor directly with battery

### Problem: Vehicle too slow to hit time target
**Causes:**
- Battery undervoltage
- N20 motors insufficient for vehicle weight
- Wheel slip on surface

**Solutions:**
1. Fully charge battery (7.4V+)
2. Reduce vehicle weight
3. Use grippier wheels
4. Increase `PID_DISTANCE_KP` to 2.0 for even more aggression

### Problem: Motors overheat
**Causes:**
- Running at 100% power continuously
- Stalling under load
- Insufficient cooling

**Solutions:**
1. Reduce `MAX_MOTOR_POWER` to 0.9
2. Add heat sinks to motor drivers
3. Ensure vehicle isn't too heavy
4. Check for binding in drivetrain

### Problem: Timing still exceeds target
**Causes:**
- Vehicle too heavy for N20 motors
- Battery voltage dropping during run
- Wheel diameter incorrect

**Solutions:**
1. **Reduce weight** - critical for N20 motors
2. Use **fresh battery** for each run
3. Re-measure `WHEEL_DIAMETER_MM` accurately
4. Increase to 2S Li-Po (7.4V) if using AA batteries

---

## 💡 Optimization Tips for N20 Motors

### 1. **Weight is Critical**
- N20 motors have low torque
- Keep vehicle as light as possible
- Remove unnecessary components
- Use lightweight materials (balsa, carbon fiber)

### 2. **Battery Voltage Matters**
- Fresh 2S Li-Po (7.4-8.4V) gives best performance
- Voltage drop during run affects speed
- Have multiple charged batteries ready

### 3. **Wheel Size**
- Smaller wheels = higher torque, lower speed
- Larger wheels = lower torque, higher speed
- 48mm seems reasonable for N20 motors
- Test different sizes if available

### 4. **Gearing**
- Current: 1:1 (direct drive)
- Consider adding reduction gearing for more torque
- 2:1 or 3:1 reduction would help at cost of speed

### 5. **Surface Matters**
- Smooth surface = better (less friction)
- Grippy wheels help prevent slip
- Clean wheels before each run

---

## 📊 Performance Expectations

### Realistic Targets with N20 Motors:

| Distance | Time | Feasible? | Notes |
|----------|------|-----------|-------|
| 7m | 10s | Maybe | Need perfect conditions |
| 7m | 15s | ✅ Yes | Good target |
| 8.5m | 15s | ✅ Yes | Should work |
| 10m | 20s | ✅ Yes | Conservative |
| 10m | 10s | ❌ No | Too fast for N20 |

### If Timing Consistently Fails:
1. **Reduce target distance** temporarily to test
2. **Increase target time** to achievable level
3. **Check battery** is fully charged
4. **Reduce vehicle weight**
5. Consider **upgrading motors** if N20 insufficient

---

## 🔄 Alternative Motors

### If N20 Motors Insufficient:

**Upgrade Options:**
1. **N20 with higher RPM** (1000 RPM models available)
2. **Larger motors** (300-series, higher torque)
3. **Brushless motors** (more efficient, more power)
4. **Add gearing** (2:1 or 3:1 reduction for more torque)

**Keep N20 if:**
- Vehicle is very lightweight
- Timing requirements reasonable (>12s)
- Battery voltage adequate (7.4V+)

---

## ✅ Summary

**Changes Made:**
- ✅ Updated motor specs to N20 600 RPM
- ✅ Increased PWM frequency to 20kHz
- ✅ Raised minimum power to 35%
- ✅ Made PID control more aggressive
- ✅ Reduced acceleration phases
- ✅ Added power boosting logic
- ✅ Increased speed buffer to 20%

**Result:**
- **More aggressive control** for small motors
- **Higher power output** throughout run
- **Better timing** by compensating for low torque
- **Optimized** for N20 motor characteristics

**Your vehicle is now tuned for N20 600 RPM motors!** 🏎️💨

---

*Last updated: 2026-01-13 - Optimized for Bemonoc N20 6V 600 RPM*
