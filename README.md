# weather_alert

気象庁の防災情報（天気予報・降水確率）および公共交通オープンデータセンター（ODPT）の鉄道運行情報を取得してトピック配信し、気象リスクや運行状況・行動アドバイスを通知する ROS 2 パッケージです。  
ネットワーク接続やAPI登録なしで動作確認・自動テストができるモックモード（`use_mock`）も備えています。

## 機能・ノード構成

### 1. `weather_publisher`
- 指定した地域コード（`area_code`）の天気予報・降水確率を気象庁の公開JSONから取得し、`/weather_info` トピックへ JSON 文字列として配信します。
- `use_mock:=true` を指定すると、外部通信を行わずにテスト用ダミーデータ（大雨警報を含む）を配信します。

### 2. `train_publisher`
- 指定した鉄道事業者コード（`operator`）の列車運行情報を公共交通オープンデータセンター（ODPT）APIから取得し、`/train_status` トピックへ JSON 文字列として配信します。
- `use_mock:=true` を指定すると、外部通信やトークンなしでテスト用ダミーデータ（`習志野線` の遅延情報）を配信します。
- API負荷軽減のため、実データ取得時は配信間隔を最小60秒以上に制限しています。

### 3. `alert_notifier`
- `/weather_info` および `/train_status` トピックを購読し、警報の有無や降水確率・天気内容・列車の遅延状況に応じて注意喚起やアドバイス（傘の持参推奨など）を生成します。
- 結果をログ出力するとともに、`/weather_advice` トピックへ配信します。

## トピック・パラメータ

### トピック
| トピック名 | 型 | 方向 | 内容 |
| --- | --- | --- | --- |
| `/weather_info` | `std_msgs/msg/String` | `weather_publisher` → `alert_notifier` | 地域・天気・降水確率・警報情報（JSON文字列） |
| `/train_status` | `std_msgs/msg/String` | `train_publisher` → `alert_notifier` | 事業者・路線・運行状況・取得日時（JSON文字列） |
| `/weather_advice` | `std_msgs/msg/String` | `alert_notifier` → 外部 | 判定後の通知・アドバイス文字列 |

### パラメータ（`weather_publisher`）
| パラメータ名 | 型 | デフォルト値 | 説明 |
| --- | --- | --- | --- |
| `area_code` | `string` | `'130000'` | 気象庁の地域コード（例：`130000`=東京都、`120000`=千葉県） |
| `use_mock` | `bool` | `false` | `true` にするとテスト用のダミーデータを配信 |
| `period_sec` | `double` | `60.0` | データ取得・配信の間隔（秒） |

### パラメータ（`train_publisher`）
| パラメータ名 | 型 | デフォルト値 | 説明 |
| --- | --- | --- | --- |
| `operator` | `string` | `'odpt.Operator:TokyoMetro'` | ODPTの鉄道事業者コード（例：`odpt.Operator:TokyoMetro`） |
| `use_mock` | `bool` | `false` | `true` にするとテスト用のダミーデータを配信 |
| `period_sec` | `double` | `300.0` | データ取得・配信の間隔（秒、実データ時は最小60秒） |

## 必要環境
- ROS 2 Jazzy
- Python 3（標準ライブラリ `urllib.request`, `urllib.parse`, `json`, `os`, `datetime` のみ使用）
- Ubuntu 24.04

## 事前準備（鉄道運行情報を実データで取得する場合）

実際の鉄道運行情報を取得するには、[公共交通オープンデータセンター（ODPT）開発者サイト](https://developer.odpt.org/) での利用登録（無料）とアクセストークンの取得が必要です。

1. ODPT開発者サイトでアカウントを登録し、アクセストークンを発行します。
2. 発行されたアクセストークンはソースコードには書かず、実行前にターミナルで環境変数 `ODPT_ACCESS_TOKEN` に設定してください。

```bash
$ export ODPT_ACCESS_TOKEN="ここに取得したアクセストークンを入力"
```

- トークンを持っていない場合でも、`use_mock:=true` を指定すればモックデータで全機能を試せます。
- `ODPT_ACCESS_TOKEN` を設定せずに通常起動（`use_mock:=false`）した場合は、運行情報の取得をスキップして天気・防災情報のみ動作します。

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
# 通常の起動（東京都の天気・東京メトロの運行情報を取得 ※要ODPT_ACCESS_TOKEN）
$ ros2 launch weather_alert weather_alert.launch.py

# 地域コード・事業者・間隔を指定して起動（例：千葉県・都営交通・300秒間隔）
$ ros2 launch weather_alert weather_alert.launch.py area_code:=120000 operator:=odpt.Operator:Toei period_sec:=300.0

# テスト用モックデータで起動（2秒間隔・トークン不要）
$ ros2 launch weather_alert weather_alert.launch.py use_mock:=true period_sec:=2.0
```

### ノードを個別に起動する場合

```bash
# ターミナル1（天気配信ノード）
$ source ~/ros2_ws/install/setup.bash
$ ros2 run weather_alert weather_publisher --ros-args -p use_mock:=true -p period_sec:=2.0

# ターミナル2（鉄道運行情報配信ノード）
$ source ~/ros2_ws/install/setup.bash
$ ros2 run weather_alert train_publisher --ros-args -p use_mock:=true -p period_sec:=2.0

# ターミナル3（通知ノード）
$ source ~/ros2_ws/install/setup.bash
$ ros2 run weather_alert alert_notifier
```

## テスト

モックモードを使用して、ビルドからノード起動・トピック通信までを自動テストできます。

```bash
$ bash -xv ~/ros2_ws/src/weather_alert/test/test.bash
```

## データの出典・免責・お問い合わせ
- 本パッケージは、気象庁のウェブサイト上で公開されている防災情報JSONデータおよび公共交通オープンデータセンター（ODPT）から提供されたデータを利用しています。
- 提供されるデータの正確性・完全性・最新性は保証されません。実際の防災判断や移動の判断には、気象庁および各交通事業者の公式発表をあわせてご確認ください。
- **本パッケージの動作や表示内容に関して、交通事業者へ直接お問い合わせしないでください。** 

## ライセンス
- BSD-3-Clause（詳細は [LICENSE](./LICENSE) を参照してください）
