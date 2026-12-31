# 取り込みが遅すぎて、信号が違う形に見える

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [サンプリング速度](../sampling-speed/README.ja.md)

[![取り込みが遅すぎる。クロックの幅がばらばらに見える](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/slow-sampling.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/slow-sampling.wireskein) ・ [slow-sampling.wireskein](slow-sampling.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

ロジックアナライザーで SPI の線を取りました。クロック（CLK）の幅がばらばらで、バスも見つかりません。配線が悪いように見えますが、**回路は正常です**。測る回数が足りないだけです。

## はじめに: 波形は、点をつないだもの

ロジックアナライザーもオシロスコープも、線をずっと見ているわけではありません。決まった間隔で電圧を測り、測った点をつないで波形にしています。1 秒に測る回数を**サンプリング速度**（サンプリングレート）といいます。単位は S/s（1 秒あたりのサンプル数）で、1 MS/s なら 1 秒に 100 万回、つまり 1 µs ごとに 1 回測ります。

**点と点の間で起きたことは、記録に残りません**。間に High へ上がって Low に戻ったパルスは、なかったことになります。

## 見るところ: 同じ信号を、3 つの速さで取る

どれも、フラッシュメモリーの番号を読む、同じやり取りです。クロックは 4 MHz なので、1 周期は 0.25 µs です。

### 5 MS/s: 1 周期に 1.25 回

いちばん上の図です。最初の命令の間に、クロックは本当は 32 回あります。この記録では **9 回**しか見えません。

- 測る間隔が 0.2 µs なので、0.125 µs しかない High や Low は、かなりの割合で飛ばされます。
- たまたま測った所だけがつながるので、**本当より遅く、幅が不ぞろいなクロック**が現れます。このような、実際にはない波形を**エイリアス**といいます。
- MOSI と MISO も形が違います。ここからデータを読むことはできません。

### 10 MS/s: 1 周期に 2.5 回

[![10 MS/s。クロックの数は合っているが、幅が不ぞろい](just-enough.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/just-enough.wireskein)

[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/just-enough.wireskein) ・ [just-enough.wireskein](just-enough.wireskein)

クロックは 32 回とも写っていて、中身も読めました。ただし、測った点が 1 回に 1 つか 2 つしかないので、幅は不ぞろいです。**余裕がまったくありません**。クロックの High と Low の長さが少し違うだけで、どこかのパルスが抜けます。WireSkein は、このような記録を読めても「`CLK too fast for 10 MS/s`」と注意し、必要な速さを示します。

### 50 MS/s: 1 周期に 12.5 回

[![50 MS/s。クロックの幅がそろっている](fast-enough.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/fast-enough.wireskein)

[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/fast-enough.wireskein) ・ [fast-enough.wireskein](fast-enough.wireskein)

幅がそろい、本当の形に近くなりました。データが、クロックのどのあたりで変わるかも分かります。

## どのくらいの速さにすればよいか

**見たい信号の 5〜10 倍**にします。5 倍が下の限度で、10 倍なら安心です。クロックのない信号では、1 ビットの間に 5〜10 回測れるようにします。

| 信号 | 最低（5 倍） | おすすめ（10 倍） |
|---|---|---|
| UART 115200 bps | 0.6 MS/s | 1.2 MS/s |
| I2C 100 kHz | 0.5 MS/s | 1 MS/s |
| I2C 400 kHz（High が短いので、速め） | 8 MS/s | 16 MS/s |
| SPI 1 MHz | 5 MS/s | 10 MS/s |
| SPI 8 MHz | 40 MS/s | 80 MS/s |
| CAN 500 kbps | 2.5 MS/s | 5 MS/s |
| RGB LED（WS2812B。High が短いので、速め） | 15 MS/s | 30 MS/s |

同じクロックを 1.25 倍から 25 倍まで 5 つの速さで取り、縦に並べて比べたものが、[サンプリング速度: 同じ信号を、違う速さで取ると](../sampling-speed/README.ja.md)にあります。

中身を読むだけなら、この速さで足ります。細いノイズや、データとクロックの時間差を調べたいときは、もっと速くします。

## 速くしすぎると困ること

速くするほど、データの量が増えます。

- メモリーに貯める機材では、**取れる時間が短くなります**。速さを 10 倍にすると、時間は 10 分の 1 です。
- パソコンに送りながら取る機材では、転送が間に合わず、途中で止まることがあります。

長い時間を取りたいときは、見たい信号に合わせて速さを下げます。遅いセンサーの線だけなら、1 MS/s で十分です。使わないチャンネルを外すと、同じ機材でも速くできることがあります。機材ごとの違いは、[測る道具の選び方](../choosing/README.ja.md)で説明しています。

## 遅すぎるかどうかの見分け方

- **速さを 2 倍にして、もう一度取る**: 波形の形やクロックの数が変わったら、前の記録は遅すぎました。変わらなければ足りています。これがいちばん確実です。
- **パルスの幅が、2 種類か 3 種類の決まった長さだけになる**: 拡大すると、幅がどれも測る間隔の 1 倍、2 倍、3 倍になっています。
- **WireSkein の表示を見る**: バスを読めない線には「サンプリングレートに対して速すぎます」と出ます。読めた場合も、余裕がなければ注意が出ます。

オシロスコープには、もう 1 つ気をつけることがあります。画面に長い時間を表示すると、サンプリング速度が自動で下がります。画面の隅に出ている速度を確かめてください。

## 似ているけれど違うもの

- **速くしても、幅が不ぞろいのまま**: 本当に不ぞろいです。マイコンが割り込みなどで途中で止まると、クロックの間隔が空きます。SPI や I2C では、間隔が空いても問題ありません。
- **速くすると、細いパルスが新しく見えてくる**: ノイズかもしれません。[どのノイズ？](../noise/README.ja.md)を見てください。
