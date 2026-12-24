# SPDX-FileCopyrightText: 2026 Aruto Katsuno
# SPDX-License-Identifier: BSD-3-Clause

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    area_code_arg = DeclareLaunchArgument(
        'area_code', default_value='130000',
        description='気象庁の地域コード（例: 130000=東京都）'
    )
    operator_arg = DeclareLaunchArgument(
        'operator', default_value='odpt.Operator:TokyoMetro',
        description='ODPTの事業者コード（例: odpt.Operator:TokyoMetro）'
    )
    use_mock_arg = DeclareLaunchArgument(
        'use_mock', default_value='false',
        description='trueにするとテスト用のダミーデータを使用'
    )
    period_sec_arg = DeclareLaunchArgument(
        'period_sec', default_value='60.0',
        description='取得・配信の間隔（秒）'
    )

    weather_pub = Node(
        package='weather_alert',
        executable='weather_publisher',
        name='weather_publisher',
        output='screen',
        parameters=[{
            'area_code': ParameterValue(LaunchConfiguration('area_code'), value_type=str),
            'use_mock': ParameterValue(LaunchConfiguration('use_mock'), value_type=bool),
            'period_sec': ParameterValue(LaunchConfiguration('period_sec'), value_type=float),
        }]
    )

    train_pub = Node(
        package='weather_alert',
        executable='train_publisher',
        name='train_publisher',
        output='screen',
        parameters=[{
            'operator': ParameterValue(LaunchConfiguration('operator'), value_type=str),
            'use_mock': ParameterValue(LaunchConfiguration('use_mock'), value_type=bool),
            'period_sec': ParameterValue(LaunchConfiguration('period_sec'), value_type=float),
        }]
    )

    alert_sub = Node(
        package='weather_alert',
        executable='alert_notifier',
        name='alert_notifier',
        output='screen',
    )

    return LaunchDescription([
        area_code_arg,
        operator_arg,
        use_mock_arg,
        period_sec_arg,
        weather_pub,
        train_pub,
        alert_sub,
    ])
