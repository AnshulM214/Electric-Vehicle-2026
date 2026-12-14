# Science Olympiad Electric Vehicle - Wiring Diagram

## PCB Stack Configuration
- **Bottom PCB**: Raspberry Pi Pico 2
- **Top PCB**: Motor drivers, sensors, and power distribution

## Component Overview
- **Microcontroller**: Raspberry Pi Pico 2 (RP2350)
- **Motors**: 2x 500 RPM DC motors with DRV8871 drivers (3.6A each)
- **Encoders**: 2x AS5600 12-bit magnetic encoders (I2C)
- **IMU**: MPU6050 (GY521) 6-axis accelerometer/gyroscope (I2C)
- **Wheels**: 48mm diameter
- **Gear Ratio**: 1:1
- **Start Button**: Momentary push button with pull-down resistor

---

## Pin Assignments

### Power Distribution
```
Battery (+) ──┬─→ Motor Driver VIN (both)
              ├─→ VSYS (Pico 2 - Pin 39)
              └─→ Sensor VCC (via regulator if needed)

Battery (-) ──┴─→ Common Ground (GND)
```

### I2C Bus 0 (Primary) - Encoders
```
GP0 (Pin 1)  → I2C0 SDA (AS5600 Left Encoder)
GP1 (Pin 2)  → I2C0 SCL (AS5600 Left Encoder)

Connected Devices:
- AS5600 Left Encoder (Address: 0x36)
- AS5600 Right Encoder (Address: 0x36 - same address, see note below)
```

### I2C Bus 1 (Secondary) - IMU
```
GP2 (Pin 4)  → I2C1 SDA (MPU6050)
GP3 (Pin 5)  → I2C1 SCL (MPU6050)

Connected Devices:
- MPU6050 IMU (Address: 0x68 or 0x69)
```

**Note on AS5600 Addressing**: Both AS5600 encoders have the same I2C address (0x36) which cannot be changed. Solutions:
1. **Option A (Recommended)**: Use I2C multiplexer (TCA9548A) on I2C0
2. **Option B**: Connect second encoder to I2C1 with IMU sharing the bus
3. **Option C**: Use analog output mode for one encoder

**For this design, we'll use Option A with I2C multiplexer**

---

## Detailed Pin Configuration

### Raspberry Pi Pico 2 Pinout

```
┌─────────────────────────────────────┐
│  Raspberry Pi Pico 2 (RP2350)       │
├─────────────────────────────────────┤
│ GP0  (Pin 1)  - I2C0 SDA (Encoders) │
│ GP1  (Pin 2)  - I2C0 SCL (Encoders) │
│ GND  (Pin 3)  - Ground              │
│ GP2  (Pin 4)  - I2C1 SDA (IMU)      │
│ GP3  (Pin 5)  - I2C1 SCL (IMU)      │
│ GP4  (Pin 6)  - Motor L PWM         │
│ GP5  (Pin 7)  - Motor L DIR         │
│ GND  (Pin 8)  - Ground              │
│ GP6  (Pin 9)  - Motor R PWM         │
│ GP7  (Pin 10) - Motor R DIR         │
│ GP8  (Pin 11) - Start Button        │
│ GP9  (Pin 12) - Status LED          │
│ GND  (Pin 13) - Ground              │
│ ...                                 │
│ VSYS (Pin 39) - Power Input (5V)    │
│ GND  (Pin 38) - Ground              │
└─────────────────────────────────────┘
```

---

## Motor Driver Connections (DRV8871)

### Left Motor Driver
```
DRV8871 #1 (Left Motor)
├─ VIN      → Battery (+) 5-12V
├─ GND      → Common Ground
├─ IN1 (PWM)→ GP4 (Pico Pin 6)
├─ IN2 (DIR)→ GP5 (Pico Pin 7)
├─ OUT1     → Motor Left (+)
└─ OUT2     → Motor Left (-)
```

### Right Motor Driver
```
DRV8871 #2 (Right Motor)
├─ VIN      → Battery (+) 5-12V
├─ GND      → Common Ground
├─ IN1 (PWM)→ GP6 (Pico Pin 9)
├─ IN2 (DIR)→ GP7 (Pico Pin 10)
├─ OUT1     → Motor Right (+)
└─ OUT2     → Motor Right (-)
```

**DRV8871 Control Logic:**
- Forward: IN1=PWM, IN2=LOW
- Reverse: IN1=LOW, IN2=PWM
- Brake: IN1=HIGH, IN2=HIGH
- Coast: IN1=LOW, IN2=LOW

---

## I2C Multiplexer (TCA9548A) - For Dual Encoders

```
TCA9548A I2C Multiplexer
├─ VCC → 3.3V (Pico Pin 36)
├─ GND → Ground
├─ SDA → GP0 (I2C0 SDA)
├─ SCL → GP1 (I2C0 SCL)
├─ SD0 → AS5600 Left Encoder SDA
├─ SC0 → AS5600 Left Encoder SCL
├─ SD1 → AS5600 Right Encoder SDA
└─ SC1 → AS5600 Right Encoder SCL

TCA9548A Address: 0x70 (default)
```

---

## Encoder Connections (AS5600)

### Left Encoder (via Multiplexer Channel 0)
```
AS5600 Left Encoder
├─ VCC → 3.3V or 5V
├─ GND → Ground
├─ SDA → TCA9548A SD0
├─ SCL → TCA9548A SC0
├─ DIR → Not Connected
└─ OUT → Not Connected (using I2C mode)

I2C Address: 0x36
```

### Right Encoder (via Multiplexer Channel 1)
```
AS5600 Right Encoder
├─ VCC → 3.3V or 5V
├─ GND → Ground
├─ SDA → TCA9548A SD1
├─ SCL → TCA9548A SC1
├─ DIR → Not Connected
└─ OUT → Not Connected (using I2C mode)

I2C Address: 0x36
```

**Magnetic Setup:**
- Mount diametrically magnetized disc magnet on wheel axle
- AS5600 positioned directly above/below magnet center
- Distance: 0.5-3mm from magnet surface
- Magnet diameter: 6mm recommended

---

## IMU Connection (MPU6050)

```
MPU6050 (GY521 Module)
├─ VCC → 3.3V (Pico Pin 36)
├─ GND → Ground
├─ SDA → GP2 (I2C1 SDA)
├─ SCL → GP3 (I2C1 SCL)
├─ XDA → Not Connected
├─ XCL → Not Connected
├─ AD0 → GND (Address 0x68) or VCC (Address 0x69)
└─ INT → Not Connected (optional: connect to GP for interrupts)

I2C Address: 0x68 (AD0=GND) or 0x69 (AD0=VCC)
```

---

## Start Button

```
Start Button Circuit
├─ One terminal → GP8 (Pico Pin 11)
└─ Other terminal → GND

Internal pull-up resistor enabled in software
Button press = LOW (0), Button release = HIGH (1)
```

---

## Status LED (Optional)

```
Status LED Circuit
├─ GP9 (Pico Pin 12) → 220Ω Resistor → LED Anode (+)
└─ LED Cathode (-) → GND
```

---

## Power Supply Recommendations

### Battery Options
1. **Li-Po 2S (7.4V)**: Recommended for balance of power and weight
2. **Li-Po 3S (11.1V)**: More power, heavier
3. **AA/AAA Pack (6V)**: Lighter, less power

### Power Distribution
```
Battery Pack
├─ (+) ──┬─→ Power Switch
│        └─→ Motor Drivers VIN
│
├─ (+) ──→ Pico VSYS (via switch)
│
└─ (-) ──→ Common Ground
```

### Current Requirements
- Pico 2: ~100mA (active)
- Motors (2x): 500mA nominal, 3.6A stall (each)
- Sensors: ~20mA total
- **Total Peak**: ~7.5A
- **Recommended Battery**: 2000+ mAh with 10C+ discharge

---

## Decoupling Capacitors (Important!)

Add ceramic capacitors near each IC:
- **Pico 2 VSYS**: 10µF + 100nF
- **Each Motor Driver**: 100µF + 100nF (near VIN)
- **Each Sensor**: 100nF (near VCC)
- **Motor Terminals**: 100nF across each motor

---

## PCB Layout Recommendations

### Bottom PCB (Pico 2)
- Mount Pico 2 with female headers
- Route I2C traces together (keep short)
- Add test points for I2C buses
- Ground plane on bottom layer

### Top PCB (Drivers & Sensors)
- Motor drivers at edges (heat dissipation)
- I2C multiplexer near Pico connection
- Sensors mounted for easy access
- Separate motor power traces from logic

### Stacking
- Use 10-15mm standoffs between PCBs
- Connect with male headers
- Ensure wire management for motors/encoders
- Access to start button on top layer

---

## Wiring Checklist

- [ ] Power supply connected and switched
- [ ] All grounds connected to common ground
- [ ] I2C0 pull-up resistors (2.2kΩ - 4.7kΩ to 3.3V)
- [ ] I2C1 pull-up resistors (2.2kΩ - 4.7kΩ to 3.3V)
- [ ] Motor driver inputs connected correctly
- [ ] Encoders positioned correctly over magnets
- [ ] IMU mounted securely (arrows pointing forward)
- [ ] Start button with pull-up enabled
- [ ] Decoupling capacitors installed
- [ ] Motor polarity marked
- [ ] Battery polarity verified
- [ ] LED status indicator working

---

## Testing Procedure

1. **Power Test**: Measure voltages with multimeter
2. **I2C Scan**: Run i2c_scan.py to detect all devices
3. **Motor Test**: Test each motor individually
4. **Encoder Test**: Verify encoder readings change with wheel rotation
5. **IMU Test**: Verify gyro and accelerometer data
6. **Button Test**: Verify button press detection
7. **Integrated Test**: Run main.py with calibration mode

---

## Troubleshooting

### I2C Devices Not Detected
- Check pull-up resistors (2.2kΩ - 4.7kΩ)
- Verify power to all devices (3.3V)
- Check SDA/SCL connections
- Try lower I2C frequency (100kHz)

### Motors Not Running
- Check battery voltage (>6V)
- Verify motor driver connections
- Test motors directly with battery
- Check PWM signal with oscilloscope

### Encoders Reading 0
- Verify magnet positioning (0.5-3mm)
- Check magnet polarity (diametric)
- Verify I2C multiplexer channel selection
- Try reading raw angle register (0x0C)

### IMU Unstable
- Ensure IMU is securely mounted
- Add decoupling capacitor
- Calibrate IMU before each run
- Check for electromagnetic interference from motors

---

## I2C Address Summary

| Device | Bus | Address | Notes |
|--------|-----|---------|-------|
| TCA9548A Multiplexer | I2C0 | 0x70 | Default |
| AS5600 Left Encoder | I2C0 Ch0 | 0x36 | Via multiplexer |
| AS5600 Right Encoder | I2C0 Ch1 | 0x36 | Via multiplexer |
| MPU6050 IMU | I2C1 | 0x68 | AD0=GND |

---

## Safety Notes

⚠️ **Important Safety Considerations:**
- Add fuse/current limiter on battery line
- Ensure proper battery charging (use balanced charger for Li-Po)
- Never short motor driver outputs
- Heat sinks on motor drivers if running >2A continuous
- Secure all connections (vibration during runs)
- Add power LED indicator
- Emergency stop accessible
- Insulate all exposed connections

---

## Competition Setup

Before each run:
1. Charge battery fully
2. Verify all connections tight
3. Calibrate IMU (device stationary)
4. Reset encoder positions
5. Input target distance and time
6. Configure bonus path if applicable
7. Place on start line
8. Press start button when ready

---

## Advanced Features (Optional)

- **Voltage Monitoring**: Add voltage divider to GP26-28 (ADC pins)
- **SD Card Logging**: Add SD card module for data logging
- **Display**: Add OLED display (I2C or SPI) for debugging
- **Wireless**: Add ESP32 for wireless configuration/monitoring
- **Current Sensing**: Add ACS712 current sensor for power monitoring
