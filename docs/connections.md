# Hardware connections

The prototype uses one servomotor and two HC-SR04 ultrasonic sensors mounted in opposite directions to provide 360-degree coverage during a 0–180-degree mechanical sweep.

## Pin assignment

| Component | Signal | Arduino pin |
|---|---|---:|
| HC-SR04 A | TRIG | 12 |
| HC-SR04 A | ECHO | 11 |
| HC-SR04 B | TRIG | 8 |
| HC-SR04 B | ECHO | 7 |
| Servomotor | Signal | 9 |

## Power connections

### HC-SR04 sensors

| HC-SR04 pin | Connection |
|---|---|
| VCC | 5 V |
| GND | GND |
| TRIG | Assigned Arduino digital output |
| ECHO | Assigned Arduino digital input |

### Servomotor

| Servo wire | Connection |
|---|---|
| Signal | Arduino pin 9 |
| VCC | External regulated 5 V supply |
| GND | Common ground |

> The Arduino, external servo supply and ultrasonic sensors must share a common ground.

## Physical arrangement

The two HC-SR04 sensors are mounted back to back:

- Sensor A covers the local servo angle from 0° to 180°.
- Sensor B covers the opposite direction by adding 180° to the local servo angle.

The global angle for Sensor B is calculated as:

```text
angleB = (angleA + 180) mod 360