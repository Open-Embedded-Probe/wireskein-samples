# SD card: it is not recognized

[All samples](../README.md) ・ [日本語](README.ja.md)

[![SD card: it is not recognized](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sd-no-answer/sd-no-answer.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sd-no-answer/sd-no-answer.wireskein) ・ [sd-no-answer.wireskein](sd-no-answer.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

You connect an SD card module, and the program says `Card Mount Failed` or `initialization failed!`. The same card works in a computer.

The message does not tell you whether the card **said nothing at all**, or **answered, but its contents could not be read**. The two are fixed in quite different places. The waveform settles it at once.

## First: how to talk to a card

An SD card can be used over **SPI**, on four wires.

| Wire | Direction | What it does | Names on modules |
|---|---|---|---|
| CS | microcontroller → card | The card listens only while it is low | CS, SS |
| CLK | microcontroller → card | Says when to take each bit | SCK, CLK |
| MOSI | microcontroller → card | Commands | MOSI, DI |
| MISO | card → microcontroller | Answers | MISO, DO |

[SPI: reading and writing a flash memory](../spi-clean/README.md) explains the basics of SPI.

After power-on the microcontroller sends commands in a fixed order. Each has a number: `CMD0` means "go back to the beginning". The card answers every command with one byte, within the next eight.

## What to look at: no answer

- The run of `ff` at the start is only clocks, to wake the card. CS is high here.
- Then the microcontroller sends `40 00 00 00 00 95` four times. This is `CMD0`.
- **MISO stays high all the time.** The card has not answered once. WireSkein shows each command that got no answer in red (`×`).

[![CMD0 close up: after the command MISO stays high](zoom.svg)](zoom.svg)

While MISO does not move, **nothing you change about the file system, or about how the program reads and writes, will help**. It never gets that far.

## Compare: a card that answers

[![The card answers, and the commands go on](sd-answers.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sd-no-answer/sd-answers.wireskein)

This is how it begins with a working card ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sd-no-answer/sd-answers.wireskein) ・ [sd-answers.wireskein](sd-answers.wireskein)).

[![CMD0 close up: the answer is on MISO right after the command](answer-zoom.svg)](answer-zoom.svg)

- After `CMD0`, MISO carries `01`: "waiting for commands".
- `CMD8` asks whether the voltage suits the card.
- `ACMD41` tells the card to start. That takes the card some time, so the first answer is `not ready yet` and the second is `ready`. With a real card it may be asked dozens of times.
- `CMD58` asks what kind of card it is. Once you get here, the wiring and the supply are right.

## How to fix it: MISO does not move

1. **Push the card all the way in**, until it clicks.
2. **Check MOSI and MISO**: DI is the card's input and goes to the microcontroller's MOSI. DO is the card's output and goes to MISO. Swapped, they look just like this recording.
3. **Check the pin number of CS**: see in the waveform whether CS is low during the commands. If it stays high, the program has the wrong number.
4. **Check the module's supply**: a module with a regulator that makes 3.3 V from 5 V gives the card too little if you feed it 3.3 V. Feed that kind 5 V. A small module that passes its supply straight to the card needs 3.3 V. **5 V straight into the card destroys it.**
5. **Shorten the wires and slow the clock**: keep the wires under 10 cm. If the program lets you choose the speed, start with 1 MHz.
6. **Take other SPI parts off for a try**: if a display or the like is on the same wires, keep its CS high. Two parts that answer at once collide on the line.

## How to fix it: MISO does move

The card answers, so the wiring is about right. Look at these instead.

- **The file system**: many libraries read FAT32 only. Cards of 64 GB and more are sold with exFAT. Format the card as FAT32 on a computer. This erases what is on it, so copy your files first.
- **`ACMD41` says `not ready yet` for ever**: the card never gets ready. The supply is weak, or the card is failing. Try another card.
- **It starts well but fails when reading or writing**: the start is slow (about 0.4 MHz), and then the clock gets faster. If it fails only when fast, suspect the length of the wires. See [a long wire makes the clock ring](../spi-ringing/README.md).
