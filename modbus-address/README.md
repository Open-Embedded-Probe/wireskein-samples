# Modbus: the register's number is one off

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![Modbus: the register's number is one off](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/modbus-address/modbus-address.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/modbus-address/modbus-address.wireskein) ・ [modbus-address.wireskein](modbus-address.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

Modbus is a set of rules that many devices in factories and buildings talk by. One side calls a device by its number (the unit), and the device answers. Its values are in numbered boxes, the **registers**. Underneath it is a [UART](../uart-clean/), sent over longer distances as **RS-485**: the difference between two wires. The chip that converts between them is the transceiver.

This is a sensor with Modbus RTU, 9600 baud, recorded at the RX pin behind the RS-485 transceiver, where requests and answers are both seen. The sensor has ten holding registers. Its manual calls them **40001 to 40010**.

| | What is on the line |
|---|---|
| Asked | `unit 1: read holding registers 0 to 1` |
| Answered | `unit 1: holding registers 0 to 1 = 255, 482` (25.5 °C and 48.2 %) |
| Asked | `unit 1: read holding register 10` |
| Answered | `unit 1: error 2, illegal data address` |
| Asked | `unit 1: read holding register 9` |
| Answered | `unit 1: holding register 9 = 1` |

The program was to read 40010, and sent 10. **What goes over the wire counts from 0**: 40010 is number 9. The sensor has no number 10, and says so.

[![The request that was refused, and the answer](refused.svg)](refused.svg)

## What to look at

- WireSkein writes each message in words under the bytes, and marks the answer that is an error: *Refused: it has no such address*.
- The second byte of the answer is `83`: the function that was asked (`03`) with its highest bit set. That is how a device says no. The byte after it is the reason.
- The pause between a request and its answer is the sensor's own time to think. Between messages the line must rest for 3.5 characters at least (3.6 ms at 9600).

## Usual causes and what to do

- Take 1 from the number in the manual, after its first digit: 40001 is 0, 40010 is 9. The first digit is the kind of register (4: holding, 3: input, 1: discrete inputs, 0: coils), and is not sent: the function tells it.
- Some manuals give the numbers as they are sent, and some libraries take the 1 off themselves. Read a register whose value you know, and compare.
- It often goes wrong without an error: a register one too far may exist, and its value is given. The numbers are then right, but of something else.
- No answer at all is another matter: the unit's number, the speed or the parity (many devices come set to **8E1**), or A and B crossed.
- Error 1 is a function the device does not have. Try 4 (input registers) where 3 is refused.
- Asked for more registers than there are, a device refuses all of them. Ask for fewer.
