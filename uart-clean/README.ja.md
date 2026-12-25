# UART: 正常なテキスト

[English](README.md)

[![UART: 正常なテキスト](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-clean/uart-clean.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-clean/uart-clean.wireskein) ・ [uart-clean.wireskein](uart-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

ボードが 115200 ボー、データ 8 ビット、パリティなし、ストップ 1 ビット（8N1）で、2 行のテキストを出しています。ほかの UART のサンプルは、これと同じテキストのどこか 1 か所がおかしくなったものです。見比べてください。

## 見るところ

- 線は、何もないとき **High** です。1 バイトは Low の 1 ビット（スタートビット）で始まり、8 ビットのデータが**下の桁から順に**続き、High の 1 ビット（ストップビット）で終わります。
- 最初のバイトは `t`、0x74 = 0111 0100 です。スタートビットの後を左から読むと 0 0 1 0 1 1 1 0 です。
- 1 ビットの長さは 1 / 115200 秒 = 8.7 µs です。線の上でいちばん短いパルスが 1 ビットなので、その幅から速度がわかります（1 / 8.7 µs）。WireSkein が、指定なしで速度を見つけるのもこの方法です。
- 行の終わりの `\r\n` は、0x0D と 0x0A の 2 バイトです。
- 電圧は、下がりも上がりもまっすぐです。UART の出力は両方向に駆動するので、I2C のようにプルアップを待つことがありません。
