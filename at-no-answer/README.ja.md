# AT コマンド: モジュールから返事がない

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [UART のしくみ](../uart-clean/README.ja.md#はじめに-uart-のしくみ)

[![AT コマンド: モジュールから返事がない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-no-answer.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-no-answer.wireskein) ・ [at-no-answer.wireskein](at-no-answer.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

Bluetooth モジュール HC-05 の設定を変えようとして、シリアルモニターから `AT` と打ちました。`OK` が返るはずなのに、**何も返りません**。`AT+VERSION?` も `AT+NAME?` も同じです。速度も配線も合っています。

足りないのは、コマンドの**終わりの印**です。モジュールは、続きが来るのをずっと待っています。

## はじめに: AT コマンドと改行

AT コマンドは、UART で文字を送って機器を設定するやり方です。もとは電話回線のモデムのもので、今も Bluetooth（HC-05）、Wi-Fi（ESP8266、ESP32 の AT ファームウェア）、携帯電話の回線のモジュール（SIM800 など）で使われています。

文字は 1 つずつ届くので、モジュールには、コマンドがどこで終わるのかがわかりません。`AT` の後に `+NAME?` が続くかもしれません。そこで、「ここで終わり」の印として、最後に**改行**を送ります。

| 名前 | 値 | 書き方 |
|---|---|---|
| CR（復帰） | `0x0D` | `\r` |
| LF（改行） | `0x0A` | `\n` |

多くのモジュールは、**CR と LF の両方**（`\r\n`）を待っています。どちらも画面には見えない文字なので、送っていなくても気づきにくいのです。

## 見るところ

- `TX` は、モジュールへ送る線です。0.8 秒おきに、短いかたまりが 3 つあります。拡大すると、2 つ目は `AT+VERSION?` の 11 文字です。文字は全部正しく読めています。
- **`?` の後に、何もありません。** 改行が送られていれば、最後に `\r` と `\n` が並びます。
- `RX` は、モジュールからの返事の線です。ずっと High のままです。返事が文字化けしているのではなく、**何も返していない**とわかります。
- WireSkein は、それぞれのコマンドに「AT コマンドの終わりに改行（CR LF）がない」と付けます。

[![2 つ目のコマンドの拡大。? で終わっている](zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-no-answer.wireskein)

## 比べる: 改行を付けたとき

[![改行を付けたとき。すぐに返事が来る](at-answered.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-answered.wireskein)

同じ `AT+VERSION?` に、`\r\n` を付けて送ったものです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/at-no-answer/at-answered.wireskein) ・ [at-answered.wireskein](at-answered.wireskein)）。4 ms ほどで、`+VERSION:2.0-20100601` と `OK` が返ってきます。

## 直し方

**Arduino IDE のシリアルモニターから送るとき**は、改行の設定を変えます。送信欄の横にある選択肢を「**CR および LF**」（*Both NL & CR*）にします。「改行なし」や「LF のみ」では、返事がないことがあります。

**プログラムから送るとき**は、`println()` を使うか、自分で付けます。

```cpp
Serial1.println("AT");        // 最後に \r\n が付く
Serial1.print("AT\r\n");      // これも同じ
```

`print("AT")` や `print("AT\n")` では足りません。

## 改行を付けても返事がないとき

- **速度が違います。** モジュールごとに決まっています。HC-05 は、AT コマンドを受けるモードでは 38400 baud、ふつうの通信では 9600 baud が最初の設定です。ESP8266 の AT ファームウェアは 115200 baud です。
- **AT コマンドを受けるモードに入っていません。** HC-05 は、基板のボタンを押しながら電源を入れます。LED が 2 秒おきのゆっくりした点滅になれば、入っています。
- **TX と RX が逆です。** モジュールの RX へは、こちらの TX をつなぎます。[TX どうしをつないでいる](../uart-tx-tx/README.ja.md)を見てください。
- **コマンドの間が短すぎます。** 前のコマンドの `OK` を待ってから、次を送ります。
- **HC-06 は改行を待ちません。** HC-05 と見た目がそっくりですが、送るのが止まってしばらくすると「終わり」とみなすので、改行を付けると逆に動かないものがあります。返事があれば、WireSkein はこの印を付けません。
