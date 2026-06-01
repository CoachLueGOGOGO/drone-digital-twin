# 外部数据协作 SOP v1

> 标准操作流程：从收到照片到交付 3D 模型
> 适用场景：别人提供照片，我们处理并交付
> 硬件约束：i5-11300H / 7.6GB RAM / 无 GPU

---

## 目录

1. [入门检查](#一入门检查--5分钟)
2. [快速验证](#二快速验证--10分钟)
3. [完整处理](#三完整处理--20分钟到2小时)
4. [纹理贴图内存修复](#四纹理贴图内存修复)
5. [发布上线](#五发布上线--10分钟)
6. [交付物](#六交付物)
7. [沟通模板](#七沟通模板)

---

## 一、入门检查（5 分钟）

收到数据后，先过一遍验收表。只看 **必退项**，有任何一条直接退回：

| 检查项 | 退回来的说法 |
|--------|------------|
| 照片 < 16 张 | 「照片太少，至少需要 20 张」 |
| 照片模糊 | 「照片模糊，请检查对焦和快门速度」 |
| 大面积过曝/欠曝 | 「曝光有问题」
| 格式不是 JPG | 「请输出 JPG 格式」
| 有人脸/车牌 | 「请打码」
| 全部同一角度 | 「没有环绕拍摄，无法重建 3D」

**退回模板：** 见[沟通模板-退回](#退回数据)

---

## 二、快速验证（10 分钟）

入门检查通过后，先不做完整处理。先跑 **快速验证** 到 opensfm 阶段，看 SfM 重建结果：

```bash
# 1. 把照片放到 Docker
mkdir -p /tmp/dataset_name/images
cp /path/to/photos/*.JPG /tmp/dataset_name/images/

# 2. 复制到 ODM 容器
docker cp /tmp/dataset_name/. node-odx-1:/tmp/dataset_name/

# 3. 只跑到 opensfm（看重建结果）
docker exec node-odx-1 bash /code/run.sh \
  --project-path /tmp --end-with opensfm \
  --feature-quality medium --min-num-features 5000 \
  dataset_name
```

**看结果：**
```bash
# 重建了多少张
docker exec node-odx-1 python3 -c "
import json
with open('/tmp/dataset_name/opensfm/reconstruction.json') as f:
    r = json.load(f)
for rec in r:
    print(f'{len(rec[\"shots\"])} shots, {len(rec[\"points\"])} points')
"
```

| 参与率 | 判定 |
|--------|------|
| ≥ 85% | ✅ 可以跑完整流程 |
| 60-85% | ⚠️ 能出模型但质量可能有瑕疵 |
| < 60% | ❌ 退回，要求补拍 |

---

## 三、完整处理（20 分钟到 2 小时）

快速验证通过后，跑完整流程。

### 3.1 标准命令（7.6GB 内存友好版）

```bash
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
```

### 3.2 内存不足时（常见于 > 50 张或高分辨率照片）

标准命令跑完后，检查纹理贴图是否成功：

```bash
docker exec node-odx-1 ls /tmp/dataset_name/odm_texturing/odm_textured_model_geo.obj
```

如果文件不存在（只看到 .conf 和空 tmp/），说明 texrecon 被 OOM 杀了。跳到[纹理贴图内存修复](#四纹理贴图内存修复)。

### 3.3 处理时间参考

| 场景 | 张数 | 有 GPS | 预计时间 |
|------|------|--------|---------|
| 小物体 | 20-30 | ❌ | 15-25 分钟 |
| 房间/近景 | 30-40 | ❌ | 25-40 分钟 |
| 航测 | 40-80 | ✅ | 40-70 分钟 |
| 大场景 | 80-120 | ✅ | 60-120 分钟（有 OOM 风险） |

---

## 四、纹理贴图内存修复

**症状：** `odm_texturing/` 目录只有 `.conf` 和空 `tmp/`，没有 `.obj`

**原因：** 7.6GB 内存不够 texrecon 跑 local seam leveling（Poisson 编辑）

**修复：**

```bash
# 1. 删掉失败的空输出
docker exec node-odx-1 rm -rf /tmp/dataset_name/odm_texturing/

# 2. 手动跑 texrecon，跳过内存杀手
docker exec node-odx-1 bash -c '
mkdir -p /tmp/dataset_name/odm_texturing && \
/code/SuperBuild/install/bin/texrecon \
  /tmp/dataset_name/opensfm/undistorted/reconstruction.nvm \
  /tmp/dataset_name/odm_meshing/odm_mesh.ply \
  /tmp/dataset_name/odm_texturing/odm_textured_model_geo \
  -d gmi -o gauss_clamping -t none \
  --no_intermediate_results \
  --skip_local_seam_leveling \
  --num_threads=8 \
  --max_texture_size=8192
'

# 3. 从 odm_georeferencing 继续跑完
docker exec node-odx-1 bash /code/run.sh \
  --project-path /tmp \
  --rerun-from odm_georeferencing \
  --mesh-octree-depth 9 --pc-las \
  dataset_name
```

---

## 五、发布上线（10 分钟）

### 5.1 复制模型到发布目录

```bash
PUBLISH="/home/yolu/.openclaw/workspace/drone-digital-twin/G1_v0_public/publishing/dataset_name"
mkdir -p $PUBLISH

# 纹理模型
docker cp node-odx-1:/tmp/dataset_name/odm_texturing/odm_textured_model_geo.obj $PUBLISH/
docker cp node-odx-1:/tmp/dataset_name/odm_texturing/odm_textured_model_geo.mtl $PUBLISH/
docker cp node-odx-1:/tmp/dataset_name/odm_texturing/odm_textured_model_geo.conf $PUBLISH/
for f in $(docker exec node-odx-1 ls /tmp/dataset_name/odm_texturing/ | grep -E "\.png$|\.jpg$"); do
  docker cp node-odx-1:/tmp/dataset_name/odm_texturing/$f $PUBLISH/
done

# 正射影像
docker cp node-odx-1:/tmp/dataset_name/odm_orthophoto/odm_orthophoto.tif $PUBLISH/

# 报告
docker cp node-odx-1:/tmp/dataset_name/odm_report/report.pdf $PUBLISH/

# 点云（可选）
docker cp node-odx-1:/tmp/dataset_name/odm_georeferencing/odm_georeferenced_model.laz $PUBLISH/ 2>/dev/null || true
```

### 5.2 更新网站页面

**viewer.html** — 加选项和模型定义（搜索 `mygla:` 位置照着加）
**gallery.html** — 加导航按钮和 models 对象
**index.html** — 加卡片和文档链接

验证：
```bash
for url in \
  "http://127.0.0.1:9999/index.html" \
  "http://127.0.0.1:9999/viewer.html?model=dataset_name" \
  "http://127.0.0.1:9999/gallery.html?model=dataset_name" \
  "http://127.0.0.1:9999/dataset_name/odm_textured_model_geo.obj" \
  "http://127.0.0.1:9999/dataset_name/report.pdf"; do
  echo "$url: $(curl -s -o /dev/null -w '%{http_code}' "$url")"
done
# 全部返回 200 才算上线成功
```

---

## 六、交付物

| 交付物 | 格式 | 说明 |
|--------|------|------|
| 纹理 3D 模型 | OBJ + MTL + PNG | Three.js/Blender 可直接打开 |
| 正射影像 | GeoTIFF | 有 GPS 带地理坐标，无 GPS 伪参考 |
| 点云 | LAS | 可导入 QGIS/CloudCompare |
| 处理报告 | PDF | ODM 自动生成 |
| 在线查看 | URL | 发链接给对方 |

---

## 七、沟通模板

### 接收数据后

```
收到照片，一共 XX 张。我先检查一下质量，没问题的话就开始处理。
预计 XX 小时内出结果，好了发你链接。
```

### 退回数据

```
感谢发来的照片，检查了一下有几个问题：

❌ [问题1]
❌ [问题2]

建议：
✅ [具体改进方向]
✅ 可以参考这份采集指南：[链接]

如果能按建议补拍，重新发我一次就好。
```

### 交付

```
模型做好了，在线查看地址：[URL]

交付内容：
• 3D 模型（OBJ）— 可拖拽旋转查看
• 正射影像 — [有/无 GPS 坐标]
• 点云数据
• 处理报告

有什么问题随时说。
```

---

## 八、参数速查

| 参数 | 默认 | 我们的值 | 原因 |
|------|------|---------|------|
| mesh-octree-depth | 11 | **9** | 降网格复杂度，省内存 |
| mesh-size | 200000 | **150000** | 减少顶点数 |
| orthophoto-resolution | 5 | **10** | 降低正射分辨率 |
| feature-quality | high | **medium** | 省内存 |
| min-num-features | 10000 | **5000** | 减少计算量 |
| matcher-neighbors | 0 | **8** | 限制匹配邻居数 |
| pc-las | false | **true** | 输出 LAS 点云 |

---

## 九、已知问题清单

| 问题 | 概率 | 处理方式 |
|------|------|---------|
| texrecon OOM（local seam leveling） | 经常 | 手动跑 + `--skip_local_seam_leveling` |
| 下载 GitHub 数据集失败 | 常见 | 用 raw.githubusercontent.com 单张下载 |
| openmvs 深度图跑一半卡住 | 偶发 | 等，可能某张图特别难算 |
| 内存不足 7.6GB 导致进程被 kill | 经常 | 降低 mesh-octree-depth 或减少张数 |
| 部分照片损坏/不可读 | 偶发 | 跳过，不影响整体 |
