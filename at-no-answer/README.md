# AT commands: the module does not answer

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![AT commands: the module does not answer](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-no-answer.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-no-answer.wireskein) ・ [at-no-answer.wireskein](at-no-answer.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

To set up an HC-05 Bluetooth module, `AT` is typed into the serial monitor. It should answer `OK`, and **nothing comes back**. `AT+VERSION?` and `AT+NAME?` are no better. The speed is right, and so is the wiring.

What is missing is the **end** of the command. The module is still waiting for the rest.

## First: AT commands and their line end

AT commands set up a device by sending it text over a UART. They come from telephone modems, and are used today by Bluetooth modules (HC-05), Wi-Fi modules (the AT firmware of an ESP8266 or an ESP32) and mobile network modules (SIM800 and others).

Characters arrive one by one, so the module cannot tell where a command ends: after `AT` there may come `+NAME?`. A **line end** says "that was all":

| Name | Value | Written |
|---|---|---|
| CR (carriage return) | `0x0D` | `\r` |
| LF (line feed) | `0x0A` | `\n` |

Most modules wait for **both, CR and LF** (`\r\n`). Neither can be seen on a screen, so it is easy not to notice that they were not sent.

## What to look at

- `TX` is the line to the module. There are three short bursts, 0.8 s apart. Closer, the second one is the 11 characters of `AT+VERSION?`. Every character is right.
- **There is nothing after the `?`.** Had a line end been sent, `\r` and `\n` would stand there.
- `RX` is the line back from the module. It stays high throughout. The answer is not garbled: **there is none**.
- WireSkein marks each of the commands: *AT command without its line end (CR LF)*.

[![The second command, closer: it ends with the question mark](zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-no-answer.wireskein)

## Compare: with the line end

[![With the line end, the answer comes at once](at-answered.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-answered.wireskein)

The same `AT+VERSION?` with `\r\n` after it ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-answered.wireskein) ・ [at-answered.wireskein](at-answered.wireskein)). About 4 ms later the module answers `+VERSION:2.0-20100601` and `OK`.

## How to fix it

**From the Arduino IDE's serial monitor**, change its line ending: the choice next to the box you type in has to say **Both NL & CR**. With *No line ending* or *New Line* there may be no answer.

**From a program**, use `println()`, or add it yourself:

```cpp
Serial1.println("AT");        // puts \r\n at the end
Serial1.print("AT\r\n");      // the same
```

`print("AT")` and `print("AT\n")` are not enough.

## With the line end, and still no answer

- **The speed is wrong.** Each module has its own. An HC-05 starts out with 38400 baud in the mode that takes AT commands, and 9600 baud otherwise. The AT firmware of an ESP8266 uses 115200 baud.
- **It is not in the mode that takes AT commands.** Hold the HC-05's button down while the power comes on. When its LED blinks slowly, every 2 s, it is.
- **TX and RX are mixed up.** Your TX goes to the module's RX. See [two TX joined](../uart-tx-tx/).
- **The commands come too fast.** Wait for the `OK` of one before sending the next.
- **An HC-06 does not wait for a line end.** It looks just like an HC-05, but takes a pause for the end of the command, and with some of them a line end does harm. Where the module answers, WireSkein does not make this mark.
