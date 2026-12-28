# EEPROM: what you wrote is not there, however often you read

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![EEPROM: what you wrote is not there, however often you read](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-protected/eeprom-protected.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-protected/eeprom-protected.wireskein) ・ [eeprom-protected.wireskein](eeprom-protected.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

You write a setting to an EEPROM (a memory that keeps it without power, such as a 24C32). There is no error. But whenever you read it, the old value is still there. On a new EEPROM that is 255 (`0xFF`) everywhere.

The I2C traffic is fine. The EEPROM is **write-protected, and throws away the data it receives**.

## First: a pin that stops writes

Most EEPROMs have a pin called `WP` (write protect). It is there so that a program gone wrong cannot wipe out important settings.

| Voltage on `WP` | Read | Write |
|---|---|---|
| Low (GND) | works | works |
| High (the supply) | works | **does not work** |

The catch is how the chip refuses. Most parts acknowledge the address and every data byte as usual, and then store nothing at the stop (P). `Wire.endTransmission()` returns 0, for success, so **to the program it looks as if the write had worked**.

## What to look at

- The block on the left is the write: the 16 characters `ssid=home;ch=06;` for place `0x0020`. Every byte is acknowledged.
- The block on the right reads the same place. It returns `ff` 16 times, and none of the characters written. WireSkein compares the two and marks the write *Not written: is the memory write-protected?*
- The `WP` line at the bottom is high (3.3 V) all the time. That is the cause.
- There is one more clue: **the chip answers soon after the write**. An EEPROM that is really writing does not answer for some milliseconds, 5 ms at most ([read straight after a write, it gives 255](../eeprom-busy/)). Here it answers after 1.5 ms, because it never started to write.

Even without a probe on `WP`, the value read back and the quick answer together point to the cause.

## Compare: a write that works

[![With WP on GND, the value written is read back](eeprom-writable.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-protected/eeprom-writable.wireskein)

This is the same program with `WP` on GND ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-protected/eeprom-writable.wireskein) ・ [eeprom-writable.wireskein](eeprom-writable.wireskein)). The six calls after the write get no ACK: the chip is busy writing. Read after that, all 16 characters come back.

## What to do

- **Connect `WP` to GND.** On a module, look for a `WP` jumper or solder pads.
- **Do not leave it unconnected.** Some parts pull it low inside, and then writes work. On others an open pin can end up high or low, depending on what is around it.
- Measure the voltage on the `WP` pin with a multimeter. Close to 0 V, writes should work.
- To keep the memory protected and allow writes only when needed, connect `WP` to a pin of the microcontroller. Set it low, write, and set it high again **once the write has finished**.
- Read back what you wrote and compare. The ACKs alone do not tell you that it was stored.

```cpp
digitalWrite(PIN_WP, LOW);        // allow writes
writeSetting();
waitWritten();                    // ask until it answers
digitalWrite(PIN_WP, HIGH);       // protect it again
```

`waitWritten()` is shown in [read straight after a write, it gives 255](../eeprom-busy/#what-to-do-ask-until-it-answers).

## Easily confused with

- **Right when read a little later**: the read came while the chip was still writing. See [read straight after a write, it gives 255](../eeprom-busy/).
- **Wrong only from some byte on**: suspect [the end of a page](../eeprom-page/).
- **The data bytes get a NAK**: some protected parts answer their address but refuse the data (ST's M24C series, for example, where the pin is called `WC`). The cause and the cure are the same.
- **You always write the same value**: if the old and the new value are equal, reading back proves nothing. Try a different value.
- **Only the upper places cannot be written**: some parts protect only a part of the memory. The *Write Protect* section of the datasheet gives the range.
