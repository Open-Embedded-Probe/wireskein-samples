# I2C: 隣の線から入ったスパイク

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![I2C: 隣の線から入ったスパイク](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-spikes/i2c-spikes.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-spikes/i2c-spikes.wireskein) ・ [i2c-spikes.wireskein](i2c-spikes.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常な読み出し](../i2c-clean/README.ja.md)と同じやり取りですが、隣の線の速い変化が SCL と SDA に漏れています。約 0.1 µs のスパイクが 14 個あります。

**なぜ入るか**: 並んだ 2 本の線の間は、小さなコンデンサーになります。隣の電圧が急に変わると、その勢いの一部がこちらへ伝わります。SCL と SDA は、High の間はプルアップ抵抗だけで保たれていて、戻す力が弱いので、はっきり残ります。くわしくは[隣の線から入っている](../noise/README.ja.md#隣の線から入っている)にあります。

## 見るところ

- 何も変わらないはずの所に、細い縦の線が出ています。WireSkein が自分で見つけて、枠で囲んでいます（*細いパルス*と*エッジのばたつき*。絵では *Thin pulse*、*Bouncing edge*）。拡大すると、急に跳ねてすぐ戻る形が見えます。
- 電圧の線を見れば、本物のエッジと区別できます。本物の立ち上がりはプルアップで丸くなり、上がったままです。
- SCL のスパイクは余分なクロックに数えられることがあり、その後のビットが全部 1 つずれます。SCL が High の間の SDA のスパイクは、スタートやストップに見えることがあります。
- WireSkein はバイトを正しく読めています。バスのクロックに比べて短すぎるパルスを無視するからです。マイコンが同じとは限りません。400 kHz 対応の I2C 入力が無視するよう決められているのは 50 ns までで、このスパイクはそれより長いものです。

## よくある原因と対策

- SCL や SDA が、速い線（SPI のクロック、PWM、モーターの電源）と並んで走っている。離すか、間に GND の線を入れます。
- 長いジャンパ線で、GND が遠くに 1 本だけ。短くし、信号の隣に GND を足します。
- ロジックアナライザーのリード線が拾っている。回路を疑う前に、アナライザーの GND を信号の近くにつないでいるか確かめます（[測るときのつなぎ方](../connecting/README.ja.md#gnd-近くに短く)）。
- プルアップを小さく（2.2 kΩ〜4.7 kΩ）すると、High が乱されにくくなります。

## 自分の線でつかまえるには

スパイクは、いつ出るかわかりません。 [ときどきしか起きない失敗をつかまえる](../rare-fault/README.ja.md)で、長く取る方法と、トリガーで待つ方法を説明しています。
