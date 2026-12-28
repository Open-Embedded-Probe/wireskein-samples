# Power: the board restarts again and again once Wi-Fi is used

[All samples](../README.md) ・ [日本語](README.ja.md)

[![Power: the board restarts again and again once Wi-Fi is used](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/brownout/brownout.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/brownout/brownout.wireskein) ・ [brownout.wireskein](brownout.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

An ESP32 board restarts as it tries to join the Wi-Fi. The serial monitor says `Brownout detector was triggered`, and everything begins again. A program that only lights an LED runs for hours.

## First: a supply's voltage is not always the same

A "3.3 V supply" does not stay at 3.3 V all the time. When the parts on it take a lot of current, it falls for that moment.

- Between the source and the chip there are the USB cable, connectors, the board's tracks and the regulator (the part that makes 3.3 V from 5 V). The more current flows, the more voltage each of them loses.
- An ESP32 takes some 0.05 A to 0.1 A most of the time. **While its Wi-Fi sends, that jumps to 0.3 A to 0.5 A.**
- When the current jumps, the first to give it are the **capacitors** close by. If they are too small, the voltage falls before the supply catches up.

A microcontroller makes mistakes when its voltage is too low. So many of them have a circuit that stops them below a set voltage and starts them afresh. This is **brownout detection**. On an ESP32 it acts at about 2.4 V unless set otherwise.

In other words, nothing is broken. **The chip is telling you that its supply is too weak.**

## What to look at

3V3 is the voltage at the chip's supply pin. TXD0 is the line on which it writes to the serial monitor.

[![The supply falls each time the radio sends, the third time below 2.4 V](zoom.svg)](zoom.svg)

- After `wifi: connecting...`, 3V3 falls three times, once for each time the radio sends.
- The first two stop at about 3 V, and the voltage comes back. The chip runs on.
- The third is longer. The chip stops **as the voltage reaches 2.4 V**. The radio is off then and the current falls, so the voltage comes back at once.
- WireSkein knows 3V3 for a supply by its name, finds the falls by itself and frames them: *Supply falls to 2.39 V (from 3.28 V)*.
- The chip gives its reason in the text that follows. `Brownout detector was triggered` is about the voltage; `rst:0xc` is the kind of restart.

The high level of TXD0 falls with 3V3. An output's high level is the chip's own supply: when that falls, every signal to the other parts gets lower too.

## A multimeter does not show it

The voltage is low for only half a millisecond or so. A multimeter measures a few times a second and shows an average, so it says 3.3 V all along. **Use an oscilloscope, right at the chip's supply pin.**

- Set about 1 ms a division.
- Trigger on a falling edge at 3.0 V to catch the moment it falls.
- Connect the probe's ground to a ground close by, with a short lead.

## How to fix it

Try the easy ones first.

1. **Change the USB cable**: a thin or long one can lose 0.5 V or more by itself. Take a short, thick one, and plug it into the computer itself rather than a hub.
2. **Add a capacitor between 3V3 and GND**: 100 µF to 470 µF, close to the chip. It carries the board through short falls. Mind the plus and minus of an electrolytic one.
3. **Check the regulator**: it must be able to give 0.5 A or more, and those on some old or small boards cannot. The 3.3 V pin of an Arduino Uno gives about 0.05 A: too little for an ESP32 or an ESP8266.
4. **Give the other parts a supply of their own**: do not run servos, motors or RGB LED strips from the same 3.3 V or USB as the chip. Do connect the grounds.
5. **On batteries, check the kind**: a coin cell (CR2032) loses much of its voltage at as little as 0.02 A. It cannot run Wi-Fi.

You will find programs that turn brownout detection off. **That does not fix it.** Instead of restarting, the chip runs on too little voltage, and you get faults with no visible cause, or a damaged flash memory.

## Things that look alike

- The text says `Guru Meditation Error` or `wdt` instead of `Brownout`: the fault is in the program, not in the supply.
- It fails only while it is being programmed, or starts on some tries and not on others: the voltage may rise too slowly at power-on. Measure 3V3 the same way.
- It restarts as a servo or a motor starts to move: the cause is the same. Measure the 5 V side as well, to see where the voltage is lost.
