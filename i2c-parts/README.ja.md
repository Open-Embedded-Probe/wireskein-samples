# I2C: 時計、センサー、小さな OLED を 1 つのバスで使う

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![I2C: 時計、センサー、小さな OLED を 1 つのバスで使う](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-parts/i2c-parts.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-parts/i2c-parts.wireskein) ・ [i2c-parts.wireskein](i2c-parts.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

よく使われる 3 つの部品が、同じ 2 本の線につながっています。時計（DS3231）、温湿度センサー（SHT40）、0.96 インチの OLED（SSD1306）です。OLED の初期化、時刻の読み出し、温度の測定と進み、最後に OLED へ `21.4` を描いています。正常な見本です。

## 見るところ

[![時計から時刻を読むところ](zoom.svg)](zoom.svg)

- **どの部品と話しているかは、最初の 1 バイトで分かります**。`0x3C` が OLED、`0x68` が時計、`0x44` がセンサーです。
- **やり取りの内容は、バスの下に部品ごとの行で出ます**。`read the time: 2026-12-27 15:31:05`、`temperature 21.40 °C, humidity 47.36 %RH`、`display on` などです。プログラムが表示する値と見比べてください。
- **時計の数字は、4 ビットに 1 桁ずつ入った 10 進数です**。`15` と読めたら 15 で、21 ではありません。図は、時刻を読んでいるところです。
- **約 8 ms の空き**は、センサーが測っている時間です。その間は答えません。
- OLED が受け取るバイトは 2 種類あります。`00` の後は命令、`40` の後は画面の点です。点は、縦 8 個で 1 バイトです。

## おかしいとき

- **時刻が `2000-01-01` になる、電源を入れるたびに戻る**: 時計の電池が切れているか、入っていません（[時計が 2000 年に戻る](../rtc-lost/README.ja.md)）。
- **時や分が少し大きい**（15 時が `21` になる）: 時計の 10 進数を、プログラムで普通の数に直していません。
- **センサーに聞いても答えがない**: 測っている間に聞いているなら、待ち時間を延ばします。一度も答えないなら、アドレスを確かめてください（[アドレスに誰も応えない](../i2c-nak/README.ja.md)）。SHT4x には `0x44`、`0x45`、`0x46` の品があります。
- **OLED が答えるのに真っ暗**: 命令の中に `charge pump on` と `display on` があるか見てください。オンにされないままだと、WireSkein がその場所に印を付けます（[ほかの「オンにするまで光らない」部品](../max7219-dark/README.ja.md#ほかのオンにするまで光らない部品)）。
- **絵が横に 2 点ずれて、端に模様が残る**: SSD1306 ではなく SH1106 です（1.3 インチの品に多くあります）。ライブラリの設定で選び直してください。
- **部品の名前が出ない**: WireSkein は、識別番号、検算、時刻など、部品が返した内容から名前を決めます。アドレスだけでは、当てはまる部品がいくつもあるためです。
