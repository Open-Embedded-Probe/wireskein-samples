"""Make every sample from scratch: the recording, its pictures, its page, and check that WireSkein reads it as said.

    python make.py [NAME ...]        (needs wireskein and numpy)

Synthetic: a bus is worked out as voltages (an open drain pulled low by a transistor, pulled up by a resistor against
the wire's capacitance), then each line is read as a logic input would (a threshold with hysteresis). So the logic
lines and the analog ones of a sample are the same signal, and what goes wrong goes wrong for its real reason.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from wireskein import _fileformat as ff

HERE = Path(__file__).parent
HZ = 20_000_000                      # of the logic lines and of the analog ones
VDD = 3.3


class I2C:
    """Who pulls each line low when, as (time, level) steps in seconds; marks at the places worth a look."""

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


def volts(steps, end, rise, fall=20e-9):
    """The line's voltage: towards 0.1 V while pulled low, else up to VDD through the pull-up (time constants)."""
    n = round(end * HZ)
    want = np.empty(n)
    at = [round(t * HZ) for t, _ in steps] + [n]
    for (_, level), a, b in zip(steps, at, at[1:]):
        want[a:b] = level
    v, out = VDD, np.empty(n)
    up, down = 1 - np.exp(-1 / HZ / rise), 1 - np.exp(-1 / HZ / fall)
    for i in range(n):
        v += (VDD - v) * up if want[i] else (0.1 - v) * down
        out[i] = v
    return out


def logic(v, low=1.2, high=1.8):
    """Read as an input with hysteresis: high above `high`, low below `low`, else as it was."""
    said = np.where(v > high, 1, np.where(v < low, 0, -1)).astype(np.int8)
    known = np.maximum.accumulate(np.where(said >= 0, np.arange(len(v)), 0))
    return np.where(said[known] < 0, 1, said[known]).astype(np.uint8)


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


def clean():
    b = temperature()
    return b, volts(b.scl, b.t, 0.33e-6), volts(b.sda, b.t, 0.33e-6), []


def spikes():
    """Another wire's edges reach SDA and SCL through the capacitance between them: spikes of about 100 ns."""
    b, scl, sda, _ = clean()
    rng = np.random.default_rng(4)
    marks = []
    for k, t in enumerate(np.linspace(80e-6, b.t - 40e-6, 14) + rng.uniform(-9e-6, 9e-6, 14)):
        v = sda if k % 2 else scl
        i = round(t * HZ)
        d = np.exp(-np.arange(12) / 1.6) * 3.0
        v[i:i + 12] += -d if v[i] > VDD / 2 else d
        marks.append((i - 50, i + 50, "spike"))
    return b, np.clip(scl, -0.3, 3.6), np.clip(sda, -0.3, 3.6), marks[1:2]


def weak_pullup():
    """47 kohm where 4.7 is right, against 70 pF of wire: 3.3 us to rise to 63 %."""
    b = temperature()
    return b, volts(b.scl, b.t, 3.3e-6), volts(b.sda, b.t, 3.3e-6), []


def nak():
    b = temperature(nak_address=True)
    at = [round(t * HZ) for t in b.marks["ack"]]
    q = round(b.q * HZ)
    return b, volts(b.scl, b.t, 0.33e-6), volts(b.sda, b.t, 0.33e-6), [(t, t + 4 * q, "no ACK") for t in at]


GOOD = [("write", 0x48, "00"), ("read", 0x48, "1980")]
SAMPLES = {
    # name: (maker, the picture's range, the transactions WireSkein must read)
    "i2c-clean": (clean, None, GOOD),
    "i2c-spikes": (spikes, ("95us", "215us"), GOOD),
    "i2c-weak-pullup": (weak_pullup, ("50us", "170us"), GOOD),
    "i2c-nak": (nak, None, [("write", 0x48, "")] * 3),
}


def run(*a):
    r = subprocess.run([sys.executable, "-m", "wireskein.cli", *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{a}: {r.stderr or r.stdout}")
    return r.stdout


def make(name):
    maker, window, want = SAMPLES[name]
    d = HERE / name
    d.mkdir(exist_ok=True)
    f = d / f"{name}.wireskein"
    f.unlink(missing_ok=True)
    _, scl, sda, marks = maker()
    n = len(scl)
    ch = [ff.Channel(k, ff.pack(logic(v).tobytes()), n) for k, v in (("SCL", scl), ("SDA", sda))]
    ch += [ff.analog_raw(f"{k} V", np.clip(np.round((v + 0.5) / 4.5 * 255), 0, 255).astype(np.uint8).tolist(),
                         HZ, 8, zero=0.5 / 4.5 * 255, scale_nv=4.5 / 255 * 1e9)
           for k, v in (("SCL", scl), ("SDA", sda))]
    # (the same id each time: a sample made again is the same file but for its zip's dates)
    ff.write(f, HZ, ch, capture_id=(name.encode().hex() + "0" * 32)[:32])
    if marks:
        ff.set_markers(f, [{"t": a, "end": e, "label": label, "by": "samples"} for a, e, label in marks])
    claims = json.loads(run("analyze", f))["parts"][0]["claims"]
    said = [(c["protocol"], c["verdict"]) for c in claims]
    got = [(x["rw"], x["addr"], x["bytes"].replace(" ", "")) for x in claims[0]["result"]["transactions"]]
    if said != [("i2c", "confirmed")] or got != want:
        raise SystemExit(f"{name}: read as {said} {got}, not {want}")
    picture = [f, *(("--from", window[0], "--to", window[1]) if window else ())]
    run("image", *picture, "--theme", "auto", "-o", d / "picture.svg")
    run("image", *picture, "--theme", "mono", "-o", d / "print.svg")
    return f.stat().st_size


if __name__ == "__main__":
    for name in sys.argv[1:] or SAMPLES:
        print(f"{name}: {make(name)} bytes, read as expected")
