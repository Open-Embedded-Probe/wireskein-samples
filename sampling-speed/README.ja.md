# サンプリング速度: 同じ信号を、違う速さで取ると

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [測る道具の選び方](../choosing/README.ja.md)

[![4 MHz のクロックと、それを 5 から 100 MS/s で取ったもの](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/sampling-speed.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/sampling-speed.wireskein) ・ [sampling-speed.wireskein](sampling-speed.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

いちばん上が本当の信号、下の 5 本が、それを違う速さで取ったものです。時間はそろえてあるので、縦に見比べられます。

先に結論を書くと、**見たい信号の 5〜10 倍の速さ**で取ります。このページでは、その理由を波形で見ます。

## はじめに: 測っていない間のことは、残らない

ロジックアナライザーもオシロスコープも、線をずっと見ているわけではありません。決まった間隔で測り、その点をつないで波形にします。1 秒に測る回数を**サンプリング速度**（サンプリングレート）といい、MS/s で表します。1 MS/s は 1 秒に 100 万回、つまり 1 µs ごとに 1 回です。

点と点の間で何が起きても、記録には残りません。ロジックアナライザーの波形では、エッジ（High と Low が変わる所）の時刻も、本当の時刻ではなく、**変わった後に初めて測った時刻**になります。間隔が粗いほど、エッジの位置がずれます。

## 見るところ: クロックを、5 つの速さで取る

信号は 4 MHz のクロックです。1 周期は 0.25 µs で、全部で 16 回あります。

| 速さ | クロックの何倍か | 見えるもの |
|---|---|---|
| 5 MS/s | 1.25 倍 | **5 回**しか見えない。本当より遅い、実際にはないクロック |
| 10 MS/s | 2.5 倍 | 16 回とも見えるが、幅が 2 倍も違う。抜ける寸前 |
| 20 MS/s | **5 倍** | 16 回とも見え、幅もだいたいそろう。中身を読める |
| 40 MS/s | **10 倍** | High と Low の長さが本当と同じになる |
| 100 MS/s | 25 倍 | 見た目は 40 MS/s とほとんど変わらない |

- **2.5 倍までは危険**です。5 MS/s の線だけを見ると、「遅いクロックが正しく動いている」ように見えます。遅すぎることに、波形だけでは気づけません。
- **5 倍**が下の限度です。1 回の High や Low を、2 回か 3 回測れます。クロックの High と Low の長さが多少違っても、抜けません。
- **10 倍**あれば安心です。High も Low も 5 回ずつ測れ、時間も測れます。
- それより速くしても、クロックを数えて中身を読むだけなら、得るものはほとんどありません。データの量だけが増えます。

WireSkein も同じ考え方です。5 倍で取った SPI は、中身を読んだうえで「速さが足りない」と注意を出します。10 倍なら、注意は出ません。

## 「見たい信号」は、バスのクロックとは限らない

[![100 kHz の信号に乗った 30 ns のスパイクと、それを 1、10、50 MS/s で取ったもの](spike-speed.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/spike-speed.wireskein)

[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/spike-speed.wireskein) ・ [spike-speed.wireskein](spike-speed.wireskein)

こちらは 100 kHz の遅い信号です。幅が 30 ns のスパイク（細いノイズ）が、3 つ乗っています。

- **1 MS/s**: 信号の 10 倍なので、信号そのものは正しく取れています。でも、スパイクは **1 つも写っていません**。
- **10 MS/s**: 信号の 100 倍です。それでも、3 つのうち **1 つだけ**写りました。どれが写るかは運しだいで、取り直すと別のものが写ります。
- **50 MS/s**: 20 ns ごとに測るので、30 ns のスパイクは**必ず写ります**。

スパイクを探しているなら、見たい信号は 100 kHz のバスではなく、30 ns のスパイクです。

[![最初のスパイクを拡大したもの](spike-zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/spike-speed.wireskein)

最初のスパイクを拡大しました。50 MS/s では写っていますが、幅は 20 ns に見えます。写ることと、幅を正しく測れることは別です。幅まで知りたいなら、その 5〜10 倍、つまり 30 ns の間に 5 回以上測れる速さ（170 MS/s 以上）が要ります。

## 電圧の形を見るなら、もっと要る

[![振動しているエッジを、500、100、50、20 MS/s で取ったもの](shape-speed.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/shape-speed.wireskein)

[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/shape-speed.wireskein) ・ [shape-speed.wireskein](shape-speed.wireskein)

オシロスコープのように、電圧を測った場合です。長い配線のために、エッジの後が 25 MHz で揺れています（リンギング）。

- **500 MS/s**（揺れの 20 倍）: 揺れの形がなめらかに見えます。
- **100 MS/s**（4 倍）: 揺れていることは分かりますが、角ばっていて、高さも違います。
- **50 MS/s**（2 倍）: ぎざぎざです。測るタイミングしだいで、揺れがもっと小さく見えることもあります。
- **20 MS/s**（1 倍以下）: 揺れが**消えました**。立ち上がりが遅いだけの、別の信号に見えます。

形を見たいときは、**見たい揺れの 10 倍以上**にします。オシロスコープには**帯域**（見られる周波数の上限。50 MHz、100 MHz など）もあり、それより速い揺れは、サンプリング速度を上げても小さく見えます。

## 必要な速さの決め方

何を見たいかで、基準が変わります。

- **クロックのある信号**（SPI、I2C、I2S）: クロックの周波数の 5〜10 倍。
- **クロックのない信号**（UART、CAN、RGB LED）: 1 ビットの間に 5〜10 回測れる速さ。
- **ノイズや細いパルス**: 写ればよいなら、パルスの幅より短い間隔。幅も測りたいなら、幅の間に 5〜10 回。

| 信号 | 基準 | 最低（5 倍） | おすすめ（10 倍） |
|---|---|---|---|
| UART 115200 bps | 1 ビット 8.7 µs | 0.6 MS/s | 1.2 MS/s |
| UART 921600 bps | 1 ビット 1.1 µs | 5 MS/s | 10 MS/s |
| CAN 500 kbps | 1 ビット 2 µs | 2.5 MS/s | 5 MS/s |
| RGB LED（WS2812B） | 短い High 0.35 µs（※） | 15 MS/s | 30 MS/s |
| I2C 100 kHz | クロック 100 kHz | 0.5 MS/s | 1 MS/s |
| I2C 400 kHz | High 約 0.6 µs（※） | 8 MS/s | 16 MS/s |
| SPI 1 MHz | クロック 1 MHz | 5 MS/s | 10 MS/s |
| SPI 8 MHz | クロック 8 MHz | 40 MS/s | 80 MS/s |
| SPI 20 MHz | クロック 20 MHz | 100 MS/s | 200 MS/s |
| 50 ns のスパイクの幅を測る | 幅 50 ns | 100 MS/s | 200 MS/s |

※ High が 1 周期の半分より短い信号です。短いほうに合わせて、周波数だけで決めるより速くしてあります。

ちょうどの速さが選べないときは、上のほうにします。

確かめ方は簡単です。**速さを 2 倍にして、もう一度取ります**。波形の形やパルスの数が変わったら、前の速さでは足りていません。

## 速ければ速いほどよい、ではない

速さを 2 倍にすると、データも 2 倍になります。

- メモリーに貯める機材では、取れる時間が半分になります。
- パソコンへ流し続ける機材では、USB の転送が間に合わなくなります。同じ機材でも、使う線を減らすと速くできます。

何本の線を、どの速さで、どのくらいの時間取れるかは、機材で決まります。[測る道具の選び方](../choosing/README.ja.md)で説明しています。

## 次に見る所

- **遅すぎる記録が、どんな失敗に見えるか**: [取り込みが遅すぎて、信号が違う形に見える](../slow-sampling/README.ja.md)。読めないバスの例です。
- **オシロスコープの CSV で同じことが起こる例**: [保存した CSV を開いて、中身を読む](../scope-csv/README.ja.md)。
- **見つけたスパイクの原因**: [どのノイズ？](../noise/README.ja.md)

この 3 つの記録は、1 本の電圧を計算で作り、下の線は、その電圧を決まった間隔で測り直したものです。はじめの 2 つでは、ロジックアナライザーと同じように、High か Low だけを残しています。
