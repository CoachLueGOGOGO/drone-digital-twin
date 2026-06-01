#!/usr/bin/env python3
"""
Tello EDU 基础控制测试脚本
用途：G1.1 阶段 — 验证 Tello 连接与基本控制
用法：python3 tello_basic_test.py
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


def main():
    tello = Tello()
    
    log.info("正在连接 Tello...")
    tello.connect()
    battery = tello.get_battery()
    log.info(f"连接成功！电量: {battery}%")
    
    if battery < 15:
        log.warning("电量不足，建议充电后再试")
        return
    
    log.info("起飞")
    tello.takeoff()
    time.sleep(2)
    
    log.info("上升")
    tello.move_up(50)
    time.sleep(2)
    
    log.info("向前")
    tello.move_forward(50)
    time.sleep(2)
    
    log.info("向右")
    tello.move_right(50)
    time.sleep(2)
    
    log.info("向后")
    tello.move_back(50)
    time.sleep(2)
    
    log.info("向左 (回到原点附近)")
    tello.move_left(50)
    time.sleep(2)
    
    log.info("降落")
    tello.land()
    
    log.info("测试完成 ✅")


if __name__ == "__main__":
    main()
