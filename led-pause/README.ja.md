# RGB LED: 送信が途中で途切れる

[サンプルの一覧](../README.ja.md) ・ [English](README.md) ・ [RGB LED の信号のしくみ](../led-order/README.ja.md#はじめに-rgb-led-の信号のしくみ)

[![RGB LED: 送信が途中で途切れる](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-pause/led-pause.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-pause/led-pause.wireskein) ・ [led-pause.wireskein](led-pause.wireskein) ・ [SVG](picture.svg) ・ [SVG（印刷用）](print.svg)

4 個の RGB LED（WS2812B、NeoPixel など）に、赤・緑・青・暗い白を繰り返し送っています。色の指定は毎回同じなのに、1 個目がときどき青く、2 個目が白く、一瞬だけ光ります。3 個目と 4 個目は正常です。

記録には送信が 3 回あります。1 回目と 3 回目は正常で、図は 2 回目です。

## 見るところ

- 2 個分を送った所で、線が 80 µs の間 Low のままになっています。続きは、その後に送られています。
- WireSkein が自分で見つけて、その場所を枠で囲みます:「LED 3 で途切れた 80 µs」。ほかの送信は 96 ビットで、ここだけ 48 ビットと 48 ビットに分かれているので、わかります。
- 送ったバイトは全部合っています。足りないものも、余分なものもありません。
- LED は、線がしばらく Low のままだと「送信の終わり」と見なします。その次に来るデータは、また**先頭の LED から**入ります。

| LED | 送ったつもりの色 | 途切れる前 | 途切れた後 |
|---|---|---|---|
| 1 | 赤 | 赤 | **青**（3 個目の分） |
| 2 | 緑 | 緑 | **白**（4 個目の分） |
| 3 | 青 | 前のまま | 前のまま |
| 4 | 白 | 前のまま | 前のまま |

次の送信が正常なら元の色に戻るので、一瞬のちらつきに見えます。色が動く模様では、後ろの LED が 1 回分遅れます。

## よくある原因と対策

- **割り込み**。1 ビットずつプログラムで送っている間に、Wi-Fi、タイマー、シリアルの処理が入ります。送信は DMA か、専用の回路（ESP32 の RMT、RP2040 の PIO など）に任せます。
- RMT でも、送るデータを割り込みで少しずつ補充する方式では、補充が遅れると途切れます。DMA を使うか、バッファを大きくします。
- 送信の間だけ割り込みを止める方法もあります。1 個で 30 µs なので、300 個なら 9 ms 止まります。その間、受信の取りこぼしや時計の遅れが起き、[サーボがピクッと動く](../servo-twitch/README.ja.md)こともあります。
- どれだけ休むと「終わり」と見なすかは、LED の種類で違います。古い WS2812B のデータシートは 50 µs 以上ですが、10 µs ほどで見なすものもあります。新しいものは 280 µs 以上です。**テープを替えたら直った、または、おかしくなった**のは、このためかもしれません。
- 色がおかしい LED の場所が決まっておらず、線に途切れもない: 電圧が原因です。[3.3 V の信号を 5 V のテープに入れている](../led-level/README.ja.md)を見てください。
