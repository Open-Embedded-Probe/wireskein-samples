# UART: the line rises too slowly

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![UART: the line rises too slowly](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-slow-rise/uart-slow-rise.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-slow-rise/uart-slow-rise.wireskein) ・ [uart-slow-rise.wireskein](uart-slow-rise.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The text of [the normal line](../uart-clean/), sent by an output that only pulls low, as an opto-coupler's or a simple level shifter's does. (An opto-coupler passes a signal on as light, which keeps the two sides electrically apart.) A resistor pulls the line up again: here 47 kΩ, against 80 pF of wire and inputs. Both sides are set to 115200, and both are exact.

How much voltage a receiver needs for a high (its [threshold](../signal/#the-threshold-how-a-voltage-becomes-high-or-low)) depends on the part. Two receivers on this same line, looking at the middle of each bit:

| A receiver that takes a high from | gets |
|---|---|
| 2.0 V (many 3.3 V parts) | `temp=25.5`, `humi=48.2` |
| 2.31 V (70 % of 3.3 V, many microcontrollers) | rubbish such as `` `@H`8 ``, and a framing error at every character |

**The line that works on one board fails on another**, or works till the wire is a little longer.

## What to look at

- The voltage falls at once but rises as a slow curve. On the digital line under it (*└ digital*) every low is too long and every high too short, by the same time.
- The thin dashes are **where each bit really begins**, by the sender's clock, and each 0 or 1 is written in the middle of its bit. The falling edges are on their dashes; the rising ones come after them.
- WireSkein says so by itself, with how late the rises are and what part of a bit that is: `Rises 2.95 µs late (34 % of a bit)`. It takes that out before it reads the text.
- A receiver looks at the middle of a bit. A rise later than half a bit is read as a 0. That is the limit, and here 2.31 V is reached 4.5 µs after the edge, where half a bit is 4.3 µs. Then every 1 that comes after a 0 is lost.
- The speed is right. A bit is 8.7 µs from one fall to another; measured from a fall to a rise it seems too long, which is easily taken for [a wrong speed](../uart-baud/).

## Usual causes and what to do

- The pull-up is too large, or there is only the one inside the microcontroller (20 to 50 kΩ). Take 1 to 4.7 kΩ, or what the opto-coupler can pull low.
- An opto-coupler that is slow by itself (a PC817's kind takes many microseconds to let go, more with a large resistor). Use a fast one (a 6N137's kind), or a lower speed.
- A lower speed helps at once: the rise takes the same time, and the bit is longer. At 9600 this line has a rise of 3 % of a bit.
