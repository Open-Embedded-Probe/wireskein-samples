# ADS1115: two inputs swapped, or always the value before

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![ADS1115: two inputs swapped, or always the value before](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-early.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-early.wireskein) ・ [ads-early.wireskein](ads-early.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The ADS1115 measures voltages and returns them as numbers over I2C (an A/D converter). It has four inputs. With 3.30 V on AIN0 and 0.82 V on AIN1, measured in turn, the program shows **0.82 V for AIN0 and 3.30 V for AIN1**. The wiring is right.

With a single input the same fault is harder to notice. The values look right, but each one is from the measurement before.

The cause: **the result is read before the measurement is over**.

## First: a measurement takes time

Used for one measurement at a time, the ADS1115 works in three steps.

1. **Ask**: write to the configuration (register `0x01`) which input to measure and over which range. The same write starts the measurement.
2. **Wait**: the chip measures. How long that takes is set by the *data rate* in the configuration, the number of measurements a second.
3. **Read**: read the result (register `0x00`).

The rate it starts with is 128 a second, so one measurement takes 1 ÷ 128, **about 7.8 ms**. The datasheet allows ±10 % on that time.

Reading the result during step 2 is not an error. There is no new result yet, so **the chip returns the previous one**. If that was another input, you get the voltage of that input.

## Why the values are swapped

This is what happens when AIN0 and AIN1 take turns and every read comes too early.

| Asked for | The chip is measuring | What it returns |
|---|---|---|
| AIN0 | AIN0 | the result before (AIN1, 0.82 V) |
| AIN1 | AIN1 | the result before (AIN0, 3.30 V) |
| AIN0 | AIN0 | the result before (AIN1, 0.82 V) |

Every value is late by one. With two inputs, that looks like a neat swap.

## What to look at

- The block on the left writes the configuration: "measure AIN1".
- The block on the right reads the result, only **1.17 ms** later. WireSkein works out the time needed from the data rate in the configuration, and marks the read *Read too early: after 1.17 ms, it takes 7.81 ms*.

[![The read, closer](read.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-early.wireskein)

Here is the read, closer. AIN1 (0.82 V) was asked for, and 3.30150 V came back: the value of AIN0, measured before it. The chip does not say "not yet". **The read looks just like a good one**, so you have to look at the time.

## Compare: wait until it is done

[![Asked whether it is done, then read](ads-waited.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-waited.wireskein)

This program reads the configuration register about every 2 ms to ask whether the measurement is over ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-waited.wireskein) ・ [ads-waited.wireskein](ads-waited.wireskein)). Its top bit (`OS`) is 0 while the chip measures and 1 when it is done. The fourth time it was 1, and the result was read. AIN0 is 3.30 V and AIN1 is 0.82 V, as they should be.

## What to do

- **Choose the right chip in the library.** The very similar ADS1015 makes 1600 measurements a second with the same setting, less than 1 ms each. A program set up for an ADS1015 may not wait long enough for an ADS1115.
- **Ask before reading.** Waiting until `OS` in the configuration register is 1 is the safe way.
- **If you wait by time, leave a margin**: 9 ms or more at 128 a second. When you change the data rate, change the wait too.
- **For faster measurements, raise the data rate.** At 860 a second, one takes about 1.2 ms. The values will scatter more.
- With a single input you can also use the *continuous mode*, in which the chip keeps measuring. A read then always gives the last finished measurement. After switching the input you still have to wait for one.

```cpp
// after writing the configuration
do {
  Wire.beginTransmission(0x48);
  Wire.write(0x01);                    // the configuration register
  Wire.endTransmission();
  Wire.requestFrom(0x48, 2);
  hi = Wire.read(); Wire.read();
} while (!(hi & 0x80));                // until OS is 1
// now read 0x00
```

In a real program, limit the number of tries too, so that it does not hang when a wire comes off.

## Easily confused with

- **Only the first value is wrong**: after power-on the result register holds 0, so a first read that comes too early gives 0 V. The cause is the same.
- **Every input gives the same value**: the program does not change the input, or the inputs are not connected. Check that the configuration written names the input you asked for.
- **Not swapped, only a little off**: look at the range, and at noise on the supply and GND ([Which noise is it?](../noise/)).
- **Other sensors have the same trap.** Temperature, humidity and pressure sensors also need time between being asked and being done. Read too early, they return the old value or a NAK.
