# MAX7219: LED マトリクスが光らない

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [SPI のしくみ](../spi-clean/README.ja.md#はじめに-spi-のしくみ)

[![MAX7219: LED マトリクスが光らない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-dark.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-dark.wireskein) ・ [max7219-dark.wireskein](max7219-dark.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

8×8 の LED マトリクスを、ドライバーの MAX7219 につないで、ハートの絵を送りました。配線は合っていて、プログラムも最後まで動いているのに、**LED が 1 つも光りません**。

絵のデータは、正しく届いています。ドライバーが**オフ（シャットダウン）のまま**なのです。

## はじめに: MAX7219 への命令

MAX7219 は、マイコンに代わって LED を光らせ続ける部品です。8 行×8 列の LED か、7 セグメントの数字 8 桁を受け持ちます。マイコンからは、SPI で 16 ビットずつ命令を送ります。前の 8 ビットが「どのレジスターか」、後の 8 ビットが「書く値」です。返事はありません。

| レジスター | 役割 | 値の例 |
|---|---|---|
| `01`〜`08` | 1 行目〜8 行目の LED（1 が点灯） | `66` = `.##..##.` |
| `09` | 数字の形に変換するか | `00`: しない（マトリクスはこれ） |
| `0A` | 明るさ | `00`〜`0F` |
| `0B` | 何行使うか | `07`: 8 行全部 |
| `0C` | **オンとオフ** | `00`: オフ、`01`: オン |
| `0F` | 点灯テスト | `00`: しない、`01`: 全部光らせる |

電源を入れた直後は、**オフ**です。オフの間も命令は受け取り、絵も覚えますが、LED には電気を流しません。`0C 01` を受け取ったときに、覚えている絵が光ります。

## 見るところ

- 命令は、CS が Low の間に 16 ビットずつ送られています。WireSkein は、1 つずつ意味を読みます（`8 digits`、`brightness 9/16`、`row 1: .##..##.` など）。
- 前半は準備です。点灯テストなし、8 行、変換なし、続いて 8 行を消し、最後に **`0C 00`（オフ）** です。Arduino の LedControl ライブラリは、始めるときにこの順で送り、**オフのまま**にします。
- 後半は、明るさと、ハートの絵の 8 行です。`#` をたどると、ハートの形が見えます。データは正しく届いています。
- `0C 01`（オン）が、どこにもありません。WireSkein は、オフのまま送った絵の全体を囲み、「MAX7219 がオフのまま」と付けます。

[![後半の拡大](zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-dark.wireskein)

## 比べる: オンにしたとき

[![オンにしてから絵を送った](max7219-lit.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-lit.wireskein)

途中に `0C 01` が 1 つ入っただけの違いです（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/max7219-dark/max7219-lit.wireskein) ・ [max7219-lit.wireskein](max7219-lit.wireskein)）。これでハートが光ります。

## 直し方

LedControl では、`setup()` で必ずオンにします。

```cpp
LedControl lc = LedControl(12, 11, 10, 1);   // DIN、CLK、CS、つないだ数

void setup() {
  lc.shutdown(0, false);    // 0 番目のドライバーをオンにする
  lc.setIntensity(0, 8);    // 明るさ
  lc.clearDisplay(0);
}
```

`shutdown(0, false)` は「シャットダウン**しない**」という意味です。`true` と間違えやすい所です。何枚もつないだときは、**1 枚ずつ全部**をオンにします。忘れた枚だけが光りません。

## オンにしても光らないとき

- **点灯テスト（`0F 01`）を送ってみます。** 絵や設定に関係なく全部の LED が光るので、「電源と配線の問題」か「命令の問題」かがわかります。試した後は `0F 00` に戻します。
- **DIN と DOUT を間違えています。** 基板の両側に似た端子が並んでいます。マイコンからの線は、`DIN` と書いてある側へつなぎます。
- **3.3 V のマイコンから、5 V の MAX7219 へつないでいます。** MAX7219 は 3.5 V 以上を High と読みます。3.3 V では足りません。動いたり動かなかったりします（[電圧が足りない](../noise/README.ja.md#電圧が足りない)）。
- **ときどき全部光ったまま、または消えたままになる**: ノイズで別の命令に化けています。電源の近くに 0.1 µF と 10 µF のコンデンサーを付けます。準備の命令を、ときどき送り直すのも手です。

## ほかの「オンにするまで光らない」部品

| 部品 | オンにする方法 |
|---|---|
| SSD1306、SH1106（小さな OLED） | `AF`（表示オン）を送る。SSD1306 の多くの基板では、先に `8D 14`（内蔵の昇圧回路をオン）も必要 |
| PCA9685（サーボや LED を 16 個） | `MODE1`（`0x00`）のスリープのビット（`0x10`）を 0 にする |
| HT16K33（I2C の LED 表示器） | `21`（発振を始める）と `81`（表示オン）を送る |

OLED で何も出ないときは、Adafruit のライブラリなら `display.display()` の呼び忘れも確かめます。`print()` はマイコンの中の絵を変えるだけで、`display()` を呼ぶまで OLED には送られません。
