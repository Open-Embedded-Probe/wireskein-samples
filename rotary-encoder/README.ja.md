# ロータリーエンコーダー: 数が合わない、逆に進む

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![ロータリーエンコーダー: 数が合わない、逆に進む](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rotary-encoder/rotary-encoder.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rotary-encoder/rotary-encoder.wireskein) ・ [rotary-encoder.wireskein](rotary-encoder.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

つまみ（KY-040 など）を 6 クリック回し、2 クリック戻しました。差し引き 4 クリックのはずですが、CLK が下がるたびに数えるプログラムは −5 と言います。つまみは正常です。接点のばたつき（チャタリング）を、プログラムが 1 回ずつ数えています。

CLK と DT は、それぞれ別の接点で GND につながります。どちらも 10 kΩ で 3.3 V に引き上げています。

## 見るところ

[![1 クリック分の拡大。CLK と DT が交互に変わり、変化のたびに細い線が並ぶ](zoom.svg)](zoom.svg)

- **1 クリックで、CLK と DT が交互に合わせて 4 回変わります**。どちらが先に変わるかで向きが分かります。最初の 6 クリックは CLK が先、最後の 2 クリックは DT が先です。
- **1 回の変化が、何回にもなっています**。最長で 0.7 ms ほど、線が行ったり来たりします（青い枠）。CLK が下がるのは 8 回のはずが、37 回あります。
- **ばたつきは、どちら向きにも数えられます**。このプログラムは CLK が下がったときの DT で向きを決めます。CLK が Low になるときのばたつきと、High に戻るときのばたつきでは DT が逆なので、数が逆へ進むことさえあります。
- **同時に動くのは 1 本だけです**。CLK がばたつく間、DT は動きません。正しい読み方はこれを利用します。WireSkein もそう読み、32 ステップ（片方へ 24、逆へ 8）と示します。

## 直し方

- **片方の変化ではなく、2 本の状態で数える**: 2 本のレベルの組（00、01、11、10）を見て、順番の次へ進んだら +1、前へ戻ったら −1 とします。ばたつきは +1 と −1 で打ち消し合い、何も残りません。4 で割るとクリック数です。
- **そのように数えるライブラリや回路を使う**: Arduino の `Encoder` ライブラリ、STM32 のタイマーのエンコーダーモード、ESP32 の PCNT が、この数え方です。
- **決まった間隔で読む方法でもかまいません**。手で回すつまみなら 1 ms ごとで足ります。
- **コンデンサーも効きます**。それぞれの線と GND の間に 0.01〜0.1 µF を入れると、ばたつきの多くがなだらかになります。
- **1 クリックで 2 や 4 ずつ進む**: 数は合っていて、クリックではなくステップを数えています。1 クリックが 4 ステップのものが多く、2 ステップのものもあります。
