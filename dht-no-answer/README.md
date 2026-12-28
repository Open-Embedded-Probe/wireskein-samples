# A DHT11 / DHT22: no answer from the sensor

[All samples](../README.md) ・ [日本語](README.ja.md)

[![A DHT11 / DHT22: no answer from the sensor](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/dht-no-answer/dht-no-answer.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/dht-no-answer/dht-no-answer.wireskein) ・ [dht-no-answer.wireskein](dht-no-answer.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The program says "Failed to read from DHT sensor", or shows `nan`. The program asks correctly; the sensor does not answer.

**How they talk**: a DHT11 or DHT22 uses one line (DATA) for both the question and the answer. Both sides only pull it low; a pull-up resistor brings it back to high. The microcontroller asks by holding the line low for a while. Then it lets go, and the sensor answers on the same line.

## What to look at

[![The request: DATA low for 20 ms, then high and nothing more](zoom.svg)](zoom.svg)

- **DATA low for 20 ms is the question.** A DHT11 wants 18 ms or more, a DHT22 at least 1 ms.
- **After it, the line only stays high.** A sensor that is there pulls it low for 80 µs within some 40 µs, then sends its 40 bits. Here nothing comes, three times; WireSkein frames each in red.
- **The line does go back up.** So it is not shorted to ground, and something pulls it up: the resistor, or the microcontroller's own.

## How to fix it

- **Check the supply at the sensor's own pins.** 3.3 V or 5 V between its first and last pin, measured there, not at the board.
- **Check the order of the pins.** On the bare sensor: 1 supply, 2 DATA, 3 not used, 4 ground. On small boards with three pins the order differs from maker to maker. Read what is printed beside them.
- **Check that this pin is the one the program uses.** Here it is, as the question is seen on it. Measure at the sensor's end of the wire to be sure that the question arrives.
- **Pull it up with 4.7 to 10 kΩ.** Most boards have it. A bare sensor needs one, all the more on a long wire.
- **Wait after switching on.** The sensor needs 1 to 2 s before it answers, and between two questions a DHT11 wants 1 s and a DHT22 2 s. WireSkein marks a question that comes too soon.
- **Try another sensor.** One that was once wired the wrong way round may be dead.
