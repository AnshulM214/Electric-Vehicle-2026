# Electric Vehicle 2026

**[States final code · RotEv2.ino](RotEv2/RotEv2.ino)**

Our Science Olympiad Electric Vehicle project went through four builds. [Read the build story](blog/four-builds.md) for how we got from a custom prototype to a Tektite kit with upgraded encoders and a scope.

## How we split the work

My partner led the mechanical work across our four builds. I led the programming, using wheel encoder readings to track distance, control speed, and steer through the gap between two cans.

One problem took both sides of the project to solve. My code assumed the car started at zero degrees. We used a scope in a 3D-printed housing to line up the car with the target before each run.

## States final firmware

Open [RotEv2.ino](RotEv2/RotEv2.ino) in the Arduino IDE with the `TektiteRotEv` library installed. The sketch combines encoder tracking, speed control, and bonus mode in one file. The States sketch defaults to a 770 cm target distance, 11.5 seconds, and bonus mode with a 6.5 cm can gap. It calculates the lateral target from the can edge and half the gap.

[Previous RotEv2 version](https://github.com/AnshulM214/Electric-Vehicle-2026/blob/888678f073ce324b02b2353f7cd096829e8035b4/RotEv2/RotEv2.ino)

## Earlier builds and engineering notes

The [work base](work-base/) collects the engineering guides for the earlier code. Their settings may differ from RotEv2.

| Build | Code | Engineering notes |
| --- | --- | --- |
| Original Tektite controller | [rotev.ino](rotev.ino) | [Guide index](work-base/tektite/INDEX.md) · [Calibration](work-base/tektite/CALIBRATION_WORKSHEET.md) |
| Custom Raspberry Pi Pico 2 | [main.py](custom/main.py) · [Single-file version](custom/electric_vehicle.py) | [Setup](work-base/custom/README.md) · [Wiring](work-base/custom/WIRING.md) |

The [custom prototype](custom/) came from [EV_Code](https://github.com/AnshulM214/EV_Code/tree/18e658b71a89262180aa344eb5b5e5e60506143e). The Pololu Zumo and LEGO EV3 builds are covered in the blog only.
