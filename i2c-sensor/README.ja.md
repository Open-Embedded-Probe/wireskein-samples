# I2C: 本物の温湿度センサーの読み出し

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![I2C: 本物の温湿度センサーの読み出し](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-sensor/i2c-sensor.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-sensor/i2c-sensor.wireskein) ・ [i2c-sensor.wireskein](i2c-sensor.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

**実機の記録**です。M5Stack の ENV III ユニットに載っている温湿度センサー SHT30（アドレス 0x44）が、測定の結果を返している所を切り出しました（クロック 100 kHz、2 MS/s で取り込み）。この少し前に、マスターが測定の命令 `0x2C 0x06` を書いています。

## 見るところ

- `R 0x44` に続く 6 バイトが答えです。**温度 2 バイト、確認用 1 バイト、湿度 2 バイト、確認用 1 バイト**の順に並びます。
- 温度は `0x5E6D`。データシートの式で −45 + 175 × 0x5E6D ÷ 65535 = **19.55 °C** です。
- 湿度は `0xA376`。100 × 0xA376 ÷ 65535 = **63.85 %** です。このとき、マイコンのプログラムも同じ値を表示していました。
- 3 バイト目の `0xFC` と 6 バイト目の `0x0D` は CRC-8（多項式 0x31、初期値 0xFF）です。前の 2 バイトから計算した値と合えば、途中で化けていません。
- SDA に細い High が 3 つあります（232 µs、412 µs、592 µs。約 1 µs）。どれも ACK の直後で、**線を引く側がマスターからセンサーに替わる一瞬**です。SCL が Low の間なので、読み取りには影響しません。
- 最後のバイトの後の NAK は正常です。マスターが「もう要らない」と伝えています。

## 値がおかしいときの確かめ方

- 波形の 6 バイトから、上の式で手で計算します。**波形の値が正しければ、原因はプログラムの計算**です（上位と下位のバイトの順、符号、式の係数など）。
- CRC が合わないときは、線の側を疑います。[プルアップが弱い](../i2c-weak-pullup/README.ja.md)、[スパイク](../i2c-spikes/README.ja.md)と見比べてください。
- `R 0x44` に NAK が返るときは、測定がまだ終わっていないか、[部品が見つかっていません](../i2c-nak/README.ja.md)。
