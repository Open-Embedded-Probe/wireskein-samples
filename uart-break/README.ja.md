# UART: 相手の再起動で 0x00 が届く

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [UART のしくみ](../uart-clean/README.ja.md#はじめに-uart-のしくみ)

[![UART: 相手の再起動で 0x00 が届く](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-break/uart-break.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-break/uart-break.wireskein) ・ [uart-break.wireskein](uart-break.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

基板がテキストを 1 行送り、再起動して、もう 1 行送っています。受け側のターミナルには 2 行の間に、だれも送っていない文字が出ます。

```
temp=25.5
\x00boot v1.2
```

受け手は、この文字と一緒にフレーミングエラーを報告します。テキストには何も問題はありません。

## 見るところ

- TX が Low になり、1.2 ms の間そのままです。1 文字の中で Low が続くのは、最大でも 9 ビット、この速度なら 78 µs です。つまりこれは文字ではなく、**ブレーク**です。
- WireSkein が自分で見つけて、その線の波形に長さと一緒に書きます:「ブレーク 1.2 ms」。文字としては読みません。普通の受け手は、立ち下がりをスタートビットと見て 0 を 8 個読み、ストップビットがないことに気づきます。
- Low の間の電圧から、だれが下げているかの見当が付きます。ここでは 0 V です。ピンはだれも駆動しておらず、漏れ電流か抵抗で下がっています。

## よくある原因と対策

- マイコンの再起動、書き込み、スリープ。プログラムが設定するまで、TX のピンは入力のままです。**線にプルアップ抵抗（受け側に 10 kΩ）を付けると、待機のレベルに保てます**。付けないと、浮いた線が周りの影響で動き、意味のない文字がいくつも届くことがあります。
- 相手の電源が切れている、または配線が外れている。線は Low のまま戻りません。このとき WireSkein は、記録の終わりまでのブレークを「注意」として出します。
- わざと送っている。LIN と DMX512 は、メッセージをブレークで始めます。ブレークを待つブートローダーもあります（ターミナルソフトの「ブレーク送信」で送れます）。
- 受け側のプログラムでは、フレーミングエラーの付いた文字は捨て、`0x00` をメッセージの始まりと見なさないようにします。
