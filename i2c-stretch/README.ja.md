# I2C: 部品がクロックを止めて待たせる

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![I2C: 部品がクロックを止めて待たせる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-stretch/i2c-stretch.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-stretch/i2c-stretch.wireskein) ・ [i2c-stretch.wireskein](i2c-stretch.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

**正常に動いているバスです。** 湿度センサー（`0x40`、SHT21 の仲間）に測定を命じ（`E5`）、すぐに読みに行っています。値がまだできていないので、センサーは、できるまで SCL を Low に押さえて待たせます。*クロックストレッチ*と呼ばれ、I2C で認められている動きです。

## 見るところ

- 書き込み（`E5`）と、読み出しのアドレスは、100 kHz で進みます。その後、SCL が Low のままになります（WireSkein が自分で見つけた*クロックストレッチ*の枠。絵では *Clock stretch*。長さも出ます）。
- **止まるのは ACK の後**、バイトとバイトの間です。センサーは自分のアドレスに応えているので、つながっていて、命令も通じています。
- センサーが手を離すと、クロックは何もなかったように続き、3 バイトが届きます。`68 3A` が湿度（44.9 %）、`7C` がそのチェックサムです。
- **誰が**押さえているかは、線を見ても分かりません。手がかりは場所だけです。マスターには、ここで待つ理由がありません。

（絵に収めるため、ここでは 0.6 ms にしています。このセンサーでは、最大 29 ms 続きます。）

## 問題になるとき

- **センサーは正常なのに、読み出しがタイムアウトする。** マスターのドライバーが、早くあきらめすぎています。待つ時間を延ばします。ESP32 は `Wire.setTimeOut()`、ESP8266 は `Wire.setClockStretchLimit()`、AVR は `Wire.setWireTimeout()` です。
- **待たされた直後のバイトが化ける。** 正しく待てないマスターがあります。Raspberry Pi の BCM283x の I2C 回路が有名です。SCL を見ずに進む、簡単な作りのソフトウェア I2C も同じです。クロックを遅くするか、きちんと待つソフトウェア I2C を使うか、クロックを止めない命令を使います。
- **同じバスのほかの部品も待たされる。** 同じ 2 本の線につないだ表示器は、その 29 ms の間、止まります。
- 多くのセンサーには、クロックを止めない命令もあります（このセンサーなら `F5`、*no hold master*）。マスターは何度も聞きに行き、センサーは、できるまで自分のアドレスに応えません。この NAK も、故障ではありません。
- SCL が**いつまでも**戻らないなら、もうクロックストレッチではありません。部品が固まっているか、どこかがショートしています。部品を 1 つずつ外して確かめます（[バスが固まる](../i2c-stuck/README.ja.md)）。
