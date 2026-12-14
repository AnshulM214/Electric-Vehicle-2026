"""
Simple Hardware Test Utility
Quick tests for motors and sensors - works standalone

Upload this file along with electric_vehicle.py for easy testing!
"""

from machine import Pin, PWM, I2C
import time

print("\n" + "="*50)
print("SIMPLE HARDWARE TEST UTILITY")
print("="*50)

def test_i2c():
    """Test I2C connections."""
    print("\n=== Testing I2C Buses ===")
    
    i2c0 = I2C(0, scl=Pin(1), sda=Pin(0), freq=100000)
    i2c1 = I2C(1, scl=Pin(3), sda=Pin(2), freq=100000)
    
    devices0 = i2c0.scan()
    devices1 = i2c1.scan()
    
    print(f"I2C0 devices: {[hex(a) for a in devices0]}")
    if 0x70 in devices0:
        print("  ✓ Found TCA9548A Multiplexer (0x70)")
    else:
        print("  ✗ Multiplexer not found!")
    
    print(f"I2C1 devices: {[hex(a) for a in devices1]}")
    if 0x68 in devices1 or 0x69 in devices1:
        print("  ✓ Found MPU6050 IMU")
    else:
        print("  ✗ IMU not found!")
    
    return len(devices0) > 0 or len(devices1) > 0

def test_motors():
    """Test motors (ELEVATE VEHICLE FIRST!)."""
    print("\n=== Testing Motors ===")
    print("⚠️  WARNING: Make sure vehicle is elevated!")
    input("Press Enter to continue...")
    
    # Left motor
    left_pwm = PWM(Pin(4))
    left_dir = Pin(5, Pin.OUT)
    left_pwm.freq(1000)
    
    # Right motor
    right_pwm = PWM(Pin(6))
    right_dir = Pin(7, Pin.OUT)
    right_pwm.freq(1000)
    
    print("\nTesting LEFT motor forward (3 sec)...")
    left_dir.value(0)
    left_pwm.duty_u16(26214)  # 40%
    time.sleep(3)
    left_pwm.duty_u16(0)
    
    print("Testing RIGHT motor forward (3 sec)...")
    right_dir.value(0)
    right_pwm.duty_u16(26214)  # 40%
    time.sleep(3)
    right_pwm.duty_u16(0)
    
    print("\n✓ Motor test complete!")
    print("If motors didn't spin or spun backwards,")
    print("check wiring and MOTOR_L/R_DIRECTION settings")

def test_button_led():
    """Test start button and LED."""
    print("\n=== Testing Button and LED ===")
    
    button = Pin(8, Pin.IN, Pin.PULL_UP)
    led = Pin(9, Pin.OUT)
    
    print("LED should be blinking...")
    for _ in range(5):
        led.value(1)
        time.sleep(0.2)
        led.value(0)
        time.sleep(0.2)
    
    print("\nPress the start button (10 sec timeout)...")
    start = time.time()
    while time.time() - start < 10:
        if button.value() == 0:  # Button pressed (active low)
            led.value(1)
            print("✓ Button press detected!")
            time.sleep(1)
            led.value(0)
            return True
        time.sleep(0.1)
    
    print("✗ Button not pressed or not working")
    return False

def test_encoders():
    """Test encoders (requires multiplexer)."""
    print("\n=== Testing Encoders ===")
    
    i2c0 = I2C(0, scl=Pin(1), sda=Pin(0), freq=100000)
    
    # Check for multiplexer
    if 0x70 not in i2c0.scan():
        print("✗ Multiplexer not found, cannot test encoders")
        return False
    
    print("Rotate wheels slowly for 5 seconds...")
    print("Values should change (0-4095)")
    
    for i in range(50):
        # Select left encoder (channel 0)
        i2c0.writeto(0x70, bytes([0x01]))
        time.sleep(0.001)
        try:
            data = i2c0.readfrom_mem(0x36, 0x0C, 2)
            left_angle = ((data[0] << 8) | data[1]) & 0x0FFF
        except:
            left_angle = 0
        
        # Select right encoder (channel 1)
        i2c0.writeto(0x70, bytes([0x02]))
        time.sleep(0.001)
        try:
            data = i2c0.readfrom_mem(0x36, 0x0C, 2)
            right_angle = ((data[0] << 8) | data[1]) & 0x0FFF
        except:
            right_angle = 0
        
        print(f"Left: {left_angle:4d}  Right: {right_angle:4d}", end='\r')
        time.sleep(0.1)
    
    print("\n✓ Encoder test complete!")
    print("If values didn't change, check magnet position (0.5-3mm)")
    return True

def test_imu():
    """Test IMU."""
    print("\n=== Testing IMU ===")
    
    i2c1 = I2C(1, scl=Pin(3), sda=Pin(2), freq=100000)
    
    # Check for IMU
    if 0x68 not in i2c1.scan() and 0x69 not in i2c1.scan():
        print("✗ IMU not found")
        return False
    
    addr = 0x68 if 0x68 in i2c1.scan() else 0x69
    
    # Wake up IMU
    i2c1.writeto_mem(addr, 0x6B, bytes([0x00]))
    time.sleep(0.1)
    
    print("Move and rotate vehicle for 5 seconds...")
    print("Values should change")
    
    for i in range(50):
        try:
            # Read gyro Z
            data = i2c1.readfrom_mem(addr, 0x47, 2)
            gyro_z = (data[0] << 8) | data[1]
            if gyro_z > 32767:
                gyro_z -= 65536
            gyro_z = gyro_z / 131.0  # degrees/sec
            
            print(f"Gyro Z: {gyro_z:+7.1f} °/s", end='\r')
        except:
            print("Error reading IMU", end='\r')
        
        time.sleep(0.1)
    
    print("\n✓ IMU test complete!")
    print("If values didn't change, check IMU connections")
    return True

def main_menu():
    """Main test menu."""
    while True:
        print("\n" + "="*50)
        print("SELECT TEST:")
        print("="*50)
        print("1. Test I2C Devices")
        print("2. Test Motors (ELEVATE VEHICLE!)")
        print("3. Test Button and LED")
        print("4. Test Encoders")
        print("5. Test IMU")
        print("6. Run All Tests")
        print("7. Exit")
        print("="*50)
        
        try:
            choice = input("\nEnter choice [1-7]: ").strip()
            
            if choice == '1':
                test_i2c()
            elif choice == '2':
                test_motors()
            elif choice == '3':
                test_button_led()
            elif choice == '4':
                test_encoders()
            elif choice == '5':
                test_imu()
            elif choice == '6':
                print("\n" + "="*50)
                print("RUNNING ALL TESTS")
                print("="*50)
                test_i2c()
                test_button_led()
                test_encoders()
                test_imu()
                print("\nMotors test skipped (manual only)")
                print("Run test #2 separately to test motors")
            elif choice == '7':
                print("\nExiting...")
                break
            else:
                print("Invalid choice!")
                
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"\nError: {e}")

# Run the menu
if __name__ == "__main__":
    main_menu()
