# SPDX-FileCopyrightText: 2026 Aruto Katsuno
# SPDX-License-Identifier: BSD-3-Clause

import json
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class AlertNotifier(Node):
    def __init__(self):
        super().__init__('alert_notifier')
        self.sub_ = self.create_subscription(
            String, 'weather_info', self.on_weather, 10
        )
        self.train_sub_ = self.create_subscription(
            String, 'train_status', self.on_train, 10
        )
        self.pub_ = self.create_publisher(String, 'weather_advice', 10)
        self.get_logger().info('alert_notifier を起動しました')

    def on_weather(self, msg: String):
        try:
            info = json.loads(msg.data)
        except json.JSONDecodeError:
            self.get_logger().warn(f'JSON解析エラー: {msg.data}')
            return

        area = info.get('area', '不明')
        weather = info.get('weather', '')
        pop = info.get('pop', '不明')
        alert = info.get('alert', 'なし')

        advices = []
        if alert != 'なし':
            advices.append(f'【防災警報】{alert}が発表されています！')
        if '雨' in weather or '雪' in weather:
            advices.append('傘や雨具の準備をおすすめします。')
        if pop.endswith('%') and int(pop[:-1]) >= 50:
            advices.append(f'降水確率が高めです（{pop}）。')

        if not advices:
            advices.append('特に大きな気象リスクはありません。')

        summary = f'[{area}] 天気: {weather} / 降水確率: {pop} -> ' + ' '.join(advices)

        out = String()
        out.data = summary
        self.pub_.publish(out)

        if alert != 'なし':
            self.get_logger().warn(summary)
        else:
            self.get_logger().info(summary)

    def on_train(self, msg: String):
        try:
            data = json.loads(msg.data)
        except json.JSONDecodeError:
            self.get_logger().warn(f'運行情報JSON解析エラー: {msg.data}')
            return

        fetched_at = data.get('fetched_at', '不明')
        for line in data.get('lines', []):
            railway = line.get('railway', '不明')
            status = line.get('status', '')
            summary = f'[運行情報 {fetched_at}] {railway}: {status}'

            out = String()
            out.data = summary
            self.pub_.publish(out)

            if '遅れ' in status or '見合わせ' in status or '運休' in status:
                self.get_logger().warn(summary)
            else:
                self.get_logger().info(summary)


def main(args=None):
    rclpy.init(args=args)
    node = AlertNotifier()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
