#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <SD.h>
#include <TinyGPSPlus.h>
#include "MPU6050.h"
#include "Adafruit_MAX1704X.h"

// =========================
// Pins (BESTÄTIGT)
// =========================
#define SD_CS 10
#define LED   6

static const int RXPin = 38;
static const int TXPin = 39;

const int SDA_PIN = 3;
const int SCL_PIN = 4;

// =========================
// Objekte
// =========================
TinyGPSPlus gps;
HardwareSerial GPS(1);
MPU6050 mpu;
Adafruit_MAX17048 maxlipo;

// =========================
// Datei
// =========================
int i = 1;
String filename = "";

// =========================
// Sampling (BESTÄTIGT)
// =========================
const uint16_t SR_HZ = 150;
const uint32_t TS_US = 1000000UL / SR_HZ;
const uint16_t N = SR_HZ * 2; // 2 Sekunden Block

// =========================
// Datenstruktur (BESTÄTIGT)
// =========================
struct __attribute__((packed)) SampleBin14 {
    int16_t ax;
    int16_t ay;
    int16_t az;
    int32_t lat;
    int32_t lng;
};

SampleBin14 buf[N];

// =========================
// Hilfsfunktionen
// =========================

void feedGPS() {
    while (GPS.available()) {
        gps.encode(GPS.read());
    }
}

bool gpsGood() {
    return gps.location.isValid() &&
           gps.satellites.isValid() &&
           gps.satellites.value() >= 3 &&
           gps.hdop.isValid() &&
           gps.hdop.hdop() <= 3;
}

bool speedGood() {
    return gps.speed.isValid() &&
           gps.speed.kmph() >= 15.0;
}

// =========================
// Setup
// =========================

void setup() {
    Serial.begin(115200);

    pinMode(LED, OUTPUT);
    digitalWrite(LED, HIGH);

    // I2C
    Wire.begin(SDA_PIN, SCL_PIN);
    Wire.setClock(400000);
    delay(100);

    // MPU
    mpu.initialize();
    if (!mpu.testConnection()) {
        Serial.println("MPU fail");
        while (1);
    }

    // Einstellungen wie in deinem alten Code
    mpu.setFullScaleAccelRange(MPU6050_ACCEL_FS_4);
    mpu.setDLPFMode(3);   // ~44 Hz
    mpu.setRate(6);       // ~150 Hz

    // GPS
    GPS.begin(9600, SERIAL_8N1, RXPin, TXPin);

    // SD
    if (!SD.begin(SD_CS)) {
        Serial.println("Could not start SD card!");
        while (1);
    }

    // Nächsten freien Dateinamen finden
    while (true) {
        filename = String("/sensordata") + i + ".bin";
        File f = SD.open(filename, FILE_READ);
        if (!f) break;
        f.close();
        i++;
    }

    Serial.println("Using file: " + filename);

    File f = SD.open(filename, FILE_WRITE);
    if (f) {
        f.close();
    } else {
        Serial.println("File create fail");
        while (1);
    }

    // Batterie (optional, wie im Original)
    if (!maxlipo.begin()) {
        Serial.println("Couldnt find Adafruit MAX17048, looking for LC709203F..");
    }

    delay(1000);
    digitalWrite(LED, LOW);
}

// =========================
// Loop
// =========================

void loop() {

    // =========================
    // 1) GPS Fix abwarten
    // =========================
    while (!gpsGood()) {
        feedGPS();

        digitalWrite(LED, HIGH);
        delay(100);
        digitalWrite(LED, LOW);
        delay(100);
        digitalWrite(LED, HIGH);
        delay(500);
        digitalWrite(LED, LOW);
        delay(500);
    }

    // =========================
    // 2) Geschwindigkeit prüfen
    // =========================
    while (!speedGood()) {
        feedGPS();
        digitalWrite(LED, HIGH);
    }

    digitalWrite(LED, LOW);

    // =========================
    // 3) Block sammeln
    // =========================
    uint16_t reads = 0;
    int16_t ax, ay, az;

    uint32_t t_next = micros();

    while (reads < N) {
        if ((int32_t)(micros() - t_next) >= 0) {

            feedGPS();

            if (gps.location.isValid()) {
                mpu.getAcceleration(&ax, &ay, &az);

                buf[reads].ax = ax;
                buf[reads].ay = ay;
                buf[reads].az = az;
                buf[reads].lat = (int32_t)(gps.location.lat() * 1e7);
                buf[reads].lng = (int32_t)(gps.location.lng() * 1e7);
            } else {
                buf[reads].ax = -1;
                buf[reads].ay = -1;
                buf[reads].az = -1;
                buf[reads].lat = -1;
                buf[reads].lng = -1;
            }

            reads++;
            t_next += TS_US;
        }
    }

    // =========================
    // 4) Schreiben
    // =========================
    File Data = SD.open(filename, FILE_APPEND);
    if (Data) {

        const size_t bytes_to_write = N * sizeof(SampleBin14);
        const size_t written =
            Data.write(reinterpret_cast<const uint8_t*>(buf), bytes_to_write);

        if (written != bytes_to_write) {
            Serial.print("SD short write: ");
            Serial.print(written);
            Serial.print("/");
            Serial.println(bytes_to_write);
        }

        Data.flush();
        Data.close();

        // kurzes Blinksignal nach erfolgreichem Write
        digitalWrite(LED, HIGH);
        delay(50);
        digitalWrite(LED, LOW);

    } else {
        Serial.println("SD open fail (append)");
    }
}