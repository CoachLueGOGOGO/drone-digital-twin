# Drone Digital Twin

无人机测绘建模与数字孪生流程项目。

核心定位：先用公开数据、外部协作数据和低成本自采数据跑通“采集 -> 建模 -> 展示 -> 交付”的闭环，再倒推真实采集要求和商业交付能力。

## 当前结构

- `00_docs/`：项目定位、目标、软件环境记录
- `wbs-tracker/`：任务拆解、版本记录、目录说明
- `G1_v0_public/`：公开数据粗闭环成果和本地展示页
- `G2_v1_mixed/`：混合数据验证阶段
- `G3_external/`：外部数据协作和验收文档
- `tools/`：辅助脚本

## 相关项目

Tello AI 巡检原型建议作为独立仓库维护：`C:\Users\yolu\tello_project`。
本仓库中的 `tello_project/` 副本不再作为主维护版本。

## 本地展示

G1 展示页位于：

```powershell
cd C:\Users\yolu\Desktop\drone-digital-twin\G1_v0_public\publishing
python server.py 8000
```

然后打开：`http://localhost:8000/index.html`
