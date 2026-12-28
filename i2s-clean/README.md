# I2S: a tone, as it should be

[All samples](../README.md) ・ [日本語](README.ja.md)

[![I2S: a tone, as it should be](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2s-clean/i2s-clean.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2s-clean/i2s-clean.wireskein) ・ [i2s-clean.wireskein](i2s-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A player sends sound to a DAC over I2S: 48,000 frames a second, each with one sample for the left channel and one for the right. The sound is a 1 kHz tone, loud on the left and quiet on the right.

WireSkein shows `I2S 48k` (the sample rate) and each frame's two samples, `L -18536 R -4634`.

## First: how I2S works

I2S carries **nothing but sound, without a pause**. Despite its name, it has nothing to do with I2C. The receiver is a chip that turns numbers into the voltage of a sound (a **DAC**) or an amplifier; the sender may also be a microphone.

| Line | Other names | What it does |
|---|---|---|
| BCLK | SCK, BCK | The clock, one bit each |
| WS | LRCK, LRC | Says whether this is the left or the right channel |
| SD | DIN, DOUT, DATA | The sound |

One number, the sound measured at one moment, is a **sample**. A left and a right sample together are a **frame**. The number of frames in a second is the **sample rate**.

## How to read it

- **WS says whose sample it is**: low for the left channel, high for the right.
- **BCLK gives the bits.** SD changes as BCLK falls and is read as it rises.
- **The first bit comes one clock after WS changes.** That is the I2S way. The next picture is the start of the frame, larger; the first bit is marked.

[![The start of a frame](zoom.svg)](zoom.svg)

- A sample is a signed number, its highest bit first. Here it has 16 bits in a half frame of 32 clocks; the other 16 are zeros. This is common: the receiver leaves out what it does not need.

| | Bits | Value |
|---|---|---|
| Left | 1011 0111 1001 1000 | `B798` = −18536 |
| Right | 1110 1101 1110 0110 | `EDE6` = −4634 |

## What to check first when there is no sound

- BCLK and WS run. Many DACs stay silent without them, and some also need a master clock (MCLK).
- WS runs at the sample rate you set, and BCLK at 32 or 64 times that. A tone too high or too low means the wrong sample rate.
- SD moves. If it stays low, the player sends silence, or the pin is not the one you think.
- If all three look like this page, look at [the format](../i2s-format/).
