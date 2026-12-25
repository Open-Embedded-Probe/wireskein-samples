# I2C: 正常な読み出し

[English](README.md)

[![I2C: 正常な読み出し](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/i2c-clean/i2c-clean.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/i2c-clean/i2c-clean.wireskein) ・ [i2c-clean.wireskein](i2c-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

温度センサー LM75（アドレス 0x48）から、100 kHz で温度を読んでいます。ほかの I2C のサンプルは、これと同じやり取りのどこか 1 か所がおかしくなったものです。見比べてください。

## 見るところ

- **S**（スタート）: SCL が High の間に SDA が下がる。**P**（ストップ）: SCL が High の間に SDA が上がる。それ以外では、SDA は SCL が Low の間にだけ変わります。
- 1 バイトは 8 ビットと、9 ビット目の応答（ACK）です。受け取った側が 9 ビット目で SDA を Low（0）に引き、「受け取った」と知らせます。
- `W 0x48`、`0x00`: マスターがレジスタ 0（温度）を選びます。
- P を挟まない 2 つ目の S は「リピーテッドスタート」です。バスを手放さずに、向きを読み出しに変えます。
- `R 0x48`、`0x19`、`0x80`: センサーの答えは 0x1980、つまり 25.5 °C です。
- 最後のバイトの後の **NAK** は正常です。マスターが「もう要らない」と伝えています。
- 電圧の線を見ると、下がりは鋭く、上がりは丸くなっています。下げるのはトランジスタですが、上げるのはプルアップ抵抗（ここでは 4.7 kΩ）だけだからです。
