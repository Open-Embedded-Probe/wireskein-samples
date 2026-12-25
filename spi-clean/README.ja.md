# SPI: フラッシュメモリの読み書き

[English](README.md)

[![SPI: フラッシュメモリの読み書き](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/spi-clean/spi-clean.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/spi-clean/spi-clean.wireskein) ・ [spi-clean.wireskein](spi-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

SPI のフラッシュメモリを、1 MHz、モード 0 で使っています。マスターは、部品の ID を聞き（`9F`）、書き込みを許可し（`06`）、16 バイトを書いて（`02`）、読み戻します（`03`）。ほかの SPI のサンプルは、これと同じマスターと部品の、どこか 1 か所がおかしくなったものです。見比べてください。

## 見るところ

- CS が Low になり、クロックが動き、CS が High に戻る。ここまでが 1 回の**転送**です。最初のバイトがコマンドです。
- 両方向が同時に流れます。マスターがコマンドを送る間、部品はまだ何も言わないので、MISO は `FF` です。部品が答える間は、マスターが誰も読まない 0 を送っています。
- `9F` に続く MISO の `EF 40 18` は、Winbond の 16 MB の部品という意味です。**ID が読めれば、配線とモードは合っています**。最初に試すのはこれです。
- モード 0 では、クロックは休みのとき Low で、ビットは**立ち上がり**で読みます。データは立ち下がりで変わるので、読まれるときには半クロック分、落ち着いています。
