# BME280: the values never change

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![BME280: the values never change](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/bme-same/bme-same.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/bme-same/bme-same.wireskein) ・ [bme-same.wireskein](bme-same.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A BME280, a sensor of temperature, humidity and pressure, is connected. There is no error, and the values **look right**: 26.46 °C, 72.0 %. But breathe on it, or leave it overnight, and they are **exactly the same**. The pressure is 820 hPa, that of a mountain about 1,700 m high.

The sensor has **never measured anything**. What is read is what its registers hold when the power comes on.

## First: the registers hold a fixed value before the first measurement

A BME280 is asleep when the power comes on, and measures nothing until a setting tells it to begin. It answers on I2C all the same, so its registers can be read.

What they hold before the first measurement is not 0 but the middle of their range:

| What | Register | Before the first measurement |
|---|---|---|
| Pressure | 3 bytes from `0xF7` | `80 00 00` |
| Temperature | 3 bytes from `0xFA` | `80 00 00` |
| Humidity | 2 bytes from `0xFD` | `80 00` |

The bytes of a BME280 are not degrees or percent yet. The microcontroller works those out, with correction numbers that the factory wrote into each sensor. Put the middle of the range into that formula, and out comes a **likely looking number** such as 26.46 °C. That is why it is hard to notice. The correction numbers differ from one sensor to the next, and so do the numbers that come out.

Some libraries know this value and return `nan` (not a number) for it. Adafruit's does.

## What to look at

- The first short read is the part's number (`0xD0`). It is `60`: a BME280 is there, and it answers.
- The next two are the reads of the measurements, 8 bytes from `0xF7`. Both times they are **`80 00 00 80 00 00 80 00`**. Nothing but `80` and `00` means nothing has been measured yet.
- The setting that starts it, `ctrl_meas` (`0xF4`), is written nowhere.
- WireSkein marks the first of the two: *not measured yet, the value it starts with*.

## Compare: read after it was started

[![Read after it was started](bme-started.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/bme-same/bme-started.wireskein)

The same sensor, given its two settings and read 10 ms later ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/bme-same/bme-started.wireskein) ・ [bme-started.wireskein](bme-started.wireskein)). The bytes are `65 5a c0 7e ed 00 6d 60`: 1006.5 hPa, 25.08 °C, 44.8 %. The second read is a little different at the end. **The last digits of a real measurement always move a little.**

## How to fix it

Write the settings that start it. **Their order matters.**

```cpp
void put(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(0x76);
  Wire.write(reg);
  Wire.write(value);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  put(0xF2, 0x01);   // ctrl_hum: measure the humidity (write this first)
  put(0xF4, 0x27);   // ctrl_meas: temperature and pressure, over and over
  delay(10);         // until the first measurement is done
}
```

- **Write the humidity's setting (`0xF2`) first.** It takes effect only with the next write to `0xF4`. The other way round, the temperature and the pressure are right and the humidity alone never changes.
- A library does this in `begin()`. Check what `begin()` returns, and do not go on where it failed. Often it failed because of the address (`0x76` or `0x77`), and the program reads on regardless.

## Other values that do not change

- **Stuck at a value it did measure**: the sensor is in its one-shot mode (forced mode). It goes back to sleep after each measurement, so write `0xF4` again before every read.
- **It turns to the fixed value while running**: the sensor alone lost its power for a moment and is back where it started. Suspect the contact of its power wire, and [a supply that dips](../brownout/).
- **Only the humidity is missing**: if the part's number is `58`, it is a **BMP280**, not a BME280. It cannot measure humidity. The two look alike, and one is sometimes sold as the other.
- **Every value is 0**: some parts start with 0 instead. See [MPU-6050: every value stays 0](../mpu-asleep/).
- **It gives the value before**: it is read before the measurement is over. See [ADS1115: the values of two inputs change places](../ads-early/).
