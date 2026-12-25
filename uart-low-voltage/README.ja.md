# UART: 電圧が入力に足りない

[English](README.md)

[![UART: 電圧が入力に足りない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-low-voltage/uart-low-voltage.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-low-voltage/uart-low-voltage.wireskein) ・ [uart-low-voltage.wireskein](uart-low-voltage.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常なテキスト](../uart-clean/README.ja.md)と同じ内容を、1.8 V で動く部品が、3.3 V のロジック入力へ送っています。入力は 2.0 V 以上を High と読みますが、そこまで上がりません。そのため**ロジックの線は動かず**、何も送られていないように見えます。

本当の様子は、アナログの線でわかります。WireSkein は、これが 0 V と 1.8 V のデジタルの信号だと見つけ、すぐ下に自前のデジタルの線を出して（しきい値は破線）、そこからテキストを読みます。

## 見るところ

- ロジックの線は、最初のスタートビットで 1 回下がったきり、Low のままです。
- 電圧の High は 1.8 V で、本来の 3.3 V の約半分です。形、幅、内容はすべて正常です。
- ロジックアナライザだけでは、送り側が止まっているのと区別できません。**線が動かないときは、電圧を見ます**。オシロスコープか、アナログのチャンネル、なければテスターでもかまいません（休んでいる UART の線は、電源の電圧になっているはずです）。

## よくある原因と対策

- 電源電圧の違う部品を直接つないだ。無線モジュールやセンサー、スマートフォン向けの部品には、1.8 V のものが多くあります。TXU0102 のような UART に合うレベル変換か、トランジスタ 1 段の回路を入れます。
- 机の上では動いたのに、現場で動かないこともあります。1.8 V は、入力が Low と読む 0.8 V と High と読む 2.0 V の間なので、部品によってどちらにも読まれます。
- 逆向きにも注意が要ります。3.3 V を 1.8 V の部品の入力に入れると、壊れることがあります。
- しきい値を変えられるロジックアナライザなら、この線では 0.9 V にします。
