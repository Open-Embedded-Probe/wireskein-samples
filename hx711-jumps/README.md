# HX711: the weight jumps now and then

[All samples](../README.md) ・ [日本語](README.ja.md)

[![HX711: the weight jumps now and then](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/hx711-jumps/hx711-jumps.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/hx711-jumps/hx711-jumps.wireskein) ・ [hx711-jumps.wireskein](hx711-jumps.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A scale with a load cell and an HX711. A load cell gives a voltage that changes very slightly with the weight, and the HX711 turns it into a number. The microcontroller sends pulses on SCK and gets the number bit by bit on DT.

 The weight on it stays the same, yet one value now and then is far too large, then all is well again.

The recording holds three readings. The first and the last are right; the picture shows the second.

| Reading | Value | As sent |
|---|---|---|
| 1 | 84213 | `0148f5` |
| 2 | **524287** | `07ffff` |
| 3 | 84290 | `014942` |

## What to look at

[![A good reading](good.svg)](good.svg)

- This is a good one. DT goes low: a value is ready. Then SCK brings 24 bits, the highest first, and a 25th pulse chooses the input and gain for the next one (dim, as it is no data).
- In the second reading, the sixth pulse stays high for 75 µs instead of 1 µs. WireSkein finds it by itself and frames it: `Clock high 75 µs: the chip turned off`.
- The HX711 takes **a clock high for 60 µs or more as "turn off"**. It lets DT go high and sends nothing more.
- The program knows nothing of it and goes on clocking. All it gets is ones, so the value ends in `ffff`.
- The next value comes 50 ms later, not 12.5 ms: the chip starts again, and needs that long to settle.

## Usual causes and what to do

- **An interrupt while the clock is high**: Wi-Fi or Bluetooth on an ESP32, a timer, the serial port. Turn interrupts off around the reading, or at least around each pulse's high. The whole reading takes 50 µs to 100 µs.
- Another task of an RTOS takes over in the middle. Read inside a critical section (`portENTER_CRITICAL` on an ESP32), which keeps other tasks and interrupts out.
- A long stop while the clock is **low** does no harm. Only the high counts.
- Let a peripheral make the clock: SPI or an RP2040's PIO is not held up by interrupts.
- As a last resort, throw out what cannot be: a value far from the ones before and after it, or one that ends in many ones.
- The value is always 8388607 or -8388608: the clock is fine. The input is out of range, most often because one of the load cell's four wires is off or two are swapped.

## To catch it on your own lines

The value jumps once in dozens of times. A recording of a single reading mostly shows a good one. [Catching a fault that happens only now and then](../rare-fault/) explains two ways: a long recording, and waiting with a trigger.
