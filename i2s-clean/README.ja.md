# I2S: 正常な音のデータ

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![I2S: 正常な音のデータ](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2s-clean/i2s-clean.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2s-clean/i2s-clean.wireskein) ・ [i2s-clean.wireskein](i2s-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

プレーヤーが DAC に、I2S で音を送っています。1 秒に 48,000 フレームで、1 フレームに左と右のサンプルが 1 つずつ入ります。音は 1 kHz の純音で、左は大きく、右は小さくしてあります。

WireSkein には `I2S 48k`（サンプリング周波数）と、フレームごとの 2 つのサンプル `L -18536 R -4634` が出ます。

## 波形の読み方

- **WS は、どちらのチャンネルかを表します**。Low が左、High が右です。
- **BCLK でビットを数えます**。SD は BCLK の立ち下がりで変わり、立ち上がりで読みます。
- **最初のビットは、WS が変わってから 1 クロック後に来ます**。これが I2S の決まりです。次の画像はフレームの先頭を拡大したもので、最初のビットに印を付けてあります。

[![フレームの先頭](zoom.svg)](zoom.svg)

- サンプルは符号付きの数で、上のビットから送ります。ここでは、32 クロック分の枠に 16 ビットのサンプルが入り、残りの 16 ビットは 0 です。よくある形で、受け側は要らない分を捨てます。

| | ビット | 値 |
|---|---|---|
| 左 | 1011 0111 1001 1000 | `B798` = −18536 |
| 右 | 1110 1101 1110 0110 | `EDE6` = −4634 |

## 音が出ないとき、最初に見るところ

- BCLK と WS が動いているか。止まっていると音を出さない DAC が多く、マスタークロック（MCLK）も要るものがあります。
- WS が設定したサンプリング周波数で動き、BCLK がその 32 倍か 64 倍になっているか。音の高さが違うときは、サンプリング周波数の設定が違います。
- SD が動いているか。Low のままなら、無音を送っているか、ピンが違います。
- 3 本ともこのページのように見えるなら、[形式の違い](../i2s-format/README.ja.md)を疑います。
