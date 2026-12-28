# シフトレジスター（74HC595）: LED が 1 回前の形で光る

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![シフトレジスター（74HC595）: LED が 1 回前の形で光る](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/shift-register/shift-register.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/shift-register/shift-register.wireskein) ・ [shift-register.wireskein](shift-register.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

74HC595 で LED を 8 個つなぎ、光る場所を 1 つずつ動かしています。上の波形は正しい送り方です。同じ値を送っても、LATCH を動かす順番を間違えると、LED は 1 回前の形で光ります。

## はじめに: 74HC595 のしくみ

74HC595 は、マイコンのピン 3 本で出力を 8 本に増やす部品です。中に、8 ビットの入れ物が 2 つあります。

1. **シフトレジスター**: CLK が Low から High に上がるたびに、DATA の値を 1 ビット取り込み、中身を 1 つずつ奥へずらします。8 回で 8 ビットがそろいます。
2. **出力のレジスター**: LATCH が Low から High に上がった瞬間に、シフトレジスターの中身を写し取り、Q0〜Q7 のピンに出します。

入れ物が 2 つあるのは、ずらしている途中の値をピンに出さないためです。**LATCH を上げるまで、送った値は出力に現れません**。

| 線 | データシートでの名前 | 役割 |
|---|---|---|
| DATA | SER、DS | 送るビット |
| CLK | SRCLK、SHCP | 上がるエッジで 1 ビット取り込む |
| LATCH | RCLK、STCP | 上がるエッジで、そろった 8 ビットを出力に出す |
| Q1 | QB、Q1 | 出力の 2 番目。LED につながる |

これは SPI のモード 0 と同じ動きなので、マイコンの SPI の回路でも送れます。DATA が MOSI、CLK が SCK です。

## 見るところ（正しい波形）

- 送った値は `01`、`02`、`04`、`08`、`10` です。上の桁から順に送っています（MSB ファースト）。CLK が上がるときの DATA を左から読むと、`02` は 0、0、0、0、0、0、1、0 です。
- **LATCH のパルスは、8 ビットを送り終わった後にあります**。
- Q1 は、`02` を送った後の LATCH で High になり、`04` を送った後の LATCH で Low に戻ります。`02` は「Q1 だけ High」という意味なので、送った値と出力が合っています。
- LATCH は SPI の CS と違い、送っている間は動きません。WireSkein は、転送のたびに 1 回だけ出るパルスとして見つけ、線の名前の横に「ラッチ」と書きます。

## 間違えるとどうなるか

[![LATCH を先に動かしている](shift-late.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/shift-register/shift-late.wireskein)

こちらは、LATCH を動かしてから 8 ビットを送っています（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/shift-register/shift-late.wireskein) ・ [shift-late.wireskein](shift-late.wireskein)）。

- 送ったバイトは、正しい波形と全部同じです。DATA と CLK だけを見ていると、間違いに気づきません。
- LATCH が上がるとき、シフトレジスターに入っているのは**1 回前に送った値**です。Q1 は `02` を送った後ではなく、次の `04` を送る直前になって High になります。
- LED は 1 回遅れて光ります。電源を入れた直後の 1 回目は、でたらめな形になることもあります。シフトレジスターの最初の中身は決まっていないからです。

## よくある原因と対策

| 症状 | 確かめるところ |
|---|---|
| 1 回前の形で光る | LATCH を上げるのは、`shiftOut()` や SPI の送信が**終わった後**です。先に Low にし、送り、最後に High にします。SPI の割り込みや DMA で送るときは、送り終わりを待ってから上げます |
| 全体が 1 つずれて光る | CLK と LATCH を同じ線につないでいると、必ず 1 クロック遅れます。別のピンにするか、1 回余分に CLK を送ります |
| 並びが左右逆 | ビットの順番。最初に送ったビットが、一番奥の Q7 に入ります。`shiftOut()` なら `MSBFIRST` と `LSBFIRST` を入れ替えます |
| ときどきずれる、触ると変わる | CLK に細いパルスが乗っている（[SPI: クロックに余分なパルス](../spi-glitch/README.ja.md)と同じ）。部品の電源ピンのすぐ横に 0.1 µF のコンデンサーを付け、線を短くします |
| 何も光らない | OE（出力の許可）は GND、MR（SRCLR、リセット）は電源につなぎます。開いたままにすると動作が決まりません |
| 3.3 V のマイコンで不安定 | 74HC595 を 5 V で動かすと、High と読まれるのは 3.5 V からです。3.3 V では足りません。部品も 3.3 V で動かすか、2 V から High と読む 74HCT595 を使います |

何個もつなぐ（Q7' を次の DATA につなぐ）ときは、全部の分を送り終わってから、LATCH を 1 回だけ上げます。最初に送ったバイトが、一番遠い部品に入ります。
