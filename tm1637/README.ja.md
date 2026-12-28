# TM1637: I2C に似ているだけの表示器

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![TM1637: I2C に似ているだけの表示器](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/tm1637/tm1637.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/tm1637/tm1637.wireskein) ・ [tm1637.wireskein](tm1637.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

TM1637 を使った 4 桁の時計形の表示器に、`12:34` を出しています。線は CLK と DIO の 2 本で、ロジックアナライザーで見ると I2C にそっくりです。スタートがあり、バイトごとに ACK があり、ストップがあります。でも、I2C のスキャンでは見つからず、I2C のライブラリでは動きません。

## 見るところ

- **アドレスがありません**。最初のバイトが、もうコマンドです。`40`（この後に数字を送る）、`C0`（1 桁目から）、`8F`（表示オン、いちばん明るく）と続きます。
- **バイトは下位ビットから送ります**。I2C とは逆です。I2C として読むと、`40` はアドレス `0x01` への書き込みに見えます。
- WireSkein は、コマンドから TM1637 だと見分けて、表示している内容を `"12.34"` と書きます。点はコロンのことで、2 桁目の 8 番目のセグメントです。
- 1 桁が 1 バイトで、1 ビットがセグメント 1 本です。`06` は右側の 2 本が光って `1` になります。

## どうするか

- TM1637 用のライブラリを使ってください。ピンはどの 2 本でもかまいません。I2C の部品とは線を共有できません。I2C の部品が、コマンドをアドレスと取り違えるためです。
- 何も光らないときは、各バイトの 9 番目のクロックを見てください。DIO が High のままなら、部品が答えていません。電源、GND、CLK と DIO の入れ違いを確かめてください。
- 答えているのに暗いままなら、最後のコマンドを見てください。`80`〜`87` は表示オフ、`88`〜`8F` は表示オンです。
