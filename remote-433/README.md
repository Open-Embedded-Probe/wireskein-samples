# 433 MHz remote: a code in the noise

[All samples](../README.md) ・ [日本語](README.ja.md)

[![433 MHz remote: a code in the noise](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/remote-433/remote-433.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/remote-433/remote-433.wireskein) ・ [remote-433.wireskein](remote-433.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The output of a cheap 433 MHz receiver module. One press of a button on the remote arrives as the same code five times in a row. This is how it should look.

The random pulses before and after it are not a fault. While nobody is sending, a receiver of this kind keeps turning its gain up and puts the noise out as it is.

## What to look at

[![The code, once](zoom.svg)](zoom.svg)

- **A pulse's width is the bit.** A bit takes 1.4 ms: a short high (about 0.35 ms) is a 0, a long one (about 1.05 ms) is a 1.
- Before each code there is a short pulse and about 11 ms of low. The receiving end knows the start by that long low.
- WireSkein reads the 24 bits as `a5c3f1`. On this remote the first 20 bits are its own number and the last four are the button.
- **Noise does not repeat itself.** WireSkein takes something for a code only when the same one arrives at least twice.

## When nothing is received

- **There is only noise.** Record while the button is held. If there is still no code, the frequency is wrong (315 or 433 MHz) or there is no antenna. For 433 MHz, about 17 cm of wire will do.
- **The code is here, but the program does not get it.** Compare the length of a bit, and of the low before the code, with what the library is set to. Code that keeps interrupts off for long also makes it miss some.
- **The code is different at every press.** Many remotes for cars and garages work this way, so that sending an old code again does nothing.
