# SPI: モードが違う

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [SPI のしくみ](../spi-clean/README.ja.md#はじめに-spi-のしくみ)

[![SPI: モードが違う](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-mode/spi-mode.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-mode/spi-mode.wireskein) ・ [spi-mode.wireskein](spi-mode.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常なサンプル](../spi-clean/README.ja.md)のマスターを、モード 1 に設定したものです。部品は同じで、モード 0 と 3 だけに対応しています。部品は何も答えず、MISO は High のままです。モードは、クロックのどちらのエッジで読むかの決まりです（[4 つのモード](../spi-clean/README.ja.md#はじめに-spi-のしくみ)）。

モード 1 のマスターは、立ち上がりでデータを変え、立ち下がりで読まれるつもりでいます。部品は立ち上がりで読むので、ちょうど変わる瞬間に当たり、1 つ前のビットを受け取ります。

| | ビット | バイト |
|---|---|---|
| マスターが送った内容 | 1001 1111 | `9F`（ID を聞くコマンド） |
| 部品が読んだ内容 | 0100 1111 | `4F`（知らないコマンド） |

WireSkein には `9F` と出ます。データが落ち着いている立ち下がりで読んでいるからです。何も返ってこないことも、自分で見つけて知らせます（「9F（ID の読み出し）に応答なし」）。

## 見るところ

- 1 バイト分を拡大します。**MOSI が、クロックの立ち上がりとちょうど同時に変わっています**。正常なサンプルでは、立ち下がりで変わります。
- CS も、クロックも、バイトの値も正しく見えるのに、MISO が一度も動きません。
- 部品によっては、無言ではなく、1 ビットずれた答えが返ります。どのバイトも、本来の 2 倍か半分のような値になります。

## よくある原因と対策

- プログラムのモードが部品と合っていない。データシートに「モード 0 と 3」と書いてあるか、クロックとデータの図があります。多くの部品はモード 0 です。Arduino では `SPISettings` の 3 番目の引数です。
- モードの番号の付け方がメーカーで違う。CPOL（休みのときのクロックの高さ）と CPHA（0 なら最初のエッジで読む）で確かめます。TI の一部のように、このビットの意味が逆（CKPH）のマイコンもあります。
- 同じバスの別の部品が、自分のモードに変えたまま戻していない。転送のたびに設定します（`SPI.beginTransaction`）。
- 読むエッジの近くでデータが変わっていると、机の上では動き、温度が上がると失敗することがあります。「動いた」だけでは、モードが正しい証拠になりません。
