# UART: the voltage is too low for the input

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![UART: the voltage is too low for the input](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-low-voltage/uart-low-voltage.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-low-voltage/uart-low-voltage.wireskein) ・ [uart-low-voltage.wireskein](uart-low-voltage.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The text of [the normal line](../uart-clean/), sent **by a 3.3 V microcontroller to a part that runs on 5 V**. Such an input (a 74HC part, for one) reads high only from 0.7 times its supply, 3.5 V. The signal is 0.2 V short, so **the receiver sees a line that stays low**, and nothing arrives.

The awkward part is that **a logic analyzer reads it correctly**. Nothing is wrong with the signal that is sent.

## What to look at

- `TX` at the top is the voltage, and right below it is the line as WireSkein reads it. The text is right.
- **`5V INPUT` at the bottom is the line as the receiving part takes it.** With 3.5 V needed for a high, it is never high.
- The topmost dashed line on `TX` is 3.5 V. The signal's high stops just below it. The other two dashed lines are the thresholds WireSkein chose to suit this signal.
- **The shape does not tell.** Compare two numbers: the voltage of the signal's high, and V<sub>IH</sub> (what always reads high) in the data sheet of the receiving part. A UART line rests high, so a multimeter is enough to measure it.

## Why it falls short

Many parts have a threshold that is a share of their own supply. The same chip reads high from 2.3 V on a 3.3 V supply, and needs 3.5 V on a 5 V supply. The cause is that the sender and the receiver have **different supply voltages**.

The number in a data sheet is a promise: every single part reads high from there. The real limit is often a little lower, so **a direct connection may happen to work**. Then one day it stops, because of the temperature, the supply voltage or another part from the box.

| Receiver on 5 V | Needed for a high | A 3.3 V signal |
|---|---|---|
| A 74HC part | 3.5 V | Too low |
| Arduino Uno (ATmega328P) | 3.0 V | Gets there, with a margin of only 0.3 V |
| A 74HCT or 74AHCT part | 2.0 V | Plenty |

It also changes with the part number and the revision. Look in the data sheet of the very part you use.

## Usual causes, and what to do

- **In one direction, pass the signal through a 74AHCT125 or 74HCT245 on 5 V.** Its input takes 2.0 V as high and its output gives 5 V. A 74HC or 74AHC part, without the **T**, does not help.
- If the receiver works on 3.3 V too, giving both the same supply is the simplest.
- **Take care of the other direction.** TX of the 5 V part, wired directly to RX of the 3.3 V microcontroller, is too high and [may destroy the pin](../noise/#the-voltage-is-too-high). Divide it with 1 kΩ and 2 kΩ to get 3.3 V.
- **A 1.8 V part** (radio modules, sensors made for phones) on a 3.3 V microcontroller has the same problem: a 3.3 V input needs 2.0 V. Use a level shifter that suits 1.8 V, such as a TXU0102. Here the voltage is close to a logic analyzer's own threshold too (often about 1.5 V), so the analyzer may show a flat line as well. If you can set its threshold, use 0.9 V.

Thresholds and margins are also explained in [Which noise is it?, "The voltage is too low"](../noise/#the-voltage-is-too-low).
