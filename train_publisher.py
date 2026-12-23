# SPDX-FileCopyrightText: 2026 Aruto Katsuno
# SPDX-License-Identifier: BSD-3-Clause

from datetime import datetime, timezone, timedelta
import json
import os
import urllib.parse
import urllib.request
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class TrainPublisher(Node):
    def __init__(self):
        super().__init__('train_publisher')

        self.declare_parameter('operator', 'odpt.Operator:TokyoMetro')
        self.declare_parameter('use_mock', False)
        self.declare_parameter('period_sec', 300.0)  # 高頻度アクセス防止のため5分間隔

        self.pub_ = self.create_publisher(String, 'train_status', 10)
        period = self.get_parameter('period_sec').get_parameter_value().double_value
        use_mock = self.get_parameter('use_mock').get_parameter_value().bool_value
        if not use_mock and period < 60.0:
            self.get_logger().warn('API負荷軽減のため、実データ取得間隔は60秒以上に制限します')
            period = 60.0

        self.timer_ = self.create_timer(period, self.on_timer)
        self.get_logger().info('train_publisher を起動しました')

    def now_jst_iso(self) -> str:
        jst = timezone(timedelta(hours=9))
        return datetime.now(jst).isoformat(timespec='seconds')

    def fetch_odpt_train_info(self, operator: str, token: str) -> dict:
        query = urllib.parse.urlencode({
            'odpt:operator': operator,
            'acl:consumerKey': token,
        })
        url = f'https://api.odpt.org/api/v4/odpt:TrainInformation?{query}'
        req = urllib.request.Request(url, headers={'User-Agent': 'ros2-weather-alert'})
        with urllib.request.urlopen(req, timeout=10.0) as res:
            items = json.loads(res.read().decode('utf-8'))

        lines = []
        for item in items:
            railway = item.get('odpt:railway', '不明な路線')
            text_dict = item.get('odpt:trainInformationText', {})
            info_text = text_dict.get('ja', '情報なし')
            lines.append({'railway': railway, 'status': info_text})

        return {
            'operator': operator,
            'lines': lines,
            'fetched_at': self.now_jst_iso(),
            'source': '公共交通オープンデータセンター(ODPT)'
        }

    def get_mock_data(self) -> dict:
        # 規約遵守のため、実データではなく自作の架空データを使用
        return {
            'operator': '千葉工大鉄道',
            'lines': [
                {'railway': '習志野線', 'status': '強風の影響で一部列車に遅れが出ています（テスト）'}
            ],
            'fetched_at': self.now_jst_iso(),
            'source': 'モックデータ'
        }

    def on_timer(self):
        operator = self.get_parameter('operator').get_parameter_value().string_value
        use_mock = self.get_parameter('use_mock').get_parameter_value().bool_value

        if use_mock:
            data = self.get_mock_data()
        else:
            token = os.environ.get('ODPT_ACCESS_TOKEN', '')
            if not token:
                self.get_logger().warn(
                    '環境変数 ODPT_ACCESS_TOKEN が未設定のため運行情報取得をスキップします'
                    '（テスト時は use_mock:=true を指定してください）'
                )
                return
            try:
                data = self.fetch_odpt_train_info(operator, token)
            except Exception as e:
                self.get_logger().error(f'運行情報の取得に失敗しました: {e}')
                return

        msg = String()
        msg.data = json.dumps(data, ensure_ascii=False)
        self.pub_.publish(msg)
        self.get_logger().info(f'運行情報配信: {msg.data}')


def main(args=None):
    rclpy.init(args=args)
    node = TrainPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
