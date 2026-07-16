# Hardware Connections

The prototype uses one servomotor and two HC-SR04 ultrasonic sensors mounted in opposite directions.

The servomotor performs a mechanical sweep from 0° to 180°. Because the sensors face opposite directions, their combined measurements provide angular coverage from 0° to 359°.

## Components

- Arduino-compatible board
- 2 × HC-SR04 ultrasonic sensors
- 1 × servomotor
- External regulated 5 V supply for the servomotor
- USB cable for serial communication
- Jumper wires
- Common ground connection
- Optional decoupling capacitor for the servo supply

## Pin assignment

| Component | Signal | Arduino pin |
|---|---|---:|
| HC-SR04 A | TRIG | 12 |
| HC-SR04 A | ECHO | 11 |
| HC-SR04 B | TRIG | 8 |
| HC-SR04 B | ECHO | 7 |
| Servomotor | Signal | 9 |

## HC-SR04 A connections

| HC-SR04 A pin | Connection |
|---|---|
| VCC | Arduino 5 V |
| GND | Common GND |
| TRIG | Arduino digital pin 12 |
| ECHO | Arduino digital pin 11 |

## HC-SR04 B connections

| HC-SR04 B pin | Connection |
|---|---|
| VCC | Arduino 5 V |
| GND | Common GND |
| TRIG | Arduino digital pin 8 |
| ECHO | Arduino digital pin 7 |

## Servomotor connections

| Servo connection | Connection |
|---|---|
| Signal | Arduino digital pin 9 |
| VCC | External regulated 5 V supply |
| GND | Common GND |

> The Arduino, ultrasonic sensors and external servo supply must share a common ground.

Powering the servomotor from an external regulated supply is recommended because current peaks may produce voltage drops, unstable measurements or Arduino resets.

A capacitor placed close to the servo power input may help reduce supply disturbances.

## Physical arrangement

The two HC-SR04 sensors are mounted back to back on the same moving support.

- Sensor A measures in the direction corresponding to the local servo angle.
- Sensor B measures in the opposite direction.
- The servo moves mechanically between 0° and 180°.
- The opposite sensor provides the complementary angular sector.

The global angles are calculated as:

```text
angleA = servoAngle
angleB = (servoAngle + 180) mod 360
```

Examples:

| Servo angle | Sensor A angle | Sensor B angle |
|---:|---:|---:|
| 0° | 0° | 180° |
| 45° | 45° | 225° |
| 90° | 90° | 270° |
| 135° | 135° | 315° |
| 180° | 180° | 0° |

## Serial communication

The Arduino communicates with the Python interface through USB serial communication.

Configuration:

| Parameter | Value |
|---|---:|
| Baud rate | 115200 |
| Data separator | Comma |
| Frames per position | 1 |
| Fields per frame | 4 |

Each frame uses this format:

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
- Sensor B measurement: invalid
- `-1` represents a timeout or a measurement outside the accepted range

## Measurement configuration

| Parameter | Value |
|---|---:|
| Minimum valid distance | 10 cm |
| Maximum valid distance | 300 cm |
| Angular step | 4° |
| Mechanical sweep | 0°–180° |
| Combined angular coverage | 0°–359° |
| Echo timeout | 25000 µs |
| Servo settling time | 40 ms |
| Delay between sensors | 25 ms |

The delay between ultrasonic measurements reduces the possibility of acoustic interference between the two HC-SR04 sensors.

## Python serial port

The current Python interface is configured to use:

```python
PORT = "COM9"
BAUD = 115200
```

The `PORT` value must be changed when the Arduino is assigned a different serial port.

On Windows, the active port can be checked in:

```text
Arduino IDE → Tools → Port
```

The Arduino IDE Serial Monitor must be closed before starting the Python interface because only one application should access the serial port at a time.

## Important notes

- Do not connect or disconnect components while the system is powered.
- Verify the polarity of the servo power supply.
- Keep all grounds connected together.
- Confirm that both sensors are physically oriented in opposite directions.
- Close any other software using the Arduino serial port before starting Python.
- Measurements outside 10–300 cm are transmitted as `-1`.