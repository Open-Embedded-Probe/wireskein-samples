# SPI: SD カードをつなぐと、センサーの値がおかしくなる

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [SPI のしくみ](../spi-clean/README.ja.md)

[![SPI: SD カードをつなぐと、センサーの値がおかしくなる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-shared-miso/spi-shared-miso.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-shared-miso/spi-shared-miso.wireskein) ・ [spi-shared-miso.wireskein](spi-shared-miso.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

SPI の気圧センサー（BME280）は、1 つだけなら正しく読めます。同じ線に SD カードのモジュールをつなぐと、センサーが見つからなくなったり、値がでたらめになったりします。SD カードのほうは普通に使えます。

プログラムは間違っていません。**SD カードのモジュールが、呼ばれていない間も MISO を動かし続けている**のが原因です。

## はじめに: SPI の線は共有できる

SPI では、CLK、MOSI、MISO の 3 本を、いくつかの部品で共有できます。どの部品と話すかは、部品ごとに 1 本ずつある CS で決めます。

| 線 | 本数 | 動かすのは |
|---|---|---|
| CLK、MOSI | 全部の部品で 1 本ずつ | いつもマイコン |
| CS | 部品ごとに 1 本 | いつもマイコン |
| MISO | 全部の部品で 1 本 | **CS が Low の部品だけ** |

MISO だけは、動かす部品が入れ替わります。そのため、CS が High の部品には「**MISO から手を離す**」という決まりがあります。手を離すとは、High も Low も出さず、線に何もつないでいないのと同じ状態になることです。データシートには *high impedance*、*Hi-Z*、*tri-state* などと書いてあります。

この決まりを守らない部品が 1 つでもあると、ほかの部品の答えとぶつかります。

## 見るところ: Low が下がりきらない

この記録では、マイコンが先に SD カードと話し（`CS_SD` が Low）、その後でセンサーと話しています（`CS_BME` が Low）。MISO の Low の高さを比べてください。

- **SD カードが答える間**は、Low が 0 V まで下がっています。
- **センサーが答える間**は、Low が 1.26 V で止まっています。

[![センサーが答える間、MISO の Low は 1.26 V で止まっている](zoom.svg)](zoom.svg)

センサーが線を Low に引いている間も、SD カードのモジュールが High を出し続けています。2 つの出力が引っ張り合うので、電圧が途中で止まります。WireSkein はこの Low を自分で見つけて、枠で囲みます。読み取った内容の行には、どちらの部品のものかが CS の名前で付きます（`SPI MISO · CS_BME`）。

1.26 V は、3.3 V の部品にとって Low でも High でもない電圧です。多くのマイコンは、電源の 0.3 倍（約 1.0 V）以下を Low、0.7 倍（約 2.3 V）以上を High と読むと約束しています。その間の電圧をどう読むかは決まっていません。同じ配線でも、**ボードや温度によって、読めたり読めなかったり**します。

WireSkein は、電圧から見つけたしきい値で読むので、この記録でもセンサーの値を読めています。マイコンでも同じように読めるとは限りません。

## 比べる: 手を離すモジュール

[![Low はどちらの部品でも 0 V まで下がっている](spi-shared-good.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-shared-miso/spi-shared-good.wireskein)

同じやり取りを、MISO から手を離すモジュールで行ったものです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-shared-miso/spi-shared-good.wireskein) ・ [spi-shared-good.wireskein](spi-shared-good.wireskein)）。センサーが答える間も、Low は 0 V まで下がります。

## なぜ手を離さないのか

SD カードそのものは、CS が High になると手を離します。問題は、カードの手前にある部品です。

5 V のマイコンにもつなげるモジュールには、電圧を合わせるための IC（74LVC125 など）が載っています。この IC には「出力を止める」端子があります。安価なモジュールの中には、この端子が **GND につながったまま**のものがあります。すると IC は、CS に関係なくいつも MISO を動かします。

SD カードだけを使う間は、これでも困りません。別の部品を足したときに、初めて問題が出ます。

## 確かめ方

1. SD カードのモジュールから、**MISO の線だけを外します**。センサーが正しく読めるようになれば、このモジュールが原因です。
2. 波形で確かめるなら、両方の CS が High のときに、MISO を 10 kΩ の抵抗で GND につなぎます。**High のまま下がらなければ、手を離していない部品があります**。手を離していれば、0 V 近くまで下がります。モジュールに MISO のプルアップ抵抗が載っている場合は、途中の電圧になります。

## 直し方

上から順に、手軽で確実な方法です。

1. **SPI を分ける**: SPI が 2 つあるマイコン（ESP32、RP2040 など）なら、SD カードを別の SPI につなぎます。部品どうしがぶつかることがなくなります。
2. **モジュールを替える**: カードの端子をそのまま引き出しただけの、3.3 V 専用のモジュールなら、カードが自分で手を離します。3.3 V のマイコンなら、電圧を合わせる IC は要りません。5 V のマイコンには直接つなげません。
3. **MISO に抵抗を入れる**: SD カードのモジュールの MISO の端子と、共有する線の間に、1 kΩ を直列に入れます。センサーが Low に引くと、モジュールの出力は抵抗で弱められているので、センサーが勝ちます。Low は 0.1 V ほどまで下がります。その代わり、カードの答えの立ち上がりが遅くなるので、カードのクロックは数 MHz までにします。
4. **IC の配線を直す**: 「出力を止める」端子を GND から切り離し、カードの CS につなぎます。細かいはんだ付けが必要です。

**このまま使い続けないでください**。2 つの出力がぶつかっている間、50 mA ほどの電流が流れ、部品を傷めます。

## 似ているけれど違うもの

- **起動の直後だけセンサーが読めない**: センサーを読む前に、SD カードの CS を High にしていません。マイコンの起動直後、CS の端子はまだ出力になっていないので、カードが「呼ばれている」と思うことがあります。プログラムの最初で、**全部の CS を High にしてから**、SPI を使い始めます。
- **SD カードと話した直後の 1 回だけ、おかしな値になる**: SD カードは、CS が High になっただけでは手を離さず、次のクロックが来たときに離します。CS を High にした後、`ff` を 1 バイト送ります。多くのライブラリは、これを自動で行っています。
- **SD カードの初期化から失敗する**: [SD カード: 認識されない](../sd-no-answer/README.ja.md)を見てください。
- **Low が高いのがいつも同じ線で、相手が 1 つしかない**: 出力どうしを直接つないでいます。[UART: TX どうしをつないでいる](../uart-tx-tx/README.ja.md)と同じ形です。
