# MPU-6050: every value stays 0

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![MPU-6050: every value stays 0](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/mpu-asleep/mpu-asleep.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/mpu-asleep/mpu-asleep.wireskein) ・ [mpu-asleep.wireskein](mpu-asleep.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

You connect an MPU-6050 accelerometer and gyroscope (a GY-521 board, say). An I2C scanner finds `0x68`, and reading gives no error. Still, however you move it, acceleration and gyroscope are **always 0**.

The sensor is not broken. It is **still asleep** and has not measured anything yet.

## First: some chips do not measure until you wake them

For the sake of battery-powered devices, many sensors are asleep when they get power. Asleep, they use almost no current. They do not measure either.

A sleeping sensor **still answers on I2C**. It acknowledges its address and sends what is in the registers you ask for. Nothing has been measured, so the measurement registers hold 0. That the bus works does not mean that the sensor is measuring.

In the MPU-6050 it is the register `PWR_MGMT_1` (`0x6B`) that wakes it.

| Bit | Name | After power-on | Meaning |
|---|---|---|---|
| 6 | `SLEEP` | **1** | asleep while it is 1 |
| 0 to 2 | `CLKSEL` | 0 | which clock it uses |

Write `0x00` there, `SLEEP` becomes 0, and it starts to measure.

## What to look at

- The short read at the start is `WHO_AM_I` (`0x75`), and the answer is `68`. This proves that an MPU-6050 is connected and answering.
- The next two are reads of the measurements: 14 bytes from `0x3B`. They are acceleration X, Y, Z, the temperature, and gyroscope X, Y, Z, two bytes each. **All 14 bytes are `00`.** You can see it in the waveform at a glance: SDA stays low all that time.
- A sensor lying on a desk can never give all zeros. There is gravity, so whichever way it lies, one of the accelerations is far from 0.
- The temperature comes out as 36.53 °C. That is only a 0 put into the formula (value / 340 + 36.53), and not a measured temperature. **A temperature stuck at 36.53 °C** is another sign of sleep.
- Nothing is ever written to `PWR_MGMT_1`. WireSkein marks the read *All 0: the sensor is still asleep*.

## Compare: read after waking it

[![Read after waking it: the values are there](mpu-awake.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/mpu-asleep/mpu-awake.wireskein)

This is the same sensor, with `0x00` written to `0x6B` first ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/mpu-asleep/mpu-awake.wireskein) ・ [mpu-awake.wireskein](mpu-awake.wireskein)). Acceleration Z is now `40 7e` (16510). With the setting it starts with (±2 g), 16384 is 1 g, the Earth's gravity. So this is about 1 g, and the sensor lies flat. The temperature is 25.31 °C.

## What to do

Send the command that wakes it, once, at the start.

```cpp
void setup() {
  Wire.begin();
  Wire.beginTransmission(0x68);
  Wire.write(0x6B);          // PWR_MGMT_1
  Wire.write(0x00);          // SLEEP = 0
  Wire.endTransmission();
  delay(100);                // give it a moment to start measuring
}
```

- In a library, `begin()` or `initialize()` does this. Check that you **call it**, and that it returns success.
- If the values turn to 0 later on, **the sensor alone lost its power for a moment** and went back to sleep. The microcontroller kept running, so nobody wakes the sensor again. Suspect a loose supply wire or [a dip of the supply](../brownout/). You can also let your program wake it again whenever every value is 0.

## Other sensors that wait to be woken

| Chip | How to wake it |
|---|---|
| ADXL345 (acceleration) | write `0x08` to `POWER_CTL` (`0x2D`) |
| LSM6DS3 and others (acceleration and gyroscope) | choose how often to measure in `CTRL1_XL` (`0x10`) and `CTRL2_G` (`0x11`) |
| BH1750 (light) | send a command such as `0x10` (keep measuring) |
| [BME280](../bme-same/) (temperature, humidity, pressure) | choose how to measure in `ctrl_meas` (`0xF4`). Asleep, it gives `80 00 00` again and again, not 0 |

The datasheet tells you under *power-on*, *sleep mode* or *standby*.

## If the values are not 0

- **All -1 (`0xFF`)**: the chip does not answer. See [nobody answers the address](../i2c-nak/).
- **`WHO_AM_I` is not `68`**: it is a different chip of the family. `70` is an MPU-6500, `71` an MPU-9250. A library may then say that it finds no sensor.
- **The gyroscope is not 0 although nothing moves**: that is normal. Every sensor is a little off. Measure a few times while it is still, and subtract the average.
