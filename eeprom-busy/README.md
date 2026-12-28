# EEPROM: read straight after a write, it gives 255

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![EEPROM: read straight after a write, it gives 255](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-busy/eeprom-busy.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-busy/eeprom-busy.wireskein) ・ [eeprom-busy.wireskein](eeprom-busy.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

You write a value to an EEPROM (a memory that keeps it without power, such as a 24C32), read it at once to check, and get 255 (`0xFF`). Read a little later, the right value is there. Of two writes in a row, the second may be lost.

Nothing is broken. **While an EEPROM is busy writing, it does not answer.**

## First: a write takes time

A write to an EEPROM has two steps.

1. **Taking it in**: the bytes the microcontroller sends are kept in a small buffer. This goes at the speed of I2C.
2. **Storing it**: at the stop (P) the chip moves them into the memory itself. It has to push charge into tiny cells, and that takes a while. The datasheet calls it the *write cycle time* (`tWR`): **5 ms at most**, 10 ms for older chips.

During step 2 the EEPROM does not listen to the bus, and gives no ACK when its address is called. For a microcontroller, 5 ms is a long time: a read on the very next line of the program always falls into it.

## Why 255?

With Arduino's `Wire` a read usually looks like this.

```cpp
Wire.beginTransmission(0x57);
Wire.write(0x00); Wire.write(0x10);   // the place to read
Wire.endTransmission();               // not 0 if nobody answers
Wire.requestFrom(0x57, 1);            // returns how many bytes came
byte v = Wire.read();                 // -1 if there is none
```

If the chip does not answer, no byte arrives. `Wire.read()` still returns something: **-1**, for "nothing there". Put into a `byte`, that becomes **255**. The sign of an error looks like a normal value.

## What to look at

- The block on the left is the write: the 8 characters `level=42` at place `0x0010`. Every byte is acknowledged.
- The two short ones right after it are the read that came too soon. **The address gets no ACK** in either, and they end there. WireSkein sees that they follow a write and marks them *Still writing: no answer*.
- The block on the right is a read 8 ms later. The same address is acknowledged, and `level=42` comes back. The write had worked.

The clue is that **the same chip answers at one time and not at another**. If it never answers, the address is wrong or it is not connected: see [nobody answers the address](../i2c-nak/).

## What to do: ask until it answers

[![Asked again until the ACK comes](eeprom-waited.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-busy/eeprom-waited.wireskein)

Here the program calls the address after the write until an ACK comes ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-busy/eeprom-waited.wireskein) ・ [eeprom-waited.wireskein](eeprom-waited.wireskein)). It asks about every 0.5 ms and reads as soon as the chip is done. Datasheets call this *acknowledge polling*.

```cpp
void waitWritten() {
  for (int i = 0; i < 20; i++) {       // do not wait forever
    Wire.beginTransmission(0x57);
    if (Wire.endTransmission() == 0) return;   // it answered
    delayMicroseconds(500);
  }
}
```

- The simplest way is `delay(5);` after every write (use the largest `tWR` in your chip's datasheet). Asking is faster, because the program goes on as soon as the chip is done.
- If you use a library, check that it waits for you.
- Look at what `endTransmission()` and `requestFrom()` return. **The value 255 alone does not tell you whether 255 is stored there or nothing was read.**

## Easily confused with

- **255 every time and everywhere**: an EEPROM that was never written holds `0xFF` in every place. If your writes do not stick, check the `WP` (write protect) pin: while it is high, nothing is written.
- **Of several writes, the later ones are lost**: the second was sent while the chip was storing the first, and its address was refused. The cure is the same.
- **Wrong only from some byte on**: suspect [the end of a page](../eeprom-page/).
- **FRAM** (FM24C and others) is used just like an EEPROM but needs no time to store. It can be read at once.
