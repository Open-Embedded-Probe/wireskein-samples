# SPI: 液晶に描く

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [SPI のしくみ](../spi-clean/README.ja.md#はじめに-spi-のしくみ)

[![SPI: 液晶に描く](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-display/spi-display.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-display/spi-display.wireskein) ・ [spi-display.wireskein](spi-display.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

小さなカラー液晶（ILI9341、ST7789 など）を、SPI の 2 MHz、モード 0 で使っています。マスターは、4×4 ピクセルの赤い四角を 3 回の転送で描きます。列の範囲（`2A`）、行の範囲（`2B`）、ピクセルの色（`2C`）の順です。

## 見るところ

- 液晶には線がもう 1 本あります。**D/C**（RS、A0 とも書きます）です。コマンドを送る間は Low、それに続くデータを送る間は High になります。バイトだけでは、どちらか区別できません。`00` はどちらにもありえます。
- WireSkein は、どの線が D/C かを見つけて、コマンドに `CMD 2A`（狭い所では `C 2A`）と印を付けます。縮小すると、転送は `2A: 00 10 00 13` と読めます。16 列目から 19 列目まで、という意味です。
- `2C` の後がピクセルで、1 つが 2 バイトです。`F8 00` は赤です。上から赤 5 ビット、緑 6 ビット、青 5 ビットです。
- 液晶からは何も返りません。MISO のピンがないモジュールも多くあります。画面が白いままでも、液晶は理由を教えてくれないので、まずこの波形を見てください。

## 何も出ない、表示がおかしいとき

| 症状 | 確かめるところ |
|---|---|
| バイトは正しいのに、何も出ない | **D/C**: 転送の最初のバイトで Low になっていますか。プログラムのピン番号が違うと D/C は動かず、コマンドが全部データとして扱われます |
| D/C も正しいのに、何も出ない | リセットのピンとバックライト。次に、起動時の `11`（スリープ解除）と `29`（表示オン）。起動から記録していて、どちらかが足りないときは、WireSkein が「オフのまま」と印を付けます |
| 赤と青が入れ替わる | 色の順番。`36` で送る値 |
| 白と黒は正しいのに、ほかの色が全部違う | 1 ピクセルの 2 バイトの順番が逆。赤が `00 F8` になっていませんか |
| 絵が数ピクセルずれる | `2A` と `2B` で送る列と行の番号。0 から始まらないモジュールもあります |
