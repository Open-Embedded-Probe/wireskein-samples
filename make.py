"""Make every sample's recording and pictures, and check that WireSkein reads it as its page says.

    python make.py [NAME ...]        (needs wireskein and numpy)

Synthetic: a bus is worked out as voltages (I2C: an open drain pulled low by a transistor, pulled up by a resistor
against the wire's capacitance; UART and SPI: outputs that drive both ways). A recording holds the voltages alone;
WireSkein finds each line's threshold, makes the digital line of it and reads the bus from that. So what
goes wrong goes wrong for its real reason.

Real (REAL): a part cut out of a recording of real hardware, kept as it is: only its pictures are made again.
"""
import functools
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

from wireskein import _fileformat as ff

HERE = Path(__file__).parent
# the command line that reads and draws: this Python's, or another given (WIRESKEIN=/path/to/wireskein-rs)
WIRESKEIN = [os.environ["WIRESKEIN"]] if "WIRESKEIN" in os.environ else [sys.executable, "-m", "wireskein.cli"]
HZ = 20_000_000                      # the samples a second
VDD = 3.3


class I2C:
    """Who pulls each line low when, as (time, level) steps in seconds; marks where a page points at a place."""

    def __init__(self, khz=100):
        self.q = 1 / (khz * 1000) / 4
        self.t = 60e-6
        self.scl, self.sda, self.marks = [(0, 1)], [(0, 1)], {}

    def _set(self, line, level):
        if line[-1][1] != level:
            line.append((self.t, level))

    def start(self):
        self._set(self.sda, 0)
        self.t += 2 * self.q
        self._set(self.scl, 0)
        self.t += self.q

    def again(self):
        self._set(self.sda, 1)
        self.t += self.q
        self._set(self.scl, 1)
        self.t += 2 * self.q
        self.start()

    def bit(self, b):
        self._set(self.sda, b)
        self.t += self.q
        self._set(self.scl, 1)
        self.t += 2 * self.q
        self._set(self.scl, 0)
        self.t += self.q

    def byte(self, v, nak=False):
        for k in range(8):
            self.bit(v >> (7 - k) & 1)
        self.marks.setdefault("ack", []).append(self.t)
        self.bit(int(nak))
        self.t += self.q

    def stop(self):
        self._set(self.sda, 0)
        self.t += self.q
        self._set(self.scl, 1)
        self.t += 2 * self.q
        self._set(self.sda, 1)
        self.t += 60e-6


class SPI:
    """A master in mode 0 or 1 and a flash chip that reads in mode 0 (at the rising edge, its answer changed at the
    falling one)."""

    def __init__(self, mode=0, khz=1000):
        self.mode, self.q, self.t = mode, 1 / (khz * 1000) / 2, 10e-6
        self.lines = {"CS": [(0, 1)], "CLK": [(0, 0)], "MOSI": [(0, 0)], "MISO": [(0, 1)]}
        self.marks = {}

    def _set(self, line, level):
        if self.lines[line][-1][1] != level:
            self.lines[line].append((self.t, level))

    def cs(self, level):
        if level == 0:
            self.marks.setdefault("cs", []).append(self.t)
        self.t += self.q
        self._set("CS", level)
        if level:
            self.t += 50e-9
            if "MISO" in self.lines:
                self._set("MISO", 1)                 # (let go by the chip, kept high by a pull-up)
            self.t += 6 * self.q
        else:
            self.t += self.q

    def byte(self, out, answer=0xFF):
        for k in range(7, -1, -1):
            if self.mode:                            # the data changes as the clock rises
                self._set("CLK", 1)
                self._set("MOSI", out >> k & 1)
            else:
                self._set("MOSI", out >> k & 1)
                if "MISO" in self.lines:
                    self._set("MISO", answer >> k & 1)
                self.t += self.q
                self._set("CLK", 1)
            self.t += self.q
            self._set("CLK", 0)
            if self.mode:
                self.t += self.q
        self.t += self.q


def uart(text, baud=115200, idle=1, gap=0, even=False):
    """A sender's line: 8 data bits, no parity (`even`: 7 and an even parity), one stop bit; `gap` bits between the
    lines of text."""
    t, steps = 100e-6, [(0, idle)]
    for c in text:
        c8 = c | (c.bit_count() & 1) << 7 if even else c
        for b in [0, *(c8 >> k & 1 for k in range(8)), 1]:
            b = b if idle else 1 - b
            if steps[-1][1] != b:
                steps.append((t, b))
            t += 1 / baud
        if c == 10:
            t += gap / baud
    return steps, t + 100e-6


def driven(steps, end, top=VDD, slew=25e-9, hz=HZ):
    """The voltage of an output that drives both ways: 0 or `top`."""
    return volts(steps, end, slew, slew, top, 0.0, hz)


def volts(steps, end, rise, fall=20e-9, VDD=VDD, low=0.1, HZ=HZ):
    """The line's voltage: towards `low` while pulled low, else up to VDD through the pull-up (time constants)."""
    n = round(end * HZ)
    want = np.empty(n)
    at = [round(t * HZ) for t, _ in steps] + [n]
    for (_, level), a, b in zip(steps, at, at[1:]):
        want[a:b] = level
    v, out = VDD if want[0] else low, np.empty(n)
    up, down = 1 - np.exp(-1 / HZ / rise), 1 - np.exp(-1 / HZ / fall)
    for i in range(n):
        v += (VDD - v) * up if want[i] else (low - v) * down
        out[i] = v
    return out


def rings(steps, end, hz, mhz=25, damping=0.09, top=VDD):
    """The far end of a long wire driven hard: past the level and back, `mhz` times a microsecond, dying away."""
    t, v = np.arange(round(end * hz)) / hz, np.full(round(end * hz), top * steps[0][1])
    w = 2 * np.pi * mhz * 1e6
    wd = w * np.sqrt(1 - damping ** 2)
    for (_, was), (at, level) in zip(steps, steps[1:]):
        k = round(at * hz)
        x = t[k:] - at
        v[k:] += top * (level - was) * (1 - np.exp(-damping * w * x) * (np.cos(wd * x) + damping * w / wd * np.sin(wd * x)))
    return np.clip(v, -0.7, top + 0.7)               # (the inputs' protection diodes take the rest)


def temperature(nak_address=False):
    """An LM75 (0x48) asked for its temperature: 25.5 C, or no answer to its address."""
    b = I2C()
    for _ in range(3 if nak_address else 1):         # (a driver tries again)
        b.start()
        b.byte(0x48 << 1, nak=nak_address)
        if nak_address:
            b.stop()
    if not nak_address:
        b.byte(0x00)
        b.again()
        b.byte(0x48 << 1 | 1)
        b.byte(0x19)
        b.byte(0x80, nak=True)
        b.stop()
    return b


def i2c(b, rise=0.33e-6):
    return {"SCL": volts(b.scl, b.t, rise), "SDA": volts(b.sda, b.t, rise)}


def clean():
    return i2c(temperature()), []


def spikes():
    """Another wire's edges reach SDA and SCL through the capacitance between them: spikes of about 100 ns."""
    b = temperature()
    lines = i2c(b)
    rng = np.random.default_rng(4)
    for k, t in enumerate(np.linspace(80e-6, b.t - 40e-6, 14) + rng.uniform(-9e-6, 9e-6, 14)):
        v = lines["SDA" if k % 2 else "SCL"]
        i = round(t * HZ)
        d = np.exp(-np.arange(12) / 1.6) * 3.0
        v[i:i + 12] += -d if v[i] > VDD / 2 else d
    return {k: np.clip(v, -0.3, 3.6) for k, v in lines.items()}, []


def weak_pullup():
    """47 kohm where 4.7 is right, against 70 pF of wire: 3.3 us to rise to 63 %."""
    return i2c(temperature(), 3.3e-6), []


def nak():
    b = temperature(nak_address=True)
    at = [round(t * HZ) for t in b.marks["ack"]]
    q = round(b.q * HZ)
    return i2c(b), [(t, t + 4 * q, "no ACK", "SDA") for t in at]


def stuck():
    """The microcontroller starts again (a watchdog, a debugger, the reset button) in the middle of a read, while the
    chip sends a 0: its pins let go of both wires, the chip keeps SDA low and waits for a clock that does not come.
    Then what a driver does about it: nine clocks and a stop, and the read done over."""
    b = I2C()
    b.start()
    b.byte(0x48 << 1)
    b.byte(0x00)
    b.again()
    b.byte(0x48 << 1 | 1)
    left = [0x19 >> k & 1 for k in range(7, -1, -1)]
    for k in left[:2]:
        b.bit(k)
    b._set(b.sda, left[2])
    b.t += b.q
    b._set(b.scl, 1)                                 # (the third bit, a 0: here the microcontroller starts again)
    b.t += 2 * b.q
    b.t += 250e-6                                    # (thousands of times longer in truth: until somebody acts)
    clocks = b.t
    for k in [*left[3:], 1, 1, 1, 1]:                # (the chip's bits, then nobody's ACK: it lets go)
        b._set(b.scl, 0)
        b.t += b.q
        b._set(b.sda, k)
        b.t += b.q
        b._set(b.scl, 1)
        b.t += 2 * b.q
    b._set(b.scl, 0)
    b.t += b.q
    end = b.t
    b.stop()
    after = temperature()
    for mine, more in ((b.scl, after.scl), (b.sda, after.sda)):
        mine += [(b.t + t, level) for t, level in more[1:]]
    b.t += after.t
    return i2c(b), [(round(clocks * HZ), round(end * HZ), "9 clocks", "SCL")]


def stretch():
    """A humidity sensor (0x40) asked to measure and to hold the clock till it has (an SHT21's 0xE5): it pulls SCL low
    after its address's ACK and lets go when the value is ready."""
    b = I2C()
    b.start()
    b.byte(0x40 << 1)
    b.byte(0xE5)
    b.again()
    b.byte(0x40 << 1 | 1)
    b.t += 600e-6                                    # (up to 29 ms in truth)
    b.byte(0x68)
    b.byte(0x3A)
    b.byte(0x7C, nak=True)
    b.stop()
    return i2c(b), []


TEXT = b"temp=25.5\r\nhumi=48.2\r\n"
SAID = ["temp=25.5", "humi=48.2"]


def uart_clean():
    return {"TX": driven(*uart(TEXT, gap=12))}, []


def sentences(*said):
    """A GPS module's sentences (NMEA 0183), each with its checksum."""
    return "".join(f"${x}*{functools.reduce(lambda a, c: a ^ ord(c), x, 0):02X}\r\n" for x in said).encode()


# a position in the sea off Tokyo; nobody's home
GPS_NONE = ["GNGGA,031530.00,,,,,0,00,99.99,,,,,,", "GPGSV,1,1,02,05,,,18,13,,,21", "GNRMC,031530.00,V,,,,,,,281226,,,N"]
GPS_FOUND = ["GNGGA,031630.00,3530.0000,N,13950.0000,E,1,08,1.01,3.2,M,36.7,M,,",
             "GPGSV,2,1,08,05,41,055,38,13,63,310,42,15,28,190,35,18,12,040,29",
             "GPGSV,2,2,08,20,35,275,37,24,71,120,44,28,18,320,31,30,09,230,27",
             "GNRMC,031630.00,A,3530.0000,N,13950.0000,E,0.02,,281226,,,A"]


def gps(said):
    hz = RATE["gps-no-fix"]
    steps, end = uart(sentences(*said), 9600)
    return {"GPS TX": driven(steps, end + 60e-3, hz=hz)}, []         # (then nothing until the next second)


def uart_baud():
    """The sender's clock 6 % slow (an RC oscillator not trimmed): 108.3 kBd where 115.2 is meant."""
    return {"TX": driven(*uart(TEXT, 115200 * 0.94, gap=12))}, []


def uart_inverted():
    """The idle level low, every bit upside down: RS-232's sense at logic levels."""
    return {"TX": driven(*uart(TEXT, idle=0, gap=12))}, []


def uart_parity():
    """A scale's or a meter's usual setting: 9600 baud, 7 data bits, even parity."""
    return {"TX": driven(*uart(TEXT, 9600, gap=12, even=True))}, []


def uart_low_voltage():
    """A 3.3 V part's output at an input of 5 V CMOS logic (high from 3.5 V on)."""
    return {"TX": driven(*uart(TEXT, gap=12))}, []


def uart_tx_tx():
    """Two outputs on one wire: the one that sends pulls low (25 ohm) against the other, at rest high (40 ohm)."""
    steps, end = uart(TEXT, gap=12)
    return {"TX": volts(steps, end, 25e-9, 25e-9, low=VDD * 25 / (25 + 40))}, []


def uart_slow_rise():
    """An open output (an opto-coupler, a level shifter) with 47 kohm to 3.3 V, against 80 pF: 3.8 us to rise to 63 %."""
    steps, end = uart(TEXT, gap=12)
    return {"TX": volts(steps, end, 47e3 * 80e-12)}, []


def uart_break():
    """The board starts again after its first line: nothing drives TX till its program sets the pin up, 1.2 ms later."""
    steps, t = uart(b"temp=25.5\r\n")
    t += 200e-6
    steps += [(t, 0), (t + 1200e-6, 1)]
    t += 1500e-6
    more, end = uart(b"boot v1.2\r\n")
    return {"TX": driven(steps + [(t + at, level) for at, level in more], t + end)}, []


def uart_boot():
    """An ESP8266 just reset: its ROM tells how it started at 74880 baud (115200 meant for a crystal of 40 MHz, on one
    of 26 MHz), then the program opens the port at 115200. (The wait between the two is made shorter.)"""
    hz = RATE["uart-boot"]
    rom, t = uart(b"\r\n ets Jan  8 2013,rst cause:4, boot mode:(3,6)\r\n\r\nwdt reset\r\n"
                  b"load 0x4010f000, len 3460, room 16 \r\n", 74880)
    t += 0.6e-3
    more, end = uart(b"\r\nstart\r\ntemp=25.5\r\nhumi=48.2\r\n")
    return {"TX": driven(rom + [(t + at, level) for at, level in more], t + end, hz=hz, slew=0.1e-6)}, []


def crc16(b):
    """Modbus RTU's check, its low byte first."""
    crc = 0xFFFF
    for x in b:
        crc ^= x
        for _ in range(8):
            crc = crc >> 1 ^ (0xA001 if crc & 1 else 0)
    return bytes([*b, crc & 255, crc >> 8])


def modbus_address():
    """A sensor (unit 1) that keeps ten holding registers, asked for two, for one it has not (the manual's 40010 taken
    for number 10), and for the one meant (9)."""
    steps, t = [], 0.5e-3
    for b, wait in (((1, 3, 0, 0, 0, 2), 6e-3), ((1, 3, 4, 0, 255, 1, 226), 12e-3), ((1, 3, 0, 10, 0, 1), 6e-3),
                    ((1, 0x83, 2), 12e-3), ((1, 3, 0, 9, 0, 1), 6e-3), ((1, 3, 2, 0, 1), 1e-3)):
        more, end = uart(crc16(bytes(b)), 9600)
        steps += [(t + at, level) for at, level in more]
        t += end + wait
    return {"RX": driven(steps, t)}, []


def rs485(early):
    """A master of Modbus on RS-485, three requests: its TX, its transceiver's DE (high: drive the bus), and the bus as
    a receiver on it gives it. `early`: DE falls as the last byte is handed to the UART's shift register, 20 us after
    its start bit has begun, and the device, its request cut short, says nothing."""
    hz, bit = RATE["rs485-early"], 1 / 9600
    ask, answer = crc16(bytes((1, 3, 0, 0, 0, 2))), crc16(bytes((1, 3, 4, 0, 255, 1, 226)))
    tx, de, bus, t = [(0, 1)], [(0, 0)], [(0, 1)], 2e-3
    for _ in range(3):
        steps, _ = uart(ask, 9600)
        start = t + 100e-6
        done = start + 10 * len(ask) * bit
        off = done - 10 * bit + 20e-6 if early else done + 20e-6
        de += [(t, 1), (off, 0)]
        sent = [(t + at, level) for at, level in steps[1:]]
        tx += sent
        bus += [x for x in sent if x[0] < off]
        if bus[-1][1] == 0:                 # (nobody drives the bus: its resistors hold it at 1)
            bus.append((off, 1))
        t = done + 6e-3
        if not early:
            steps, _ = uart(answer, 9600)
            bus += [(t + at, level) for at, level in steps[1:]]
        t += 20e-3
    return {k: driven(x, t, hz=hz, slew=1e-6) for k, x in (("TX", tx), ("DE", de), ("BUS", bus))}, []


CAN = [(0x120, b"\x19\x80"), (0x2A4, b"\x01\xf4\x02\x58")]        # a temperature and two speeds, say


def can_bits(ident, data, ack=True):
    """A frame's bits as they are on the bus: (bit, the field it is of), a bit stuffed after five alike."""
    bits = [(0, "start")] + [(ident >> k & 1, "ID") for k in range(10, -1, -1)] + [(0, "control")] * 3
    bits += [(len(data) >> k & 1, "length") for k in range(3, -1, -1)]
    bits += [(b >> k & 1, "data") for b in data for k in range(7, -1, -1)]
    crc = 0
    for b, _ in bits:
        crc = (crc << 1 & 0x7FFF) ^ (0x4599 if b ^ crc >> 14 else 0)
    bits += [(crc >> k & 1, "CRC") for k in range(14, -1, -1)]
    out, last, alike = [], None, 0
    for b, field in bits:
        out.append((b, field))
        last, alike = b, alike + 1 if b == last else 1
        if alike == 5:
            out.append((1 - b, "stuffed"))
            last, alike = 1 - b, 1
    return out + [(1, "CRC end"), (0 if ack else 1, "ACK")] + [(1, "end")] * 8


def can_clean():
    """Two messages of a bus at 500 kbit/s, twice each, as a transceiver's RX pin and the bus's two wires have them."""
    t, steps, marks = 60e-6, [(0, 1)], []
    for ident, data in CAN * 2:
        for b, field in can_bits(ident, data):
            if steps[-1][1] != b:
                steps.append((t, b))
            if field in ("stuffed", "ACK") and len(marks) < 6:
                marks.append((round(t * HZ), round((t + 2e-6) * HZ), field, "RX"))
            t += 2e-6
        t += 60e-6
    rx = driven(steps, t)
    return {"RX": rx}, marks


def can_error():
    """A frame that a spike breaks at one bit: every node sees six bits alike where a stuffed one belongs (or a CRC that
    does not hold) and says so with six low bits; the sender sends it again at once."""
    ident, data = CAN[1]
    good = [b for b, _ in can_bits(ident, data)]
    t, steps, marks = 60e-6, [(0, 1)], []

    def send(bits):
        nonlocal t
        for b in bits:
            if steps[-1][1] != b:
                steps.append((t, b))
            t += 2e-6
    send([b for b, _ in can_bits(*CAN[0])])
    t += 30e-6
    # the bit broken: the first of three highs in the data, between lows
    hit = next(k for k in range(24, len(good) - 24) if good[k - 5:k] == [0] * 5 and good[k])
    begun = t
    send(good[:hit] + [0])                           # (the stuffed 1 read as a 0: the sixth 0 in a row)
    marks.append((begun + hit * 2e-6, t, "broken bit"))
    flag = t
    send([0] * 6)
    marks.append((flag, t, "error flag"))
    send([1] * (8 + 3))                              # (the flag's end, and the gap between two frames)
    begun = t
    send(good)
    marks.append((begun, t, "sent again"))
    t += 60e-6
    return {"RX": driven(steps, t)}, [(round(t0 * HZ), round(t1 * HZ), label, "RX") for t0, t1, label in marks]


PAGE = b"WireSkein sample"
SENT = [b"\x9f\0\0\0", b"\x06", b"\x02\0\x01\0" + PAGE, b"\x03\0\x01\0" + bytes(16)]
BACK = [b"\xff\xef\x40\x18", b"\xff", b"\xff" * 20, b"\xff" * 4 + PAGE]


def flash(spi, answers=True, cs_each_byte=False):
    """The chip's identity (9F: EF 40 18), writing allowed (06), 16 bytes written to 0x000100 (02), then read (03)."""
    for out, back in zip(SENT, BACK):
        spi.cs(0)
        for k, (o, a) in enumerate(zip(out, back)):
            if cs_each_byte and k:
                spi.cs(1)
                spi.cs(0)
            spi.byte(o, a if answers else 0xFF)
        spi.cs(1)
    spi.t += 10e-6
    return {k: driven(v, spi.t, slew=15e-9) for k, v in spi.lines.items()}


def spi_clean():
    return flash(SPI()), []


def sampled(name):
    """A flash read at 4 MHz, recorded at the name's rate: the same waveform, looked at more or less often."""
    spi = SPI(khz=4000)
    flash(spi)
    return {k: driven(v, spi.t, slew=10e-9, hz=RATE[name]) for k, v in spi.lines.items()}, []


def spi_mode():
    """The master in mode 1 (its data changes at the rising edge), the chip in mode 0 (it reads there): each bit is
    read just before it is there, 9F comes in as 4F, a command the chip does not have."""
    return flash(SPI(mode=1), answers=False), []


def sd_crc(data):
    """The last byte of an SD card's command: its check in seven bits, and a 1."""
    c = 0
    for b in data:
        for k in range(7, -1, -1):
            c = (c << 1 ^ (0x09 if (c >> 6 ^ b >> k) & 1 else 0)) & 0x7F
    return c << 1 | 1


def sd_start(spi, commands):
    """A card woken with 80 clocks and asked, each command in a select of its own: (its number, what goes with it, the
    card's answer; none: nothing for eight bytes)."""
    for _ in range(10):
        spi.byte(0xFF)
    spi.t += 20e-6
    for number, arg, answer in commands:
        sent = bytes([0x40 | number]) + arg.to_bytes(4, "big")
        spi.cs(0)
        for b in (*sent, sd_crc(sent), 0xFF):
            spi.byte(b)
        for b in answer or b"\xff" * 8:
            spi.byte(0xFF, b)
        spi.cs(1)
        spi.t += 60e-6
    return {k: driven(v, spi.t) for k, v in spi.lines.items()}


def sd_card():
    """A card that is there: woken, asked its voltage, told to start until it is ready, its kind asked."""
    asked = [(0, 0, b"\x01"), (8, 0x1AA, b"\x01\x00\x00\x01\xaa")]
    for ready in (1, 0):
        asked += [(55, 0, b"\x01"), (41, 0x40000000, bytes([ready]))]
    return sd_start(SPI(khz=400), [*asked, (58, 0, b"\x00\xc0\xff\x80\x00")]), []


def sd_none():
    """No card, or one whose answer does not arrive: the first command again and again."""
    return sd_start(SPI(khz=400), [(0, 0, b"")] * 4), []


def spi_shared(lets_go):
    """An SD card's module and a sensor (a BME280) on one SPI, each with its own select. The module's buffer drives MISO
    also while the card is not asked (its enable tied to ground), high (40 ohm), against the sensor's lows (25 ohm):
    1.27 V. `lets_go`: a module that lets go of MISO."""
    spi, both = SPI(khz=400), []
    sd_start(spi, [(0, 0, b"\x01"), (8, 0x1AA, b"\x01\x00\x00\x01\xaa"), (55, 0, b"\x01"), (41, 0x40000000, b"\x00")])
    card, spi.lines["CS"] = spi.lines["CS"], [(0, 1)]
    # who are you (D0: 60, a BME280), is it at work (F3: 00), then its readings, twice (from F7 on)
    for out, back in ((b"\xd0", b"\x60"), (b"\xf3", b"\x00"), (b"\xf7", b"\x51\x2a\x40\x83\x9c\x10\x6f\x21"),
                      (b"\xf7", b"\x51\x2a\x60\x83\x9b\xf0\x6f\x1c")):
        start = spi.t
        spi.cs(0)
        for b in out:
            spi.byte(b)
        for b in back:
            spi.byte(0, b)
        spi.cs(1)
        both.append((start, spi.t))
        spi.t += 60e-6
    lines = {"CLK": spi.lines["CLK"], "MOSI": spi.lines["MOSI"], "CS_SD": card, "CS_BME": spi.lines["CS"]}
    out = {k: driven(v, spi.t) for k, v in lines.items()}
    free, fought = driven(spi.lines["MISO"], spi.t), volts(spi.lines["MISO"], spi.t, 25e-9, 25e-9, low=VDD * 25 / 65)
    for a, b in () if lets_go else both:
        free[round(a * HZ):round(b * HZ)] = fought[round(a * HZ):round(b * HZ)]
    return {"CLK": out["CLK"], "MOSI": out["MOSI"], "MISO": free, "CS_SD": out["CS_SD"], "CS_BME": out["CS_BME"]}, []


# a square of 4 by 4 red pixels on a display (an ILI9341, an ST7789): the columns, the rows, the pixels
DRAWN = [b"\x2a" + bytes([0, 16, 0, 19]), b"\x2b" + bytes([0, 32, 0, 35]), b"\x2c" + b"\xf8\x00" * 16]


def spi_display():
    """A display has a line of its own, DC: low while a command's byte is sent, high while what goes with it is."""
    spi = SPI(khz=2000)
    del spi.lines["MISO"]                            # (nothing is read back: the wire is left out, as on most modules)
    spi.lines["DC"] = [(0, 1)]
    for sent in DRAWN:
        spi._set("DC", 0)
        spi.cs(0)
        for k, b in enumerate(sent):
            spi.byte(b)
            if k == 0:
                spi._set("DC", 1)
                spi.t += spi.q
        spi.cs(1)
    spi.t += 10e-6
    return {k: driven(spi.lines[k], spi.t, slew=15e-9) for k in ("CS", "CLK", "DC", "MOSI")}, []


GLITCH = 60                          # after so many clocks of the read: in the fourth byte of the data


def spi_glitch():
    """A motor's wire beside CLK switches in the middle of a read: a pulse of 120 ns on CLK while it is low. The chip
    counts it and gives its next bit a clock too soon: from there on every bit read is the one after the bit meant."""
    spi = SPI()
    for out, back in zip(SENT, BACK):
        reading = out[0] == 3
        bits = "".join(f"{b:08b}" for b in back) + "1"
        spi.cs(0)
        for k in range(len(out)):
            at = 8 * k
            if reading and at > GLITCH:
                back = int(bits[at + 1:at + 9], 2)
            elif reading and at <= GLITCH < at + 8:
                n = GLITCH - at                      # (this byte: its first n bits as they are, the rest a bit on)
                back = int(bits[at:at + n] + bits[at + n + 1:at + 9], 2)
                hit = spi.t + (2 * n + 0.35) * spi.q
            else:
                back = int(bits[at:at + 8], 2)
            spi.byte(out[k], back)
        spi.cs(1)
    spi.t += 10e-6
    # (the bit it gives too soon comes after the pulse, not after the clock before it)
    m = spi.lines["MISO"]
    k = max(k for k, (at, _) in enumerate(m) if at < hit)
    m[k] = (hit + 130e-9, m[k][1])
    v = {k: driven(x, spi.t, slew=15e-9) for k, x in spi.lines.items()}
    n = np.arange(len(v["CLK"])) / HZ
    v["CLK"] = v["CLK"] + np.where((n >= hit) & (n < hit + 120e-9), 2.6, 0.0)
    return v, []


def spi_cs():
    """CS let go after every byte: each one starts a command anew."""
    return flash(SPI(), answers=False, cs_each_byte=True), []


# a 1 kHz tone at 48 kHz, two of its waves, 16-bit samples: loud on the left (0.8 of full scale), quiet on the right (0.2)
TONE = [tuple(round(32767 * a * np.sin(2 * np.pi * n / 48)) for a in (0.8, 0.2)) for n in range(96)]


def i2s(late=1):
    """TONE as a player sends it to a DAC: 64 bit clocks a frame, 32 for each channel, a sample's 16 bits first in its
    half and zeros after. `late`: the clocks from a change of WS to the sample's first bit (I2S: 1; left-justified: 0).
    WS is low for the left channel in I2S, high in the left-justified format."""
    bits = [b for pair in TONE for v in pair for b in [*((v & 0xFFFF) >> (15 - k) & 1 for k in range(16)), *[0] * 16]]
    half, t = 1 / 48000 / 64 / 2, 10e-6
    lines = {"BCLK": [(0, 0)], "WS": [(0, late)], "SD": [(0, 0)]}

    def put(line, level):
        if lines[line][-1][1] != level:
            lines[line].append((t, level))

    for n in range(len(bits) + 1):                   # (the data and WS change as the clock falls, are read as it rises)
        put("BCLK", 0)
        put("WS", (n // 32 + 1 - late) % 2)
        put("SD", bits[n - late] if 0 <= n - late < len(bits) else 0)
        t += half
        put("BCLK", 1)
        t += half
    put("BCLK", 0)
    first = round((10e-6 + (30 * 64 + late) * 2 * half) * HZ)       # (of the frame in the pictures: both samples below 0)
    return ({k: driven(v, t + 10e-6, slew=10e-9) for k, v in lines.items()},
            [(first, first + round(2 * half * HZ), "first bit", "SD")])


def i2s_clean():
    return i2s()


def i2s_format():
    """The player sends left-justified, the DAC listens for I2S: it takes each sample from its second bit on."""
    return i2s(late=0)


def seen(v, every, top=VDD):
    """What a logic analyzer that looks at `v` once in `every` ticks has of it: high or low as it was then, kept until it
    looks again."""
    return np.repeat(np.where(v[::every] > top / 2, top, 0.0), every)[:len(v)]


def speeds():
    """A clock of 4 MHz, and what is left of it at five sampling rates (200 MS/s and its parts)."""
    hz, half = RATE["sampling-speed"], 125e-9
    v = driven([(0, 0), *((0.537e-6 + half * k, 1 - k % 2) for k in range(32))], 5.4e-6, slew=8e-9, hz=hz)
    return {"SIGNAL 4MHz": v, **{f"{hz // n // 1_000_000} MS/s": seen(v, n) for n in (40, 20, 10, 5, 2)}}, []


def spike_speeds():
    """A slow signal (100 kHz) with three spikes of 30 ns on it, and what is left of them at four sampling rates."""
    hz = RATE["spike-speed"]
    v = driven([(0, 0), *((5e-6 * (k + 1), 1 - k % 2) for k in range(11))], 60e-6, slew=8e-9, hz=hz)
    for at, to in ((12.545e-6, 3.3), (28.090e-6, 0.0), (42.955e-6, 3.3)):
        a, b = round(at * hz), round((at + 30e-9) * hz)
        v[a:b] = to
    return {"SIGNAL + SPIKES": v, **{f"{hz // n // 1_000_000} MS/s": seen(v, n) for n in (200, 20, 4)}}, []


def shape_speeds():
    """One pulse over a long wire, ringing at 25 MHz, and its dots joined as an oscilloscope has them at three rates."""
    hz, end = RATE["shape-speed"], 1.2e-6
    v = rings([(0, 0), (0.203e-6, 1), (0.703e-6, 0)], end, hz, mhz=25, damping=0.09)
    at = np.arange(len(v))
    return {"500 MS/s": v, **{f"{hz // n // 1_000_000} MS/s": np.interp(at, at[::n], v[::n]) for n in (5, 10, 25)}}, []


def scope_or_logic():
    """One pulse train four times: good, rising slowly, its high too low, its low too high. High and low as a logic
    analyzer with a threshold of 1.5 V has them are the same (SHOWN)."""
    end = 170e-6
    return {"GOOD": driven(PULSES, end), "SLOW RISE": volts(PULSES, end, 2.2e-6, low=0.02),
            "HIGH ONLY 2.0V": driven(PULSES, end, top=2.0),
            "LOW ONLY 1.0V": 1.0 + driven(PULSES, end, top=VDD - 1.0)}, []


def threshold():
    """A signal of 1.8 V with a little noise on it, as inputs with two thresholds take it (SHOWN)."""
    v = driven(PULSES, 170e-6, top=1.8)
    rng = np.random.default_rng(3)
    noise = np.convolve(rng.normal(size=len(v)), np.ones(8) / 8, "same")
    return {"1.8V SIGNAL": v + noise * 0.13 / noise.std()}, []


def loose_wires():
    """The same slow line measured twice beside a clock: over short wires with a ground of their own, and over long ones
    side by side, where each edge of the clock is coupled into it and rings."""
    hz, end = RATE["loose-wires"], 24e-6
    clock = [(0, 0), *((2e-6 + 1e-6 * k, 1 - k % 2) for k in range(20))]
    line = [(0, 1), (6.5e-6, 0), (16.5e-6, 1)]
    t = np.arange(round(end * hz)) / hz
    picked = np.zeros(len(t))
    for at, level in clock[1:]:
        x = np.maximum(t - at, 0)
        picked += (t >= at) * (1 if level else -1) * 2.6 * np.exp(-x / 45e-9) * np.cos(2 * np.pi * 9e6 * x)
    good = driven(line, end, slew=20e-9, hz=hz)
    return {"CLOCK": driven(clock, end, hz=hz), "SHORT WIRES": good + 0.05 * picked,
            "LONG WIRES": np.clip(good + picked, -0.7, 4.0)}, []


def grounds():
    """One slow line measured with the analyzer's ground beside it, at the far end of the board, and not connected. Far:
    each edge's current comes back through a long loop, and the ground itself rings. None: what the analyzer calls 0 V
    is what its inputs' leakage makes of the lines."""
    hz, end = RATE["connecting"], 24e-6
    clock = [(0, 0), *((2e-6 + 1e-6 * k, 1 - k % 2) for k in range(20))]
    line = [(0, 1), (6.5e-6, 0), (16.5e-6, 1)]
    t = np.arange(round(end * hz)) / hz
    bounce = np.zeros(len(t))
    for at, level in clock[1:] + line[1:]:
        x = np.maximum(t - at, 0)
        bounce += (t >= at) * (1 if level else -1) * 3.6 * np.exp(-x / 60e-9) * np.sin(2 * np.pi * 8e6 * x)
    c, good = driven(clock, end, slew=8e-9, hz=hz), driven(line, end, slew=8e-9, hz=hz)
    lost = 0.45 * c + 0.45 * good - 0.7                       # (where the analyzer's ground goes, from the board's)
    return {"CLOCK": c, "GND NEAR": good + 0.04 * bounce, "GND FAR": np.clip(good - bounce, -0.7, 4.0),
            "NO GND": np.clip(good - lost, -0.7, 4.0)}, []


def dividers():
    """A signal of 5 V taken down to 3.3 V by two pairs of resistors, against the 30 pF of a wire and an input."""
    hz, half = RATE["divider"], 125e-9
    steps = [(0, 0), *((0.6e-6 + half * k, 1 - k % 2) for k in range(8)), *((2.6e-6 + half * k, 1 - k % 2) for k in range(8)),
             (4.6e-6, 1), (6e-6, 0)]
    c = 30e-12
    return {"5V SIGNAL": driven(steps, 7.5e-6, 5.0, 3e-9, hz),
            "1k + 2k": driven(steps, 7.5e-6, 5 * 2 / 3, 1e3 * 2 / 3 * c, hz),
            "10k + 20k": driven(steps, 7.5e-6, 5 * 2 / 3, 10e3 * 2 / 3 * c, hz)}, []


def probe_loads():
    """An I2C clock of 400 kHz with a pull-up of 4.7 kOhm, on its own (50 pF), with a x10 probe's 12 pF on it and with a
    x1 probe's 100 pF."""
    hz, end = RATE["probe-load"], 24e-6
    steps = [(0, 1), *((2e-6 + 2.5e-6 * (k // 2) + (1.3e-6 if k % 2 else 0), k % 2) for k in range(16))]
    return {n: volts(steps, end, 4.7e3 * (50e-12 + c), HZ=hz)
            for n, c in (("NO PROBE", 0), ("x10 PROBE", 12e-12), ("x1 PROBE", 100e-12))}, []


def rare(cut=False):
    """A sensor board's line of text a second for 24 s, 4800 baud. A motor beside it starts four times, and its spikes
    get into the wire; only once does that fall into the text. The receiver raises FAIL when a line makes no sense.
    `cut`: what a trigger on FAIL keeps, 1.1 s before it (the line before, a good one) and 0.1 s after."""
    hz, rng, end = RATE["rare-fault"], np.random.default_rng(12), 24.0
    v, hit = np.full(round(end * hz), VDD), 14.504
    for k in range(24):
        steps, long = uart(b"temp=25.%d\r\n" % (3 + k % 4), 4800)
        a = round((k + 0.5) * hz)
        one = driven(steps, long, slew=1e-6, hz=hz)
        v[a:a + len(one)] = one
    motor, failed = np.zeros(len(v)), np.zeros(len(v))
    for at in (3.2, 8.75, hit, 19.9):
        motor[round(at * hz):round((at + 1.6) * hz)] = VDD
        t = at
        while t < at + 9e-3:
            a = round(t * hz)
            b = a + rng.integers(1, 5)
            v[a:b] = VDD - v[a:b] + rng.normal(0, 0.2)
            t += rng.uniform(0.15e-3, 0.8e-3)
    bad = round((14.5 + 28e-3) * hz)
    failed[bad:bad + round(0.3 * hz)] = VDD
    lines = {"TXD": np.clip(v, -0.3, 3.6), "MOTOR": motor, "FAIL": failed}
    if not cut:
        return lines, []
    a, b = bad - round(1.1 * hz), bad + round(0.1 * hz)
    return {k: x[a:b] for k, x in lines.items()}, [(bad - a, None, "trigger", "FAIL")]


def spi_ringing():
    """The clock over a long wire with no resistor: each edge crosses the input's threshold again on its way back."""
    spi = SPI()
    for out in (b"\x9f\0\0\0", b"\x06", b"\x03\0\x01\0" + bytes(4)):
        spi.cs(0)
        for b in out:
            spi.byte(b)
        spi.cs(1)
    hz, end = RATE["spi-ringing"], spi.t + 3e-6
    calm = {"CS": 0.7, "MOSI": 0.45, "MISO": 0.7}
    return {k: rings(v, end, hz, damping=calm.get(k, 0.09)) for k, v in spi.lines.items()}, []


class Quad:
    """A master (mode 0) and a flash chip on four data lines, each part of a command on its own number of them: IO2
    and IO3 are the chip's write protect and hold on one line, kept high by pull-ups."""

    def __init__(self, khz=1000):
        self.q, self.t = 1 / (khz * 1000) / 2, 10e-6
        self.lines = {"CS": [(0, 1)], "CLK": [(0, 0)], "IO0": [(0, 0)], "IO1": [(0, 1)], "IO2": [(0, 1)], "IO3": [(0, 1)]}

    def _set(self, line, level):
        if self.lines[line][-1][1] != level:
            self.lines[line].append((self.t, level))

    def _clock(self, levels):
        for line, v in levels.items():
            self._set(line, v)
        self.t += self.q
        self._set("CLK", 1)
        self.t += self.q
        self._set("CLK", 0)

    def one(self, data, line="IO0"):
        for b in data:
            for k in range(7, -1, -1):
                self._clock({line: b >> k & 1})

    def four(self, data):
        for b in data:
            for n in (b >> 4, b & 15):
                self._clock({f"IO{k}": n >> k & 1 for k in range(4)})

    def wait(self, clocks):
        for _ in range(clocks):
            self._clock({})

    def select(self, *parts):
        self._set("CS", 0)
        self.t += 2 * self.q
        for part, *a in parts:
            part(*a)
        self.t += 2 * self.q
        self._set("CS", 1)
        self.t += 50e-9
        for k in range(1, 4):
            self._set(f"IO{k}", 1)                   # (let go, kept high by the pull-ups)
        self.t += 8 * self.q


IN_FLASH = b"Hello from a flash on 4 lines.\r\n"


def spi_quad():
    """What an MCU does as it starts: the chip's identity on one line, then its program over four."""
    b = Quad()
    b.select((b.one, b"\x9f"), (b.one, b"\xef\x40\x18", "IO1"))
    for k in (0, 16):
        b.select((b.one, b"\xeb"), (b.four, (0x1000 + k).to_bytes(3, "big")), (b.four, b"\xff"), (b.wait, 4),
                 (b.four, IN_FLASH[k:k + 16]))
    end = b.t + 10e-6
    return {k: driven(v, end) for k, v in b.lines.items()}, []


def leds(data, times=1, gap=300e-6, pause=None):
    """An LED strip's line (WS2812B): each bit a pulse, a short one (0.4 us) a 0 and a long one (0.8 us) a 1, 1.25 us a
    bit; `gap` of low between the sendings, that the LEDs take what they hold. `pause`: (sending, bit, how long) the sender
    stops before a bit."""
    t, steps = 60e-6, [(0, 0)]
    for n in range(times):
        for i, bit in enumerate(b >> k & 1 for b in data for k in range(7, -1, -1)):
            if pause and pause[:2] == (n, i):
                t += pause[2]
            steps += [(t, 1), (t + (0.8e-6 if bit else 0.4e-6), 0)]
            t += 1.25e-6
        t += gap
    return steps, t


SAME = bytes([0x50, 0xF0, 0x10])     # green, red, blue: an orange
COLOURS = [("red", (0xFF, 0, 0)), ("green", (0, 0xFF, 0)), ("blue", (0, 0, 0xFF)), ("white", (0x40, 0x40, 0x40))]


def led_order():
    """Red, green, blue and a dim white sent to four LEDs as red, green, blue: the LEDs take the first byte for green."""
    data = bytes(b for _, colour in COLOURS for b in colour)
    steps, end = leds(data, 2)
    marks = [(round((60e-6 + i * 30e-6) * HZ), round((60e-6 + (i + 1) * 30e-6) * HZ), label, "DATA")
             for i, label in enumerate(f"meant {name}" for name, _ in COLOURS)]
    return {"DATA": driven(steps, end)}, marks


IN_ORDER = bytes([0, 0xFF, 0, 0xFF, 0, 0, 0, 0, 0xFF, 0x40, 0x40, 0x40])     # red, green, blue, a dim white, green first


def led_pause():
    """Four LEDs sent the same colours three times; the second time an interrupt takes 80 us after two of them."""
    steps, end = leds(IN_ORDER, 3, pause=(1, 48, 80e-6))
    return {"DATA": driven(steps, end)}, []


def led_level():
    """Five LEDs sent the same colour by a 3.3 V output: the first LED, on 5 V, takes a line above 3.2 V as high (its
    data sheet asks for 3.5 V), and the strip's own switching moves the line about it. What it makes of each bit it
    passes on as a 5 V pulse of its own."""
    steps, end = leds(SAME * 5, 1)
    v = driven(steps, end)
    t = np.arange(len(v)) / HZ
    noise = 0.08 * np.sin(2 * np.pi * 37e3 * t + 0.6) + 0.06 * np.sin(2 * np.pi * 173e3 * t)
    v = v + noise * (v / VDD)                        # (its ground is the output's too while the line is low)
    out = [(0, 0)]
    for i, (at, _) in enumerate(steps[1::2]):
        bit = v[round((at + 0.6e-6) * HZ)] > 3.2     # the level a little after the edge says which bit it is
        if i >= 24:                                  # (its own three bytes it keeps)
            out += [(at + 0.3e-6, 1), (at + (1.1e-6 if bit else 0.65e-6), 0)]
    return {"DIN": v, "DOUT": driven(out, end, top=5.0)}, []


# 12:34 (the colon is the eighth segment of the second digit), as bright as it gets
CLOCK = [b"\x40", b"\xc0\x06\xdb\x4f\x66", b"\x8f"]


def turned(b):
    return int(f"{b:08b}"[::-1], 2)


def tm1637():
    """A TM1637 clock display: a start, bytes each acknowledged, a stop, as I2C has them; no address, and each byte its
    lowest bit first."""
    b = I2C(khz=50)
    for command in CLOCK:
        b.start()
        for x in command:
            b.byte(turned(x))
        b.stop()
    v = i2c(b)
    return {"CLK": v["SCL"], "DIO": v["SDA"]}, []


WEIGHED = [84213, 84377, 84290]         # what an HX711 measures, three times (some 250 g on a kitchen scale's cell)


def hx711_jumps():
    """An HX711 read 80 times a second; in the second reading an interrupt comes while the clock is high, and holds it
    there for 75 us: past 60 us the chip turns itself off and lets its line go high, the clocks left over bring ones,
    and it takes 50 ms to have a reading again."""
    clk, dat, t, us = [(0, 0)], [(0, 1)], 1e-3, 1e-6
    for n, value in enumerate(WEIGHED):
        dat.append((t, 0))
        x = t + 40 * us
        for k in range(25):
            held = (n, k) == (1, 5)
            off = n == 1 and k > 5
            clk += [(x, 1), (x + (75 if held else 1) * us, 0)]
            dat.append((x + 0.1 * us, 1 if off or k == 24 else value >> (23 - k) & 1))
            if held:
                dat.append((x + 60 * us, 1))
            x += (76 if held else 2) * us
        t += 50e-3 if n == 1 else 12.5e-3
    end = x + 1e-3
    return {"SCK": driven(clk, end, hz=RATE["hx711-jumps"]), "DT": driven(dat, end, hz=RATE["hx711-jumps"])}, []


LCD = [(0, 0x28), (0, 0x0C), (0, 0x01), (0, 0x06), (0, 0x80), *((1, x) for x in b"25.5\xdfC"), (0, 0xC0),
       *((1, x) for x in b"48 %")]


def i2c_lcd():
    """A character display with a port expander on its back, set up and written two rows, as the usual libraries do: for
    each half of a byte three writes, the half put out, then E high, then E low."""
    b = I2C(khz=400)

    def write(port):
        b.start()
        for x in (0x27 << 1, port):
            b.byte(x)
        b.stop()

    def half(v, rs):
        port = v << 4 | 8 | rs
        for x in (port, port | 4, port):
            write(x)
    for v in (3, 3, 3, 2):
        half(v, 0)
        b.t += 100e-6
    for rs, x in LCD:
        half(x >> 4, rs)
        half(x & 15, rs)
        b.t += 1.6e-3 if (rs, x) == (0, 1) else 0          # (the display takes so long to clear itself)
    return i2c(b, rise=0.2e-6), []


# five columns of dots a character, the lowest bit at the top, and an empty one between
DOTS = {"2": "4261514946", "1": "00427f4000", ".": "0060600000", "4": "1814127f10"}
OLED = bytes.fromhex("aed580a83fd300408d142000a1c8da1281cfd9f1db40a4a6af")


def crc8(b):
    c = 0xFF
    for x in b:
        c ^= x
        for _ in range(8):
            c = (c << 1 ^ (0x31 if c & 0x80 else 0)) & 0xFF
    return c


def i2c_parts():
    """A clock's time read, a temperature measured and written on a small OLED display: three parts on one bus."""
    b = I2C(khz=400)

    def write(addr, *data):
        b.start()
        for x in (addr << 1, *data):
            b.byte(x)

    def read(addr, data):
        b.byte(addr << 1 | 1)
        for k, x in enumerate(data):
            b.byte(x, nak=k == len(data) - 1)
        b.stop()
    write(0x3C, 0x00, *OLED)
    b.stop()
    write(0x68, 0x00)
    b.again()
    read(0x68, bytes([0x05, 0x31, 0x15, 0x01, 0x27, 0x12, 0x26]))
    write(0x44, 0xFD)
    b.stop()
    b.t += 8.4e-3                                             # (the sensor measures)
    b.start()
    read(0x44, b"".join(bytes([x >> 8, x & 255, crc8([x >> 8, x & 255])]) for x in (0x6123, 0x6D4A)))
    write(0x3C, 0x00, 0x21, 40, 63, 0x22, 3, 3)
    b.stop()
    write(0x3C, 0x40, *b"".join(bytes.fromhex(DOTS[c]) + b"\0" for c in "21.4"))
    b.stop()
    return i2c(b, rise=0.2e-6), []


def i2c_switch():
    """Two temperature sensors with the same address (0x44), each on a channel of its own of an I2C switch (0x70)."""
    b = I2C(khz=400)
    for channel, answer in ((0, (0x6123, 0x6D4A)), (1, (0x6A80, 0x5C28))):
        b.start()
        for x in (0x70 << 1, 1 << channel):
            b.byte(x)
        b.stop()
        b.start()
        for x in (0x44 << 1, 0xFD):
            b.byte(x)
        b.stop()
        b.t += 8.4e-3                                         # (the sensor measures)
        b.start()
        b.byte(0x44 << 1 | 1)
        data = b"".join(bytes([x >> 8, x & 255, crc8([x >> 8, x & 255])]) for x in answer)
        for k, x in enumerate(data):
            b.byte(x, nak=k == len(data) - 1)
        b.stop()
        b.t += 0.3e-3
    return i2c(b, rise=0.2e-6), []


THERE = (0x3C, 0x57, 0x68)            # a display, and a clock's module: its memory and the clock itself


def i2c_scan():
    """A scanner calls every address once, 0x08 to 0x77, to see who answers."""
    b = I2C()
    b.t = 200e-6
    for a in range(0x08, 0x78):
        b.start()
        b.byte(a << 1, nak=a not in THERE)
        b.stop()
        b.t -= 40e-6
    b.t += 200e-6
    return i2c(b), []


def i2c_same(both):
    """Two temperature sensors (SHT40) with one address, 0x44, on one bus: both take the command and both answer, and
    SDA is low where either pulls it low. `both`: else the first alone."""
    b = I2C(khz=400)
    for answers in (((0x6123, 0x6D4A), (0x6A80, 0x5C28)), ((0x612B, 0x6D31), (0x6A8C, 0x5C0E))):
        b.start()
        for x in (0x44 << 1, 0xFD):
            b.byte(x)
        b.stop()
        b.t += 8.4e-3                                         # (they measure)
        b.start()
        b.byte(0x44 << 1 | 1)
        said = [b"".join(bytes([x >> 8, x & 255, crc8([x >> 8, x & 255])]) for x in a) for a in answers]
        data = [x & y for x, y in zip(*said)] if both else said[0]
        for k, x in enumerate(data):
            b.byte(x, nak=k == len(data) - 1)
        b.stop()
        b.t += 0.3e-3
    return i2c(b, rise=0.2e-6), []


def button_bounce():
    """A push button to ground with a pull-up of 10 kOhm: its contact bounces as it closes and as it opens."""
    rng, steps, t = np.random.default_rng(5), [(0, 1)], 20e-3
    for held in (95e-3, 120e-3, 80e-3):
        for level, longest in ((0, 3.2e-3), (1, 1.6e-3)):
            end = t + longest * rng.uniform(0.6, 1.0)
            steps.append((t, level))
            while t < end:                                    # (each time it comes apart for less long)
                apart = max(15e-6, (end - t) * rng.uniform(0.05, 0.3))
                steps += [(t + apart, 1 - level), (t + apart * rng.uniform(1.2, 1.9), level)]
                t = steps[-1][0] + rng.uniform(40e-6, 300e-6)
            t += held if level == 0 else 60e-3
    return {"BUTTON": volts(steps, t, 1e-6, HZ=RATE["button-bounce"])}, []


def eeprom(name, does):
    """A 24C32 (0x57, 32 bytes a page) written and read back at 100 kHz: while it writes, 3.6 ms after the stop, it
    does not answer its address. `does(write, read, wait, asked)`: `write(place, data)`, `read(place, bytes)` (None: it
    does not answer), `wait(seconds)` and `asked(seconds)`; a write waits for nothing itself."""
    b, at = I2C(), 0x57

    def called(byte, ack=True):
        b.start()
        b.byte(byte, nak=not ack)

    def write(place, data):
        called(at << 1)
        for x in (place >> 8, place & 0xFF, *data):
            b.byte(x)
        b.stop()

    def read(place, data):
        if data is None:                             # (the place, then the bytes: refused both times)
            for x in (at << 1, at << 1 | 1):
                called(x, ack=False)
                b.stop()
            return
        write(place, b"")
        called(at << 1 | 1)
        for k, x in enumerate(data):
            b.byte(x, nak=k == len(data) - 1)
        b.stop()

    def asked(until):
        """Asked every half millisecond whether it is done, for `until` seconds; it is the last time."""
        end = b.t + until
        while b.t < end:
            b.t += 0.4e-3
            called(at << 1, ack=b.t >= end)
            b.stop()

    def wait(s):
        b.t += s

    does(write, read, wait, asked)
    b.t += 0.3e-3
    hz = RATE[name]
    return {k: volts(x, b.t, 0.33e-6, HZ=hz) for k, x in (("SCL", b.scl), ("SDA", b.sda))}, []


KEPT, SETTINGS = b"level=42", b"ssid=home;pass=secret;"


def eeprom_busy(write, read, wait, asked):
    write(0x0010, KEPT)
    wait(0.1e-3)
    read(0x0010, None)
    wait(8e-3)
    read(0x0010, KEPT)


def eeprom_waited(write, read, wait, asked):
    write(0x0010, KEPT)
    asked(3.6e-3)
    read(0x0010, KEPT)


def eeprom_page(write, read, wait, asked):
    """The writing goes on to the end of the page, then from the page's start; the next page was never written."""
    write(0x0018, SETTINGS)
    wait(5e-3)
    read(0x0018, SETTINGS[:8] + b"\xff" * 14)


def eeprom_paged(write, read, wait, asked):
    write(0x0018, SETTINGS[:8])
    wait(5e-3)
    write(0x0020, SETTINGS[8:])
    wait(5e-3)
    read(0x0018, SETTINGS)


PLACE, SETTING = 0x0020, b"ssid=home;ch=06;"


def eeprom_wp(name, back):
    """A setting written and read back at once, with the memory's WP pin beside it. High: it answers every byte and
    writes nothing, so it is not busy either. Low: it is asked until it is done."""
    def does(write, read, wait, asked):
        write(PLACE, SETTING)
        if back == SETTING:
            asked(3.7e-3)
        wait(0.2e-3 if back == SETTING else 1.5e-3)
        read(PLACE, back)
    lines, marks = eeprom(name, does)
    return lines | {"WP": np.full(len(lines["SCL"]), 0.0 if back == SETTING else VDD)}, marks


ADS = ((0xC3, 0x672C), (0xD3, 0x19A3))       # AIN0 and AIN1 of a range of 4.096 V: 3.3015 V and 0.8204 V


def ads1115(waits):
    """An ADS1115 (0x48, 128 measurements a second) asked for AIN0 and AIN1 in turn, 10 ms between. `waits`: until it
    says it is ready; else 1 ms, and what is read is the measurement before."""
    b, was = I2C(khz=400), ADS[1][1]

    def write(*data):
        b.start()
        for x in (0x48 << 1, *data):
            b.byte(x)
        b.stop()

    def read(v):
        b.start()
        b.byte(0x48 << 1 | 1)
        b.byte(v >> 8)
        b.byte(v & 255, nak=True)
        b.stop()

    for conf, now in ADS * 2:
        write(1, conf, 0x83)
        done = b.t + 1 / 128
        if waits:
            write(1)
            while b.t < done:
                b.t += 2e-3
                read(((conf & 0x7F) | (0x80 if b.t >= done else 0)) << 8 | 0x83)
        else:
            b.t += 1e-3
        write(0)
        read(now if b.t >= done else was)
        was = now
        b.t = max(b.t, done) + 10e-3
    return {k: volts(x, b.t, 0.2e-6, HZ=RATE["ads-early"]) for k, x in (("SCL", b.scl), ("SDA", b.sda))}, []


def rtc(lost):
    """A DS3231 asked by RTClib whether it had stopped (its status, 0x0F) and what time it is; `lost`: after its battery
    ran out and the power came back; else: set, the mark cleared, and asked again."""
    b, now = I2C(), bytes([0x05, 0x31, 0x15, 0x01, 0x28, 0x12, 0x26])

    def write(*data):
        b.start()
        for x in (0x68 << 1, *data):
            b.byte(x)
        b.stop()

    def read(register, data):
        write(register)
        b.start()
        b.byte(0x68 << 1 | 1)
        for k, x in enumerate(data):
            b.byte(x, nak=k == len(data) - 1)
        b.stop()

    if not lost:
        write(0x00, *now)
        read(0x0F, [0x88])
        write(0x0F, 0x08)
    read(0x0F, [0x88 if lost else 0x08])
    b.t += 1e-3 if lost else 0
    read(0x00, [0x05, 0, 0, 1, 1, 1, 0] if lost else now)
    b.t += 0.1e-3
    return {k: volts(x, b.t, 0.33e-6, HZ=RATE["rtc-lost"]) for k, x in (("SCL", b.scl), ("SDA", b.sda))}, []


def motion(woken):
    """An MPU-6050 asked who it is, then for its 14 bytes of measurements, twice; `woken`: its SLEEP bit cleared
    before. Lying flat: 1 g on Z, 25.3 C, the gyroscope's small offsets."""
    b = I2C(400)

    def write(*data):
        b.start()
        for x in (0x68 << 1, *data):
            b.byte(x)
        b.stop()

    def read(register, data):
        write(register)
        b.start()
        b.byte(0x68 << 1 | 1)
        for k, x in enumerate(data):
            b.byte(x, nak=k == len(data) - 1)
        b.stop()

    read(0x75, [0x68])
    if woken:
        write(0x6B, 0x00)
        b.t += 1e-3
    for said in FLAT if woken else [bytes(14)] * 2:
        read(0x3B, said)
        b.t += 0.6e-3
    return {k: volts(x, b.t, 0.15e-6, HZ=RATE["mpu-asleep"]) for k, x in (("SCL", b.scl), ("SDA", b.sda))}, []


def bme280(started):
    """A BME280 asked who it is, then for its 8 bytes of measurements, twice; `started`: told to measure before (the
    humidity first, then the pressure and the temperature, over and over). Else its registers hold what they start with."""
    b = I2C()

    def write(*data):
        b.start()
        for x in (0x76 << 1, *data):
            b.byte(x)
        b.stop()

    def read(register, data):
        write(register)
        b.start()
        b.byte(0x76 << 1 | 1)
        for k, x in enumerate(data):
            b.byte(x, nak=k == len(data) - 1)
        b.stop()

    read(0xD0, [0x60])
    if started:
        write(0xF2, 0x01)
        write(0xF4, 0x27)
        b.t += 10e-3
    for said in ROOM if started else [NOT_YET] * 2:
        read(0xF7, said)
        b.t += 1.5e-3
    return {k: volts(x, b.t, 0.33e-6, HZ=RATE["bme-same"]) for k, x in (("SCL", b.scl), ("SDA", b.sda))}, []


NOT_YET = bytes([0x80, 0, 0, 0x80, 0, 0, 0x80, 0])
ROOM = [bytes.fromhex(x) for x in ("655ac07eed006d60", "655a807eee006d72")]


def max7219(on):
    """A MAX7219's 8 x 8 LEDs driven as LedControl does (its begin leaves the chip shut down), the brightness and a heart
    sent to it; `on`: woken before the heart. Then nothing for a while."""
    spi = SPI(khz=100)
    del spi.lines["MISO"]
    sent = [(0x0F, 0), (0x0B, 7), (0x09, 0), *((d, 0) for d in range(1, 9)), (0x0C, 0)]
    for register, value in [*sent, *([(0x0C, 1)] if on else []), (0x0A, 8), *enumerate(HEART, 1)]:
        spi.cs(0)
        spi.byte(register)
        spi.byte(value)
        spi.cs(1)
        spi.t += 60e-6
    names = {"CS": "CS", "CLK": "CLK", "MOSI": "DIN"}
    hz = RATE["max7219-dark"]
    return {names[k]: driven(v, spi.t + 0.25, slew=0.2e-6, hz=hz) for k, v in spi.lines.items()}, []


HEART = [0x66, 0xFF, 0xFF, 0xFF, 0x7E, 0x3C, 0x18, 0x00]


def at_commands(ends):
    """Three commands to a Bluetooth module (an HC-05 in its AT mode, 38400 baud) typed 0.8 s apart, with `ends` after
    each; it answers those that end with CR LF."""
    lines = {"TX": [(0, 1)], "RX": [(0, 1)]}

    def send(line, at, text):
        steps, end = uart(text.encode(), 38400)
        lines[line] += [(at + t, v) for t, v in steps[1:]]
        return at + end

    for k, (asked, said) in enumerate(TYPED):
        t = send("TX", 0.05 + 0.8 * k, asked + ends)
        if ends:
            send("RX", t + 4e-3, said)
    return {k: driven(v, 2.45, slew=1e-6, hz=RATE["at-no-answer"]) for k, v in lines.items()}, []


TYPED = [("AT", "OK\r\n"), ("AT+VERSION?", "+VERSION:2.0-20100601\r\nOK\r\n"), ("AT+NAME?", "+NAME:HC-05\r\nOK\r\n")]


FLAT = [np.array(x, ">i2").tobytes() for x in ([212, -148, 16510, -3816, -38, 21, -9], [196, -160, 16486, -3816, -41, 17, -12])]


def button_floating(pulled):
    """A push button to ground, pressed once for 100 ms. With no pull-up nobody holds the pin while it is not pressed:
    the mains' field moves it; `pulled`: with the pin's own pull-up of 45 kOhm, which leaves a little of it."""
    hz, end, press, let_go = RATE["button-floating"], 380e-3, 150e-3, 250e-3
    t = np.arange(round(end * hz)) / hz
    hum = 1.25 * np.sin(2 * np.pi * 50 * t + 0.4) + 0.4 * np.sin(2 * np.pi * 150 * t + 1)
    rng = np.random.default_rng(9)
    if pulled:
        v = volts([(0, 1), (press, 0), (let_go, 1)], end, 2e-6, HZ=hz) + np.where((t < press) | (t > let_go), 0.02 * hum, 0)
    else:
        # (charged again in some milliseconds after it opens)
        loose = np.where(t < press, 1, 1 - np.exp(-np.maximum(t - let_go, 0) / 6e-3))
        v = np.where((t >= press) & (t < let_go), 0.0, np.clip((1.6 + hum) * loose, -0.3, VDD + 0.3))
    return {"BUTTON": v + 0.015 * rng.normal(size=len(v))}, []


def stepper(still):
    """A stepper driver's STEP and DIR: ten steps on, ten back, ten on, a step every 0.5 ms; DIR changes `still`
    seconds before the first step of the next ten."""
    hz, step, way, t = RATE["stepper-dir"], [(0, 0)], [(0, 0)], 0.4e-3
    for k in range(3):
        way.append((t, 1 - k % 2))
        t += still
        for _ in range(10):
            step += [(t, 1), (t + 5e-6, 0)]
            t += 505e-6
    return {"STEP": driven(step, t, hz=hz), "DIR": driven(way, t, hz=hz)}, []


FAR = (24.0, 31.5, None, 47.2)       # what the distance sensor measures, in cm (None: no sound comes back)


def distance():
    """An HC-SR04 asked four times; the third time no sound comes back, and its echo stays high for 38 ms."""
    trigger, echo, t, hz = [(0, 0)], [(0, 0)], 5e-3, RATE["distance"]
    for cm in FAR:
        trigger += [(t, 1), (t + 10e-6, 0)]
        up = t + 10e-6 + 450e-6                               # (it sends its eight waves of 40 kHz first)
        echo += [(up, 1), (up + (38e-3 if cm is None else cm * 2 / 34300), 0)]
        t += 60e-3
    return {"TRIG": driven(trigger, t, slew=0.3e-6, hz=hz), "ECHO": driven(echo, t, top=5.0, slew=0.3e-6, hz=hz)}, []


CLICKS = [1] * 6 + [-1] * 2          # how the knob is turned: six clicks one way, two back


def rotary_encoder():
    """A knob's two contacts to ground with pull-ups of 10 kOhm: four steps a click, each contact bouncing."""
    rng, t, at, hz = np.random.default_rng(3), 20e-3, 0, RATE["rotary-encoder"]
    lines, turn = [[(0, 1)], [(0, 1)]], [(1, 1), (0, 1), (0, 0), (1, 0)]
    for way in CLICKS:
        for _ in range(4):
            at += way
            k = next(k for k in (0, 1) if lines[k][-1][1] != turn[at % 4][k])
            level, end = turn[at % 4][k], t + 0.7e-3 * rng.uniform(0.2, 1.0)
            lines[k].append((t, level))
            now = t
            while now < end and rng.random() < 0.8:
                apart = rng.uniform(20e-6, 90e-6)
                lines[k] += [(now + apart, 1 - level), (now + apart * 1.7, level)]
                now = lines[k][-1][0] + rng.uniform(30e-6, 200e-6)
            t += rng.uniform(3.5e-3, 6e-3)
        t += 25e-3
    return {n: volts(x, t, 1e-6, HZ=hz) for n, x in zip(("CLK", "DT"), lines)}, []


def half_bridge():
    """The two gates' signals of a half bridge at 20 kHz, 1 us between them; three times the low one comes on early."""
    period, high, low, t = 50e-6, [(0, 0)], [(0, 1)], 30e-6
    for k in range(40):
        on = period * (0.45 + 0.25 * np.sin(k / 6))
        early = 1.6e-6 if k in (17, 18, 31) else 0             # (it was told its new time a period too soon)
        low.append((t - 1e-6, 0))
        high += [(t, 1), (t + on, 0)]
        low.append((t + on + 1e-6 - early, 1))
        t += period
    return {"HIGH": driven(high, t), "LOW": driven(low, t)}, []


def dht_no_answer():
    """A DHT22 asked three times by an Arduino, and not one answer: the line only goes back up through its pull-up."""
    steps, t = [(0, 1)], 0.2
    for _ in range(3):
        steps += [(t, 0), (t + 20e-3, 1)]
        t += 2.0
    return {"DATA": volts(steps, t - 1.6, 1e-6, HZ=RATE["dht-no-answer"])}, []


class OneWire:
    """A 1-Wire line of a master and a thermometer that both only pull low."""

    def __init__(self, there=True):
        self.t, self.steps, self.there = 5e-3, [(0, 1)], there

    def low(self, wide, slot):
        self.steps += [(self.t, 0), (self.t + wide, 1)]
        self.t += slot

    def reset(self):
        """480 us low; a device that hears it pulls low in its turn, 30 us after."""
        self.low(480e-6, 510e-6)
        if self.there:
            self.low(110e-6, 450e-6)
        else:
            self.t += 450e-6

    def send(self, data):
        """A 1: 6 us low; a 0: 60 us (the same for an answer: 6 us of the master's, held on by the device)."""
        for b in data:
            for k in range(8):
                self.low(6e-6 if b >> k & 1 else 60e-6, 70e-6)
            self.t += 20e-6


def scratchpad(sixteenths):
    """A DS18B20's nine bytes: the temperature, its settings (12 bits), the check of them."""
    b, crc = [sixteenths & 255, sixteenths >> 8, 0x4B, 0x46, 0x7F, 0xFF, 16 - (sixteenths & 15), 0x10], 0
    if sixteenths == 85 * 16:                        # (at power-on)
        b[6] = 0x0C
    for x in b:
        for k in range(8):
            crc = crc >> 1 ^ (0x8C if (crc ^ x >> k) & 1 else 0)
    return bytes([*b, crc])


def ds18b20():
    """One conversion asked for, its result read twice: 10 ms after it (still what the chip has at power-on) and after
    the 750 ms it takes."""
    w = OneWire()
    w.reset()
    w.send(b"\xcc\x44")
    begun = w.t
    for late, value in ((10e-3, 85 * 16), (760e-3, 345)):
        w.t = begun + late
        w.reset()
        w.send(b"\xcc\xbe" + scratchpad(value))
    return {"DATA": volts(w.steps, w.t + 5e-3, 0.5e-6, HZ=RATE["ds18b20"])}, []


def ds18b20_none():
    """The same asked where no thermometer is on the line."""
    w = OneWire(there=False)
    for _ in range(3):
        w.reset()
        w.send(b"\xcc\x44")
        w.t += 3e-3
    return {"DATA": volts(w.steps, w.t, 0.5e-6, HZ=RATE["ds18b20-none"])}, []


CODE = 0xA5C3F1                      # a remote's own number (20 bits) and the button pressed (4)


def remote_433():
    """What a cheap 433 MHz receiver puts out: noise where nothing is sent, and a button's code five times in it."""
    rng, steps, t = np.random.default_rng(12), [(0, 0)], 0.2e-3

    def noise(end):
        nonlocal t
        while t < end:
            for level in (1, 0):
                steps.append((t, level))
                t += max(40e-6, float(rng.exponential(220e-6)))
    noise(25e-3)
    unit = 350e-6
    for _ in range(5):
        for high, low in [(1, 31)] + [(3, 1) if CODE >> k & 1 else (1, 3) for k in range(23, -1, -1)]:
            steps += [(t, 1), (t + high * unit, 0)]
            t += (high + low) * unit
    noise(t + 25e-3)
    return {"DATA": driven(steps, t + 0.2e-3, slew=8e-6, hz=RATE["remote-433"])}, []


LIT = [0x01, 0x02, 0x04, 0x08, 0x10]            # one light of eight, a step on each time


def shifted(after=True):
    """A 74HC595: eight bits, the highest first, and a pulse on LATCH that puts them out, after them or (wrong) before;
    Q1 is the chip's own output, the second light."""
    spi, held, taken, q1 = SPI(khz=100), 0, 0, [(0, 0)]
    spi.lines = {"CLK": [(0, 0)], "MOSI": [(0, 0)], "LATCH": [(0, 0)]}

    def latch():
        nonlocal taken
        spi.t += 10e-6
        spi._set("LATCH", 1)
        taken = held
        if q1[-1][1] != taken >> 1 & 1:
            q1.append((spi.t + 30e-9, taken >> 1 & 1))
        spi.t += 5e-6
        spi._set("LATCH", 0)
        spi.t += 10e-6
    spi.t = 40e-6
    for x in LIT:
        if not after:
            latch()
        spi.byte(x)
        held = x
        if after:
            latch()
        spi.t += 60e-6
    names = {"DATA": "MOSI", "CLK": "CLK", "LATCH": "LATCH"}
    return {**{n: driven(spi.lines[k], spi.t, slew=15e-9) for n, k in names.items()}, "Q1": driven(q1, spi.t)}, []


def shift_register():
    return shifted()


def shift_late():
    return shifted(after=False)


def dimmer(hz=60, delay_ms=(5.0, 8.8), n=16):
    """The mains' zero crossings (from an isolated detector), the gate of a triac and the lamp's voltage (behind a small
    transformer, some 2 V at its peak): a program made for 50 Hz, a half wave of 10 ms, on 60 Hz, one of 8.33 ms. Set
    darker and darker, it waits past the next crossing in the end."""
    half, rate = 1 / hz / 2, RATE["dimmer"]
    zero, gate, lit = [(0, 0)], [(0, 0)], []
    for k in range(n + 1):
        t = 5e-3 + k * half
        zero += [(t - 0.25e-3, 1), (t + 0.25e-3, 0)]
        if k == n:
            break
        at = t + 1e-3 * (delay_ms[0] + (delay_ms[1] - delay_ms[0]) * k / (n - 1))
        gate += [(at, 1), (at + 0.1e-3, 0)]
        lit.append((at, 5e-3 + (np.floor((at - 5e-3) / half) + 1) * half))       # (on until the next crossing)
    end = gate[-1][0] + 10e-3
    x = np.arange(int(end * rate)) / rate
    on = np.any([(x >= a) & (x < b) for a, b in lit], axis=0)
    lamp = np.where(on, 2.0 * np.sin(np.pi * (x - 5e-3) / half), 0.0)
    v = {"ZERO": driven(zero, end, slew=20e-6, hz=rate), "GATE": driven(gate, end, hz=rate)}
    return {**v, "LAMP": lamp[:len(v["ZERO"])]}, []


def servo_twitch():
    """A servo held in its middle, a pulse of 1.5 ms every 20 ms that a timer's interrupt ends, and 40 LEDs written to 40
    times a second with the interrupts off, 1.2 ms each: a pulse whose end falls into it is ended after it."""
    colours, rate = bytes([0x20, 0x30, 0x08] * 40), RATE["servo-twitch"]
    bits, end = leds(colours, 1, 0)
    lines, busy = [(0, 0)], []
    for t in np.arange(8e-3, 110e-3, 25e-3):
        lines += [(t + at - bits[1][0], v) for at, v in bits[1:]]
        busy.append((t - 10e-6, t + end - bits[1][0] + 10e-6))
    pulses = [(0, 0)]
    for t in np.arange(2e-3, 110e-3, 20e-3):
        off = t + 1.5e-3
        pulses += [(t, 1), (next((b for a, b in busy if a < off < b), off), 0)]
    return {"SERVO": driven(pulses, 113e-3, hz=rate), "LEDS": driven(lines, 113e-3, hz=rate)}, []


# a board's text as its radio is switched on, and what an ESP32 says as its supply falls below 2.43 V and it starts again
BEFORE = b"wifi: connecting...\r\n"
FELL = b"\r\nBrownout detector was triggered\r\n\r\n"
AGAIN = b"ets Jun  8 2016 00:22:57\r\n\r\nrst:0xc (SW_CPU_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)\r\n"


def brownout():
    """An ESP32's supply and its serial port: each time the radio sends, the supply falls by what the wires and the
    regulator cannot give; the third time below 2.43 V, where the chip stops and starts again."""
    rate, steps, t = RATE["brownout"], [(0, 1)], 0
    bursts = [(2.6e-3, 0.35e-3, 2.80), (3.9e-3, 0.35e-3, 2.72), (5.2e-3, 1e-3, 1.9)]     # (when, how long, towards what)
    fell = 5.2e-3 + 0.34e-3
    for text, at in ((BEFORE, 0.3e-3), (FELL, fell + 0.1e-3), (AGAIN, fell + 4.4e-3)):
        line, t = uart(text)
        steps += [(at + when, v) for when, v in line[1:]]
        t += at
    n = round((t + 0.5e-3) * rate)
    x, v, supply = np.arange(n) / rate, 3.28, np.empty(n)
    to = np.full(n, 3.28)
    for at, long, low in bursts:
        to[(x >= at) & (x < min(at + long, fell if at < fell < at + long else 1))] = low
    for i in range(n):
        v += (to[i] - v) / rate / 0.35e-3                # (into the board's own capacitors)
        supply[i] = v
    # (its own output is as high as its supply)
    tx = driven(steps, n / rate, top=1.0, hz=rate)[:n] * supply
    return {"3V3": supply + np.random.default_rng(6).normal(0, 0.012, n), "TXD0": tx}, []


SCREEN = 6e-3                        # what an oscilloscope's screen shows, in seconds
SAVED = b"temp=25.5\r\nhumi=48.2\r\npres=1013\r\nlight=320\r\n"


def scope_csv(points):
    """A UART line as an oscilloscope saves it: a time and a voltage a row, `points` of them over the screen, the
    voltages in the steps of its converter of 8 bits, with a little noise."""
    steps, _ = uart(SAVED, gap=3)
    v = driven(steps, SCREEN + 1e-5)
    t = np.arange(points) * SCREEN / points
    x = v[np.round(t * HZ).astype(int)] + np.random.default_rng(3).normal(0, 0.03, points)
    step = 8 * 0.66 / 200                            # (8 divisions of 0.66 V)
    return "Time(s),CH1(V)\n" + "".join(f"{a:.6e},{b:.3f}\n" for a, b in zip(t, np.round(x / step) * step))


def signal():
    """One signal put out in three ways into the same 70 pF of wire and inputs: by an output that drives both ways, and by
    a transistor that only pulls down, the way up left to 4.7 kohm or to 47 kohm."""
    half, wire = 10e-6, 70e-12
    steps, end = [(0, 0), *((half * (k + 1), 1 - k % 2) for k in range(12))], 13 * half
    return {"OUTPUT": driven(steps, end),
            **{f"PULLUP {r}k": volts(steps, end, r * 1e3 * wire, low=0.02) for r in (4.7, 47)}}, []


PULSES = [(0, 0), *((t * 1e-6, 1 - k % 2) for k, t in enumerate((10, 20, 30, 50, 60, 70, 90, 100, 110, 130, 140, 150)))]


def level_short():
    """A 3.3 V output, as an input of 3.3 V logic takes it, and an LED on 5 V by two of its data sheets (SHOWN):
    0.7 of its supply, and 2.7 V in the later one of the V5."""
    return {"3.3V OUTPUT": driven(PULSES, 170e-6)}, []


def level_over():
    """A 5 V output: with nothing on it, wired straight to a pin of a 3.3 V part, and through 1 kohm with 2 kohm to
    ground. The pin's protection diode lets it 0.6 V above the supply, and lets the rest of the current in there:
    (5 - 3.9 V) / (40 ohm of the output + 10 ohm of the diode) = 22 mA, which leaves 4.1 V at the pin."""
    return {"5V OUTPUT": driven(PULSES, 170e-6, top=5.0), "3.3V PIN": driven(PULSES, 170e-6, top=4.1),
            "WITH 1k + 2k": driven(PULSES, 170e-6, top=5 * 2 / 3, slew=2e3 / 3 * 70e-12)}, []


def too_strong():
    """One part that pulls a line low, twice with each pull-up, smaller and smaller. It pulls as an I2C part must at the
    least (3 mA at 0.4 V: some 130 ohm), and with the pull-up that divides the supply: the low rises."""
    half, wire, pulls = 10e-6, 70e-12, 130
    v, marks, now, n = [], [], VDD, round(half * HZ)
    for ohm, name in ((4700, "4.7k"), (1000, "1k"), (470, "470"), (220, "220"), (100, "100")):
        marks.append((len(v), None, name, "SDA"))
        for level in (1, 0, 1, 0):
            to = VDD if level else VDD * pulls / (pulls + ohm)
            by = ohm if level else pulls * ohm / (pulls + ohm)
            for _ in range(n):
                now += (to - now) * (1 - np.exp(-1 / HZ / (by * wire)))
                v.append(now)
    return {"SDA": np.array(v + [VDD] * n)}, marks


def crossing():
    """Eight pulses of a clock at the far end of a long wire, with no resistor and with one that suits it: without, the
    swing after each edge is so wide that it crosses the threshold and comes back."""
    hz, half = RATE["crossing"], 0.5e-6
    steps, end = [(0, 0), *((2e-6 + half * k, 1 - k % 2) for k in range(16))], 12e-6
    return {"NO RESISTOR": rings(steps, end, hz, damping=0.05), "WITH 33 OHM": rings(steps, end, hz, damping=0.5)}, []


def floating():
    """A pin that is an output, then let go with nothing else on its wire: the charge leaks away in some milliseconds,
    and the mains' field (50 Hz, and a little of its third harmonic) moves what is left up and down."""
    hz = RATE["floating"]
    let_go, end = 260e-3, 380e-3
    v = driven([(0, 0), *((10e-3 * (k + 1), 1 - k % 2) for k in range(25))], end, hz=hz)
    t = np.arange(len(v)) / hz - let_go
    left = np.exp(-np.maximum(t, 0) / 12e-3)
    hum = 1.0 * np.sin(2 * np.pi * 50 * t) + 0.4 * np.sin(2 * np.pi * 150 * t + 1)
    rng = np.random.default_rng(5)
    loose = VDD * left + (1.6 + hum) * (1 - left) + 0.03 * rng.normal(size=len(v))
    return {"PIN": np.where(t < 0, v, np.clip(loose, -0.3, VDD + 0.3))}, [(round(let_go * hz), None, "let go", "PIN")]


def said(protocol, r):
    """What a claim read, for the check against what its page says."""
    if protocol == "i2c":
        return [(x["rw"], x["addr"], x["bytes"].replace(" ", "")) for x in r["transactions"]]
    if protocol == "uart":
        if "modbus_rtu" in r:
            return [m["text"] for m in r["modbus_rtu"]]
        if "nmea" in r:                              # (its checksum right)
            return [f"${m['sentence']}" for m in r["nmea"]]
        return r["lines"] if "lines" in r else r["bytes"]["hex"]
    if protocol == "rgb_led":
        return [x["data"] for x in r["frames"]]
    if protocol == "ook":
        return sorted({x["value"] for x in r["frames"] if x["bits"] == 24})
    if protocol == "hx711":
        return [(x["value"], x["ok"]) for x in r["readings"]]
    if protocol == "i2s":
        return [(x["left"], x["right"]) for x in r["frames"] if "right" in x]
    if protocol == "can":
        return [(x["id"], x["data"], x["ack"]) for x in r["frames"]] + [(x["id"], x["error"]) for x in r.get("errors", [])]
    if protocol == "onewire":
        return [x.get("text", x["presence"]) for x in r["resets"]]
    if "sd" in r:
        return [x["text"] for x in r["sd"]]
    if "commands" in r:
        return [(x["command"], x["lines"], x.get("address"), x["data"]) for x in r["commands"]]
    return [(x.get("MOSI", x.get("DATA")), x.get("MISO")) for x in r["transfers"]]


GOOD = [("write", 0x48, "00"), ("read", 0x48, "1980")]
SAMPLES = {
    # name: (maker, the picture's range (or {picture: its range}), protocol, what WireSkein must read (or {data line: it}))
    "i2c-clean": (clean, None, "i2c", GOOD),
    "i2c-spikes": (spikes, {"picture": ("95us", "215us"), "zoom": ("160us", "172us")}, "i2c", GOOD),
    "i2c-weak-pullup": (weak_pullup, ("50us", "170us"), "i2c", GOOD),
    "i2c-nak": (nak, None, "i2c", [("write", 0x48, "")] * 3),
    # (what is on the wires: the read cut short is read to its end by the nine clocks)
    "i2c-stuck": (stuck, ("270us", "840us"), "i2c", [("write", 0x48, "00"), ("read", 0x48, "19"), *GOOD]),
    "i2c-stretch": (stretch, None, "i2c", [("write", 0x40, "e5"), ("read", 0x40, "683a7c")]),
    "uart-clean": (uart_clean, ("60us", "560us"), "uart", SAID),
    "uart-baud": (uart_baud, ("60us", "560us"), "uart", SAID),
    "uart-parity": (uart_parity, ("0us", "5500us"), "uart", SAID),
    "uart-inverted": (uart_inverted, ("60us", "560us"), "uart", SAID),
    "uart-low-voltage": (uart_low_voltage, ("60us", "560us"), "uart", SAID),
    "uart-tx-tx": (uart_tx_tx, ("60us", "560us"), "uart", SAID),
    "uart-slow-rise": (uart_slow_rise, ("60us", "560us"), "uart", SAID),
    "uart-break": (uart_break, None, "uart", ["temp=25.5", "boot v1.2"]),
    "can-clean": (can_clean, ("50us", "200us"), "can", [(i, d.hex(), True) for i, d in CAN * 2]),
    "can-error": (can_error, {"picture": None, "zoom": ("287us", "313us")}, "can", [(i, d.hex(), True) for i, d in CAN] + [(CAN[1][0], "data")]),
    "spi-clean": (spi_clean, ("5us", "55us"), "spi",
                  [(o.hex(), i.hex()) for o, i in zip(SENT, BACK)]),
    "spi-mode": (spi_mode, ("5us", "55us"), "spi", [(o.hex(), None) for o in SENT]),
    "spi-cs": (spi_cs, ("5us", "75us"), "spi", [(f"{b:02x}", None) for o in SENT for b in o]),
}
# (the read after the pulse: "Wir", then every bit the one after it)
SAMPLES["spi-glitch"] = (spi_glitch, {"picture": ("266us", "352us"), "zoom": ("297us", "306us")}, "spi",
                         [*[(o.hex(), i.hex()) for o, i in zip(SENT[:3], BACK)],
                          (SENT[3].hex(), "ffffffff" + "576972" + "6aa6d6cad2dc40e6c2dae0d8cb")])
SAMPLES["spi-ringing"] = (spi_ringing, {"picture": ("10us", "20.5us"), "zoom": ("11.9us", "12.9us")}, "spi",
                          [("9f000000", None), ("06", None), ("0300010000000000", None)])
# (the first frame is not read: nothing before it says where it began)
FRAME = {"picture": ("633us", "657.5us"), "zoom": ("634us", "637.5us")}
SAMPLES["i2s-clean"] = (i2s_clean, FRAME, "i2s", TONE[1:])
SAMPLES["i2s-format"] = (i2s_format, FRAME, "i2s", TONE[1:])
SAMPLES["spi-quad"] = (spi_quad, ("50us", "115us"), "spi",
                       [("9f", "1-0-1", None, "ef4018"), ("eb", "1-4-4", "001000", IN_FLASH[:16].hex()),
                        ("eb", "1-4-4", "001010", IN_FLASH[16:].hex())])
SAMPLES["led-order"] = (led_order, {"picture": ("50us", "190us"), "zoom": ("66us", "76us")}, "rgb_led",
                        ["ff000000ff000000ff404040"] * 2)
SAMPLES["led-pause"] = (led_pause, ("440us", "720us"), "rgb_led",
                        [IN_ORDER.hex(), IN_ORDER[:6].hex(), IN_ORDER[6:].hex(), IN_ORDER.hex()])
SAMPLES["spi-display"] = (spi_display, ("5us", "85us"), "spi", [(b.hex(), None) for b in DRAWN])
# (as an I2C reader has it, before the chip is known: 40 a write to 0x01, C0 a read of it, 8F a read of 0x78)
SAMPLES["tm1637"] = (tm1637, None, "i2c", [("write", 1, ""), ("read", 1, bytes(map(turned, CLOCK[1][1:])).hex()),
                                           ("read", 0x78, "")])
SAMPLES["hx711-jumps"] = (hx711_jumps, {"picture": ("13.5ms", "13.72ms"), "good": ("1ms", "1.12ms")}, "hx711",
                          [(WEIGHED[0], True), (0x07FFFF, False), (WEIGHED[2], True)])
SAMPLES["i2c-lcd"] = (i2c_lcd, {"picture": None, "letter": ("6.7ms", "7.48ms")}, "i2c", ['"25.5\u00b0C"', '"48 %"'])
SAMPLES["modbus-address"] = (modbus_address, {"picture": None, "refused": ("37ms", "62ms")}, "uart", [
    "unit 1: read holding registers 0 to 1", "unit 1: holding registers 0 to 1 = 255, 482",
    "unit 1: read holding register 10", "unit 1: error 2, illegal data address",
    "unit 1: read holding register 9", "unit 1: holding register 9 = 1"])
SAMPLES["uart-boot"] = (uart_boot, {"picture": None, "zoom": ("12.5ms", "14.9ms")}, "uart", [
    "", " ets Jan  8 2013,rst cause:4, boot mode:(3,6)", "", "wdt reset", "load 0x4010f000, len 3460, room 16 ", "", "start",
    "temp=25.5", "humi=48.2"])
ASKED = "unit 1: read holding registers 0 to 1"
SAMPLES["rs485-early"] = (lambda: rs485(True), {"picture": ("0ms", "46ms"), "zoom": ("7.9ms", "10.7ms")}, "uart", {
    "TX": [ASKED] * 3, "BUS": "01030000 0002c4".replace(" ", "") * 3})
SAMPLES["rs485-answered"] = (lambda: rs485(False), {"rs485-answered": ("0ms", "46ms")}, "uart", {
    "TX": [ASKED] * 3, "BUS": [ASKED, "unit 1: holding registers 0 to 1 = 255, 482"] * 3})
SAMPLES["i2c-parts"] = (i2c_parts, {"picture": None, "zoom": ("0.88ms", "1.34ms")}, "i2c", [
    "read the time: 2026-12-27 15:31:05", "measure, high precision: temperature 21.40 \u00b0C, humidity 47.36 %RH",
    "pixels, 24 bytes"])
SAMPLES["remote-433"] = (remote_433, {"picture": ("20ms", "245ms"), "zoom": ("36ms", "72ms")}, "ook", [f"{CODE:06x}"])
SAMPLES["i2c-switch"] = (i2c_switch, {"picture": None, "zoom": ("20us", "240us")}, "i2c", [
    (0, "measure, high precision: temperature 21.40 \u00b0C, humidity 47.36 %RH"),
    (1, "measure, high precision: temperature 27.80 \u00b0C, humidity 39.00 %RH")])
# (no bus: what the lines do)
SAMPLES["button-bounce"] = (button_bounce, {"picture": None, "zoom": ("19ms", "24ms")}, None,
                            {"BUTTON": {"does": "contact", "presses": 3}})
SAMPLES["button-floating"] = (lambda: button_floating(False), {"picture": None}, None, {"BUTTON": {"does": "moves"}})
SAMPLES["button-pulled"] = (lambda: button_floating(True), {"button-pulled": None}, None, {"BUTTON": {"does": "moves"}})
STEPS = {"STEP": {"does": "steps", "steps": [20, 10]}, "DIR": {"does": "steps", "part": "dir"}}
SAMPLES["stepper-dir"] = (lambda: stepper(200e-9), {"picture": None, "zoom": ("5.448ms", "5.4575ms")}, None, STEPS)
SAMPLES["stepper-good"] = (lambda: stepper(6e-6), {"stepper-good": None}, None, STEPS)
SAMPLES["distance"] = (distance, {"picture": None, "zoom": ("4.8ms", "7.2ms")}, None,
                       {"TRIG": {"does": "ultrasonic", "part": "trigger"},
                        "ECHO": {"does": "ultrasonic", "part": "echo", "count": 4, "out_of_reach": 1,
                                 "distance_cm": [24.0, 47.2]}})
SAMPLES["rotary-encoder"] = (rotary_encoder, {"picture": None, "zoom": ("19ms", "37ms")}, None,
                             {"CLK": {"does": "encoder", "steps": [24, 8]}, "DT": {"does": "encoder", "steps": [8, 24]}})
SAMPLES["half-bridge"] = (half_bridge, {"picture": ("830us", "1030us"), "zoom": ("905us", "915us")}, None,
                          {"HIGH": {"does": "bridge", "on": 1, "both_on": 3}, "LOW": {"does": "bridge", "with": "HIGH"}})
SAMPLES["dht-no-answer"] = (dht_no_answer, {"picture": None, "zoom": ("190ms", "240ms")}, None,
                            {"DATA": {"does": "asked", "to": "dht", "count": 3}})
SAMPLES["shift-register"] = (shift_register, None, "spi", [(f"{x:02x}", None) for x in LIT])
SAMPLES["shift-late"] = (shift_late, {"shift-late": None}, "spi", [(f"{x:02x}", None) for x in LIT])
SAMPLES["dimmer"] = (dimmer, {"picture": None, "zoom": ("95ms", "146ms")}, None, {
    "ZERO": {"does": "dimmer", "mains_hz": 60}, "GATE": {"does": "dimmer"}, "LAMP": {"does": "voltage"}})
SAMPLES["servo-twitch"] = (servo_twitch, {"picture": None, "zoom": ("81ms", "85.5ms")}, "rgb_led",
                           {"LEDS": [("203008" * 40)] * 5})
SAMPLES["brownout"] = (brownout, {"picture": None, "zoom": ("2.2ms", "8ms")}, "uart", [
    "wifi: connecting...", "", "Brownout detector was triggered", "", "ets Jun  8 2016 00:22:57", "",
    "rst:0xc (SW_CPU_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)"])
SAMPLES["signal"] = (signal, {"picture": ("5us", "55us"), "zoom": ("28us", "42us")}, None, {
    x: {"does": "clock"} for x in ("OUTPUT", "PULLUP 4.7k", "PULLUP 47k")})
SAMPLES["floating"] = (floating, {"floating": ("205ms", "380ms")}, None, {"PIN": {"does": "moves"}})
SAMPLES["crossing"] = (crossing, {"crossing": ("1.7us", "5.3us"), "crossing-zoom": ("1.9us", "2.7us")}, None, {
    "NO RESISTOR": {"does": "moves", "changes": 48}, "WITH 33 OHM": {"does": "clock"}})
SAMPLES["too-strong"] = (too_strong, {"too-strong": None}, None, {"SDA": {"does": "clock"}})
SAMPLES["level-short"] = (level_short, {"level-short": None}, None, {"3.3V OUTPUT": {"does": "moves"}})
SAMPLES["level-over"] = (level_over, {"level-over": None}, None, {
    x: {"does": "moves"} for x in ("5V OUTPUT", "3.3V PIN", "WITH 1k + 2k")})
SAMPLES["ds18b20"] = (ds18b20, {"picture": None, "zoom": ("14ms", "27ms"), "reset": ("16.8ms", "18.8ms")}, "onewire", [
    "skip ROM, convert temperature", "skip ROM, read scratchpad: 85 °C", "skip ROM, read scratchpad: 21.5625 °C"])
SAMPLES["ds18b20-none"] = (ds18b20_none, {"ds18b20-none": None}, "onewire",
                           ["skip ROM, convert temperature, no device"] * 3)
SAMPLES["sd-no-answer"] = (sd_none, {"picture": None, "zoom": ("230us", "440us")}, "spi", ["CMD0 reset: no answer"] * 4)
SAMPLES["sd-answers"] = (sd_card, {"sd-answers": None, "answer-zoom": ("230us", "440us")}, "spi", [
    "CMD0 reset: idle", "CMD8 check voltage: ok", "CMD55 an ACMD follows", "ACMD41 start: not ready yet",
    "CMD55 an ACMD follows", "ACMD41 start: ready", "CMD58 read OCR: SDHC / SDXC"])
SHARED = {"CS_SD": ["CMD0 reset: idle", "CMD8 check voltage: ok", "CMD55 an ACMD follows", "ACMD41 start: ready"],
          "CS_BME": [("d000", "ff60"), ("f300", "ff00"), ("f7" + "00" * 8, "ff512a40839c106f21"),
                     ("f7" + "00" * 8, "ff512a60839bf06f1c")]}
SAMPLES["spi-shared-miso"] = (lambda: spi_shared(False), {"picture": None, "zoom": ("1160us", "1460us")}, "spi", SHARED)
SAMPLES["spi-shared-good"] = (lambda: spi_shared(True), {"spi-shared-good": None}, "spi", SHARED)
MEASURE = ("write", 0x44, "fd")
SAMPLES["i2c-same-address"] = (lambda: i2c_same(True), {"picture": None, "zoom": ("8.55ms", "8.76ms")}, "i2c", [
    MEASURE, ("read", 0x44, "6000404c0860"), MEASURE, ("read", 0x44, "60080c4c0040")])
SAMPLES["one-sensor"] = (lambda: i2c_same(False), {"one-sensor": None}, "i2c", [
    MEASURE, ("read", 0x44, "6123f56d4a72"), MEASURE, ("read", 0x44, "612b4c6d3160")])
READ = [(o.hex(), i.hex()) for o, i in zip(SENT, BACK)]
SAMPLES["slow-sampling"] = (lambda: sampled("slow-sampling"), {"picture": ("10us", "25us")}, None, {
    "CS": {"does": "moves"}, "CLK": {"does": "fast"}, "MOSI": {"does": "fast"}, "MISO": {"does": "fast"}})
SAMPLES["fast-enough"] = (lambda: sampled("fast-enough"), {"fast-enough": ("10us", "25us")}, "spi", READ)
SAMPLES["just-enough"] = (lambda: sampled("just-enough"), {"just-enough": ("10us", "25us")}, "spi", READ)
SAMPLES["sampling-speed"] = (speeds, {"picture": None}, None, {
    "SIGNAL 4MHz": {"changes": 32}, "5 MS/s": {"changes": 10}, "10 MS/s": {"changes": 32},
    **{f"{x} MS/s": {"does": "clock"} for x in (20, 40, 100)}})
SAMPLES["spike-speed"] = (spike_speeds, {"spike-speed": None, "spike-zoom": ("12.2us", "13us")}, None, {
    "SIGNAL + SPIKES": {"changes": 17}, "1 MS/s": {"changes": 11}, "10 MS/s": {"changes": 13}, "50 MS/s": {"changes": 17}})
SAMPLES["shape-speed"] = (shape_speeds, {"shape-speed": None}, None, {
    "20 MS/s": {"does": "voltage"}, **{f"{x} MS/s": {"does": "moves"} for x in (500, 100, 50)}})
SAMPLES["choosing"] = (scope_or_logic, {"picture": None}, None, {
    x: {"does": "moves", "changes": 12} for x in ("GOOD", "SLOW RISE", "HIGH ONLY 2.0V", "LOW ONLY 1.0V")})
SAMPLES["threshold"] = (threshold, {"threshold": None}, None, {"1.8V SIGNAL": {"does": "moves", "changes": 12}})
SAMPLES["loose-wires"] = (loose_wires, {"loose-wires": None}, None, {
    "CLOCK": {"does": "clock"}, "SHORT WIRES": {"does": "moves", "changes": 2},
    "LONG WIRES": {"does": "moves", "changes": 22}})
SAMPLES["i2c-scan"] = (i2c_scan, {"picture": None, "zoom": ("6.68ms", "7.08ms")}, "i2c", [
    ("write", a, "") for a in range(0x08, 0x78)])
for _name, _does, _want in (
        ("eeprom-busy", eeprom_busy, ["busy writing, asked 2 times", "read at 0x0010: 6c 65 76 65 6c 3d 34 32"]),
        ("eeprom-waited", eeprom_waited, ["read at 0x0010: 6c 65 76 65 6c 3d 34 32"]),
        ("eeprom-page", eeprom_page, [
            "write at 0x0018: 73 73 69 64 3d 68 6f 6d ... (22 bytes), 14 past the end of its page of 32 bytes: they go "
            "to 0x0000", "read at 0x0018: 73 73 69 64 3d 68 6f 6d ... (22 bytes)"]),
        ("eeprom-paged", eeprom_paged, [
            "write at 0x0018: 73 73 69 64 3d 68 6f 6d", "write at 0x0020: 65 3b 70 61 73 73 3d 73 ... (14 bytes)",
            "read at 0x0018: 73 73 69 64 3d 68 6f 6d ... (22 bytes)"])):
    SAMPLES[_name] = (lambda n=_name, d=_does: eeprom(n, d),
                      {"picture" if _name in ("eeprom-busy", "eeprom-page") else _name: None}, "i2c", _want)
SAMPLES["rtc-lost"] = (lambda: rtc(True), {"picture": None}, "i2c", [
    "read Status: 88, the clock had stopped: not the right time", "read the time: 2000-01-01 00:00:05"])
SAMPLES["rtc-set"] = (lambda: rtc(False), {"rtc-set": None}, "i2c", [
    "set the time: 2026-12-28 15:31:05", "read Status: 88",
    "write Status: 08", "read Status: 08", "read the time: 2026-12-28 15:31:05"])
ZERO = f"read ACCEL_XOUT: {bytes(14).hex(' ')} (temperature 36.53 \u00b0C), all 0: still asleep"
SAMPLES["mpu-asleep"] = (lambda: motion(False), {"picture": None}, "i2c", ["read WHO_AM_I: 68", ZERO, ZERO])
SAMPLES["mpu-awake"] = (lambda: motion(True), {"mpu-awake": None}, "i2c", ["read WHO_AM_I: 68", "write PWR_MGMT_1: 00", *(
    f"read ACCEL_XOUT: {x.hex(' ')} (temperature 25.31 \u00b0C)" for x in FLAT)])
SAMPLES["bme-same"] = (lambda: bme280(False), {"picture": None}, "i2c", [
    "read id: 60", *[f"read press: {NOT_YET.hex(' ')}"] * 2])
SAMPLES["bme-started"] = (lambda: bme280(True), {"bme-started": None}, "i2c", [
    "read id: 60", "write ctrl_hum: 01", "write ctrl_meas: 27", *(f"read press: {x.hex(' ')}" for x in ROOM)])
SAMPLES["max7219-dark"] = (lambda: max7219(False), {"picture": ("0ms", "7.4ms"), "zoom": ("2.95ms", "3.85ms")}, "spi", [
    "off", "brightness 9/16", "row 1: .##..##."])
SAMPLES["max7219-lit"] = (lambda: max7219(True), {"max7219-lit": ("0ms", "7.4ms")}, "spi", [
    "off", "on", "brightness 9/16", "row 1: .##..##."])
SAMPLES["at-no-answer"] = (lambda: at_commands(""), {"picture": None, "zoom": ("849ms", "855ms")}, "uart", "".join(x for x, _ in TYPED).encode().hex())
SAMPLES["at-answered"] = (lambda: at_commands("\r\n"), {"at-answered": ("849ms", "866ms")}, "uart", {
    "TX": [x for x, _ in TYPED], "RX": "".join(x for _, x in TYPED).split()})
SAMPLES["gps-no-fix"] = (lambda: gps(GPS_NONE), {"picture": None}, "uart", [f"${x}" for x in GPS_NONE])
SAMPLES["gps-found"] = (lambda: gps(GPS_FOUND), {"gps-found": None}, "uart", [f"${x}" for x in GPS_FOUND])
SAMPLES["eeprom-protected"] = (lambda: eeprom_wp("eeprom-protected", b"\xff" * 16), {"picture": None}, "i2c", [
    "write at 0x0020: 73 73 69 64 3d 68 6f 6d ... (16 bytes), not kept: read back as before",
    "read at 0x0020: ff ff ff ff ff ff ff ff ... (16 bytes)"])
SAMPLES["eeprom-writable"] = (lambda: eeprom_wp("eeprom-writable", SETTING), {"eeprom-writable": None}, "i2c", [
    f"{x} at 0x0020: 73 73 69 64 3d 68 6f 6d ... (16 bytes)" for x in ("write", "read")])
SAMPLES["ads-early"] = (lambda: ads1115(False), {"picture": ("17.8ms", "19.6ms"), "read": ("19.17ms", "19.37ms")}, "i2c", [
    "AIN0 0.82037 V", "AIN1 3.30150 V"] * 2)
SAMPLES["ads-waited"] = (lambda: ads1115(True), {"ads-waited": ("18.6ms", "28.6ms")}, "i2c", ["AIN0 3.30150 V", "AIN1 0.82037 V"] * 2)
SAMPLES["connecting"] = (grounds, {"picture": None}, None, {
    "CLOCK": {"does": "clock"}, "GND NEAR": {"changes": 2}, "GND FAR": {"changes": 22}, "NO GND": {"does": "voltage"}})
SAMPLES["divider"] = (dividers, {"divider": None}, None, {
    "5V SIGNAL": {"does": "bursts"}, "1k + 2k": {"does": "bursts"}, "10k + 20k": {"does": "voltage"}})
SAMPLES["probe-load"] = (probe_loads, {"probe-load": None}, None, {
    x: {"does": "clock", "freq_hz": 400_000.0} for x in ("NO PROBE", "x10 PROBE", "x1 PROBE")})
SAMPLES["rare-fault"] = (rare, {"picture": None, "zoom": ("14.49s", "14.54s"), "harmless": ("8.745s", "8.765s")}, "uart", [
    *(f"temp=25.{3 + k % 4}" for k in range(14)), "tem\x92\xfftemp=25.6", *(f"temp=25.{3 + k % 4}" for k in range(16, 24))])
SAMPLES["rare-trigger"] = (lambda: rare(True), {"rare-trigger": None}, "uart", ["temp=25.4", "temp<25.5"])
EEPROMS = ("eeprom-busy", "eeprom-waited", "eeprom-page", "eeprom-paged", "eeprom-protected", "eeprom-writable")
# more recordings of a page
DIR = {"bme-started": "bme-same", "max7219-lit": "max7219-dark", "at-answered": "at-no-answer", "divider": "connecting", "probe-load": "connecting", "rare-trigger": "rare-fault", "eeprom-writable": "eeprom-protected", "ads-waited": "ads-early", "shape-speed": "sampling-speed", "spike-speed": "sampling-speed", "threshold": "choosing", "loose-wires": "choosing", "mpu-awake": "mpu-asleep", "rtc-set": "rtc-lost", "gps-found": "gps-no-fix", "eeprom-waited": "eeprom-busy", "eeprom-paged": "eeprom-page", "button-pulled": "button-floating", "stepper-good": "stepper-dir", "fast-enough": "slow-sampling", "just-enough": "slow-sampling", "one-sensor": "i2c-same-address", "spi-shared-good": "spi-shared-miso", "rs485-answered": "rs485-early", "ds18b20-none": "ds18b20", "sd-answers": "sd-no-answer"} | {x: "signal" for x in ("floating", "crossing", "too-strong", "level-short", "level-over")} | {"shift-late": "shift-register"}
REAL = {
    # name: ({picture: its range}, protocol, what WireSkein must read)
    "i2c-sensor": ({"picture": None}, "i2c", [("read", 0x44, "5e6dfca3760d")]),
    "i2c-bouncing-edges": ({"picture": None, "zoom": ("96.6us", "97.1us")}, "i2c", [("write", 0x42, "")]),
    "can-no-ack": ({"picture": ("20us", "330us"), "passive": ("2210us", "2700us")}, "can", [(0x123, "0102", False)] * 21),
}
SAMPLES["led-level"] = (led_level, {"picture": ("50us", "215us"), "zoom": ("99us", "105us")}, "rgb_led",
                        {"DIN": ["50f010" * 5], "DOUT": ["50b01050f01040f01050f010"]})
RATE = {"bme-same": 5_000_000, "bme-started": 5_000_000, "max7219-dark": 2_000_000, "max7219-lit": 2_000_000, "at-no-answer": 400_000, "at-answered": 400_000, "connecting": 200_000_000, "divider": 400_000_000, "probe-load": 50_000_000, "rare-fault": 50_000, "rare-trigger": 50_000, "ads-early": 5_000_000, "ads-waited": 5_000_000, "shape-speed": 500_000_000, "sampling-speed": 200_000_000, "spike-speed": 200_000_000, "loose-wires": 200_000_000, "mpu-asleep": 10_000_000, "mpu-awake": 10_000_000, "rtc-lost": 5_000_000, "rtc-set": 5_000_000, "gps-no-fix": 500_000, "gps-found": 500_000, **dict.fromkeys(EEPROMS, 5_000_000), "button-floating": 100_000, "button-pulled": 100_000, "stepper-dir": 20_000_000, "stepper-good": 20_000_000, "slow-sampling": 5_000_000, "just-enough": 10_000_000, "fast-enough": 50_000_000, "uart-boot": 5_000_000, "rs485-early": 1_000_000, "rs485-answered": 1_000_000, "spi-ringing": 200_000_000, "servo-twitch": 10_000_000, "brownout": 5_000_000, "ds18b20": 1_000_000, "ds18b20-none": 1_000_000, "dimmer": 200_000, "crossing": 500_000_000, "hx711-jumps": 5_000_000, "remote-433": 200_000, "button-bounce": 200_000, "floating": 100_000, "distance": 500_000,
        "rotary-encoder": 200_000, "dht-no-answer": 20_000}          # the ticks a second, where not HZ
# the converter's range: how far below 0 V, and how wide; where not (0.5, 4.5)
RANGE = {"shape-speed": (0.7, 4.8), "connecting": (0.7, 4.8), "divider": (0.5, 6.0), "loose-wires": (0.7, 4.8), "spi-ringing": (0.7, 4.7), "crossing": (0.7, 4.7), "led-level": (0.5, 6.0), "distance": (0.5, 6.0),
         "level-over": (0.5, 6.0), "dimmer": (2.5, 6.5)}
# The voltages drawn on one scale (in V; else each as high as its lane), and the lines as an input at the other end takes
# them: (its name, of which voltage, low below, high above). WireSkein's own threshold suits the signal, whatever its
# voltage, so by itself it shows a signal too low, or a low too high, as a good one. `own`: its own line too.
SHOWN = {
    "sampling-speed": {"range": (-0.3, 3.6), "inputs": [], "own": False},
    "spike-speed": {"range": (-0.3, 3.6), "inputs": [], "own": False},
    "shape-speed": {"range": (-0.7, 4.0), "inputs": [], "own": False},
    "choosing": {"range": (-0.3, 3.6), "own": False, "inputs": [
        (f"LOGIC {i + 1}", x, 1.5, 1.5) for i, x in enumerate(("GOOD", "SLOW RISE", "HIGH ONLY 2.0V", "LOW ONLY 1.0V"))]},
    "threshold": {"range": (-0.3, 3.6), "own": False, "inputs": [
        ("THRESHOLD 1.5V", "1.8V SIGNAL", 1.5, 1.5), ("THRESHOLD 0.9V", "1.8V SIGNAL", 0.9, 0.9)]},
    "loose-wires": {"range": (-0.7, 4.0), "own": False, "inputs": [
        ("SHORT: LOGIC", "SHORT WIRES", 1.5, 1.5), ("LONG: LOGIC", "LONG WIRES", 1.5, 1.5)]},
    "connecting": {"range": (-0.7, 4.0), "own": False, "inputs": [
        ("NEAR: LOGIC", "GND NEAR", 1.5, 1.5), ("FAR: LOGIC", "GND FAR", 1.5, 1.5), ("NONE: LOGIC", "NO GND", 1.5, 1.5)]},
    "divider": {"range": (-0.3, 5.3), "own": False, "inputs": [
        ("1k + 2k: LOGIC", "1k + 2k", 0.8, 2.0), ("10k + 20k: LOGIC", "10k + 20k", 0.8, 2.0)]},
    "probe-load": {"range": (-0.3, 3.6), "own": False, "inputs": [
        ("NONE: LOGIC", "NO PROBE", 0.99, 2.31), ("x10: LOGIC", "x10 PROBE", 0.99, 2.31),
        ("x1: LOGIC", "x1 PROBE", 0.99, 2.31)]},
    "uart-low-voltage": {"range": (-0.3, 5.3), "inputs": [("5V INPUT", "TX", 3.5, 3.5)], "own": True},
    "uart-tx-tx": {"range": (-0.3, 3.6), "inputs": [("3.3V INPUT", "TX", 0.8, 2.0)], "own": True},
    "led-level": {"range": (-0.3, 5.3), "inputs": [], "own": True},
    "level-short": {"range": (-0.3, 5.3), "own": False, "inputs": [
        ("3.3V INPUT", "3.3V OUTPUT", 2.0, 2.0), ("WS2812B: 3.5V", "3.3V OUTPUT", 3.5, 3.5),
        ("WS2812B V5: 2.7V", "3.3V OUTPUT", 2.7, 2.7)]},
    "level-over": {"range": (-0.3, 5.3), "own": False, "inputs": [
        ("PIN OVER 3.6V", "3.3V PIN", 3.6, 3.6), ("1k + 2k OVER 3.6V", "WITH 1k + 2k", 3.6, 3.6)]},
    "dimmer": {"range": (-2.3, 3.6), "inputs": [], "own": True},
    "too-strong": {"range": (-0.3, 3.6), "inputs": [("I2C INPUT", "SDA", 0.99, 2.31)], "own": False},
}
# files as an instrument saves them: name: (the page, what is in it, protocol, what WireSkein must read)
TABLES = {
    "scope-memory": ("scope-csv", lambda: scope_csv(6000), "uart", SAVED.decode().split()),
    "scope-screen": ("scope-csv", lambda: scope_csv(1200), None, {"CH1": {"does": "fast"}}),
}
COLOURS_OF = [(0x4E, 0xA8, 0xDE), (0x6C, 0xC0, 0x4A), (0xE8, 0xA2, 0x3A), (0xD0, 0x5C, 0xC8), (0x3F, 0xB8, 0xAF), (0xD9, 0x6A, 0x5A)]
# read as sent, as likely: a recording too short to be sure of; a read that ends in the middle of a byte; no select
UNSURE = {x: ["likely"] for x in ("ds18b20-none", "spi-ringing", "i2c-stuck", "shift-register", "shift-late")} | {
    "rs485-early": ["confirmed", "likely"]}


def run(*a):
    r = subprocess.run([*WIRESKEIN, *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{a}: {r.stderr or r.stdout}")
    return r.stdout


def shown(f):
    """What the parts on the bus were told and said, as WireSkein reads it."""
    doc = json.loads(run("analyze", f, "--depth", "device"))
    return [m["text"] for d in doc["parts"][0]["claims"][0]["devices"] for m in d.get("messages", [])]


def behind(f):
    """What each part behind an I2C switch said last, with the channel it is on."""
    doc = json.loads(run("analyze", f, "--depth", "device"))
    return [(d["evidence"]["behind"]["channel"], d["messages"][-1]["text"])
            for d in doc["parts"][0]["claims"][0]["devices"] if "behind" in d["evidence"]]


def check(name, f, protocol, want, verdicts):
    part = json.loads(run("analyze", f))["parts"][0]
    claims = part["claims"]
    if protocol is None:
        got = {x["line"]: {k: x.get(k) for k in want.get(x["line"], {})} for x in part["other_lines"]}
        if claims or got != want:
            raise SystemExit(f"{name}: read as {claims} {part['other_lines']}, not {want}")
        return
    read = [(c["protocol"], c["verdict"]) for c in claims]
    # (more than one bus: what each data line, or each select, must read)
    if several := isinstance(want, dict):
        got = {c["roles"].get("cs") or c["roles"].get("data"): said(protocol, c["result"]) for c in claims}
    elif name == "i2c-switch":
        got = behind(f)
    elif name in ("i2c-lcd", "i2c-parts", "rtc-lost", "rtc-set", "mpu-asleep", "mpu-awake", "ads-early", "ads-waited", "bme-same", "bme-started",
                  "max7219-dark", "max7219-lit", *EEPROMS):
        got = [x for x in shown(f) if x in want]
    else:
        got = said(protocol, claims[0]["result"]) if claims else None
    n = len(want) if several else 1
    if len(read) != n or any(x not in [(protocol, v) for v in verdicts] for x in read) or got != want:
        raise SystemExit(f"{name}: read as {read} {got}, not {want}")


def pictures(d, f, windows):
    for name, window in windows.items():
        picture = [f, *(("--from", window[0], "--to", window[1]) if window else ())]
        run("image", *picture, "--theme", "auto", "-o", d / f"{name}.svg")
        if name == "picture":
            run("image", *picture, "--theme", "mono", "-o", d / "print.svg")


def keep(name):
    """A real recording: read again as its page says (a single transfer: likely is as sure as it gets), drawn again."""
    windows, protocol, want = REAL[name]
    d = HERE / name
    f = d / f"{name}.wireskein"
    check(name, f, protocol, want, ["confirmed", "likely"])
    pictures(d, f, windows)
    return f.stat().st_size


def as_shown(f, names, shown):
    """The recording's layout (docs/wireskein-format.md §5.5): its voltages' scale and the inputs' lines."""
    found = json.loads(run("analyze", f))["parts"][0].get("thresholds_found", {}) if shown["own"] else {}
    made = [{"name": f"{x}_d", "from": x, "low": a, "high": b, "auto": True} for x, (a, b) in found.items()]
    made += [{"name": n, "from": x, "low": a, "high": b} for n, x, a, b in shown["inputs"]]
    channels = [{"key": x, "label": None, "color": [*COLOURS_OF[i], 255], "height": 74.0, "hidden": False, "analog": True,
                 "range": shown["range"]} for i, x in enumerate(names)]
    # (WireSkein puts each line made of a voltage under it)
    order, off = [{"Channel": x} for x in names], [x for x in names if x not in [d["from"] for d in made]]
    ff.put(f, "view/layout.json", {"format": "wireskein-view-layout/1", "layout": {
        "channels": channels, "order": order, "groups": [], "buses": [], "hidden_claims": [], "ann_layers": 3,
        "radix": "Hex", "derived": made, "digital_off": off, "next_id": 1}})


def held(f):
    """A recording's entries and what is in them (not the dates its zip was made on)."""
    with zipfile.ZipFile(f) as z:
        return {n: z.read(n) for n in z.namelist()}


def make(name):
    maker, window, protocol, want = SAMPLES[name]
    d = HERE / DIR.get(name, name)
    d.mkdir(exist_ok=True)
    f, new = d / f"{name}.wireskein", d / f".{name}.new.wireskein"
    lines, marks = maker()
    hz = RATE.get(name, HZ)
    # (voltages alone, as an oscilloscope has them: WireSkein makes the digital lines of them itself)
    low, span = RANGE.get(name, (0.5, 4.5))
    ch = [ff.analog_raw(k, np.clip(np.round((v + low) / span * 255), 0, 255).astype(np.uint8).tolist(), hz, 8,
                        zero=low / span * 255, scale_nv=span / 255 * 1e9) for k, v in lines.items()]
    # (the same id each time: a sample made again holds the same, and its file is kept as it is)
    ff.write(new, hz, ch, capture_id=(name.encode().hex() + "0" * 32)[:32])
    if marks:
        ff.set_markers(new, [{"t": a, "end": e, "label": label, "by": "samples", "line": line}
                             for a, e, label, line in marks])
    if name in SHOWN:
        as_shown(new, list(lines), SHOWN[name])
    if f.exists() and held(f) == held(new):
        new.unlink()
    else:
        new.replace(f)
    check(name, f, protocol, want, UNSURE.get(name, ["confirmed"]))
    pictures(d, f, window if isinstance(window, dict) else {"picture": window})
    return f.stat().st_size


def table(name):
    """A CSV file, and its picture."""
    page, maker, protocol, want = TABLES[name]
    d = HERE / page
    d.mkdir(exist_ok=True)
    f = d / f"{name}.csv"
    f.write_text(maker())
    check(name, f, protocol, want, ["confirmed"])
    # (the page's first picture is the first of them; its print too)
    first = page not in [TABLES[n][0] for n in list(TABLES)[:list(TABLES).index(name)]]
    pictures(d, f, {"picture" if first else name: ("60us", "560us")})
    return f.stat().st_size


if __name__ == "__main__":
    for name in sys.argv[1:] or [*SAMPLES, *REAL, *TABLES]:
        how = keep if name in REAL else table if name in TABLES else make
        print(f"{name}: {how(name)} bytes, read as expected")
