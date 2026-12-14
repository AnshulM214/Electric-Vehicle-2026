"""
Path Planner for Bonus Curve Navigation
Generates smooth paths around bonus cans
"""

import math
import config

class PathPlanner:
    """Path planner for straight and bonus curve navigation."""
    
    def __init__(self):
        """Initialize path planner."""
        self.mode = "straight"
        self.target_distance = 0.0
        self.bonus_gap = 0.0
        
        # Bonus path parameters
        self.halfway_point = 0.0
        self.can1_x = 0.0
        self.can1_y = 0.0
        self.can2_x = 0.0
        self.can2_y = 0.0
        self.curve_start = 0.0
        self.curve_end = 0.0
        
    def configure_bonus_path(self, target_distance, bonus_gap):
        """
        Configure bonus path parameters.
        
        Args:
            target_distance: Total distance to travel (m)
            bonus_gap: Gap between bonus cans (m)
        """
        self.mode = "bonus"
        self.target_distance = target_distance
        self.bonus_gap = bonus_gap
        
        # Calculate bonus can positions
        self.halfway_point = target_distance / 2.0
        
        # Can 1 is 1m outward (perpendicular) from halfway point
        self.can1_x = self.halfway_point
        self.can1_y = config.BONUS_CAN_OFFSET_M
        
        # Can 2 is inward from can 1 by bonus_gap
        self.can2_x = self.halfway_point
        self.can2_y = config.BONUS_CAN_OFFSET_M - bonus_gap
        
        # Define curve region (1m before and after halfway point)
        self.curve_start = self.halfway_point - 1.0
        self.curve_end = self.halfway_point + 1.0
        
        print(f"Bonus path configured:")
        print(f"  Halfway point: {self.halfway_point:.2f}m")
        print(f"  Can 1 at ({self.can1_x:.2f}, {self.can1_y:.2f})")
        print(f"  Can 2 at ({self.can2_x:.2f}, {self.can2_y:.2f})")
        print(f"  Gap width: {bonus_gap:.2f}m")
        print(f"  Curve region: {self.curve_start:.2f}m to {self.curve_end:.2f}m")
    
    def get_target_position(self, current_distance, target_distance, bonus_gap):
        """
        Get target position for current distance along path.
        
        Args:
            current_distance: Current distance traveled (m)
            target_distance: Total target distance (m)
            bonus_gap: Gap between cans (m)
            
        Returns:
            (target_x, target_y) in meters
        """
        if self.mode == "straight":
            # Straight line path (y = 0)
            return (current_distance, 0.0)
        
        # Bonus curve path
        if current_distance < self.curve_start:
            # Before curve: straight line
            return (current_distance, 0.0)
        
        elif current_distance <= self.curve_end:
            # In curve region: calculate smooth curve through gap
            # Use sinusoidal curve for smooth transition
            
            # Progress through curve (0 to 1)
            curve_progress = (current_distance - self.curve_start) / (self.curve_end - self.curve_start)
            
            # Calculate y-offset using sine wave
            # Peak of curve should align with gap center
            gap_center_y = self.can2_y + (bonus_gap / 2.0)
            
            # Sine wave from 0 to gap_center_y and back to 0
            y_offset = gap_center_y * math.sin(curve_progress * math.pi)
            
            return (current_distance, y_offset)
        
        else:
            # After curve: straight line
            return (current_distance, 0.0)
    
    def get_target_heading(self, current_distance):
        """
        Get target heading for current distance along path.
        
        Args:
            current_distance: Current distance traveled (m)
            
        Returns:
            Target heading in radians
        """
        if self.mode == "straight":
            return 0.0  # Always point straight ahead
        
        # Bonus curve path
        if current_distance < self.curve_start or current_distance > self.curve_end:
            return 0.0  # Straight sections
        
        # In curve: calculate derivative of path for heading
        curve_progress = (current_distance - self.curve_start) / (self.curve_end - self.curve_start)
        gap_center_y = self.can2_y + (self.bonus_gap / 2.0)
        
        # Derivative of y with respect to x (dy/dx)
        # y = gap_center_y * sin(progress * pi)
        # dy/dprogress = gap_center_y * pi * cos(progress * pi)
        # dprogress/dx = 1 / (curve_end - curve_start)
        
        dy_dx = (gap_center_y * math.pi * math.cos(curve_progress * math.pi)) / (self.curve_end - self.curve_start)
        
        # Target heading is arctan(dy/dx)
        target_heading = math.atan(dy_dx)
        
        return target_heading
    
    def calculate_path_clearance(self, x, y):
        """
        Calculate minimum clearance to cans from given position.
        
        Args:
            x, y: Current position (m)
            
        Returns:
            Minimum clearance to any can (m)
        """
        if self.mode == "straight":
            return float('inf')  # No obstacles
        
        # Calculate distance to each can
        dist_to_can1 = math.sqrt((x - self.can1_x)**2 + (y - self.can1_y)**2)
        dist_to_can2 = math.sqrt((x - self.can2_x)**2 + (y - self.can2_y)**2)
        
        return min(dist_to_can1, dist_to_can2)
    
    def is_in_curve_region(self, current_distance):
        """Check if currently in curve navigation region."""
        if self.mode == "straight":
            return False
        return self.curve_start <= current_distance <= self.curve_end
