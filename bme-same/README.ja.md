# BME280: 値がずっと同じで動かない

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![BME280: 値がずっと同じで動かない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/bme-same/bme-same.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/bme-same/bme-same.wireskein) ・ [bme-same.wireskein](bme-same.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

温度、湿度、気圧のセンサー BME280 をつなぎました。エラーは出ず、温度は「26.46 °C」、湿度は「72.0 %」と、**それらしい値**が出ます。ところが、息を吹きかけても、一晩置いても、**まったく同じ値**のままです。気圧は「820 hPa」で、標高 1,700 m くらいの山の上の値です。

センサーは、まだ**一度も測っていません**。読んでいるのは、電源を入れたときにレジスターに入っている値です。

## はじめに: 測る前のレジスターには、決まった値が入っている

BME280 は、電源を入れた直後はスリープしています。「測り始めなさい」という設定を書くまで、何も測りません。それでも I2C には答えるので、測定値のレジスターを読むことはできます。

測る前のレジスターの中身は 0 ではなく、範囲の真ん中の値です。

| 測るもの | レジスター | 測る前の値 |
|---|---|---|
| 気圧 | `0xF7` から 3 バイト | `80 00 00` |
| 温度 | `0xFA` から 3 バイト | `80 00 00` |
| 湿度 | `0xFD` から 2 バイト | `80 00` |

BME280 の値は、そのままでは温度や湿度になりません。センサーごとに違う補正の数（工場で書き込まれている）を使って、マイコンの側で計算します。その式に「範囲の真ん中の値」を入れると、26.46 °C のような、**ありそうな数**が出てきます。だから、おかしいと気づきにくいのです。補正の数はセンサーごとに違うので、出てくる値も 1 個ずつ違います。

ライブラリによっては、この値を見分けて `nan`（数ではない）を返します。Adafruit のライブラリがそうです。

## 見るところ

- 最初の短い読み出しは、部品の番号（`0xD0`）です。`60` が返っています。BME280 が正しくつながっていて、答えている証拠です。
- 続く 2 回が、測定値の読み出しです。`0xF7` から 8 バイトを読んでいます。中身は 2 回とも **`80 00 00 80 00 00 80 00`** です。`80` と `00` だけが並んでいたら、まだ測っていません。
- 測定を始める設定 `ctrl_meas`（`0xF4`）への書き込みが、どこにもありません。
- WireSkein は、1 回目の読み出しに「まだ測っていない（起動直後の値）」と付けます。

## 比べる: 測り始めてから読んだとき

[![測り始めてから読んだとき](bme-started.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/bme-same/bme-started.wireskein)

同じセンサーに、設定を 2 つ書いて、10 ms 待ってから読んだものです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/bme-same/bme-started.wireskein) ・ [bme-started.wireskein](bme-started.wireskein)）。値は `65 5a c0 7e ed 00 6d 60` になりました。計算すると 1006.5 hPa、25.08 °C、44.8 % です。2 回目は最後の数字が少し違います。**本物の測定値は、最後の桁がいつも少し揺れます**。

## 直し方

測定を始める設定を書きます。**順番が大切**です。

```cpp
void put(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(0x76);
  Wire.write(reg);
  Wire.write(value);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  put(0xF2, 0x01);   // ctrl_hum: 湿度を測る（先に書く）
  put(0xF4, 0x27);   // ctrl_meas: 温度と気圧を測る、くり返し測る
  delay(10);         // 最初の測定が終わるまで待つ
}
```

- **湿度の設定（`0xF2`）は、先に書きます。** この設定は、次に `0xF4` を書いたときに初めて効きます。逆の順に書くと、温度と気圧は正しいのに、湿度だけが動きません。
- ライブラリを使うなら、`begin()` がこれをします。`begin()` の戻り値を確かめて、失敗したら先へ進まないようにします。アドレスが違う（`0x76` と `0x77`）ために失敗しているのに、そのまま読んでいることがよくあります。

## ほかの「値が動かない」

- **測ったことのある値のまま止まる**: 1 回だけ測るモード（forced mode）を使っています。1 回測るとスリープに戻るので、読む前に毎回 `0xF4` を書いて測らせます。
- **途中から決まった値になる**: センサーの電源だけが一度落ちて、測る前の状態に戻っています。電源の線の接触と、[電源の電圧の落ち込み](../brownout/README.ja.md)を疑います。
- **湿度だけが出ない**: 部品の番号が `58` なら、BME280 ではなく **BMP280** です。湿度は測れません。見た目がよく似ていて、間違えて売られていることもあります。
- **値が全部 0**: 測る前の値が 0 の部品もあります。[MPU-6050: 値がずっと 0 のまま](../mpu-asleep/README.ja.md)を見てください。
- **1 回前の値が出る**: 測り終わる前に読んでいます。[ADS1115: 2 つの入力の値が入れ替わる](../ads-early/README.ja.md)を見てください。
