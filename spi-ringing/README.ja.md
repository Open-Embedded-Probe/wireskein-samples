# SPI: 長い配線でクロックが振動している

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![SPI: 長い配線でクロックが振動している](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-ringing/spi-ringing.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-ringing/spi-ringing.wireskein) ・ [spi-ringing.wireskein](spi-ringing.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常な見本](../spi-clean/README.ja.md)と同じマスターが、同じ部品に ID を聞いています。違うのは配線が長いことだけです。部品は答えず、MISO は High のままです。

クロックの立ち上がりが急なので、長い配線の先では電圧が行き過ぎて、戻ってきます。立ち上がるたびに、一瞬 1.5 V を下回ってから、もう一度上がります。部品はこれもクロックと数えるので、どのビットも 2 回ずつ読みます。

| | ビット | バイト |
|---|---|---|
| マスターが送る値 | 1001 1111 | `9F`（ID を聞くコマンド） |
| 部品が読む値 | 1100 0011 1111 1111 | `C3 FF`（知らないコマンド） |

[![クロック 1 つの拡大](zoom.svg)](zoom.svg)

WireSkein は、近すぎる縁を除いて読むので、マスターが送ったとおりのバイトと、クロックの本来の速さ（1 MHz）を出します。判定が「確定」ではなく「有力」なのは、この記録が短いためです（13 バイトで、ほとんどが 0）。

## 見るところ

- CLK のいちばん大きな揺れを、WireSkein が自分で見つけて枠で囲みます（*Ringing 2.58 V*）。ほかの変化でも同じように揺れています。
- クロックを 1 つ拡大します。**立ち上がった直後の落ち込みが、正常ならないものです**。しきい値が 1.5 V のロジックアナライザーや部品には、ここが幅 10 ns の Low に見えます。
- CLK のすぐ下のデジタルの線はきれいです。WireSkein は 2 つのしきい値（破線）の間に幅を持たせていて、落ち込みが下のしきい値まで届かないためです。この幅がもっと狭い部品は、たくさんあります。
- **見つけるには、速い取り込みが要ります**（この記録は 200 MS/s）。24 MS/s では、この細いパルスの大半が写らず、たまに写っても、ただの雑音に見えます。オシロスコープがあれば、いちばん確実です。
- データの線も振動していますが、害はありません。変わってから十分たって読まれるからです。

## よくある原因と直し方

- クロックに 22〜47 Ω の抵抗を直列に入れます。場所は**マスターの側**です。いちばん普通の直し方です。
- 配線を短くし、クロックのすぐ隣に GND の線を通します。GND の線が 1 本だけ遠くにあると、ひどくなります。
- 端子の駆動の強さや、変化の速さを下げます（ESP32 は `gpio_set_drive_capability`、STM32 は `OSPEEDR`）。
- **クロックを遅くしても直りません**。縁の急さは変わらず、振動の元は縁だからです。100 kHz まで下げても同じように失敗するなら、振動を疑います。
