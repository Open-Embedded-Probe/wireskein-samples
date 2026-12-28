# EEPROM: 長いデータの途中から先が書けていない

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![EEPROM: 長いデータの途中から先が書けていない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-page/eeprom-page.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-page/eeprom-page.wireskein) ・ [eeprom-page.wireskein](eeprom-page.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

EEPROM に設定の文字列を書いて読み返すと、最初の 8 文字は正しいのに、その先が `0xFF` や前の内容のままです。短い文字列なら問題ありません。しかも、**書いた覚えのない場所の内容が変わっています**。

書き込みが**ページの境目**をまたいでいます。

## はじめに: EEPROM のページ

EEPROM は、1 回の書き込みで何バイトもまとめて受け取れます。ただし、まとめて書けるのは、**同じページの中だけ**です。ページは、メモリーを同じ大きさに区切ったものです。

| 部品 | 容量 | 1 ページ |
|---|---|---|
| 24C01、24C02 | 128、256 バイト | 8 バイト（16 バイトの品もある） |
| 24C04〜24C16 | 512〜2048 バイト | 16 バイト |
| 24C32、24C64 | 4、8 キロバイト | 32 バイト |
| 24C128、24C256 | 16、32 キロバイト | 64 バイト |
| 24C512 | 64 キロバイト | 128 バイト |

大きさはメーカーによって違うことがあるので、使う部品のデータシートで *Page write* を確かめてください。

24C32 なら、境目は 32（`0x20`）の倍数です。`0x0000`〜`0x001F` が 1 ページ目、`0x0020`〜`0x003F` が 2 ページ目です。

EEPROM は 1 バイト受け取るたびに、書く場所を 1 つ進めます。ところが、ページの最後まで来ると、次のページには進まず、**同じページの先頭に戻ります**。残りのバイトは、そこにあった内容を上書きします。エラーは出ず、ACK も普通に返ります。

## 見るところ

この記録では、24C32 の `0x0018` から、22 文字の `ssid=home;pass=secret;` を書いています。`0x0018` から 1 ページ目の終わりまでは 8 バイトしかありません。

| 送った文字 | 書きたかった場所 | 実際に書かれた場所 |
|---|---|---|
| `ssid=hom`（8 文字） | `0x0018`〜`0x001F` | `0x0018`〜`0x001F` |
| `e;pass=secret;`（14 文字） | `0x0020`〜`0x002D` | **`0x0000`〜`0x000D`** |

- 左の長い塊が書き込みです。**全部のバイトに ACK が返っています**。書いた時点では、失敗したことが分かりません。
- 右の塊が、5 ms 待ってからの読み出しです。最初の 8 バイトは書いたとおりで、その先は `ff` です。`0x0020` からは、一度も書かれていないからです。
- 読み出しでは、ページの境目で止まりません。`0x001F` の次は `0x0020` に進みます。戻るのは書き込みのときだけです。
- WireSkein は、書いた内容と読んだ内容を比べて、ページの大きさを割り出します。書き込みの所に「ページの終わりを過ぎた: 14 バイトが 0x0000 に書かれた」と付きます。

`0x0000` に別の設定を置いていれば、それも壊れています。**読み返した所だけでなく、同じページの先頭も**確かめてください。

## 直し方: 境目で分けて書く

[![境目で 2 回に分けて書いたとき](eeprom-paged.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-page/eeprom-paged.wireskein)

境目で 2 回に分けて書いたものです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/eeprom-page/eeprom-paged.wireskein) ・ [eeprom-paged.wireskein](eeprom-paged.wireskein)）。8 バイト書いて 5 ms 待ち、残りの 14 バイトを `0x0020` から書いています。読み返すと、22 文字が全部そろっています。

```cpp
const int PAGE = 32;                       // 24C32。部品に合わせる

void writeAll(uint16_t place, const uint8_t *data, int len) {
  while (len > 0) {
    int n = min(len, PAGE - place % PAGE);   // 境目までの残り
    n = min(n, 16);                        // Wire が 1 回に送れる数より小さく
    Wire.beginTransmission(0x57);
    Wire.write(place >> 8); Wire.write(place & 0xFF);
    Wire.write(data, n);
    Wire.endTransmission();
    delay(5);                              // 焼き付けを待つ
    place += n; data += n; len -= n;
  }
}
```

- `PAGE - place % PAGE` が、今の場所から境目までの残りのバイト数です。`0x0018`（24）なら 32 - 24 ＝ 8 です。
- 毎回 5 ms 待つのも忘れずに。待たないと、[次の書き込みが断られます](../eeprom-busy/README.ja.md)。
- 置き場所を自分で決められるなら、**設定ごとにページの先頭から置く**と、境目をまたぎません。
- 大きさが分からないときは、8 バイトずつ、8 の倍数の場所から書けば、どの部品でも安全です。

## 似ているけれど違うもの: Wire の 32 バイト

AVR の Arduino（Uno など）の `Wire` は、1 回に **32 バイト**までしか送れません。場所の 2 バイトも数に入るので、データは 30 バイトまでです。それより先は**線に出ません**。`Wire.write()` の戻り値が、頼んだ数より小さくなります。

波形で見分けられます。

- **ページの境目**: 送った文字は、最後まで線の上にあります。EEPROM の中で場所が戻っています。
- **Wire の上限**: 書き込みの塊が、途中の文字で終わっています。
