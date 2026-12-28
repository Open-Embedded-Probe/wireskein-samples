# EEPROM: 書いた直後に読むと 255 になる

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![EEPROM: 書いた直後に読むと 255 になる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-busy/eeprom-busy.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-busy/eeprom-busy.wireskein) ・ [eeprom-busy.wireskein](eeprom-busy.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

EEPROM（24C32 など、電源を切っても消えないメモリー）に値を書き、確かめるためにすぐ読むと、255（`0xFF`）が返ります。ところが、少し後で読むと正しい値が入っています。書き込みを 2 回続けると、2 回目だけ消えていることもあります。

壊れているのではありません。EEPROM は、**書き込みの処理中は、呼ばれても答えません**。

## はじめに: 書き込みには時間がかかる

EEPROM への書き込みは、2 段階です。

1. **受け取る**: マイコンが送ったバイトを、いったん小さな置き場（バッファー）にためます。ここまでは I2C の速さです。
2. **焼き付ける**: ストップ（P）を受け取ると、ためたバイトをメモリーの本体に書き込みます。電気を小さな部屋に閉じ込める作業なので、時間がかかります。データシートには*書き込みサイクル時間*（`tWR`）として、**最大 5 ms**（古い部品では 10 ms）と書かれています。

2 の間、EEPROM は I2C の線を見ていません。アドレスを呼ばれても、ACK を返しません。5 ms は、マイコンにとっては長い時間です。すぐ次の行で読めば、必ずこの間に当たります。

## どうして 255 になるのか

Arduino の `Wire` で読むプログラムは、たいてい次の形です。

```cpp
Wire.beginTransmission(0x57);
Wire.write(0x00); Wire.write(0x10);   // 読みたい場所
Wire.endTransmission();               // 相手がいなければ 0 以外が返る
Wire.requestFrom(0x57, 1);            // 受け取れた数が返る
byte v = Wire.read();                 // 何も届いていなければ -1
```

相手が答えなければ、何も届きません。それでも `Wire.read()` は値を返します。「何もない」という意味の **-1** です。これを `byte` に入れると **255** になります。エラーの印が、普通の値に見えてしまうのです。

## 見るところ

- 左の塊が書き込みです。場所 `0x0010` に `level=42` の 8 文字を書いています。全部のバイトに ACK が返っています。
- そのすぐ後の短い 2 つが、直後の読み出しです。どちらも**アドレスに ACK がなく**、そこで終わっています。WireSkein は、書き込みの直後だと見て「書き込み中で応答なし」と付けます。
- 右の塊は、8 ms 後の読み出しです。同じアドレスに ACK が返り、`level=42` が読めています。書き込みは成功していました。

**同じ相手が、答えるときと答えないときがある**のが手がかりです。一度も答えないなら、アドレスの間違いか、つながっていません（[I2C: アドレスに誰も応えない](../i2c-nak/README.ja.md)）。

## 直し方: 答えるまで聞く

[![ACK が返るまで聞き直しているとき](eeprom-waited.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-busy/eeprom-waited.wireskein)

書いた後、ACK が返るまでアドレスを呼び続けたものです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-busy/eeprom-waited.wireskein) ・ [eeprom-waited.wireskein](eeprom-waited.wireskein)）。約 0.5 ms ごとに聞き、終わったらすぐ読んでいます。この方法を、データシートでは *Acknowledge polling* と呼びます。

```cpp
void waitWritten() {
  for (int i = 0; i < 20; i++) {       // 永遠には待たない
    Wire.beginTransmission(0x57);
    if (Wire.endTransmission() == 0) return;   // ACK が返った
    delayMicroseconds(500);
  }
}
```

- いちばん簡単なのは、書くたびに `delay(5);` を入れることです（部品のデータシートの `tWR` の最大に合わせます）。聞き直すほうが、終わりしだい先へ進めるので速くなります。
- ライブラリを使うなら、待つ処理が入っているかを確かめます。
- `endTransmission()` と `requestFrom()` の戻り値を見ます。**255 という値だけでは、本当に 255 が入っているのか、読めなかったのかを区別できません**。

## 紛らわしいもの

- **何度読んでも、どこを読んでも 255**: 一度も書いていない EEPROM は、全部 `0xFF` です。書いたのにこうなるなら、[書き込み禁止（`WP`）のピン](../eeprom-protected/README.ja.md)を疑います。
- **続けて書いたうちの、後のほうだけ消える**: 1 つ目を焼き付けている間に送った 2 つ目は、アドレスで断られています。直し方は同じです。
- **途中から先だけ違う**: [ページの境目](../eeprom-page/README.ja.md)を疑います。
- **FRAM**（FM24C など）は、使い方は EEPROM と同じですが、焼き付ける時間が要りません。待たなくても読めます。
