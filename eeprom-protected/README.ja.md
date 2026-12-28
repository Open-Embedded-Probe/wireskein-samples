# EEPROM: 書いたはずの値が、何度読んでも残っていない

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![EEPROM: 書いたはずの値が、何度読んでも残っていない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-protected/eeprom-protected.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-protected/eeprom-protected.wireskein) ・ [eeprom-protected.wireskein](eeprom-protected.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

EEPROM（24C32 など、電源を切っても消えないメモリー）に設定を書きました。エラーは出ません。ところが、いつ読んでも書く前の値のままです。新しい EEPROM なら、全部 255（`0xFF`）です。

I2C の通信は成功しています。EEPROM は、**書き込み禁止の状態なので、受け取ったデータを捨てています**。

## はじめに: 書き込みを止めるピン

EEPROM には、たいてい `WP`（Write Protect、書き込み禁止）というピンがあります。大事な設定を、プログラムの暴走などで消してしまわないためのものです。

| `WP` の電圧 | 読む | 書く |
|---|---|---|
| Low（GND） | できる | できる |
| High（電源の電圧） | できる | **できない** |

気をつけたいのは、High のときの断り方です。多くの部品は、アドレスにもデータにも、いつもどおり ACK を返します。そのうえで、最後のストップ（P）で何も書き込みません。`Wire.endTransmission()` は 0（成功）を返すので、**プログラムからは、書けたように見えます**。

## 見るところ

- 左の塊が書き込みです。場所 `0x0020` に `ssid=home;ch=06;` の 16 文字を送っています。全部のバイトに ACK が返っています。
- 右の塊は、同じ場所の読み出しです。返ってきたのは `ff` が 16 個で、書いた文字は 1 つもありません。WireSkein は 2 つを比べて、書き込みのほうに「書き込まれていない: 書き込みが無効（WP ピン）？」と付けます。
- いちばん下の `WP` の線が、ずっと High（3.3 V）です。これが原因です。
- もう 1 つの手がかりは、**書いた直後なのに、すぐ答えている**ことです。本当に書き込んだ EEPROM は、その後の数 ms（最大 5 ms ほど）は答えません（[書いた直後に読むと 255 になる](../eeprom-busy/README.ja.md)）。この波形では 1.5 ms 後の呼び出しに答えています。書き込みの処理を始めていないのです。

`WP` の線をつないでいなくても、読んだ値と、すぐ答えることの 2 つから見当がつきます。

## 比べる: 書けているとき

[![WP を GND につないだとき。書いた値が読める](eeprom-writable.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-protected/eeprom-writable.wireskein)

同じプログラムで、`WP` を GND につないだものです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-protected/eeprom-writable.wireskein) ・ [eeprom-writable.wireskein](eeprom-writable.wireskein)）。書いた後の 6 回の呼び出しには ACK が返らず、「書き込み中」です。終わってから読むと、書いた 16 文字がそのまま返ってきます。

## 直し方

- **`WP` を GND につなぎます**。モジュールなら、`WP` のジャンパーやはんだの接点がないかを見ます。
- **つながずに放っておかない**ようにします。中で Low に引かれていて書ける部品もありますが、何もつながないピンは、部品によっては周りの影響で High にも Low にもなります。
- テスターで `WP` のピンの電圧を測ります。0 V に近ければ、書けるはずです。
- 普段は禁止にして、書くときだけ許したいなら、`WP` をマイコンのピンにつなぎます。Low にして書き、**書き込みが終わってから** High に戻します。
- 書いた後は読み返して比べます。ACK だけでは、書けたかどうかはわかりません。

```cpp
digitalWrite(PIN_WP, LOW);        // 許す
writeSetting();
waitWritten();                    // ACK が返るまで聞く
digitalWrite(PIN_WP, HIGH);       // 禁止に戻す
```

`waitWritten()` の中身は、[書いた直後に読むと 255 になる](../eeprom-busy/README.ja.md#直し方-答えるまで聞く)にあります。

## 紛らわしいもの

- **少し後で読むと正しい**: 書き込み中に読んでいます。[書いた直後に読むと 255 になる](../eeprom-busy/README.ja.md)を見てください。
- **途中から先だけ違う**: [ページの境目](../eeprom-page/README.ja.md)を疑います。
- **データのバイトに NAK が返る**: 書き込み禁止のとき、アドレスには答え、データを断る部品もあります（ST の M24C シリーズなど。ピンの名前は `WC` です）。原因も直し方も同じです。
- **いつも同じ値しか書いていない**: 前と同じ値を書いて読み返しても、書けたかどうかは区別できません。違う値で試します。
- **上のほうの場所だけ書けない**: メモリーの一部だけを書き込み禁止にする部品もあります。データシートの *Write Protect* の所に範囲が書いてあります。
