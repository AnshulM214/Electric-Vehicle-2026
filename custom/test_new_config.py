"""
Quick test for the updated configuration (no multiplexer)
This matches your working sample code!
"""

from machine import Pin, I2C
import time

print("\n" + "="*50)
print("TESTING NEW CONFIGURATION (No Multiplexer)")
print("="*50)

# Initialize I2C buses at 400kHz
print("\nInitializing I2C buses at 400kHz...")
i2c0 = I2C(0, sda=Pin(0), scl=Pin(1), freq=400000)
i2c1 = I2C(1, sda=Pin(2), scl=Pin(3), freq=400000)

# Scan buses
print(f"\nI2C0 devices: {[hex(a) for a in i2c0.scan()]}")
print("  Expected: [0x36] (Left Encoder)")

print(f"I2C1 devices: {[hex(a) for a in i2c1.scan()]}")
print("  Expected: [0x36, 0x68] (Right Encoder + IMU)")

# Test encoder reading
AS5600_ADDR = 0x36
MPU6050_ADDR = 0x68

print("\n" + "="*50)
print("Testing Encoders (5 seconds)")
print("Rotate wheels to see values change")
print("="*50)

def get_encoder_angle(bus):
    try:
        data = bus.readfrom_mem(AS5600_ADDR, 0x0E, 2)
        return (data[0] << 8) | data[1]
    except:
        return None

l_total, r_total = 0, 0
l_last = get_encoder_angle(i2c0)
r_last = get_encoder_angle(i2c1)

for i in range(250):  # 5 seconds at 50Hz
    # Read left encoder (I2C0)
    l_now = get_encoder_angle(i2c0)
    if l_now is not None and l_last is not None:
        diff = l_now - l_last
        if diff > 2048: diff -= 4096
        if diff < -2048: diff += 4096
        l_total += diff
        l_last = l_now
    
    # Read right encoder (I2C1)
    r_now = get_encoder_angle(i2c1)
    if r_now is not None and r_last is not None:
        diff = r_now - r_last
        if diff > 2048: diff -= 4096
        if diff < -2048: diff += 4096
        r_total += diff
        r_last = r_now
    
    print(f"L Ticks: {l_total:6} | R Ticks: {r_total:6}", end="\r")
    time.sleep(0.02)

print("\n\n" + "="*50)
print("Testing MPU6050 IMU")
print("="*50)

try:
    # Wake up MPU6050
    i2c1.writeto_mem(MPU6050_ADDR, 0x6B, b'\x00')
    time.sleep(0.1)
    print("✓ MPU6050 initialized on I2C1")
    
    # Read gyro Z
    data = i2c1.readfrom_mem(MPU6050_ADDR, 0x47, 2)
    gz = (data[0] << 8) | data[1]
    if gz > 32767:
        gz -= 65536
    print(f"✓ Gyro Z reading: {gz / 131.0:.1f} °/s")
    
except Exception as e:
    print(f"✗ MPU6050 error: {e}")

print("\n" + "="*50)
print("✓ Configuration Test Complete!")
print("="*50)
print("\nIf you saw changing encoder values and IMU reading,")
print("your hardware is working correctly!")
print("\nNow you can run: import electric_vehicle")
print("                 electric_vehicle.main()")
