"""
Sensor Drivers for Electric Vehicle
- AS5600 Magnetic Encoder
- MPU6050 IMU
- TCA9548A I2C Multiplexer
"""

import time
import struct
import math
import config

class I2CMux:
    """TCA9548A I2C Multiplexer Driver."""
    
    def __init__(self, i2c, address=0x70):
        """
        Initialize I2C multiplexer.
        
        Args:
            i2c: I2C bus object
            address: I2C address of multiplexer (default 0x70)
        """
        self.i2c = i2c
        self.addr = address
        self.current_channel = None
        
    def select_channel(self, channel):
        """
        Select I2C multiplexer channel (0-7).
        
        Args:
            channel: Channel number (0-7)
        """
        if channel < 0 or channel > 7:
            raise ValueError("Channel must be 0-7")
        
        # Write channel selection byte
        self.i2c.writeto(self.addr, bytes([1 << channel]))
        
    def disable_all(self):
        """Disable all multiplexer channels."""
        self.i2c.writeto(self.addr, bytes([0x00]))

class AS5600Encoder:
    """Driver for AS5600 12-bit magnetic rotary encoder."""
    
    def __init__(self, i2c, mux, channel, name="Encoder"):
        """
        Initialize AS5600 encoder.
        
        Args:
            i2c: I2C bus object
            mux: I2CMux object (or None if not using multiplexer)
            channel: Multiplexer channel (0-7, or None if no mux)
            name: Name for debugging
        """
        self.i2c = i2c
        self.mux = mux
        self.channel = channel
        self.name = name
        self.addr = config.I2C_ENCODER_ADDR
        
        # State variables
        self.raw_angle = 0
        self.last_angle = 0.0
        self.rotations = 0
        self.filtered_position = 0.0
        self.filter_alpha = config.ENCODER_FILTER_ALPHA
        self.wheel_circumference = config.WHEEL_CIRCUMFERENCE_M
        
        # Test connection
        print(f"{self.name} encoder initialized at address {hex(config.I2C_ENCODER_ADDR)}")
    
    def read_raw_angle(self):
        """Read raw angle from AS5600 (0-4095)."""
        if self.mux:
            self.mux.select_channel(self.channel)
            time.sleep(0.001)  # Small delay for mux switching
        
        try:
            # Read 12-bit angle from register 0x0C (RAW ANGLE)
            data = self.i2c.readfrom_mem(config.I2C_ENCODER_ADDR, config.AS5600_REG_RAW_ANGLE, 2)
            angle = (data[0] << 8) | data[1]
            # Mask to 12 bits
            angle = angle & 0x0FFF
            return angle
        except Exception as e:
            print(f"Error reading {self.name} encoder: {e}")
            return 0
    
    def get_angle(self):
        """Read current angle in radians (0 to 2*pi)."""
        raw_angle = self.read_raw_angle()
        # Convert 12-bit value to radians
        angle_rad = (raw_angle / 4096.0) * 2.0 * 3.14159265359
        return angle_rad
    
    def get_position(self):
        """
        Get current position accounting for multiple rotations.
        Returns total angle in radians (can be > 2*pi).
        """
        current_angle = self.get_angle()
        
        # Detect rotation wrapping
        delta = current_angle - self.last_angle
        
        # Handle wrap-around
        if delta > 3.14159265359:  # Wrapped from 2*pi to 0
            self.rotations -= 1
        elif delta < -3.14159265359:  # Wrapped from 0 to 2*pi
            self.rotations += 1
        
        self.last_angle = current_angle
        
        # Calculate total position
        total_position = current_angle + (self.rotations * 2.0 * 3.14159265359)
        
        # Apply filtering
        self.filtered_position = (self.filter_alpha * self.filtered_position + 
                                  (1.0 - self.filter_alpha) * total_position)
        
        return self.filtered_position
    
    def get_distance(self):
        """Get distance traveled in meters."""
        position_rad = self.get_position()
        # Convert radians to revolutions, then to meters
        revolutions = position_rad / (2.0 * 3.14159265359)
        distance = revolutions * self.wheel_circumference
        return distance
    
    def zero(self):
        """Reset encoder position to zero."""
        self.rotations = 0
        self.last_angle = self.get_angle()
        self.filtered_position = 0.0
        print(f"{self.name} encoder zeroed")


class MPU6050IMU:
    """MPU6050 IMU driver for heading and tilt measurement."""
    
    def __init__(self, i2c, address=0x68):
        """
        Initialize MPU6050 IMU.
        
        Args:
            i2c: I2C bus object
            address: I2C address (0x68 or 0x69)
        """
        self.i2c = i2c
        self.address = address
        
        # Calibration offsets
        self.gyro_x_offset = 0.0
        self.gyro_y_offset = 0.0
        self.gyro_z_offset = 0.0
        self.accel_x_offset = 0.0
        self.accel_y_offset = 0.0
        self.accel_z_offset = 0.0
        
        # Filtered values
        self.gyro_x = 0.0
        self.gyro_y = 0.0
        self.gyro_z = 0.0
        self.accel_x = 0.0
        self.accel_y = 0.0
        self.accel_z = 0.0
        
        # Initialize sensor
        self._init_sensor()
        
    def _init_sensor(self):
        """Initialize MPU6050 registers."""
        try:
            # Wake up MPU6050 (clear sleep bit)
            self.i2c.writeto_mem(self.address, 0x6B, bytes([0x00]))
            time.sleep(0.1)
            
            # Set gyroscope range to ±250°/s
            self.i2c.writeto_mem(self.address, 0x1B, bytes([0x00]))
            
            # Set accelerometer range to ±2g
            self.i2c.writeto_mem(self.address, 0x1C, bytes([0x00]))
            
            # Set sample rate divider (1kHz / (1 + 9) = 100Hz)
            self.i2c.writeto_mem(self.address, 0x19, bytes([0x09]))
            
            print(f"MPU6050 initialized at address {hex(self.address)}")
            
        except Exception as e:
            print(f"Error initializing MPU6050: {e}")
    
    def _read_raw_data(self, register):
        """Read 16-bit signed value from register."""
        try:
            data = self.i2c.readfrom_mem(self.address, register, 2)
            value = (data[0] << 8) | data[1]
            # Convert to signed
            if value > 32767:
                value -= 65536
            return value
        except Exception as e:
            print(f"Error reading from MPU6050: {e}")
            return 0
    
    def read_all(self):
        """Read all sensor data (accel + gyro)."""
        # Read accelerometer
        accel_x = self._read_raw_data(0x3B) / 16384.0 - self.accel_x_offset
        accel_y = self._read_raw_data(0x3D) / 16384.0 - self.accel_y_offset
        accel_z = self._read_raw_data(0x3F) / 16384.0 - self.accel_z_offset
        
        # Read gyroscope (convert to rad/s)
        gyro_x = (self._read_raw_data(0x43) / 131.0) * 0.0174533 - self.gyro_x_offset
        gyro_y = (self._read_raw_data(0x45) / 131.0) * 0.0174533 - self.gyro_y_offset
        gyro_z = (self._read_raw_data(0x47) / 131.0) * 0.0174533 - self.gyro_z_offset
        
        # Apply filtering
        alpha = 0.9
        self.accel_x = alpha * self.accel_x + (1.0 - alpha) * accel_x
        self.accel_y = alpha * self.accel_y + (1.0 - alpha) * accel_y
        self.accel_z = alpha * self.accel_z + (1.0 - alpha) * accel_z
        self.gyro_x = alpha * self.gyro_x + (1.0 - alpha) * gyro_x
        self.gyro_y = alpha * self.gyro_y + (1.0 - alpha) * gyro_y
        self.gyro_z = alpha * self.gyro_z + (1.0 - alpha) * gyro_z
    
    def calibrate(self, samples=100):
        """
        Calibrate IMU by averaging readings while stationary.
        
        Args:
            samples: Number of samples to average
        """
        print(f"Calibrating IMU with {samples} samples...")
        
        gyro_x_sum = 0.0
        gyro_y_sum = 0.0
        gyro_z_sum = 0.0
        accel_x_sum = 0.0
        accel_y_sum = 0.0
        accel_z_sum = 0.0
        
        for i in range(samples):
            # Read raw values
            accel_x = self._read_raw_data(0x3B) / 16384.0
            accel_y = self._read_raw_data(0x3D) / 16384.0
            accel_z = self._read_raw_data(0x3F) / 16384.0
            gyro_x = (self._read_raw_data(0x43) / 131.0) * 0.0174533
            gyro_y = (self._read_raw_data(0x45) / 131.0) * 0.0174533
            gyro_z = (self._read_raw_data(0x47) / 131.0) * 0.0174533
            
            accel_x_sum += accel_x
            accel_y_sum += accel_y
            accel_z_sum += accel_z
            gyro_x_sum += gyro_x
            gyro_y_sum += gyro_y
            gyro_z_sum += gyro_z
            
            time.sleep(0.01)
        
        # Calculate averages
        self.accel_x_offset = accel_x_sum / samples
        self.accel_y_offset = accel_y_sum / samples
        self.accel_z_offset = (accel_z_sum / samples) - 1.0  # Account for gravity
        self.gyro_x_offset = gyro_x_sum / samples
        self.gyro_y_offset = gyro_y_sum / samples
        self.gyro_z_offset = gyro_z_sum / samples
        
        print(f"IMU calibration complete")
        print(f"Gyro offsets: X={self.gyro_x_offset:.4f}, Y={self.gyro_y_offset:.4f}, Z={self.gyro_z_offset:.4f}")
    
    def get_gyro_z(self):
        """Get Z-axis gyro (yaw rate) in rad/s."""
        self.read_all()
        return self.gyro_z
    
    def get_accel(self):
        """Get accelerometer values in g."""
        self.read_all()
        return self.accel_x, self.accel_y, self.accel_z
    
    def get_gyro(self):
        """Get gyroscope values in rad/s."""
        self.read_all()
        return self.gyro_x, self.gyro_y, self.gyro_z


class I2CMux:
    """TCA9548A I2C Multiplexer driver."""
    
    def __init__(self, i2c, address=0x70):
        """
        Initialize I2C multiplexer.
        
        Args:
            i2c: I2C bus object
            address: Multiplexer I2C address
        """
        self.i2c = i2c
        self.address = address
        self.current_channel = None
        print(f"I2C Multiplexer initialized at {hex(address)}")
    
    def select_channel(self, channel):
        """
        Select a channel on the multiplexer.
        
        Args:
            channel: Channel number (0-7)
        """
        if channel < 0 or channel > 7:
            raise ValueError("Channel must be 0-7")
        
        if channel != self.current_channel:
            try:
                # Write channel selection byte
                self.i2c.writeto(self.address, bytes([1 << channel]))
                self.current_channel = channel
            except Exception as e:
                print(f"Error selecting mux channel {channel}: {e}")
    
    def disable_all(self):
        """Disable all channels."""
        try:
            self.i2c.writeto(self.address, bytes([0x00]))
            self.current_channel = None
        except Exception as e:
            print(f"Error disabling mux channels: {e}")
