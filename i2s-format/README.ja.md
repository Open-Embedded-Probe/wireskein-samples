# I2S: 形式が違う

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2S のしくみ](../i2s-clean/README.ja.md#はじめに-i2s-のしくみ)

[![I2S: 形式が違う](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2s-format/i2s-format.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2s-format/i2s-format.wireskein) ・ [i2s-format.wireskein](i2s-format.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常な見本](../i2s-clean/README.ja.md)のプレーヤーを「左詰め（left-justified）」に設定し、DAC は I2S のつもりで受けています。小さい音は普通に聞こえますが、大きい音は割れて雑音になり、左右も入れ替わります。

どちらの形式も同じ 3 本の線を使い、違うのは 2 つです。

| | I2S | 左詰め |
|---|---|---|
| 最初のビット | WS が変わってから 1 クロック後 | WS が変わると同時 |
| 左チャンネル | WS が Low | WS が High |

サンプルの最初のビットは**符号**で、1 ならマイナスの数です。DAC は、この最初のビットを読み落とし、残りの 15 ビットを 1 桁上にずらして受け取ります。

| | プレーヤーが送る値 | DAC が受け取る値 | |
|---|---|---|---|
| 小さい音 | `EDE6` = −4634 | `DBCC` = −9268 | 2 倍の大きさになる |
| 大きい音 | `B798` = −18536 | `6F30` = +28464 | 正負が逆になり、大きな雑音になる |

WireSkein には `I2S 48k 左詰め` と出て、サンプルは送ったとおりの値で読めます。形式は、サンプルの後に続く 0 の位置から見分けています。

## 見るところ

- WS が変わる所を拡大します。**最初のビットが、1 クロック後ではなく、変わると同時に来ています**。画像で印を付けた所です。

[![フレームの先頭](zoom.svg)](zoom.svg)

- 値が負のサンプルで見ます。最初のビットが 1 なので、始まりが分かります。正のサンプルでは分かりません。

## よくある原因と直し方

- コードで選んだ形式が DAC と違う。データシートに WS と最初のビットの図があるので、見比べます。呼び方はまちまちで、I2S は「Philips」、左詰めは「MSB」「LJ」、右詰めは「LSB」「Sony」「Japanese」とも書かれます。
- ピン（FMT など）で形式を選ぶ DAC もあります。基板での電圧を確かめます。
- 右詰めでは、サンプルの長さも合わせる必要があります。16 ビットと 24 ビットでは、始まりの位置が違います。
- 音が少し大きい、または小さいだけに思えるときは、大きい音で確かめます。小さい音で試していると気付きません。
