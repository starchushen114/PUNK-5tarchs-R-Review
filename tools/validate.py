#!/usr/bin/env python3
"""校验 data/ 下的资源能否被 Punklorde 正确解析。

Punklorde 的资源解析是强类型的（例如 `json['lat'] as double`），
写错一个类型 App 会直接抛 TypeError 而不是给出友好提示，
所以新增/修改轨迹后请先跑一遍本脚本。

用法（在仓库根目录）：
    python tools/validate.py
"""
import json
import math
import os
import sys

ROOT = "data"
R_EARTH = 6371000.0
errors = []
warnings = []


def load(rel):
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        errors.append(f"{rel}: 文件不存在")
        return None
    raw = open(path, "rb").read()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{rel}: 含 UTF-8 BOM，Dart 的 jsonDecode 会失败")
        raw = raw[3:]
    try:
        return json.loads(raw.decode("utf-8"))
    except Exception as e:
        errors.append(f"{rel}: JSON 解析失败 -> {e}")
        return None


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def hav(a, b):
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * R_EARTH * math.asin(math.sqrt(h))


def read_index(name):
    idx = load(f"{name}/index.json")
    if idx is None:
        return {}
    if not isinstance(idx.get("map"), list):
        errors.append(f"{name}/index.json: 顶层必须是 {{\"map\": [...]}}")
        return {}
    out = {}
    for i, e in enumerate(idx["map"]):
        for k in ("id", "name", "path"):
            if not isinstance(e.get(k), str):
                errors.append(f"{name}/index.json[{i}]: 字段 {k} 必须是 string")
        if isinstance(e.get("id"), str):
            out[e["id"]] = e
    return out


def main():
    mp_idx = read_index("MotionProfile")
    vp_idx = read_index("VirtualPath")

    print(f"索引: MotionProfile {len(mp_idx)} 条 / VirtualPath {len(vp_idx)} 条")
    print()

    # ---------- VirtualPath ----------
    print("虚拟路径:")
    for vid, e in vp_idx.items():
        d = load(f"VirtualPath/{e['path']}")
        if d is None:
            continue
        if d.get("id") != vid:
            errors.append(f"{e['path']}: id={d.get('id')!r} 与索引 {vid!r} 不一致")
        if not isinstance(d.get("version"), int):
            errors.append(f"{e['path']}: version 必须是 int（Dart 里是 `as int`）")
        if not isinstance(d.get("name"), str):
            errors.append(f"{e['path']}: name 必须是 string")

        ct = d.get("coordinate_type")
        if ct != "GCJ02":
            warnings.append(f"{e['path']}: coordinate_type={ct!r}，CQUPT 必须用 GCJ02")

        pts = d.get("points")
        if not isinstance(pts, list) or len(pts) < 2:
            errors.append(f"{e['path']}: points 至少需要 2 个点")
            continue

        int_coords = 0
        for i, p in enumerate(pts):
            lat, lng = p.get("lat"), p.get("lng")
            if not is_num(lat) or not is_num(lng):
                errors.append(f"{e['path']}: 第 {i} 点缺少 lat/lng 或不是数字")
                continue
            if isinstance(lat, int) or isinstance(lng, int):
                int_coords += 1
            if not (-90 <= lat <= 90) or not (-180 <= lng <= 180):
                errors.append(f"{e['path']}: 第 {i} 点经纬度超范围 ({lat}, {lng})")
            if "alt" in p and not is_num(p.get("alt")):
                errors.append(f"{e['path']}: 第 {i} 点 alt 不是数字")
        if int_coords:
            errors.append(
                f"{e['path']}: {int_coords} 个点的 lat/lng 是整数，"
                f'请写成 29.0 这种带小数点的形式（Dart `as double` 会崩）'
            )

        coords = [(p["lat"], p["lng"]) for p in pts]
        length = sum(hav(coords[i], coords[i + 1]) for i in range(len(coords) - 1))
        gap = hav(coords[0], coords[-1])
        flag = "闭合" if gap < 1.0 else f"⚠ 未闭合(间距 {gap:.1f}m)"
        print(f"  {vid:<22} {len(pts):>4} 点  {length:>7.1f} m  {flag}")
        if gap >= 1.0:
            warnings.append(
                f"{e['path']}: 首尾点相距 {gap:.1f} m，循环模式下会在接缝处跳变"
            )

    print()

    # ---------- MotionProfile ----------
    print("运动预设:")
    for mid, e in mp_idx.items():
        d = load(f"MotionProfile/{e['path']}")
        if d is None:
            continue
        if d.get("id") != mid:
            errors.append(f"{e['path']}: id={d.get('id')!r} 与索引 {mid!r} 不一致")
        if not isinstance(d.get("version"), int):
            errors.append(f"{e['path']}: version 必须是 int")
        if not isinstance(d.get("name"), str):
            errors.append(f"{e['path']}: name 必须是 string")

        data = d.get("data") or {}
        paths = data.get("paths") or []
        if not paths:
            errors.append(f"{e['path']}: data.paths 为空，开始跑步时无轨迹可用")
        for vp in paths:
            if vp not in vp_idx:
                errors.append(f"{e['path']}: 引用了不存在的 VirtualPath {vp!r}")

        ext = data.get("ext") or {}
        for k in ("placeName", "placeCode"):
            if not isinstance(ext.get(k), str) or not ext.get(k):
                errors.append(f"{e['path']}: data.ext.{k} 缺失（CQUPT 必填）")

        print(f"  {mid:<22} -> {', '.join(paths) or '(空)'}  "
              f"[{ext.get('placeName', '?')} / {ext.get('placeCode', '?')}]")

    print()

    # ---------- catalog ----------
    for name in ("MotionProfile", "VirtualPath"):
        cat = load(f"{name}/catalog.json")
        if cat is None:
            continue
        known = mp_idx if name == "MotionProfile" else vp_idx
        for school, block in cat.items():
            for eid in block.get("entries", []):
                if eid not in known:
                    errors.append(f"{name}/catalog.json: {school} 引用了未在 index.json 登记的 {eid!r}")
            n = len(block.get("entries", []))
            for c in block.get("categories", []):
                for it in c.get("items", []):
                    if not (0 <= it < n):
                        errors.append(f"{name}/catalog.json: 分类 {c.get('id')} 的 items 越界 ({it})")

    # ---------- Calendar ----------
    cal_idx = load("Calendar/index.json")
    if cal_idx is not None:
        cur = cal_idx.get("current")
        schools = [d for d in os.listdir(os.path.join(ROOT, "Calendar"))
                   if os.path.isdir(os.path.join(ROOT, "Calendar", d))]
        for s in schools:
            p = f"Calendar/{s}/{cur}.semester.json"
            if not os.path.exists(os.path.join(ROOT, p)):
                warnings.append(f"Calendar: {s} 没有当前学期 {cur} 的数据 ({p})")
        print(f"校历: current={cur}  已有学校 {', '.join(sorted(schools))}")
        print()

    # ---------- 结果 ----------
    for w in warnings:
        print(f"  ! {w}")
    if errors:
        print()
        for e in errors:
            print(f"  X {e}")
        print(f"\n失败：{len(errors)} 个错误")
        return 1
    print(f"通过（{len(warnings)} 条警告）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
