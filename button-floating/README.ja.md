# 押しボタン: 押していないのに、押されたことになる

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![押しボタン: 押していないのに、押されたことになる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-floating/button-floating.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-floating/button-floating.wireskein) ・ [button-floating.wireskein](button-floating.wireskein) ・ [SVG](picture.svg) ・ [SVG（印刷用）](print.svg)

押しボタンを 1 つつなぎました。押すと反応しますが、**触っていないのに、何度も押されたことになります**。手を近づけると増えることもあります。ボタンを替えても同じです。

足りないのは、ボタンを押していないときの電圧を決める抵抗です。

## はじめに: ボタンは、線をつなぐだけの部品

ボタンは、押している間だけ 2 本の線をつなぐ部品です。電圧を出す部品ではありません。

この例では、片方を GND に、もう片方をマイコンの端子につないでいます。

| ボタン | 端子につながっているもの | 端子の電圧 |
|---|---|---|
| 押している | GND | 0 V（Low） |
| **押していない** | **何もない** | **決まらない** |

「押していなければ High」になりそうに思えますが、High にする部品がどこにもありません。どこにもつながっていない線を、**フローティング**（浮いている）といいます。

## 見るところ

- **150〜250 ms の間が、ボタンを押している所です**。0 V で、まっすぐです。
- **それ以外は、誰も触っていません**。電圧が 0 V と 3 V の間を、大きく行ったり来たりしています。
- 揺れは **20 ms ごと**に繰り返しています。1 秒に 50 回、家のコンセントの交流と同じです。壁の中や机の上の電線から、空中を通って入ってきます。60 Hz の地域では 16.7 ms ごとになります。
- WireSkein は、この揺れを自分で見つけて、枠に「フローティング？ 50 Hz の動き」と出します。
- プログラムから見ると、20 ms ごとに「押した」「放した」を繰り返しているのと同じです。

マイコンの入力には、電流がほとんど流れません。そのため、ごくわずかな電気でも電圧が大きく動きます。手を近づけると変わるのは、体も電線と同じように電気を受けているからです。

## 直し方

**押していないときの電圧を、抵抗で決めます**。

- **マイコンの中の抵抗を使う**: いちばん簡単です。部品は要りません。

```cpp
pinMode(BUTTON, INPUT_PULLUP);            // INPUT ではなく
bool pressed = digitalRead(BUTTON) == LOW;   // 押すと Low
```

- **抵抗を付ける**: 端子と 3.3 V の間に 10 kΩ を入れます。電圧を上へ引っ張るので、**プルアップ**といいます。線が長いとき、ノイズが多いときは、こちらの方が確実です。中の抵抗は 30〜50 kΩ ほどで、引っ張る力が弱いためです。

[![プルアップを付けた記録。押していない間は 3.3 V のまま](button-pulled.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-floating/button-pulled.wireskein)

`INPUT_PULLUP` にした記録です（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-floating/button-pulled.wireskein) ・ [button-pulled.wireskein](button-pulled.wireskein)）。押していない間は 3.3 V で、押している間だけ 0 V です。同じ揺れが入っていますが、抵抗が押さえているので、ほとんど見えません。

### ボタンの反対側が 3.3 V のとき

向きが逆になります。押すと High なので、押していないときに Low にする抵抗が要ります。端子と **GND** の間に 10 kΩ を入れます。これを**プルダウン**といいます。`INPUT_PULLUP` のままだと、押しても放しても High です。

| ボタンの反対側 | 要る抵抗 | 押すと |
|---|---|---|
| GND | プルアップ | Low |
| 3.3 V | プルダウン | High |

## `INPUT_PULLUP` にしても直らないとき

- **中に抵抗がない端子を使っている**: ESP32 の GPIO34、35、36、39 は、入力専用で、中の抵抗がありません。設定してもエラーにはならず、浮いたままです。外に 10 kΩ を付けるか、別の端子にします。
- **違う端子を読んでいる**: 基板に書かれた番号と、プログラムの番号が違うことがあります（ESP8266 の基板の `D1` は GPIO5 です）。使っていない端子は浮いているので、同じ症状になります。
- **ボタンの向きが違う**: 4 本足のボタンは、2 本ずつ中でつながっています。90 度回すと、押していなくてもつながったままになります。対角の 2 本を使えば、間違えません。
- **線が抜けかけている**: ブレッドボードの線を軽く動かして、波形が変わるかを見ます。
- **1 回押すと何回も数える**: これは別の問題です。[押しボタン: 1 回押したのに何回も数える](../button-bounce/README.ja.md)を見てください。

## ボタンでなくても起こる

入力なのに誰も電圧を決めていない線なら、どこでも同じです。

- 相手の基板の電源が切れている、またはまだ起動していないときの信号線。[UART に 0x00 が届く](../uart-break/README.ja.md)のも、これが元になることがあります。
- センサーの割り込みの出力のうち、Low にするだけで High は出さないもの（オープンドレイン）。データシートに open drain とあれば、プルアップが要ります。
- リセットやイネーブルの端子を、つながずに放っておいたとき。ときどき勝手に再起動します。

浮いた線の詳しいしくみは、[信号とは](../signal/README.ja.md)の「フローティング」にあります。
