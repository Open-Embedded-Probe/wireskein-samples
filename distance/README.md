# An ultrasonic sensor: the distance jumps now and then

[All samples](../README.md) ・ [日本語](README.ja.md)

[![An ultrasonic sensor: the distance jumps now and then](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/distance/distance.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/distance/distance.wireskein) ・ [distance.wireskein](distance.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A distance sensor of the HC-SR04 kind, asked four times. The first, second and fourth say 24.0, 31.5 and 47.2 cm, but the third says about 650 cm. This is what it looks like when no sound comes back.

## What to look at

[![The first measurement: a short pulse on TRIG, then ECHO high for 1.4 ms](zoom.svg)](zoom.svg)

- **A pulse of 10 µs on TRIG asks for one measurement.** The sensor sends its sound, then takes ECHO high.
- **ECHO is high for as long as the sound takes there and back.** The distance is that time × 343 m/s ÷ 2: in cm, the microseconds divided by 58. The 1399 µs in the picture are 24.0 cm.
- **The third ECHO is high for 38 ms.** Divided by 58 that is some 655 cm, but the sensor reaches only about 4 m. It is no distance: it is how the sensor says that nothing came back. WireSkein puts an orange frame around it.
- **ECHO is at 5 V.** 3.3 V is enough for TRIG, but ECHO wired straight to a 3.3 V microcontroller can damage the pin ([the voltage is too high](../noise/#the-voltage-is-too-high)). A pin that accepts 5 V may be wired directly; that page also says how to find out from the data sheet.

## How to fix it

- **Drop what is longer than about 25 ms.** 4 m there and back take about 23 ms. Give the program's wait a limit of some 25000 µs (the third argument of Arduino's `pulseIn`), and it says 0 when nothing comes back. Do not take that 0 for a distance either.
- **Measure three or five times and take the middle one.** A single jump is gone. An average keeps some of it.
- **Leave 60 ms or more between measurements.** Sooner, it can hear the rest of the last sound.
- **Look at what it is pointed at.** Cloth, foam, a slanted face or something thin sends little back, even from near.
- **Bring ECHO down with two resistors.** 1 kΩ and 2 kΩ make about 3.3 V of the 5 V.
- **Nothing ever comes back.** Some of these sensors do not work from 3.3 V. Give them 5 V.
