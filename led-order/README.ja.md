# RGB LED: 赤と緑が入れ替わる

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![RGB LED: 赤と緑が入れ替わる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-order/led-order.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-order/led-order.wireskein) ・ [led-order.wireskein](led-order.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

テープ状の RGB LED（WS2812B、NeoPixel など）が光りはするものの、赤のつもりが緑に、緑のつもりが赤に光ります。青と白は合っています。プログラムは、4 個の LED に赤・緑・青・暗い白を送っています。

## はじめに: RGB LED の信号のしくみ

WS2812B のようなテープは、**1 本の線で、数珠つなぎの LED 全部に色を送ります**。

- 1 ビットは 1 つのパルスです。**High が短いと 0、長いと 1** です。0 のときも 1 のときも、必ず一度 High になります。
- 8 ビットが色 1 つの明るさ（`00`〜`FF`）で、LED 1 個に 3 色分の 3 バイトを送ります。
- 1 個目の LED は、最初の 3 バイトを自分で使い、残りを 2 個目へ送ります。2 個目も同じようにします。だから、LED に番号を付けなくても、順番で届きます。
- 線がしばらく Low のままになると「送り終わり」で、次はまた 1 個目からです。

## 見るところ

LED 1 個は 3 バイトを受け取ります。順番は部品ごとに決まっていて、WS2812B は**緑が先**で、次が赤、最後が青です。

| つもり | 線の上のバイト | LED の受け取り方 | 光る色 |
|---|---|---|---|
| 赤 | `FF 00 00` | 緑 FF、赤 00、青 00 | **緑** |
| 緑 | `00 FF 00` | 緑 00、赤 FF、青 00 | **赤** |
| 青 | `00 00 FF` | 緑 00、赤 00、青 FF | 青 |
| 白 | `40 40 40` | どれも 40 | 白 |

- 赤なら、最初の箱は `00 FF 00` のはずです。`FF 00 00` になっているので、プログラムは赤・緑・青の順で送っています。
- 信号そのものは正常です。**1 ビットは 1 つのパルス**で、High が短い（0.4 µs）と 0、長い（0.8 µs）と 1 です。1.25 µs ごとに 1 ビット送ります。最初の LED の 1 バイト目（すべて 1）から、2 バイト目（すべて 0）に変わる所:

[![1 バイト目の終わり](zoom.svg)](zoom.svg)

- 最後の LED の後は、線が Low のままになります。この休み（ここでは 0.3 ms）が、受け取った色で光る合図です。

## よくある原因と対処

- ライブラリの設定で順番を指定します。Adafruit NeoPixel は `NEO_GRB`、FastLED は `GRB`、ほかは `color_order` などの名前です。WS2812B と SK6812 は緑・赤・青、WS2811 は多くが赤・緑・青です。違う順番のテープもあるので、1 色ずつ光らせて確かめます。
- **1 個目は合っていて、2 個目から色が 1 つずつずれていく**: RGBW のテープ（SK6812 RGBW）で、LED 1 個が **4** バイトを受け取ります。
- ここで見えるバイトは正しいのに、色がちらつく、勝手に変わる: 電圧が原因です。[3.3 V の信号を 5 V のテープに入れている](../led-level/README.ja.md)を見てください。
- 先頭の数個しか変わらない、模様が流れて見える: バイトの間に長い休みが入り、送信の終わりとみなされています。多くは割り込みが原因です。[送信が途中で途切れる](../led-pause/README.ja.md)を見てください。
