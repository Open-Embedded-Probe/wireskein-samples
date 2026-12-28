# A clock module: back to the year 2000 after a power cut

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![A clock module: back to the year 2000 after a power cut](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rtc-lost/rtc-lost.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rtc-lost/rtc-lost.wireskein) ・ [rtc-lost.wireskein](rtc-lost.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

You set the time of a DS3231 or DS1307 clock module. You turn the power off and on, and it says something like `2000-01-01 00:00:00` again.

The bus is fine. The clock **stopped while the power was off**, and it says so itself. A program that does not look at that just uses the wrong time.

## First: how a clock chip (RTC) works

An **RTC** (real-time clock) does one thing: it keeps counting the time. So that it goes on when the microcontroller has no power, it has a **battery** (a CR2032, say).

- While the main supply (VCC) is there, it runs on that.
- When the main supply goes, it changes over to the battery by itself.
- **With no battery either, it stops.** When power comes back, it starts from its first value: 1 January 2000, 00:00:00.

The clock remembers that it had stopped in a single bit, a **flag**. The flag stays until the program has set the time and cleared it.

| Chip | The flag | Where |
|---|---|---|
| DS3231 | `OSF` (oscillator stop flag) | the top bit of register `0x0F` |
| DS1307 | `CH` (clock halt) | the top bit of the seconds, register `0x00` |
| PCF8563 | `VL` (voltage low) | the top bit of the seconds, register `0x02` |

`CH` in the DS1307 is a little different. It is a flag, but also a switch: **while it is 1 the clock does not run**. A new chip comes stopped, so it gives the same time again and again until you set it once.

## What to look at

- First comes a read of the status register `0x0F`. The answer is `88`, in binary `1000 1000`. The 1 at the top is `OSF`. WireSkein marks it *The clock had stopped: not the right time*.
- Then comes a read of the time. The 7 bytes are second, minute, hour, day of the week, day, month and year. `05 00 00 01 01 01 00` is 1 January 2000, 00:00:05. The only true part is that the power came on 5 seconds ago.
- The ACKs and the voltages are fine. **The clock is not broken.**

The numbers are in **binary coded decimal** (BCD): four bits for each decimal digit. `0x31` is not 49, it simply means **31**. If you read the registers yourself and forget this, every number from 10 up is wrong.

## Compare: after setting the time

[![The time set and the flag cleared](rtc-set.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rtc-lost/rtc-set.wireskein)

Here the time is written to the same clock and the flag is cleared ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rtc-lost/rtc-set.wireskein) ・ [rtc-set.wireskein](rtc-set.wireskein)).

1. Write the time (7 bytes).
2. Read the status (`88`: the flag is still there).
3. Write it back with the top bit 0 (`08`).
4. Read again: `08`, and the time is `2026-12-28 15:31:05`.

## What to do

1. **Check the battery.** Is there one, and is it the right way round? Measure it: a CR2032 should have close to 3 V. Some cheap modules come without one.
2. **Look at the flag before you use the time.** With RTClib:

   ```cpp
   if (rtc.lostPower()) {                              // OSF is 1
     rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // sets the time and clears the flag
   }
   ```

   For a DS1307 use `rtc.isrunning()`.

3. **Do not call `adjust()` every time.** Without the `if`, every start puts the clock back to **the time the program was built**. That is why some clocks go back to the same time at each power-on. Where it goes back to tells you which it is.

   | It goes back to | Cause |
   |---|---|
   | 1 January 2000 | the clock had stopped (battery) |
   | the time you uploaded the program | `adjust()` runs at every start |
   | an impossible time, in 2165 say | the read failed. If every byte is `0xFF`, [the chip does not answer](../i2c-nak/) |

4. **Set it from a good source.** `__DATE__` and `__TIME__` are when your computer compiled the program, so the clock starts some seconds late, by as long as the upload takes. On an ESP32 or similar, taking the time from an NTP server over Wi-Fi is more accurate.

## Mind the battery and the charger

The common ZS-042 module (a DS3231 with an EEPROM) has a circuit that **charges** the battery. A CR2032 cannot be charged. With one fitted and the module on 5 V, the circuit tries to, and that is dangerous. With a CR2032, run the module on 3.3 V or remove the charging resistor. There is also a rechargeable cell of the same size, the LIR2032.
