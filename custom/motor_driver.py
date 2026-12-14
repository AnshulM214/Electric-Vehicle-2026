"""
Motor Driver for DRV8871
Controls DC motors with PWM speed control and direction
"""

from machine import Pin, PWM
import config

class MotorDriver:
    """Driver for DRV8871 motor controller."""
    
    def __init__(self, pwm_pin, dir_pin, direction_multiplier=1, name="Motor"):
        """
        Initialize motor driver.
        
        Args:
            pwm_pin: GPIO pin for PWM (IN1)
            dir_pin: GPIO pin for direction (IN2)
            direction_multiplier: 1 or -1 to correct motor direction
            name: Name for debugging
        """
        self.name = name
        self.direction_multiplier = direction_multiplier
        
        # Initialize PWM pin
        self.pwm = PWM(Pin(pwm_pin))
        self.pwm.freq(config.PWM_FREQUENCY)
        self.pwm.duty_u16(0)
        
        # Initialize direction pin
        self.dir_pin = Pin(dir_pin, Pin.OUT)
        self.dir_pin.value(0)
        
        print(f"{self.name} motor driver initialized on PWM:{pwm_pin}, DIR:{dir_pin}")
        
    def set_power(self, power):
        """
        Set motor power and direction.
        
        Args:
            power: Motor power (-1.0 to 1.0)
                   Positive = forward, Negative = reverse
        """
        # Apply direction correction
        power = power * self.direction_multiplier
        
        # Clamp power to valid range
        power = max(-1.0, min(1.0, power))
        
        # Set direction
        if power >= 0:
            self.dir_pin.value(0)  # Forward
            duty = int(abs(power) * 65535)
        else:
            self.dir_pin.value(1)  # Reverse
            duty = int(abs(power) * 65535)
        
        # Set PWM duty cycle
        self.pwm.duty_u16(duty)
    
    def stop(self):
        """Stop the motor (coast)."""
        self.pwm.duty_u16(0)
        self.dir_pin.value(0)
    
    def brake(self):
        """Brake the motor (short both terminals)."""
        self.pwm.duty_u16(65535)
        self.dir_pin.value(1)
    
    def get_power(self):
        """Get current motor power setting."""
        duty = self.pwm.duty_u16()
        power = duty / 65535.0
        if self.dir_pin.value() == 1:
            power = -power
        return power * self.direction_multiplier
