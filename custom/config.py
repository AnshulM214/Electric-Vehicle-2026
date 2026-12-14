# Science Olympiad Electric Vehicle - Configuration
# Adjust these parameters for your specific vehicle

# ===== HARDWARE CONFIGURATION =====

# Pin Assignments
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

# I2C Addresses
I2C_MUX_ADDR = 0x70      # TCA9548A multiplexer
I2C_ENCODER_ADDR = 0x36  # AS5600 encoders (both)
I2C_IMU_ADDR = 0x68      # MPU6050 IMU

# I2C Multiplexer Channels
MUX_CHANNEL_LEFT = 0   # Left encoder on channel 0
MUX_CHANNEL_RIGHT = 1  # Right encoder on channel 1

# ===== MECHANICAL CONFIGURATION =====

# Wheel Parameters
WHEEL_DIAMETER_MM = 48.0  # Wheel diameter in millimeters
WHEEL_CIRCUMFERENCE_M = (WHEEL_DIAMETER_MM / 1000.0) * 3.14159265359  # meters per revolution
WHEEL_BASE_MM = 150.0  # Distance between wheels (adjust for your vehicle)

# Encoder Parameters
ENCODER_RESOLUTION = 4096  # AS5600 12-bit = 4096 positions per revolution
GEAR_RATIO = 1.0  # 1:1 gear ratio

# Motor Parameters
MOTOR_MAX_RPM = 500  # Motor rated RPM
PWM_FREQUENCY = 1000  # PWM frequency in Hz

# ===== COMPETITION PARAMETERS =====

# Distance Range (meters)
MIN_DISTANCE = 7.00   # Minimum target distance
MAX_DISTANCE = 10.00  # Maximum target distance
DISTANCE_INCREMENT = 0.01  # Distance precision

# Time Range (seconds)
MIN_TIME = 10.0   # Minimum target time
MAX_TIME = 20.0   # Maximum target time
TIME_INCREMENT = 0.5  # Time precision

# Bonus Run Configuration
BONUS_CAN_OFFSET_M = 1.0  # Bonus can 1 is 1m outward from halfway point

# ===== PID CONTROLLER GAINS =====

# Distance PID (controls overall speed to reach target distance)
PID_DISTANCE_KP = 0.5
PID_DISTANCE_KI = 0.05
PID_DISTANCE_KD = 0.1

# Speed PID (controls motor output to maintain target speed)
PID_SPEED_KP = 0.3
PID_SPEED_KI = 0.02
PID_SPEED_KD = 0.05

# Heading PID (maintains straight line or curve following)
PID_HEADING_KP = 1.0
PID_HEADING_KI = 0.0
PID_HEADING_KD = 0.2

# Path Following PID (for bonus curve navigation)
PID_PATH_KP = 0.8
PID_PATH_KI = 0.0
PID_PATH_KD = 0.15

# ===== CONTROL LIMITS =====

# Motor Output Limits (0.0 to 1.0)
MAX_MOTOR_POWER = 0.85  # Maximum motor power (85% to prevent overheating)
MIN_MOTOR_POWER = 0.15  # Minimum motor power for movement

# PID Output Limits
MAX_PID_OUTPUT = 1.0
MIN_PID_OUTPUT = -1.0

# Speed Limits
MAX_SPEED_MPS = 2.0  # Maximum speed in meters per second
MIN_SPEED_MPS = 0.2  # Minimum speed in meters per second

# ===== SAFETY AND CALIBRATION =====

# Timeout
MAX_RUN_TIME_S = 30.0  # Maximum run time before auto-stop

# Calibration
IMU_CALIBRATION_SAMPLES = 100  # Number of samples for IMU calibration
ENCODER_ZERO_THRESHOLD = 5  # Encoder counts to consider "zeroed"

# Encoder Angle Registers (AS5600)
AS5600_REG_RAW_ANGLE = 0x0C  # 12-bit raw angle
AS5600_REG_ANGLE = 0x0E      # 12-bit filtered angle

# Motor Direction Corrections (set to -1 to reverse motor)
MOTOR_L_DIRECTION = 1   # 1 or -1
MOTOR_R_DIRECTION = 1   # 1 or -1

# ===== PATH PLANNING =====

# Straight Run Parameters
STRAIGHT_RUN_MODE = "straight"

# Bonus Run Parameters
BONUS_RUN_MODE = "bonus"

# Path Planning
PATH_PLANNING_RATE_HZ = 50  # Path planning update rate
LOOKAHEAD_DISTANCE_M = 0.3  # Lookahead distance for path following

# Curve Parameters
CURVE_RADIUS_M = 0.5  # Default radius for bonus curve (adjustable)
CURVE_ENTRY_SPEED_MPS = 0.8  # Speed when entering curve
CURVE_EXIT_SPEED_MPS = 1.0  # Speed when exiting curve

# ===== SENSOR FILTERING =====

# Encoder Filtering
ENCODER_FILTER_ALPHA = 0.9  # Exponential moving average (0.0 = no filter, 1.0 = all old data)

# IMU Filtering
IMU_GYRO_FILTER_ALPHA = 0.98  # Complementary filter for gyro
IMU_ACCEL_FILTER_ALPHA = 0.02  # Complementary filter for accelerometer

# MPU6050 Configuration
MPU6050_PWR_MGMT_1 = 0x6B
MPU6050_GYRO_CONFIG = 0x1B
MPU6050_ACCEL_CONFIG = 0x1C
MPU6050_ACCEL_XOUT_H = 0x3B
MPU6050_GYRO_XOUT_H = 0x43

# MPU6050 Scale Factors
ACCEL_SCALE = 16384.0  # For ±2g range
GYRO_SCALE = 131.0     # For ±250°/s range

# ===== CONTROL LOOP TIMING =====

# Main Loop Rate
MAIN_LOOP_RATE_HZ = 100  # 100 Hz = 10ms loop time
MAIN_LOOP_TIME_S = 1.0 / MAIN_LOOP_RATE_HZ

# Sensor Update Rates
ENCODER_UPDATE_RATE_HZ = 100
IMU_UPDATE_RATE_HZ = 100

# ===== DEBUG AND LOGGING =====

# Debug Output
DEBUG_ENABLED = True
DEBUG_PRINT_RATE_HZ = 10  # Print debug info at 10 Hz

# Data Logging (if SD card present)
LOG_ENABLED = False
LOG_FILE_PATH = "/sd/run_log.csv"

# Status LED Patterns
LED_PATTERN_IDLE = "slow_blink"      # Waiting for start
LED_PATTERN_CALIBRATING = "fast_blink"  # Calibrating sensors
LED_PATTERN_RUNNING = "on"           # During run
LED_PATTERN_COMPLETE = "double_blink"  # Run complete
LED_PATTERN_ERROR = "rapid_blink"    # Error condition

# ===== DEFAULT RUN PARAMETERS =====

# These are defaults, can be changed via user interface
DEFAULT_TARGET_DISTANCE_M = 8.50  # 8.50 meters
DEFAULT_TARGET_TIME_S = 15.0      # 15.0 seconds
DEFAULT_RUN_MODE = "straight"     # "straight" or "bonus"
DEFAULT_BONUS_GAP_M = 0.5         # Gap between bonus cans (for bonus mode)

# ===== PERFORMANCE TUNING =====

# Acceleration Profile
ACCEL_PHASE_DISTANCE = 0.5  # Distance to accelerate to target speed (meters)
DECEL_PHASE_DISTANCE = 0.5  # Distance to decelerate to stop (meters)

# Ramp Rates
MAX_ACCEL_MPS2 = 2.0  # Maximum acceleration (m/s²)
MAX_DECEL_MPS2 = 2.5  # Maximum deceleration (m/s²)

# Speed Control
SPEED_DEADBAND = 0.05  # Speed error deadband (m/s)
DISTANCE_DEADBAND = 0.005  # Distance error deadband (m)

# ===== COORDINATE SYSTEM =====

# IMU Orientation
# X-axis: Forward (direction of travel)
# Y-axis: Left
# Z-axis: Up
# Yaw: Rotation around Z (heading)
# Pitch: Rotation around Y (tilt forward/back)
# Roll: Rotation around X (tilt left/right)

# ===== CALCULATED VALUES (DO NOT MODIFY) =====

# Distance per encoder count
DISTANCE_PER_COUNT = WHEEL_CIRCUMFERENCE_M / (ENCODER_RESOLUTION * GEAR_RATIO)

# Maximum encoder speed (counts per second at max RPM)
MAX_ENCODER_CPS = (MOTOR_MAX_RPM / 60.0) * ENCODER_RESOLUTION * GEAR_RATIO

# Helper function to validate target parameters
def validate_target(distance_m, time_s, mode="straight"):
    """
    Validate target distance and time are within competition rules.
    Returns (valid, error_message)
    """
    if distance_m < MIN_DISTANCE or distance_m > MAX_DISTANCE:
        return False, f"Distance must be between {MIN_DISTANCE} and {MAX_DISTANCE} meters"
    
    if time_s < MIN_TIME or time_s > MAX_TIME:
        return False, f"Time must be between {MIN_TIME} and {MAX_TIME} seconds"
    
    # Check if distance is valid increment
    distance_increments = round((distance_m - MIN_DISTANCE) / DISTANCE_INCREMENT)
    if abs(distance_m - (MIN_DISTANCE + distance_increments * DISTANCE_INCREMENT)) > 0.0001:
        return False, f"Distance must be in {DISTANCE_INCREMENT}m increments"
    
    # Check if time is valid increment
    time_increments = round((time_s - MIN_TIME) / TIME_INCREMENT)
    if abs(time_s - (MIN_TIME + time_increments * TIME_INCREMENT)) > 0.01:
        return False, f"Time must be in {TIME_INCREMENT}s increments"
    
    # Calculate required average speed
    avg_speed = distance_m / time_s
    if avg_speed > MAX_SPEED_MPS:
        return False, f"Required speed ({avg_speed:.2f} m/s) exceeds maximum ({MAX_SPEED_MPS} m/s)"
    
    if avg_speed < MIN_SPEED_MPS:
        return False, f"Required speed ({avg_speed:.2f} m/s) below minimum ({MIN_SPEED_MPS} m/s)"
    
    return True, "Valid"

# Helper function to calculate bonus curve parameters
def calculate_bonus_params(target_distance_m, bonus_gap_m):
    """
    Calculate parameters for bonus curve navigation.
    Returns dict with curve parameters.
    """
    halfway_point = target_distance_m / 2.0
    can1_x = halfway_point
    can1_y = BONUS_CAN_OFFSET_M
    
    # Can 2 is inward from can 1, with specified gap
    can2_x = can1_x
    can2_y = can1_y - bonus_gap_m
    
    return {
        'halfway_point': halfway_point,
        'can1_position': (can1_x, can1_y),
        'can2_position': (can2_x, can2_y),
        'gap_width': bonus_gap_m,
        'curve_start': halfway_point - 0.5,  # Start curve 0.5m before halfway
        'curve_end': halfway_point + 0.5     # End curve 0.5m after halfway
    }
