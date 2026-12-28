# RS-485: the last byte is cut off

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![RS-485: the last byte is cut off](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rs485-early/rs485-early.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rs485-early/rs485-early.wireskein) ・ [rs485-early.wireskein](rs485-early.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A microcontroller sends a request to a sensor on RS-485, and no answer comes. The program prints the bytes it sent, and they are all right. It times out all the same.

What reaches the sensor is **a request without its last byte**.

## First: RS-485 and the DE pin

RS-485 sends 0 and 1 as the difference between the voltages of two wires, A and B. Noise does little to it, and it works over a kilometre or more. What it carries is the same as on a [UART](../uart-clean/README.md).

All the devices share the two wires, so **only one may send at a time**. That is why the chip between the microcontroller and the wires (the transceiver: a MAX485, say) has pins to switch it:

| Pin | Goes to | What it does |
|---|---|---|
| DI | The microcontroller's TX | What to send |
| **DE** | An output of the microcontroller | While it is high, the chip drives the wires |
| RO | The microcontroller's RX | What is received |
| /RE | Usually joined to DE | While it is low, the chip receives |

DE goes high before you send, and low again **once the last bit is out**. Too late is no good either: the other device begins its answer, and then two of them drive the wires at once.

## What to look at

This is a request of [Modbus](../modbus-address/README.md) at 9600 baud: "device 1, let me read registers 0 and 1". BUS is what another device on the wires receives.

- TX has eight bytes: `01 03 00 00 00 02 c4 0b`.
- **BUS has only seven.** The last one, `0b`, is missing.
- DE goes low as the eighth byte begins. WireSkein finds that by itself and marks it with a red frame.

[![After DE has gone low, TX still sends the last byte. On BUS only a thin pulse is left](zoom.svg)](zoom.svg)

- The thin pulse on BUS is where the start bit of the missing byte began. Once DE is low nobody drives the wires, and resistors take them back to high.

The last two bytes are a check (a CRC) that nothing was damaged on the way. It is not complete, so the sensor drops the request. The rule is not to answer a damaged request, so no error comes back either.

## Compare: switched at the right time

[![DE goes low after the last bit, and then the sensor answers](rs485-answered.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rs485-early/rs485-answered.wireskein)

Here DE stays high until the last bit is out ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rs485-early/rs485-answered.wireskein) ・ [rs485-answered.wireskein](rs485-answered.wireskein)). BUS has all eight bytes, and the sensor answers a little later.

## Why it is switched too soon

A byte sent by a UART passes through two places in the microcontroller:

1. **Where it waits** (the transmit buffer) for its turn.
2. **Where it is sent** (the shift register), one bit after another.

When the last byte moves on to the second place, the first is empty. "The buffer is empty" does not mean "everything is sent". **There is still a whole byte to go: about 1 ms at 9600 baud.**

## What to do

- **Arduino**: `Serial.write()` returns as soon as the bytes are in the buffer. Call `Serial.flush()` before you take DE back: it waits for the last bit.

```cpp
digitalWrite(DE, HIGH);
Serial1.write(request, 8);
Serial1.flush();            // wait for the last bit
digitalWrite(DE, LOW);
```

- **STM32 and others**: the flag to look at is **TC** (transmission complete), not TXE (the buffer is empty). With interrupts or DMA too, TC tells the end.
- **ESP32, most STM32s**: the UART can switch DE by itself. Use that if you can, as it is always on time (`UART_MODE_RS485_HALF_DUPLEX` on an ESP32).
- **Waiting with `delay()`** goes wrong when you change the speed. If it is too long, you collide with the beginning of the answer.
- **A module without a DE pin** switches itself by what TX does. This cannot happen there.

## Alike, but not this

- BUS has all eight bytes and still no answer comes: a wrong number or speed, or A and B the other way round. See the page on [Modbus](../modbus-address/README.md).
- The first byte of the answer is missing: DE goes back too late. You still drive the wires, or your receiver is still off.
