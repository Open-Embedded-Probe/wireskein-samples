# I2S: the wrong format

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2S works](../i2s-clean/#first-how-i2s-works)

[![I2S: the wrong format](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2s-format/i2s-format.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2s-format/i2s-format.wireskein) ・ [i2s-format.wireskein](i2s-format.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The player of [the normal sample](../i2s-clean/) set to *left-justified*, with a DAC that expects I2S. Quiet sounds seem fine, loud ones break up into noise, and left and right are swapped.

The two formats use the same three lines and differ in two things:

| | I2S | Left-justified |
|---|---|---|
| The first bit | one clock after WS changes | as WS changes |
| Left channel | WS low | WS high |

So the DAC misses each sample's first bit, the sign, and takes the other fifteen one place too high:

| | The player sends | The DAC gets | |
|---|---|---|---|
| A quiet sample | `EDE6` = −4634 | `DBCC` = −9268 | twice as loud |
| A loud sample | `B798` = −18536 | `6F30` = +28464 | the wrong side: a loud crack |

WireSkein shows `I2S 48k left-justified` and reads the samples as they were sent. It finds the format from the zeros after each sample.

## What to look at

- Zoom in on a change of WS. **The first bit comes at the change itself**, not one clock later. It is marked here:

[![The start of a frame](zoom.svg)](zoom.svg)

- Choose a sample below zero, whose first bit is 1: with a positive one you cannot see where it starts.

## Usual causes, and what to do

- The format in the code does not fit the DAC. The data sheet has a picture of WS and the first bit; compare it with yours. Names differ: I2S is also "Philips", left-justified "MSB" or "LJ", right-justified "LSB", "Sony" or "Japanese".
- Some DACs choose the format by a pin (FMT, for example). Check its level on the board.
- With right-justified, the length of the sample matters too: 16 bits and 24 bits do not start at the same place.
- If the sound is only a little too loud or too quiet, listen to a loud passage. The mistake is easily missed with a quiet test sound.
