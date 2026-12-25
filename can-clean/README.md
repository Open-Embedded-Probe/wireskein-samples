# CAN: two messages of a working bus

[All samples](../README.md) ・ [日本語](README.ja.md)

[![CAN: two messages of a working bus](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-clean/can-clean.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-clean/can-clean.wireskein) ・ [can-clean.wireskein](can-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

Two messages at 500 kbit/s, sent in turn: `0x120` with the bytes `19 80`, and `0x2a4` with `01 f4 02 58`. RX is the pin where a CAN transceiver hands the bus to the microcontroller, so one line of a logic analyser is enough.

## What to look at

- The line rests **high (recessive)**. A frame begins with the first low bit. The two wires of the bus, CANH and CANL, move apart for a low (dominant) bit and lie together for a high one.
- After the start bit come the **identifier (11 bits)**, three control bits, the number of bytes (4 bits), the bytes, and a **CRC of 15 bits**. The identifier says what the message is, not who it is for. Every node hears it.
- After five equal bits the sender puts in one opposite bit (marked *stuffed*). It carries nothing: it gives the receivers an edge to keep in step with. So a run of six equal bits never happens inside a sound frame.
- The low bit marked *ACK* does not come from the sender. **Any node that received the frame soundly pulls the line low there.** Compare with [nobody acknowledges](../can-no-ack/).
- A frame ends with seven high bits, and at least three more pass before the next one.

## To measure your own bus

- Put the probe on the transceiver's **RX** pin (RXD, R), and join the grounds. TX shows only what your own node sends.
- Do not connect a logic analyser to CANH or CANL. CANH moves between about 2.5 and 3.5 V, CANL between 2.5 and 1.5 V, and a logic input does not tell those apart reliably.
- Capture at 10 times the bit rate or more: 5 MS/s for 500 kbit/s.
