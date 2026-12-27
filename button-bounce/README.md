# A push button: one press is counted several times

[All samples](../README.md) ・ [日本語](README.ja.md)

[![A push button: one press is counted several times](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-bounce/button-bounce.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-bounce/button-bounce.wireskein) ・ [button-bounce.wireskein](button-bounce.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A button is pressed three times, and the program counts 29. A metal contact springs back for a few milliseconds, as it closes and as it opens, and the line moves each time. This is called bouncing. The button is not broken: they all do it.

One side of the button is at GND; the other is pulled up to 3.3 V by 10 kΩ. Pressed is low.

## What to look at

[![The first press, magnified: back to high several times within about 3 ms](zoom.svg)](zoom.svg)

- **In the whole picture each press looks like one low.** Magnify an edge, and there are many.
- **It bounces when it is let go, too.** A program that takes care only of the press can count the release as another.
- **The blue frames are the bounces WireSkein found**, each with how long it lasts. The Summary says how often the button was pressed, and the longest bounce. Wait longer than that.

## How to fix it

- **Wait in the program.** After a change wait 10 to 20 ms, read again, and count it if it is still so. People do not press twice within some 100 ms, so none is missed.
- **Read at a steady pace.** Read every 5 to 10 ms, and take a level as new when it was the same three times. No interrupt is needed.
- **Do not count interrupts.** A pin's interrupt comes at every bounce. If you use one, drop those that come too soon after the last.
- **Fix it in the circuit.** 0.1 µF across the button smooths out, with the 10 kΩ, what moves within about 1 ms. A button that bounces longer needs the wait in the program as well.
- **Each button bounces for another time, and longer as it gets old.** Do not cut the wait close to what one button showed.
