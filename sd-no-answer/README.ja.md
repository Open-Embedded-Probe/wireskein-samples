# SD カード: 認識されない

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![SD カード: 認識されない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sd-no-answer/sd-no-answer.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sd-no-answer/sd-no-answer.wireskein) ・ [sd-no-answer.wireskein](sd-no-answer.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

SD カードのモジュールをつないで動かすと、`Card Mount Failed` や `initialization failed!` と出ます。カードはパソコンでは普通に読めます。

この表示だけでは、カードが**何も答えていない**のか、**答えたけれど中身を読めなかった**のかが分かりません。直す場所はまったく違います。波形を見れば、すぐにどちらか決まります。

## はじめに: カードとのやり取り

SD カードは、4 本の線の **SPI** で使えます。

| 線 | 向き | 役割 | モジュールの印刷の例 |
|---|---|---|---|
| CS | マイコン → カード | Low の間だけ、カードが話を聞く | CS、SS |
| CLK | マイコン → カード | ビットの区切りを知らせる | SCK、CLK |
| MOSI | マイコン → カード | 命令 | MOSI、DI |
| MISO | カード → マイコン | 答え | MISO、DO |

SPI の基本は[SPI: フラッシュメモリーの読み書き](../spi-clean/README.ja.md)で説明しています。

電源を入れた後、マイコンは決まった順で命令を送ります。命令には番号が付いていて、`CMD0` は「最初の状態に戻って」という意味です。カードはどの命令にも、すぐ後の 8 バイトのうちに 1 バイトで答えます。

## 見るところ: 答えがない

- 最初の `ff` の並びは、カードを起こすためのクロックです。このとき CS は High です。
- その後、マイコンは `40 00 00 00 00 95` を 4 回送っています。これが `CMD0` です。
- **MISO は、ずっと High のままです**。カードは一度も答えていません。WireSkein は、答えのなかったコマンドを赤で示します（`×`）。

[![CMD0 の拡大。命令の後、MISO は High のまま](zoom.svg)](zoom.svg)

MISO が動かないときは、**ファイルの形式やプログラムの読み書きの部分を調べても直りません**。そこまで進んでいないからです。

## 比べる: 答えるカード

[![カードが答えている。命令が次へ進む](sd-answers.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sd-no-answer/sd-answers.wireskein)

正常なカードの始まりです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sd-no-answer/sd-answers.wireskein) ・ [sd-answers.wireskein](sd-answers.wireskein)）。

[![CMD0 の拡大。命令のすぐ後に、MISO に答えが出ている](answer-zoom.svg)](answer-zoom.svg)

- `CMD0` の後、MISO に `01` が出ています。「命令を待っている」という答えです。
- `CMD8` で、使う電圧が合うかを確かめます。
- `ACMD41` で、カードに動き始めてもらいます。カードの準備には時間がかかるので、1 回目は「まだ」（`not ready yet`）、2 回目で「できた」（`ready`）になっています。本物のカードでは、何十回も繰り返すことがあります。
- `CMD58` で、カードの種類を調べます。ここまで進めば、配線も電源も合っています。

## 直し方: MISO が動かないとき

1. **カードを奥まで差し込む**: カチッと止まる所まで入れます。
2. **MOSI と MISO を確かめる**: DI はカードの入力なのでマイコンの MOSI へ、DO はカードの出力なので MISO へつなぎます。逆につなぐと、この波形と同じに見えます。
3. **CS の端子番号を確かめる**: 命令の間、CS が Low になっているかを波形で見ます。High のままなら、プログラムの番号が違います。
4. **モジュールの電源を確かめる**: 5 V から 3.3 V を作る部品が載ったモジュールは、電源の端子に 3.3 V を入れると、カードに届く電圧が足りません。そのようなモジュールには 5 V を入れます。3.3 V をそのままカードにつなぐ小さなモジュールには、3.3 V を入れます。**カードに直接 5 V をつなぐと壊れます**。
5. **線を短くする、クロックを遅くする**: 線は 10 cm 以下にします。プログラムで速さを選べるなら、1 MHz から試します。
6. **ほかの SPI の部品を外してみる**: 同じ線に液晶などがつながっているなら、その CS を High にしておきます。別の部品も一緒に答えると、線の上でぶつかります。

## 直し方: MISO が動いているとき

カードは答えています。配線はほぼ合っているので、次を調べます。

- **ファイルの形式**: 多くのライブラリは FAT32 だけを読めます。64 GB 以上のカードは、買ったときは exFAT です。パソコンで FAT32 にします。中のファイルは消えるので、先に写しておきます。
- **`ACMD41` がいつまでも `not ready yet`**: カードの準備が終わりません。電源が弱いか、カードが壊れかけています。別のカードで試します。
- **始まりはうまくいくのに、読み書きで失敗する**: 始まりはゆっくり（0.4 MHz ほど）で、その後に速くなります。速くしたときだけ失敗するなら、線の長さが原因です。[長い配線でクロックが振動している](../spi-ringing/README.ja.md)を見てください。
