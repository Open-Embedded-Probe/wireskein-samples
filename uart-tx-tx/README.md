# UART: TX wired to TX

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![UART: TX wired to TX](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-tx-tx/uart-tx-tx.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-tx-tx/uart-tx-tx.wireskein) ・ [uart-tx-tx.wireskein](uart-tx-tx.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

[The normal line](../uart-clean/) again, but its wire goes to the other board's TX, not to its RX. Both ends are outputs. The one that sends pulls the line low while the other, at rest, holds it high, and they meet halfway: at 1.3 V. The input reads low below 0.8 V only, so **the receiver sees a line that stays high**, and nothing seems to be sent. `3.3V INPUT` at the bottom of the picture is the line as the receiver takes it.

WireSkein finds the two levels in the voltage, sets the threshold between them (the dashed lines), and reads the text.

## What to look at

- **The low does not go down to the bottom of the row.** It should be near 0 V and stops at 1.26 V. WireSkein notices it too and puts a frame around it (*Low is 1.26 V*).
- The shape and the widths of the bits are right, so what a logic analyzer shows depends on its threshold. At 1.5 V it even reads the text; at 1.2 V the line is flat.
- A low that stops halfway means two outputs against each other. [A supply that is too low](../uart-low-voltage/) looks different: there the high is wrong and the low is right.
- The other wire, RX to RX, has no output at all. It rests at any level, or shows noise.

## Usual causes, and what to do

- TX and RX are not crossed. **TX goes to the other board's RX**, and RX to its TX. Swap the two wires.
- The labels mislead: some modules name the pin after the wire that belongs there, not after what the pin does. Take the wires off and measure: a TX at rest is held at the supply's voltage, an RX is not, or only weakly.
- Do not leave it so. Each low drives some 50 mA through both pins, more than most are made for. With 1 kΩ in series while you try the wiring, a mistake does no harm.
- The same shape on **any** line has the same cause: two SPI chips selected at once (MISO), an I2C pin set as a push-pull output, a microcontroller's pin left as an output.
