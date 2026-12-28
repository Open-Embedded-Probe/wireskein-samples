# SPI: 1 バイトごとに CS を戻している

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [SPI のしくみ](../spi-clean/README.ja.md#はじめに-spi-のしくみ)

[![SPI: 1 バイトごとに CS を戻している](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-cs/spi-cs.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-cs/spi-cs.wireskein) ・ [spi-cs.wireskein](spi-cs.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常なサンプル](../spi-clean/README.ja.md)と同じバイト列ですが、マスターが 1 バイトごとに CS を High に戻しています。CS が上がると、コマンドはそこで終わりです。部品から見ると、`9F` だけで終わり、次に `00` という別のコマンドが来て、また `00` が来ています。答えるところまで進まないので、MISO は High のままです。

## 見るところ

- バイトの間で CS が上がっています。正常なサンプルでは、コマンドから答えの最後のバイトまで Low のままです。
- マスターのバイト、クロック、モードはすべて正常です。バイトの値だけを見ていると原因が見つかりません。**CS を見ます**。
- WireSkein には 1 バイトずつ別の転送として出ます。部品からもそう見えています。その場所は、WireSkein が自分で見つけて CS の線に枠を付けます（「CS が 1 バイトごとに戻っている」）。

## よくある原因と対策

- `digitalWrite(CS, …)` が、1 バイトを送る関数の中にある。やり取り全体の外側に置きます。Low、コマンド、アドレス、データ、High の順です。
- SPI の回路が CS を自動で動かし、送るものがなくなると High に戻している（ハードウェア NSS の「パルスモード」など）。CS を普通の出力として自分で動かすか、Low を保つ設定にします。
- コマンドと答えを、別々の転送として送っている。Linux なら 1 つのメッセージにまとめます（`SPI_IOC_MESSAGE(2)`）。`cs_change` の設定も確かめます。
- 1 語ごとに CS を上げる必要がある部品もあります（多くの ADC やシフトレジスター）。データシートのタイミング図でわかります。
