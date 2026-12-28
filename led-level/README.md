# RGB LED: a 3.3 V signal into a 5 V strip

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How the signal of RGB LEDs works](../led-order/#first-how-the-signal-of-these-leds-works)

[![RGB LED: a 3.3 V signal into a 5 V strip](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-level/led-level.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-level/led-level.wireskein) ・ [led-level.wireskein](led-level.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A strip of addressable LEDs (WS2812B, "NeoPixel") on 5 V flickers: now and then an LED shows a wrong colour, never the same one. The program sends all five LEDs the same orange, from a 3.3 V pin.

`DIN` is the wire from the microcontroller to the first LED. `DOUT` is the wire from the first LED to the second. Each bit is one pulse, short for a 0 and long for a 1 ([how the signal works](../led-order/#first-how-the-signal-of-these-leds-works)). An LED keeps the first three bytes and sends the rest on as new pulses, so `DOUT` shows **what the first LED understood**.

## What to look at

| | `DIN`, as sent | `DOUT`, as the first LED passed it on |
|---|---|---|
| LED 2 | `50 F0 10` | `50 B0 10`: less red |
| LED 3 | `50 F0 10` | `50 F0 10` |
| LED 4 | `50 F0 10` | `40 F0 10`: less green |
| LED 5 | `50 F0 10` | `50 F0 10` |

- WireSkein compares the two lines by itself and frames the LEDs whose colour changed on the way.
- **Every byte on `DIN` is right.** A logic analyzer on the microcontroller's pin finds nothing wrong, and neither does WireSkein: it sets its threshold (dashed) half way up this signal. The LED does not.
- The voltage is the reason. Both lines are drawn on the same scale (−0.3 to 5.3 V): `DOUT` goes up to 5 V, and `DIN` stops at about 3.3 V. The older WS2812B asks for 0.7 times its supply as a high, here 5 × 0.7 = **3.5 V**. By the data sheet, no bit on `DIN` gets there.
- Most bits still get through, because 3.5 V is a promise (every one of these LEDs reads high from there) and the real limit is a little lower. This LED switches at 3.2 V. **The margin is only 0.1 V.**
- The top of `DIN` is not flat. The strip's own current moves it by a tenth of a volt or so, and a bit that dips under the LED's limit is lost. The second long pulse below (a 1) leaves the LED as a short one (a 0):

[![A 1 comes out as a 0](zoom.svg)](zoom.svg)

- Once wrong, a bit stays wrong all the way down the strip: the following LEDs repeat what they were given, at a good 5 V.

## Not every WS2812B needs the same voltage

On 5 V, the maker's data sheets give these values for V<sub>IH</sub> (what always reads high):

| Data sheet | Needed for a high | A 3.3 V signal |
|---|---|---|
| WS2812B, the older one | 0.7 × supply = 3.5 V | Too low |
| WS2812B-V5, with the changes up to April 2018 | 0.63 × supply = 3.15 V | A margin of only 0.15 V |
| WS2812B V5, with the change of August 2018 | 2.7 V | Enough, with a margin of 0.6 V |

- The number changed between two revisions of the data sheet of the same V5. It also says that no version number is attached to the part number, so **the name on the strip does not tell you which it is**. There are compatible parts as well.
- If your last strip worked without a level shifter, the next one may not. If you cannot find out, build the circuit for one **that needs 3.5 V**.

## Usual causes and what to do

- Put a level shifter between the pin and the strip, on the strip's 5 V: a 74AHCT125 or 74HCT245. Their inputs (the **T** in the name) take 2.0 V as a high. A 74HC or 74AHC part does not.
- Without one: supply the first LED through a silicon diode (about 4.3 V, so it asks for 3.0 V). Its output is then high enough for the rest at 5 V.
- **It works on the bench and fails in the case**, or when the strip is bright: the same thing. The limit moves with the supply voltage, the temperature and from one LED to the next.
- Connect the grounds of the strip and the microcontroller by a short, thick wire. A drop along it is taken off the signal.
- The bytes on `DIN` are wrong already: look at the program, not the voltage. [Red and green are swapped](../led-order/README.md) is the usual case.
