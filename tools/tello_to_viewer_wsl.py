#!python3
"""
Tello 巡检 → 3D Viewer 转换脚本 (WSL 版)
从 /mnt/c/Users/yolu/tello_project/ 读取数据

用法：
  python3 tello_to_viewer_wsl.py
  输出 inspection_data.json → 自动部署到 publishing/
"""

import csv
import json
from pathlib import Path

# ===== 路径 =====
TELLO_DIR = Path("/mnt/c/Users/yolu/tello_project")
PUBLISH_DIR = Path("/home/yolu/.openclaw/workspace/drone-digital-twin/G1_v0_public/publishing")

REVIEW_LABELS = TELLO_DIR / "review_labels.csv"
OUTPUT_JSON = PUBLISH_DIR / "inspection_data.json"

CHECKPOINT_POSITIONS = {
    "A-001": { "x": -80, "y": 110, "z": -60 },
    "B-002": { "x": 20, "y": 75, "z": 40 },
    "C-003": { "x": 100, "y": -50, "z": -30 },
}
DEFAULT_POSITION = { "x": 0, "y": 0, "z": 0 }
DEFAULT_MODEL = "aukerman"

VLM_LABEL_CN = {
    "true_crack_like": "疑似裂缝/破损",
    "normal_cable": "正常线缆/管线",
    "false_shadow": "阴影误报",
    "false_text": "文字/标签误报",
    "false_edge": "边缘/边框误报",
    "false_reflection": "反光误报",
    "unclear": "不确定",
}


def read_review_labels():
    if not REVIEW_LABELS.exists():
        print(f"⚠️ 没找到: {REVIEW_LABELS}")
        return {}

    labels = {}
    with open(REVIEW_LABELS, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            vlm_label = (row.get("vlm_label") or "").strip()
            if not vlm_label:
                continue
            review_id = (row.get("review_id") or "")
            image_file = (row.get("image_file") or "")
            cp_id = "A-001"
            for cid in CHECKPOINT_POSITIONS:
                if cid in review_id or cid in image_file:
                    cp_id = cid
                    break
            labels[cp_id] = {
                "label": vlm_label,
                "label_cn": VLM_LABEL_CN.get(vlm_label, vlm_label),
                "reason": (row.get("vlm_reason") or "").strip(),
                "confidence": float(row.get("vlm_confidence", "0.8")),
            }
    return labels


def convert():
    print("Tello → 3D Viewer (WSL)")

    # 找最新巡检 CSV
    insp_files = sorted(TELLO_DIR.glob("reports/main_demo_inspection_*.csv"),
                        key=lambda p: p.stat().st_mtime, reverse=True)
    insp_path = insp_files[0] if insp_files else None
    print(f"巡检CSV: {insp_path.name if insp_path else '无'}")

    # 读取巡检 CSV
    inspections = {}
    if insp_path:
        with open(insp_path, "r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                capture = row.get("截图文件", "")
                status = row.get("状态", "normal")
                issue = row.get("问题", "")
                conf = float(row.get("置信度", "0.5"))
                cp_id = "A-001"
                for cid in CHECKPOINT_POSITIONS:
                    if cid in capture or cid in issue:
                        cp_id = cid
                        break
                if cp_id not in inspections:
                    inspections[cp_id] = {"status": "normal", "confidence": 0.5, "issue": "未发现明显异常", "image": None}
                if status == "abnormal":
                    inspections[cp_id] = {"status": "abnormal", "confidence": conf, "issue": issue, "image": capture if capture else None}

    # VLM 复核
    vlm_results = read_review_labels()
    print(f"VLM复核: {len(vlm_results)} 条")

    # 合并
    all_cps = set(list(CHECKPOINT_POSITIONS.keys()) + list(inspections.keys()) + list(vlm_results.keys()))
    points = []
    for idx, cp_id in enumerate(sorted(all_cps), start=1):
        insp = inspections.get(cp_id, {})
        vlm = vlm_results.get(cp_id)
        status = insp.get("status", "normal")
        if vlm:
            if vlm["label"] == "true_crack_like":
                status = "abnormal"
            elif vlm["label"].startswith("false_"):
                status = "normal"
            elif vlm["label"] == "unclear":
                status = "uncertain"
        points.append({
            "id": f"INS-{idx:03d}",
            "checkpoint_id": cp_id,
            "name": f"巡检点 {cp_id}",
            "status": status,
            "confidence": insp.get("confidence", 0.5),
            "issue": insp.get("issue", "未发现明显异常"),
            "position": CHECKPOINT_POSITIONS.get(cp_id, DEFAULT_POSITION),
            "image": insp.get("image"),
            "vlm": vlm,
        })

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump({DEFAULT_MODEL: points}, f, ensure_ascii=False, indent=2)
    print(f"✅ 已发布: {OUTPUT_JSON} ({len(points)} 个巡检点)")


if __name__ == "__main__":
    convert()
