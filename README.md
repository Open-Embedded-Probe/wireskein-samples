# Sample waveforms, explained

[日本語](README.ja.md)

What a bus looks like when it works, and when it does not. Each sample has a picture, what to look at in it, the usual causes, and the recording itself. Press a picture on a sample's page to open the recording in the browser with [WireSkein](https://github.com/open-embedded-probe/wireskein); nothing to install.

The frames on the waves, with a few words beside each (*Clock stretch 608 µs*, *Thin pulse*), are what WireSkein finds by itself: red did not work, orange is close to not working, blue is good to know. Names on the ruler above the waves are markers put there by hand.

## Read these first

If you are new to waveforms, go from top to bottom.

| What you learn | Page | |
|---|---|---|
| How the voltage on a wire moves, and how a part reads it: slow edges, ringing, noise, thresholds, 3.3 V and 5 V, data sheets | [**What a signal is**](signal/) | [<img src="signal/picture.svg" width="360" alt="">](signal/) |
| How fast to record: one signal compared at different rates. Aim for 5 to 10 times the signal you want to see | [**Sample rate**](sampling-speed/) | [<img src="sampling-speed/picture.svg" width="360" alt="">](sampling-speed/) |
| What to use: logic analyzer or oscilloscope, how many lines, USB and memory, on a screen or left to CI and AI | [**Choosing an instrument**](choosing/) | [<img src="choosing/picture.svg" width="360" alt="">](choosing/) |
| How to connect it: the ground, bringing 5 V down, how the probe changes the signal, the order of steps, dangerous connections | [**Connecting the instrument**](connecting/) | [<img src="connecting/picture.svg" width="360" alt="">](connecting/) |
| From the shape of an odd waveform to its cause and its cure | [**Which noise is it?**](noise/) | [<img src="signal/crossing.svg" width="360" alt="">](noise/) |

Next, the normal sample of the bus you use. Each begins with what the lines do and what the words mean: [I2C](i2c-clean/), [UART](uart-clean/), [SPI](spi-clean/), [I2S](i2s-clean/), [CAN](can-clean/), [RGB LEDs](led-order/).

If something does not work, look for your symptom in the left column of the tables below.

## By the shape of the wave, on any bus

Start here for thin lines and odd shapes, or for a clean wave that does not get through. The links lead into [which noise is it?](noise/), which explains why each happens and how to cure it.

| What you see | Explained | |
|---|---|---|
| The voltage swings to and fro after an edge | [The edge rings](noise/README.md#the-edge-rings) | [<img src="signal/crossing-zoom.svg" width="360" alt="">](noise/README.md#the-edge-rings) |
| It climbs to high in a slow curve | [The rise is too slow](noise/README.md#the-rise-is-too-slow) | [<img src="signal/zoom.svg" width="360" alt="">](noise/README.md#the-rise-is-too-slow) |
| Thin pulses on a line that should not change, at the edges of the one beside it | [A neighbouring wire leaks in](noise/README.md#a-neighbouring-wire-leaks-in) | [<img src="choosing/loose-wires.svg" width="360" alt="">](noise/README.md#a-neighbouring-wire-leaks-in) |
| A clean wave, but the part does not get it (a 3.3 V output to a 5 V part) | [The voltage is too low](noise/README.md#the-voltage-is-too-low) | [<img src="signal/level-short.svg" width="360" alt="">](noise/README.md#the-voltage-is-too-low) |
| A 5 V signal goes to a 3.3 V part | [The voltage is too high](noise/README.md#the-voltage-is-too-high) | [<img src="signal/level-over.svg" width="360" alt="">](noise/README.md#the-voltage-is-too-high) |
| The low does not come down near 0 V | [The low does not get low](noise/README.md#the-low-does-not-get-low) | [<img src="signal/too-strong.svg" width="360" alt="">](noise/README.md#the-low-does-not-get-low) |
| It drifts up and down although nothing happens | [Nothing drives the line](noise/README.md#nothing-drives-the-line) | [<img src="signal/floating.svg" width="360" alt="">](noise/README.md#nothing-drives-the-line) |

## Recording, and saved files

| What you see | Sample | |
|---|---|---|
| The clock's pulses are of all widths, and no bus is found | [Recorded too slowly: the signal looks like something else](slow-sampling/) | [<img src="slow-sampling/picture.svg" width="360" alt="">](slow-sampling/) |
| It fails only now and then, and never while you are watching | [Catching a fault that happens only now and then: long recordings and triggers](rare-fault/) | [<img src="rare-fault/picture.svg" width="360" alt="">](rare-fault/) |
| You want to read what is in a CSV saved by an oscilloscope | [Oscilloscope: open a saved CSV and read what is in it](scope-csv/) | [<img src="scope-csv/picture.svg" width="360" alt="">](scope-csv/) |

## I2C

| What you see | Sample | |
|---|---|---|
| (how it should look) | [I2C: a normal read](i2c-clean/) | [<img src="i2c-clean/picture.svg" width="360" alt="">](i2c-clean/) |
| (how it should look, real hardware) | [I2C: a real temperature and humidity sensor](i2c-sensor/) | [<img src="i2c-sensor/picture.svg" width="360" alt="">](i2c-sensor/) |
| Works at 100 kHz, fails at 400 kHz; the rises are slow curves | [I2C: the pull-up is too weak](i2c-weak-pullup/) | [<img src="i2c-weak-pullup/picture.svg" width="360" alt="">](i2c-weak-pullup/) |
| Fails now and then; thin lines where nothing should change | [I2C: spikes from a neighbouring wire](i2c-spikes/) | [<img src="i2c-spikes/picture.svg" width="360" alt="">](i2c-spikes/) |
| The bus works, but clocks show that should not be there, or the software misreads it (real hardware) | [I2C: bouncing edges show clocks that are not there](i2c-bouncing-edges/) | [<img src="i2c-bouncing-edges/picture.svg" width="360" alt="">](i2c-bouncing-edges/) |
| The device is not found; every call ends in NAK | [I2C: nobody answers the address](i2c-nak/) | [<img src="i2c-nak/picture.svg" width="360" alt="">](i2c-nak/) |
| One sensor reads fine; with a second one of the same kind the values are wrong, or reading fails | [I2C: two of the same sensor, and the values are wrong](i2c-same-address/) | [<img src="i2c-same-address/picture.svg" width="360" alt="">](i2c-same-address/) |
| An accelerometer and gyroscope (MPU-6050) gives 0 all the time | [MPU-6050: every value stays 0](mpu-asleep/) | [<img src="mpu-asleep/picture.svg" width="360" alt="">](mpu-asleep/) |
| The temperature, humidity and pressure of a BME280 look right and never change, or are `nan` | [BME280: the values never change](bme-same/) | [<img src="bme-same/picture.svg" width="360" alt="">](bme-same/) |
| An ADS1115 gives the values of two inputs swapped, or always the one before | [ADS1115: two inputs swapped, or always the value before](ads-early/) | [<img src="ads-early/picture.svg" width="360" alt="">](ads-early/) |
| Every call fails after the microcontroller was reset; SDA stays low | [I2C: SDA stays low and the bus is stuck](i2c-stuck/) | [<img src="i2c-stuck/picture.svg" width="360" alt="">](i2c-stuck/) |
| A read times out; SCL is low for a long time (a working bus) | [I2C: the chip holds the clock](i2c-stretch/) | [<img src="i2c-stretch/picture.svg" width="360" alt="">](i2c-stretch/) |
| An EEPROM gives 255 straight after a write; read later, it is right | [EEPROM: read straight after a write, it gives 255](eeprom-busy/) | [<img src="eeprom-busy/picture.svg" width="360" alt="">](eeprom-busy/) |
| A long text written to an EEPROM is wrong from some byte on, and another place has changed | [EEPROM: a long text is wrong from some byte on](eeprom-page/) | [<img src="eeprom-page/picture.svg" width="360" alt="">](eeprom-page/) |
| An EEPROM takes a write without an error, but the value is not there, however often you read | [EEPROM: what you wrote is not there](eeprom-protected/) | [<img src="eeprom-protected/picture.svg" width="360" alt="">](eeprom-protected/) |
| A clock module goes back to the year 2000 after a power cut (DS3231, DS1307) | [A clock module: back to the year 2000 after a power cut](rtc-lost/) | [<img src="rtc-lost/picture.svg" width="360" alt="">](rtc-lost/) |
| A clock display with CLK and DIO pins is not found by an I2C scan | [TM1637: a display that only looks like I2C](tm1637/) | [<img src="tm1637/picture.svg" width="360" alt="">](tm1637/) |
| (normal: a character display with an I2C board) | [I2C: writing on a character display](i2c-lcd/) | [<img src="i2c-lcd/picture.svg" width="360" alt="">](i2c-lcd/) |
| (normal: a clock, a sensor and an OLED display on one bus) | [I2C: a clock, a sensor and a small OLED display on one bus](i2c-parts/) | [<img src="i2c-parts/picture.svg" width="360" alt="">](i2c-parts/) |
| (normal: an I2C scanner) | [I2C: finding the connected parts with a scanner](i2c-scan/) | [<img src="i2c-scan/picture.svg" width="360" alt="">](i2c-scan/) |
| (normal: two parts of the same kind) | [I2C: two sensors with the same address, behind a switch](i2c-switch/) | [<img src="i2c-switch/picture.svg" width="360" alt="">](i2c-switch/) |

## UART

| What you see | Sample | |
|---|---|---|
| (how it should look) | [UART: a normal line of text](uart-clean/) | [<img src="uart-clean/picture.svg" width="360" alt="">](uart-clean/) |
| Some of the letters are wrong, the digits are right | [UART: the speed is a little off](uart-baud/) | [<img src="uart-baud/picture.svg" width="360" alt="">](uart-baud/) |
| About half of the characters are wrong, always the same ones | [UART: the parity is not what the receiver expects](uart-parity/) | [<img src="uart-parity/picture.svg" width="360" alt="">](uart-parity/) |
| Nothing but rubbish at any speed; the line rests low | [UART: upside down](uart-inverted/) | [<img src="uart-inverted/picture.svg" width="360" alt="">](uart-inverted/) |
| Nothing arrives; a logic analyzer reads it correctly (3.3 V into 5 V) | [UART: the voltage is too low for the input](uart-low-voltage/) | [<img src="uart-low-voltage/picture.svg" width="360" alt="">](uart-low-voltage/) |
| Nothing arrives; the low stops at half the voltage | [UART: TX wired to TX](uart-tx-tx/) | [<img src="uart-tx-tx/picture.svg" width="360" alt="">](uart-tx-tx/) |
| `AT` is sent and no `OK` comes back (HC-05, ESP8266 and others) | [AT commands: the module does not answer](at-no-answer/) | [<img src="at-no-answer/picture.svg" width="360" alt="">](at-no-answer/) |
| One board reads it, another gets rubbish. The rises are slow | [UART: the line rises too slowly](uart-slow-rise/) | [<img src="uart-slow-rise/picture.svg" width="360" alt="">](uart-slow-rise/) |
| Rubbish at start-up only, fine after it (an ESP8266) | [UART: rubbish at start-up only](uart-boot/) | [<img src="uart-boot/picture.svg" width="360" alt="">](uart-boot/) |
| A 0x00 nobody sent now and then, with a framing error | [UART: a stray 0x00 when the other board starts again](uart-break/) | [<img src="uart-break/picture.svg" width="360" alt="">](uart-break/) |
| No answer to a request, though every byte sent is right (RS-485) | [RS-485: the last byte is cut off](rs485-early/) | [<img src="rs485-early/picture.svg" width="360" alt="">](rs485-early/) |
| The device answers with an error, or with the value of something else | [Modbus: the register's number is one off](modbus-address/) | [<img src="modbus-address/picture.svg" width="360" alt="">](modbus-address/) |
| A GPS module gives latitude and longitude 0, and the position never comes | [GPS: the position never comes](gps-no-fix/) | [<img src="gps-no-fix/picture.svg" width="360" alt="">](gps-no-fix/) |

## SPI

| What you see | Sample | |
|---|---|---|
| (how it should look) | [SPI: a flash chip read and written](spi-clean/) | [<img src="spi-clean/picture.svg" width="360" alt="">](spi-clean/) |
| The chip does not answer, or its bytes are shifted by one bit | [SPI: the wrong mode](spi-mode/) | [<img src="spi-mode/picture.svg" width="360" alt="">](spi-mode/) |
| The chip does not answer though every byte sent is right | [SPI: CS let go after every byte](spi-cs/) | [<img src="spi-cs/picture.svg" width="360" alt="">](spi-cs/) |
| The chip does not answer, at any clock speed; the wires are long | [SPI: the clock rings on a long wire](spi-ringing/) | [<img src="spi-ringing/picture.svg" width="360" alt="">](spi-ringing/) |
| The data is right up to one place, and every byte after it is wrong | [SPI: one pulse too many on the clock](spi-glitch/) | [<img src="spi-glitch/picture.svg" width="360" alt="">](spi-glitch/) |
| `Card Mount Failed` or `initialization failed!` (an SD card) | [SD card: it is not recognized](sd-no-answer/) | [<img src="sd-no-answer/picture.svg" width="360" alt="">](sd-no-answer/) |
| A sensor on SPI reads wrong, or is not found, once an SD card module is connected | [SPI: a sensor goes wrong once an SD card is connected](spi-shared-miso/) | [<img src="spi-shared-miso/picture.svg" width="360" alt="">](spi-shared-miso/) |
| (normal: four data lines) | [SPI: a flash read over four lines](spi-quad/) | [<img src="spi-quad/picture.svg" width="360" alt="">](spi-quad/) |
| (normal: a display, with its D/C line) | [SPI: drawing on a display](spi-display/) | [<img src="spi-display/picture.svg" width="360" alt="">](spi-display/) |
| LEDs or relays show the pattern sent before, or are off by some places (74HC595) | [Shift register (74HC595): the LEDs show the pattern sent before](shift-register/) | [<img src="shift-register/picture.svg" width="360" alt="">](shift-register/) |
| An LED matrix or a display of digits (MAX7219) stays dark | [MAX7219: the LED matrix stays dark](max7219-dark/) | [<img src="max7219-dark/picture.svg" width="360" alt="">](max7219-dark/) |

## I2S

| What you see | Sample | |
|---|---|---|
| (normal) | [I2S: a tone, as it should be](i2s-clean/) | [<img src="i2s-clean/picture.svg" width="360" alt="">](i2s-clean/) |
| Quiet sounds are fine, loud ones break up; left and right swapped | [I2S: the wrong format](i2s-format/) | [<img src="i2s-format/picture.svg" width="360" alt="">](i2s-format/) |

## CAN

| What you see | Sample | |
|---|---|---|
| (how it should look) | [CAN: two messages of a working bus](can-clean/) | [<img src="can-clean/picture.svg" width="360" alt="">](can-clean/) |
| Messages late now and then; the error counters go up | [CAN: an error frame, and the frame sent again](can-error/) | [<img src="can-error/picture.svg" width="360" alt="">](can-error/) |
| The same message again and again, and nothing is received (real hardware) | [CAN: nobody acknowledges](can-no-ack/) | [<img src="can-no-ack/picture.svg" width="360" alt="">](can-no-ack/) |

## RGB LED

| What you see | Sample | |
|---|---|---|
| Red comes out green and green comes out red; blue is right | [RGB LED: red and green are swapped](led-order/) | [<img src="led-order/picture.svg" width="360" alt="">](led-order/) |
| The first LEDs flash another colour now and then, though the colours sent never change | [RGB LED: the data stops in the middle](led-pause/) | [<img src="led-pause/picture.svg" width="360" alt="">](led-pause/) |
| Colours flicker or change now and then; the bytes sent are right | [RGB LED: a 3.3 V signal into a 5 V strip](led-level/) | [<img src="led-level/picture.svg" width="360" alt="">](led-level/) |

## HX711 (scales)

| What you see | Sample | |
|---|---|---|
| The weight jumps to a far larger value now and then, for one reading | [HX711: the weight jumps now and then](hx711-jumps/) | [<img src="hx711-jumps/picture.svg" width="360" alt="">](hx711-jumps/) |

## 433 MHz remotes

| What you see | Sample | |
|---|---|---|
| (normal: random pulses all the time while no button is pressed) | [433 MHz remote: a code in the noise](remote-433/) | [<img src="remote-433/picture.svg" width="360" alt="">](remote-433/) |

## Buttons and sensors (lines that are no bus)

| What you see | Sample | |
|---|---|---|
| One press counts as several | [A push button: one press is counted several times](button-bounce/) | [<img src="button-bounce/picture.svg" width="360" alt="">](button-bounce/) |
| The button is pressed though nobody touches it; a hand near by changes it | [A push button: pressed though nobody touches it](button-floating/) | [<img src="button-floating/picture.svg" width="360" alt="">](button-floating/) |
| A knob counts wrong, or backwards | [A rotary encoder: the count is wrong, or goes the other way](rotary-encoder/) | [<img src="rotary-encoder/picture.svg" width="360" alt="">](rotary-encoder/) |
| The distance is far too large, or 0, now and then | [An ultrasonic sensor: the distance jumps now and then](distance/) | [<img src="distance/picture.svg" width="360" alt="">](distance/) |
| "Failed to read from DHT sensor", or `nan` | [A DHT11 / DHT22: no answer from the sensor](dht-no-answer/) | [<img src="dht-no-answer/picture.svg" width="360" alt="">](dht-no-answer/) |
| The temperature is 85 °C, or -127 °C (DS18B20) | [DS18B20: the temperature is 85 °C, or -127 °C](ds18b20/README.md) | [<img src="ds18b20/picture.svg" width="360" alt="">](ds18b20/README.md) |

## Motors and power

| What you see | Sample | |
|---|---|---|
| A board restarts again and again, with `Brownout detector was triggered` | [Power: the board restarts again and again once Wi-Fi is used](brownout/) | [<img src="brownout/picture.svg" width="360" alt="">](brownout/) |
| Transistors get hot, or die now and then | [A half bridge: both transistors on at once](half-bridge/) | [<img src="half-bridge/picture.svg" width="360" alt="">](half-bridge/) |
| The motor's position drifts a little with every turn to and fro | [A stepper motor: its position drifts as it goes to and fro](stepper-dir/) | [<img src="stepper-dir/picture.svg" width="360" alt="">](stepper-dir/) |
| A servo twitches now and then, since RGB LEDs were added | [Servo: it twitches now and then once RGB LEDs are lit](servo-twitch/) | [<img src="servo-twitch/picture.svg" width="360" alt="">](servo-twitch/) |
| A lamp turned down suddenly flashes bright; it works in one country and not in another | [Dimmer: turned down, the lamp suddenly flashes bright](dimmer/) | [<img src="dimmer/picture.svg" width="360" alt="">](dimmer/) |

## About the samples

Most are **synthetic**: worked out from the circuit (the pull-up resistor, the wire's capacitance, an output's strength), so each has exactly one thing wrong and the cause is known. They hold **voltages alone**, as an oscilloscope records them. WireSkein finds the threshold of each line (the dashes), draws the digital line it makes with it right below (*└ digital*), and reads the bus from that.

Those marked "real hardware" are **cut out of recordings of real devices**, taken with a logic analyzer: they have high and low only, no voltages. What was used and how is on their pages.

`python make.py` makes the synthetic recordings and every picture again, and checks that WireSkein reads each as its page says. (It needs numpy and a wireskein with the `image` command.)

## License

MIT License ([LICENSE](LICENSE)). The pictures and the recordings too: use them in an article or a lesson as they are.
