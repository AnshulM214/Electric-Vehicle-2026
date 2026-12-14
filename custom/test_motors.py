"""
Motor Test Utility
Tests motor drivers independently
"""

import time
from machine import Pin
import config
from motor_driver import MotorDriver

def test_motor(motor, name):
    """Test a single motor."""
    print(f"\nTesting {name} motor...")
    
    # Forward test
    print("  Forward at 30%...")
    motor.set_power(0.3)
    time.sleep(2)
    
    print("  Forward at 60%...")
    motor.set_power(0.6)
    time.sleep(2)
    
    # Stop
    print("  Stopping...")
    motor.stop()
    time.sleep(1)
    
    # Reverse test
    print("  Reverse at 30%...")
    motor.set_power(-0.3)
    time.sleep(2)
    
    # Stop
    print("  Stopping...")
    motor.stop()
    time.sleep(1)
    
    print(f"  {name} motor test complete!")

def main():
    """Main function."""
    print("\n" + "="*50)
    print("MOTOR TEST UTILITY")
    print("="*50)
    print("\nWARNING: Ensure vehicle is elevated off ground!")
    print("Press Ctrl+C to stop at any time.")
    
    try:
        # Initialize motors
        print("\nInitializing motors...")
        motor_left = MotorDriver(
            config.PIN_MOTOR_L_PWM,
            config.PIN_MOTOR_L_DIR,
            config.MOTOR_L_DIRECTION,
            "Left"
        )
        motor_right = MotorDriver(
            config.PIN_MOTOR_R_PWM,
            config.PIN_MOTOR_R_DIR,
            config.MOTOR_R_DIRECTION,
            "Right"
        )
        
        # Test left motor
        test_motor(motor_left, "LEFT")
        
        # Test right motor
        test_motor(motor_right, "RIGHT")
        
        # Test both motors together
        print("\n" + "="*50)
        print("Testing both motors together...")
        print("="*50)
        
        print("\nBoth forward at 40%...")
        motor_left.set_power(0.4)
        motor_right.set_power(0.4)
        time.sleep(3)
        
        print("Both stopping...")
        motor_left.stop()
        motor_right.stop()
        time.sleep(1)
        
        print("\nBoth reverse at 40%...")
        motor_left.set_power(-0.4)
        motor_right.set_power(-0.4)
        time.sleep(3)
        
        print("Both stopping...")
        motor_left.stop()
        motor_right.stop()
        
        print("\n" + "="*50)
        print("Motor test complete!")
        print("="*50)
        print("\nNotes:")
        print("  - If motors spin in opposite directions, check wiring")
        print("  - If a motor doesn't spin, check connections")
        print("  - Adjust MOTOR_L_DIRECTION and MOTOR_R_DIRECTION in config.py")
        print("    to correct motor directions")
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted!")
        motor_left.stop()
        motor_right.stop()
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    main()
