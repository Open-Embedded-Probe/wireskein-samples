# ステッピングモーター: 往復させると、位置が少しずつずれる

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![ステッピングモーター: 往復させると、位置が少しずつずれる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/stepper-dir/stepper-dir.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/stepper-dir/stepper-dir.wireskein) ・ [stepper-dir.wireskein](stepper-dir.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

ステッピングモーターで台を往復させています。10 ステップ進めて 10 ステップ戻せば、元の位置に戻るはずです。ところが、何十回も往復させると、止まる位置がずれています。一方向に回すだけなら、ずれません。

原因は、**向きの信号を変えてから最初のステップまでが短すぎる**ことです。

## はじめに: STEP と DIR

ステッピングモーターは、1 回の合図で決まった角度だけ回るモーターです。よくあるものは、200 回の合図でちょうど 1 回転します。マイコンの端子では電流が足りないので、間に**ドライバー**（A4988、DRV8825、TMC2209 など）を入れます。マイコンからドライバーへの線は 2 本です。

| 線 | 役割 |
|---|---|
| **STEP** | Low から High になるたびに、1 ステップ動く |
| **DIR** | 向き。High と Low で逆に回る |

モーターの位置をマイコンに知らせる線はありません。マイコンは、送ったステップの数を数えて、位置を**そう思っているだけ**です。ドライバーが 1 回でも違う受け取り方をすると、ずれたまま気づきません。

ドライバーは、**STEP が High になった瞬間の DIR** を見て、向きを決めます。その少し前から、DIR が変わらずに止まっている必要があります。この時間を**セットアップ時間**といいます。

## 見るところ

- STEP は、0.5 ms ごとのパルスです。10 回ずつ 3 つのまとまりがあり、DIR がまとまりごとに変わっています。
- 全体の図では、おかしな所は見えません。**DIR と STEP の数だけを見ると、正しいプログラムです**。

[![DIR が変わってから 0.2 µs で、STEP が High になっている](zoom.svg)](zoom.svg)

- 向きが変わる所を拡大すると、**DIR が変わってから 0.2 µs で STEP が High になっています**。
- このドライバーが DRV8825 なら、必要な時間は 0.65 µs です。足りないので、**最初の 1 ステップを、前の向きのまま受け取ることがあります**。
- WireSkein は、STEP と DIR という名前から 2 本の役割を見分けて、間が短い所を枠で示します。「結果の要約」の「バスに入っていない線」には、それぞれの向きに何ステップ送ったかも出ます。

1 ステップを逆に受け取ると、進むはずの 1 つが戻る 1 つになるので、**2 ステップ分ずれます**。毎回必ず起こるとは限りません。間に合う時と間に合わない時があり、往復を重ねるほど、ずれがたまります。

## なぜ起こるのか

次のプログラムは、AVR の Arduino（UNO など）では動いていたものです。

```cpp
digitalWrite(DIR_PIN, forward);
for (int i = 0; i < 10; i++) {
  digitalWrite(STEP_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(STEP_PIN, LOW);
  delayMicroseconds(500);
}
```

UNO の `digitalWrite()` は、1 回に数 µs かかります。何も書かなくても、DIR と STEP の間が自然に空いていました。**ESP32 などの速いマイコンでは、0.1〜0.2 µs しかかかりません**。マイコンを替えたら位置がずれるようになった、というときは、これを疑います。

## 必要な時間は、ドライバーで違う

| ドライバー | DIR を変えてから STEP まで | STEP が High の長さ |
|---|---|---|
| TMC2209 | 0.02 µs | 0.1 µs |
| A4988 | 0.2 µs | 1 µs |
| DRV8825 | 0.65 µs | 1.9 µs |
| DM542 など、ケース入りのもの | 5 µs | 2.5 µs |

ケース入りのドライバーは、入力に**フォトカプラー**（信号を光で伝えて、電気を切り離す部品）があります。安全ですが遅いので、長い時間が必要です。値は製品で違います。必ず説明書で確かめてください。

WireSkein は、DRV8825 の 0.65 µs より短い所を警告、5 µs より短い所を注意として示します。注意の方は、A4988 などの小さな基板なら問題ありません。

## 直し方

- **DIR を変えた後に待つ**: `delayMicroseconds(5)` を 1 行足します。ケース入りのドライバーなら 10 µs にします。向きを変えるのはたまにしかないので、遅くはなりません。
- **ステップの直後に DIR を変えない**: STEP が High になった後にも、DIR を保つ時間が要ります。長さは、多くのドライバーで上の表と同じくらいです。
- **ライブラリを使うとき**: DIR と STEP を続けて出すものがあります。ずれるなら、待つ時間の設定があるかを見て、この 2 本を記録して確かめます。

[![DIR が変わってから 6 µs 待っている記録](stepper-good.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/stepper-dir/stepper-good.wireskein)

待つ行を足した記録です（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/stepper-dir/stepper-good.wireskein) ・ [stepper-good.wireskein](stepper-good.wireskein)）。全体の図は同じに見えますが、枠が 1 つも出ません。

## この 2 本が正しいのにずれるとき

- **一方向に回すだけでもずれる**: 向きの問題ではありません。速すぎるか、急に速くしているので、モーターがついてこられていません。始めはゆっくり、少しずつ速くします（加速）。
- **半分の距離しか動かない、2 倍動く**: 1 ステップをさらに細かく分ける設定（マイクロステップ）が、プログラムと違います。
- **うなるだけで回らない**: モーターの線の組み合わせが違います。電流の設定が小さすぎるときも、こうなります。
- **STEP のパルスが短すぎる**: 上の表の右の列より短いと、ステップそのものが数えられません。
- **止まっている間にずれる**: ドライバーの電流を切っている（ENABLE）と、台の重さで動きます。
