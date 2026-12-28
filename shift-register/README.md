# Shift register (74HC595): the LEDs show the pattern sent before

[All samples](../README.md) ・ [日本語](README.ja.md)

[![Shift register (74HC595): the LEDs show the pattern sent before](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/shift-register/shift-register.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/shift-register/shift-register.wireskein) ・ [shift-register.wireskein](shift-register.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A 74HC595 drives eight LEDs, and one light moves a step at a time. The waves above are the right way to send it. With the same bytes and LATCH moved at the wrong moment, the LEDs show the pattern sent before.

## First: how a 74HC595 works

A 74HC595 makes eight outputs of three pins of a microcontroller. It has two stores of eight bits.

1. **The shift register**: each time CLK goes from low to high it takes one bit from DATA and moves what it holds one place further in. After eight clocks, eight bits are there.
2. **The output register**: the moment LATCH goes from low to high it copies what the shift register holds, and puts it on the pins Q0 to Q7.

There are two so that the pins never show a value on its way in. **What was sent does not show on the outputs until LATCH rises.**

| Line | Its name in data sheets | What it does |
|---|---|---|
| DATA | SER, DS | the bits sent |
| CLK | SRCLK, SHCP | takes in one bit at its rising edge |
| LATCH | RCLK, STCP | puts the eight bits on the outputs at its rising edge |
| Q1 | QB, Q1 | the second output, to an LED |

This is what SPI does in mode 0, so a microcontroller's SPI can send it too: DATA is MOSI, CLK is SCK.

## What to look at (the right way)

- The bytes sent are `01`, `02`, `04`, `08` and `10`, highest bit first (MSB first). Read DATA where CLK rises, from left to right: `02` is 0, 0, 0, 0, 0, 0, 1, 0.
- **The pulse on LATCH comes after the eight bits.**
- Q1 goes high at the LATCH after `02`, and low again at the LATCH after `04`. `02` means "only Q1 high", so the output agrees with what was sent.
- Unlike an SPI's CS, LATCH does not move while bits are sent. WireSkein finds it as the pulse that comes once for each transfer, and writes *latch* beside the line's name.

## What happens when it is wrong

[![LATCH moved first](shift-late.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/shift-register/shift-late.wireskein)

Here LATCH is pulsed first and the eight bits are sent after it ([open in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/shift-register/shift-late.wireskein) · [shift-late.wireskein](shift-late.wireskein)).

- Every byte is the same as in the right recording. Looking at DATA and CLK alone, you would not see the mistake.
- When LATCH rises, the shift register holds **the value sent the time before**. Q1 does not go high after `02`, but only just before `04` is sent.
- The LEDs are one step late. The very first pattern after power-on may be anything: what a shift register holds at the start is not defined.

## Usual causes and cures

| What you see | Where to look |
|---|---|
| The LEDs show the pattern before | Raise LATCH **after** `shiftOut()` or the SPI transfer has ended: low first, send, then high. With interrupts or DMA, wait for the end of the transfer before raising it |
| Everything is one place off | CLK and LATCH tied together are always one clock late. Use two pins, or send one more clock |
| The order is reversed | The order of the bits: the first bit sent ends up furthest in, at Q7. With `shiftOut()`, change `MSBFIRST` for `LSBFIRST` |
| Off by some places now and then, or when touched | Thin pulses on CLK (as in [SPI: one extra pulse on the clock](../spi-glitch/)). Put a 0.1 µF capacitor right beside the chip's supply pins, and keep the wires short |
| Nothing lights | OE (output enable) goes to GND and MR (SRCLR, reset) to the supply. Left open, what they do is not defined |
| Unreliable from a 3.3 V microcontroller | A 74HC595 on 5 V takes a high from 3.5 V up; 3.3 V is not enough. Run it on 3.3 V as well, or use a 74HCT595, which takes a high from 2 V up |

With several in a row (Q7' to the next one's DATA), send the bytes for all of them and then raise LATCH once. The first byte sent ends up in the chip furthest away.
