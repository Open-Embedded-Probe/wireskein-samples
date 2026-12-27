# A rotary encoder: the count is wrong, or goes the other way

[All samples](../README.md) ・ [日本語](README.ja.md)

[![A rotary encoder: the count is wrong, or goes the other way](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rotary-encoder/rotary-encoder.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rotary-encoder/rotary-encoder.wireskein) ・ [rotary-encoder.wireskein](rotary-encoder.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A knob (a KY-040 or the like) is turned six clicks one way and two clicks back: four clicks in all. A program that counts at each fall of CLK says −5. The knob is fine; its contacts bounce, and the program counts every bounce.

CLK and DT each go to ground through a contact of their own, with 10 kΩ up to 3.3 V.

## What to look at

[![One click: CLK and DT change in turn, each change with thin lines beside it](zoom.svg)](zoom.svg)

- **One click is four changes, CLK and DT in turn.** Which of the two changes first tells the way: CLK first in the first six clicks, DT first in the last two.
- **Each change is several.** For up to 0.7 ms the line goes back and forth (the blue frames). CLK falls 37 times here, where eight falls were meant.
- **A bounce counts either way.** The program looks at DT at each fall of CLK. The bounces as CLK goes low count one way, those as it goes back high the other, so the count can even run backwards.
- **Only one line moves at a time.** While CLK bounces, DT stays as it is. That is what the good way to read it is built on. WireSkein reads it so: 32 steps, 24 one way and 8 the other.

## How to fix it

- **Look at both lines, not at one edge.** Take the two levels together (00, 01, 11, 10). Going to the next one in the ring adds one, going back takes one off. A bounce adds one and takes it off again, so nothing is left of it. Divide by four for the clicks.
- **Use a library or the hardware that does so.** Arduino's `Encoder` library counts this way; so do the timers of an STM32 in encoder mode and the PCNT of an ESP32.
- **Reading at fixed times works too.** Every 1 ms is enough for a knob turned by hand.
- **Capacitors help.** 0.01 to 0.1 µF from each line to ground smooths most bounces.
- **It jumps by two or four a click.** Then the count is right, and is of steps: some knobs have two steps a click, most have four.
