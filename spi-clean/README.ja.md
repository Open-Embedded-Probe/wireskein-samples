# SPI: フラッシュメモリの読み書き

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![SPI: フラッシュメモリの読み書き](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-clean/spi-clean.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-clean/spi-clean.wireskein) ・ [spi-clean.wireskein](spi-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

SPI のフラッシュメモリを、1 MHz、モード 0 で使っています。マスターは、部品の ID を聞き（`9F`）、書き込みを許可し（`06`）、16 バイトを書いて（`02`）、読み戻します（`03`）。ほかの SPI のサンプルは、これと同じマスターと部品の、どこか 1 か所がおかしくなったものです。見比べてください。

## はじめに: SPI のしくみ

SPI は、**クロックに合わせて、両方向に同時に送る**通信です。I2C より線が多く、そのぶん速くできます。

| 線 | 別の名前 | 役割 |
|---|---|---|
| CS | SS、NSS | 相手を選ぶ。Low の間だけ、その部品が聞いている |
| CLK | SCK、SCLK | クロック。ビットを読むタイミングを決める |
| MOSI | SDI、DI、COPI | マスターから部品へのデータ |
| MISO | SDO、DO、CIPO | 部品からマスターへのデータ |

- クロックを出す側が**マスター**（ふつうはマイコン）です。部品が 2 つなら、CS だけを 1 本ずつ分け、残りの 3 本は共有します。
- クロックの 1 回ごとに、MOSI と MISO で 1 ビットずつ送ります。**どちらか片方だけ送ることはできません**。使わない向きには、意味のない値が流れます。
- クロックのどちらのエッジで読むかは、4 通りの**モード**で決まります。マスターと部品で合わせます。

| モード | CPOL、CPHA | 休みのときの CLK | 読むエッジ |
|---|---|---|---|
| 0（いちばん多い） | 0、0 | Low | 立ち上がり |
| 1 | 0、1 | Low | 立ち下がり |
| 2 | 1、0 | High | 立ち下がり |
| 3 | 1、1 | High | 立ち上がり |

## 見るところ

- CS が Low になり、クロックが動き、CS が High に戻る。ここまでが 1 回の**転送**です。最初のバイトがコマンドです。
- 両方向が同時に流れます。マスターがコマンドを送る間、部品はまだ何も言わないので、MISO は `FF` です。部品が答える間は、マスターが誰も読まない 0 を送っています。
- `9F` に続く MISO の `EF 40 18` は、Winbond の 16 MB の部品という意味です。**ID が読めれば、配線とモードは合っています**。最初に試すのはこれです。
- モード 0 では、クロックは休みのとき Low で、ビットは**立ち上がり**で読みます。データは立ち下がりで変わるので、読まれるときには半クロック分、落ち着いています。
