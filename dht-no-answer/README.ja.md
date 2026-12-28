# DHT11 / DHT22: センサーから応答がない

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![DHT11 / DHT22: センサーから応答がない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/dht-no-answer/dht-no-answer.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/dht-no-answer/dht-no-answer.wireskein) ・ [dht-no-answer.wireskein](dht-no-answer.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

プログラムが「Failed to read from DHT sensor」と言ったり、値が `nan` になったりします。プログラムは正しく問い合わせています。応答していないのは、センサーのほうです。

**やり取りのしくみ**: DHT11 と DHT22 は、1 本の線（DATA）で問い合わせと答えの両方をします。どちらも線を Low に引くだけで、High に戻すのはプルアップ抵抗です。マイコンが線を長く Low にすると問い合わせになり、手を離すと、センサーが同じ線で答えます。

## 見るところ

[![問い合わせの拡大。DATA が 20 ms だけ Low になり、あとは High のまま](zoom.svg)](zoom.svg)

- **DATA が 20 ms だけ Low になっている所が、問い合わせです**。DHT11 には 18 ms 以上、DHT22 には 1 ms 以上必要です。
- **そのあとは High のままです**。センサーがいれば、40 µs ほどのうちに 80 µs の Low を返し、続けて 40 ビットを送ります。ここでは 3 回とも何も来ません（赤い枠）。
- **線は High に戻っています**。GND への短絡はなく、プルアップも効いています（抵抗か、マイコンの内蔵プルアップ）。

## 直し方

- **センサーの端子で電源を測る**: 基板側ではなく、センサーの端の端子の間に 3.3 V か 5 V があるかを見ます。
- **端子の順番を確かめる**: センサー単体では、1 番が電源、2 番が DATA、3 番は使わず、4 番が GND です。3 端子の小さな基板では、作った会社によって順番が違います。横の印刷を読んでください。
- **プログラムの端子番号と合っているか確かめる**: この記録では問い合わせが見えているので、合っています。配線のセンサー側で測ると、問い合わせが届いているかも分かります。
- **4.7〜10 kΩ でプルアップする**: 小さな基板にはたいてい付いています。センサー単体には必要で、配線が長いときはなおさらです。
- **間を空ける**: 電源を入れてから応答するまで 1〜2 秒かかります。問い合わせの間隔は、DHT11 で 1 秒以上、DHT22 で 2 秒以上必要です。早すぎる問い合わせがあると、WireSkein がその場所に印を付けます。
- **別のセンサーで試す**: 一度でも逆につないだものは、壊れているかもしれません。
