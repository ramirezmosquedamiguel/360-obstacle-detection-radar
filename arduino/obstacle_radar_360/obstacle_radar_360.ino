#include <Servo.h>

// =====================================================
// Radar 360° con 1 servo + 2 HC-SR04 espalda con espalda
// - Un solo servo barre 0..180 (ida y vuelta)
// - Sensor A (frontal): angA = angServo
// - Sensor B (trasero): angB = (angServo + 180) % 360
// - Rango válido: 10..300 cm  (fuera/timeout => -1)
// - Salida serial: angA,distA,angB,distB
//   Ej:  34,125,214,-1
// =====================================================

// ---------------- Pines ----------------
const int TRIG_A = 12;  // Sensor A (frontal)
const int ECHO_A = 11;

const int TRIG_B = 8;   // Sensor B (trasero/opuesto)
const int ECHO_B = 7;

const int SERVO_PIN = 9; // ÚNICO servo

// ---------------- Parámetros ----------------
const int MIN_CM = 10;
const int MAX_CM = 300;

// timeout para ~300 cm (ida y vuelta ~17.5 ms). Dejamos margen.
const unsigned long TIMEOUT_US = 25000UL;

// evita interferencia acústica entre sensores
const unsigned long GAP_BETWEEN_SENSORS_MS = 25;

// asentamiento servo
const int SERVO_SETTLE_MS = 40;

// paso angular
const int STEP_DEG = 4;

// ---------------- Estado ----------------
Servo servoHead;
int angLocal = 0;
int dir = 1;

// ---------------- Medición (retorna cm o -1) ----------------
int medir_cm_int(int trigPin, int echoPin) {
  // pulso trigger estándar
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  // medir eco con timeout
  unsigned long t = pulseIn(echoPin, HIGH, TIMEOUT_US);
  if (t == 0) return -1; // sin eco / fuera de rango

  // convertir a cm
  float cm_f = (t * 0.0343f) / 2.0f;
  int cm = (int)(cm_f + 0.5f); // redondeo

  // rango efectivo 10..300
  if (cm < MIN_CM || cm > MAX_CM) return -1;

  return cm;
}

// ---------------- Impresión 1 frame ----------------
// Formato: angA,distA,angB,distB\n
void imprimir_frame(int angA, int distA, int angB, int distB) {
  Serial.print(angA);
  Serial.print(",");
  Serial.print(distA);   // -1 si no hay lectura
  Serial.print(",");
  Serial.print(angB);
  Serial.print(",");
  Serial.println(distB); // -1 si no hay lectura
}

void setup() {
  Serial.begin(115200);

  pinMode(TRIG_A, OUTPUT);
  pinMode(ECHO_A, INPUT);
  pinMode(TRIG_B, OUTPUT);
  pinMode(ECHO_B, INPUT);

  digitalWrite(TRIG_A, LOW);
  digitalWrite(TRIG_B, LOW);

  servoHead.attach(SERVO_PIN);
  servoHead.write(0);
  delay(500);
}

void loop() {
  // mover servo
  servoHead.write(angLocal);
  delay(SERVO_SETTLE_MS);

  // ángulos globales
  int angA = angLocal;                 // 0..180
  int angB = (angLocal + 180) % 360;   // 180..359

  // medir ambos sensores
  int dA = medir_cm_int(TRIG_A, ECHO_A);
  delay(GAP_BETWEEN_SENSORS_MS);
  int dB = medir_cm_int(TRIG_B, ECHO_B);

  // enviar un solo frame por posición (más fácil en Visual Studio)
  imprimir_frame(angA, dA, angB, dB);

  // barrido ida/vuelta 0..180
  angLocal += STEP_DEG * dir;

  if (angLocal >= 180) {
    angLocal = 180;
    dir = -1;
  } else if (angLocal <= 0) {
    angLocal = 0;
    dir = 1;
  }
}