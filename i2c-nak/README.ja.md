# I2C: アドレスに誰も応えない

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![I2C: アドレスに誰も応えない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-nak/i2c-nak.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-nak/i2c-nak.wireskein) ・ [i2c-nak.wireskein](i2c-nak.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

マスターが 0x48 を 3 回呼んでいますが、誰も応えません。I2C でいちばん多いトラブルです。波形は電気的には正常です。

## 見るところ

- 9 ビット目（*no ACK* のマーカー）で SDA が High のままです。相手がいれば、ここで Low に引きます。
- マスターはすぐにストップ（P）を出して諦め、また試しています。
- クロックも、電圧も、立ち上がりも、[正常な読み出し](../i2c-clean/README.ja.md)と同じです。つまり、線はロジックアナライザーまで届いていて、マスターとプルアップは働いています。
- NAK がいつも異常とは限りません。正常な読み出しの**最後のバイト**の後の NAK と比べてください。

## よくある原因と対策

- アドレスが違う。部品のアドレスピン（A0〜A2）と、データシートのアドレスが 7 ビット（0x48）か 8 ビット（0x90）かを確かめます。0x48 を渡すべきライブラリに 0x90 を渡すのが、典型的な間違いです。番号がわからないときは、[スキャナーで探します](../i2c-scan/README.ja.md)。
- 部品に電源か GND が来ていない。またはリセットされたままになっている。
- 部品の SDA か SCL がつながっていない、または**部品の側で**入れ替わっている。部品のピンに直接当てて測ります。
- 部品が忙しい。EEPROM は書き込みの後 5 ms ほど応えません（[書いた直後に読むと 255 になる](../eeprom-busy/README.ja.md)）。電源を入れた直後に時間が要るセンサーもあります。その場合は、後の呼び出しに応えます。
