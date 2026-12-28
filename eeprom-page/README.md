# EEPROM: a long text is wrong from some byte on

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![EEPROM: a long text is wrong from some byte on](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-page/eeprom-page.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-page/eeprom-page.wireskein) ・ [eeprom-page.wireskein](eeprom-page.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

You write a string of settings to an EEPROM and read it back. The first 8 characters are right, and the rest is `0xFF` or what was there before. Short strings are fine. Worse, **something changed in a place you never wrote to**.

The write went across **the end of a page**.

## First: an EEPROM's pages

An EEPROM takes many bytes in one write, but **only within one page**. The pages are the memory cut into equal parts.

| Chip | Size | One page |
|---|---|---|
| 24C01, 24C02 | 128, 256 bytes | 8 bytes (16 for some) |
| 24C04 to 24C16 | 512 to 2048 bytes | 16 bytes |
| 24C32, 24C64 | 4, 8 kilobytes | 32 bytes |
| 24C128, 24C256 | 16, 32 kilobytes | 64 bytes |
| 24C512 | 64 kilobytes | 128 bytes |

Makers differ, so look for *page write* in the datasheet of your chip.

In a 24C32 a page ends at every multiple of 32 (`0x20`): the first page is `0x0000` to `0x001F`, the second `0x0020` to `0x003F`.

With each byte it takes, the EEPROM moves on by one place. But at the end of the page it does not go on to the next one. It **goes back to the start of the same page**, and the bytes that are left overwrite what is there. There is no error, and every byte is acknowledged as usual.

## What to look at

In this recording the 22 characters `ssid=home;pass=secret;` are written to a 24C32 from place `0x0018`. Only 8 bytes are left from there to the end of the first page.

| Characters sent | Where they should go | Where they went |
|---|---|---|
| `ssid=hom` (8) | `0x0018` to `0x001F` | `0x0018` to `0x001F` |
| `e;pass=secret;` (14) | `0x0020` to `0x002D` | **`0x0000` to `0x000D`** |

- The long block on the left is the write. **Every byte is acknowledged**, so nothing tells the program that it went wrong.
- The block on the right is the read, after waiting 5 ms. The first 8 bytes are as written, and the rest is `ff`: nothing was ever written from `0x0020` on.
- A read does not stop at the end of a page. After `0x001F` it goes on to `0x0020`. Only a write goes back.
- WireSkein compares what was written with what was read, and works out the page size from that. It marks the write with *Past the page's end: 14 bytes written at 0x0000*.

If you kept another setting at `0x0000`, it is damaged too. **Check the start of the same page**, not only the place you read back.

## What to do: split the write at the end of the page

[![Written in two parts, split at the end of the page](eeprom-paged.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-page/eeprom-paged.wireskein)

Here it is written in two parts ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-page/eeprom-paged.wireskein) ・ [eeprom-paged.wireskein](eeprom-paged.wireskein)): 8 bytes, a wait of 5 ms, then the other 14 bytes from `0x0020`. Read back, all 22 characters are there.

```cpp
const int PAGE = 32;                       // 24C32: use your chip's

void writeAll(uint16_t place, const uint8_t *data, int len) {
  while (len > 0) {
    int n = min(len, PAGE - place % PAGE);   // what is left of this page
    n = min(n, 16);                        // less than Wire can send at once
    Wire.beginTransmission(0x57);
    Wire.write(place >> 8); Wire.write(place & 0xFF);
    Wire.write(data, n);
    Wire.endTransmission();
    delay(5);                              // let it store them
    place += n; data += n; len -= n;
  }
}
```

- `PAGE - place % PAGE` is how many bytes are left before the end of the page: from `0x0018` (24) it is 32 - 24 = 8.
- Do not forget the 5 ms after each part. Without them [the next write is refused](../eeprom-busy/).
- If you choose the places yourself, **start each setting at the start of a page**, and no write crosses an end.
- If you do not know the page size, write 8 bytes at a time from multiples of 8. That is safe for every chip.

## Alike, but not the same: Wire's 32 bytes

`Wire` on an AVR Arduino (Uno and others) sends **32 bytes** at most in one go. The two bytes of the place count too, so 30 are left for data. The rest **never reaches the wire**, and `Wire.write()` returns a smaller number than you asked for.

The waveform tells the two apart.

- **The end of a page**: every character you sent is on the wire. It is inside the EEPROM that the place goes back.
- **Wire's limit**: the write ends in the middle of your text.
