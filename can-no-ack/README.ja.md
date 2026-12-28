# CAN: 誰も応答しない

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [CAN のしくみ](../can-clean/README.ja.md#はじめに-can-のしくみ)

[![CAN: 誰も応答しない](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-no-ack/can-no-ack.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/can-no-ack/can-no-ack.wireskein) ・ [can-no-ack.wireskein](can-no-ack.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

**実機の記録**です。ESP32-P4 の CAN コントローラーを 1 台だけで（TX と RX を 1 本の線にまとめ、トランシーバーなしで）動かし、500 kbit/s でメッセージを 1 つ（`0x123`、中身は `01 02`）送らせました。初めて CAN を試したときによく見る波形で、同じフレームが止まらずに繰り返されます。

## 見るところ

- マーカーの先頭の 1 ビットが ACK の場所で、線は High のままです。フレームを受け取ったノードがあれば、ここで Low にします。[正常なバス](../can-clean/README.ja.md)と比べてください。
- 送信側はすぐに気づき、線を 6 ビットの間 Low にします。これがエラーフラグ（*error flag*）です。そして、前の送信を始めてから 146 µs 後に、同じフレームを送り直します。
- **フレームそのものは正常です。** ID もデータも CRC も合っています。つまり、送信側のプログラムもビットレートもピンも働いています。足りないのは相手です。

[![17 回目から間隔が広がる](passive.svg)](passive.svg)

- 16 回送ると、エラーフラグが見えなくなり、間隔が 162 µs に広がります。失敗するたびに、送信側のエラーカウンターが 8 ずつ増えます。128 になると*エラーパッシブ*という状態に変わります。この状態では、エラーフラグで線を Low にせず、次に送るまで 8 ビット余計に待ちます。
- この後もずっと続きます。ACK がないだけならカウンターはここで止まるので、*バスオフ*（送信の停止）にはなりません。

## よくある原因と対策

- **相手のノードがない**、または電源が入っていない。CAN には 2 台必要です。プログラムが正しくても、1 台だけでは送信を終えられません。1 台で試すときは、コントローラーの自己試験（ACK なし）モードを使います。
- 相手が受信専用になっている（*listen-only* や *silent* と呼ばれるモードで、バスを見る道具では初めからそうなっていることがあります）。このモードのノードは ACK を返しません。
- 相手の**ビットレートが違う**。この場合は、相手がフレームの途中にエラーフラグを出します。
- CANH と CANL が入れ替わっている、または片方が切れている。トランシーバーに電源が来ていない、またはスタンバイのまま、ということもあります。相手の RX ピンを測り、フレームが見えなければ、2 台の間に原因があります。
- バスの両端に 120 Ω の抵抗がない。電源を切って測ると、CANH と CANL の間は約 60 Ω のはずです。
