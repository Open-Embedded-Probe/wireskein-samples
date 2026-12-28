# UART: the parity is not what the receiver expects

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![UART: the parity is not what the receiver expects](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-parity/uart-parity.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-parity/uart-parity.wireskein) ・ [uart-parity.wireskein](uart-parity.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The sender uses 7 data bits and an even parity (**7E1**), as many scales, meters and older instruments do. The receiver is set to the usual 8 bits without a parity (8N1). The speed is right on both sides, 9600.

A **parity** is one more bit in each character, sent to find mistakes. With an even parity it is chosen so that the number of ones is even. If the receiver counts an odd number, something changed on the way.

Here the two sides disagree:

| Sent | What an 8N1 receiver shows |
|---|---|
| `temp=25.5` | `teíð½²5.5` |
| `humi=48.2` | `èõíi½´¸.²` |

**About half of the characters are right, and it is always the same ones.** Of the digits, 0, 3, 5, 6 and 9 come through, and 1, 2, 4, 7 and 8 do not. No error is reported.

## What to look at

- WireSkein says it beside the bus's name: `UART 9600 7E1`. It finds that the last bit of every character is the parity of the seven before it.
- Both settings make a character of ten bits: a start bit, eight more, a stop bit. So the receiver never loses its place, and sees nothing wrong. It takes the parity bit for the eighth data bit.
- An even parity is 1 when the seven bits hold an odd number of ones. `5` is `011 0101`, four ones: the parity is 0, and the character is right. `2` is `011 0010`, three ones: the parity is 1, and `32` becomes `B2`.

## Usual causes and what to do

- Set the receiver to 7E1. Arduino: `Serial1.begin(9600, SERIAL_7E1)`; pyserial: `bytesize=7, parity='E'`; a terminal program has it in its port settings. A PC's USB adapter may not do 7 bits. Then receive 8N1 and drop the eighth bit (`c & 0x7F`).
- The right characters tell which parity it is. With an even one 0, 3, 5, 6 and 9 are right; with an odd one it is 1, 2, 4, 7 and 8.
- The sender uses **8E1** (a Modbus RTU device, an STM32's bootloader) and the receiver 8N1: a character is a bit longer than the receiver thinks. Again about half come through, and the others are reported as framing errors, or the next one is lost.
- Letters are wrong but every digit is right: that is not the parity but the speed ([a speed slightly off](../uart-baud/)).
