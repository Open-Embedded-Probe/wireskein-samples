# I2C: プルアップが弱い

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![I2C: プルアップが弱い](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-weak-pullup/i2c-weak-pullup.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-weak-pullup/i2c-weak-pullup.wireskein) ・ [i2c-weak-pullup.wireskein](i2c-weak-pullup.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常な読み出し](../i2c-clean/README.ja.md)と同じやり取りですが、4.7 kΩ が適切な所に 47 kΩ のプルアップが付いています。ここではまだ動いていますが、余裕はほとんどありません。

**なぜ遅くなるか**: I2C の部品は、線を Low に引くことしかしません。High に戻すのは、電源につないだプルアップ抵抗です。配線と部品の入力は小さなコンデンサーになっていて、抵抗を通ってくる電流で、そこに電荷がたまるまで電圧が上がりません。抵抗が 10 倍なら、時間も 10 倍です。くわしくは[立ち上がりが遅い](../noise/README.ja.md#立ち上がりが遅い)にあります。

## 見るところ

- 電圧の線が、サメのひれのようにゆっくり上がっています。SCL は 3.3 V に届く前に、また引き下げられています。
- そこから作ったデジタルの線（SCL のすぐ下の「└ デジタル」）では、SCL の High が約 2.5 µs しかありません。本来の 5 µs の半分です。**ロジックアナライザーで見えるのはこの線だけなので、きれいに見えます**。手がかりは High の短さだけです。
- 立ち上がり（30 % から 70 %）に約 2.8 µs かかっています。I2C で許されるのは、100 kHz で 1 µs、400 kHz で 0.3 µs までです。
- 同じ回路を 400 kHz にすると動きません。High と読まれる前に引き下げられてしまいます。

## よくある原因と対策

- マイコンの内蔵プルアップ（多くは 20〜50 kΩ）だけで動かしている。抵抗を付けます。3.3 V ならまず 4.7 kΩ、400 kHz や長い配線なら 2.2 kΩ が目安です。抵抗ごとの使える速さと電流は、[プルアップ抵抗の選び方](../signal/README.ja.md#プルアップ抵抗の選び方i2c)にあります。
- 配線が長い、つないだ部品が多い。どちらも容量が増え、その分だけ立ち上がりが遅くなります。
- 回路をすぐ直せないときは、クロックを下げます。
- 小さくしすぎてもいけません。部品が線を [Low に引けなくなります](../signal/README.ja.md#小さすぎるとlow-が下がりきらない)（最低 3 mA。3.3 V なら 1 kΩ くらいが限度）。
