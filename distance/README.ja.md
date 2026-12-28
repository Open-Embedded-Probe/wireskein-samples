# 超音波センサー: 距離がときどき大きく飛ぶ

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![超音波センサー: 距離がときどき大きく飛ぶ](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/distance/distance.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/distance/distance.wireskein) ・ [distance.wireskein](distance.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

超音波の距離センサー（HC-SR04）で 4 回測りました。1、2、4 回目は 24.0、31.5、47.2 cm なのに、3 回目だけ 650 cm ほどになります。音が戻ってこなかったときの形です。

## 見るところ

[![1 回目の測定。TRIG の短いパルスの後、ECHO が 1.4 ms の間 High](zoom.svg)](zoom.svg)

- **TRIG の 10 µs のパルスで、1 回測ります**。センサーは音を出してから、ECHO を High にします。
- **ECHO が High の時間が、音の往復の時間です**。距離は「時間 × 343 m/s ÷ 2」で、cm なら µs を 58 で割ります。図の 1399 µs は 24.0 cm です。
- **3 回目の ECHO は 38 ms の間 High です**。58 で割ると約 655 cm ですが、このセンサーが測れるのは 4 m ほどまでです。これは距離ではなく、「何も戻らなかった」という合図です。WireSkein は橙の枠で示します。
- **ECHO は 5 V です**。TRIG は 3.3 V で足りますが、ECHO を 3.3 V のマイコンへ直接つなぐと、ピンを傷めることがあります（[電圧が高すぎる](../noise/README.ja.md#電圧が高すぎる)）。5 V を受けられるピンなら直接つなげます。データシートでの確かめ方も、そのページにあります。

## 直し方

- **約 25 ms より長いものは捨てる**: 4 m の往復は約 23 ms です。プログラムの待ち時間の上限（Arduino の `pulseIn` の 3 つ目の引数など）を 25000 µs ほどにすると、戻らなかったときは 0 になります。0 も距離として使わないでください。
- **3 回か 5 回測って、真ん中の値を使う**: 1 回だけの飛びは消えます。平均では消えません。
- **60 ms 以上あけて測る**: 早すぎると、前の音の残りを拾います。
- **音が戻りにくい相手か見る**: 布やスポンジ、斜めの面、細いものからは、近くても戻りません。
- **ECHO は抵抗 2 本で下げる**: 1 kΩ と 2 kΩ で、5 V が約 3.3 V になります。
- **毎回何も戻らない**: センサーの電源が 3.3 V だと動かない品があります。5 V を入れてください。
