# 押しボタン: 1 回押したのに何回も数える

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![押しボタン: 1 回押したのに何回も数える](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-bounce/button-bounce.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-bounce/button-bounce.wireskein) ・ [button-bounce.wireskein](button-bounce.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

押しボタンを 3 回押したのに、プログラムは 29 回と数えます。金属の接点は、閉じるときも開くときも数 ms の間はね返り、そのたびに線が動くためです。これを「ばたつき」（チャタリング）と言います。壊れているのではなく、どのボタンでも起こります。

ボタンは GND につながり、もう片方は 10 kΩ で 3.3 V に引き上げられています。押すと Low です。

## 見るところ

[![1 回目に押した瞬間の拡大。約 3 ms の間に何度も High へ戻る](zoom.svg)](zoom.svg)

- **全体の図では、押すたびに 1 回だけ Low になっているように見えます**。エッジを拡大すると、何回も動いています。
- **放すときにもばたつきます**。押したときだけ対策しても、放したときに「押した」と数えることがあります。
- **青い枠は、WireSkein が見つけたばたつきです**。枠の言葉が、それぞれの長さです。押した回数と最長の時間は「結果の要約」にも出ます。待ち時間は、この最長より長く取ります。

## 直し方

- **プログラムで待つ**: 変化を見つけたら 10〜20 ms 待ち、もう一度読んで同じなら 1 回と数えます。人が押す間隔は 100 ms ほどあるので、取りこぼしません。
- **決まった間隔で読む**: 5〜10 ms ごとに読み、3 回続けて同じなら変わったとみなします。割り込みは要りません。
- **割り込みで数えない**: ピンの変化の割り込みは、ばたつきのたびに入ります。使うなら、前の割り込みからの時間を見て、近すぎるものを捨てます。
- **回路で直す**: ボタンと並列に 0.1 µF を入れると、10 kΩ との組で約 1 ms の間の動きがなだらかになります。ばたつきがそれより長いボタンでは、プログラムの待ちも要ります。
- **ばたつきの長さはボタンごとに違い、古くなると延びます**。1 個で測った値ぎりぎりにはしないでください。
