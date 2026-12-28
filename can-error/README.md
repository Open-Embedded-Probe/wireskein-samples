# CAN: an error frame, and the frame sent again

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How CAN works](../can-clean/#first-how-can-works)

[![CAN: an error frame, and the frame sent again](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-error/can-error.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-error/can-error.wireskein) ・ [can-error.wireskein](can-error.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A spike breaks one bit of a frame. The nodes notice, throw the frame away together, and 0.12 ms after its first try the sender starts again. The program does not notice. This is CAN working as it should. Many of these are a sign that something is wrong with the bus.

## What to look at

- The second frame (`0x2a4`) stops in the middle, and WireSkein shows it in red: `0x2a4 ERROR`. Its identifier came before the break, so it can still be told.
- **At *broken bit* the line is low for a sixth bit.** A sender puts in an opposite bit after five equal ones, so six in a row never happen in a sound frame. Every node sees that something is wrong.
- **The *error flag* follows**: six low bits more. Any node that sees an error sends them, so that all the others throw the frame away as well.

[![The broken bit and the error flag](zoom.svg)](zoom.svg)

- After eleven high bits the sender starts again (*sent again*), and this time the ACK comes. Compare with [a working bus](../can-clean/).
- Which node raised the flag cannot be seen on the line. The nodes' own error counters tell: a sender counts 8 up for a broken frame and 1 down for a good one, and leaves the bus at 256 (*bus-off*).

## Usual causes and what to do

- **The resistors.** The bus needs 120 Ω at each of its two ends, and nowhere else. With the power off, measure about 60 Ω between CANH and CANL: 120 Ω means that one is missing, 40 Ω that there is one too many.
- **The wiring**: a long branch off the bus, CANH and CANL not twisted together, no common ground, a motor's cable beside them. Look at which frames break: when it is any of them at any place, suspect the wires.
- **The timing**: a node's bit rate or sample point is a little off. Then long frames break more than short ones, often near their end. A clock from an internal RC oscillator is not good enough for CAN at 500 kbit/s; use a crystal.
- **Two nodes send the same identifier.** Then it is always that identifier that breaks, in its data, when both send at once. Each identifier may have only one sender.
- **Every** frame breaks: one node has another bit rate, and its error flags spoil everything. Take the nodes off one by one.
- The same frame again and again with no ACK is another matter: [nobody acknowledges](../can-no-ack/).

## To catch it on your own lines

Error frames come every few seconds at the most. A short recording holds only good frames. [Catching a fault that happens only now and then](../rare-fault/) explains two ways: a long recording, and waiting with a trigger.
