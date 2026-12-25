# 解説付きサンプル波形集

[English](README.md)

バスが正常なときと、おかしいときの波形を集めました。どのサンプルにも、画像、見るところ、よくある原因、記録ファイルそのものが付いています。各ページの画像を押すと、記録が [WireSkein](https://github.com/open-embedded-probe/wireskein) でブラウザに開きます。インストールは要りません。

## I2C

| 症状 | サンプル | |
|---|---|---|
| （正常な見本） | [I2C: 正常な読み出し](i2c-clean/README.ja.md) | [<img src="i2c-clean/picture.svg" width="360" alt="">](i2c-clean/README.ja.md) |
| 100 kHz では動くが 400 kHz で失敗する。立ち上がりがゆっくり | [I2C: プルアップが弱い](i2c-weak-pullup/README.ja.md) | [<img src="i2c-weak-pullup/picture.svg" width="360" alt="">](i2c-weak-pullup/README.ja.md) |
| ときどき失敗する。変わらないはずの所に細い線が出る | [I2C: 隣の線から入ったスパイク](i2c-spikes/README.ja.md) | [<img src="i2c-spikes/picture.svg" width="360" alt="">](i2c-spikes/README.ja.md) |
| 部品が見つからない。呼ぶたびに NAK になる | [I2C: アドレスに誰も応えない](i2c-nak/README.ja.md) | [<img src="i2c-nak/picture.svg" width="360" alt="">](i2c-nak/README.ja.md) |

## サンプルについて

**合成した波形**です。回路（プルアップ抵抗、配線の容量、入力のしきい値）から計算しているので、おかしい所は 1 つだけで、原因がはっきりしています。`python make.py` で全部を作り直し、WireSkein が各ページの説明どおりに読めることを確かめます（`image` コマンドのある版の wireskein と numpy が要ります）。

実機で取った記録は [wireskein-captures](https://github.com/open-embedded-probe/wireskein-captures) にあります。

## ライセンス

MIT License（[LICENSE](LICENSE)）。画像と記録も、そのまま記事や教材に使えます。
