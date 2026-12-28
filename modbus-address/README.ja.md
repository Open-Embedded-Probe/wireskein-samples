# Modbus: レジスターの番号が 1 つずれている

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [UART のしくみ](../uart-clean/README.ja.md#はじめに-uart-のしくみ)

[![Modbus: レジスターの番号が 1 つずれている](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/modbus-address/modbus-address.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/modbus-address/modbus-address.wireskein) ・ [modbus-address.wireskein](modbus-address.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

Modbus RTU のセンサーです（9600 bps）。Modbus は、工場や設備の機器で広く使われる通信の決まりです。マイコンなどの親が番号（ユニット番号）で機器を呼び、機器が答えます。値は、番号の付いた入れ物（**レジスター**）に入っています。中身は [UART](../uart-clean/README.ja.md) で、遠くまで送るために、**RS-485** という 2 本の線の差で送る方式に変えて流します。変換する IC がトランシーバーです。

RS-485 のトランシーバーを通した後の RX ピンで測っているので、要求と応答の両方が見えます。センサーには保持レジスターが 10 個あり、説明書では **40001〜40010** と書かれています。

| | 線を流れた内容 |
|---|---|
| 要求 | `unit 1: read holding registers 0 to 1` |
| 応答 | `unit 1: holding registers 0 to 1 = 255, 482`（25.5 °C と 48.2 %） |
| 要求 | `unit 1: read holding register 10` |
| 応答 | `unit 1: error 2, illegal data address` |
| 要求 | `unit 1: read holding register 9` |
| 応答 | `unit 1: holding register 9 = 1` |

プログラムは 40010 を読むつもりで、10 を送りました。**線に流す番号は 0 から数えます**。40010 の番号は 9 です。番号 10 のレジスターはないので、センサーはエラーを返しています。

[![断られた要求と、その応答](refused.svg)](refused.svg)

## 見るところ

- バイトの下に、メッセージの意味が言葉で出ます。エラーの応答には印が付きます（「断られた: そのアドレスはない」）。
- エラーの応答は 2 バイト目が `83` です。要求されたファンクション `03` の、いちばん上のビットを 1 にした値です。その次のバイトが理由を表します。
- 要求から応答までの間は、センサーが処理している時間です。メッセージとメッセージの間は、3.5 文字分以上（9600 bps なら約 3.6 ms）空ける決まりです。

## よくある原因と直し方

- 説明書の番号から最初の桁を除き、1 を引きます。40001 は 0、40010 は 9 です。最初の桁はレジスターの種類で（4: 保持レジスター、3: 入力レジスター、1: 接点入力、0: コイル）、線には流れません。種類はファンクションで決まります。
- 線に流す番号をそのまま載せた説明書もあります。1 を引く処理をライブラリが済ませることもあります。値の分かっているレジスターを読んで確かめてください。
- エラーにならないことも多くあります。1 つ先のレジスターがあれば、その値が返るためです。このときは、正しい数字なのに別の項目の値になります。
- 応答がまったくないときは、原因が別にあります。ユニット番号、速度、パリティ（出荷時の設定が **8E1** の機器が多い）、A と B の入れ替わりを確かめてください。
- エラー 1 は、そのファンクションに対応していないという意味です。3 が断られるなら 4（入力レジスター）を試してください。
- ある数より多くのレジスターをまとめて要求すると、全部が断られます。数を減らしてください。
