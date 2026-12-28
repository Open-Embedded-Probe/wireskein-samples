# 解説付きサンプル波形集

[English](README.md)

バスが正常なときと、おかしいときの波形を集めました。どのサンプルにも、画像、見るところ、よくある原因、記録ファイルそのものが付いています。各ページの画像を押すと、記録が [WireSkein](https://github.com/open-embedded-probe/wireskein) でブラウザに開きます。インストールは要りません。

波形を囲む枠と短い言葉（*Clock stretch 608 µs*、*Thin pulse* など）は、WireSkein が自分で見つけたものです。赤はうまくいかなかった所、橙は余裕の少ない所、青は知っておくとよい所です。波形の上の目盛りに出ている名前は、手で付けたマーカーです。

## 最初に読むページ

波形を見るのが初めてなら、上から順に読むのがおすすめです。

| 分かること | ページ | |
|---|---|---|
| 線の電圧がどう動き、部品がそれをどう読むか。遅いエッジ、揺れ、ノイズ、しきい値、3.3 V と 5 V、データシートの見方 | [**信号とは**](signal/README.ja.md) | [<img src="signal/picture.svg" width="360" alt="">](signal/README.ja.md) |
| どのくらいの速さで取ればよいか。同じ信号を違う速さで取って比べる。目安は、見たい信号の 5〜10 倍 | [**サンプリング速度**](sampling-speed/README.ja.md) | [<img src="sampling-speed/picture.svg" width="360" alt="">](sampling-speed/README.ja.md) |
| 何を使えばよいか。ロジックアナライザーとオシロスコープの違い、線の数、USB とメモリー、画面で見るか、CI や AI に任せるか | [**測る道具の選び方**](choosing/README.ja.md) | [<img src="choosing/picture.svg" width="360" alt="">](choosing/README.ja.md) |
| どうつなげばよいか。GND、5 V の下げ方、つなぐと信号が変わること、つなぐ順番、危ないつなぎ方 | [**測るときのつなぎ方**](connecting/README.ja.md) | [<img src="connecting/picture.svg" width="360" alt="">](connecting/README.ja.md) |
| おかしな波形の形から、原因と直し方を探す | [**どのノイズ？**](noise/README.ja.md) | [<img src="signal/crossing.svg" width="360" alt="">](noise/README.ja.md) |

その次は、使っているバスの「正常な見本」です。どのページも、線の役割と言葉の説明から始まります: [I2C](i2c-clean/README.ja.md)、[UART](uart-clean/README.ja.md)、[SPI](spi-clean/README.ja.md)、[I2S](i2s-clean/README.ja.md)、[CAN](can-clean/README.ja.md)、[RGB LED](led-order/README.ja.md)。

困っていることがあるなら、下の表の左の列から、自分の症状に近いものを探してください。

## 波形の形から探す（どのバスでも）

波形に細い線や変な形が見えるとき、形はきれいなのに届かないときは、ここから見てください。行き先は[どのノイズ？](noise/README.ja.md)の中の説明で、なぜ起こるのかと直し方を書いています。

| 見えるもの | 説明 | |
|---|---|---|
| エッジの後で、電圧が行ったり来たりする | [エッジが振動している](noise/README.ja.md#エッジが振動している) | [<img src="signal/crossing-zoom.svg" width="360" alt="">](noise/README.ja.md#エッジが振動している) |
| High へゆっくり曲がって上がる | [立ち上がりが遅い](noise/README.ja.md#立ち上がりが遅い) | [<img src="signal/zoom.svg" width="360" alt="">](noise/README.ja.md#立ち上がりが遅い) |
| 変わらないはずの線に、隣の線のエッジと同時に細いパルスが出る | [隣の線から入っている](noise/README.ja.md#隣の線から入っている) | [<img src="choosing/loose-wires.svg" width="360" alt="">](noise/README.ja.md#隣の線から入っている) |
| きれいな波形なのに、部品に届かない（3.3 V の出力を 5 V の部品へ） | [電圧が足りない](noise/README.ja.md#電圧が足りない) | [<img src="signal/level-short.svg" width="360" alt="">](noise/README.ja.md#電圧が足りない) |
| 3.3 V の部品に、5 V の信号が来ている | [電圧が高すぎる](noise/README.ja.md#電圧が高すぎる) | [<img src="signal/level-over.svg" width="360" alt="">](noise/README.ja.md#電圧が高すぎる) |
| Low が 0 V 近くまで下がらない | [Low が下がりきらない](noise/README.ja.md#low-が下がりきらない) | [<img src="signal/too-strong.svg" width="360" alt="">](noise/README.ja.md#low-が下がりきらない) |
| 何もしていないのに、ゆっくり波打つ | [どこにもつながっていない](noise/README.ja.md#どこにもつながっていない) | [<img src="signal/floating.svg" width="360" alt="">](noise/README.ja.md#どこにもつながっていない) |

## 取り込みと、保存したファイル

| 症状 | サンプル | |
|---|---|---|
| クロックの幅がばらばらに見える。バスが見つからない | [取り込みが遅すぎて、信号が違う形に見える](slow-sampling/README.ja.md) | [<img src="slow-sampling/picture.svg" width="360" alt="">](slow-sampling/README.ja.md) |
| ときどきしか失敗しない。見ているときには起きない | [ときどきしか起きない失敗をつかまえる: 長く取る、トリガーで待つ](rare-fault/README.ja.md) | [<img src="rare-fault/picture.svg" width="360" alt="">](rare-fault/README.ja.md) |
| オシロスコープで保存した CSV から、中身を読みたい | [オシロスコープ: 保存した CSV を開いて、中身を読む](scope-csv/README.ja.md) | [<img src="scope-csv/picture.svg" width="360" alt="">](scope-csv/README.ja.md) |

## I2C

| 症状 | サンプル | |
|---|---|---|
| （正常な見本） | [I2C: 正常な読み出し](i2c-clean/README.ja.md) | [<img src="i2c-clean/picture.svg" width="360" alt="">](i2c-clean/README.ja.md) |
| （正常な見本・実機） | [I2C: 本物の温湿度センサーの読み出し](i2c-sensor/README.ja.md) | [<img src="i2c-sensor/picture.svg" width="360" alt="">](i2c-sensor/README.ja.md) |
| 100 kHz では動くが 400 kHz で失敗する。立ち上がりがゆっくり | [I2C: プルアップが弱い](i2c-weak-pullup/README.ja.md) | [<img src="i2c-weak-pullup/picture.svg" width="360" alt="">](i2c-weak-pullup/README.ja.md) |
| ときどき失敗する。変わらないはずの所に細い線が出る | [I2C: 隣の線から入ったスパイク](i2c-spikes/README.ja.md) | [<img src="i2c-spikes/picture.svg" width="360" alt="">](i2c-spikes/README.ja.md) |
| 通信はできているのに、余分なクロックが見える。ソフトが読み違える（実機） | [I2C: エッジがばたついて、余分なクロックが見える](i2c-bouncing-edges/README.ja.md) | [<img src="i2c-bouncing-edges/picture.svg" width="360" alt="">](i2c-bouncing-edges/README.ja.md) |
| 部品が見つからない。呼ぶたびに NAK になる | [I2C: アドレスに誰も応えない](i2c-nak/README.ja.md) | [<img src="i2c-nak/picture.svg" width="360" alt="">](i2c-nak/README.ja.md) |
| 1 つなら読めるセンサーが、同じものを 2 つつなぐと、読めない、値がおかしい | [I2C: 同じセンサーを 2 つつないだら、値がおかしい](i2c-same-address/README.ja.md) | [<img src="i2c-same-address/picture.svg" width="360" alt="">](i2c-same-address/README.ja.md) |
| 加速度とジャイロのセンサー（MPU-6050）の値が、ずっと 0 のまま | [MPU-6050: 値がずっと 0 のまま](mpu-asleep/README.ja.md) | [<img src="mpu-asleep/picture.svg" width="360" alt="">](mpu-asleep/README.ja.md) |
| 温度、湿度、気圧（BME280）が、それらしい値のまま、まったく動かない。または `nan` になる | [BME280: 値がずっと同じで動かない](bme-same/README.ja.md) | [<img src="bme-same/picture.svg" width="360" alt="">](bme-same/README.ja.md) |
| ADS1115 で測ると、2 つの入力の値が入れ替わる。いつも 1 回前の値が出る | [ADS1115: 2 つの入力の値が入れ替わる、1 回前の値が出る](ads-early/README.ja.md) | [<img src="ads-early/picture.svg" width="360" alt="">](ads-early/README.ja.md) |
| マイコンをリセットしてから全部失敗する。SDA が Low のまま | [I2C: SDA が Low のままで、バスが固まる](i2c-stuck/README.ja.md) | [<img src="i2c-stuck/picture.svg" width="360" alt="">](i2c-stuck/README.ja.md) |
| 読み出しだけタイムアウトする。SCL が長い間 Low になる（正常な動き） | [I2C: 部品がクロックを止めて待たせる](i2c-stretch/README.ja.md) | [<img src="i2c-stretch/picture.svg" width="360" alt="">](i2c-stretch/README.ja.md) |
| EEPROM に書いた直後に読むと 255 になる。後で読むと正しい | [EEPROM: 書いた直後に読むと 255 になる](eeprom-busy/README.ja.md) | [<img src="eeprom-busy/picture.svg" width="360" alt="">](eeprom-busy/README.ja.md) |
| EEPROM に書いた長い文字列が、途中から先だけ違う。別の場所の内容が変わる | [EEPROM: 長いデータの途中から先が書けていない](eeprom-page/README.ja.md) | [<img src="eeprom-page/picture.svg" width="360" alt="">](eeprom-page/README.ja.md) |
| EEPROM に書いてもエラーは出ないのに、値が残っていない。何度読んでも前のまま | [EEPROM: 書いたはずの値が、何度読んでも残っていない](eeprom-protected/README.ja.md) | [<img src="eeprom-protected/picture.svg" width="360" alt="">](eeprom-protected/README.ja.md) |
| 時計モジュールの時刻が、電源を入れ直すと 2000 年に戻る（DS3231、DS1307） | [時計モジュール: 電源を入れ直すと 2000 年に戻る](rtc-lost/README.ja.md) | [<img src="rtc-lost/picture.svg" width="360" alt="">](rtc-lost/README.ja.md) |
| CLK と DIO のピンの時計形の表示器が、I2C のスキャンで見つからない | [TM1637: I2C に似ているだけの表示器](tm1637/README.ja.md) | [<img src="tm1637/picture.svg" width="360" alt="">](tm1637/README.ja.md) |
| （正常な見本、I2C の基板が付いた文字の液晶） | [I2C: 文字の液晶に書く](i2c-lcd/README.ja.md) | [<img src="i2c-lcd/picture.svg" width="360" alt="">](i2c-lcd/README.ja.md) |
| （正常な見本、時計とセンサーと OLED を 1 つのバスで） | [I2C: 時計、センサー、小さな OLED を 1 つのバスで使う](i2c-parts/README.ja.md) | [<img src="i2c-parts/picture.svg" width="360" alt="">](i2c-parts/README.ja.md) |
| （正常な見本、I2C スキャナー） | [I2C: スキャナーで、つながっている部品を探す](i2c-scan/README.ja.md) | [<img src="i2c-scan/picture.svg" width="360" alt="">](i2c-scan/README.ja.md) |
| （正常な見本、同じ部品を 2 個使う） | [I2C: 同じアドレスのセンサーを、スイッチで 2 個使う](i2c-switch/README.ja.md) | [<img src="i2c-switch/picture.svg" width="360" alt="">](i2c-switch/README.ja.md) |

## UART

| 症状 | サンプル | |
|---|---|---|
| （正常な見本） | [UART: 正常なテキスト](uart-clean/README.ja.md) | [<img src="uart-clean/picture.svg" width="360" alt="">](uart-clean/README.ja.md) |
| 文字の一部だけ化ける。数字は正しい | [UART: 速度が少しずれている](uart-baud/README.ja.md) | [<img src="uart-baud/picture.svg" width="360" alt="">](uart-baud/README.ja.md) |
| 文字の約半分が化ける。化ける文字はいつも同じ | [UART: パリティの設定が合っていない](uart-parity/README.ja.md) | [<img src="uart-parity/picture.svg" width="360" alt="">](uart-parity/README.ja.md) |
| どの速度でも意味のない文字になる。休みのとき Low | [UART: 上下が逆](uart-inverted/README.ja.md) | [<img src="uart-inverted/picture.svg" width="360" alt="">](uart-inverted/README.ja.md) |
| 何も届かない。ロジックアナライザーでは正しく読める（3.3 V から 5 V へ） | [UART: 電圧が入力に足りない](uart-low-voltage/README.ja.md) | [<img src="uart-low-voltage/picture.svg" width="360" alt="">](uart-low-voltage/README.ja.md) |
| 何も届かない。Low が半分の電圧までしか下がらない | [UART: TX どうしをつないでいる](uart-tx-tx/README.ja.md) | [<img src="uart-tx-tx/picture.svg" width="360" alt="">](uart-tx-tx/README.ja.md) |
| `AT` と送っても `OK` が返らない（HC-05、ESP8266 など） | [AT コマンド: モジュールから返事がない](at-no-answer/README.ja.md) | [<img src="at-no-answer/picture.svg" width="360" alt="">](at-no-answer/README.ja.md) |
| ある基板では読めるのに、別の基板では全部化ける。立ち上がりがゆっくり | [UART: 立ち上がりが遅い](uart-slow-rise/README.ja.md) | [<img src="uart-slow-rise/picture.svg" width="360" alt="">](uart-slow-rise/README.ja.md) |
| 起動のときだけ文字が化ける。その後は正しい（ESP8266） | [UART: 起動のときだけ文字が化ける](uart-boot/README.ja.md) | [<img src="uart-boot/picture.svg" width="360" alt="">](uart-boot/README.ja.md) |
| 送っていない 0x00 がときどき届く。フレーミングエラーが 1 つ出る | [UART: 相手の再起動で 0x00 が届く](uart-break/README.ja.md) | [<img src="uart-break/picture.svg" width="360" alt="">](uart-break/README.ja.md) |
| 要求を送っても答えがない。送ったバイトは全部正しい（RS-485） | [RS-485: 送信の最後の 1 バイトが欠ける](rs485-early/README.ja.md) | [<img src="rs485-early/picture.svg" width="360" alt="">](rs485-early/README.ja.md) |
| 機器がエラーを返す。または、別の項目の値が返る | [Modbus: レジスターの番号が 1 つずれている](modbus-address/README.ja.md) | [<img src="modbus-address/picture.svg" width="360" alt="">](modbus-address/README.ja.md) |
| GPS モジュールの緯度と経度が 0 のまま。いつまでも位置が出ない | [GPS: いつまでも位置が出ない](gps-no-fix/README.ja.md) | [<img src="gps-no-fix/picture.svg" width="360" alt="">](gps-no-fix/README.ja.md) |

## SPI

| 症状 | サンプル | |
|---|---|---|
| （正常な見本） | [SPI: フラッシュメモリーの読み書き](spi-clean/README.ja.md) | [<img src="spi-clean/picture.svg" width="360" alt="">](spi-clean/README.ja.md) |
| 部品が答えない。または答えが 1 ビットずれている | [SPI: モードが違う](spi-mode/README.ja.md) | [<img src="spi-mode/picture.svg" width="360" alt="">](spi-mode/README.ja.md) |
| 送ったバイトは全部正しいのに、部品が答えない | [SPI: 1 バイトごとに CS を戻している](spi-cs/README.ja.md) | [<img src="spi-cs/picture.svg" width="360" alt="">](spi-cs/README.ja.md) |
| 部品が答えない。クロックを遅くしても同じ。配線が長い | [SPI: 長い配線でクロックが振動している](spi-ringing/README.ja.md) | [<img src="spi-ringing/picture.svg" width="360" alt="">](spi-ringing/README.ja.md) |
| 途中までは正しく、ある所から先のバイトが全部おかしい | [SPI: クロックに余分なパルスが 1 つ乗っている](spi-glitch/README.ja.md) | [<img src="spi-glitch/picture.svg" width="360" alt="">](spi-glitch/README.ja.md) |
| `Card Mount Failed`、`initialization failed!` と出る（SD カード） | [SD カード: 認識されない](sd-no-answer/README.ja.md) | [<img src="sd-no-answer/picture.svg" width="360" alt="">](sd-no-answer/README.ja.md) |
| SD カードのモジュールをつなぐと、同じ SPI のセンサーが読めない、値がおかしい | [SPI: SD カードをつなぐと、センサーの値がおかしくなる](spi-shared-miso/README.ja.md) | [<img src="spi-shared-miso/picture.svg" width="360" alt="">](spi-shared-miso/README.ja.md) |
| （正常な見本、データ線が 4 本） | [SPI: 4 本の線でのフラッシュの読み出し](spi-quad/README.ja.md) | [<img src="spi-quad/picture.svg" width="360" alt="">](spi-quad/README.ja.md) |
| （正常な見本、D/C 線のある液晶） | [SPI: 液晶に描く](spi-display/README.ja.md) | [<img src="spi-display/picture.svg" width="360" alt="">](spi-display/README.ja.md) |
| LED やリレーが 1 回前の形で動く、並びがずれる（74HC595） | [シフトレジスター（74HC595）: LED が 1 回前の形で光る](shift-register/README.ja.md) | [<img src="shift-register/picture.svg" width="360" alt="">](shift-register/README.ja.md) |
| LED マトリクスや 7 セグメントの表示器（MAX7219）が、1 つも光らない | [MAX7219: LED マトリクスが光らない](max7219-dark/README.ja.md) | [<img src="max7219-dark/picture.svg" width="360" alt="">](max7219-dark/README.ja.md) |

## I2S

| 症状 | サンプル | |
|---|---|---|
| （正常な見本） | [I2S: 正常な音のデータ](i2s-clean/README.ja.md) | [<img src="i2s-clean/picture.svg" width="360" alt="">](i2s-clean/README.ja.md) |
| 小さい音は普通なのに、大きい音が割れる。左右が逆 | [I2S: 形式が違う](i2s-format/README.ja.md) | [<img src="i2s-format/picture.svg" width="360" alt="">](i2s-format/README.ja.md) |

## CAN

| 症状 | サンプル | |
|---|---|---|
| （正常な見本） | [CAN: 正常なバスの 2 つのメッセージ](can-clean/README.ja.md) | [<img src="can-clean/picture.svg" width="360" alt="">](can-clean/README.ja.md) |
| ときどき遅れる。エラーカウンターが増える | [CAN: エラーフレームと送り直し](can-error/README.ja.md) | [<img src="can-error/picture.svg" width="360" alt="">](can-error/README.ja.md) |
| 同じメッセージが繰り返され、相手に届かない（実機） | [CAN: 誰も応答しない](can-no-ack/README.ja.md) | [<img src="can-no-ack/picture.svg" width="360" alt="">](can-no-ack/README.ja.md) |

## RGB LED

| 症状 | サンプル | |
|---|---|---|
| 赤のつもりが緑に、緑のつもりが赤に光る。青は合っている | [RGB LED: 赤と緑が入れ替わる](led-order/README.ja.md) | [<img src="led-order/picture.svg" width="360" alt="">](led-order/README.ja.md) |
| 先頭の LED だけ、ときどき違う色で一瞬光る。色の指定は変えていない | [RGB LED: 送信が途中で途切れる](led-pause/README.ja.md) | [<img src="led-pause/picture.svg" width="360" alt="">](led-pause/README.ja.md) |
| ときどき色がちらつく、変わる。送ったバイトは正しい | [RGB LED: 3.3 V の信号を 5 V のテープに入れている](led-level/README.ja.md) | [<img src="led-level/picture.svg" width="360" alt="">](led-level/README.ja.md) |

## HX711（はかり）

| 症状 | サンプル | |
|---|---|---|
| 重さの値がときどき 1 回だけ大きく飛ぶ | [HX711: 重さの値がときどき飛ぶ](hx711-jumps/README.ja.md) | [<img src="hx711-jumps/picture.svg" width="360" alt="">](hx711-jumps/README.ja.md) |

## 433 MHz リモコン

| 症状 | サンプル | |
|---|---|---|
| （正常な見本。ボタンを押していない間は、でたらめなパルスが出続ける） | [433 MHz リモコン: 雑音の中のコード](remote-433/README.ja.md) | [<img src="remote-433/picture.svg" width="360" alt="">](remote-433/README.ja.md) |

## ボタンとセンサー（バスではない線）

| 症状 | サンプル | |
|---|---|---|
| 1 回押したのに、何回も押したことになる | [押しボタン: 1 回押したのに何回も数える](button-bounce/README.ja.md) | [<img src="button-bounce/picture.svg" width="360" alt="">](button-bounce/README.ja.md) |
| 押していないのに、押されたことになる。手を近づけると変わる | [押しボタン: 押していないのに、押されたことになる](button-floating/README.ja.md) | [<img src="button-floating/picture.svg" width="360" alt="">](button-floating/README.ja.md) |
| つまみの数が合わない、逆に進む | [ロータリーエンコーダー: 数が合わない、逆に進む](rotary-encoder/README.ja.md) | [<img src="rotary-encoder/picture.svg" width="360" alt="">](rotary-encoder/README.ja.md) |
| 距離の値がときどき大きく飛ぶ、または 0 になる | [超音波センサー: 距離がときどき大きく飛ぶ](distance/README.ja.md) | [<img src="distance/picture.svg" width="360" alt="">](distance/README.ja.md) |
| 「Failed to read from DHT sensor」と出る、`nan` になる | [DHT11 / DHT22: センサーから応答がない](dht-no-answer/README.ja.md) | [<img src="dht-no-answer/picture.svg" width="360" alt="">](dht-no-answer/README.ja.md) |
| 温度が 85 ℃ や -127 ℃ になる（DS18B20） | [DS18B20: 温度が 85 ℃ や -127 ℃ になる](ds18b20/README.ja.md) | [<img src="ds18b20/picture.svg" width="360" alt="">](ds18b20/README.ja.md) |

## モーターと電源

| 症状 | サンプル | |
|---|---|---|
| マイコンが再起動を繰り返す。`Brownout detector was triggered` と出る | [電源: Wi-Fi を使い始めると、マイコンが再起動を繰り返す](brownout/README.ja.md) | [<img src="brownout/picture.svg" width="360" alt="">](brownout/README.ja.md) |
| トランジスターが熱い、ときどき壊れる | [ハーフブリッジ: 上と下のトランジスターが同時に ON](half-bridge/README.ja.md) | [<img src="half-bridge/picture.svg" width="360" alt="">](half-bridge/README.ja.md) |
| モーターの位置が、往復させるたびに少しずつずれる | [ステッピングモーター: 往復させると、位置が少しずつずれる](stepper-dir/README.ja.md) | [<img src="stepper-dir/picture.svg" width="360" alt="">](stepper-dir/README.ja.md) |
| サーボがときどきピクッと動く。RGB LED を足してから始まった | [サーボ: RGB LED を光らせると、ときどきピクッと動く](servo-twitch/README.ja.md) | [<img src="servo-twitch/picture.svg" width="360" alt="">](servo-twitch/README.ja.md) |
| 電球を暗くしていくと、急に明るく光る。別の地域で使うとおかしい | [調光器: 暗くしていくと、急に明るく光る](dimmer/README.ja.md) | [<img src="dimmer/picture.svg" width="360" alt="">](dimmer/README.ja.md) |

## サンプルについて

ほとんどは**合成した波形**です。回路（プルアップ抵抗、配線の容量、出力の強さ）から計算しているので、おかしい所は 1 つだけで、原因がはっきりしています。中身は、オシロスコープで取ったような**電圧だけ**です。WireSkein が線ごとにしきい値（破線）を見つけ、すぐ下にデジタルの線（「└ デジタル」）を作って、そこからバスを読みます。

「実機」とあるものは、**本物の機材で取った記録**から、見せたい所を切り出したものです。ロジックアナライザーで取ったので、High と Low だけで、電圧はありません。機材と取り方は各ページにあります。

`python make.py` で、合成したものの記録と全部の画像を作り直し、WireSkein が各ページの説明どおりに読めることを確かめます（`image` コマンドのある版の wireskein と numpy が要ります）。

## ライセンス

MIT License（[LICENSE](LICENSE)）。画像と記録も、そのまま記事や教材に使えます。
