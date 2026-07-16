# 360° Obstacle Detection Radar

Arduino-based obstacle detection prototype that combines two HC-SR04 ultrasonic sensors, one servomotor, serial communication and a Python graphical interface.

The two sensors are mounted back to back and rotate through a mechanical sweep of 0° to 180°. Their opposite orientations provide combined angular coverage from 0° to 359°.

> This project is an academic prototype. It is not an automotive-grade, safety-certified or production-ready perception system.

## Demonstration

### Physical prototype

![Physical prototype](assets/physical-prototype.jpeg)

*Two HC-SR04 ultrasonic sensors mounted in opposite directions on a servomotor-driven support.*

### Functional system

![Functional system demonstration](assets/functional-system.gif)

*Original functional test showing the servomotor-driven ultrasonic radar during operation.*

### Python radar interface

![Radar interface](assets/radar-interface.jpeg)

*Real-time visualization of angular position and obstacle distance.*

## Overview

The system uses a single servomotor to move two ultrasonic sensors mounted back to back.

Sensor A measures the direction corresponding to the local servomotor angle. Sensor B measures the opposite direction by adding 180° to the same angular position.

```text
Sensor A angle = servo angle
Sensor B angle = (servo angle + 180) mod 360
```

For every servo position, the Arduino:

1. Moves the servomotor.
2. Waits for mechanical stabilization.
3. Measures the distance with Sensor A.
4. Introduces a delay to reduce acoustic interference.
5. Measures the distance with Sensor B.
6. Sends both angles and distances through USB serial communication.
7. Advances to the next angular position.

The Python application receives the measurements and displays them on a circular radar interface.

## System architecture

```text
HC-SR04 Sensor A ─┐
                  ├── Arduino ── USB Serial ── Python / Tkinter interface
HC-SR04 Sensor B ─┘
          │
     Servomotor
```

## Main features

- Combined 360-degree angular representation
- Two HC-SR04 ultrasonic sensors
- One servomotor with bidirectional sweep
- Distance measurement from 10 to 300 cm
- Serial communication at 115200 baud
- Invalid-measurement handling using `-1`
- Real-time Python visualization
- Two independent radar needles
- Distance-based point classification
- Automatic clearing at the sweep endpoints
- Separation between sensor measurements to reduce acoustic interference

## Hardware

- Arduino-compatible board
- 2 × HC-SR04 ultrasonic sensors
- 1 × servomotor
- External regulated 5 V supply for the servomotor
- Jumper wires
- USB cable
- Optional decoupling capacitor

Detailed wiring information is available in:

[Hardware connections](docs/connections.md)

## Pin assignment

| Component | Signal | Arduino pin |
|---|---|---:|
| HC-SR04 A | TRIG | 12 |
| HC-SR04 A | ECHO | 11 |
| HC-SR04 B | TRIG | 8 |
| HC-SR04 B | ECHO | 7 |
| Servomotor | Signal | 9 |

> The Arduino, sensors and external servomotor supply must share a common ground.

## Measurement configuration

| Parameter | Value |
|---|---:|
| Minimum valid distance | 10 cm |
| Maximum valid distance | 300 cm |
| Angular step | 4° |
| Mechanical sweep | 0°–180° |
| Combined representation | 0°–359° |
| Echo timeout | 25000 µs |
| Servo settling time | 40 ms |
| Delay between sensors | 25 ms |
| Serial baud rate | 115200 |

Measurements outside the accepted range or measurements that reach the timeout are transmitted as:

```text
-1
```

## Serial protocol

The Arduino sends one comma-separated frame for every servo position.

Format:

```text
angleA,distanceA,angleB,distanceB
```

Example:

```text
36,128,216,-1
```

Interpretation:

- Sensor A angle: 36°
- Sensor A distance: 128 cm
- Sensor B angle: 216°
- Sensor B did not obtain a valid measurement

## Radar visualization

The Python interface represents the measurements using a circular radar with a maximum scale of 300 cm.

Distance categories:

| Distance | Visual category |
|---:|---|
| 10–49 cm | `<50cm` |
| 50–149 cm | `<150cm` |
| 150–249 cm | `<250cm` |
| 250–300 cm | `<300cm` |
| Invalid or out of range | `OUT` |

The interface uses:

- Cyan needle for Sensor A
- Magenta needle for Sensor B
- Red points for close obstacles
- Yellow points for intermediate distances
- Green points for longer distances
- White points for the outer measurement range

## Repository structure

```text
360-obstacle-detection-radar/
├── arduino/
│   └── obstacle_radar_360/
│       └── obstacle_radar_360.ino
├── python/
│   ├── radar_interface.py
│   └── requirements.txt
├── assets/
│   ├── functional-device.jpeg
│   ├── physical-prototype.jpeg
│   └── radar-interface.jpeg
├── docs/
│   └── connections.md
├── .gitignore
└── README.md
```

## Arduino setup

1. Open:

```text
arduino/obstacle_radar_360/obstacle_radar_360.ino
```

2. Select the correct Arduino board.

3. Select the corresponding serial port.

4. Compile and upload the sketch.

5. Close the Arduino Serial Monitor before starting the Python interface.

Only one application should access the serial port at a time.

## Python setup

Navigate to the Python folder:

```bash
cd python
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

## Serial-port configuration

Before running the interface, open:

```text
python/radar_interface.py
```

Locate:

```python
PORT = "COM9"
BAUD = 115200
```

Change `COM9` to the serial port assigned to the Arduino.

On Windows, the port can be checked in:

```text
Arduino IDE → Tools → Port
```

## Running the interface

From the `python` folder, execute:

```bash
python radar_interface.py
```

The interface should open and begin reading serial frames from the Arduino.

## Validation status

The physical prototype was assembled and functionally validated during its original development.

The available evidence includes:

- Physical assembly of the sensors and servomotor
- Operation of the complete prototype
- Real-time Python radar visualization
- Obstacle representation from ultrasonic measurements

The repository was subsequently reorganized for portfolio documentation.

The hardware has not been reassembled and re-tested after this repository reorganization.

## Current limitations

- Ultrasonic measurements depend on obstacle shape, material and orientation.
- Soft or angled surfaces may produce weak reflections.
- The two sensors can produce acoustic interference.
- The effective measurement range may be lower than the theoretical sensor range.
- Servo movement limits the update speed.
- The serial port is currently configured directly in the Python source code.
- The graphical interface does not automatically reconnect after a serial disconnection.
- The prototype has not been tested as an automotive safety system.
- The system does not replace certified automotive perception sensors.

## Future improvements

- Serial-port selection from the graphical interface
- Automatic serial reconnection
- Data logging to CSV
- Configurable measurement range
- Adjustable distance thresholds
- Median or moving-average filtering
- Timestamped measurements
- Improved mechanical mounting
- Measurement-accuracy characterization
- Separation of serial communication and visualization modules
- Migration to a non-blocking Arduino control loop

## Technologies

### Embedded system

- Arduino
- C++
- Servo library
- HC-SR04 ultrasonic sensing
- Serial communication

### Software

- Python
- Tkinter
- PySerial
- Real-time data visualization

## Author

**Miguel Ángel Ramírez Mosqueda**

Automotive Systems Engineering student focused on embedded systems, automotive electronics, sensor integration and intelligent vehicle technologies.

[GitHub profile](https://github.com/ramirezmosquedamiguel)