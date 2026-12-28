# Oscilloscope: open a saved CSV and read what is in it

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/)

[![Oscilloscope: open a saved CSV and read what is in it](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/scope-csv/scope-memory.csv)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/scope-csv/scope-memory.csv) ・ [scope-memory.csv](scope-memory.csv) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A UART signal seen on an oscilloscope, saved as CSV and opened in WireSkein. Even where the oscilloscope cannot decode protocols, the text can be read from the file it saves.

Saved the wrong way, though, it cannot. This page has the same signal saved in two ways.

## First: what is in the CSV

A CSV is plain text: numbers with commas between them. In an oscilloscope's, each line is one measurement, a time and a voltage.

```
Time(s),CH1(V)
0.000000e+00,3.353
1.000000e-06,3.221
2.000000e-06,3.300
```

Here the time goes on by 1 µs a line (`1.000000e-06` seconds): one measurement each microsecond, a million a second (1 MS/s). How the lines and units are named differs from maker to maker; WireSkein goes by what is in the file.

## How to open it

1. In the oscilloscope's save menu, choose **CSV** as the format.
2. If you can choose what to save, take the **whole memory**, not the screen ("Memory", "All", "Maximum": the name depends on the model). The reason comes below.
3. Bring the file to your computer, on a USB stick for example, and drop it on WireSkein's window. [The browser version](https://open-embedded-probe.github.io/wireskein/) will do; the file is not sent anywhere.

WireSkein then finds the voltage that parts high from low (the threshold, dashed), makes a digital line of it, and looks for a bus. The `t`, `e`, `m`, `p` in the picture above were read that way.

## Saved from the screen, it cannot be read

[![Only the screen's points saved](scope-screen.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/scope-csv/scope-screen.csv)

The same signal, with only the points on the screen saved ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/scope-csv/scope-screen.csv) ・ [scope-screen.csv](scope-screen.csv)).

- A screen is only some 1200 points wide. If it shows 6 ms, the points are 6 ms ÷ 1200 = **5 µs** apart.
- At 115200 bps, one bit of a UART lasts 1 s ÷ 115200 = **8.7 µs**. Not even two points fall in each bit.
- Many points lie half way up or down, and the pulses seem to be of all widths. The signal is not like that; there are **too few points**.

However clean it looked on the oscilloscope, these points are all that was saved. WireSkein sees that nearly every change comes within 3 points of the last one. It does not take the line for a bus, and says *capture faster*.

## How many points you need

Aim for **5 points a bit or more**. With 10 you are safe.

| Signal | One bit (one clock) | Points this close, for 5 | Points to save for 6 ms |
|---|---|---|---|
| UART, 9600 bps | 104 µs | 20 µs or less | 300 or more |
| UART, 115200 bps | 8.7 µs | 1.7 µs or less | 3,500 or more |
| I2C, 100 kHz | 10 µs | 2 µs or less | 3,000 or more |
| I2C, 400 kHz (its high is short, so finer) | 2.5 µs | 0.25 µs or less | 24,000 or more |
| SPI, 1 MHz | 1 µs | 0.2 µs or less | 30,000 or more |

Where there are too few, do one of these.

- **Save the whole memory**: the oscilloscope holds far more points than its screen shows.
- **Make the memory longer**: it is among the acquisition settings (Acquire). The same time is then measured more finely.
- **Use fewer seconds a division**: less time fits on the screen, and the points are closer together. Capture only the part you need.

The CSV's time column says whether there are enough: the difference between two lines is the distance between two points.

## Which lines to save together

- **I2C needs both SCL and SDA, SPI both the clock and the data.** One alone cannot be read. Save two channels in one file, or open the channels' files together.
- Begin before the data does, while the line rests. If the recording begins in the middle, nothing says where the first character starts.
- Make the signal more than half as high as the screen. If it is much smaller, the steps of its voltage are coarse, and noise is as large as they are.
