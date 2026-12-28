# MPU-6050: 値がずっと 0 のまま

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![MPU-6050: 値がずっと 0 のまま](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/mpu-asleep/mpu-asleep.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/mpu-asleep/mpu-asleep.wireskein) ・ [mpu-asleep.wireskein](mpu-asleep.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

加速度とジャイロのセンサー MPU-6050（GY-521 の基板など）をつなぎました。I2C のスキャナーで `0x68` が見つかり、読み出しもエラーになりません。それなのに、加速度もジャイロも、動かしても**ずっと 0** です。

センサーは壊れていません。**スリープしたまま**で、まだ何も測っていないのです。

## はじめに: 起こすまで測らない部品がある

電池で動く機器のために、電源を入れた直後は眠っているセンサーがたくさんあります。眠っている間は、電気をほとんど使いません。そのかわり、測定もしません。

眠っていても、**I2C には答えます**。アドレスにも ACK を返し、頼まれたレジスターの中身も送ります。まだ何も測っていないので、測定値のレジスターの中身は 0 です。通信が成功したことと、測れていることは、別のことです。

MPU-6050 を起こすのは、`PWR_MGMT_1` というレジスター（`0x6B`）です。

| ビット | 名前 | 電源を入れた直後 | 意味 |
|---|---|---|---|
| 6 | `SLEEP` | **1** | 1 の間はスリープ |
| 0〜2 | `CLKSEL` | 0 | 使うクロックの種類 |

ここに `0x00` を書くと、`SLEEP` が 0 になって測り始めます。

## 見るところ

- 最初の短い読み出しは、`WHO_AM_I`（`0x75`）です。`68` が返っています。MPU-6050 が正しくつながっていて、答えている証拠です。
- 続く 2 回が、測定値の読み出しです。`0x3B` から 14 バイトを読んでいます。加速度の X、Y、Z、温度、ジャイロの X、Y、Z が、2 バイトずつ並ぶ所です。**14 バイト全部が `00`** です。波形でも、SDA がこの間ずっと Low に張り付いているので、ひと目でわかります。
- 机に置いたセンサーの値が全部 0 になることは、ありえません。地球の重力があるので、どの向きに置いても、加速度のどれかは 0 から離れた値になります。
- 温度の計算は「36.53 °C」です。値の 0 を式（値 ÷ 340 + 36.53）に入れただけの数で、測った温度ではありません。**36.53 °C で動かない温度**も、スリープの目印です。
- `PWR_MGMT_1` への書き込みは、どこにもありません。WireSkein は「すべて 0: センサーがまだスリープ中」と付けます。

## 比べる: 起こしてから読んだとき

[![起こしてから読んだとき。値が入っている](mpu-awake.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/mpu-asleep/mpu-awake.wireskein)

同じセンサーを、`0x6B` に `0x00` を書いてから読んだものです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/mpu-asleep/mpu-awake.wireskein) ・ [mpu-awake.wireskein](mpu-awake.wireskein)）。加速度の Z が `40 7e`（16510）になりました。最初の設定（±2 g）では 16384 が 1 g（地球の重力）なので、ほぼ 1 g です。センサーを平らに置いているとわかります。温度は 25.31 °C です。

## 直し方

最初に 1 回、起こす命令を送ります。

```cpp
void setup() {
  Wire.begin();
  Wire.beginTransmission(0x68);
  Wire.write(0x6B);          // PWR_MGMT_1
  Wire.write(0x00);          // SLEEP を 0 にする
  Wire.endTransmission();
  delay(100);                // 測り始めるまで少し待つ
}
```

- ライブラリを使うなら、`begin()` や `initialize()` がこれをします。**呼び忘れていないか**と、戻り値が成功になっているかを確かめます。
- 途中から 0 になるなら、**センサーの電源だけが一度落ちて**、眠った状態に戻っています。マイコンは動き続けているので、起こす命令がもう送られません。電源の線の接触と、[電源の電圧の落ち込み](../brownout/README.ja.md)を疑います。値が全部 0 のときに、もう一度起こすようにしておくのも手です。

## ほかの「起こすまで測らない」センサー

| 部品 | 起こす方法 |
|---|---|
| ADXL345（加速度） | `POWER_CTL`（`0x2D`）に `0x08` を書く |
| LSM6DS3 など（加速度とジャイロ） | `CTRL1_XL`（`0x10`）と `CTRL2_G`（`0x11`）で、1 秒に測る回数を選ぶ |
| BH1750（明るさ） | `0x10`（続けて測る）などの命令を送る |
| [BME280](../bme-same/README.ja.md)（温湿度と気圧） | `ctrl_meas`（`0xF4`）で、測り方を選ぶ。眠ったままだと、0 ではなく `80 00 00` が並ぶ |

どれも、データシートの *Power-on*、*Sleep mode*、*Standby* の所に書かれています。

## 値が 0 ではないとき

- **全部が -1（`0xFF`）**: 部品が答えていません。[アドレスに誰も応えない](../i2c-nak/README.ja.md)を見てください。
- **`WHO_AM_I` が `68` ではない**: 名前の近い別の部品です。`70` なら MPU-6500、`71` なら MPU-9250 です。ライブラリが「見つからない」と言うことがあります。
- **置いたままなのに、ジャイロが 0 ではない**: 正常です。小さなずれ（オフセット）は、どのセンサーにもあります。止めた状態で何回か測り、その平均を引いて使います。
