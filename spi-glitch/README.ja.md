# SPI: クロックに余分なパルスが 1 つ乗っている

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [SPI のしくみ](../spi-clean/README.ja.md#はじめに-spi-のしくみ)

[![SPI: クロックに余分なパルスが 1 つ乗っている](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-glitch/spi-glitch.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-glitch/spi-glitch.wireskein) ・ [spi-glitch.wireskein](spi-glitch.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

フラッシュメモリーから 16 バイト読んでいる途中で、隣を通るモーターの線が切り替わりました。その影響で、Low だった CLK に幅 約 0.1 µs のパルスが 1 つ乗っています。[正常な見本](../spi-clean/README.ja.md)と同じマスターと部品で、違うのはこのパルスだけです。

部品はこれもクロックと数えて、次のビットを 1 つ早く出します。マスターは自分が出したクロックしか数えないので、ここから先は、どのビットも 1 つ後のものを読みます。

| | 4 バイト目 | 5 バイト目 | 6 バイト目 |
|---|---|---|---|
| メモリーの中身 | `65`（e）0110 0101 | `53`（S）0101 0011 | `6B`（k）0110 1011 |
| マスターが読む値 | `6A`（j）0110 1010 | `A6` 1010 0110 | `D6` 1101 0110 |

最初の 3 バイト（`57 69 72`、「Wir」）は正しく読めています。パルスの後は、CS が High に戻るまで全部ずれたままです。

[![パルスの拡大](zoom.svg)](zoom.svg)

WireSkein もマスターと同じように、細いパルスを除いて読みます。だから、ここに出るのはマスターが受け取ったバイトそのものです。

## 見るところ

- 余分なパルスは、WireSkein が自分で見つけて枠で囲みます（*Thin pulse 100 ns*）。
- **途中までは正しく、ある所から先だけが壊れます**。壊れたバイトは、正しい値の 2 倍に近い数になります（`53` → `A6`、`6B` → `D6`）。1 ビットずれた印です。
- 次に CS を Low にしてからの読み出しは、また正しく始まります。CS が High になると、部品はビットを数え直すからです。
- 毎回同じ所が壊れるなら、雑音ではありません。[モードの違い](../spi-mode/README.ja.md)や、[配線の振動](../spi-ringing/README.ja.md)を先に疑います。

## よくある原因と直し方

- CLK を、モーターやリレー、スイッチング電源の線から離します。並べて長く走らせるのが、いちばん影響を受けます。
- CLK のすぐ隣に GND の線を通します。リボンケーブルなら、信号と GND を交互にします。
- CLK に 22〜47 Ω を直列に入れ、必要なら部品の側に数十 pF を足して、細いパルスを消します。足しすぎるとクロックのエッジが鈍ります。
- **ソフトウェアでも守ります**。1 回の読み出しを短く区切ると、ずれは次の CS で直ります。大事なデータには CRC を付けて、合わなければ読み直します。

## 自分の線でつかまえるには

余分なパルスは、いつ出るかわかりません。[ときどきしか起きない失敗をつかまえる](../rare-fault/README.ja.md)で、長く取る方法と、トリガーで待つ方法を説明しています。
