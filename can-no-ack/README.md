# CAN: nobody acknowledges

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How CAN works](../can-clean/#first-how-can-works)

[![CAN: nobody acknowledges](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-no-ack/can-no-ack.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-no-ack/can-no-ack.wireskein) ・ [can-no-ack.wireskein](can-no-ack.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

**Taken from real hardware**: the CAN controller of an ESP32-P4, alone at 500 kbit/s (its TX and RX pins on one wire, no transceiver), told to send one message (`0x123`, bytes `01 02`). This is what a first try with CAN often looks like: the same frame, again and again, without end.

## What to look at

- At the marker, the line is high for one bit: the place of the ACK. A node that had received the frame would pull it low there. Compare with [a working bus](../can-clean/).
- The sender notices at once and pulls the line low for six bits, its *error flag*. Then it sends the same frame again, 146 µs after it began the last one.
- **The frame itself is sound**: its identifier, bytes and CRC are all right. So the sender, its bit rate and its pin work. What is missing is another node.

[![The 17th send comes later](passive.svg)](passive.svg)

- After 16 sends the error flags are gone and the frames come 162 µs apart. Each failure adds 8 to the sender's error counter. At 128 it becomes *error passive*: its error flags are no longer low, and it waits 8 more bits before it sends again.
- It goes on like this for ever. For a missing ACK the counter stops there, so the controller never reaches *bus-off*.

## Usual causes and what to do

- **There is no other node**, or it is off. CAN needs two: one board alone cannot send, however right its program is. For a test with one board use the controller's self-test (or "no ACK") mode.
- The other node only listens (a *listen-only* or *silent* mode, as many bus monitors have by default). It never acknowledges.
- The other node runs at **another bit rate**. It then sends error flags of its own into the middle of the frames.
- CANH and CANL are swapped or one of them is open, or the transceiver has no power or is held in standby. Look at the other node's RX pin: if the frame is not there, the trouble is between the two.
- The bus has no 120 Ω resistor at each end. With the power off, there should be about 60 Ω between CANH and CANL.
