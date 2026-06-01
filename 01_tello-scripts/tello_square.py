#!/usr/bin/env python3
"""
Tello 自动方形航线脚本
用途：G1.2 阶段 — Python控制Tello完成方形航线
用法：python3 tello_square.py

前置条件：djitellopy 已安装 (pip3 install djitellopy)
飞行环境：室内空旷区域，2m×2m 以上空间
"""

import time
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

try:
    from djitellopy import Tello
except ImportError:
    log.error("请先安装 djitellopy: pip3 install djitellopy")
    exit(1)

# 飞行参数 (cm)
SIDE_LENGTH = 80   # 边长
ALTITUDE = 60      # 飞行高度
SPEED = 30         # 速度 cm/s


def main():
    tello = Tello()
    
    log.info("连接 Tello EDU...")
    tello.connect()
    battery = tello.get_battery()
    log.info(f"✅ 连接成功，电量: {battery}%")
    
    if battery < 20:
        log.warning("⚠️ 电量低于20%，建议充电后重试")
        return
    
    tello.set_speed(SPEED)
    
    log.info(f"起飞 → 高度 {ALTITUDE}cm")
    tello.takeoff()
    tello.move_up(ALTITUDE)
    time.sleep(1)
    
    # 方形航线：前→右→后→左
    for i, direction in enumerate(["前进", "右移", "后退", "左移"]):
        log.info(f"  [{i+1}/4] {direction} {SIDE_LENGTH}cm")
        
        if direction == "前进":
            tello.move_forward(SIDE_LENGTH)
        elif direction == "右移":
            tello.move_right(SIDE_LENGTH)
        elif direction == "后退":
            tello.move_back(SIDE_LENGTH)
        elif direction == "左移":
            tello.move_left(SIDE_LENGTH)
        
        time.sleep(1)
    
    log.info("降落")
    tello.land()
    
    log.info("🎉 方形航线完成！")


if __name__ == "__main__":
    main()
