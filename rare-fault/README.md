# Catching a fault that happens only now and then: long recordings and triggers

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/)

[![Catching a fault that happens only now and then: long recordings and triggers](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-fault.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-fault.wireskein) ・ [rare-fault.wireskein](rare-fault.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A sensor board sends a line of text such as `temp=25.5` over a UART once a second. Most lines arrive, but **now and then one is garbled**. Whenever you connect something to look at the waveform, it works.

Such a fault is harder to catch than to fix. This page uses a recording of 24 seconds to show two ways of catching it.

## First: why it gets away

Many fast logic analyzers store what they measure in a memory of their own, and that memory holds only a moment. Say it holds 0.25 s, and the fault happens once in 24 s. The chance that one recording contains it is 0.25 ÷ 24, **about 1 %**.

There are two ways.

1. **Record for a long time**: keep recording until it happens, and look for it afterwards.
2. **Wait with a trigger**: decide on a condition, and keep only what surrounds the moment it comes true.

## Way 1: a long recording

The picture at the top is all 24 seconds. `TXD` is the UART, `MOTOR` switches a motor in the same machine, and `FAIL` is an output of the receiving microcontroller. Its program sets `FAIL` high when a line makes no sense.

- `TXD` carries one line of text a second.
- At 14.5 s `FAIL` goes high, once. **That is the fault.**
- The orange boxes are the thin pulses that WireSkein found (*Thin pulse*). There are four places, and each is **the moment `MOTOR` goes high**.

Here is the fault, closer.

[![The garbled line: the motor started in the middle of the text](zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-fault.wireskein)

The motor started after `tem` had been sent, and many thin pulses got into the line. The characters after that are broken, and so are their stop bits (*Bad stop bit*).

Why did nothing go wrong the other three times? This is 8.75 s.

[![No fault: the same noise, but no text on the line](harmless.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-fault.wireskein)

The same thin pulses are there. But **nothing was being sent just then**, so there was no character to break.

That explains the fault. Noise gets in every time the motor starts, and **it does harm only when it falls into the text**. A line takes 23 ms, the noise lasts about 9 ms, and a line comes once a second, so that happens about once in 30 starts. "Now and then" was the chance of two things coming together.

This is the strength of a long recording: **you can compare with the times it did not fail**. The moment of the fault alone might make you suspect the motor, but it would not show that the other three starts had the same noise.

### How long can you record?

Very long, if you go no faster than you need. For a UART of 4800 baud, 50 kS/s is enough ([working out the rate you need](../sampling-speed/#working-out-the-rate-you-need)).

| Signal | Speed | 8 lines for an hour |
|---|---|---|
| UART 4800 baud | 50 kS/s | 180 MB |
| UART 115200 baud | 1.2 MS/s | 4.3 GB |
| I2C 400 kHz | 8 MS/s | 29 GB |

That is what the instrument sends to the computer. If the lines rest most of the time, the saved file is far smaller: the 24 seconds above, three lines as voltages, take 20 KB.

You need an instrument that can **keep streaming** to the computer ([streaming, or a memory of its own](../choosing/#streaming-or-a-memory-of-its-own)). With WireSkein's command line, this records ten minutes:

```
wireskein capture --source DEVICE --channels TXD=D0,MOTOR=D1,FAIL=D2 \
    --rate 50k --mode stream --duration 600s -o long.wireskein
```

For `DEVICE`, put a name that `wireskein capture --list` shows. The names of the lines (`D0` and so on) depend on the device.

## Way 2: wait with a trigger

When you have to wait for hours, or the signal is so fast that only a memory can take it, use a trigger.

[![Only what surrounds the moment FAIL goes high](rare-trigger.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-trigger.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-trigger.wireskein) ・ [rare-trigger.wireskein](rare-trigger.wireskein)

Here the condition was "`FAIL` goes high", and 1.1 s before it and 0.1 s after it were kept. The marker at the right is the moment of the trigger. The good line before is there too, for comparison.

### Keep what came before

What matters most about a trigger is to **keep the time before it** (the pretrigger), because you always notice a fault after its cause. Here too, `FAIL` goes high only after the whole line has arrived. A recording that starts at that moment would show neither the garbled line nor the motor starting.

While it waits, the instrument keeps measuring and throws away the oldest samples. When the condition comes true, it saves what it still has as "before".

### Which condition?

| Condition | Use it for |
|---|---|
| A line changes (an edge) | CS goes low, a reset, a button pressed |
| A line stays still too long | A program that hangs, a message a second that does not come |
| The width of a pulse | Pulses too thin, a low too long |
| A certain value | A certain address or byte on the bus |
| **A signal from your program** | A fault whose waveform you do not know |

The last is the most useful. The fault may be hard to recognize in the waveform, but your program notices a wrong checksum, a timeout or a silly value. Use a spare pin to say so.

```cpp
if (!parse(line)) {
  digitalWrite(PIN_FAIL, HIGH);   // trigger here
  delay(300);
  digitalWrite(PIN_FAIL, LOW);
}
```

That is how `FAIL` works in this example. In a long recording it marks the place as well.

With an instrument that streams, WireSkein can watch for the condition on the computer. This keeps the surroundings of every fault, for an hour at most:

```
wireskein capture --source DEVICE --channels TXD=D0,MOTOR=D1,FAIL=D2 --rate 50k \
    --soft-trigger 'FAIL=rise' --pretrigger 1s --post 100ms \
    --segments 0 --duration 3600s -o fail.wireskein
```

The condition can also be the width of a pulse or a character of a UART ([capturing](https://github.com/open-embedded-probe/wireskein/blob/main/docs/capturing.md) §5).

## Which way to use

- **When in doubt, record for a long time.** You need no condition, and can compare with the times it worked.
- **If you can name the condition and the wait is long**, use a trigger.
- **While you do not know what is going on, keep the trigger simple.** If the fault does not look the way you expected, you wait forever and get nothing.
- Either way, **record the lines that may have to do with it**. Without `MOTOR`, nobody would find the cause here. Think of motors, relays, a radio that sends, and the supply voltage.

## Fixing this fault

- Keep the signal wire away from the motor's wires. Make it short, and run a GND wire beside it.
- Put a 0.1 µF capacitor across the motor's terminals. It cuts the noise from the brushes.
- Give the motor its own supply and GND wires, joined with the microcontroller's only at the power supply.
- Add a checksum to each line, and drop a line that does not match. You can never remove all noise, so it is safest to **build the program so that a garbled line does no harm**.

There is more in [Which noise is it?](../noise/).

## Notes

- In the triggered recording the text reads `temp<25.5`, with only one character wrong. WireSkein tries to read past thin pulses, so what it can read changes a little with the stretch recorded. The receiving microcontroller gets worse than that.
- Both recordings were computed, and are taken from the same 24 seconds.
