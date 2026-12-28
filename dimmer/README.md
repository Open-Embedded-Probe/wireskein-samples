# Dimmer: turned down, the lamp suddenly flashes bright

[All samples](../README.md) ・ [日本語](README.ja.md)

[![Dimmer: turned down, the lamp suddenly flashes bright](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/dimmer/dimmer.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/dimmer/dimmer.wireskein) ・ [dimmer.wireskein](dimmer.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A circuit that dims a lamp on the mains. Turned down step by step, the lamp flashes at its brightest just before it should go out. The program was made where the mains is 50 Hz, and runs where it is 60 Hz.

> **For your safety**: never connect the probe of a logic analyzer or an oscilloscope to a 100 V to 240 V wire. It can kill you, and it destroys the instrument and the computer. All the lines here are measured on the isolated side: ZERO is the output of a zero-crossing module with an optocoupler, GATE is a microcontroller's pin, and LAMP is the lamp's voltage brought down to some 2 V by a small transformer.

## First: how a dimmer works

The voltage of the mains swings between plus and minus, 50 or 60 times a second depending on the country (Japan has both). Where it passes 0 V is a **zero crossing**; there are two in each swing. From one to the next is a **half wave**.

| | 50 Hz | 60 Hz |
|---|---|---|
| A half wave | 10 ms | 8.33 ms |

A dimmer switches the lamp on with a **triac**, a part with a habit of its own.

- A short pulse on its gate switches it on.
- Once on, it stays on when the pulse has ended. **It goes off by itself at the next zero crossing.**

So the program waits a while after each zero crossing and then sends the pulse. The longer it waits, the shorter the lamp is on, and the darker it is.

## What to look at

- The pulses on ZERO are the zero crossings. They are 8.33 ms apart: this is 60 Hz.
- The pulses on GATE begin 5 ms after a zero crossing and come later each time. The humps on LAMP get smaller. So far all is right.

[![The last two gate pulses come after the next zero crossing](zoom.svg)](zoom.svg)

- For the last two, the wait has become longer than 8.33 ms. The pulse on GATE comes **just after the next zero crossing**.
- To the triac, that is a pulse at the very start of a half wave. It stays on until the next crossing, so nearly the whole hump shows on LAMP. What was meant to be darkest is brightest.
- WireSkein finds ZERO and GATE to be a dimmer's, and says the frequency, the wait and the share of the power in the Summary, under *In no bus*. The shortest wait is 0.2 ms, which nobody set: that is the sign of a pulse that came too late.

## Cures

- **Measure the half wave first**: at the start, time a few zero crossings and work out the wait from that. The same program then runs on 50 Hz and 60 Hz.
- **Put a limit on the wait**: stop at some 90 % of the half wave, 7.5 ms at 60 Hz. To go darker than that, send no pulse at all.
- **Cancel a pulse still waiting at the next zero crossing**: stop the timer before starting it again. Then it cannot come too late either when another interrupt holds it up.
- **It flickers when dark**: near a zero crossing the voltage is low, and the current may be too small to keep the triac on. Make the limit a little shorter. LED lamps only dim properly this way if they are marked as dimmable.
- **Count in the width of the zero-crossing pulse**: the module's pulse has a width, and its rising edge comes a little before the true crossing, here by 0.25 ms.
