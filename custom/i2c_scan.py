"""
I2C Scanner Utility
Scans both I2C buses and displays detected devices
"""

from machine import Pin, I2C
import config
import time

def scan_i2c_bus(i2c_num, scl_pin, sda_pin):
    """Scan an I2C bus and print detected devices."""
    print(f"\n{'='*50}")
    print(f"Scanning I2C{i2c_num} (SCL=GP{scl_pin}, SDA=GP{sda_pin})")
    print(f"{'='*50}")
    
    try:
        i2c = I2C(i2c_num, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=100000)
        devices = i2c.scan()
        
        if len(devices) == 0:
            print("No I2C devices found!")
        else:
            print(f"Found {len(devices)} device(s):")
            for device in devices:
                print(f"  - Address: {hex(device)} ({device})")
                
                # Identify known devices
                if device == 0x36:
                    print("    └─> AS5600 Encoder")
                elif device == 0x68 or device == 0x69:
                    print("    └─> MPU6050 IMU")
                elif device == 0x70:
                    print("    └─> TCA9548A I2C Multiplexer")
        
        return devices
        
    except Exception as e:
        print(f"Error scanning I2C{i2c_num}: {e}")
        return []

def scan_multiplexer(i2c0):
    """Scan I2C multiplexer channels."""
    print(f"\n{'='*50}")
    print("Scanning I2C Multiplexer Channels")
    print(f"{'='*50}")
    
    try:
        mux_addr = config.I2C_MUX_ADDR
        
        # Check if multiplexer is present
        if mux_addr not in i2c0.scan():
            print(f"Multiplexer not found at address {hex(mux_addr)}")
            return
        
        print(f"Multiplexer found at {hex(mux_addr)}")
        
        # Scan each channel
        for channel in range(8):
            # Select channel
            i2c0.writeto(mux_addr, bytes([1 << channel]))
            time.sleep(0.01)
            
            # Scan for devices on this channel
            devices = i2c0.scan()
            
            # Remove multiplexer from list
            if mux_addr in devices:
                devices.remove(mux_addr)
            
            if len(devices) > 0:
                print(f"  Channel {channel}: {[hex(d) for d in devices]}")
                for device in devices:
                    if device == 0x36:
                        print(f"    └─> AS5600 Encoder")
            else:
                print(f"  Channel {channel}: No devices")
        
        # Disable all channels
        i2c0.writeto(mux_addr, bytes([0x00]))
        
    except Exception as e:
        print(f"Error scanning multiplexer: {e}")

def main():
    """Main function."""
    print("\n" + "="*50)
    print("I2C SCANNER UTILITY")
    print("="*50)
    
    # Scan I2C0 (Encoders)
    i2c0_devices = scan_i2c_bus(0, config.PIN_I2C0_SCL, config.PIN_I2C0_SDA)
    
    # Scan I2C1 (IMU)
    i2c1_devices = scan_i2c_bus(1, config.PIN_I2C1_SCL, config.PIN_I2C1_SDA)
    
    # If multiplexer found on I2C0, scan its channels
    if config.I2C_MUX_ADDR in i2c0_devices:
        i2c0 = I2C(0, scl=Pin(config.PIN_I2C0_SCL), sda=Pin(config.PIN_I2C0_SDA), freq=100000)
        scan_multiplexer(i2c0)
    
    print("\n" + "="*50)
    print("EXPECTED CONFIGURATION:")
    print("="*50)
    print(f"I2C0 should have:")
    print(f"  - TCA9548A Multiplexer at {hex(config.I2C_MUX_ADDR)}")
    print(f"    - Channel {config.MUX_CHANNEL_LEFT}: AS5600 Left Encoder at 0x36")
    print(f"    - Channel {config.MUX_CHANNEL_RIGHT}: AS5600 Right Encoder at 0x36")
    print(f"\nI2C1 should have:")
    print(f"  - MPU6050 IMU at {hex(config.I2C_IMU_ADDR)}")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()
