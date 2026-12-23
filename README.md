# weather_alert

気象庁の防災情報（天気予報・降水確率）を取得してトピック配信し、気象リスクや行動アドバイスを通知する ROS 2 パッケージです。  
ネットワーク接続なしで動作確認・自動テストができるモックモード（`use_mock`）も備えています。

## 機能・ノード構成

### 1. `weather_publisher`
- 指定した地域コード（`area_code`）の天気予報・降水確率を気象庁の公開JSONから取得し、`/weather_info` トピックへ JSON 文字列として配信します。
- `use_mock:=true` を指定すると、外部通信を行わずにテスト用ダミーデータ（大雨警報を含む）を配信します。

### 2. `alert_notifier`
- `/weather_info` トピックを購読し、警報の有無や降水確率・天気内容に応じて注意喚起やアドバイス（傘の持参推奨など）を生成します。
- 結果をログ出力するとともに、`/weather_advice` トピックへ配信します。

## トピック・パラメータ

### トピック
| トピック名 | 型 | 方向 | 内容 |
| --- | --- | --- | --- |
| `/weather_info` | `std_msgs/msg/String` | `weather_publisher` → `alert_notifier` | 地域・天気・降水確率・警報情報（JSON文字列） |
| `/weather_advice` | `std_msgs/msg/String` | `alert_notifier` → 外部 | 判定後の通知・アドバイス文字列 |

### パラメータ（`weather_publisher`）
| パラメータ名 | 型 | デフォルト値 | 説明 |
| --- | --- | --- | --- |
| `area_code` | `string` | `'130000'` | 気象庁の地域コード（例：`130000`=東京都、`120000`=千葉県） |
| `use_mock` | `bool` | `false` | `true` にするとテスト用のダミーデータを配信 |
| `period_sec` | `double` | `60.0` | データ取得・配信の間隔（秒） |

## 必要環境
- ROS 2 Jazzy
- Python 3（標準ライブラリ `urllib.request`, `json` のみ使用）
- Ubuntu 24.04

## ビルド方法

ROS 2 ワークスペースの `src` ディレクトリに本パッケージを配置し、ビルドします。

```bash
$ cd ~/ros2_ws
$ colcon build --packages-select weather_alert
$ source install/setup.bash
```

## 実行方法

### Launch ファイルでまとめて起動

```bash
# 通常の起動（東京都・60秒間隔で気象庁データを取得）
$ ros2 launch weather_alert weather_alert.launch.py

# 地域コードや間隔を指定して起動（例：千葉県・300秒間隔）
$ ros2 launch weather_alert weather_alert.launch.py area_code:=120000 period_sec:=300.0

# テスト用モックデータで起動（2秒間隔）
$ ros2 launch weather_alert weather_alert.launch.py use_mock:=true period_sec:=2.0
```

### ノードを個別に起動する場合

```bash
# ターミナル1（配信ノード）
$ source ~/ros2_ws/install/setup.bash
$ ros2 run weather_alert weather_publisher --ros-args -p use_mock:=true -p period_sec:=2.0

# ターミナル2（通知ノード）
$ source ~/ros2_ws/install/setup.bash
$ ros2 run weather_alert alert_notifier
```

## テスト

モックモードを使用して、ビルドからノード起動・トピック通信までを自動テストできます。

```bash
$ bash -xv ~/ros2_ws/src/weather_alert/test/test.bash
```

## データの出典・注意事項
- 本パッケージは気象庁のウェブサイト上で公開されている防災情報JSONデータを取得して利用しています。
- 取得先の仕様変更や通信環境によりデータが取得できない場合があります。実際の防災判断には気象庁の公式発表もあわせてご確認ください。

## ライセンス
- BSD-3-Clause（詳細は [LICENSE](./LICENSE) を参照してください）
