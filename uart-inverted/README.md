# UART: upside down

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![UART: upside down](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-inverted/uart-inverted.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-inverted/uart-inverted.wireskein) ・ [uart-inverted.wireskein](uart-inverted.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The text of [the normal line](../uart-clean/) with every level turned over: the line rests low, and ones are low. WireSkein tells from the rest between the bytes which way up a line is, and reads it. A usual UART input sees rubbish, or nothing at all:

| Sent | A usual receiver gets |
|---|---|
| `temp=25.5\r\n` | `QS\xd2T\x9b\x95\xa3\x95\xe5\xeb\x00` |

## What to look at

- The line is **low** where nothing is sent. This one look is enough: a UART at logic levels rests high.
- The widths of the pulses are right: 8.7 µs a bit. So the speed is not the trouble, and trying other speeds does not help.

## Usual causes, and what to do

- The signal is RS-232 (a DE-9 plug, an older instrument, a GPS mouse). There a one is a negative voltage and a zero a positive one. It needs a receiver such as a MAX3232, which turns it over and brings it to logic levels. **Real RS-232 goes to ±5 V or more, up to ±15 V: do not wire it to a logic input, or to a logic analyzer.** It is far above their limit and [destroys the pin](../noise/#the-voltage-is-too-high).
- There is one inverter too many on the way: a transistor used as a level shifter, or an optocoupler.
- The part sends inverted on purpose (S.BUS of radio control receivers, some sensors with a "TTL inverted" setting). Many UARTs can turn their input over by a setting.
