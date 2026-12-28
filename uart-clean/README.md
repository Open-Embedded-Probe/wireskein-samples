# UART: a normal line of text

[All samples](../README.md) ・ [日本語](README.ja.md)

[![UART: a normal line of text](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-clean/uart-clean.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-clean/uart-clean.wireskein) ・ [uart-clean.wireskein](uart-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A board prints two lines of text at 115200 baud, 8 data bits, no parity, one stop bit (8N1). Most of the other UART samples are this same text with one thing wrong, so compare them with this one.

## First: how a UART works

A UART sends one character after another, **in one direction over one wire**. It is often just called "serial".

- The pin that sends is **TX**, the pin that receives is **RX**. TX goes to the other side's RX. To talk both ways, there is a second wire in the other direction. **The grounds of both sides must be connected too.**
- **There is no clock wire.** Instead, both sides agree on how long a bit lasts. The number of bits in a second is the **baud rate**; 115200 and 9600 are common. It is written as "baud" or as "bps"; on a UART the number is the same.
- The receiver starts to count time when the line falls, and reads each bit in its middle. If the two sides are set differently, it reads the wrong thing.
- `8N1` means 8 data bits, no parity (N) and 1 stop bit. A **parity** is one more bit, sent to find mistakes.

## What to look at

- The line rests **high**. A byte begins with a low bit (the start bit), then come its eight bits, **the lowest first**, then a high bit (the stop bit).
- The first byte is `t`, 0x74 = 0111 0100. Read from the left, after the start bit: 0 0 1 0 1 1 1 0.
- One bit lasts 1 / 115200 s = 8.7 µs. The shortest pulse on the line is one bit, so its width tells the speed: 1 / 8.7 µs. This is how WireSkein finds the speed without being told.
- `\r\n` at the end of a line is two bytes, 0x0D and 0x0A. A screen does not show them, but some devices wait for them ([AT commands: the module does not answer](../at-no-answer/)).
- The voltage goes straight up as well as straight down. A UART's output drives both ways; there is no pull-up to wait for, as there is on I2C.

## To measure your own line

- Connect **three wires: TX, RX and GND**. One direction alone can be read too, but with both you can tell "nothing was sent" from "nothing was answered". Boards do not agree on whose TX the label means, so see on the waveform which line is whose output ([connecting the instrument](../connecting/)).
- **Never connect the pins of a 9-pin RS-232 connector directly.** They carry ±3 to 15 V and can destroy a logic analyzer's inputs. Measure on the microcontroller's side of the chip in between (a MAX3232, say).
- Take 10 times the baud rate: 1.2 MS/s or more for 115200 baud ([sampling speed](../sampling-speed/)). You need not know the baud rate. Record fast enough, and WireSkein works it out from the waveform.
- If it is right most of the time and garbled now and then, record for longer ([catching a fault that happens only now and then](../rare-fault/)).
