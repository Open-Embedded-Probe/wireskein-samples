# I2C: SDA が Low のままで、バスが固まる

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [I2C のしくみ](../i2c-clean/README.ja.md#はじめに-i2c-のしくみ)

[![I2C: SDA が Low のままで、バスが固まる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-stuck/i2c-stuck.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-stuck/i2c-stuck.wireskein) ・ [i2c-stuck.wireskein](i2c-stuck.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

読み出しの途中でマイコンがリセットし、それ以降の I2C が全部失敗します（「バスが使用中」やタイムアウト）。マイコンをもう一度リセットしても直らず、電源を切ると直ります。

## 見るところ

- 読み出し（`0x48`、R）が 3 ビット目で止まっています。SCL は High になったままです。マイコンがバスから手を離したためです。
- **SDA は Low のままです**（WireSkein が自分で付けた枠）。クロックが止まったとき、部品はちょうど 0 を送っていて、次のクロックが来るまで先へ進みません。壊れてはいません。相手がリセットしたことを知らないだけです。
- SDA が Low の間は、誰もスタートを出せません。スタートは、SCL が High の間に SDA が**下がる**ことだからです。そのため、マイコンの I2C 回路は「バスが使用中」と言います。
- その後が直し方です（SCL の *9 clocks* のマーカー）。マスターが、SDA には触らずに SCL だけを動かします。部品は残りのビットを送り終え（`19`）、9 ビット目に ACK がないので手を離します。ストップ（P）を出すと、同じ読み出しがまた動きます。
- 部品がどこまで送っていたかは分かりませんが、9 回で必ず足ります。1 バイトと ACK の分です。

（絵に収めるため、ここでは止まっている時間を 0.25 ms にしています。実際は、誰かが何かするまで続きます。）

## よくある原因と対策

- マイコンだけがリセットされ、部品はされていない。ウォッチドッグ、デバッガー、プログラムの書き込み、リセットボタン、電源の一瞬の落ち込みなどです。**プログラムが始まるたびに**、I2C 回路を設定する前に、クロック 9 回とストップを出します。SCL はオープンドレインの出力、SDA は入力のままにします。
- 多くのライブラリに、そのための関数があります（*bus recovery*、*bus clear*、*unstick* など）。I2C の仕様書では *Bus clear* の項にあります。
- クロック 9 回で直らない部品のために、部品のリセット端子か電源を、マイコンから切れるようにしておきます。
- リセットがなくても、SCL のスパイクで同じことが起きます。部品が、マスターより 1 回多くクロックを数えてしまうためです（[スパイク](../i2c-spikes/README.ja.md)）。
- Low のままなのが **SCL** なら、クロックでは直りません。部品がクロックを引き延ばしたままか、どこかがショートしています。部品を 1 つずつ外して確かめます。
- 電源を入れた直後から SDA が Low なら、ショート、電源の来ていない部品、プルアップを確かめます。
