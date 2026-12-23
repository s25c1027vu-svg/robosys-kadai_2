# SPDX-FileCopyrightText: 2026 Aruto Katsuno
# SPDX-License-Identifier: BSD-3-Clause

import json
import urllib.request
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class WeatherPublisher(Node):
    def __init__(self):
        super().__init__('weather_publisher')

        # パラメータ宣言（起動時に変更可能）
        self.declare_parameter('area_code', '130000')  # デフォルト: 東京都
        self.declare_parameter('use_mock', False)      # Trueでダミーデータ使用
        self.declare_parameter('period_sec', 10.0)     # 配信間隔（秒）

        self.pub_ = self.create_publisher(String, 'weather_info', 10)
        period = self.get_parameter('period_sec').get_parameter_value().double_value
        self.timer_ = self.create_timer(period, self.on_timer)
        self.get_logger().info('weather_publisher を起動しました')

    def fetch_jma_forecast(self, area_code: str) -> dict:
        url = f'https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.json'
        req = urllib.request.Request(url, headers={'User-Agent': 'ros2-weather-alert'})
        with urllib.request.urlopen(req, timeout=5.0) as res:
            data = json.loads(res.read().decode('utf-8'))

        ts0 = data[0]['timeSeries'][0]
        area = ts0['areas'][0]
        area_name = area['area']['name']
        weather = area['weathers'][0].replace('\u3000', ' ')

        # 降水確率（popsを持つtimeSeriesを探す）
        pop = '不明'
        for ts in data[0]['timeSeries']:
            if 'areas' in ts and ts['areas'] and 'pops' in ts['areas'][0]:
                pops = [p for p in ts['areas'][0]['pops'] if p != '']
                if pops:
                    pop = f'{pops[0]}%'
                break

        return {
            'area': area_name,
            'weather': weather,
            'pop': pop,
            'alert': 'なし',
            'source': '気象庁JSON'
        }

    def get_mock_data(self) -> dict:
        return {
            'area': 'テスト地域',
            'weather': '大雨 雷 を伴う',
            'pop': '90%',
            'alert': '大雨警報',
            'source': 'モックデータ'
        }

    def on_timer(self):
        area_code = self.get_parameter('area_code').get_parameter_value().string_value
        use_mock = self.get_parameter('use_mock').get_parameter_value().bool_value

        try:
            info = self.get_mock_data() if use_mock else self.fetch_jma_forecast(area_code)
        except Exception as e:
            self.get_logger().error(f'天気情報の取得に失敗しました: {e}')
            return

        msg = String()
        msg.data = json.dumps(info, ensure_ascii=False)
        self.pub_.publish(msg)
        self.get_logger().info(f'配信: {msg.data}')


def main(args=None):
    rclpy.init(args=args)
    node = WeatherPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
