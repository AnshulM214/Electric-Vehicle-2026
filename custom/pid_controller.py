"""
PID Controller Implementation
Proportional-Integral-Derivative controller for closed-loop control
"""

import time

class PIDController:
    """PID controller with anti-windup and output limiting."""
    
    def __init__(self, kp, ki, kd, output_min, output_max):
        """
        Initialize PID controller.
        
        Args:
            kp: Proportional gain
            ki: Integral gain
            kd: Derivative gain
            output_min: Minimum output value
            output_max: Maximum output value
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.output_min = output_min
        self.output_max = output_max
        
        # State variables
        self.integral = 0.0
        self.last_error = 0.0
        self.last_time = time.ticks_ms()
        
    def update(self, error, dt=None):
        """
        Update PID controller with new error value.
        
        Args:
            error: Current error (setpoint - measurement)
            dt: Time delta in seconds (optional, will calculate if not provided)
            
        Returns:
            Controller output
        """
        # Calculate dt if not provided
        if dt is None:
            current_time = time.ticks_ms()
            dt = time.ticks_diff(current_time, self.last_time) / 1000.0
            self.last_time = current_time
        
        # Prevent division by zero
        if dt <= 0:
            dt = 0.001
        
        # Proportional term
        p_term = self.kp * error
        
        # Integral term with anti-windup
        self.integral += error * dt
        i_term = self.ki * self.integral
        
        # Derivative term
        derivative = (error - self.last_error) / dt
        d_term = self.kd * derivative
        
        # Calculate output
        output = p_term + i_term + d_term
        
        # Clamp output to limits
        output = max(self.output_min, min(self.output_max, output))
        
        # Anti-windup: prevent integral windup when output is saturated
        if output >= self.output_max or output <= self.output_min:
            # Don't accumulate integral when saturated
            self.integral -= error * dt
        
        # Save error for next iteration
        self.last_error = error
        
        return output
    
    def reset(self):
        """Reset PID controller state."""
        self.integral = 0.0
        self.last_error = 0.0
        self.last_time = time.ticks_ms()
    
    def set_gains(self, kp=None, ki=None, kd=None):
        """Update PID gains."""
        if kp is not None:
            self.kp = kp
        if ki is not None:
            self.ki = ki
        if kd is not None:
            self.kd = kd
    
    def set_output_limits(self, output_min, output_max):
        """Update output limits."""
        self.output_min = output_min
        self.output_max = output_max
    
    def get_state(self):
        """Get current PID state for debugging."""
        return {
            'integral': self.integral,
            'last_error': self.last_error,
            'kp': self.kp,
            'ki': self.ki,
            'kd': self.kd
        }
