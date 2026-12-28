# ときどきしか起きない失敗をつかまえる: 長く取る、トリガーで待つ

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [UART のしくみ](../uart-clean/README.ja.md)

[![ときどきしか起きない失敗をつかまえる: 長く取る、トリガーで待つ](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-fault.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-fault.wireskein) ・ [rare-fault.wireskein](rare-fault.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

センサーの基板が、1 秒に 1 回、`temp=25.5` のような 1 行を UART で送っています。ほとんどは正しく届きますが、**ときどき 1 行だけ壊れます**。波形を見ようとつないだときには、いつも正しく動いています。

ときどきしか起きない失敗は、直すのより、つかまえるほうが大変です。このページでは、24 秒の記録を使って、つかまえ方を 2 つ説明します。

## はじめに: なぜ、つかまらないのか

速いロジックアナライザーの多くは、測った値を中のメモリーに貯めます。取れるのは、ほんの一瞬です。たとえば 0.25 秒しか取れない道具で、24 秒に 1 回の失敗をねらって 1 回取ると、うまく入る確率は 0.25 ÷ 24 で、**約 1 %** です。

方法は 2 つあります。

1. **長く取る**: 失敗が起きるまで、ずっと記録します。後で、記録の中から探します。
2. **トリガーで待つ**: 「こうなったら」という条件を決めておき、その瞬間の前後だけを残します。

## 方法 1: 長く取る

いちばん上の図が、24 秒の全部です。`TXD` が UART、`MOTOR` が同じ装置のモーターを回す信号、`FAIL` が受け取る側のマイコンの出力です。`FAIL` は、読めない行が来たときに High になるようにしてあります。

- `TXD` には 1 秒に 1 回、行が並んでいます。
- 14.5 秒の所で、`FAIL` が 1 回だけ High になりました。**失敗したのはここです**。
- 橙色の枠は、WireSkein が見つけた細いパルス（*Thin pulse*）です。4 か所あります。どれも、**`MOTOR` が High になった瞬間**です。

失敗した所を拡大します。

[![失敗した行。文字の途中でモーターが回り始めた](zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-fault.wireskein)

`tem` まで送った所でモーターが回り始め、細いパルスがたくさん入りました。そこから先の文字は壊れ、ストップビットもおかしくなっています（*Bad stop bit*）。

では、ほかの 3 回はなぜ失敗しなかったのでしょうか。8.75 秒の所を見ます。

[![失敗しなかったとき。同じノイズだが、文字を送っていない](harmless.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-fault.wireskein)

同じように細いパルスが入っています。でも、**ちょうど何も送っていない時間でした**。壊れる文字がなかっただけです。

これで、原因が分かりました。モーターが回るたびにノイズが入り、**送っている最中に重なったときだけ失敗する**のです。1 行は 23 ms、ノイズは 9 ms くらい続きます。行は 1 秒に 1 回なので、重なるのはモーターが 30 回回るうちの 1 回くらいです。「ときどき」の正体は、2 つのことが偶然重なる確率でした。

長く取るよさは、ここにあります。**失敗していない所とも比べられます**。失敗した瞬間だけを見ても、「モーターが怪しい」とは思えても、ほかの 3 回にも同じノイズがあることは分かりません。

### どのくらい長く取れるか

速さを必要なだけに抑えると、とても長く取れます。4800 bps の UART なら、50 kS/s で足ります（[速さの決め方](../sampling-speed/README.ja.md#必要な速さの決め方)）。

| 見たい信号 | 速さ | 8 本で 1 時間の量 |
|---|---|---|
| UART 4800 bps | 50 kS/s | 180 MB |
| UART 115200 bps | 1.2 MS/s | 4.3 GB |
| I2C 400 kHz | 8 MS/s | 29 GB |

これは、パソコンへ送られてくる量です。止まっている時間の長い信号なら、保存するファイルはずっと小さくなります。上の 24 秒の記録は、電圧で 3 本取って 20 KB です。

長く取るには、パソコンへ**流し続けられる道具**が要ります（[流し続けるか、メモリーに貯めるか](../choosing/README.ja.md#流し続けるかメモリーに貯めるか)）。WireSkein のコマンドなら、次のように 10 分取れます。

```
wireskein capture --source 機材 --channels TXD=D0,MOTOR=D1,FAIL=D2 \
    --rate 50k --mode stream --duration 600s -o long.wireskein
```

`機材` の所には、`wireskein capture --list` に出る名前を書きます。`D0` などの線の名前は、機材によって違います。

## 方法 2: トリガーで待つ

何時間も待つときや、速くてメモリーにしか取れないときは、トリガーを使います。

[![FAIL が High になった瞬間の前後だけを残したもの](rare-trigger.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-trigger.wireskein)

[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rare-fault/rare-trigger.wireskein) ・ [rare-trigger.wireskein](rare-trigger.wireskein)

「`FAIL` が High になったら」という条件で、その前の 1.1 秒と、後の 0.1 秒だけを残したものです。右端のマーカーがトリガーの瞬間です。1 つ前の正しい行も入っているので、見比べられます。

### 「前」も残す

トリガーで大事なのは、**起きた瞬間より前を残す**ことです（プリトリガー）。失敗に気づくのは、いつも原因より後だからです。この例でも、`FAIL` が High になったのは、行が全部届いた後です。その瞬間から取り始めたら、壊れた行もモーターも写りません。

道具は、トリガーを待つ間も測り続け、古いものから捨てています。条件に当たったら、残っている分を「前」として保存します。

### 何を条件にするか

| 条件 | 使う場面 |
|---|---|
| 線が変わった（エッジ） | CS が下がった、リセットされた、ボタンが押された |
| 線がずっと止まっている | 固まった。1 秒ごとに来るはずの通信が来ない |
| パルスの幅 | 細すぎるパルス、長すぎる Low |
| 決まった値 | 特定のアドレスやバイトが流れた |
| **プログラムが出す合図** | 失敗の形が分からないとき |

いちばん使えるのは、最後の**合図**です。波形で失敗を見分けるのは難しくても、プログラムは、チェックサムが合わない、タイムアウトした、値がおかしい、と気づけます。余っているピンを 1 本、合図に使います。

```cpp
if (!parse(line)) {
  digitalWrite(PIN_FAIL, HIGH);   // ここでトリガー
  delay(300);
  digitalWrite(PIN_FAIL, LOW);
}
```

この例の `FAIL` も、この方法です。長く取るときにも、失敗した場所の目印になります。

流し続けられる道具なら、WireSkein がパソコンの側で条件を見張れます。次の例では、失敗が起きるたびに前後を 1 つずつ、最長 1 時間まで残します。

```
wireskein capture --source 機材 --channels TXD=D0,MOTOR=D1,FAIL=D2 --rate 50k \
    --soft-trigger 'FAIL=rise' --pretrigger 1s --post 100ms \
    --segments 0 --duration 3600s -o fail.wireskein
```

条件には、パルスの幅や UART の文字も書けます（[上手に取り込むには](https://github.com/open-embedded-probe/wireskein/blob/main/docs/capturing.ja.md) §5）。

## どちらを使うか

- **迷ったら、長く取ります**。条件を考えなくてよく、失敗していない所とも比べられます。
- **条件が書けて、待つ時間が長い**なら、トリガーにします。
- **何が起きているか分からないうちは、トリガーを細かく決めない**ようにします。「こう壊れるはず」という予想が外れると、いつまで待っても何も残りません。
- どちらでも、**関係のありそうな線を一緒に取ります**。この例は、`MOTOR` を取っていなければ、原因にたどり着けません。モーター、リレー、無線の送信、電源の電圧などです。

## この失敗の直し方

- 信号の線を、モーターの線から離します。短くし、GND の線と一緒に通します。
- モーターの端子の間に 0.1 µF のコンデンサーを付けます。ブラシから出るノイズが減ります。
- モーターの電源と GND を、マイコンのものと電源の所で分けます。
- 行にチェックサムを付け、合わなければ捨てて次を待ちます。ノイズを完全になくすことはできないので、**壊れても困らない作り**にしておくのが確実です。

くわしくは[どのノイズ？](../noise/README.ja.md)にあります。

## 補足

- 図の文字は、切り出した記録では `temp<25.5` と、1 文字だけ違って読めます。WireSkein は細いパルスを除いて読もうとするので、範囲が違うと、読める文字も少し変わります。受け取る側のマイコンは、もっと壊れた文字を受け取っています。
- この 2 つの記録は計算で作ったもので、同じ 24 秒から取り出しています。
