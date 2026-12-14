"""
Button Test - Green (Start) and Red (Stop)
Quick test for the two-button configuration
"""

from machine import Pin
import time

print("\n" + "="*50)
print("BUTTON TEST")
print("="*50)

# Initialize buttons
green_button = Pin(14, Pin.IN, Pin.PULL_UP)  # GP14 - Green/Start
red_button = Pin(15, Pin.IN, Pin.PULL_UP)    # GP15 - Red/Stop
led = Pin(9, Pin.OUT)                        # GP9 - Status LED

print("\nButtons initialized:")
print("  Green button: GP14 (START)")
print("  Red button:   GP15 (EMERGENCY STOP)")
print("  LED:          GP9")

print("\n" + "="*50)
print("TEST 1: Button State Reading")
print("="*50)
print("Press buttons to test (10 seconds)...")
print("Buttons use pull-up: 1=not pressed, 0=pressed\n")

start_time = time.time()
while time.time() - start_time < 10:
    green_state = green_button.value()
    red_state = red_button.value()
    
    status = ""
    if green_state == 0:
        status += "🟢 GREEN PRESSED  "
        led.value(1)
    else:
        status += "⚪ Green ready    "
    
    if red_state == 0:
        status += "🔴 RED PRESSED"
        led.value(0)
    else:
        status += "⚪ Red ready"
    
    print(status, end='\r')
    time.sleep(0.05)

led.value(0)

print("\n\n" + "="*50)
print("TEST 2: Start Button Sequence")
print("="*50)
print("Simulating vehicle start sequence...")
print("Press GREEN button to 'start'...")

# Blink LED while waiting
blink_count = 0
while green_button.value() == 1:
    if blink_count % 10 == 0:
        led.value(not led.value())
    blink_count += 1
    time.sleep(0.05)

# Green pressed
led.value(1)
print("✓ GREEN BUTTON PRESSED - Run would start!")
time.sleep(1)
led.value(0)

print("\n" + "="*50)
print("TEST 3: Emergency Stop")
print("="*50)
print("Simulating run... Press RED button to stop...")

# Simulate run with LED blinking
led.value(1)
stopped = False
for i in range(100):  # 5 seconds max
    if red_button.value() == 0:
        print(f"\n🛑 RED BUTTON PRESSED at {i/10:.1f}s - EMERGENCY STOP!")
        stopped = True
        break
    
    if i % 5 == 0:
        led.value(not led.value())
    
    print(f"Running... {i/10:.1f}s", end='\r')
    time.sleep(0.05)

if not stopped:
    print("\n⏱️  Run completed (no emergency stop)")

led.value(0)

print("\n" + "="*50)
print("✓ BUTTON TEST COMPLETE")
print("="*50)
print("\nButton Configuration:")
print("  🟢 GREEN (GP14) = START button")
print("  🔴 RED (GP15)   = EMERGENCY STOP button")
print("\nIf both buttons worked, you're ready to run!")
print("\nNext: import electric_vehicle")
print("      electric_vehicle.main()")
