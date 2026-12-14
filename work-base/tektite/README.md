# Tektite engineering notes

These notes cover [the original sketch](../../rotev.ino). For the current firmware, see [RotEv2](../../RotEv2/RotEv2.ino).


---

## Overview

This is a precision control system for Science Olympiad Electric Vehicle competition using the Tektite Standard Kit. The system supports straight-line runs with optional lateral offset targeting for the bonus challenge.

### Key Features

✅ **Precision Distance Control** - 7.00 to 10.00 meters in 0.01m increments  
✅ **Accurate Timing** - 10.0 to 20.0 seconds in 0.5s increments  
✅ **Bonus Mode** - Target specific lateral offset to pass between cans  
✅ **Multi-Sensor Fusion** - Encoders + IMU + odometry for maximum accuracy  
✅ **Smooth Motion Profile** - 7th-order polynomial acceleration/deceleration  
✅ **Real-time Corrections** - PID control, encoder balancing, lateral tracking  
✅ **Easy Configuration** - Simple parameters for distance, time, and lateral offset  

---

## Hardware Requirements

#