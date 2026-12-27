# ハーフブリッジ: 上と下のトランジスターが同時に ON

[サンプルの一覧](../README.ja.md) ・ [English](README.md)

[![ハーフブリッジ: 上と下のトランジスターが同時に ON](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/half-bridge/half-bridge.wireskein)

[**ブラウザで開く**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/half-bridge/half-bridge.wireskein) ・ [half-bridge.wireskein](half-bridge.wireskein) ・ [SVG](picture.svg) ・ [SVG, 印刷用](print.svg)

モーターの駆動や電源に使う、2 本のゲート信号です（20 kHz）。プログラムは 1 µs の間を空けているのに、トランジスターが熱くなったり、ときどき壊れたりします。40 周期のうち 3 回、間が空いていません。

HIGH は上のトランジスター、LOW は下のトランジスターを ON にします。両方が同時に ON になると、電源と GND がつながります。

## 見るところ

[![HIGH が下がる 0.6 µs 前に、LOW が上がっている](zoom.svg)](zoom.svg)

- **入れ替わるときに、両方が Low の時間が 1 µs あります**。これがデッドタイムです。トランジスターは OFF になるまで少しかかるので、それまでもう片方を ON にしてはいけません。
- **枠の中では、両方が High です**。HIGH が下がる 0.6 µs 前に、LOW が上がっています。この間、電流を抑えるものは配線とトランジスターしかありません。
- **起こるのは、ときどきだけです**。HIGH の ON の長さを変えた直後で、LOW にだけ 1 周期早く新しい時間が入りました。画面で 1 周期だけ見ても気づきません。WireSkein は全部の周期を調べ、両方が ON になった所に枠を出します。

## 直し方

- **2 本の組をハードウェアに作らせる**: 多くのタイマーに、デッドタイム付きの相補出力があります（STM32 の TIM1 と TIM8、ESP32 の MCPWM など）。プログラムが決める値は 1 つになり、2 本が食い違いません。
- **時間の変更は、周期の区切りで同時に反映する**: 2 チャンネルを使うなら、両方ともプリロードのレジスターに書き、まとめて切り替えます。
- **同時 ON を防ぐゲートドライバーを使う**: IR2104 などは、1 本の信号から 2 本を作り、デッドタイムも自分で入れます。
- **ゲートの端子でも測る**: 大事なのは、トランジスターが切り替わる時刻です。ゲート抵抗で遅れるので、信号で 1 µs あっても、ゲートではもっと短いことがあります。
- **最初は電流を制限する**: 新しいプログラムは、電流を小さく絞った実験用の電源で試します。
