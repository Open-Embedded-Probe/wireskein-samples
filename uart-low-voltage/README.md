# UART: the voltage is too low for the input

[日本語](README.ja.md)

[![UART: the voltage is too low for the input](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-low-voltage/uart-low-voltage.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-low-voltage/uart-low-voltage.wireskein) ・ [uart-low-voltage.wireskein](uart-low-voltage.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The text of [the normal line](../uart-clean/), sent by a part that runs on 1.8 V, into an input of 3.3 V logic. The input takes 2.0 V and more for high. The line never gets there, so **the logic line stays flat**: it looks as if nothing were sent.

The analog line shows the truth. WireSkein finds that it is a digital signal between 0 and 1.8 V, puts a digital line of its own under it (its threshold is the dashed lines), and reads the text from that.

## What to look at

- The logic line falls once at the first start bit and stays low.
- The voltage: high is 1.8 V, about half of the 3.3 V it should be. The shape, the widths and the text are all right.
- A logic analyzer alone cannot tell this from a sender that is switched off. **When a line is flat, look at its voltage** with an oscilloscope, an analog channel, or at least a multimeter (a resting UART line should read the supply's voltage).

## Usual causes, and what to do

- Two parts with different supplies joined directly: many radio modules, sensors and phones' chips run on 1.8 V. Use a level shifter that suits a UART, such as a TXU0102 or a single transistor stage.
- It may work on the desk and fail in the field: 1.8 V lies between what the input takes for low (0.8 V) and for high (2.0 V), where a part may read it either way.
- The other direction needs care as well: 3.3 V into a 1.8 V part's input can destroy it.
- If the analyzer has an adjustable threshold, set it to 0.9 V for such a line.
