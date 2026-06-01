# 目录清单

```
drone-digital-twin/
│
├── 00_docs/                  # 项目文档
│   ├── PROJECT_GOALS.md      # 项目目标与时间线
│   ├── POSITIONING.md        # 角色定位说明（G0.1交付物）
│   └── SOFTWARE_SETUP.md     # 软件安装记录
│
├── wbs-tracker/              # 进度管理
│   ├── TASK_TRACKER.md       # WBS任务追踪
│   ├── VERSION_LOG.md        # 版本记录表
│   └── DIRECTORY_MANIFEST.md # 本文件
│
├── data/                     # 数据
│   ├── 01_public-samples/    # 公开样例数据（G1用）
│   │   ├── aerial/           #   航测样例
│   │   └── close-range/      #   近景样例
│   ├── 02_self-captured/     # 自采数据（G2用）
│   │   ├── tello/            #   Tello拍摄
│   │   └── phone/            #   手机拍摄
│   ├── 03_external/          # 外部协作数据（G3用）
│   │   ├── photos/           #   原始照片
│   │   └── meta/             #   来源/设备信息
│   ├── 04_flight-data/       # 自飞数据（G4用）
│   │   ├── raw/              #   原始航片
│   │   └── logs/             #   飞行日志
│   ├── 05_processed/         # 处理成果
│   │   ├── ortho/            #   正射影像 GeoTIFF
│   │   ├── pointcloud/       #   点云 LAS/PLY
│   │   ├── meshes/           #   模型 GLB/OBJ
│   │   ├── reports/          #   报告/图件 PDF
│   │   └── screenshots/      #   过程截图
│   └── 06_archive/           # 旧版本/备份
│
├── G1_v0_public/             # G1工作区
├── G2_v1_mixed/              # G2工作区
├── G3_external/              # G3工作区
├── G4_targeted-flight/       # G4工作区
├── G5_delivery/              # G5工作区
├── G6_digital-twin/          # G6工作区
│
├── tools/                    # 脚本工具
│   └── ...                   # Python脚本等
│
├── 01_tello-scripts/         # （旧目录，已归档）
├── 02_close-range-modeling/  # （旧目录，已归档）
├── 03_aerial-survey/         # （旧目录，已归档）
├── 04_commercial-delivery/   # （旧目录，已归档）
├── 05_digital-twin-web/      # （旧目录，已归档）
└── 06_commercialization/     # （旧目录，已归档）
```

## 命名规则

| 类型 | 格式 | 示例 |
|------|------|------|
| 数据目录 | `NN_类别` | `01_public-samples` |
| 阶段目录 | `G阶段_关键词` | `G1_v0_public` |
| 数据文件 | `来源_日期_描述.扩展名` | `tello_desk_20260601_001.jpg` |
| 模型文件 | `场景_版本_格式.扩展名` | `table_v0.glb` |
| 报告 | `日期_类型_描述.pdf` | `20260622_v0_fuban.pdf` |

## 备注

旧版目录（01_tello-scripts/ 等）保留不动，后续阶段成果统一放入新版 G 系列目录。
