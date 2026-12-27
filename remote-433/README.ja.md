# 433 MHz リモコン: 雑音の中のコード

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![433 MHz リモコン: 雑音の中のコード](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/remote-433/remote-433.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/remote-433/remote-433.wireskein) ・ [remote-433.wireskein](remote-433.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

433 MHz の安い受信モジュールの出力です。リモコンのボタンを 1 回押すと、同じコードが 5 回続けて届きます。正常な見本です。

前後のでたらめなパルスは故障ではありません。この種の受信モジュールは、電波が来ていない間は感度を上げ続け、雑音をそのまま出力します。

## 見るところ

[![コード 1 回分](zoom.svg)](zoom.svg)

- **0 と 1 はパルスの幅**で送られます。1 ビットは 1.4 ms で、High が短ければ（約 0.35 ms）0、長ければ（約 1.05 ms）1 です。
- コードの前に、短いパルスと約 11 ms の Low があります。受信側はこの長い Low で始まりを知ります。
- WireSkein は 24 ビットを `a5c3f1` と読みます。このリモコンでは、始めの 20 ビットがリモコンごとの番号、終わりの 4 ビットが押したボタンです。
- **雑音は同じ形を繰り返しません**。WireSkein は、同じコードが 2 回以上届いたときだけコードとして扱います。

## うまく受信できないとき

- **雑音しか見えない**: ボタンを押しながら記録してください。それでもコードがなければ、周波数（315 MHz と 433 MHz）が違うか、アンテナが付いていません。433 MHz なら、約 17 cm の線がアンテナになります。
- **コードは見えるのに、プログラムが受け取らない**: ビットの長さと、前の Low の長さをライブラリの設定と比べてください。割り込みを長く止める処理があっても取りこぼします。
- **押すたびにコードが変わる**: 車やガレージのリモコンに多い方式で、同じコードを送り直しても動かないように作られています。
