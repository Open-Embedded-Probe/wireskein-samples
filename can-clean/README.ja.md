# CAN: 正常なバスの 2 つのメッセージ

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![CAN: 正常なバスの 2 つのメッセージ](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-clean/can-clean.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-clean/can-clean.wireskein) ・ [can-clean.wireskein](can-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

500 kbit/s で、2 つのメッセージが交互に流れています。`0x120` の中身は `19 80`、`0x2a4` の中身は `01 f4 02 58` です。RX は、CAN トランシーバーがバスの状態をマイコンに渡すピンです。ロジックアナライザーの線は 1 本で足ります。

## 見るところ

- 何もないとき、線は **High（レセシブ）** です。最初の Low のビットからフレームが始まります。バスの 2 本の線 CANH と CANL は、Low（ドミナント）のビットで離れ、High のビットでほぼ同じ電圧になります。
- 開始のビットの後は、**ID（11 ビット）**、制御の 3 ビット、バイト数（4 ビット）、データ、**15 ビットの CRC** の順です。ID は宛先ではなく、何のメッセージかを表します。どのノードにも届きます。
- 同じビットが 5 つ続くと、送信側は反対のビットを 1 つ挟みます（*stuffed* のマーカー）。中身ではなく、受信側がタイミングを合わせるための変化です。そのため、正常なフレームの中で同じビットが 6 つ続くことはありません。
- *ACK* のマーカーの Low は、送信側が出したものではありません。**フレームを正しく受け取ったノードが、ここで線を Low にします。**[誰も応答しない場合](../can-no-ack/README.ja.md)と比べてください。
- フレームの最後は High が 7 ビット続きます。次のフレームまでは、さらに 3 ビット以上空きます。

## 自分のバスを測るとき

- トランシーバーの **RX** ピン（RXD、R と書かれることもあります）に当て、GND もつなぎます。TX では、自分のノードが送ったものしか見えません。
- ロジックアナライザーは CANH や CANL につながないでください。CANH は約 2.5〜3.5 V、CANL は約 2.5〜1.5 V の間で動くので、ロジックの入力では High と Low をうまく見分けられません。
- サンプリングはビットレートの 10 倍以上にします。500 kbit/s なら 5 MS/s 以上です。
