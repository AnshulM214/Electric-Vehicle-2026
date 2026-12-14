# System Architecture

Visual overview of the Science Olympiad Electric Vehicle system.

---

## 📊 Hardware Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    POWER DISTRIBUTION                        │
│  Battery (7.4V) → Switch → Motor Drivers (VIN)              │
│                         └→ Pico 2 (VSYS)                     │
│                         └→ Sensors (3.3V/5V)                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                  RASPBERRY PI PICO 2                         │
│                      (RP2350)                                │
│                                                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐            │
│  │   I2C 0    │  │   I2C 1    │  │    PWM     │            │
│  │ GP0 - SDA  │  │ GP2 - SDA  │  │ GP4,6 - M  │            │
│  │ GP1 - SCL  │  │ GP3 - SCL  │  │ GP5,7 - D  │            │
│  └────────────┘  └────────────┘  └────────────┘            │
│         │                │               │                   │
└─────────┼────────────────┼───────────────┼──────────────────┘
          │                │               │
          ▼                ▼               ▼
┌──────────────────┐ ┌──────────┐ ┌───────────────────┐
│   TCA9548A MUX   │ │ MPU6050  │ │  DRV8871 x2       │
│   (I2C 0x70)     │ │   IMU    │ │  Motor Drivers    │
│                  │ │ (0x68)   │ │                   │
│ Ch0 │ Ch1        │ │          │ │ Left │ Right      │
│  │  │  │         │ └──────────┘ └───┬──┴───┬────────┘
│  ▼  │  ▼         │                  │      │
│ AS5600 AS5600    │                  ▼      ▼
│ Left   Right     │              Motor L  Motor R
│ (0x36) (0x36)    │                  │      │
└──────────────────┘                  ▼      ▼
        │      │                    Wheel L  Wheel R
        │      │                      │      │
        └──────┴──────────────────────┴──────┘
         Magnet Sensors on Wheel Axles
```

---

## 💻 Software Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         main.py                              │
│                   (ElectricVehicle Class)                    │
│                                                              │
│  ┌────────────┐  ┌────────────┐  ┌─────────────┐           │
│  │  Sensor    │  │   Motor    │  │    Path     │           │
│  │  Reading   │  │  Control   │  │  Planning   │           │
│  └─────┬──────┘  └─────┬──────┘  └──────┬──────┘           │
│        │               │                │                   │
│        ▼               ▼                ▼                   │
│  ┌─────────────────────────────────────────────┐            │
│  │           Control Loop (100 Hz)             │            │
│  │  1. Read Sensors → 2. Update Odometry →     │            │
│  │  3. Calculate PID → 4. Update Motors        │            │
│  └─────────────────────────────────────────────┘            │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐     ┌──────────────┐     ┌──────────────┐
│  sensors.py   │     │ pid_controller│     │motor_driver  │
│               │     │     .py       │     │    .py       │
│ • AS5600      │     │               │     │              │
│ • MPU6050     │     │ • Distance    │     │ • DRV8871    │
│ • I2CMux      │     │ • Heading     │     │ • PWM        │
│               │     │ • Path        │     │              │
└───────────────┘     └──────────────┘     └──────────────┘
        │                     │                     │
        │                     ▼                     │
        │             ┌──────────────┐              │
        │             │path_planner  │              │
        │             │    .py       │              │
        │             │              │              │
        │             │ • Straight   │              │
        │             │ • Bonus      │              │
        │             └──────────────┘              │
        │                                           │
        └───────────────────┬───────────────────────┘
                            ▼
                    ┌──────────────┐
                    │  config.py   │
                    │              │
                    │ • Pins       │
                    │ • PID Gains  │
                    │ • Limits     │
                    └──────────────┘
```

---

## 🔄 Control Flow

### Initialization Sequence

```
1. Power On
   └→ 2. Initialize I2C Buses
      └→ 3. Detect Devices
         └→ 4. Initialize Sensors
            └→ 5. Initialize Motors
               └→ 6. Initialize PID Controllers
                  └→ 7. Ready for Configuration
```

### Run Sequence

```
┌─────────────────────────────────────────────────────────────┐
│                    PRE-RUN SETUP                            │
├─────────────────────────────────────────────────────────────┤
│ 1. User Interface → Get run parameters                      │
│    • Target distance (7.00-10.00 m)                         │
│    • Target time (10.0-20.0 s)                              │
│    • Run mode (straight/bonus)                              │
│    • Bonus gap (if bonus mode)                              │
│                                                              │
│ 2. Calibration                                              │
│    • IMU calibration (stationary)                           │
│    • Zero encoders                                          │
│    • Reset position/heading                                 │
│                                                              │
│ 3. Wait for Start Button Press                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     MAIN CONTROL LOOP                       │
│                        (100 Hz)                             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────────────────────────────┐           │
│  │ 1. READ SENSORS                              │           │
│  │    • Left Encoder Position                   │           │
│  │    • Right Encoder Position                  │           │
│  │    • IMU Gyro Z (heading rate)               │           │
│  └──────────────────────────────────────────────┘           │
│                       │                                     │
│                       ▼                                     │
│  ┌──────────────────────────────────────────────┐           │
│  │ 2. UPDATE ODOMETRY                           │           │
│  │    • Calculate distance traveled             │           │
│  │    • Calculate velocity                      │           │
│  │    • Update heading (integrate gyro)         │           │
│  │    • Update position (x, y)                  │           │
│  └──────────────────────────────────────────────┘           │
│                       │                                     │
│                       ▼                                     │
│  ┌──────────────────────────────────────────────┐           │
│  │ 3. PATH PLANNING                             │           │
│  │    IF straight mode:                         │           │
│  │       • Target = straight ahead              │           │
│  │    IF bonus mode:                            │           │
│  │       • Calculate target position on curve   │           │
│  │       • Determine curve entry/exit           │           │
│  └──────────────────────────────────────────────┘           │
│                       │                                     │
│                       ▼                                     │
│  ┌──────────────────────────────────────────────┐           │
│  │ 4. CALCULATE CONTROL SIGNALS                 │           │
│  │    • Calculate target speed (distance/time)  │           │
│  │    • Distance PID → base power               │           │
│  │    • Speed adjustment → power correction     │           │
│  │    • Heading PID → steering correction       │           │
│  │    • (Path PID if bonus mode)                │           │
│  └──────────────────────────────────────────────┘           │
│                       │                                     │
│                       ▼                                     │
│  ┌──────────────────────────────────────────────┐           │
│  │ 5. APPLY MOTOR COMMANDS                      │           │
│  │    • Left Power = Base - Steering            │           │
│  │    • Right Power = Base + Steering           │           │
│  │    • Clamp to limits                         │           │
│  │    • Set motor PWM                           │           │
│  └──────────────────────────────────────────────┘           │
│                       │                                     │
│                       ▼                                     │
│  ┌──────────────────────────────────────────────┐           │
│  │ 6. CHECK STOPPING CONDITIONS                 │           │
│  │    • Distance >= Target? → STOP              │           │
│  │    • Time > Max? → STOP                      │           │
│  │    • Otherwise → CONTINUE                    │           │
│  └──────────────────────────────────────────────┘           │
│                       │                                     │
│                       └─→ Loop (10ms delay)                 │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      POST-RUN                               │
├─────────────────────────────────────────────────────────────┤
│ 1. Stop Motors                                              │
│ 2. Display Results                                          │
│    • Final distance vs target                               │
│    • Final time vs target                                   │
│    • Errors                                                 │
│ 3. Ready for next run                                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 PID Control System

### Distance Control (Outer Loop)

```
Target Distance ─┐
                 ├→ [Distance Error] → PID → Base Motor Power
Current Distance ┘

Tuning: KP affects responsiveness, KI eliminates steady-state error, KD reduces overshoot
```

### Speed Control (Inner Loop)

```
Target Speed ─┐
              ├→ [Speed Error] → P Controller → Power Adjustment
Current Speed ┘

Tuning: Proportional only, quick response needed
```

### Heading Control (Parallel)

```
Target Heading ─┐
                ├→ [Heading Error] → PID → Steering Correction
Current Heading ┘

Tuning: KP affects straightness, KD reduces oscillation
```

### Path Following (Bonus Mode Only)

```
Target Position ─┐
                 ├→ [Cross-track Error] → PID → Additional Steering
Current Position ┘

Tuning: KP affects path tracking tightness
```

### Motor Power Combination

```
Left Motor  = Base Power - Steering Correction - Path Correction
Right Motor = Base Power + Steering Correction + Path Correction

(All values clamped to MIN/MAX_MOTOR_POWER)
```

---

## 📡 Communication Interfaces

### I2C Bus 0 (Encoders)
- **Frequency**: 100 kHz
- **Devices**: TCA9548A Multiplexer (0x70)
  - Channel 0: AS5600 Left (0x36)
  - Channel 1: AS5600 Right (0x36)
- **Purpose**: Wheel position sensing for odometry

### I2C Bus 1 (IMU)
- **Frequency**: 100 kHz
- **Devices**: MPU6050 (0x68)
- **Purpose**: Heading and tilt sensing

### PWM Outputs (Motors)
- **Frequency**: 1000 Hz
- **Resolution**: 16-bit (0-65535)
- **Channels**: 4 (2 motors × 2 pins each)
- **Purpose**: Motor speed and direction control

### GPIO (User Interface)
- **Start Button**: GP8 (input with pull-up)
- **Status LED**: GP9 (output)
- **Purpose**: User interaction and status indication

---

## 🗂️ File Structure

```
SciOly_EV/
│
├── README.md              # Main documentation
├── QUICKSTART.md          # Quick setup guide
├── WIRING.md              # Complete wiring diagrams
├── ARCHITECTURE.md        # This file - system architecture
│
├── config.py              # Configuration and parameters
├── main.py                # Main control program
│
├── pid_controller.py      # PID controller implementation
├── sensors.py             # Sensor drivers (encoders, IMU, mux)
├── motor_driver.py        # Motor driver (DRV8871)
├── path_planner.py        # Path planning (straight/bonus)
├── user_interface.py      # User configuration interface
│
├── i2c_scan.py            # Utility: Scan I2C buses
├── test_motors.py         # Utility: Test motor drivers
├── test_sensors.py        # Utility: Test sensors
└── calibrate.py           # Utility: Calibration wizard
```

---

## ⚡ Performance Characteristics

### Control Loop Timing
- **Main Loop**: 100 Hz (10ms period)
- **Sensor Updates**: 100 Hz
- **PID Updates**: 100 Hz
- **Debug Output**: 10 Hz (when enabled)

### Accuracy Targets
- **Distance**: ±10mm (±1cm)
- **Time**: ±0.2s
- **Heading**: ±2° straight line
- **Path Following**: ±50mm from target

### Response Times
- **Start to full speed**: ~500ms (configurable)
- **Full speed to stop**: ~500ms (configurable)
- **Heading correction**: <200ms
- **Path correction**: <300ms

### Resource Usage
- **CPU**: ~20% at 133MHz (plenty of headroom)
- **Memory**: ~50KB RAM, ~100KB Flash
- **Power**: ~100mA (Pico) + motors (500mA-7A depending on load)

---

## 🔒 Safety Features

### Software Safeguards
- Maximum run time limit (30s default)
- Motor power limits (MAX_MOTOR_POWER)
- PID output clamping (anti-windup)
- Encoder validation
- I2C error handling

### Hardware Safeguards
- Battery fuse/current limiter
- Motor driver thermal protection
- Decoupling capacitors
- Pull-up/pull-down resistors
- Emergency stop button (user-accessible)

---

## 🎓 Design Decisions

### Why Dual I2C?
- **AS5600 encoders** have fixed address (0x36)
- **Multiplexer** allows two identical devices
- **Separate IMU bus** reduces communication conflicts
- **Pico 2** has hardware I2C support on both buses

### Why PID Control?
- **Proportional**: Quick response to errors
- **Integral**: Eliminates steady-state offset
- **Derivative**: Reduces overshoot and oscillation
- **Industry standard** for motor control

### Why Magnetic Encoders?
- **Non-contact**: No mechanical wear
- **High resolution**: 12-bit = 4096 positions/rev
- **Compact**: Small sensor footprint
- **Reliable**: Works in dusty environments

### Why IMU for Heading?
- **Complements encoders**: Detects wheel slip
- **Fast update rate**: 100Hz
- **6-axis data**: Future tilt compensation possible
- **Inexpensive**: GY521 modules widely available

---

## 🔮 Future Enhancements

### Software
- [ ] Adaptive PID (auto-tuning)
- [ ] Data logging to SD card
- [ ] Wireless configuration (ESP32 add-on)
- [ ] OLED display for debugging
- [ ] Multiple saved profiles
- [ ] Kalman filter for sensor fusion

### Hardware
- [ ] Voltage monitoring (battery level)
- [ ] Current sensing (power analysis)
- [ ] RGB status LED (better feedback)
- [ ] Bluetooth module (wireless control)
- [ ] LiDAR for obstacle detection
- [ ] Camera for line following

### Competition Features
- [ ] Auto-start with light/sound trigger
- [ ] Multi-segment path planning
- [ ] Predictive time control
- [ ] Terrain adaptation
- [ ] Temperature compensation

---

## 📚 References

### Standards & Protocols
- **I2C**: Philips I²C-bus specification (400kHz capable)
- **PWM**: Standard motor control (1-20kHz typical)
- **UART**: 115200 baud for serial console

### Sensor Specifications
- **AS5600**: 12-bit resolution = 0.088° angular resolution
- **MPU6050**: ±250°/s gyro, ±2g accel, 16-bit ADC
- **DRV8871**: 3.6A continuous, 6.5V-45V operating

### Control Theory
- **PID**: Ziegler-Nichols tuning method compatible
- **Dead Reckoning**: Encoder-based odometry
- **Complementary Filter**: IMU gyro + accel fusion
- **Pure Pursuit**: Path following algorithm basis

---

*This architecture is designed for Science Olympiad Division B/C Electric Vehicle competition.*

**Last Updated**: 2026-01-12
