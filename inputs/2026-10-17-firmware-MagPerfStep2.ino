// MagPerf Step 2 logger
// LDC1101 Click (SPI) + DS18B20 temperature + servo "heartbeat", all on the ESP32's clock,
// streamed as one CSV over USB serial (115200 baud).
//
// Libraries (Arduino IDE > Tools > Manage Libraries): OneWire, DallasTemperature, ESP32Servo
// Board: ESP32 Dev Module
//
// Wiring (change the pin numbers below to match yours):
//   Click 3V3 -> ESP32 3V3, Click GND -> ESP32 GND
//   Click SCK -> GPIO 18, SDO (MISO) -> GPIO 19, SDI (MOSI) -> GPIO 23, CS -> GPIO 5
//   DS18B20 data -> GPIO 4 with a 4.7k resistor to 3V3
//   Servo signal -> GPIO 13. Servo power from the 4xAA pack; servo GND wired straight
//   to an ESP32 GND pin, NOT through the breadboard rail the Click uses.
//
// Anything you type in the Serial Monitor is written into the log as "# note: ...",
// so you can label runs (e.g. "dry run 5cm 3mL").

#include <SPI.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <ESP32Servo.h>

const int PIN_SCK = 18;
const int PIN_MISO = 19;
const int PIN_MOSI = 23;
const int PIN_CS = 5;
const int PIN_TEMP = 4;
const int PIN_SERVO = 13;

const int SAMPLE_HZ = 100;

const bool SERVO_ENABLED = true;
const int BEAT_BPM = 60;
const int SERVO_REST_DEG = 0;
const int SERVO_PUSH_DEG = 60;
const unsigned long PUSH_MS = 150;

// LDC1101 registers (TI LDC1101 datasheet)
const uint8_t REG_RP_SET = 0x01;
const uint8_t REG_DIG_CONFIG = 0x04;
const uint8_t REG_START_CONFIG = 0x0B;
const uint8_t REG_STATUS = 0x20;
const uint8_t REG_RP_DATA_LSB = 0x21;
const uint8_t REG_RP_DATA_MSB = 0x22;
const uint8_t REG_L_DATA_LSB = 0x23;
const uint8_t REG_L_DATA_MSB = 0x24;
const uint8_t REG_CHIP_ID = 0x3F;
const uint8_t LDC1101_CHIP_ID = 0xD4;

const uint8_t MODE_ACTIVE = 0x00;
const uint8_t MODE_SLEEP = 0x01;
const uint8_t STATUS_NO_SENSOR_OSC = 0x80;

// RP_SET: RPMAX/RPMIN range; 0x07 is the chip default. Tune to your coil later.
const uint8_t RP_SET_VALUE = 0x07;
// DIG_CONFIG: MIN_FREQ = 0 (500 kHz), RESP_TIME = 7 (6144 cycles, best resolution)
const uint8_t DIG_CONFIG_VALUE = 0x07;

SPISettings ldcSpi(1000000, MSBFIRST, SPI_MODE0);
OneWire oneWire(PIN_TEMP);
DallasTemperature tempSensor(&oneWire);
Servo servo;

bool ldcOk = false;
float tempC = NAN;
unsigned long tempRequestMs = 0;

unsigned long nextSampleUs = 0;
unsigned long nextBeatMs = 0;
unsigned long beatStartUs = 0;
unsigned long beatStartMs = 0;
unsigned long beatCount = 0;
int servoDeg = SERVO_REST_DEG;
String note = "";

uint8_t ldcRead(uint8_t reg) {
  SPI.beginTransaction(ldcSpi);
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg | 0x80);
  uint8_t value = SPI.transfer(0x00);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  return value;
}

void ldcWrite(uint8_t reg, uint8_t value) {
  SPI.beginTransaction(ldcSpi);
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg & 0x7F);
  SPI.transfer(value);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
}

// LSB must be read first; that latches the matching MSB
uint16_t ldcRead16(uint8_t lsbReg, uint8_t msbReg) {
  uint8_t lsb = ldcRead(lsbReg);
  uint8_t msb = ldcRead(msbReg);
  return ((uint16_t) msb << 8) | lsb;
}

void setup() {
  Serial.begin(115200);
  delay(500);

  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, PIN_CS);

  uint8_t chipId = ldcRead(REG_CHIP_ID);
  ldcOk = chipId == LDC1101_CHIP_ID;
  Serial.printf("# LDC1101 chip id 0x%02X (expected 0x%02X): %s\n", chipId, LDC1101_CHIP_ID,
                ldcOk ? "OK" : "NOT FOUND, check wiring/CS pin");

  if (ldcOk) {
    ldcWrite(REG_START_CONFIG, MODE_SLEEP);
    ldcWrite(REG_RP_SET, RP_SET_VALUE);
    ldcWrite(REG_DIG_CONFIG, DIG_CONFIG_VALUE);
    ldcWrite(REG_START_CONFIG, MODE_ACTIVE);
    delay(10);
  }

  tempSensor.begin();
  tempSensor.setWaitForConversion(false);
  Serial.printf("# DS18B20 sensors found: %d\n", tempSensor.getDeviceCount());
  tempSensor.requestTemperatures();
  tempRequestMs = millis();

  if (SERVO_ENABLED) {
    servo.setPeriodHertz(50);
    servo.attach(PIN_SERVO, 500, 2400);
    servo.write(SERVO_REST_DEG);
  }
  Serial.printf("# sample_hz=%d servo=%s bpm=%d push_deg=%d\n", SAMPLE_HZ,
                SERVO_ENABLED ? "on" : "off", BEAT_BPM, SERVO_PUSH_DEG);
  Serial.println("t_us,rp_raw,l_raw,osc_ok,temp_c,servo_deg,beat_n,beat_t_us");

  nextSampleUs = micros();
  nextBeatMs = millis() + 1000;
}

void updateTemperature() {
  if (millis() - tempRequestMs < 800) return;
  float reading = tempSensor.getTempCByIndex(0);
  tempC = reading == DEVICE_DISCONNECTED_C ? NAN : reading;
  tempSensor.requestTemperatures();
  tempRequestMs = millis();
}

void updateServo() {
  if (!SERVO_ENABLED) return;
  unsigned long now = millis();
  if ((long) (now - nextBeatMs) >= 0) {
    servoDeg = SERVO_PUSH_DEG;
    servo.write(servoDeg);
    beatStartUs = micros();
    beatStartMs = now;
    beatCount++;
    nextBeatMs += 60000UL / BEAT_BPM;
  } else if (servoDeg == SERVO_PUSH_DEG && now - beatStartMs >= PUSH_MS) {
    servoDeg = SERVO_REST_DEG;
    servo.write(servoDeg);
  }
}

void readNotes() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (note.length() > 0) Serial.println("# note: " + note);
      note = "";
    } else {
      note += c;
    }
  }
}

void loop() {
  readNotes();
  updateServo();
  updateTemperature();

  unsigned long now = micros();
  if ((long) (now - nextSampleUs) < 0) return;
  nextSampleUs += 1000000UL / SAMPLE_HZ;

  uint16_t rp = 0;
  uint16_t l = 0;
  bool oscOk = false;
  if (ldcOk) {
    oscOk = !(ldcRead(REG_STATUS) & STATUS_NO_SENSOR_OSC);
    rp = ldcRead16(REG_RP_DATA_LSB, REG_RP_DATA_MSB);
    l = ldcRead16(REG_L_DATA_LSB, REG_L_DATA_MSB);
  }

  Serial.printf("%lu,%u,%u,%d,%.2f,%d,%lu,%lu\n", now, rp, l, oscOk ? 1 : 0, tempC, servoDeg,
                beatCount, beatStartUs);
}
