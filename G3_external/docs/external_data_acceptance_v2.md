# 外部数据验收表 v2

> 用途：别人发来照片后，用这张表判断「能收下处理」还是「退回补拍」
> 目标：在花时间跑 ODM 之前，先判断数据质量
>
> 更新：v2 基于 Copr（41 张 Canon 单反，无 GPS）实操经验补充

---

## 一、快速筛选（5 分钟）

收到数据后，先扫一遍，以下任何一项不通过直接退回：

| # | 检查项 | 通过标准 | 退回条件 |
|---|--------|---------|---------|
| 1 | 照片数量 | ≥ 20 张 | < 16 张 → 退回，「照片太少，至少需要 20 张」 |
| 2 | 照片清晰度 | 100% 放大边缘不糊 | 模糊 → 退回，「照片模糊，请检查对焦和快门速度」 |
| 3 | 曝光 | 不过曝、不欠曝 | 大面积过曝/欠曝 → 退回 |
| 4 | 文件格式 | JPG 或 TIFF | RAW/HEIC/PNG → 退回，「请输出 JPG 格式」 |
| 5 | 无隐私问题 | 无人脸、车牌、敏感信息 | 有人脸/车牌 → 打码或退回 |
| 6 | **光线一致性** (新增) | 照片间亮度无明显跳变 | 一半亮一半暗 → 退回，「光线不一致会导致匹配失败」 |
| 7 | **角度覆盖** (新增) | 有明显环绕轨迹 | 全部同一角度 → 退回，「没有环绕，无法重建 3D」 |

---

## 二、质量分级

### A 级 — 直接处理 🟢

| 条件 | 说明 |
|------|------|
| 照片 ≥ 40 张 | 有冗余，容错率高 |
| 有 GPS 信息 | 可以地理参考和自动加速匹配 |
| 重叠率 > 70% | 特征匹配容易 |
| 光线均匀 | 没有大阴影或反光 |
| 分辨率一致 | 没有混合不同相机/手机拍的照片 |

**处理方式：** 直接进 ODM 完整流程

### B 级 — 能处理但有风险 🟡

| 条件 | 说明 |
|------|------|
| 照片 20-40 张 | 够用但边缘 |
| **无 GPS** | **也能跑（BOW 匹配），但没有地理参考，输出坐标不可用** |
| 重叠率 50-70% | 可能 1-3 张不参与重建 |
| 光线局部不佳 | 部分照片暗或过曝 |
| 混合了不同焦距 | 可能影响重建稳定性 |
| **近景拍摄（< 2m 物距）** (新增) | **无 GPS + 近景，匹配难度增大，需要更高重叠率** |

**处理方式：** 先进 ODM 到 opensfm 阶段做快速验证

```bash
# 快速验证（5-10分钟）
docker exec node-odx-1 bash /code/run.sh \
  --project-path /tmp --end-with opensfm --feature-quality medium \
  dataset_name

# 看输出，如果 usable images > 80% 就继续跑完整流程
```

### C 级 — 建议退回 🔴

| 条件 | 说明 |
|------|------|
| 照片 < 20 张 | 大概率重建失败 |
| 大面积模糊 | 特征点不够 |
| 重叠率 < 40% | OpenSfM 会失败 |
| 大量照片过曝 | 纹理丢失 |
| 单张分辨率低于 2MP | 纹理精度不够 |
| **照片间亮度/色温差异过大** (新增) | **匹配困难，重建不稳定** |

**处理方式：** 退回，附具体原因和补拍建议

---

## 三、无 GPS 场景专项说明 (新增)

Copr（41 张 Canon 单反，场景：室内物体）验证：

### 3.1 无 GPS 时的情况
- ODM 自动切换到 **BOW 匹配**（词汇树匹配），不依赖 GPS 邻居约束
- 特征提取自动切换到 **HAHOG** 特征（比 SIFT 更适合无 GPS 场景）
- 重建质量与有 GPS 基本一致，但匹配时间增加约 50%
- **最终模型没有地理坐标**，正射影像会在赤道附近做伪地理参考

### 3.2 无 GPS 对贡献者的额外要求
- **重叠率需要更高**（建议 75-85%），因为没有 GPS 约束只能靠视觉匹配
- **光线一致性更重要**——光线突变会让特征匹配变困难
- **尽量提供场景草图或标注拍摄顺序**，处理时可以辅助排查

### 3.3 无 GPS 数据的处理参数建议（7.6GB RAM 环境）

```bash
# 标准处理（推荐 — 内存友好版）
docker exec node-odx-1 bash /code/run.sh \
  --project-path /tmp \
  --mesh-octree-depth 9 \
  --mesh-size 150000 \
  --orthophoto-resolution 10 \
  --feature-quality medium \
  --matcher-neighbors 8 \
  --min-num-features 5000 \
  --pc-las \
  dataset_name

# 如果内存仍然不足（process killed），加上：
# --texturing-skip-global-seam-leveling
# 然后手动跑 texrecon 加 --skip_local_seam_leveling
```

参数解释：
| 参数 | 数值 | 为什么要改 |
|------|------|-----------|
| `--mesh-octree-depth` | 9（默认11） | 降低网格复杂度，减少纹理贴图内存 |
| `--mesh-size` | 150000（默认200000） | 减少顶点数，节省内存 |
| `--orthophoto-resolution` | 10（默认5） | 降低正射分辨率，减少渲染时间 |
| `--feature-quality` | medium（默认high） | 减少特征提取内存 |
| `--min-num-features` | 5000（默认10000） | 减少特征匹配计算量 |
| `--matcher-neighbors` | 8 | 限制每张图匹配的邻居数 |

### 3.4 内存爆了怎么办（Copr 踩坑记录）

**症状：** texrecon 进程被 kill（返回码 137），`odm_texturing/` 目录只有 `.conf` 和空 `tmp/`

**原因：** texrecon 的 **local seam leveling**（局部泊松编辑）步骤极度吃内存。Copr 场景下需要 ~6GB+，超过 7.6GB 上限。

**修复方法（已验证可行）：**
```bash
# 1. 删掉失败的空输出
docker exec node-odx-1 rm -rf /tmp/copr_v2/odm_texturing/

# 2. 手动跑 texrecon，跳过内存杀手
docker exec node-odx-1 bash -c '
mkdir -p /tmp/copr_v2/odm_texturing && \
/code/SuperBuild/install/bin/texrecon \
  /tmp/copr_v2/opensfm/undistorted/reconstruction.nvm \
  /tmp/copr_v2/odm_meshing/odm_mesh.ply \
  /tmp/copr_v2/odm_texturing/odm_textured_model_geo \
  -d gmi -o gauss_clamping -t none \
  --no_intermediate_results \
  --skip_local_seam_leveling \
  --num_threads=8 \
  --max_texture_size=8192
'

# 3. 再从 odm_georeferencing 继续跑剩余阶段
docker exec node-odx-1 bash /code/run.sh \
  --project-path /tmp \
  --rerun-from odm_georeferencing \
  --mesh-octree-depth 9 --pc-las \
  dataset_name
```

---

## 四、退回模板

发给人家的消息，直接复制：

```
感谢发来的照片，我检查了一下有几个问题：

❌ [问题1：照片模糊 / 数量不够 / 重叠不足]
❌ [问题2：曝光有问题 / 缺角度 / 光线不一致]

建议：
✅ [具体改进方向]
✅ 可以参考这份采集指南：[链接到采集指南]

如果能按建议补拍，重新发我一次就好。
```

---

## 五、交付标准

通过验收的数据，处理完成后交付：

| 交付物 | 格式 | 说明 |
|--------|------|------|
| 纹理 3D 模型 | OBJ + MTL + PNG | 可直接在 Three.js/Blender 中打开 |
| 正射影像 | GeoTIFF | 有 GPS 时带地理坐标；无 GPS 时伪地理参考 |
| 点云 | LAS | 可导入 QGIS/CloudCompare |
| 处理报告 | PDF | ODM 自动生成的报告 |
| 模型查看页 | URL | Three.js 在线查看链接 |

---

## 六、外部数据常见问题

| 问题 | 实际案例类比 | 处理方式 |
|------|------------|---------|
| 用手机拍但用了全景模式 → 照片被裁切拼接 | 不可用 | 退回，要求用普通拍照模式 |
| 同一个场景混合了不同设备拍的照片 | 焦距/白平衡不一致 | 退回，要求同一设备 |
| 拍了一半电池没电了 → 缺一半角度 | Banana 16 张 2 张未参与 | 退回补拍缺失角度 |
| 发来的是视频而不是照片 | 不能用 | 退回，视频截图不可用于摄影测量 |
| 照片全部同一角度（没环绕） | 无法重建 | 退回，要求环绕拍摄 |
| 拍了 100 张但全是同一位置 | Mygla 29 张覆盖不足 | 退回，要求移动拍摄位置 |
| **单一光源方向 + 深阴影** (新增) | **特征点在阴影区域无法提取** | 退回，要求均匀光源或补光 |
| **无 GPS + 大面积重复纹理** (新增) | **地板砖/墙面 → 匹配错乱** | 退回，要求在纹理丰富区域增加拍摄 |

---

## 七、备注

- **核心原则：退回不是得罪人，是在帮对方省时间。** 跑一次 ODM 几十分钟甚至几小时，如果数据不行，你和他都浪费时间。
- **尽量让对方提供拍摄顺序或场景草图**，尤其无 GPS 数据。
- 第一次合作的供稿人，先发采集需求单，再收数据。
- 合作顺利的供稿人，可以长期合作，标准可以适当放宽到 B 级。
