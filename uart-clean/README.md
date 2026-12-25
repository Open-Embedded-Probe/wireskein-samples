# UART: a normal line of text

[日本語](README.ja.md)

[![UART: a normal line of text](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-clean/uart-clean.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-clean/uart-clean.wireskein) ・ [uart-clean.wireskein](uart-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A board prints two lines of text at 115200 baud, 8 data bits, no parity, one stop bit (8N1). Compare the other UART samples with this one: they are the same text with one thing wrong.

## What to look at

- The line rests **high**. A byte begins with a low bit (the start bit), then come its eight bits, **the lowest first**, then a high bit (the stop bit).
- The first byte is `t`, 0x74 = 0111 0100. Read from the left, after the start bit: 0 0 1 0 1 1 1 0.
- One bit lasts 1 / 115200 s = 8.7 µs. The shortest pulse on the line is one bit, so its width tells the speed: 1 / 8.7 µs. This is how WireSkein finds the speed without being told.
- `\r\n` at the end of a line is two bytes, 0x0D and 0x0A.
- The voltage goes straight up as well as straight down. A UART's output drives both ways; there is no pull-up to wait for, as there is on I2C.
