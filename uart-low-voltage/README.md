# UART: the voltage is too low for the input

[All samples](../README.md) ・ [日本語](README.ja.md)

[![UART: the voltage is too low for the input](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-low-voltage/uart-low-voltage.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-low-voltage/uart-low-voltage.wireskein) ・ [uart-low-voltage.wireskein](uart-low-voltage.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The text of [the normal line](../uart-clean/), sent by a part that runs on 1.8 V, into an input of 3.3 V logic. The input takes 2.0 V and more for high. The line never gets there, so **a logic analyzer, or the receiver, sees a flat line**: it looks as if nothing were sent.

The voltage shows the truth. WireSkein finds that it is a digital signal between 0 and 1.8 V, sets the threshold for it (the dashed lines), and reads the text.

## What to look at

- **The numbers at the left of the voltage: up to 1.79 V.** The shape fills the row, so the picture alone does not tell.
- The voltage: high is 1.8 V, about half of the 3.3 V it should be. The shape, the widths and the text are all right.
- A logic analyzer alone cannot tell this from a sender that is switched off. **When a line is flat, look at its voltage** with an oscilloscope, an analog channel, or at least a multimeter (a resting UART line should read the supply's voltage).

## Usual causes, and what to do

- Two parts with different supplies joined directly: many radio modules, sensors and phones' chips run on 1.8 V. Use a level shifter that suits a UART, such as a TXU0102 or a single transistor stage.
- It may work on the desk and fail in the field: 1.8 V lies between what the input takes for low (0.8 V) and for high (2.0 V), where a part may read it either way.
- The other direction needs care as well: 3.3 V into a 1.8 V part's input can destroy it.
- If the analyzer has an adjustable threshold, set it to 0.9 V for such a line.
