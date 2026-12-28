# ADS1115: 2 つの入力の値が入れ替わる、1 回前の値が出る

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![ADS1115: 2 つの入力の値が入れ替わる、1 回前の値が出る](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-early.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-early.wireskein) ・ [ads-early.wireskein](ads-early.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

ADS1115 は、電圧を測って I2C で数を返す部品（A/D コンバーター）です。入力が 4 つあります。AIN0 に 3.30 V、AIN1 に 0.82 V をつないで順番に測ると、**AIN0 が 0.82 V、AIN1 が 3.30 V** と出ました。配線は合っています。

入力を 1 つしか使っていないときは、もっと気づきにくい形で出ます。値は正しそうなのに、いつも 1 回前の測定です。

原因は、**測り終わる前に読んでいる**ことです。

## はじめに: 測るには時間がかかる

ADS1115 を 1 回ずつ使うときの手順は、3 段階です。

1. **頼む**: 設定の置き場（レジスター `0x01`）に、どの入力を、どの範囲で測るかを書きます。同時に「測り始め」の印を付けます。
2. **待つ**: 部品が測ります。1 回にかかる時間は、設定の中の*データレート*（1 秒に何回測るか）で決まります。
3. **読む**: 結果の置き場（レジスター `0x00`）を読みます。

最初の設定は 1 秒に 128 回なので、1 回は 1 ÷ 128 = **約 7.8 ms** です。データシートでは、この時間に ±10 % の幅があります。

2 の途中で結果の置き場を読んでも、エラーにはなりません。新しい結果はまだないので、**前の測定の結果がそのまま返ります**。前の測定が別の入力なら、その入力の電圧です。

## どうして値が入れ替わるのか

AIN0 と AIN1 を交互に測り、毎回早く読みすぎると、こうなります。

| 頼んだ入力 | 部品が測っているもの | 返ってきた値 |
|---|---|---|
| AIN0 | AIN0 | 前の結果（AIN1 の 0.82 V） |
| AIN1 | AIN1 | 前の結果（AIN0 の 3.30 V） |
| AIN0 | AIN0 | 前の結果（AIN1 の 0.82 V） |

いつも 1 回分ずれるので、2 つの入力なら、きれいに入れ替わって見えます。

## 見るところ

- 左の塊が「AIN1 を測って」という設定の書き込みです。
- 右の塊が、結果の読み出しです。間は **1.17 ms** しかありません。WireSkein は、設定のデータレートから必要な時間を出して、「測定が終わる前の読み出し: 待ったのは 1.17 ms、必要なのは 7.81 ms」と付けます。

[![読み出しの所を拡大](read.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-early.wireskein)

読み出しを拡大しました。AIN1（0.82 V）を頼んだのに、返ってきたのは 3.30150 V です。ひとつ前に測った AIN0 の値です。部品は「まだです」とは言いません。**波形の上では、正しい読み出しと区別がつかない**ので、時間を見る必要があります。

## 比べる: 測り終わるまで待つ

[![測り終わったかを聞いてから読むとき](ads-waited.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-waited.wireskein)

こちらは、設定のレジスターを約 2 ms ごとに読んで、測り終わったかを聞いています（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/ads-early/ads-waited.wireskein) ・ [ads-waited.wireskein](ads-waited.wireskein)）。いちばん上のビット（`OS`）が、測っている間は 0、終わると 1 になります。4 回目で 1 になったので、結果を読みました。AIN0 は 3.30 V、AIN1 は 0.82 V と、正しく出ています。

## 直し方

- **ライブラリの部品の名前を合わせます**。よく似た ADS1015 は、同じ設定の数で 1 秒に 1600 回測り、1 回が 1 ms もかかりません。プログラムで ADS1015 を選んだまま ADS1115 をつなぐと、待つ時間が足りなくなることがあります。
- **聞いてから読みます**。設定のレジスターの `OS` が 1 になるまで待つのが確実です。
- **時間で待つなら、余裕を見ます**。128 回/秒なら 9 ms 以上です。データレートを変えたら、待つ時間も変えます。
- **もっと速く測りたいなら、データレートを上げます**。860 回/秒にすると、1 回は約 1.2 ms です。その代わり、値のばらつきは大きくなります。
- 入力が 1 つなら、*連続モード*（測り続ける設定）も使えます。いつ読んでも、最後に終わった測定の値です。入力を切り替えた直後は、やはり 1 回分待ちます。

```cpp
// 設定を書いた後
do {
  Wire.beginTransmission(0x48);
  Wire.write(0x01);                    // 設定のレジスター
  Wire.endTransmission();
  Wire.requestFrom(0x48, 2);
  hi = Wire.read(); Wire.read();
} while (!(hi & 0x80));                // OS が 1 になるまで
// ここで 0x00 を読む
```

実際のプログラムでは、線が外れたときに止まらないように、回数の上限も付けます。

## 紛らわしいもの

- **最初の 1 回だけおかしい**: 電源を入れた直後の結果の置き場は 0 です。最初に早く読むと 0 V と出ます。原因は同じです。
- **どの入力も同じ値になる**: 入力の指定が変わっていないか、入力の線がつながっていません。設定の書き込みに、頼んだ入力の名前が出ているかを見ます。
- **値が入れ替わらず、少しだけ違う**: 測る範囲や、電源と GND のノイズのほうを見ます（[どのノイズ？](../noise/README.ja.md)）。
- **ほかのセンサーでも同じことが起きます**。温湿度や気圧のセンサーにも、頼んでから測り終わるまでの時間があります。早く読むと、前の値か、NAK が返ります。
