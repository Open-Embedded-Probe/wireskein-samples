# MAX7219: the LED matrix stays dark

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How SPI works](../spi-clean/#first-how-spi-works)

[![MAX7219: the LED matrix stays dark](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-dark.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-dark.wireskein) ・ [max7219-dark.wireskein](max7219-dark.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

An 8 × 8 LED matrix with its driver, a MAX7219, is sent a picture of a heart. The wiring is right and the program runs to its end, yet **not one LED is lit**.

The picture arrives as it should. The driver is still **turned off** (shut down).

## First: what a MAX7219 is told

A MAX7219 keeps LEDs lit so that the microcontroller does not have to: 8 rows of 8, or 8 digits of seven segments. It is told what to do over SPI, 16 bits at a time: the first 8 say which register, the last 8 what to write there. It never answers.

| Register | What for | For example |
|---|---|---|
| `01` to `08` | The LEDs of row 1 to 8 (1 is lit) | `66` = `.##..##.` |
| `09` | Make digits of the values | `00`: no (a matrix) |
| `0A` | Brightness | `00` to `0F` |
| `0B` | How many rows are used | `07`: all 8 |
| `0C` | **On and off** | `00`: off, `01`: on |
| `0F` | Test | `00`: no, `01`: every LED lit |

When the power comes on, it is **off**. While it is off it still takes what it is told and remembers the picture, but gives the LEDs no current. When `0C 01` arrives, the picture that it remembers lights up.

## What to look at

- Each command is 16 bits while CS is low. WireSkein says what each means (`8 digits`, `brightness 9/16`, `row 1: .##..##.`).
- The first half is the set-up: no test, 8 rows, no digits, the 8 rows cleared, and last of all **`0C 00` (off)**. The LedControl library for Arduino begins just so, and **leaves the driver off**.
- The second half is the brightness and the 8 rows of the heart. Follow the `#` and you can see it. The data is right.
- `0C 01` (on) is nowhere. WireSkein puts a frame around all of the picture sent in vain: *MAX7219 is still turned off*.

[![The second half, closer](zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-dark.wireskein)

## Compare: turned on

[![Turned on before the picture](max7219-lit.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-lit.wireskein)

The only difference is one `0C 01` in the middle ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-lit.wireskein) ・ [max7219-lit.wireskein](max7219-lit.wireskein)). Now the heart is lit.

## How to fix it

With LedControl, always turn it on in `setup()`:

```cpp
LedControl lc = LedControl(12, 11, 10, 1);   // DIN, CLK, CS, how many are chained

void setup() {
  lc.shutdown(0, false);    // turn driver 0 on
  lc.setIntensity(0, 8);    // brightness
  lc.clearDisplay(0);
}
```

`shutdown(0, false)` means "do **not** shut down", and is easily taken for the opposite. With several in a chain, turn on **every one of them**: one that is forgotten stays dark by itself.

## Turned on, and still dark

- **Send the test (`0F 01`).** It lights every LED whatever the picture and the settings, so it tells whether the power and wiring are at fault or the commands. Send `0F 00` afterwards.
- **DIN and DOUT are mixed up.** The two ends of the board look alike. The wire from the microcontroller goes to the end marked `DIN`.
- **A 3.3 V microcontroller drives a MAX7219 at 5 V.** The MAX7219 takes 3.5 V and more for high, and 3.3 V is not enough. It works at one time and not at another ([the voltage is too low](../noise/#the-voltage-is-too-low)).
- **Now and then everything stays lit, or goes dark**: noise turned a command into another one. Put 0.1 µF and 10 µF across the supply, close to the chip. Sending the set-up again now and then helps too.

## Other parts that are dark until turned on

| Part | How to turn it on |
|---|---|
| SSD1306, SH1106 (small OLEDs) | Send `AF` (display on). Most SSD1306 boards also need `8D 14` before it (their own charge pump on) |
| PCA9685 (16 servos or LEDs) | Clear the sleep bit (`0x10`) of `MODE1` (`0x00`) |
| HT16K33 (LED displays on I2C) | Send `21` (clock on) and `81` (display on) |

Where an OLED shows nothing, look for a missing `display.display()` too, if the library is Adafruit's. `print()` only changes the picture inside the microcontroller; nothing is sent to the OLED until `display()` is called.
