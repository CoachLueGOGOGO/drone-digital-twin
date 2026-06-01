#!/usr/bin/env python3
"""
Tello 自动采图脚本
用途：G1.3 阶段 — 沿航线自动拍照，保存到本地
用法：python3 tello_capture.py [--count 100]

输出：./capture_photos/ 目录下的编号照片
"""

import os
import argparse
import time
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

try:
    import cv2
    from djitellopy import Tello
except ImportError:
    log.error("请先安装依赖: pip3 install djitellopy opencv-python-headless")
    exit(1)


def parse_args():
    parser = argparse.ArgumentParser(description="Tello 自动采图脚本")
    parser.add_argument("--count", type=int, default=100, help="拍照数量 (默认100)")
    parser.add_argument("--interval", type=float, default=0.5, help="拍照间隔秒数 (默认0.5)")
    parser.add_argument("--out", type=str, default="./capture_photos", help="输出目录")
    return parser.parse_args()


def main():
    args = parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(exist_ok=True)
    
    tello = Tello()
    
    log.info("连接 Tello EDU...")
    tello.connect()
    battery = tello.get_battery()
    log.info(f"✅ 连接成功，电量: {battery}%")
    
    if battery < 20:
        log.warning("⚠️ 电量低，建议充电后使用")
        return
    
    tello.streamon()
    time.sleep(2)
    
    frame_read = tello.get_frame_read()
    
    log.info(f"开始采图: 目标 {args.count} 张，间隔 {args.interval}s")
    log.info(f"保存到: {out_dir.resolve()}")
    
    captured = 0
    while captured < args.count:
        frame = frame_read.frame
        if frame is None:
            time.sleep(0.1)
            continue
        
        filename = out_dir / f"photo_{captured:04d}.jpg"
        cv2.imwrite(str(filename), frame)
        captured += 1
        
        if captured % 10 == 0:
            log.info(f"已拍照: {captured}/{args.count}")
        
        time.sleep(args.interval)
    
    tello.streamoff()
    log.info(f"🎉 采图完成! 共 {captured} 张，保存在 {out_dir}")


if __name__ == "__main__":
    main()
