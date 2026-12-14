"""
Sensor Test Utility
Tests encoders and IMU
"""

import time
from machine import Pin, I2C
import config
from sensors import AS5600Encoder, MPU6050IMU, I2CMux

def test_encoders(i2c0, mux):
    """Test both encoders."""
    print("\n" + "="*50)
    print("TESTING ENCODERS")
    print("="*50)
    
    try:
        # Initialize encoders
        encoder_left = AS5600Encoder(i2c0, mux, config.MUX_CHANNEL_LEFT, "Left")
        encoder_right = AS5600Encoder(i2c0, mux, config.MUX_CHANNEL_RIGHT, "Right")
        
        print("\nReading encoders for 10 seconds...")
        print("Slowly rotate wheels to see values change")
        print("(Press Ctrl+C to skip)\n")
        
        start_time = time.time()
        while time.time() - start_time < 10:
            # Read left encoder
            left_raw = encoder_left.read_raw_angle()
            left_angle = encoder_left.get_angle()
            
            # Read right encoder
            right_raw = encoder_right.read_raw_angle()
            right_angle = encoder_right.get_angle()
            
            print(f"Left: {left_raw:4d} ({left_angle:.2f} rad)  " +
                  f"Right: {right_raw:4d} ({right_angle:.2f} rad)", end='\r')
            
            time.sleep(0.1)
        
        print("\n\nEncoder test complete!")
        print("\nNotes:")
        print("  - Values should change smoothly as wheels rotate")
        print("  - Full rotation = 0 to 4095 counts")
        print("  - If values don't change, check magnet position")
        print("  - Magnet should be 0.5-3mm from sensor")
        
    except KeyboardInterrupt:
        print("\n\nEncoder test skipped!")
    except Exception as e:
        print(f"\nError testing encoders: {e}")

def test_imu(i2c1):
    """Test IMU."""
    print("\n" + "="*50)
    print("TESTING IMU")
    print("="*50)
    
    try:
        # Initialize IMU
        imu = MPU6050IMU(i2c1, config.I2C_IMU_ADDR)
        
        print("\nCalibrating IMU...")
        print("Keep vehicle stationary!")
        time.sleep(1)
        imu.calibrate(50)
        
        print("\nReading IMU for 10 seconds...")
        print("Tilt and rotate vehicle to see values change")
        print("(Press Ctrl+C to skip)\n")
        
        start_time = time.time()
        while time.time() - start_time < 10:
            imu.read_all()
            
            accel_x, accel_y, accel_z = imu.get_accel()
            gyro_x, gyro_y, gyro_z = imu.get_gyro()
            
            print(f"Accel: X={accel_x:+.2f} Y={accel_y:+.2f} Z={accel_z:+.2f} g  " +
                  f"Gyro: X={gyro_x:+.2f} Y={gyro_y:+.2f} Z={gyro_z:+.2f} rad/s", end='\r')
            
            time.sleep(0.1)
        
        print("\n\nIMU test complete!")
        print("\nNotes:")
        print("  - Accelerometer should read ~1g on Z when level")
        print("  - Gyroscope should read ~0 when stationary")
        print("  - Values should change when moving/rotating")
        
    except KeyboardInterrupt:
        print("\n\nIMU test skipped!")
    except Exception as e:
        print(f"\nError testing IMU: {e}")

def main():
    """Main function."""
    print("\n" + "="*50)
    print("SENSOR TEST UTILITY")
    print("="*50)
    
    try:
        # Initialize I2C buses
        print("\nInitializing I2C buses...")
        i2c0 = I2C(0, scl=Pin(config.PIN_I2C0_SCL), sda=Pin(config.PIN_I2C0_SDA), freq=100000)
        i2c1 = I2C(1, scl=Pin(config.PIN_I2C1_SCL), sda=Pin(config.PIN_I2C1_SDA), freq=100000)
        
        # Scan buses
        print(f"I2C0 devices: {[hex(addr) for addr in i2c0.scan()]}")
        print(f"I2C1 devices: {[hex(addr) for addr in i2c1.scan()]}")
        
        # Initialize multiplexer
        print("\nInitializing I2C multiplexer...")
        mux = I2CMux(i2c0, config.I2C_MUX_ADDR)
        
        # Test encoders
        test_encoders(i2c0, mux)
        
        # Test IMU
        test_imu(i2c1)
        
        print("\n" + "="*50)
        print("All sensor tests complete!")
        print("="*50)
        
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    main()
