# UART: TX どうしをつないでいる

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [UART のしくみ](../uart-clean/README.ja.md#はじめに-uart-のしくみ)

[![UART: TX どうしをつないでいる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-tx-tx/uart-tx-tx.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-tx-tx/uart-tx-tx.wireskein) ・ [uart-tx-tx.wireskein](uart-tx-tx.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常なテキスト](../uart-clean/README.ja.md)と同じ内容ですが、線の行き先が、相手の RX ではなく TX です。両端とも出力なので、送る側が Low に引いても、休んでいる相手が High に保とうとし、間の 1.3 V で止まります。入力が Low と読むのは 0.8 V 以下なので、**受信側からは High のまま動かず**、何も送られていないように見えます。図のいちばん下の `3.3V INPUT` が、その受信側から見た線です。

WireSkein は、電圧から 2 つの高さを見つけ、その間にしきい値（破線）を決めて、テキストを読みます。

## 見るところ

- **Low が、行の下まで下がっていません**。0 V 近くまで下がるはずが、1.26 V で止まっています。WireSkein も自分で見つけて、枠で囲みます（*Low is 1.26 V*）。
- ビットの形と幅は正しいので、ロジックアナライザーではしきい値しだいで見え方が変わります。1.5 V なら文字まで読め、1.2 V なら線が動きません。
- Low が途中で止まるのは、2 つの出力がぶつかっている印です。[電圧が足りない場合](../uart-low-voltage/README.ja.md)は逆で、Low は正しく、High が足りません。
- もう 1 本の、RX と RX をつないだ線には、出力が 1 つもありません。電圧が定まらず、ノイズが見えることもあります。

## よくある原因と対策

- TX と RX を交差させていない。**TX は相手の RX へ**、RX は相手の TX へつなぎます。2 本を入れ替えます。
- 表示がまぎらわしい。ピンの働きではなく、そこへつなぐ相手の線の名前を書いてあるモジュールもあります。線を外して電圧を測ります。休んでいる TX は電源の電圧に保たれていますが、RX は保たれていないか、弱く保たれているだけです。
- このまま放っておかないでください。Low のたびに、両方のピンに 50 mA ほど流れます。多くのピンの定格を超えています。配線を試す間、1 kΩ を直列に入れておくと、間違えても壊れません。
- **どの線でも**、同じ形なら原因は同じです。SPI の部品を 2 つ同時に選んでいる（MISO）、I2C のピンをプッシュプルの出力にしている、マイコンのピンが出力のままになっている、などです。
