# RS-485: 送信の最後の 1 バイトが欠ける

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [UART のしくみ](../uart-clean/README.ja.md#はじめに-uart-のしくみ)

[![RS-485: 送信の最後の 1 バイトが欠ける](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rs485-early/rs485-early.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rs485-early/rs485-early.wireskein) ・ [rs485-early.wireskein](rs485-early.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

マイコンから RS-485 のセンサーに要求を送っても、答えが返りません。送ったバイトをプログラムで表示すると、全部正しく見えます。それでもタイムアウトになります。

センサーに届いているのは、**最後の 1 バイトが欠けた要求**です。

## はじめに: RS-485 と DE 端子

RS-485 は、2 本の線（A と B）の電圧の差で 0 と 1 を送る方式です。雑音に強く、1 km 以上の長い線でも使えます。流れる中身は [UART](../uart-clean/README.ja.md) と同じです。

2 本の線を全部の機器で共有するので、**送ってよいのは一度に 1 台だけ**です。そのため、マイコンと線の間に入る IC（トランシーバー。MAX485 など）には、切り替えの端子があります。

| 端子 | つなぐ先 | 役割 |
|---|---|---|
| DI | マイコンの TX | 送る内容 |
| **DE** | マイコンの出力の端子 | High の間だけ、IC が線に電圧を出す |
| RO | マイコンの RX | 受けた内容 |
| /RE | 普通は DE と一緒につなぐ | Low の間だけ受ける |

送る前に DE を High にし、**最後のビットまで送り終えてから** Low に戻します。戻すのが遅すぎても困ります。相手が答え始めたとき、2 台が同時に線へ出してしまうからです。

## 見るところ

この記録は、9600 bps の Modbus の要求です（[Modbus](../modbus-address/README.ja.md) の決まりで、「1 番の機器、レジスター 0 と 1 を読ませて」）。BUS は、線につながった別の機器が受ける内容です。

- TX には 8 バイトあります: `01 03 00 00 00 02 c4 0b`。
- **BUS には 7 バイトしかありません**。最後の `0b` がありません。
- DE が、8 バイト目の始まりで Low になっています。WireSkein はこれを自分で見つけて、赤い枠で示します。

[![DE が Low になった後も、TX は最後の 1 バイトを送っている。BUS には細いパルスだけが残る](zoom.svg)](zoom.svg)

- BUS に残った細いパルスは、欠けたバイトのスタートビットの始まりです。DE が Low になると、だれも線に電圧を出さないので、抵抗で High に戻ります。

最後の 2 バイトは、途中で壊れていないかを確かめるための値（CRC）です。それがそろわないので、センサーは要求を捨てます。壊れた要求には答えない決まりなので、エラーも返りません。

## 比べる: 正しい切り替え

[![DE は最後のビットの後で Low になり、その後にセンサーが答えている](rs485-answered.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rs485-early/rs485-answered.wireskein)

DE を最後のビットの後まで High にした記録です（[ブラウザで開く](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/rs485-early/rs485-answered.wireskein) ・ [rs485-answered.wireskein](rs485-answered.wireskein)）。BUS に 8 バイト全部があり、少し後にセンサーが答えています。

## なぜ早く戻してしまうのか

UART で送るとき、マイコンの中ではバイトが 2 つの場所を通ります。

1. **待つ場所**（送信バッファー）: 送る順番を待っています。
2. **送る場所**（シフトレジスター）: 1 ビットずつ線に出しています。

最後のバイトが 2 に移ると、1 は空になります。「バッファーが空」は「送り終えた」ではありません。**まだ 1 バイト分、9600 bps なら約 1 ms、送っている途中です**。

## 直し方

- **Arduino**: `Serial.write()` は、バイトを 1 に入れるとすぐに戻ります。DE を戻す前に `Serial.flush()` を呼ぶと、最後のビットまで待ちます。

```cpp
digitalWrite(DE, HIGH);
Serial1.write(request, 8);
Serial1.flush();            // 最後のビットまで待つ
digitalWrite(DE, LOW);
```

- **STM32 など**: 見るフラグは TXE（バッファーが空）ではなく **TC**（送信完了）です。割り込みや DMA で送るときも、終わりは TC で決めます。
- **ESP32、STM32 の多く**: UART の機能に、DE を自動で切り替えるものがあります。タイミングの間違いが起きないので、使えるなら使います（ESP32 では `UART_MODE_RS485_HALF_DUPLEX`）。
- **`delay()` で待つ**: 速度を変えると合わなくなります。長すぎると、答えの始まりとぶつかります。
- **DE の線がないモジュール**: TX の動きで自動で切り替えます。この問題は起こりません。

## 似ている症状

- BUS に 8 バイト全部があるのに答えがない: 番号や速度が違うか、A と B が逆です。[Modbus](../modbus-address/README.ja.md)のページを見てください。
- 答えの最初の 1 バイトが欠ける: DE を戻すのが遅すぎます。自分がまだ線に出しているか、受信が切れたままです。
