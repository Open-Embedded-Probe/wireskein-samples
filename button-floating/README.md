# A push button: pressed though nobody touches it

[All samples](../README.md) ・ [日本語](README.ja.md)

[![A push button: pressed though nobody touches it](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-floating/button-floating.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-floating/button-floating.wireskein) ・ [button-floating.wireskein](button-floating.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

One push button on a pin. It works when pressed, but **the program sees presses when nobody touches it**, sometimes more of them with a hand near by. Another button does the same.

What is missing is the resistor that says what the voltage is while the button is not pressed.

## First: a button only joins two wires

A button joins two wires while it is pressed. It does not make a voltage.

Here one side goes to ground and the other to the pin.

| Button | What the pin is connected to | The pin's voltage |
|---|---|---|
| Pressed | ground | 0 V (low) |
| **Not pressed** | **nothing** | **not decided** |

It is easy to expect high while it is not pressed, but no part here makes it high. A wire connected to nothing is said to be **floating**.

## What to look at

- **The button is pressed from 150 to 250 ms.** The line is straight at 0 V.
- **At all other times nobody touches it.** The voltage goes up and down between 0 V and 3 V.
- It repeats **every 20 ms**: 50 times a second, as the mains does. It comes through the air from the wires in the walls and on the desk. Where the mains has 60 Hz, it is every 16.7 ms.
- WireSkein finds this by itself and frames it: *Floating? Moves at 50 Hz*.
- To the program this is a button pressed and let go every 20 ms.

Hardly any current flows into an input, so the smallest charge moves its voltage a lot. A hand changes it because your body picks up the same field as the wires do.

## How to fix it

**Let a resistor decide the voltage while the button is not pressed.**

- **Use the resistor inside the microcontroller.** The easiest way, with no part to add.

```cpp
pinMode(BUTTON, INPUT_PULLUP);            // not INPUT
bool pressed = digitalRead(BUTTON) == LOW;   // low while pressed
```

- **Add a resistor.** 10 kΩ from the pin to 3.3 V. It pulls the voltage up, so it is called a **pull-up**. With a long wire or much noise this is the safer way: the one inside is 30 to 50 kΩ or so, and pulls weakly.

[![With a pull-up: 3.3 V while not pressed](button-pulled.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-floating/button-pulled.wireskein)

With `INPUT_PULLUP` ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-floating/button-pulled.wireskein) ・ [button-pulled.wireskein](button-pulled.wireskein)): 3.3 V while not pressed, 0 V only while pressed. The same field is there, but the resistor holds the line and hardly any of it is left.

### If the button's other side goes to 3.3 V

Then it is the other way round. Pressed is high, so a resistor has to make it low while not pressed: 10 kΩ from the pin to **ground**, a **pull-down**. With `INPUT_PULLUP` it would be high whether pressed or not.

| The button's other side | The resistor it needs | Pressed is |
|---|---|---|
| ground | pull-up | low |
| 3.3 V | pull-down | high |

## If `INPUT_PULLUP` does not help

- **The pin has no resistor inside.** GPIO34, 35, 36 and 39 of the ESP32 are inputs only and have none. Setting it gives no error, and the pin floats as before. Add 10 kΩ outside, or take another pin.
- **The program reads another pin.** The number on the board and the one in the program may differ (`D1` on an ESP8266 board is GPIO5). A pin that is not used floats, and looks just like this.
- **The button is turned.** The four legs of a button are joined in twos inside. Turned by 90 degrees, it is always closed. Use two legs across a corner and it cannot go wrong.
- **A wire is loose.** Move the wires in the breadboard a little and see whether the waveform changes.
- **One press counts as several**: that is another problem. See [A push button: one press is counted several times](../button-bounce/README.md).

## It is not only buttons

Any input whose voltage nobody decides does the same.

- A signal from a board that is switched off or has not started yet. [A 0x00 on a UART](../uart-break/README.md) can come from this too.
- A sensor's interrupt output that only pulls low and never drives high (open drain). If the datasheet says open drain, it needs a pull-up.
- A reset or enable pin left unconnected: the part restarts by itself now and then.

How a floating line works in detail is in [What a signal is](../signal/README.md), under floating.
