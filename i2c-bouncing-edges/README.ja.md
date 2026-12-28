# I2C: エッジがばたついて、余分なクロックが見える

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![I2C: エッジがばたついて、余分なクロックが見える](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-bouncing-edges/i2c-bouncing-edges.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-bouncing-edges/i2c-bouncing-edges.wireskein) ・ [i2c-bouncing-edges.wireskein](i2c-bouncing-edges.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

**実機の記録**です。マイコン（CH32X035）がアドレス 0x42 を呼んでいます。応える部品はつないでいないので、NAK で終わるのは正しい動きです（クロック約 100 kHz、100 MS/s で取り込み）。プルアップは約 45 kΩ と、とても弱くしてあります。

全体を見るときれいですが、SCL の 7 番目の立ち上がりを拡大すると、こうなっています。

![7 番目のクロックの立ち上がりの拡大](zoom.svg)

## 見るところ

- 0.05 µs ほどの間に、**10〜20 ns の細いパルスが 2 つ**あります。立ち上がりがゆっくりなので、線がロジックアナライザーのしきい値の近くに長くとどまり、わずかな雑音で High と Low を行き来しています。
- 9 個のはずのクロックが、エッジを数えるだけだと 11 個になります。余分なクロックでビットがずれ、**アドレスや ACK を読み違えるソフトがあります**。
- 最後の P（ストップ）の立ち上がり（131.6 µs の所）にも、同じ細いパルスがあります。
- WireSkein は、I2C の部品の入力と同じように短すぎるパルスを無視して読むので、`W 0x42 NAK` と正しく出ます。部品の側の通信も正常です。

## よくある原因と対策

- プルアップが弱い、配線が長い。立ち上がりを速くするのが根本の対策です（[プルアップが弱い](../i2c-weak-pullup/README.ja.md)）。
- 取り込みが速すぎる。100 kHz の I2C なら 2〜10 MS/s で十分です。遅くすると、細いパルスはほとんど写りません。
- ソフトにグリッチを取り除く設定があれば、50 ns 程度にします。I2C の規格で、400 kHz の部品の入力が無視することになっている幅です。
- ロジックアナライザーの GND の線が長い、または外れかけている。しきい値の近くの雑音が増えます。
