# A stepper motor: its position drifts as it goes to and fro

[All samples](../README.md) ・ [日本語](README.ja.md)

[![A stepper motor: its position drifts as it goes to and fro](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/stepper-dir/stepper-dir.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/stepper-dir/stepper-dir.wireskein) ・ [stepper-dir.wireskein](stepper-dir.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A stepper motor moves a slide to and fro. Ten steps on and ten steps back should end where it began. After some dozens of turns it stops somewhere else. Turning one way only, it does not drift.

The cause: **too little time between the change of direction and the first step after it**.

## First: STEP and DIR

A stepper motor turns by a fixed angle each time it is told to. The usual ones make one turn in 200 steps. A pin of a microcontroller cannot give the current, so a **driver** (A4988, DRV8825, TMC2209) sits between them. Two wires go to the driver.

| Wire | What it does |
|---|---|
| **STEP** | One step each time it goes from low to high |
| **DIR** | The direction: high one way, low the other |

No wire tells the microcontroller where the motor is. It counts the steps it sent and **believes** the motor is there. If the driver takes one of them in another way, the position is off and nobody notices.

The driver looks at **DIR at the moment STEP goes high**. DIR must have been still for a short while before. That while is the **setup time**.

## What to look at

- STEP has a pulse every 0.5 ms, three groups of ten, and DIR changes from group to group.
- The whole picture shows nothing wrong. **By the numbers of steps and their direction the program is right.**

[![STEP goes high 0.2 µs after DIR changed](zoom.svg)](zoom.svg)

- Where the direction changes, closer: **STEP goes high 0.2 µs after DIR changed**.
- A DRV8825 asks for 0.65 µs. With less, **it may take the first step in the old direction**.
- WireSkein knows the two lines by their names, STEP and DIR, and frames the places where the time is short. The summary, under *In no bus*, also says how many steps went each way.

A step taken the wrong way is one back in place of one on: **the position is off by two steps**. It need not happen every time. Sometimes the driver is quick enough and sometimes not, and the more turns, the more it adds up.

## Why it happens

This program worked on an AVR Arduino such as the UNO.

```cpp
digitalWrite(DIR_PIN, forward);
for (int i = 0; i < 10; i++) {
  digitalWrite(STEP_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(STEP_PIN, LOW);
  delayMicroseconds(500);
}
```

`digitalWrite()` takes some microseconds on an UNO, so there was time between DIR and STEP though nobody had asked for it. **A fast microcontroller such as the ESP32 takes 0.1 to 0.2 µs.** If the drift began when you changed the board, look here first.

## The time depends on the driver

| Driver | From DIR's change to STEP | STEP high for |
|---|---|---|
| TMC2209 | 0.02 µs | 0.1 µs |
| A4988 | 0.2 µs | 1 µs |
| DRV8825 | 0.65 µs | 1.9 µs |
| Drivers in a case, such as the DM542 | 5 µs | 2.5 µs |

A driver in a case has **optocouplers** at its inputs: parts that pass the signal on as light, so that the two sides share no wire. They are safe but slow. The figures differ between products, so check the manual of yours.

WireSkein warns where the time is under the 0.65 µs of a DRV8825, and notes where it is under 5 µs. The notes are no trouble for an A4988 or another small board.

## How to fix it

- **Wait after changing DIR.** One line, `delayMicroseconds(5)`; 10 µs for a driver in a case. The direction changes seldom, so nothing gets slower.
- **Do not change DIR right after a step.** DIR must stay for a while after STEP went high as well, for most drivers about as long as in the table.
- **With a library**: some change DIR and STEP one right after the other. If the position drifts, look for a setting of that time, and record the two lines to check.

[![The recording with 6 µs between DIR and STEP](stepper-good.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/stepper-dir/stepper-good.wireskein)

With the line added ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/stepper-dir/stepper-good.wireskein) ・ [stepper-good.wireskein](stepper-good.wireskein)). The whole picture looks the same, but nothing is framed.

## If these two are right and it still drifts

- **It drifts when turning one way too**: not the direction. It turns too fast, or gets fast too suddenly, and the motor cannot follow. Begin slowly and speed up step by step.
- **It moves half as far, or twice as far**: the setting that divides a step into smaller ones (microstepping) is not what the program thinks.
- **It hums but does not turn**: the motor's wires are paired wrongly, or the current is set too low.
- **STEP's pulses are too short**: shorter than the right column of the table, and the driver does not count them.
- **It moves while standing still**: with the driver switched off (ENABLE), the weight of the slide turns it.
