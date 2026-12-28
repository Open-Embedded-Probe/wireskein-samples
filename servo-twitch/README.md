# Servo: it twitches now and then once RGB LEDs are lit

[All samples](../README.md) ・ [日本語](README.ja.md)

[![Servo: it twitches now and then once RGB LEDs are lit](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/servo-twitch/servo-twitch.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/servo-twitch/servo-twitch.wireskein) ・ [servo-twitch.wireskein](servo-twitch.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A servo is held in its middle while 40 RGB LEDs (WS2812B, NeoPixel and the like) show a moving pattern. With the servo alone the program held it still; since the LEDs were added, it twitches now and then. What the servo is told has not changed.

## First: how a servo's signal works

A small servo (an SG90, say) takes its angle from **the length of a pulse**.

- A pulse comes about every 20 ms, 50 times a second.
- How long it is high is the angle. 1.5 ms is about the middle. The ends differ from one servo to another; some 0.5 ms and 2.4 ms are common.
- At each pulse the servo sets out for the angle that pulse says. So **a single pulse of another length is enough to make it move**. The next one calls it back, and what you see is a twitch.

A microcontroller can make this pulse in two ways.

| Made by | What ends the pulse | Held up by other work |
|---|---|---|
| a PWM circuit | the circuit | no |
| a timer's **interrupt** | the program | yes |

An **interrupt** stops what the program is doing, at a set time for example, to run something else first. The Servo library of an AVR Arduino (Uno, Nano and so on) works this way. When the interrupt has to wait, the pulse is ended that much later, and is longer.

## What to look at

- SERVO has a pulse every 20 ms. Five of the six are 1.5 ms, but **the fifth is 2.2 ms**. With 0.5 ms for 0 degrees and 2.4 ms for 180, it says some 160 degrees where 90 was meant.
- LEDS is the data for the 40 RGB LEDs. It is sent every 25 ms and takes 1.2 ms.

[![The servo's pulse does not end until the LEDs have been written](zoom.svg)](zoom.svg)

- Closer up, the fifth pulse should have ended at 83.5 ms. It ends at **84.2 ms, just after the last LED was written**.
- A bit for an RGB LED is only 1.25 µs. An interrupt in the middle would spoil it, so many libraries **turn the interrupts off until all is sent**. The end of the servo's pulse fell into that time, and had to wait.
- The other pulses do not end while the LEDs are written, so they are right. 20 ms and 25 ms drift past each other and meet now and then: that is why it happens only sometimes.
- WireSkein sees that SERVO is a servo's signal. Where one pulse is of another length than those before and after it, it finds it by itself and frames it: *2.21 ms pulse, the others 1.5 ms*.
- The Summary gives the range of the pulses (1.5 to 2.21 ms), under *In no bus*. **A wide range on a servo that should stand still means the fault is in the signal.**

## How to fix it

- **Let a PWM circuit make the servo's pulses**: their length no longer depends on interrupts. On an AVR Arduino, choose a library that uses the PWM pins of timer 1 (9 and 10 on an Uno). On an ESP32 or an RP2040, most servo libraries use the PWM or a similar circuit from the start.
- **Add a servo board**: one with a PCA9685 is told the lengths over I2C, and goes on making the pulses for 16 servos by itself.
- **Write to the LEDs without turning interrupts off**: with the ESP32's RMT, the RP2040's PIO, or DMA. LEDs with a clock line (APA102, SK9822) do not mind being kept waiting in the middle.
- **Choose the moment**: with one servo, wait until its pulse has gone low, then write to the LEDs. There are some 17 ms until the next one, so the two cannot meet.
- **Fewer LEDs do not cure it**: at 30 µs for each, the delay is shorter, but even 10 of them can hold the pulse up by 0.3 ms, nearly 30 degrees.

## When it twitches though the waveform is right

If the pulses are all of one length, the signal is not the cause.

- **The supply drops**: a servo takes 0.5 A to 1 A or more as it starts to move. Taken from USB or from the 5 V of the microcontroller's board, that pulls the voltage down, and may even [restart the microcontroller](../brownout/). Give the servo its own supply, with a capacitor of some 470 µF close to it.
- **The grounds are not joined**: with two supplies, always connect their grounds. Without that, the servo cannot tell what is high and what is low.
- **The signal's wire is long**: it picks up noise from the servo's own current. Look at the voltage at the servo's end with an oscilloscope; [Which noise is it?](../noise/) shows how to tell one kind from another.

If it is the LEDs that flash a wrong colour now and then, an interrupt is disturbing them instead: see [RGB LED: the data stops in the middle](../led-pause/).
