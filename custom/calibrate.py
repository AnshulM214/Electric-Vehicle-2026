"""
Calibration Utility
Helps calibrate wheel diameter and verify distance accuracy
"""

import time
from machine import Pin, I2C
import config
from sensors import AS5600Encoder, MPU6050IMU, I2CMux

def calibrate_wheel_diameter():
    """
    Interactive wheel diameter calibration.
    Measures actual distance traveled and calculates true wheel diameter.
    """
    print("\n" + "="*50)
    print("WHEEL DIAMETER CALIBRATION")
    print("="*50)
    print("\nThis will help you accurately measure your wheel diameter.")
    print("\nYou will need:")
    print("  - Tape measure or ruler")
    print("  - Flat surface")
    print("  - Marker or tape")
    
    input("\nPress Enter when ready...")
    
    # Initialize I2C and sensors
    print("\nInitializing sensors...")
    i2c0 = I2C(0, scl=Pin(config.PIN_I2C0_SCL), sda=Pin(config.PIN_I2C0_SDA), freq=100000)
    mux = I2CMux(i2c0, config.I2C_MUX_ADDR)
    encoder_left = AS5600Encoder(i2c0, mux, config.MUX_CHANNEL_LEFT, "Left")
    encoder_right = AS5600Encoder(i2c0, mux, config.MUX_CHANNEL_RIGHT, "Right")
    
    # Zero encoders
    print("\nZeroing encoders...")
    encoder_left.zero()
    encoder_right.zero()
    time.sleep(0.5)
    
    # Measure known distance
    print("\n" + "="*50)
    print("INSTRUCTIONS:")
    print("="*50)
    print("1. Mark starting position of vehicle")
    print("2. Measure exactly 5.00 meters forward")
    print("3. Mark ending position")
    print("4. Slowly roll vehicle from start to end")
    print("5. Keep vehicle on straight line")
    print("="*50)
    
    input("\nPress Enter to start measuring...")
    
    # Read encoders continuously
    print("\nMeasuring... (Press Ctrl+C when vehicle reaches end mark)")
    try:
        while True:
            left_dist = encoder_left.get_distance()
            right_dist = encoder_right.get_distance()
            avg_dist = (left_dist + right_dist) / 2.0
            
            print(f"Distance: {avg_dist:.3f} m  " +
                  f"(Left: {left_dist:.3f} m, Right: {right_dist:.3f} m)", end='\r')
            
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\nMeasurement stopped!")
    
    # Get encoder readings
    left_dist = encoder_left.get_distance()
    right_dist = encoder_right.get_distance()
    measured_dist = (left_dist + right_dist) / 2.0
    
    print(f"\nEncoder measured: {measured_dist:.3f} m")
    
    # Get actual distance
    print("\nWhat was the ACTUAL distance traveled?")
    actual_dist = float(input("Enter distance in meters [5.00]: ") or "5.00")
    
    # Calculate correction factor and new wheel diameter
    correction_factor = actual_dist / measured_dist
    current_diameter = config.WHEEL_DIAMETER_MM
    new_diameter = current_diameter * correction_factor
    
    print("\n" + "="*50)
    print("CALIBRATION RESULTS")
    print("="*50)
    print(f"Current wheel diameter: {current_diameter:.2f} mm")
    print(f"Correction factor: {correction_factor:.4f}")
    print(f"NEW wheel diameter: {new_diameter:.2f} mm")
    print("\nUpdate config.py with:")
    print(f"  WHEEL_DIAMETER_MM = {new_diameter:.2f}")
    print("="*50)
    
    # Verify wheel base if left/right differ significantly
    diff = abs(left_dist - right_dist)
    if diff > 0.05:  # More than 5cm difference
        print("\nWARNING: Left and right distances differ significantly!")
        print(f"Left: {left_dist:.3f} m, Right: {right_dist:.3f} m")
        print(f"Difference: {diff*1000:.1f} mm")
        print("\nPossible causes:")
        print("  - Wheels are different sizes")
        print("  - Vehicle didn't travel straight")
        print("  - Encoder magnets not centered")
        print("  - Wheelbase measurement incorrect")

def verify_distance_accuracy():
    """
    Verify distance measurement accuracy with quick test.
    """
    print("\n" + "="*50)
    print("DISTANCE ACCURACY VERIFICATION")
    print("="*50)
    
    # Initialize sensors
    print("\nInitializing sensors...")
    i2c0 = I2C(0, scl=Pin(config.PIN_I2C0_SCL), sda=Pin(config.PIN_I2C0_SDA), freq=100000)
    mux = I2CMux(i2c0, config.I2C_MUX_ADDR)
    encoder_left = AS5600Encoder(i2c0, mux, config.MUX_CHANNEL_LEFT, "Left")
    encoder_right = AS5600Encoder(i2c0, mux, config.MUX_CHANNEL_RIGHT, "Right")
    
    print("\nTest multiple distances and compare to actual measurements:")
    
    for test_num in range(3):
        print(f"\n--- Test {test_num + 1} ---")
        
        # Zero encoders
        encoder_left.zero()
        encoder_right.zero()
        
        input("Roll vehicle a known distance, then press Enter...")
        
        # Read encoders
        left_dist = encoder_left.get_distance()
        right_dist = encoder_right.get_distance()
        measured_dist = (left_dist + right_dist) / 2.0
        
        print(f"Measured: {measured_dist:.3f} m")
        actual = input("What was the actual distance (m)? ")
        
        try:
            actual_dist = float(actual)
            error = measured_dist - actual_dist
            error_pct = (error / actual_dist) * 100
            
            print(f"Error: {error*1000:.1f} mm ({error_pct:+.2f}%)")
        except:
            print("Invalid input, skipping error calculation")
    
    print("\n" + "="*50)
    print("VERIFICATION COMPLETE")
    print("="*50)
    print("\nTarget accuracy: ±10mm (±1cm)")
    print("If errors are consistent, re-run wheel diameter calibration")

def calibrate_motor_directions():
    """Help user determine correct motor direction multipliers."""
    print("\n" + "="*50)
    print("MOTOR DIRECTION CALIBRATION")
    print("="*50)
    print("\nThis will help you set correct motor directions.")
    print("You will test each motor and determine if direction correction is needed.")
    
    from motor_driver import MotorDriver
    
    # Initialize motors
    motor_left = MotorDriver(
        config.PIN_MOTOR_L_PWM,
        config.PIN_MOTOR_L_DIR,
        1,  # No correction for testing
        "Left"
    )
    motor_right = MotorDriver(
        config.PIN_MOTOR_R_PWM,
        config.PIN_MOTOR_R_DIR,
        1,  # No correction for testing
        "Right"
    )
    
    print("\n⚠️  WARNING: Elevate vehicle off ground!")
    input("Press Enter when ready...")
    
    # Test left motor
    print("\n--- Testing LEFT motor ---")
    print("Motor will spin FORWARD at 40% power for 2 seconds")
    input("Press Enter to start...")
    motor_left.set_power(0.4)
    time.sleep(2)
    motor_left.stop()
    
    response = input("Did left wheel spin FORWARD? (y/n): ").lower()
    left_multiplier = 1 if response == 'y' else -1
    
    # Test right motor
    print("\n--- Testing RIGHT motor ---")
    print("Motor will spin FORWARD at 40% power for 2 seconds")
    input("Press Enter to start...")
    motor_right.set_power(0.4)
    time.sleep(2)
    motor_right.stop()
    
    response = input("Did right wheel spin FORWARD? (y/n): ").lower()
    right_multiplier = 1 if response == 'y' else -1
    
    # Results
    print("\n" + "="*50)
    print("MOTOR DIRECTION RESULTS")
    print("="*50)
    print(f"Left motor multiplier: {left_multiplier}")
    print(f"Right motor multiplier: {right_multiplier}")
    print("\nUpdate config.py with:")
    print(f"  MOTOR_L_DIRECTION = {left_multiplier}")
    print(f"  MOTOR_R_DIRECTION = {right_multiplier}")
    print("="*50)

def main():
    """Main calibration menu."""
    print("\n" + "="*50)
    print("CALIBRATION UTILITY")
    print("="*50)
    
    while True:
        print("\nSelect calibration:")
        print("  1. Motor Direction Calibration")
        print("  2. Wheel Diameter Calibration")
        print("  3. Distance Accuracy Verification")
        print("  4. Exit")
        
        choice = input("\nEnter choice [1-4]: ").strip()
        
        if choice == '1':
            calibrate_motor_directions()
        elif choice == '2':
            calibrate_wheel_diameter()
        elif choice == '3':
            verify_distance_accuracy()
        elif choice == '4':
            print("\nExiting calibration utility.")
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()
