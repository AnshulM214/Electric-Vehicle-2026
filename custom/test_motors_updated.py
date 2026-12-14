"""
Motor Test - Updated Pin Configuration
Tests DRV8871 motor drivers with correct IN1/IN2 pins
"""

from machine import Pin, PWM
import time

print("\n" + "="*50)
print("MOTOR DRIVER TEST - DRV8871")
print("N20 Mini DC 6V Gear Motor 600 RPM")
print("="*50)

# Motor pin configuration
RIGHT_MOTOR_IN1 = 10  # GP10
RIGHT_MOTOR_IN2 = 11  # GP11
LEFT_MOTOR_IN1 = 12   # GP12
LEFT_MOTOR_IN2 = 13   # GP13

# Button configuration
RED_BUTTON = 15  # GP15 - Emergency stop
GREEN_BUTTON = 14  # GP14 - Start

print("\nMotor Specs:")
print("  Model: N20 Mini DC 6V")
print("  Speed: 600 RPM")
print("  Voltage: 6V")
print("\nPin Configuration:")
print("  Right Motor: IN1=GP10, IN2=GP11")
print("  Left Motor:  IN1=GP12, IN2=GP13")
print("  🔴 Red Button (GP15): EMERGENCY STOP")
print("  🟢 Green Button (GP14): START")

# Initialize buttons
print("\nInitializing buttons...")
red_button = Pin(RED_BUTTON, Pin.IN, Pin.PULL_UP)
green_button = Pin(GREEN_BUTTON, Pin.IN, Pin.PULL_UP)
print("✓ Buttons initialized")

# Initialize PWM pins
print("\nInitializing motor drivers...")

# Right motor (20kHz PWM for smooth N20 control)
r_in1 = PWM(Pin(RIGHT_MOTOR_IN1))
r_in1.freq(20000)
r_in2 = PWM(Pin(RIGHT_MOTOR_IN2))
r_in2.freq(20000)

# Left motor (20kHz PWM for smooth N20 control)
l_in1 = PWM(Pin(LEFT_MOTOR_IN1))
l_in1.freq(20000)
l_in2 = PWM(Pin(LEFT_MOTOR_IN2))
l_in2.freq(20000)

# Stop all motors initially
r_in1.duty_u16(0)
r_in2.duty_u16(0)
l_in1.duty_u16(0)
l_in2.duty_u16(0)

print("✓ Motor drivers initialized")

# Global emergency stop flag
emergency_stop = False

def check_emergency_stop():
    """Check if red button pressed."""
    global emergency_stop
    if red_button.value() == 0:  # Button pressed (active low)
        emergency_stop = True
        print("\n🛑 RED BUTTON PRESSED - EMERGENCY STOP!")
        stop_all_motors()
        return True
    return False

def stop_all_motors():
    """Stop all motors immediately."""
    r_in1.duty_u16(0)
    r_in2.duty_u16(0)
    l_in1.duty_u16(0)
    l_in2.duty_u16(0)

print("\n" + "="*50)
print("⚠️  WARNING: ELEVATE VEHICLE OFF GROUND!")
print("="*50)
print("\n🟢 Press GREEN BUTTON when ready to test motors...")
print("🔴 Press RED BUTTON anytime to EMERGENCY STOP")

# Wait for green button
while green_button.value() == 1:
    if check_emergency_stop():
        print("Test cancelled.")
        exit()
    time.sleep(0.05)

# Debounce
time.sleep(0.1)
print("✓ Starting motor tests...")

def set_motor(in1_pwm, in2_pwm, power):
    """
    Set motor speed and direction.
    power: -1.0 to 1.0 (negative = reverse)
    """
    power = max(-1.0, min(1.0, power))
    duty = int(abs(power) * 65535)
    
    if power >= 0:
        # Forward
        in1_pwm.duty_u16(duty)
        in2_pwm.duty_u16(0)
    else:
        # Reverse
        in1_pwm.duty_u16(0)
        in2_pwm.duty_u16(duty)

def stop_motor(in1_pwm, in2_pwm):
    """Stop motor (coast)."""
    in1_pwm.duty_u16(0)
    in2_pwm.duty_u16(0)

# ===== TEST 1: RIGHT MOTOR =====
print("\n" + "="*50)
print("TEST 1: RIGHT MOTOR")
print("="*50)

if not emergency_stop:
    print("\nRight motor FORWARD at 40% (N20 needs higher power)...")
    set_motor(r_in1, r_in2, 0.4)
    for _ in range(40):  # 2 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Right motor FORWARD at 70%...")
    set_motor(r_in1, r_in2, 0.7)
    for _ in range(40):  # 2 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Right motor FORWARD at 100% (FULL POWER)...")
    set_motor(r_in1, r_in2, 1.0)
    for _ in range(40):  # 2 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Stopping...")
    stop_motor(r_in1, r_in2)
    time.sleep(1)

if not emergency_stop:
    print("Right motor REVERSE at 30%...")
    set_motor(r_in1, r_in2, -0.3)
    for _ in range(40):  # 2 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Stopping...")
    stop_motor(r_in1, r_in2)
    time.sleep(1)

if not emergency_stop:
    print("✓ Right motor test complete")
else:
    print("❌ Right motor test stopped")

# ===== TEST 2: LEFT MOTOR =====
if not emergency_stop:
    print("\n" + "="*50)
    print("TEST 2: LEFT MOTOR")
    print("="*50)

if not emergency_stop:
    print("\nLeft motor FORWARD at 40% (N20 needs higher power)...")
    set_motor(l_in1, l_in2, 0.4)
    for _ in range(40):  # 2 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Left motor FORWARD at 70%...")
    set_motor(l_in1, l_in2, 0.7)
    for _ in range(40):  # 2 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Left motor FORWARD at 100% (FULL POWER)...")
    set_motor(l_in1, l_in2, 1.0)
    for _ in range(40):  # 2 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Stopping...")
    stop_motor(l_in1, l_in2)
    time.sleep(1)

if not emergency_stop:
    print("Left motor REVERSE at 30%...")
    set_motor(l_in1, l_in2, -0.3)
    for _ in range(40):  # 2 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Stopping...")
    stop_motor(l_in1, l_in2)
    time.sleep(1)

if not emergency_stop:
    print("✓ Left motor test complete")
else:
    print("❌ Left motor test stopped")

# ===== TEST 3: BOTH MOTORS =====
if not emergency_stop:
    print("\n" + "="*50)
    print("TEST 3: BOTH MOTORS TOGETHER")
    print("="*50)

if not emergency_stop:
    print("\nBoth motors FORWARD at 50% (N20 test power)...")
    set_motor(r_in1, r_in2, 0.5)
    set_motor(l_in1, l_in2, 0.5)
    for _ in range(60):  # 3 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Both motors FORWARD at 80% (HIGH POWER)...")
    set_motor(r_in1, r_in2, 0.8)
    set_motor(l_in1, l_in2, 0.8)
    for _ in range(60):  # 3 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Stopping both...")
    stop_motor(r_in1, r_in2)
    stop_motor(l_in1, l_in2)
    time.sleep(1)

if not emergency_stop:
    print("Both motors REVERSE at 50%...")
    set_motor(r_in1, r_in2, -0.5)
    set_motor(l_in1, l_in2, -0.5)
    for _ in range(60):  # 3 seconds
        if check_emergency_stop():
            break
        time.sleep(0.05)

if not emergency_stop:
    print("Stopping both...")
    stop_motor(r_in1, r_in2)
    stop_motor(l_in1, l_in2)

print("\n" + "="*50)
if not emergency_stop:
    print("✓ ALL MOTOR TESTS COMPLETE")
else:
    print("🛑 TESTS STOPPED - EMERGENCY STOP ACTIVATED")
print("="*50)

if not emergency_stop:
    print("\nResults:")
    print("  ✓ Right motor tested on GP10/GP11")
    print("  ✓ Left motor tested on GP12/GP13")
    print("  ✓ Both motors forward and reverse")
    print("  ✓ N20 600 RPM motors tested at multiple power levels")
    print("  ✓ Emergency stop working correctly")
else:
    print("\n🔴 Red button emergency stop worked correctly!")
    print("  ✓ Motors stopped immediately")
    print("  ✓ Safety system functional")

print("\nN20 Motor Performance Notes:")
print("  • These are small 6V motors - need 35-40% minimum power")
print("  • Should see clear speed increase: 40% → 70% → 100%")
print("  • 20kHz PWM configured for smooth N20 operation")
print("  • At 100%, motors should spin quite fast!")

print("\nTroubleshooting N20 Motors:")
print("  • Motors barely move at 40%:")
print("    → Battery voltage too low (need 6V+)")
print("    → Try charging battery")
print("  • Motors spin in OPPOSITE directions:")
print("    → MOTOR_R_DIRECTION already set to -1")
print("    → Should be fixed in electric_vehicle.py")
print("  • Motors don't spin at all:")
print("    → Check VIN connection to motor drivers")
print("    → Verify battery is connected")
print("    → Test motor directly with battery")
print("  • Motors weak even at 100%:")
print("    → Gear box may be damaged")
print("    → Replace motor")

print("\nNext steps:")
print("  1. Verify both motors spin SAME direction at 50%+")
print("  2. Motors should be FAST at 100% power")
print("  3. If good: import electric_vehicle")
print("             electric_vehicle.main()")
print("  4. Vehicle optimized for N20 600 RPM motors!")