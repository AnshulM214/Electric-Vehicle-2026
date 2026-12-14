"""
User Interface for Electric Vehicle Configuration
Handles user input for run parameters via serial console
"""

import config

class UserInterface:
    """Simple console-based user interface for run configuration."""
    
    def __init__(self):
        """Initialize user interface."""
        self.last_distance = config.DEFAULT_TARGET_DISTANCE_M
        self.last_time = config.DEFAULT_TARGET_TIME_S
        self.last_mode = config.DEFAULT_RUN_MODE
        self.last_gap = config.DEFAULT_BONUS_GAP_M
    
    def get_float_input(self, prompt, default, min_val, max_val):
        """
        Get validated float input from user.
        
        Args:
            prompt: Input prompt string
            default: Default value
            min_val: Minimum allowed value
            max_val: Maximum allowed value
            
        Returns:
            Validated float value
        """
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
        """
        Get choice input from user.
        
        Args:
            prompt: Input prompt string
            options: List of valid options
            default: Default option
            
        Returns:
            Selected option
        """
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
        """
        Get run parameters from user.
        
        Returns:
            (target_distance, target_time, run_mode, bonus_gap)
        """
        print("\n" + "="*50)
        print("CONFIGURE RUN PARAMETERS")
        print("="*50)
        
        # Get run mode
        print("\nRun Mode:")
        run_mode = self.get_choice_input(
            "Select mode:",
            ["straight", "bonus"],
            self.last_mode
        )
        self.last_mode = run_mode
        
        # Get target distance
        print(f"\nTarget Distance ({config.MIN_DISTANCE}m - {config.MAX_DISTANCE}m):")
        print(f"  Increments: {config.DISTANCE_INCREMENT}m")
        target_distance = self.get_float_input(
            "Enter distance (m)",
            self.last_distance,
            config.MIN_DISTANCE,
            config.MAX_DISTANCE
        )
        
        # Round to nearest valid increment
        distance_increments = round((target_distance - config.MIN_DISTANCE) / config.DISTANCE_INCREMENT)
        target_distance = config.MIN_DISTANCE + distance_increments * config.DISTANCE_INCREMENT
        self.last_distance = target_distance
        
        # Get target time
        print(f"\nTarget Time ({config.MIN_TIME}s - {config.MAX_TIME}s):")
        print(f"  Increments: {config.TIME_INCREMENT}s")
        target_time = self.get_float_input(
            "Enter time (s)",
            self.last_time,
            config.MIN_TIME,
            config.MAX_TIME
        )
        
        # Round to nearest valid increment
        time_increments = round((target_time - config.MIN_TIME) / config.TIME_INCREMENT)
        target_time = config.MIN_TIME + time_increments * config.TIME_INCREMENT
        self.last_time = target_time
        
        # Get bonus gap if in bonus mode
        bonus_gap = self.last_gap
        if run_mode == "bonus":
            print("\nBonus Can Gap:")
            print("  Narrower gap = more bonus points")
            print(f"  Can 1 is {config.BONUS_CAN_OFFSET_M}m outward from halfway point")
            print("  Can 2 gap determines difficulty")
            bonus_gap = self.get_float_input(
                "Enter gap between cans (m)",
                self.last_gap,
                0.1,
                2.0
            )
            self.last_gap = bonus_gap
        
        # Validate parameters
        valid, message = config.validate_target(target_distance, target_time, run_mode)
        
        if not valid:
            print(f"\nWARNING: {message}")
            print("Continue anyway? (y/n): ", end="")
            response = input().strip().lower()
            if response != 'y':
                print("Reconfiguring...")
                return self.get_run_parameters()
        
        # Calculate and display run info
        avg_speed = target_distance / target_time
        
        print("\n" + "="*50)
        print("RUN CONFIGURATION SUMMARY")
        print("="*50)
        print(f"Mode: {run_mode.upper()}")
        print(f"Target Distance: {target_distance:.2f} m")
        print(f"Target Time: {target_time:.1f} s")
        print(f"Average Speed: {avg_speed:.2f} m/s")
        
        if run_mode == "bonus":
            halfway = target_distance / 2.0
            print(f"\nBonus Configuration:")
            print(f"  Halfway point: {halfway:.2f} m")
            print(f"  Can 1 position: ({halfway:.2f}, {config.BONUS_CAN_OFFSET_M:.2f})")
            print(f"  Can 2 gap: {bonus_gap:.2f} m")
            print(f"  Curve region: {halfway-1:.2f}m to {halfway+1:.2f}m")
        
        print("="*50)
        
        # Confirm
        print("\nProceed with this configuration? (y/n): ", end="")
        try:
            response = input().strip().lower()
            if response != 'y':
                print("Reconfiguring...")
                return self.get_run_parameters()
        except KeyboardInterrupt:
            print("\nUsing current configuration")
        
        return target_distance, target_time, run_mode, bonus_gap
    
    def display_results(self, distance, time, target_distance, target_time):
        """
        Display run results.
        
        Args:
            distance: Actual distance traveled (m)
            time: Actual time elapsed (s)
            target_distance: Target distance (m)
            target_time: Target time (s)
        """
        print("\n" + "="*50)
        print("RUN RESULTS")
        print("="*50)
        print(f"Target Distance: {target_distance:.2f} m")
        print(f"Actual Distance: {distance:.3f} m")
        print(f"Distance Error:  {abs(distance - target_distance):.3f} m")
        print()
        print(f"Target Time: {target_time:.1f} s")
        print(f"Actual Time: {time:.2f} s")
        print(f"Time Error:  {abs(time - target_time):.2f} s")
        print("="*50)
