"""
Science Olympiad Electric Vehicle - Main Control Program
Raspberry Pi Pico 2 with Dual I2C, PID Control, and Path Planning
"""

import time
import math
from machine import Pin, PWM, I2C
import config
from pid_controller import PIDController
from sensors import AS5600Encoder, MPU6050IMU, I2CMux
from motor_driver import MotorDriver
from path_planner import PathPlanner
from user_interface import UserInterface

class ElectricVehicle:
    def __init__(self):
        """Initialize the electric vehicle control system."""
        print("Initializing Science Olympiad Electric Vehicle...")
        
        # Initialize I2C buses
        print("Setting up I2C buses...")
        self.i2c0 = I2C(0, scl=Pin(config.PIN_I2C0_SCL), sda=Pin(config.PIN_I2C0_SDA), freq=100000)
        self.i2c1 = I2C(1, scl=Pin(config.PIN_I2C1_SCL), sda=Pin(config.PIN_I2C1_SDA), freq=100000)
        
        # Scan I2C buses
        print(f"I2C0 devices: {[hex(addr) for addr in self.i2c0.scan()]}")
        print(f"I2C1 devices: {[hex(addr) for addr in self.i2c1.scan()]}")
        
        # Initialize I2C multiplexer for encoders
        print("Initializing I2C multiplexer...")
        self.mux = I2CMux(self.i2c0, config.I2C_MUX_ADDR)
        
        # Initialize encoders
        print("Initializing encoders...")
        self.encoder_left = AS5600Encoder(
            self.i2c0, 
            self.mux, 
            config.MUX_CHANNEL_LEFT,
            "Left"
        )
        self.encoder_right = AS5600Encoder(
            self.i2c0, 
            self.mux, 
            config.MUX_CHANNEL_RIGHT,
            "Right"
        )
        
        # Initialize IMU
        print("Initializing IMU...")
        self.imu = MPU6050IMU(self.i2c1, config.I2C_IMU_ADDR)
        
        # Initialize motors
        print("Initializing motors...")
        self.motor_left = MotorDriver(
            config.PIN_MOTOR_L_PWM,
            config.PIN_MOTOR_L_DIR,
            config.MOTOR_L_DIRECTION,
            "Left"
        )
        self.motor_right = MotorDriver(
            config.PIN_MOTOR_R_PWM,
            config.PIN_MOTOR_R_DIR,
            config.MOTOR_R_DIRECTION,
            "Right"
        )
        
        # Initialize start button and LED
        self.button = Pin(config.PIN_START_BUTTON, Pin.IN, Pin.PULL_UP)
        self.led = Pin(config.PIN_STATUS_LED, Pin.OUT)
        
        # Initialize PID controllers
        print("Initializing PID controllers...")
        self.pid_distance = PIDController(
            config.PID_DISTANCE_KP,
            config.PID_DISTANCE_KI,
            config.PID_DISTANCE_KD,
            config.MIN_PID_OUTPUT,
            config.MAX_PID_OUTPUT
        )
        
        self.pid_heading = PIDController(
            config.PID_HEADING_KP,
            config.PID_HEADING_KI,
            config.PID_HEADING_KD,
            -0.5,  # Max heading correction
            0.5
        )
        
        self.pid_path = PIDController(
            config.PID_PATH_KP,
            config.PID_PATH_KI,
            config.PID_PATH_KD,
            -0.5,
            0.5
        )
        
        # Initialize path planner
        self.path_planner = PathPlanner()
        
        # Initialize user interface
        self.ui = UserInterface()
        
        # Vehicle state
        self.position_x = 0.0  # meters
        self.position_y = 0.0  # meters
        self.heading = 0.0     # radians
        self.distance_traveled = 0.0  # meters
        self.velocity = 0.0    # m/s
        self.run_time = 0.0    # seconds
        
        # Run parameters
        self.target_distance = config.DEFAULT_TARGET_DISTANCE_M
        self.target_time = config.DEFAULT_TARGET_TIME_S
        self.run_mode = config.DEFAULT_RUN_MODE
        self.bonus_gap = config.DEFAULT_BONUS_GAP_M
        
        # Control flags
        self.running = False
        self.calibrated = False
        
        print("Initialization complete!")
        print(f"Wheel circumference: {config.WHEEL_CIRCUMFERENCE_M:.4f} m")
        print(f"Distance per count: {config.DISTANCE_PER_COUNT:.6f} m")
        
    def calibrate_sensors(self):
        """Calibrate IMU and zero encoders."""
        print("\nCalibrating sensors...")
        self.led_blink_fast()
        
        # Calibrate IMU
        print("Calibrating IMU (keep vehicle stationary)...")
        self.imu.calibrate(config.IMU_CALIBRATION_SAMPLES)
        
        # Zero encoders
        print("Zeroing encoders...")
        self.encoder_left.zero()
        self.encoder_right.zero()
        
        # Reset position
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
        # Read encoders
        left_distance = self.encoder_left.get_distance()
        right_distance = self.encoder_right.get_distance()
        
        # Calculate distance traveled
        avg_distance = (left_distance + right_distance) / 2.0
        delta_distance = avg_distance - self.distance_traveled
        self.distance_traveled = avg_distance
        
        # Calculate velocity
        if dt > 0:
            self.velocity = delta_distance / dt
        
        # Update heading from IMU
        gyro_z = self.imu.get_gyro_z()
        self.heading += gyro_z * dt
        
        # Normalize heading to -pi to pi
        while self.heading > math.pi:
            self.heading -= 2 * math.pi
        while self.heading < -math.pi:
            self.heading += 2 * math.pi
        
        # Update position (dead reckoning)
        self.position_x += delta_distance * math.cos(self.heading)
        self.position_y += delta_distance * math.sin(self.heading)
        
    def calculate_target_speed(self):
        """Calculate target speed based on remaining distance and time."""
        remaining_distance = self.target_distance - self.distance_traveled
        remaining_time = self.target_time - self.run_time
        
        if remaining_time <= 0:
            return 0.0
        
        # Target speed to reach goal
        target_speed = remaining_distance / remaining_time
        
        # Apply acceleration/deceleration profiles
        if self.distance_traveled < config.ACCEL_PHASE_DISTANCE:
            # Acceleration phase
            accel_factor = self.distance_traveled / config.ACCEL_PHASE_DISTANCE
            target_speed = min(target_speed, target_speed * accel_factor)
        
        if remaining_distance < config.DECEL_PHASE_DISTANCE:
            # Deceleration phase
            decel_factor = remaining_distance / config.DECEL_PHASE_DISTANCE
            target_speed = target_speed * decel_factor
        
        # Clamp to limits
        target_speed = max(config.MIN_SPEED_MPS, min(config.MAX_SPEED_MPS, target_speed))
        
        return target_speed
        
    def run_straight(self, dt):
        """Execute straight-line run with distance and time control."""
        # Calculate target speed
        target_speed = self.calculate_target_speed()
        
        # Distance PID: calculate base motor power
        distance_error = self.target_distance - self.distance_traveled
        base_power = self.pid_distance.update(distance_error, dt)
        
        # Speed-based adjustment
        speed_error = target_speed - self.velocity
        speed_adjustment = speed_error * config.PID_SPEED_KP
        base_power += speed_adjustment
        
        # Heading PID: maintain straight line
        heading_correction = self.pid_heading.update(-self.heading, dt)
        
        # Calculate individual motor powers
        left_power = base_power - heading_correction
        right_power = base_power + heading_correction
        
        # Clamp motor powers
        left_power = max(config.MIN_MOTOR_POWER, min(config.MAX_MOTOR_POWER, left_power))
        right_power = max(config.MIN_MOTOR_POWER, min(config.MAX_MOTOR_POWER, right_power))
        
        # Set motor outputs
        self.motor_left.set_power(left_power)
        self.motor_right.set_power(right_power)
        
        return left_power, right_power
        
    def run_bonus_curve(self, dt):
        """Execute bonus curve run with obstacle avoidance."""
        # Calculate target speed
        target_speed = self.calculate_target_speed()
        
        # Get target position from path planner
        target_x, target_y = self.path_planner.get_target_position(
            self.distance_traveled,
            self.target_distance,
            self.bonus_gap
        )
        
        # Calculate cross-track error (lateral deviation from path)
        cross_track_error = target_y - self.position_y
        
        # Path following PID
        path_correction = self.pid_path.update(cross_track_error, dt)
        
        # Calculate heading error to target
        desired_heading = math.atan2(target_y - self.position_y, target_x - self.position_x)
        heading_error = desired_heading - self.heading
        
        # Normalize heading error
        while heading_error > math.pi:
            heading_error -= 2 * math.pi
        while heading_error < -math.pi:
            heading_error += 2 * math.pi
        
        # Heading correction
        heading_correction = self.pid_heading.update(heading_error, dt) + path_correction
        
        # Base power from distance control
        distance_error = self.target_distance - self.distance_traveled
        base_power = self.pid_distance.update(distance_error, dt)
        
        # Speed adjustment
        speed_error = target_speed - self.velocity
        speed_adjustment = speed_error * config.PID_SPEED_KP
        base_power += speed_adjustment
        
        # Calculate motor powers with differential steering
        left_power = base_power - heading_correction
        right_power = base_power + heading_correction
        
        # Clamp motor powers
        left_power = max(config.MIN_MOTOR_POWER, min(config.MAX_MOTOR_POWER, left_power))
        right_power = max(config.MIN_MOTOR_POWER, min(config.MAX_MOTOR_POWER, right_power))
        
        # Set motor outputs
        self.motor_left.set_power(left_power)
        self.motor_right.set_power(right_power)
        
        return left_power, right_power
        
    def stop_motors(self):
        """Stop both motors."""
        self.motor_left.stop()
        self.motor_right.stop()
        
    def led_blink_slow(self):
        """Slow blink pattern (idle)."""
        self.led.value(not self.led.value())
        
    def led_blink_fast(self):
        """Fast blink pattern (calibrating)."""
        for _ in range(3):
            self.led.value(1)
            time.sleep(0.1)
            self.led.value(0)
            time.sleep(0.1)
            
    def wait_for_start(self):
        """Wait for start button press."""
        print("\nWaiting for start button...")
        self.led.value(1)
        
        # Wait for button press (pull-up, so LOW when pressed)
        while self.button.value() == 1:
            time.sleep(0.01)
        
        # Debounce
        time.sleep(0.05)
        
        # Wait for button release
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
        
        # Configure path planner for bonus mode
        if self.run_mode == "bonus":
            self.path_planner.configure_bonus_path(self.target_distance, self.bonus_gap)
        
        # Reset PIDs
        self.pid_distance.reset()
        self.pid_heading.reset()
        self.pid_path.reset()
        
        # Reset timers
        start_time = time.ticks_ms()
        last_update = start_time
        last_debug = start_time
        
        self.run_time = 0.0
        self.running = True
        self.led.value(1)
        
        try:
            while self.running:
                # Calculate delta time
                current_time = time.ticks_ms()
                dt = time.ticks_diff(current_time, last_update) / 1000.0
                last_update = current_time
                
                # Update odometry
                self.update_odometry(dt)
                
                # Update run time
                self.run_time = time.ticks_diff(current_time, start_time) / 1000.0
                
                # Execute control based on mode
                if self.run_mode == "straight":
                    left_pwr, right_pwr = self.run_straight(dt)
                else:  # bonus mode
                    left_pwr, right_pwr = self.run_bonus_curve(dt)
                
                # Debug output
                if config.DEBUG_ENABLED and time.ticks_diff(current_time, last_debug) > (1000 / config.DEBUG_PRINT_RATE_HZ):
                    remaining_dist = self.target_distance - self.distance_traveled
                    remaining_time = self.target_time - self.run_time
                    print(f"T:{self.run_time:.2f}s D:{self.distance_traveled:.3f}m " +
                          f"V:{self.velocity:.2f}m/s H:{math.degrees(self.heading):.1f}° " +
                          f"L:{left_pwr:.2f} R:{right_pwr:.2f} " +
                          f"RemD:{remaining_dist:.3f}m RemT:{remaining_time:.1f}s")
                    last_debug = current_time
                
                # Check stopping conditions
                if self.distance_traveled >= self.target_distance:
                    print("\nTarget distance reached!")
                    self.running = False
                    
                if self.run_time >= config.MAX_RUN_TIME_S:
                    print("\nMaximum run time exceeded!")
                    self.running = False
                
                # Small delay to maintain loop rate
                time.sleep(config.MAIN_LOOP_TIME_S)
                
        except KeyboardInterrupt:
            print("\nRun interrupted!")
            
        finally:
            # Stop motors
            self.stop_motors()
            self.led.value(0)
            
            # Print results
            print(f"\n{'='*50}")
            print(f"RUN COMPLETE")
            print(f"Final Distance: {self.distance_traveled:.3f} m (Target: {self.target_distance:.2f} m)")
            print(f"Final Time: {self.run_time:.2f} s (Target: {self.target_time:.1f} s)")
            print(f"Distance Error: {abs(self.distance_traveled - self.target_distance):.3f} m")
            print(f"Time Error: {abs(self.run_time - self.target_time):.2f} s")
            print(f"Final Position: ({self.position_x:.3f}, {self.position_y:.3f}) m")
            print(f"Final Heading: {math.degrees(self.heading):.1f}°")
            print(f"{'='*50}\n")
            
            # Double blink to indicate complete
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
                # Get run parameters from user
                self.target_distance, self.target_time, self.run_mode, self.bonus_gap = \
                    self.ui.get_run_parameters()
                
                # Calibrate sensors
                self.calibrate_sensors()
                
                # Wait for start button
                self.wait_for_start()
                
                # Execute run
                self.execute_run()
                
                # Ask if user wants another run
                print("\nPress start button for another run (or Ctrl+C to exit)...")
                time.sleep(2)
                
            except KeyboardInterrupt:
                print("\nExiting...")
                self.stop_motors()
                break
            except Exception as e:
                print(f"\nError: {e}")
                self.stop_motors()
                # Rapid blink to indicate error
                for _ in range(10):
                    self.led.value(1)
                    time.sleep(0.1)
                    self.led.value(0)
                    time.sleep(0.1)

def main():
    """Main entry point."""
    vehicle = ElectricVehicle()
    vehicle.main_loop()

if __name__ == "__main__":
    main()
