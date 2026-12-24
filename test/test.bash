# SPDX-FileCopyrightText: 2026 Aruto Katsuno
# SPDX-License-Identifier: BSD-3-Clause

#!/bin/bash

dir=~
[ "$1" != "" ] && dir="$1"

cd $dir/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash

timeout 10 ros2 launch weather_alert weather_alert.launch.py use_mock:=true period_sec:=1.0 > /tmp/weather_alert.log
cat /tmp/weather_alert.log
cat /tmp/weather_alert.log | grep '大雨警報'
cat /tmp/weather_alert.log | grep '習志野線'
