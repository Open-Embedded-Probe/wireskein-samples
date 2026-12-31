# Choosing an instrument: logic analyzer or oscilloscope

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [Sample rate](../sampling-speed/README.md)

[![One row of pulses four times: all different on an oscilloscope, almost the same on a logic analyzer](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/choosing.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/choosing.wireskein) ・ [choosing.wireskein](choosing.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

Instruments for looking at waveforms come in many kinds and at many prices. This page first compares, on real shapes, **what each kind shows and what it hides**. Then it goes through the choice in order: how many lines, how fast, and for how long.

If you are in a hurry:

- **Your first instrument**, for a microcontroller and its sensors: a logic analyzer. We suggest an **ESP32-P4** board with the OEP firmware.
- **More than 8 lines, or signals above 10 MHz**: a USB 3 instrument, such as **WeAct Studio's Logic Analyzer V2** or a **Sipeed SLogic**.
- **The voltage or the shape is wrong**: you need an oscilloscope. A logic analyzer cannot stand in for it.
- **One instrument for both**: an oscilloscope with digital inputs (MSO), or a USB instrument with many functions. For up to 4 lines, an ordinary 4-channel oscilloscope can read the data too.
- **Nobody looks at a screen** (tests in CI, or an AI does the work): before anything else, ask **whether a program can control it**.

The rest of the page goes into detail. Start wherever you like.

| You want to know | Read |
|---|---|
| How the two differ, and which suits your symptom | [Which one to use](#which-one-to-use), [Using both together](#using-both-together) |
| Benchtop, tablet or USB | [Shapes of oscilloscopes](#shapes-of-oscilloscopes) |
| How to use one from CI or with an AI | [Who operates it, and where?](#who-operates-it-and-where) |
| Whether 8 lines are enough, and whether USB 2.0 is | [How many lines do you need?](#how-many-lines-do-you-need) |
| How long you can record | [Streaming, or a memory of its own](#streaming-or-a-memory-of-its-own) |
| What the extra money buys | [What does a more expensive one do better?](#what-does-a-more-expensive-one-do-better) |
| How actual instruments compare | [Choosing for real](#choosing-for-real) |
| Only the order to decide in | [In short](#in-short-the-order-to-decide-in) |

## First: the two keep different things

What is on a line is a voltage.

- **An oscilloscope** measures the voltage itself.
- **A logic analyzer** keeps only whether the voltage is above or below a **threshold**, the border between high and low. Each measurement is a single bit, so it can record many lines for a long time.

The picture at the top shows one row of pulses, put out in four ways. For each, the upper line is the voltage as an oscilloscope shows it, and the lower one (LOGIC) is what a logic analyzer has. Its threshold is 1.5 V (dashed).

| Signal | On an oscilloscope | On a logic analyzer |
|---|---|---|
| GOOD | normal | normal |
| SLOW RISE | rises very slowly | a little late, nothing more |
| HIGH ONLY 2.0V | the high is only 2.0 V, too low for a 5 V part | **the same as the good one** |
| LOW ONLY 1.0V | the low stays at 1.0 V: perhaps two outputs against each other | **the same as the good one** |

Three of the four are faulty, yet every line of the logic analyzer looks clean. When "the logic analyzer shows it is right, but it does not work", look at the voltage.

## Which one to use

| | Logic analyzer | Oscilloscope |
|---|---|---|
| Keeps | high and low only | the shape of the voltage |
| Lines | 8 to 32 | 2 or 4 |
| Length | seconds to minutes, on some much longer | short; at a high rate, often less than a second |
| Good at | reading the data, showing the order of things, waiting for a rare fault | voltage, rise time, ringing, noise, the supply |
| Bad at | anything wrong with the voltage | many lines; reading long exchanges |

By symptom:

| Symptom | Start with |
|---|---|
| A sensor does not answer, values are wrong, text is garbled | the logic analyzer |
| It fails only now and then | the logic analyzer: record for long, then look for the place |
| It stopped working when 3.3 V was connected to 5 V | the oscilloscope |
| It stopped working with longer wires | the oscilloscope |
| The microcontroller restarts by itself | the oscilloscope, on the supply |
| You want to know which part of the program is slow | the logic analyzer |

### An oscilloscope alone can read the data too

There are ways to read a bus without a logic analyzer.

- **Inside the oscilloscope**: many recent ones can read (decode) I2C, SPI, UART, CAN and others, and write the values below the wave. On some models you pay extra for this.
- **On the computer, from a saved file**: even without decoding, save the recording as CSV or similar, and WireSkein reads it ([open a saved CSV and read what is in it](../scope-csv/README.md)).

The limits are the number of lines and the length.

| Channels | What you can read |
|---|---|
| 2 | Both directions of a UART, or I2C (SCL and SDA) |
| 4 | SPI (CLK, MOSI, MISO, CS), or I2C with an interrupt line and so on |

With 2 channels, SPI is down to CLK and one of the data lines. Without CS, where a byte begins has to be guessed from the pauses.

The length depends on how many points the memory holds. With 25 million points, I2C at 400 kHz recorded at 8 MS/s lasts about 3 seconds. A cheap model, or one that saves only the points on its screen, gives you far less. **For up to 4 lines, when you know where it fails, an oscilloscope alone is enough.**

### Instruments that take both at once

A **mixed signal oscilloscope** (MSO) is an oscilloscope with 8 or 16 inputs of a logic analyzer added. You read the bus on the digital inputs, and look at the suspicious line on an analog one as well.

- Even where the box says "16 digital channels", **the probe for them may be sold separately** (as with RIGOL's DHO900 series). Compare the total price.
- It records for as long as its memory lasts, like any oscilloscope. Most cannot stream for minutes.

**Saleae's** Logic series is the other way round: a logic analyzer that also measures voltage. It records the voltage and the high/low of one line at the same time. Saleae makes an MSO too (Logic MSO).

- The benefit of having both at once is that you see the voltage at the very moment the data went wrong, without lining up two recordings.
- The analog side is much slower than the digital one. The highest published rates are 100 MS/s digital and 10 MS/s analog for the Logic 8, and 500 MS/s digital and 50 MS/s analog for the Logic Pro 8 and Pro 16. At 10 MS/s you cannot see a swing faster than a few MHz. For that you need an oscilloscope.
- Analog data is large, so using more lines slows everything down.

The recordings of this collection go the opposite way. They hold voltages only; WireSkein makes the high/low lines from them and reads the bus. It can do the same with a recording from an oscilloscope, if it has all the lines of the bus ([open a saved CSV and read what is in it](../scope-csv/README.md)).

## Using both together

1. **Record all the lines for a long time with the logic analyzer.** Find which exchange failed, and where.
2. **Pick one or two lines at that place**: SDA if nobody answers an address, CLK if there is an extra clock.
3. **Connect the oscilloscope to those lines**, right at the pins of the part that receives.
4. **Set the trigger.** Use something you found with the logic analyzer, such as CS going low. Better still, let your program set a spare pin high when it fails, and trigger on that. This is the surest way.

To record one moment with both, **connect one line to both**, CS for example. Its edges let you line up the two recordings afterwards. Connect the ground of both.

On many oscilloscopes the ground clip of the probe is connected to the earth of the mains socket. **Connect it to the ground of the circuit and nothing else.** On a supply line it makes a short circuit.

## Shapes of oscilloscopes

With the same performance, the shape makes a great difference in use.

| Shape | For example | Good | Watch out for |
|---|---|---|---|
| **Benchtop** (screen and knobs) | RIGOL DHO800 / DHO900 | Switch it on and use it. With the knobs you adjust quickly while you watch the wave | Takes up space. A screen of 7 to 10 inches is small for reading long recordings |
| **Tablet** (screen and touch) | Micsig TO series | Runs on a battery, easy to carry. A large screen that takes little room on the desk | You pay for the screen and the battery: **dearer for the same performance, or weaker for the same price**. Knobs are quicker for fine adjustment |
| **USB** (no screen) | PicoScope | Uses the large screen of your computer. The recordings are on the computer from the start. Small | Useless without a computer. Adjusting with a mouse is awkward while both hands hold probes |
| **USB, many functions** | Digilent Analog Discovery 3 | Oscilloscope, logic analyzer, signal generator and power supply in one | Each part is weaker than an instrument made for it |

### One that does everything, like the Analog Discovery 3

By its published specifications it has 2 analog channels (14 bits, 125 MS/s), 16 digital lines (125 MS/s), a 2-channel signal generator and 2 power supplies. It also reads I2C, SPI, UART, CAN and more. For learning, and for trying out small circuits, it is very handy.

Mind two of its figures.

- **The memory holds 32,768 points a line.** At 125 MS/s that is only **0.26 ms**. Streaming, it reaches about 10 MS/s in total. It is not made for long recordings.
- The analog bandwidth is 9 MHz with the wires in the box, and 30 MHz or more with the BNC adapter and probes, which are sold separately. **What you connect it with changes what you see.**

Its digital inputs are made for 3.3 V, and 5 V does not harm them.

### What you need for looking at voltage

- **Bandwidth**: to see the shape of a digital signal, at least 5 times its clock; 50 MHz or more for SPI at 10 MHz. With less, corners get round and swings look smaller.
- **Sample rate**: 5 to 10 times the bandwidth is plenty. On many models it drops when you use 2 or 4 channels, so look at the rate for the number you will use.
- **Bits**: 8 are enough. For small swings, or noise on the supply, 12 or 14 bits show more.

## Who operates it, and where?

Often the **way you work** decides before performance does.

| Use | Suited | Why |
|---|---|---|
| Watching while you touch the wiring or turn a knob | a benchtop oscilloscope | Its knobs are at hand, and the wave moves all the time |
| Carrying it to where the trouble is | a tablet | Runs on a battery, and is all in one piece |
| Keeping recordings, zooming in, comparing | a USB oscilloscope, a logic analyzer | A large screen and a mouse; copes with long recordings |
| **Checking the same thing every time** (scripts, CI) | one that records from a command | Works with nobody there. Needs no screen |
| **Leaving it to an AI** | one with commands or an API that gives its results as text | An AI handles text and numbers more accurately than pictures |

For the last two, **a large screen and good knobs are money wasted**. Check these instead:

- **Is there a published way to control it from a program?** On benchtop models that is commands over LAN or USB (SCPI). On USB models it is something like PicoSDK for the PicoScope, the WaveForms SDK for the Analog Discovery, or Saleae's Automation API. For an AI, also check **whether it supports MCP** ([explained below](#mcp-how-an-ai-uses-a-tool-directly)). Instruments that work with sigrok-cli, and OEP probes, record from a plain command.
- **Does it run on your computer?** In CI that is often Linux without a screen.
- **Does it keep going when left alone?** If you must press a button on it to start, or if it opens a window that asks something, you cannot automate it.
- **Can it stay connected?** If the wires have to be moved each time, it is not automatic. A cheap one left on each board under test can be more useful than one expensive one shared by all.

### WireSkein does both

WireSkein has a screen for looking at waveforms, in the desktop app and in the browser. It is also **a test tool for CI**. A person sees a recording on the screen; a program gets the same recording as text.

For example, this is [an I2C recording where a part does not answer](../i2c-nak/README.md), read without a screen:

```
$ wireskein summary i2c-nak.wireskein
i2c-nak.wireskein: 0.0005625 s at 20 MS/s, 2 channels, complete
i2c  confirmed  scl=SCL sda=SDA  3 transactions, 0 errors, no answer from 0x48
quality: the rate is enough for every clock, no noise, no line stopped
```

It says which lines are which bus, who did not answer, and whether the rate was high enough.

- **CI**: write down what you expect, such as "0x48 answers" or "the UART runs at 115200 bps and prints this". Every recording then passes or fails. A recording that failed is kept, and only then do you open it on the screen.
- **AI**: an AI can record and read, with commands or over MCP (explained below), and decide what to look into next.
- **You**: for a signal you have never seen, or to find out why a test failed, the screen is the quickest way.

### MCP: how an AI uses a tool directly

**MCP** (Model Context Protocol) is a common way to connect AI apps to other tools. Once a tool that supports it is registered, the AI calls it by itself and gets the results. Nobody has to show it screenshots or paste results. Claude Code, Claude Desktop and many other AI apps support it.

Makers of measuring tools have begun to support it as well.

| Tool | What it does over MCP |
|---|---|
| **WireSkein** (`wireskein mcp`) | **Lists the devices and records from them**, and reads recordings: a summary, the buses decoded, their contents item by item, times measured, a test passed or failed. With the app open, it can also look at the waveform on the screen and put markers on it |
| **Saleae Logic 2** | An official MCP server, switched on in the software's settings (for the logic analyzers) |
| **The software of the WeAct Logic Analyzer V2** (U3LogicAnalyzer) | Is reported to include an MCP server that records and analyzes (not tried for this page) |

WireSkein's MCP server **reads recordings from any instrument**: `.sr`, VCD, the CSV of an oscilloscope and more. It takes one line to register, in Claude Code for example:

```
pip install wireskein
claude mcp add wireskein -- wireskein mcp
```

Then ask something like "find out what happens on the I2C bus in this recording", or "record one second of I2C with the logic analyzer that is connected, and see if the sensor answers". The AI gets a summary first, and reads in detail only where it needs to. It gets text and numbers rather than a picture of the wave, so it misreads less, and copes with long recordings.

**The AI app keeps the AI from driving your hardware unasked.** Most apps ask you before a tool runs. A safe setting is to always allow the tools that only read, and to be asked each time for the one that records (`capture`). WireSkein also never overwrites an existing file unless told to.

An AI cannot connect the wires, though. You tell it which line goes to which channel ("D0 is SCL, D1 is SDA"), and checking the ground and the voltages stays your job.

For more, see the [advanced guide](https://github.com/open-embedded-probe/wireskein/blob/main/docs/guide-advanced.md) (commands and CI) and the [guide for AI agents](https://github.com/open-embedded-probe/wireskein/blob/main/docs/ai-guide.md).

WireSkein reads the waveform of an oscilloscope it supports (RIGOL, Siglent, Keysight and others) over the network or USB; the volts a division and the trigger are set at the oscilloscope. With any other, save the recording in the oscilloscope's own way, and WireSkein opens the file: CSV, Tektronix `.isf`, LeCroy `.trc`, or the `.bin` of Keysight, RIGOL and Siglent.

## How many lines do you need?

Count the lines of the buses you want to see.

| Bus | Lines |
|---|---|
| UART | 1 (one direction) or 2 |
| I2C | 2 |
| SPI | 4, and one more CS for each further part |
| SPI with four data lines | 6 |
| I2S | 3 or 4 |
| SPI display + touch + SD card | about 8 |
| Display with an 8-bit parallel bus | 11 to 13 |

Add interrupt and reset lines, and pins that your program uses as signs. **Allow one or two for such signs; they are worth it.**

For most hobby projects 8 lines are enough. You need 16 for parallel buses, or to see several buses at once.

## Lines × rate = data to carry

The box of a logic analyzer says something like "16 channels, 200 MS/s". That does **not always mean all the lines, at that rate, for a long time**. The limit is how much data can be carried to the computer.

One measurement of one line is one bit, so the sum is easy:

> data (MB/s) = lines × rate (MS/s) ÷ 8

8 lines at 40 MS/s are 40 MB a second. With 16 lines, 20 MS/s make the same 40 MB.

| USB | Nominal speed | What it really carries, roughly | Rate with 8 lines | Rate with 16 lines |
|---|---|---|---|---|
| USB 1.1 (Full Speed) | 12 Mbps | under 1 MB/s | under 1 MS/s | under 0.5 MS/s |
| USB 2.0 (High Speed) | 480 Mbps | 40 MB/s | 40 MS/s | 20 MS/s |
| USB 3 (5 Gbps) | 5 Gbps | 400 MB/s | 400 MS/s | 200 MS/s |
| USB 3.2 Gen 2 (10 Gbps) | 10 Gbps | 800 MB/s | 800 MS/s | 400 MS/s |

The two columns on the right are the limits set by USB alone. An instrument may reach the limit of its own sampling first.

The point to remember: **USB 2.0 instruments all stream at nearly the same speed, whatever they cost.** The limit is USB, not the instrument.

### How fast a signal can you see at 10 times?

Aim for 10 times the signal, as the page on the [sample rate](../sampling-speed/README.md) explains. At 5 times you can read signals twice as fast as these.

| Streaming instrument | 4 lines (one SPI bus) | 8 lines |
|---|---|---|
| USB 2.0 (40 MB/s) | 80 MS/s: up to 8 MHz | 40 MS/s: up to 4 MHz |
| WeAct Logic Analyzer V2 (5 Gbps, 200 MS/s at most) | 200 MS/s: up to 20 MHz | 200 MS/s: up to 20 MHz |
| SLogic32U3 (10 Gbps, 1400 MS/s on 4 lines) | 1400 MS/s: up to 140 MHz | 800 MS/s: up to 80 MHz |

For I2C, UART, CAN, and SPI up to a few MHz, USB 2.0 is enough.

## Streaming, or a memory of its own

There are two ways to record.

- **Streaming**: the data goes to the computer while it is measured. You can record for as long as there is room on the disk, but USB limits the rate.
- **Memory**: the data goes into the instrument's own memory, and to the computer afterwards. This can be faster than USB, but it ends when the memory is full.

How long does a memory last?

| Memory | Recording | Lasts |
|---|---|---|
| 200 KB (inside a microcontroller) | 8 lines at 100 MS/s | **2 ms** |
| 50 million measurements a line (Kingst LA2016) | 16 lines at 200 MS/s | **0.25 s** |
| Streaming | 8 lines at 40 MS/s | 2.4 GB a minute, until the disk is full |

Some instruments compress lines that seldom change, and last longer.

A memory is fast, but **there are not many uses for it**.

- **Good for** things whose moment you know: just after power-on, or one exchange after CS goes low. A trigger starts the recording there.
- **Bad for** things that may happen at any time. A fault that comes about once a minute is hard to catch in 0.25 seconds. And as long as you do not know what the fault looks like, you cannot set a trigger for it.

In hobby projects the trouble is mostly of the second kind. **When in doubt, take an instrument that streams.** [Catching a fault that happens only now and then](../rare-fault/README.md) shows this on a real case.

## What does a more expensive one do better?

Besides rate and number of lines, its input circuit is different.

### Can you set the threshold?

[![A 1.8 V signal taken with thresholds of 1.5 V and 0.9 V](threshold.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/threshold.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/threshold.wireskein) ・ [threshold.wireskein](threshold.wireskein)

This is the signal of a 1.8 V part, with a little noise on it.

- **Threshold at 1.5 V** (an instrument fixed to suit 3.3 V signals): the high of 1.8 V is only 0.3 V above it. The noise crosses the border, and **thin pulses appear that are not there**.
- **Threshold at 0.9 V** (set to half of the signal): the same signal is recorded cleanly.

On cheap instruments the threshold is fixed. That is fine for signals of 3.3 V and 5 V. If you look at parts of 1.8 V or less, choose one where you can set it.

### Does it stand up to noise?

[![A line beside a clock, taken over short wires and over long ones](loose-wires.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/loose-wires.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/loose-wires.wireskein) ・ [loose-wires.wireskein](loose-wires.wireskein)

This is a line that changes slowly, beside a clock. SHORT was measured over short wires with a ground close by, LONG over long wires in a bundle. In LONG, each edge of the clock leaks in from the wire beside it and makes an extra pulse.

**This noise did not come from the circuit. It came in through the wires used for measuring.**

This is where the money goes in a more expensive instrument:

- a ground wire for each line, or shielded wires
- an input that ignores small swings (hysteresis), or parts that clean up the signal
- protection against high voltage and static, and a wider range of voltages it accepts
- less difference in time between the lines

With some care, a cheap one comes quite close:

- **Keep the wires short**, 10 cm or less if you can.
- **Connect the ground right beside the signals.** For fast signals use two ground wires or more.
- **Do not bundle the clock's wire with the others.**
- For fast signals, put a resistor of about 100 Ω in series near the point you measure.

The reverse holds too: with long wires in a bundle, an expensive instrument picks up the same noise. See [the circuit, or the analyzer?](../noise/README.md#the-circuit-or-the-analyzer)

### What voltage may you connect?

Some instruments use the pins of a microcontroller directly as inputs: ESP32-P4, WeAct Logic Analyzer V2, Raspberry Pi Pico. **They take 3.3 V at most, and a 5 V signal connected directly may destroy them.** Bring a 5 V line down with [two resistors](../signal/README.md#too-high-and-it-destroys-the-part), or put a level shifter in between. [Connecting the instrument](../connecting/README.md#a-5-v-signal-on-a-33-v-input) shows which resistors to take.

## Choosing for real

These are instruments that record logic, with the figures the makers publish, as of December 2026; every rate is a maximum. Those of the ESP32-P4 and the WeAct Logic Analyzer V2 were measured with the OEP firmware. The others were not measured for this page.

| Instrument | Connection | Streams | Memory | Threshold | Good for |
|---|---|---|---|---|---|
| Raspberry Pi Pico | USB 1.1 | under 1 MB/s | about 200 KB | fixed | trying it out if you have one; short recordings only |
| FX2 board, 8 channels | USB 2.0 | 8 lines at 24 MS/s | none | fixed | better than nothing |
| **ESP32-P4 (OEP)** | USB 2.0 | 8 lines at 40, 4 at 80, 2 at 160 MS/s | short recordings of 16 lines at 160 MS/s | fixed | **a first instrument** |
| Kingst LA1010 | USB 2.0 | 16 lines at 16, 6 at 50, 3 at 100 MS/s | none | -4 to +4 V | 1.8 V signals; less noise |
| Kingst LA2016 | USB 2.0 | — | 16 lines at 200 MS/s, 50 million measurements a line | -4 to +4 V | short recordings of fast signals |
| **WeAct Logic Analyzer V2 (OEP)**<br>its chip is a CH32H417 | USB 3, 5 Gbps | 8 lines at 200, 16 at 160 MS/s | none | depends on the board's supply setting | **16 lines for long, at a low price** |
| Sipeed SLogic16U3 | USB 3, 5 Gbps | 16 lines at 200, 8 at 400, 4 at 800 MS/s | — | 0 to 6 V | fast signals; 5 V directly |
| Sipeed SLogic32U3 | USB 3.2, 10 Gbps | 32 lines at 200, 16 at 400, 8 at 800, **4 at 1400 MS/s (1.4 GS/s)** | — | 0 to 6 V | many lines, and fast |
| Digilent Analog Discovery 3 | USB 2.0 | about 10 MS/s in total | 16 lines at 125 MS/s, 32,768 points a line | fixed (for 3.3 V, accepts 5 V) | everything in one; learning and trying out circuits |
| PicoScope 2000 MSO | USB | — | 2 analog channels at up to 1 GS/s, 16 digital lines; up to 128 million points in all | — | voltage and data on the computer's screen |
| Saleae Logic Pro 8 / 16 | USB 3 | 500 MS/s digital, 50 MS/s analog | — | can be chosen | seeing voltage and data together |

### ESP32-P4: a first instrument

With the firmware of [OEP (Open Embedded Probe)](https://github.com/Open-Embedded-Probe/oep-probe-arduino), WireSkein uses it directly.

- It streams 8 lines at 40 MS/s. That is all USB 2.0 can carry, so **a more expensive USB 2.0 instrument does not stream any faster**.
- With fewer lines it goes faster: for UART or I2C, 2 lines at 160 MS/s.
- The pins are chosen in software, so you can look at other lines without moving a wire.
- It also works with [WireSkein in the browser](https://open-embedded-probe.github.io/wireskein/), with nothing to install (in Chrome or Edge, which have WebUSB).
- Choose **a board that brings out the High Speed USB port**. Through a USB-to-serial chip alone it is very slow.
- Its inputs take 3.3 V at most, and the threshold is fixed.

### WeAct Logic Analyzer V2: for 16 lines, or faster signals

This is a small board that WeAct Studio sells under the name **Logic Analyzer V2**. The chip on it is WCH's **CH32H417**, but shops may not mention that, so search for the product name. Where the OEP documents say CH32H417, they mean the chip on this board.

For a USB 3 board it is very cheap. It takes the OEP firmware too.

- It streams 16 lines at 160 MS/s, or 8 lines at 200 MS/s: 5 to 8 times the data of the ESP32-P4.
- You can also ask for 16 lines at 200 MS/s. That is 400 MB a second, **right at the limit** of 5 Gbps USB. If the computer is late even for a moment, a piece may be missing.
- One line is measured at 200 MS/s at most. That is **not much more** than the 160 MS/s of the ESP32-P4. What you gain is the number of lines you can record at that rate.
- It has no trigger. You stream, and search afterwards.
- It needs a USB 3 port and a cable made for USB 3. On a USB 2.0 port you do not get these rates.
- A minute can take more than 10 GB. You need a fast SSD.

### SLogic32U3: when you want room to spare

Its USB runs at 10 Gbps, so it carries twice as much as the WeAct Logic Analyzer V2. With only 4 lines it reaches 1.4 GS/s (1400 MS/s) on each: 7 times the 200 MS/s of the Logic Analyzer V2, one measurement every 0.7 ns. With 16 lines at 400 MS/s, it records even SPI at 40 MHz at 10 times. You can set the threshold too. But the computer also needs a 10 Gbps port. On a 5 Gbps port you get half the rate or less.

### Kingst and other USB 2.0 instruments

You can set the threshold, and the input circuit is a proper one, so there is less noise. For 1.8 V signals that is a clear advantage.

Streaming, though, is still limited by USB 2.0. The LA1010's 3 lines at 100 MS/s are 37.5 MB a second. **If you replace an ESP32-P4 with one for the sake of rate or length, you gain nothing.**

Models with a memory, such as the LA2016, record faster, but for a short time.

### FX2 boards: better than nothing

These are the little boxes sold as "USB logic analyzer 24MHz 8CH". They have been around for long, and there is plenty of information about them.

They are good enough for I2C, UART, and SPI up to about 2 MHz. The threshold is fixed and the input circuit is simple. If you have one, start with it. **If you are going to buy one, we suggest an ESP32-P4 instead.**

### Raspberry Pi Pico: if you have one

The OEP firmware makes it a logic analyzer with 8 lines. But its USB runs at only 12 Mbps, so it takes only short recordings that fit in its memory. It is useful for something like **looking at I2C just after power-on**. It is not suited to long recordings.

## Using it with WireSkein

| Instrument | How |
|---|---|
| OEP probes (ESP32-P4, WeAct Logic Analyzer V2, Pico and others) | connect it by USB, and it is in the list of devices |
| FX2 boards and others sigrok supports | with `sigrok-cli` of [sigrok](https://sigrok.org/) installed, it is in the list of devices. Some, as Kingst's and DSLogic's, need more to be set up, or do not work ([the table of devices](https://github.com/open-embedded-probe/wireskein/blob/main/docs/devices.md#6-which-devices-can-be-captured-from-directly)) |
| Instruments whose maker offers its own sigrok-cli | tell WireSkein where that program is |
| Saleae, PicoScope, Digilent, Ikalogic, the oscilloscopes supported | record directly, through the maker's software or library, or over the network or USB ([the devices](https://github.com/Open-Embedded-Probe/wireskein/blob/main/docs/tutorial.md#31-the-devices-you-can-use)) |
| Anything else | record and save with the maker's software, then open the file |

sigrok-cli is a command-line program that records from many instruments. Some makers offer a version of it with their own instrument added. For a WeAct Logic Analyzer V2 with the firmware it came with, that is `u3logicanalyzer-cli`. The name does not matter: if it is used in the same way as sigrok-cli, add its path in WireSkein under Settings, Devices. Section 5 of [WireSkein's page on devices](https://github.com/open-embedded-probe/wireskein/blob/main/docs/devices.md) has the details.

- Through sigrok-cli, a device that keeps sending over USB, such as an FX2 board, records until you stop it (Linux and macOS). On Windows, and with a device that fills its own memory, you make **one recording of a set length**.
- Which instruments work depends on sigrok-cli and the versions made from it. Before you buy, check that the maker mentions sigrok or PulseView.
- Without sigrok, a VCD or CSV file saved by the maker's software can still be opened in WireSkein.

## In short: the order to decide in

1. **Is it the voltage, or the data?** Voltage: an oscilloscope. Data: a logic analyzer. Both in one: an MSO, or a USB instrument with many functions.
2. **Who operates it, and where?** With your hands on the circuit: one with a screen and knobs. At the computer: a USB one. By CI or an AI: one that runs from commands.
3. **How many lines?** Up to 8: an ESP32-P4. More: a WeAct Logic Analyzer V2 or an SLogic.
4. **How many MHz is the fastest signal?** Check that you get 5 to 10 times that with your number of lines.
5. **Do you know when it happens?** If not, take an instrument that streams.
6. **How many volts?** At 1.8 V or less, one with a threshold you can set. At 5 V, one that accepts 5 V, or something to bring it down.

## Where to go next

- [Sample rate: one signal, recorded at different speeds](../sampling-speed/README.md)
- [Connecting the instrument](../connecting/README.md): once you have it
- [Catching a fault that happens only now and then](../rare-fault/README.md): long recordings and triggers
- [What a signal is](../signal/README.md): thresholds, voltages, edges
- [Which noise is it?](../noise/README.md): where odd waveforms come from

### Where the figures come from

[Kingst's products](http://www.qdkingst.com/en/products) ・ [Sipeed SLogic16U3](https://wiki.sipeed.com/hardware/en/logic_analyzer/slogic16u3/Introduction) (with a table that compares it to the SLogic32U3) ・ [Saleae's comparison](https://saleae.com/compare-logic) ・ [Analog Discovery 3 specifications](https://studica.com/images/uploaded/Resources/Digilent/Analog_Discovery_3_specifications.pdf) ・ [PicoScope 2000](https://www.picotech.com/oscilloscope/2000/picoscope-2000-overview) ・ [RIGOL DHO900](https://www.rigol.com/intl/products/oscilloscope/DHO900.html) ・ [Saleae's API and MCP](https://docs.saleae.com/) ・ [the WeAct Logic Analyzer V2 at CNX Software](https://www.cnx-software.com/2026/11/12/weact-logic-analyzer-v2-a-10-usb-3-0-logic-analyzer-board-compatible-with-sigrok-pulseview/) ・ [U3LogicAnalyzer at Electronics-Lab](https://www.electronics-lab.com/news/weact-studio-logicanalyzer-v2-is-a-200-mhz-16-channel-usb-3-0-logic-analyzer-debugger/) ・ [capturing with OEP probes](https://github.com/Open-Embedded-Probe/oep-probe-arduino/blob/main/docs/guide/capture.md)
