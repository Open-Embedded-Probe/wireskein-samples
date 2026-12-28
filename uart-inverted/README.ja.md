# UART: 上下が逆

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [UART のしくみ](../uart-clean/README.ja.md#はじめに-uart-のしくみ)

[![UART: 上下が逆](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-inverted/uart-inverted.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-inverted/uart-inverted.wireskein) ・ [uart-inverted.wireskein](uart-inverted.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常なテキスト](../uart-clean/README.ja.md)と同じ内容ですが、High と Low がすべて逆です。何もないときが Low で、1 が Low です。WireSkein は、バイトの間の休みから線の向きを判断して読みます。一般的な UART の入力では、意味のない文字になるか、何も受け取れません。

| 送った内容 | 一般的な受け手が読む内容 |
|---|---|
| `temp=25.5\r\n` | `QS\xd2T\x9b\x95\xa3\x95\xe5\xeb\x00` |

## 見るところ

- 何も送っていない所が **Low** です。ここを見るだけでわかります。ロジックレベルの UART は、休みのとき High です。
- パルスの幅は 1 ビット 8.7 µs で、合っています。速度の問題ではないので、ほかの速度を試しても直りません。

## よくある原因と対策

- 信号が RS-232 である（D サブ 9 ピン、古い計測器、GPS マウスなど）。RS-232 では、1 が負の電圧、0 が正の電圧です。MAX3232 のような受信 IC を通すと、向きが戻り、ロジックレベルになります。**本物の RS-232 は ±5 V 以上、最大 ±15 V です。ロジック入力やロジックアナライザーに直接つながないでください**。電圧の上限を大きく超え、[ピンが壊れます](../noise/README.ja.md#電圧が高すぎる)。
- 途中に反転が 1 つ余分に入っている。レベル変換に使ったトランジスターや、フォトカプラーなど。
- 部品が、もともと反転で出す仕様である（ラジコン受信機の S.BUS、「TTL 反転」の設定があるセンサーなど）。入力を反転する設定を持つ UART も多くあります。
