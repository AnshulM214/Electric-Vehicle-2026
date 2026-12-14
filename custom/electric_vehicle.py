"""
Science Olympiad Electric Vehicle - Complete System
Single file implementation for easy deployment

Upload this single file to your Raspberry Pi Pico 2 and run!

Hardware:
- Raspberry Pi Pico 2 (RP2350)
- 2x DRV8871 Motor Drivers
- 2x AS5600 Magnetic Encoders (Left on I2C0, Right on I2C1)
- MPU6050 IMU (shares I2C1 with Right Encoder)
- 48mm wheels, 500 RPM motors, 1:1 gear ratio

NO MULTIPLEXER NEEDED - Uses dual I2C buses!

Author: Science Olympiad Team
Date: 2026-01-13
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
    PIN_I2C0_SDA = 0  # GP0 - Left Encoder I2C
    PIN_I2C0_SCL = 1  # GP1 - Left Encoder I2C
    PIN_I2C1_SDA = 2  # GP2 - Right Encoder + IMU I2C
    PIN_I2C1_SCL = 3  # GP3 - Right Encoder + IMU I2C
    
    PIN_MOTOR_L_IN1 = 12  # GP12 - Left motor driver IN1
    PIN_MOTOR_L_IN2 = 13  # GP13 - Left motor driver IN2
    PIN_MOTOR_R_IN1 = 10  # GP10 - Right motor driver IN1
    PIN_MOTOR_R_IN2 = 11  # GP11 - Right motor driver IN2
    
    PIN_GREEN_BUTTON = 14  # GP14 - Green button (START)
    PIN_RED_BUTTON = 15    # GP15 - Red button (STOP/EMERGENCY)
    PIN_STATUS_LED = 9     # GP9 - Status LED output
    
    # ===== I2C CONFIGURATION =====
    I2C_FREQUENCY = 400000   # 400kHz I2C bus speed (tested and working)
    I2C_ENCODER_ADDR = 0x36  # AS5600 encoders (both on separate buses)
    I2C_IMU_ADDR = 0x68      # MPU6050 IMU (shares I2C1 with right encoder)
    
    # ===== MECHANICAL CONFIGURATION =====
    WHEEL_DIAMETER_MM = 48.0  # !!! MEASURE YOUR WHEELS ACCURATELY !!!
    WHEEL_CIRCUMFERENCE_M = (WHEEL_DIAMETER_MM / 1000.0) * 3.14159265359
    WHEEL_BASE_MM = 150.0     # Distance between wheels
    
    ENCODER_RESOLUTION = 4096  # AS5600 12-bit = 4096 positions per revolution
    GEAR_RATIO = 1.0  # 1:1 gear ratio
    
    # N20 Mini DC 6V Gear Motor 600 RPM
    MOTOR_MAX_RPM = 600  # Motor rated RPM (N20 600 RPM)
    MOTOR_VOLTAGE = 6.0  # Rated voltage
    PWM_FREQUENCY = 20000  # 20kHz PWM for smoother control with small motors
    
    # ===== MOTOR DIRECTION CORRECTIONS =====
    # Set to -1 to reverse motor if it spins backward
    MOTOR_L_DIRECTION = 1   # 1 or -1
    MOTOR_R_DIRECTION = -1  # RIGHT MOTOR REVERSED (corrected)
    
    # ===== COMPETITION PARAMETERS =====
    MIN_DISTANCE = 7.00   # Minimum target distance
    MAX_DISTANCE = 10.00  # Maximum target distance
    DISTANCE_INCREMENT = 0.01  # Distance precision
    
    MIN_TIME = 10.0   # Minimum target time
    MAX_TIME = 20.0   # Maximum target time
    TIME_INCREMENT = 0.5  # Time precision
    
    BONUS_CAN_OFFSET_M = 1.0  # Bonus can 1 is 1m outward from halfway point
    
    # ===== PID CONTROLLER GAINS =====
    # Tuned for N20 600 RPM motors (need aggressive control)
    PID_DISTANCE_KP = 1.5   # Very aggressive for small motors
    PID_DISTANCE_KI = 0.15  # Strong integral to eliminate error
    PID_DISTANCE_KD = 0.3   # Heavy damping for stability
    
    # Speed PID (controls motor output to maintain target speed)
    PID_SPEED_KP = 1.2      # Very aggressive speed tracking
    
    # Heading PID (maintains straight line or curve following)
    PID_HEADING_KP = 1.0
    PID_HEADING_KI = 0.0
    PID_HEADING_KD = 0.2
    
    # Path Following PID (for bonus curve navigation)
    PID_PATH_KP = 0.8
    PID_PATH_KI = 0.0
    PID_PATH_KD = 0.15
    
    # ===== CONTROL LIMITS =====
    # N20 motors are small - need higher minimum to overcome friction
    MAX_MOTOR_POWER = 1.0   # Maximum motor power (full power for N20 motors)
    MIN_MOTOR_POWER = 0.35  # Minimum power (N20 needs ~35% to start moving)
    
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
    # Shorter phases for N20 motors - need to get to speed quickly
    ACCEL_PHASE_DISTANCE = 0.3  # Distance to accelerate (reduced for small motors)
    DECEL_PHASE_DISTANCE = 0.3  # Distance to decelerate (reduced for small motors)
    
    # ===== DEBUG =====
    DEBUG_ENABLED = True
    DEBUG_PRINT_RATE_HZ = 10  # Print debug info at 10 Hz
    
    # ===== RUN PARAMETERS - EDIT THESE IN THONNY! =====
    # Change these values and upload to Pico to configure your run
    TARGET_DISTANCE_M = 7    # Target distance: 7.00 to 10.00 meters
    TARGET_TIME_S = 15.0        # Target time: 10.0 to 20.0 seconds
    RUN_MODE = "straight"       # Mode: "straight" or "bonus"
    BONUS_GAP_M = 0.5           # Bonus gap width (only used in bonus mode)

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
# NOTE: NO I2C MULTIPLEXER NEEDED!
# Left Encoder on I2C0, Right Encoder + IMU on I2C1
# ============================================================================

# ============================================================================
# AS5600 ENCODER DRIVER (Updated with tested working code)
# ============================================================================

class AS5600Encoder:
    """Driver for AS5600 12-bit magnetic rotary encoder - NO MULTIPLEXER."""
    
    def __init__(self, i2c, name="Encoder"):
        """
        Initialize AS5600 encoder on dedicated I2C bus.
        
        Args:
            i2c: I2C bus object (either i2c0 or i2c1)
            name: Name for debugging
        """
        self.i2c = i2c
        self.name = name
        self.addr = Config.I2C_ENCODER_ADDR
        
        # State variables for tick counting
        self.total_ticks = 0
        self.last_raw = None
        self.wheel_circumference = Config.WHEEL_CIRCUMFERENCE_M
        
        # Initialize by reading current position
        self.last_raw = self.read_raw_angle()
        
        print(f"{self.name} encoder initialized on dedicated I2C bus")
    
    def read_raw_angle(self):
        """Read filtered angle from AS5600 (0-4095) using register 0x0E."""
        try:
            # Read from 0x0E (filtered angle) - this is what works!
            data = self.i2c.readfrom_mem(self.addr, Config.AS5600_REG_ANGLE, 2)
            angle = (data[0] << 8) | data[1]
            angle = angle & 0x0FFF  # Mask to 12 bits
            return angle
        except Exception as e:
            print(f"Error reading {self.name} encoder: {e}")
            return None
    
    def update(self):
        """Update encoder tick count with wrap-around handling."""
        current_raw = self.read_raw_angle()
        
        if current_raw is not None and self.last_raw is not None:
            # Calculate difference
            diff = current_raw - self.last_raw
            
            # Handle wrap-around (tested and working thresholds)
            if diff > 2048:  # Wrapped from 4095 to 0
                diff -= 4096
            elif diff < -2048:  # Wrapped from 0 to 4095
                diff += 4096
            
            # Accumulate ticks
            self.total_ticks += diff
            self.last_raw = current_raw
    
    def get_distance(self):
        """Get distance traveled in meters."""
        # Update tick count
        self.update()
        
        # Convert ticks to distance
        # Full rotation = 4096 ticks = wheel_circumference meters
        revolutions = self.total_ticks / 4096.0
        distance = revolutions * self.wheel_circumference
        return distance
    
    def zero(self):
        """Reset encoder position to zero."""
        self.total_ticks = 0
        self.last_raw = self.read_raw_angle()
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
        """Get Z-axis gyro (yaw rate) in rad/s with noise gate."""
        self.read_all()
        # Simple noise gate - ignore small values (tested threshold)
        if abs(self.gyro_z * 57.2958) < 2.0:  # Convert to deg/s for threshold
            return 0.0
        return self.gyro_z

# ============================================================================
# MOTOR DRIVER
# ============================================================================

class MotorDriver:
    """Driver for DRV8871 motor controller using IN1/IN2 pins."""
    
    def __init__(self, in1_pin, in2_pin, direction_multiplier=1, name="Motor"):
        """
        Initialize DRV8871 motor driver.
        
        Args:
            in1_pin: GPIO pin for IN1 (PWM control)
            in2_pin: GPIO pin for IN2 (PWM control)
            direction_multiplier: 1 or -1 to correct motor direction
            name: Name for debugging
        """
        self.name = name
        self.direction_multiplier = direction_multiplier
        
        # Initialize both IN1 and IN2 as PWM pins
        self.in1 = PWM(Pin(in1_pin))
        self.in1.freq(Config.PWM_FREQUENCY)
        self.in1.duty_u16(0)
        
        self.in2 = PWM(Pin(in2_pin))
        self.in2.freq(Config.PWM_FREQUENCY)
        self.in2.duty_u16(0)
        
        print(f"{self.name} motor driver initialized on IN1=GP{in1_pin}, IN2=GP{in2_pin}")
        
    def set_power(self, power):
        """
        Set motor power and direction (-1.0 to 1.0).
        
        DRV8871 Control:
        - Forward: IN1=PWM, IN2=LOW
        - Reverse: IN1=LOW, IN2=PWM
        - Brake: IN1=HIGH, IN2=HIGH
        - Coast: IN1=LOW, IN2=LOW
        """
        power = power * self.direction_multiplier
        power = max(-1.0, min(1.0, power))
        
        duty = int(abs(power) * 65535)
        
        if power >= 0:
            # Forward: IN1=PWM, IN2=LOW
            self.in1.duty_u16(duty)
            self.in2.duty_u16(0)
        else:
            # Reverse: IN1=LOW, IN2=PWM
            self.in1.duty_u16(0)
            self.in2.duty_u16(duty)
    
    def stop(self):
        """Stop the motor (coast mode)."""
        self.in1.duty_u16(0)
        self.in2.duty_u16(0)
    
    def brake(self):
        """Brake the motor (active braking)."""
        self.in1.duty_u16(65535)
        self.in2.duty_u16(65535)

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
# NO USER INTERFACE - EDIT CONFIG VARIABLES AT TOP OF FILE!
# ============================================================================

# ============================================================================
# MAIN ELECTRIC VEHICLE CLASS
# ============================================================================

class ElectricVehicle:
    """Main electric vehicle control system."""
    
    def __init__(self):
        """Initialize the electric vehicle control system."""
        print("Initializing Science Olympiad Electric Vehicle...")
        print("Using DUAL I2C - No multiplexer needed!")
        
        # Initialize I2C buses (TESTED AND WORKING CONFIGURATION)
        print("Setting up I2C buses...")
        # Bus 0: Left Encoder ONLY
        self.i2c0 = I2C(0, scl=Pin(Config.PIN_I2C0_SCL), sda=Pin(Config.PIN_I2C0_SDA), freq=Config.I2C_FREQUENCY)
        # Bus 1: Right Encoder AND MPU6050
        self.i2c1 = I2C(1, scl=Pin(Config.PIN_I2C1_SCL), sda=Pin(Config.PIN_I2C1_SDA), freq=Config.I2C_FREQUENCY)
        
        print(f"I2C0 devices: {[hex(addr) for addr in self.i2c0.scan()]}")
        print(f"I2C1 devices: {[hex(addr) for addr in self.i2c1.scan()]}")
        
        # Initialize encoders (NO MULTIPLEXER!)
        print("Initializing encoders on separate I2C buses...")
        self.encoder_left = AS5600Encoder(self.i2c0, "Left")
        self.encoder_right = AS5600Encoder(self.i2c1, "Right")
        
        # Initialize IMU
        print("Initializing IMU...")
        self.imu = MPU6050IMU(self.i2c1, Config.I2C_IMU_ADDR)
        
        # Initialize motors
        print("Initializing motors...")
        self.motor_left = MotorDriver(
            Config.PIN_MOTOR_L_IN1, Config.PIN_MOTOR_L_IN2, 
            Config.MOTOR_L_DIRECTION, "Left"
        )
        self.motor_right = MotorDriver(
            Config.PIN_MOTOR_R_IN1, Config.PIN_MOTOR_R_IN2,
            Config.MOTOR_R_DIRECTION, "Right"
        )
        
        # Initialize buttons and LED
        self.green_button = Pin(Config.PIN_GREEN_BUTTON, Pin.IN, Pin.PULL_UP)  # Start
        self.red_button = Pin(Config.PIN_RED_BUTTON, Pin.IN, Pin.PULL_UP)      # Emergency stop
        self.led = Pin(Config.PIN_STATUS_LED, Pin.OUT)
        
        print("Green button (GP14) = START")
        print("Red button (GP15) = EMERGENCY STOP")
        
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
        
        # Initialize path planner
        self.path_planner = PathPlanner()
        
        # Vehicle state
        self.position_x = 0.0
        self.position_y = 0.0
        self.heading = 0.0
        self.distance_traveled = 0.0
        self.velocity = 0.0
        self.run_time = 0.0
        
        # Run parameters (from Config - edit at top of file!)
        self.target_distance = Config.TARGET_DISTANCE_M
        self.target_time = Config.TARGET_TIME_S
        self.run_mode = Config.RUN_MODE
        self.bonus_gap = Config.BONUS_GAP_M
        
        print(f"\nRun Configuration (edit at top of file):")
        print(f"  Distance: {self.target_distance:.2f} m")
        print(f"  Time: {self.target_time:.1f} s")
        print(f"  Mode: {self.run_mode}")
        if self.run_mode == "bonus":
            print(f"  Bonus Gap: {self.bonus_gap:.2f} m")
        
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
        """Calculate target speed based on remaining distance and time - tuned for N20 motors."""
        remaining_distance = self.target_distance - self.distance_traveled
        remaining_time = self.target_time - self.run_time
        
        # If time running out, stop
        if remaining_time <= 0.1:
            return 0.0
        
        # Calculate required speed to hit target time
        target_speed = remaining_distance / remaining_time
        
        # Add 20% buffer for N20 motors (they're slower to respond)
        target_speed = target_speed * 1.2
        
        # Quick acceleration at start (N20 motors need to get moving fast)
        if self.distance_traveled < Config.ACCEL_PHASE_DISTANCE:
            accel_factor = self.distance_traveled / Config.ACCEL_PHASE_DISTANCE
            # Less slowdown during accel for N20
            target_speed = max(target_speed * 0.8, target_speed * accel_factor)
        
        # Quick deceleration at end
        if remaining_distance < Config.DECEL_PHASE_DISTANCE:
            decel_factor = max(0.4, remaining_distance / Config.DECEL_PHASE_DISTANCE)
            target_speed = target_speed * decel_factor
        
        # Clamp to limits
        target_speed = max(Config.MIN_SPEED_MPS, min(Config.MAX_SPEED_MPS, target_speed))
        return target_speed
        
    def run_straight(self, dt):
        """Execute straight-line run with distance and time control - optimized for N20 motors."""
        target_speed = self.calculate_target_speed()
        
        # Very aggressive distance control for N20 motors
        distance_error = self.target_distance - self.distance_traveled
        base_power = self.pid_distance.update(distance_error, dt)
        
        # Strong speed tracking
        speed_error = target_speed - self.velocity
        speed_adjustment = speed_error * Config.PID_SPEED_KP
        base_power += speed_adjustment
        
        # Aggressive time-based boosting for N20 motors
        remaining_time = self.target_time - self.run_time
        remaining_distance = self.target_distance - self.distance_traveled
        if remaining_time > 0:
            required_speed = remaining_distance / remaining_time
            if self.velocity < required_speed * 0.75:  # If more than 25% too slow
                base_power += 0.2  # Large boost for N20
            elif self.velocity < required_speed * 0.9:  # If a bit too slow
                base_power += 0.1  # Moderate boost
        
        # Ensure minimum power to overcome N20 friction
        if base_power > 0 and base_power < Config.MIN_MOTOR_POWER:
            base_power = Config.MIN_MOTOR_POWER
        
        # Heading correction for straight line
        heading_correction = self.pid_heading.update(-self.heading, dt)
        
        left_power = base_power - heading_correction
        right_power = base_power + heading_correction
        
        # Clamp motor powers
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
        """Wait for green button press to start."""
        print("\nWaiting for GREEN button to start...")
        self.led.value(1)
        
        # Wait for green button press (active low with pull-up)
        while self.green_button.value() == 1:
            time.sleep(0.01)
        time.sleep(0.05)  # Debounce
        while self.green_button.value() == 0:
            time.sleep(0.01)
        
        print("GREEN button pressed - Starting run!")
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
                
                # Check stopping conditions
                if self.distance_traveled >= self.target_distance:
                    print("\nTarget distance reached!")
                    self.running = False
                    
                if self.run_time >= Config.MAX_RUN_TIME_S:
                    print("\nMaximum run time exceeded!")
                    self.running = False
                
                # Check for emergency stop (red button)
                if self.red_button.value() == 0:  # Button pressed (active low)
                    print("\n🛑 RED BUTTON PRESSED - EMERGENCY STOP!")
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
        """Main control loop - uses Config variables (edit at top of file!)."""
        print("\n" + "="*50)
        print("SCIENCE OLYMPIAD ELECTRIC VEHICLE")
        print("="*50)
        print("\nTo change run parameters:")
        print("  1. Edit Config class at top of file")
        print("  2. Save and upload to Pico")
        print("  3. Run again")
        
        while True:
            try:
                # Use Config variables directly (no UI prompts!)
                print(f"\n{'='*50}")
                print(f"CURRENT CONFIGURATION:")
                print(f"{'='*50}")
                print(f"Distance: {Config.TARGET_DISTANCE_M:.2f} m")
                print(f"Time: {Config.TARGET_TIME_S:.1f} s")
                print(f"Mode: {Config.RUN_MODE}")
                if Config.RUN_MODE == "bonus":
                    print(f"Bonus Gap: {Config.BONUS_GAP_M:.2f} m")
                print(f"{'='*50}")
                
                # Update vehicle parameters from Config
                self.target_distance = Config.TARGET_DISTANCE_M
                self.target_time = Config.TARGET_TIME_S
                self.run_mode = Config.RUN_MODE
                self.bonus_gap = Config.BONUS_GAP_M
                
                self.calibrate_sensors()
                self.wait_for_start()
                self.execute_run()
                
                print("\nPress GREEN button for another run (or Ctrl+C to exit)...")
                print("(To change parameters, edit Config at top of file and re-upload)")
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
