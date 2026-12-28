# DS18B20: the temperature is 85 °C, or -127 °C

[All samples](../README.md) ・ [日本語](README.ja.md)

[![DS18B20: the temperature is 85 °C, or -127 °C](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ds18b20/ds18b20.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ds18b20/ds18b20.wireskein) ・ [ds18b20.wireskein](ds18b20.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A DS18B20 in an ordinary room says **85 °C**, or **-127 °C**. Neither was measured. Each is a number that stands for something that did not work, and they have different causes. So the number tells you where to look.

| You get | It means | Look at |
|---|---|---|
| 85 °C | The sensor answers, but has not measured yet | The waiting time, the sensor's supply |
| -127 °C | The sensor does not answer. The library puts this number in its place | The wiring, the pull-up resistor, the pin number |

## First: how one wire carries it all

The DS18B20 speaks **1-Wire**: commands and answers all go over the one DATA line.

- A **pull-up resistor** (4.7 kΩ) keeps the line high. The microcontroller and the sensor only ever pull it low.
- Everything begins with a **reset**. The microcontroller holds the line low for 0.48 ms and lets go. A sensor that is there then pulls it low for about 0.1 ms, to say "I am here".
- The bits follow. A short low is a 1, a long low is a 0.

Reading a temperature takes two commands.

1. **Start measuring** (`convert temperature`). The sensor measures, and writes the result into its own memory when it is done. At its finest setting (12 bits, the one it starts with) this takes **up to 0.75 seconds**.
2. **Read the memory** (`read scratchpad`). This gives whatever is in the memory at that moment.

Right after power-on, that memory holds **85 °C**, a mark that nothing has been measured yet.

## What to look at: 85 °C

The picture at the top has three exchanges.

- The first is the command to start measuring.
- The second comes only 0.01 seconds later. The sensor is still measuring, so the answer is what was there from the beginning: **85 °C** (the orange frame).
- The third comes 0.76 seconds after the start. It gives **21.5625 °C**, the real temperature.

[![The read that came too early, close up: the sensor answers properly](zoom.svg)](zoom.svg)

Close up, nothing is wrong with the second one as communication. The sensor answers, and its check bytes (CRC) are right. **A program that only looks for communication errors will not notice this 85 °C.**

[![A reset close up: the microcontroller's long low, then the sensor's short one](reset.svg)](reset.svg)

This is the reset. After the microcontroller's 0.48 ms low the line goes high for a moment, and then the sensor pulls it low for 0.11 ms. That short low is the "I am here".

### How to fix it

- **Wait until it is done**: read 0.75 seconds or more after the start. In the DallasTemperature library, `requestTemperatures()` waits for you unless told otherwise. If you use `setWaitForConversion(false)`, the waiting is up to you.
- **If you cannot wait, measure less finely**: at 9 bits (steps of 0.5 °C) it takes about 0.1 seconds.
- **If you do wait and it is always 85 °C, check the supply**: the sensor takes more current while it measures. If the supply cannot give it, the sensor restarts half way, and its memory is back at 85 °C. Measure whether its supply pin (VDD) really has 3.3 V or 5 V. This happens most easily where VDD is not connected and the sensor lives on the DATA line alone.
- **If only the first reading is 85 °C, throw it away**: nothing had been measured since power-on.

Where it can really be 85 °C, the number alone does not tell the two apart. Compare it with the readings before.

## What to look at: -127 °C

[![No sensor on the line: no reset is answered](ds18b20-none.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ds18b20/ds18b20-none.wireskein)

This is the line with no sensor connected ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ds18b20/ds18b20-none.wireskein) ・ [ds18b20-none.wireskein](ds18b20-none.wireskein)).

- After the microcontroller's long low the line goes high and stays there. The short low of the picture above is missing (the red frames).
- The microcontroller sends its command all the same, but nobody is listening.

### How to fix it

- **Check the order of the pins**: with the flat side towards you and the legs down, they are GND, DATA and VDD from the left. Connected backwards, the sensor gets hot and may be damaged. If it is hot to the touch, switch the power off at once.
- **Fit the pull-up resistor**: 4.7 kΩ between DATA and the supply. A bare sensor has none. Without it the line cannot go back up: it stays near low, or wanders. In this recording the line does go high, so the resistor is there.
- **Look for a broken wire or a loose plug**: the wire colours of waterproof sensors differ from maker to maker. Check with the seller's description.
- **Check the pin number in the program**: here the resets can be seen, so it is right. If you see nothing at all, the program is using another pin.

## Things that look alike

- **-127 °C only now and then**: with a long wire or many sensors the line rises slowly. Go down to about 2.2 kΩ. [What a signal is](../signal/README.md) shows what a slow rise looks like.
- **The temperature seems to be one reading late**: the same cause as 85 °C. From the second time on, reading without waiting gives the temperature measured before.
