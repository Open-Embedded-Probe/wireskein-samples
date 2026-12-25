# Sample waveforms, explained

[日本語](README.ja.md)

What a bus looks like when it works, and when it does not. Each sample has a picture, what to look at in it, the usual causes, and the recording itself. Press a picture on a sample's page to open the recording in the browser with [WireSkein](https://github.com/open-embedded-probe/wireskein); nothing to install.

## I2C

| What you see | Sample | |
|---|---|---|
| (how it should look) | [I2C: a normal read](i2c-clean/) | [<img src="i2c-clean/picture.svg" width="360" alt="">](i2c-clean/) |
| Works at 100 kHz, fails at 400 kHz; the rises are slow curves | [I2C: the pull-up is too weak](i2c-weak-pullup/) | [<img src="i2c-weak-pullup/picture.svg" width="360" alt="">](i2c-weak-pullup/) |
| Fails now and then; thin lines where nothing should change | [I2C: spikes from a neighbouring wire](i2c-spikes/) | [<img src="i2c-spikes/picture.svg" width="360" alt="">](i2c-spikes/) |
| The device is not found; every call ends in NAK | [I2C: nobody answers the address](i2c-nak/) | [<img src="i2c-nak/picture.svg" width="360" alt="">](i2c-nak/) |

## UART

| What you see | Sample | |
|---|---|---|
| (how it should look) | [UART: a normal line of text](uart-clean/) | [<img src="uart-clean/picture.svg" width="360" alt="">](uart-clean/) |
| Some of the letters are wrong, the digits are right | [UART: the speed is a little off](uart-baud/) | [<img src="uart-baud/picture.svg" width="360" alt="">](uart-baud/) |
| Nothing but rubbish at any speed; the line rests low | [UART: upside down](uart-inverted/) | [<img src="uart-inverted/picture.svg" width="360" alt="">](uart-inverted/) |
| Nothing arrives; the logic line is flat | [UART: the voltage is too low for the input](uart-low-voltage/) | [<img src="uart-low-voltage/picture.svg" width="360" alt="">](uart-low-voltage/) |

## SPI

| What you see | Sample | |
|---|---|---|
| (how it should look) | [SPI: a flash chip read and written](spi-clean/) | [<img src="spi-clean/picture.svg" width="360" alt="">](spi-clean/) |
| The chip does not answer, or its bytes are shifted by one bit | [SPI: the wrong mode](spi-mode/) | [<img src="spi-mode/picture.svg" width="360" alt="">](spi-mode/) |
| The chip does not answer though every byte sent is right | [SPI: CS let go after every byte](spi-cs/) | [<img src="spi-cs/picture.svg" width="360" alt="">](spi-cs/) |

## About the samples

They are **synthetic**: worked out from the circuit (the pull-up resistor, the wire's capacitance, an input's threshold), so each has exactly one thing wrong and the cause is known. `python make.py` makes them all again and checks that WireSkein reads each as its page says. (It needs numpy and a wireskein with the `image` command.)

Recordings of real hardware are in [wireskein-captures](https://github.com/open-embedded-probe/wireskein-captures).

## License

MIT License ([LICENSE](LICENSE)). The pictures and the recordings too: use them in an article or a lesson as they are.
