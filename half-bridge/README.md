# A half bridge: both transistors on at once

[All samples](../README.md) ・ [日本語](README.ja.md)

[![A half bridge: both transistors on at once](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/half-bridge/half-bridge.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/half-bridge/half-bridge.wireskein) ・ [half-bridge.wireskein](half-bridge.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The two gate signals of a motor driver or a power converter, at 20 kHz. The transistors get hot, or one dies now and then, though the program leaves 1 µs between them. In 3 of 40 periods it does not.

HIGH switches the upper transistor on, LOW the lower one. Both on at once join the supply to ground.

**The words**: two transistors, one above the other between the supply and ground, with the motor or other load connected to the point between them, are a half bridge. With the upper one on, the output is at the supply's voltage; with the lower one on, at 0 V. The terminal that switches a transistor is its **gate**, and these are the signals of the two gates.

## What to look at

[![LOW rises 0.6 µs before HIGH falls](zoom.svg)](zoom.svg)

- **Between one and the other both are low for 1 µs.** This is the dead time. A transistor needs a while to switch off, and the other must not come on before.
- **In the frame both are high.** LOW rises 0.6 µs before HIGH falls. For that long the current is held back by nothing but the wires and the transistors.
- **It is only now and then.** It happens where the program has just changed how long HIGH is on: LOW had its new time a period before HIGH. Looking at one period on a screen does not show it. WireSkein looks at every one, and frames those where both are on.

## How to fix it

- **Let the hardware make the pair.** Many timers have a complementary output with a dead time (TIM1 and TIM8 of an STM32, the MCPWM of an ESP32). The program then sets one number, and the two can not disagree.
- **Change the times at the period's end.** Where two channels are needed, write both to the preload registers, so that they are taken over together.
- **Use a gate driver that forbids it.** Drivers such as the IR2104 take one signal and make both, with a dead time of their own.
- **Measure at the gates too.** What counts is when the transistors switch. A gate resistor delays each, so the 1 µs of the signals may be less at the gates.
- **Begin with a current limit.** Try a new program on a bench supply set to a small current.
