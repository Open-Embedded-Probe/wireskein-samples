# オシロスコープ: 保存した CSV を開いて、中身を読む

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [UART のしくみ](../uart-clean/README.ja.md)

[![オシロスコープ: 保存した CSV を開いて、中身を読む](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/scope-csv/scope-memory.csv)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/scope-csv/scope-memory.csv) ・ [scope-memory.csv](scope-memory.csv) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

オシロスコープで見た UART の信号を CSV で保存し、WireSkein で開いたところです。オシロスコープにプロトコルを読む機能がなくても、保存したファイルから文字を読めます。

ただし、保存のしかたを間違えると読めません。このページには、同じ信号を 2 通りに保存したファイルがあります。

## はじめに: CSV に入っているもの

CSV は、数字をコンマで区切っただけの文字のファイルです。オシロスコープの CSV は、1 行が 1 回の測定で、時刻と電圧が並んでいます。

```
Time(s),CH1(V)
0.000000e+00,3.353
1.000000e-06,3.221
2.000000e-06,3.300
```

この例では、1 行ごとに時刻が 1 µs（`1.000000e-06` 秒）進みます。1 µs に 1 回、つまり 1 秒に 100 万回（1 MS/s）測った記録です。線の名前や単位の書き方はメーカーごとに違いますが、WireSkein は中身を見て判断します。

## 開き方

1. オシロスコープの保存のメニューで、形式を **CSV** にします。
2. 保存する範囲を選ぶ項目があれば、画面ではなく**メモリー全体**にします（「メモリ長」「Memory」「All」など、名前は機種で違います）。理由は下で説明します。
3. USB メモリーなどでパソコンに移し、WireSkein のウィンドウにドロップします。[ブラウザ版](https://open-embedded-probe.github.io/wireskein/)でもかまいません。ファイルは外へ送られません。

開くと、WireSkein が電圧から High と Low の境（しきい値。破線）を決め、デジタルの線を作り、バスを探します。上の画像の `t`、`e`、`m`、`p` は、こうして読んだ文字です。

## 画面の点だけを保存すると、読めない

[![画面の点だけを保存したもの](scope-screen.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/scope-csv/scope-screen.csv)

同じ信号を、「画面の点」で保存したものです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/scope-csv/scope-screen.csv) ・ [scope-screen.csv](scope-screen.csv)）。

- 画面の横の点は 1200 個ほどしかありません。画面全体が 6 ms なら、点の間隔は 6 ms ÷ 1200 = **5 µs** です。
- UART の 115200 bps では、1 ビットの長さは 1 秒 ÷ 115200 = **8.7 µs** です。1 ビットに 2 点も入りません。
- 上がる途中や下がる途中の点が多く、山の幅もばらばらに見えます。本当の信号がこうなのではなく、**測った点が足りない**だけです。

オシロスコープの画面ではきれいに見えていても、保存されるのはこの点だけです。WireSkein は、変化がほとんど 3 点以内で続いていることから、バスとは読まず、「もっと速く取り込んでください」と出します。

## 必要な点の数

**1 ビットに 5 点以上**を目安にします。10 点あれば安心です。

| 信号 | 1 ビット（1 クロック）の長さ | 5 点以上にする間隔 | 6 ms を保存するときの点の数 |
|---|---|---|---|
| UART 9600 bps | 104 µs | 20 µs 以下 | 300 以上 |
| UART 115200 bps | 8.7 µs | 1.7 µs 以下 | 3,500 以上 |
| I2C 100 kHz | 10 µs | 2 µs 以下 | 3,000 以上 |
| I2C 400 kHz（High が短いので、細かめ） | 2.5 µs | 0.25 µs 以下 | 24,000 以上 |
| SPI 1 MHz | 1 µs | 0.2 µs 以下 | 30,000 以上 |

点が足りないときは、次のどれかで直します。

- **メモリー全体を保存する**: オシロスコープの中には、画面よりずっと多くの点があります。
- **メモリー長を長くする**: 取り込みの設定（Acquire）で選べます。長くすると、同じ時間を細かく測れます。
- **横の目盛りを小さくする**: 画面に入る時間が短くなり、点の間隔も短くなります。見たい所だけを取ります。

「足りないかどうか」は、CSV の時刻の列でわかります。隣り合う 2 行の差が、点の間隔です。

## 一緒に保存する線

- **I2C は SCL と SDA、SPI は CLK とデータの両方**が要ります。片方だけでは読めません。2 チャンネルを同じファイルに保存するか、チャンネルごとのファイルを一緒に開きます。
- 取り始めは、データが始まる前の、線が休んでいる所からにします。途中から始まると、最初の文字の区切りがわかりません。
- 縦の目盛りは、信号が画面の半分より大きくなるようにします。小さすぎると、電圧の段が粗くなり、ノイズとの差がなくなります。
