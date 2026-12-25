# UART: 速度が少しずれている

[English](README.md)

[![UART: 速度が少しずれている](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-baud/uart-baud.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/uart-baud/uart-baud.wireskein) ・ [uart-baud.wireskein](uart-baud.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

[正常なテキスト](../uart-clean/README.ja.md)と同じ内容ですが、送り側のクロックが 6 % 遅くなっています。両方とも 115200 に設定したつもりで、実際は約 108300 ボーです。WireSkein は線から速度を測るので読めますが、115200 で受ける側は次のようになります。

| 送った内容 | 115200 の一般的な受け手が読む内容 |
|---|---|
| `temp=25.5` | `ôåíð=25.5` |
| `humi=48.2` | `èõíé=48.2` |

数字は正しく、文字だけが化けています。**一部だけ化けるときは、速度が「ほぼ合っている」しるしです**。大きく違うときは、全体が意味のない文字になります。

## 見るところ

- 1 ビットが 8.7 µs ではなく 9.2 µs です。目で見てもわからないので、バスに出ている速度の数字を見ます。
- 受け手はスタートビットごとに数え直し、各ビットの真ん中を読みます。ずれは 1 バイトの中でたまり、6 % なら 9 ビット目で半ビットになります。そのため後ろのビットから間違え、最上位ビットとして、その 1 つ前のビットを読んでしまいます。数字ではその 2 つがどちらも 0 なので気づかず、小文字では 1 と 0 なので化けます。
- ストップビットも外すので、フレーミングエラーを数える受け手なら、全部のバイトで数えます。

## よくある原因と対策

- 送り側が、校正していない RC 発振器で動いている。または温度でずれている。8N1 で許されるのは、両側を合わせて約 4 % までです。片側 2 % 以内に収めます。水晶を使うか、発振器を校正します。
- 分周でその速度が作れない。16 MHz / 16 / 9 は 111111 ボーで、115200 より 3.5 % 低くなります。割り切れる速度を選びます（8 分周や小数の分周ができるマイコンも多くあります）。
- クロックが、ファームウェアの想定と違う。PLL が動いていない、基板の水晶の値が違うなど。この場合は 2 倍や 1.5 倍といった、きりのよい比でずれます。
