# UART: a stray 0x00 when the other board starts again

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![UART: a stray 0x00 when the other board starts again](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-break/uart-break.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-break/uart-break.wireskein) ・ [uart-break.wireskein](uart-break.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A board sends a line of text, starts again, and sends another. A terminal on the other side shows the two lines, and between them a character nobody sent:

```
temp=25.5
\x00boot v1.2
```

The receiver reports a framing error with it. Nothing is wrong with the text.

## What to look at

- TX goes low and stays there for 1.2 ms. A character has at most nine bits low in a row, 78 µs at this speed. So this is no character: it is a **break**.
- WireSkein says so by itself, on the line's own waveform with how long it is: `Break 1.2 ms`. It reads no character there. A receiver does: it takes the fall for a start bit, reads eight 0s, and finds no stop bit.
- Where the voltage is while it is low tells who does it. Here it is 0 V: nothing drives the pin, and the line's own leakage or a resistor takes it down.

## Usual causes and what to do

- A microcontroller that starts again, is being flashed, or sleeps: its TX pin is an input until the program sets it up. **A pull-up on the line (10 kΩ, on the receiver's side) keeps it at rest.** Without it the receiver may get a whole string of rubbish, as a floating line follows whatever is near.
- The other board has no power, or the wire has come off: the line goes low and stays there. Then WireSkein has the break as a warning, to the end of the recording.
- It is meant: LIN and DMX512 begin each message with a break, and some bootloaders wait for one. (A terminal program can send one: *Send break*.)
- In the receiver's program: drop a character that comes with a framing error, and do not take `0x00` for the start of a message.
