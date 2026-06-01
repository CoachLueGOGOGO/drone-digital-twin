# 无人机测绘项目 — 软件工具安装指南（新版WBS）

## 环境说明

本项目跨 **WSL2 (Linux)** 和 **Windows** 运行：
- **Python 脚本 / 数据处理** → WSL2（已就绪）
- **GUI 建模/航测软件** → Windows（建议直接装Windows版）

---

## ✅ 已安装（WSL2）

| 工具 | 用途 | 阶段 |
|------|------|------|
| Python 3.10.12 | 主开发环境 | 全部 |
| djitellopy | Tello 控制 | v1-G2 起 |
| opencv-python | 图像处理 | v1-G2 起 |
| numpy | 数值计算 | 全部 |

## ❓ 待安装（按阶段）

### v0 — G1 阶段（6/1-6/22）

**WebODM** — 摄影测量处理（核心工具）
- 安装方式：`docker pull opendronemap/odm` 或直接下载 NodeODM 桌面版
- 用途：公开航测数据 → 正射 + 点云 + Mesh
- 可选替代：直接用在线服务或 RealityScan

**RealityScan** (iOS/Android)
- 手机App，拍完直接建模
- App Store / 应用商店 搜 RealityScan 即可

**Blender**
- 官网 https://www.blender.org 下载 4.x 版
- 用途：Mesh查看、简单清理

**CloudCompare**
- 下载 https://www.danielgm.net/cc/
- 用途：点云查看、质检

### v1 — G2 阶段（6/23-7/20）

工具同上，重点是会用，不是安装。

### v2 — G4 阶段（8/14-9/10）

（自飞阶段前再装，不提前）

### v3 — G5 阶段（9/11-10/21）

**QGIS** — 制图与报告
- 官网 https://qgis.org 下载 Windows 版 (3.34+)
- 用途：制图模板、坐标管理、面积/土方计算

---

## ⚡ Python 环境验证

```bash
python3 -c "
from djitellopy import Tello
import cv2
import numpy as np
print('✅ 核心开发环境就绪')
"

```
