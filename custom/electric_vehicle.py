"""
Science Olympiad Electric Vehicle - Complete System
Single file implementation for easy deployment

Upload this single file to your Raspberry Pi Pico 2 and run!

Hardware:
- Raspberry Pi Pico 2 (RP2350)
- 2x DRV8871 Motor Drivers
- 2x AS5600 Magnetic Encoders (via TCA9548A I2C Multiplexer)
- MPU6050 IMU
- 48mm wheels, 500 RPM motors, 1:1 gear ratio

Author: Science Olympiad Team
Date: 2026-01-12
"""

import time
import math
from machine import Pin, PWM, I2C

# ============================================================================
# CONFIGURATION SECTION - ADJUST THESE VALUES FOR YOUR VEHICLE
# ============================================================================

class Config:
    """Configuration parameters for the electric vehicle."""
    
    # ===== PIN ASSIGNMENTS =====
    PIN_I2C0_SDA = 0  # GP0 - Encoder I2C
    PIN_I2C0_SCL = 1  # GP1 - Encoder I2C
    PIN_I2C1_SDA = 2  # GP2 - IMU I2C
    PIN_I2C1_SCL = 3  # GP3 - IMU I2C
    
    PIN_MOTOR_L_PWM = 4  # GP4 - Left motor PWM
    PIN_MOTOR_L_DIR = 5  # GP5 - Left motor direction
    PIN_MOTOR_R_PWM = 6  # GP6 - Right motor PWM
    PIN_MOTOR_R_DIR = 7  # GP7 - Right motor direction
    
    PIN_START_BUTTON = 8  # GP8 - Start button input
    PIN_STATUS_LED = 9    # GP9 - Status LED output
    
    # ===== I2C ADDRESSES =====
    I2C_MUX_ADDR = 0x70      # TCA9548A multiplexer
    I2C_ENCODER_ADDR = 0x36  # AS5600 encoders (both)
    I2C_IMU_ADDR = 0x68      # MPU6050 IMU
    
    MUX_CHANNEL_LEFT = 0   # Left encoder on channel 0
    MUX_CHANNEL_RIGHT = 1  # Right encoder on channel 1
    
    # ===== MECHANICAL CONFIGURATION =====
    WHEEL_DIAMETER_MM = 48.0  # !!! MEASURE YOUR WHEELS ACCURATELY !!!
    WHEEL_CIRCUMFERENCE_M = (WHEEL_DIAMETER_MM / 1000.0) * 3.14159265359
    WHEEL_BASE_MM = 150.0     # Distance between wheels
    
    ENCODER_RESOLUTION = 4096  # AS5600 12-bit = 4096 positions per revolution
    GEAR_RATIO = 1.0  # 1:1 gear ratio
    
    MOTOR_MAX_RPM = 500  # Motor rated RPM
    PWM_FREQUENCY = 1000  # PWM frequency in Hz
    
    # ===== MOTOR DIRECTION CORRECTIONS =====
    # Set to -1 to reverse motor if it spins backward
    MOTOR_L_DIRECTION = 1   # 1 or -1
    MOTOR_R_DIRECTION = 1   # 1 or -1
    
    # ===== COMPETITION PARAMETERS =====
    MIN_DISTANCE = 7.00   # Minimum target distance
    MAX_DISTANCE = 10.00  # Maximum target distance
    DISTANCE_INCREMENT = 0.01  # Distance precision
    
    MIN_TIME = 10.0   # Minimum target time
    MAX_TIME = 20.0   # Maximum target time
    TIME_INCREMENT = 0.5  # Time precision
    
    BONUS_CAN_OFFSET_M = 1.0  # Bonus can 1 is 1m outward from halfway point
    
    # ===== PID CONTROLLER GAINS =====
    # Distance PID (controls overall speed to reach target distance)
    PID_DISTANCE_KP = 0.5
    PID_DISTANCE_KI = 0.05
    PID_DISTANCE_KD = 0.1
    
    # Speed PID (controls motor output to maintain target speed)
    PID_SPEED_KP = 0.3
    
    # Heading PID (maintains straight line or curve following)
    PID_HEADING_KP = 1.0
    PID_HEADING_KI = 0.0
    PID_HEADING_KD = 0.2
    
    # Path Following PID (for bonus curve navigation)
    PID_PATH_KP = 0.8
    PID_PATH_KI = 0.0
    PID_PATH_KD = 0.15
    
    # ===== CONTROL LIMITS =====
    MAX_MOTOR_POWER = 0.85  # Maximum motor power (0.0 to 1.0)
    MIN_MOTOR_POWER = 0.15  # Minimum motor power for movement
    
    MAX_SPEED_MPS = 2.0  # Maximum speed in meters per second
    MIN_SPEED_MPS = 0.2  # Minimum speed in meters per second
    
    MAX_RUN_TIME_S = 30.0  # Maximum run time before auto-stop
    
    # ===== CALIBRATION =====
    IMU_CALIBRATION_SAMPLES = 100  # Number of samples for IMU calibration
    
    # AS5600 Registers
    AS5600_REG_RAW_ANGLE = 0x0C  # 12-bit raw angle
    AS5600_REG_ANGLE = 0x0E      # 12-bit filtered angle
    
    # ===== CONTROL LOOP TIMING =====
    MAIN_LOOP_RATE_HZ = 100  # 100 Hz = 10ms loop time
    MAIN_LOOP_TIME_S = 1.0 / MAIN_LOOP_RATE_HZ
    
    # ===== PERFORMANCE TUNING =====
    ACCEL_PHASE_DISTANCE = 0.5  # Distance to accelerate to target speed (meters)
    DECEL_PHASE_DISTANCE = 0.5  # Distance to decelerate to stop (meters)
    
    # ===== DEBUG =====
    DEBUG_ENABLED = True
    DEBUG_PRINT_RATE_HZ = 10  # Print debug info at 10 Hz
    
    # ===== DEFAULT RUN PARAMETERS =====
    DEFAULT_TARGET_DISTANCE_M = 8.50  # 8.50 meters
    DEFAULT_TARGET_TIME_S = 15.0      # 15.0 seconds
    DEFAULT_RUN_MODE = "straight"     # "straight" or "bonus"
    DEFAULT_BONUS_GAP_M = 0.5         # Gap between bonus cans

# ============================================================================
# PID CONTROLLER
# ============================================================================

class PIDController:
    """PID controller with anti-windup and output limiting."""
    
    def __init__(self, kp, ki, kd, output_min, output_max):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.output_min = output_min
        self.output_max = output_max
        
        self.integral = 0.0
        self.last_error = 0.0
        self.last_time = time.ticks_ms()
        
    def update(self, error, dt=None):
        """Update PID controller with new error value."""
        if dt is None:
            current_time = time.ticks_ms()
            dt = time.ticks_diff(current_time, self.last_time) / 1000.0
            self.last_time = current_time
        
        if dt <= 0:
            dt = 0.001
        
        # Proportional term
        p_term = self.kp * error
        
        # Integral term
        self.integral += error * dt
        i_term = self.ki * self.integral
        
        # Derivative term
        derivative = (error - self.last_error) / dt
        d_term = self.kd * derivative
        
        # Calculate output
        output = p_term + i_term + d_term
        
        # Clamp output
        output = max(self.output_min, min(self.output_max, output))
        
        # Anti-windup
        if output >= self.output_max or output <= self.output_min:
            self.integral -= error * dt
        
        self.last_error = error
        return output
    
    def reset(self):
        """Reset PID controller state."""
        self.integral = 0.0
        self.last_error = 0.0
        self.last_time = time.ticks_ms()

# ============================================================================
# I2C MULTIPLEXER
# ============================================================================

class I2CMux:
    """TCA9548A I2C Multiplexer driver."""
    
    def __init__(self, i2c, address=0x70):
        self.i2c = i2c
        self.address = address
        self.current_channel = None
        print(f"I2C Multiplexer initialized at {hex(address)}")
    
    def select_channel(self, channel):
        """Select a channel on the multiplexer (0-7)."""
        if channel < 0 or channel > 7:
            raise ValueError("Channel must be 0-7")
        
        if channel != self.current_channel:
            try:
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

# ============================================================================
# AS5600 ENCODER DRIVER
# ============================================================================

class AS5600Encoder:
    """Driver for AS5600 12-bit magnetic rotary encoder."""
    
    def __init__(self, i2c, mux, channel, name="Encoder"):
        self.i2c = i2c
        self.mux = mux
        self.channel = channel
        self.name = name
        self.addr = Config.I2C_ENCODER_ADDR
        
        # State variables
        self.last_angle = 0.0
        self.rotations = 0
        self.filtered_position = 0.0
        self.filter_alpha = 0.9
        self.wheel_circumference = Config.WHEEL_CIRCUMFERENCE_M
        
        print(f"{self.name} encoder initialized")
    
    def read_raw_angle(self):
        """Read raw angle from AS5600 (0-4095)."""
        if self.mux:
            self.mux.select_channel(self.channel)
            time.sleep(0.001)
        
        try:
            data = self.i2c.readfrom_mem(self.addr, Config.AS5600_REG_RAW_ANGLE, 2)
            angle = (data[0] << 8) | data[1]
            angle = angle & 0x0FFF
            return angle
        except Exception as e:
            print(f"Error reading {self.name} encoder: {e}")
            return 0
    
    def get_angle(self):
        """Read current angle in radians (0 to 2*pi)."""
        raw_angle = self.read_raw_angle()
        angle_rad = (raw_angle / 4096.0) * 2.0 * 3.14159265359
        return angle_rad
    
    def get_position(self):
        """Get current position accounting for multiple rotations."""
        current_angle = self.get_angle()
        
        # Detect rotation wrapping
        delta = current_angle - self.last_angle
        
        if delta > 3.14159265359:
            self.rotations -= 1
        elif delta < -3.14159265359:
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
        revolutions = position_rad / (2.0 * 3.14159265359)
        distance = revolutions * self.wheel_circumference
        return distance
    
    def zero(self):
        """Reset encoder position to zero."""
        self.rotations = 0
        self.last_angle = self.get_angle()
        self.filtered_position = 0.0
        print(f"{self.name} encoder zeroed")

# ============================================================================
# MPU6050 IMU DRIVER
# ============================================================================

class MPU6050IMU:
    """MPU6050 IMU driver for heading and tilt measurement."""
    
    def __init__(self, i2c, address=0x68):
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
        
        self._init_sensor()
        
    def _init_sensor(self):
        """Initialize MPU6050 registers."""
        try:
            # Wake up MPU6050
            self.i2c.writeto_mem(self.address, 0x6B, bytes([0x00]))
            time.sleep(0.1)
            
            # Set gyro range to ±250°/s
            self.i2c.writeto_mem(self.address, 0x1B, bytes([0x00]))
            
            # Set accel range to ±2g
            self.i2c.writeto_mem(self.address, 0x1C, bytes([0x00]))
            
            # Set sample rate divider
            self.i2c.writeto_mem(self.address, 0x19, bytes([0x09]))
            
            print(f"MPU6050 initialized at {hex(self.address)}")
        except Exception as e:
            print(f"Error initializing MPU6050: {e}")
    
    def _read_raw_data(self, register):
        """Read 16-bit signed value from register."""
        try:
            data = self.i2c.readfrom_mem(self.address, register, 2)
            value = (data[0] << 8) | data[1]
            if value > 32767:
                value -= 65536
            return value
        except Exception as e:
            print(f"Error reading from MPU6050: {e}")
            return 0
    
    def read_all(self):
        """Read all sensor data."""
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
        """Calibrate IMU by averaging readings while stationary."""
        print(f"Calibrating IMU with {samples} samples...")
        
        gyro_x_sum = 0.0
        gyro_y_sum = 0.0
        gyro_z_sum = 0.0
        accel_x_sum = 0.0
        accel_y_sum = 0.0
        accel_z_sum = 0.0
        
        for i in range(samples):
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
        
        self.accel_x_offset = accel_x_sum / samples
        self.accel_y_offset = accel_y_sum / samples
        self.accel_z_offset = (accel_z_sum / samples) - 1.0
        self.gyro_x_offset = gyro_x_sum / samples
        self.gyro_y_offset = gyro_y_sum / samples
        self.gyro_z_offset = gyro_z_sum / samples
        
        print("IMU calibration complete")
    
    def get_gyro_z(self):
        """Get Z-axis gyro (yaw rate) in rad/s."""
        self.read_all()
        return self.gyro_z

# ============================================================================
# MOTOR DRIVER
# ============================================================================

class MotorDriver:
    """Driver for DRV8871 motor controller."""
    
    def __init__(self, pwm_pin, dir_pin, direction_multiplier=1, name="Motor"):
        self.name = name
        self.direction_multiplier = direction_multiplier
        
        self.pwm = PWM(Pin(pwm_pin))
        self.pwm.freq(Config.PWM_FREQUENCY)
        self.pwm.duty_u16(0)
        
        self.dir_pin = Pin(dir_pin, Pin.OUT)
        self.dir_pin.value(0)
        
        print(f"{self.name} motor driver initialized")
        
    def set_power(self, power):
        """Set motor power and direction (-1.0 to 1.0)."""
        power = power * self.direction_multiplier
        power = max(-1.0, min(1.0, power))
        
        if power >= 0:
            self.dir_pin.value(0)
            duty = int(abs(power) * 65535)
        else:
            self.dir_pin.value(1)
            duty = int(abs(power) * 65535)
        
        self.pwm.duty_u16(duty)
    
    def stop(self):
        """Stop the motor."""
        self.pwm.duty_u16(0)
        self.dir_pin.value(0)

# ============================================================================
# PATH PLANNER
# ============================================================================

class PathPlanner:
    """Path planner for straight and bonus curve navigation."""
    
    def __init__(self):
        self.mode = "straight"
        self.target_distance = 0.0
        self.bonus_gap = 0.0
        self.halfway_point = 0.0
        self.can1_x = 0.0
        self.can1_y = 0.0
        self.can2_x = 0.0
        self.can2_y = 0.0
        self.curve_start = 0.0
        self.curve_end = 0.0
        
    def configure_bonus_path(self, target_distance, bonus_gap):
        """Configure bonus path parameters."""
        self.mode = "bonus"
        self.target_distance = target_distance
        self.bonus_gap = bonus_gap
        
        self.halfway_point = target_distance / 2.0
        self.can1_x = self.halfway_point
        self.can1_y = Config.BONUS_CAN_OFFSET_M
        self.can2_x = self.halfway_point
        self.can2_y = Config.BONUS_CAN_OFFSET_M - bonus_gap
        self.curve_start = self.halfway_point - 1.0
        self.curve_end = self.halfway_point + 1.0
        
        print(f"Bonus path: halfway={self.halfway_point:.2f}m, gap={bonus_gap:.2f}m")
    
    def get_target_position(self, current_distance, target_distance, bonus_gap):
        """Get target position for current distance along path."""
        if self.mode == "straight":
            return (current_distance, 0.0)
        
        if current_distance < self.curve_start:
            return (current_distance, 0.0)
        elif current_distance <= self.curve_end:
            curve_progress = (current_distance - self.curve_start) / (self.curve_end - self.curve_start)
            gap_center_y = self.can2_y + (bonus_gap / 2.0)
            y_offset = gap_center_y * math.sin(curve_progress * math.pi)
            return (current_distance, y_offset)
        else:
            return (current_distance, 0.0)

# ============================================================================
# USER INTERFACE
# ============================================================================

class UserInterface:
    """Console-based user interface for run configuration."""
    
    def __init__(self):
        self.last_distance = Config.DEFAULT_TARGET_DISTANCE_M
        self.last_time = Config.DEFAULT_TARGET_TIME_S
        self.last_mode = Config.DEFAULT_RUN_MODE
        self.last_gap = Config.DEFAULT_BONUS_GAP_M
    
    def get_float_input(self, prompt, default, min_val, max_val):
        """Get validated float input from user."""
        while True:
            try:
                user_input = input(f"{prompt} [{default}]: ").strip()
                if user_input == "":
                    return default
                value = float(user_input)
                if min_val <= value <= max_val:
                    return value
                else:
                    print(f"Error: Value must be between {min_val} and {max_val}")
            except ValueError:
                print("Error: Please enter a valid number")
            except KeyboardInterrupt:
                print("\nUsing default value")
                return default
    
    def get_choice_input(self, prompt, options, default):
        """Get choice input from user."""
        while True:
            try:
                print(f"{prompt}")
                for i, option in enumerate(options):
                    marker = "*" if option == default else " "
                    print(f"  {marker} {i+1}. {option}")
                user_input = input(f"Select [1-{len(options)}]: ").strip()
                if user_input == "":
                    return default
                choice = int(user_input)
                if 1 <= choice <= len(options):
                    return options[choice - 1]
                else:
                    print(f"Error: Please select 1-{len(options)}")
            except ValueError:
                print("Error: Please enter a valid number")
            except KeyboardInterrupt:
                print("\nUsing default")
                return default
    
    def get_run_parameters(self):
        """Get run parameters from user."""
        print("\n" + "="*50)
        print("CONFIGURE RUN PARAMETERS")
        print("="*50)
        
        # Get run mode
        print("\nRun Mode:")
        run_mode = self.get_choice_input("Select mode:", ["straight", "bonus"], self.last_mode)
        self.last_mode = run_mode
        
        # Get target distance
        print(f"\nTarget Distance ({Config.MIN_DISTANCE}m - {Config.MAX_DISTANCE}m):")
        target_distance = self.get_float_input(
            "Enter distance (m)", self.last_distance, Config.MIN_DISTANCE, Config.MAX_DISTANCE
        )
        distance_increments = round((target_distance - Config.MIN_DISTANCE) / Config.DISTANCE_INCREMENT)
        target_distance = Config.MIN_DISTANCE + distance_increments * Config.DISTANCE_INCREMENT
        self.last_distance = target_distance
        
        # Get target time
        print(f"\nTarget Time ({Config.MIN_TIME}s - {Config.MAX_TIME}s):")
        target_time = self.get_float_input(
            "Enter time (s)", self.last_time, Config.MIN_TIME, Config.MAX_TIME
        )
        time_increments = round((target_time - Config.MIN_TIME) / Config.TIME_INCREMENT)
        target_time = Config.MIN_TIME + time_increments * Config.TIME_INCREMENT
        self.last_time = target_time
        
        # Get bonus gap if in bonus mode
        bonus_gap = self.last_gap
        if run_mode == "bonus":
            print("\nBonus Can Gap:")
            bonus_gap = self.get_float_input("Enter gap between cans (m)", self.last_gap, 0.1, 2.0)
            self.last_gap = bonus_gap
        
        # Display summary
        avg_speed = target_distance / target_time
        print("\n" + "="*50)
        print("RUN CONFIGURATION SUMMARY")
        print("="*50)
        print(f"Mode: {run_mode.upper()}")
        print(f"Target Distance: {target_distance:.2f} m")
        print(f"Target Time: {target_time:.1f} s")
        print(f"Average Speed: {avg_speed:.2f} m/s")
        if run_mode == "bonus":
            print(f"Bonus Gap: {bonus_gap:.2f} m")
        print("="*50)
        
        return target_distance, target_time, run_mode, bonus_gap

# ============================================================================
# MAIN ELECTRIC VEHICLE CLASS
# ============================================================================

class ElectricVehicle:
    """Main electric vehicle control system."""
    
    def __init__(self):
        """Initialize the electric vehicle control system."""
        print("Initializing Science Olympiad Electric Vehicle...")
        
        # Initialize I2C buses
        print("Setting up I2C buses...")
        self.i2c0 = I2C(0, scl=Pin(Config.PIN_I2C0_SCL), sda=Pin(Config.PIN_I2C0_SDA), freq=100000)
        self.i2c1 = I2C(1, scl=Pin(Config.PIN_I2C1_SCL), sda=Pin(Config.PIN_I2C1_SDA), freq=100000)
        
        print(f"I2C0 devices: {[hex(addr) for addr in self.i2c0.scan()]}")
        print(f"I2C1 devices: {[hex(addr) for addr in self.i2c1.scan()]}")
        
        # Initialize I2C multiplexer
        print("Initializing I2C multiplexer...")
        self.mux = I2CMux(self.i2c0, Config.I2C_MUX_ADDR)
        
        # Initialize encoders
        print("Initializing encoders...")
        self.encoder_left = AS5600Encoder(self.i2c0, self.mux, Config.MUX_CHANNEL_LEFT, "Left")
        self.encoder_right = AS5600Encoder(self.i2c0, self.mux, Config.MUX_CHANNEL_RIGHT, "Right")
        
        # Initialize IMU
        print("Initializing IMU...")
        self.imu = MPU6050IMU(self.i2c1, Config.I2C_IMU_ADDR)
        
        # Initialize motors
        print("Initializing motors...")
        self.motor_left = MotorDriver(
            Config.PIN_MOTOR_L_PWM, Config.PIN_MOTOR_L_DIR, 
            Config.MOTOR_L_DIRECTION, "Left"
        )
        self.motor_right = MotorDriver(
            Config.PIN_MOTOR_R_PWM, Config.PIN_MOTOR_R_DIR,
            Config.MOTOR_R_DIRECTION, "Right"
        )
        
        # Initialize button and LED
        self.button = Pin(Config.PIN_START_BUTTON, Pin.IN, Pin.PULL_UP)
        self.led = Pin(Config.PIN_STATUS_LED, Pin.OUT)
        
        # Initialize PID controllers
        print("Initializing PID controllers...")
        self.pid_distance = PIDController(
            Config.PID_DISTANCE_KP, Config.PID_DISTANCE_KI, Config.PID_DISTANCE_KD, -1.0, 1.0
        )
        self.pid_heading = PIDController(
            Config.PID_HEADING_KP, Config.PID_HEADING_KI, Config.PID_HEADING_KD, -0.5, 0.5
        )
        self.pid_path = PIDController(
            Config.PID_PATH_KP, Config.PID_PATH_KI, Config.PID_PATH_KD, -0.5, 0.5
        )
        
        # Initialize path planner and UI
        self.path_planner = PathPlanner()
        self.ui = UserInterface()
        
        # Vehicle state
        self.position_x = 0.0
        self.position_y = 0.0
        self.heading = 0.0
        self.distance_traveled = 0.0
        self.velocity = 0.0
        self.run_time = 0.0
        
        # Run parameters
        self.target_distance = Config.DEFAULT_TARGET_DISTANCE_M
        self.target_time = Config.DEFAULT_TARGET_TIME_S
        self.run_mode = Config.DEFAULT_RUN_MODE
        self.bonus_gap = Config.DEFAULT_BONUS_GAP_M
        
        self.running = False
        self.calibrated = False
        
        print("Initialization complete!")
        
    def calibrate_sensors(self):
        """Calibrate IMU and zero encoders."""
        print("\nCalibrating sensors...")
        for _ in range(3):
            self.led.value(1)
            time.sleep(0.1)
            self.led.value(0)
            time.sleep(0.1)
        
        print("Calibrating IMU (keep vehicle stationary)...")
        self.imu.calibrate(Config.IMU_CALIBRATION_SAMPLES)
        
        print("Zeroing encoders...")
        self.encoder_left.zero()
        self.encoder_right.zero()
        
        self.position_x = 0.0
        self.position_y = 0.0
        self.heading = 0.0
        self.distance_traveled = 0.0
        self.velocity = 0.0
        
        self.calibrated = True
        print("Calibration complete!")
        self.led.value(1)
        time.sleep(0.5)
        self.led.value(0)
        
    def update_odometry(self, dt):
        """Update vehicle position using encoder and IMU data."""
        left_distance = self.encoder_left.get_distance()
        right_distance = self.encoder_right.get_distance()
        
        avg_distance = (left_distance + right_distance) / 2.0
        delta_distance = avg_distance - self.distance_traveled
        self.distance_traveled = avg_distance
        
        if dt > 0:
            self.velocity = delta_distance / dt
        
        gyro_z = self.imu.get_gyro_z()
        self.heading += gyro_z * dt
        
        while self.heading > math.pi:
            self.heading -= 2 * math.pi
        while self.heading < -math.pi:
            self.heading += 2 * math.pi
        
        self.position_x += delta_distance * math.cos(self.heading)
        self.position_y += delta_distance * math.sin(self.heading)
        
    def calculate_target_speed(self):
        """Calculate target speed based on remaining distance and time."""
        remaining_distance = self.target_distance - self.distance_traveled
        remaining_time = self.target_time - self.run_time
        
        if remaining_time <= 0:
            return 0.0
        
        target_speed = remaining_distance / remaining_time
        
        if self.distance_traveled < Config.ACCEL_PHASE_DISTANCE:
            accel_factor = self.distance_traveled / Config.ACCEL_PHASE_DISTANCE
            target_speed = min(target_speed, target_speed * accel_factor)
        
        if remaining_distance < Config.DECEL_PHASE_DISTANCE:
            decel_factor = remaining_distance / Config.DECEL_PHASE_DISTANCE
            target_speed = target_speed * decel_factor
        
        target_speed = max(Config.MIN_SPEED_MPS, min(Config.MAX_SPEED_MPS, target_speed))
        return target_speed
        
    def run_straight(self, dt):
        """Execute straight-line run with distance and time control."""
        target_speed = self.calculate_target_speed()
        
        distance_error = self.target_distance - self.distance_traveled
        base_power = self.pid_distance.update(distance_error, dt)
        
        speed_error = target_speed - self.velocity
        speed_adjustment = speed_error * Config.PID_SPEED_KP
        base_power += speed_adjustment
        
        heading_correction = self.pid_heading.update(-self.heading, dt)
        
        left_power = base_power - heading_correction
        right_power = base_power + heading_correction
        
        left_power = max(Config.MIN_MOTOR_POWER, min(Config.MAX_MOTOR_POWER, left_power))
        right_power = max(Config.MIN_MOTOR_POWER, min(Config.MAX_MOTOR_POWER, right_power))
        
        self.motor_left.set_power(left_power)
        self.motor_right.set_power(right_power)
        
        return left_power, right_power
        
    def run_bonus_curve(self, dt):
        """Execute bonus curve run with obstacle avoidance."""
        target_speed = self.calculate_target_speed()
        
        target_x, target_y = self.path_planner.get_target_position(
            self.distance_traveled, self.target_distance, self.bonus_gap
        )
        
        cross_track_error = target_y - self.position_y
        path_correction = self.pid_path.update(cross_track_error, dt)
        
        desired_heading = math.atan2(target_y - self.position_y, target_x - self.position_x)
        heading_error = desired_heading - self.heading
        
        while heading_error > math.pi:
            heading_error -= 2 * math.pi
        while heading_error < -math.pi:
            heading_error += 2 * math.pi
        
        heading_correction = self.pid_heading.update(heading_error, dt) + path_correction
        
        distance_error = self.target_distance - self.distance_traveled
        base_power = self.pid_distance.update(distance_error, dt)
        
        speed_error = target_speed - self.velocity
        speed_adjustment = speed_error * Config.PID_SPEED_KP
        base_power += speed_adjustment
        
        left_power = base_power - heading_correction
        right_power = base_power + heading_correction
        
        left_power = max(Config.MIN_MOTOR_POWER, min(Config.MAX_MOTOR_POWER, left_power))
        right_power = max(Config.MIN_MOTOR_POWER, min(Config.MAX_MOTOR_POWER, right_power))
        
        self.motor_left.set_power(left_power)
        self.motor_right.set_power(right_power)
        
        return left_power, right_power
        
    def stop_motors(self):
        """Stop both motors."""
        self.motor_left.stop()
        self.motor_right.stop()
        
    def wait_for_start(self):
        """Wait for start button press."""
        print("\nWaiting for start button...")
        self.led.value(1)
        
        while self.button.value() == 1:
            time.sleep(0.01)
        time.sleep(0.05)
        while self.button.value() == 0:
            time.sleep(0.01)
        
        print("Start button pressed!")
        self.led.value(0)
        
    def execute_run(self):
        """Execute a competition run."""
        print(f"\n{'='*50}")
        print(f"STARTING RUN")
        print(f"Mode: {self.run_mode}")
        print(f"Target Distance: {self.target_distance:.2f} m")
        print(f"Target Time: {self.target_time:.1f} s")
        if self.run_mode == "bonus":
            print(f"Bonus Gap: {self.bonus_gap:.2f} m")
        print(f"{'='*50}\n")
        
        if self.run_mode == "bonus":
            self.path_planner.configure_bonus_path(self.target_distance, self.bonus_gap)
        
        self.pid_distance.reset()
        self.pid_heading.reset()
        self.pid_path.reset()
        
        start_time = time.ticks_ms()
        last_update = start_time
        last_debug = start_time
        
        self.run_time = 0.0
        self.running = True
        self.led.value(1)
        
        try:
            while self.running:
                current_time = time.ticks_ms()
                dt = time.ticks_diff(current_time, last_update) / 1000.0
                last_update = current_time
                
                self.update_odometry(dt)
                self.run_time = time.ticks_diff(current_time, start_time) / 1000.0
                
                if self.run_mode == "straight":
                    left_pwr, right_pwr = self.run_straight(dt)
                else:
                    left_pwr, right_pwr = self.run_bonus_curve(dt)
                
                if Config.DEBUG_ENABLED and time.ticks_diff(current_time, last_debug) > (1000 / Config.DEBUG_PRINT_RATE_HZ):
                    remaining_dist = self.target_distance - self.distance_traveled
                    remaining_time = self.target_time - self.run_time
                    print(f"T:{self.run_time:.2f}s D:{self.distance_traveled:.3f}m " +
                          f"V:{self.velocity:.2f}m/s H:{math.degrees(self.heading):.1f}° " +
                          f"L:{left_pwr:.2f} R:{right_pwr:.2f}")
                    last_debug = current_time
                
                if self.distance_traveled >= self.target_distance:
                    print("\nTarget distance reached!")
                    self.running = False
                    
                if self.run_time >= Config.MAX_RUN_TIME_S:
                    print("\nMaximum run time exceeded!")
                    self.running = False
                
                time.sleep(Config.MAIN_LOOP_TIME_S)
                
        except KeyboardInterrupt:
            print("\nRun interrupted!")
            
        finally:
            self.stop_motors()
            self.led.value(0)
            
            print(f"\n{'='*50}")
            print(f"RUN COMPLETE")
            print(f"Final Distance: {self.distance_traveled:.3f} m (Target: {self.target_distance:.2f} m)")
            print(f"Final Time: {self.run_time:.2f} s (Target: {self.target_time:.1f} s)")
            print(f"Distance Error: {abs(self.distance_traveled - self.target_distance):.3f} m")
            print(f"Time Error: {abs(self.run_time - self.target_time):.2f} s")
            print(f"{'='*50}\n")
            
            for _ in range(3):
                self.led.value(1)
                time.sleep(0.2)
                self.led.value(0)
                time.sleep(0.2)
    
    def main_loop(self):
        """Main control loop."""
        print("\n" + "="*50)
        print("SCIENCE OLYMPIAD ELECTRIC VEHICLE")
        print("="*50)
        
        while True:
            try:
                self.target_distance, self.target_time, self.run_mode, self.bonus_gap = \
                    self.ui.get_run_parameters()
                
                self.calibrate_sensors()
                self.wait_for_start()
                self.execute_run()
                
                print("\nPress start button for another run (or Ctrl+C to exit)...")
                time.sleep(2)
                
            except KeyboardInterrupt:
                print("\nExiting...")
                self.stop_motors()
                break
            except Exception as e:
                print(f"\nError: {e}")
                self.stop_motors()
                for _ in range(10):
                    self.led.value(1)
                    time.sleep(0.1)
                    self.led.value(0)
                    time.sleep(0.1)

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main entry point."""
    vehicle = ElectricVehicle()
    vehicle.main_loop()

if __name__ == "__main__":
    main()
