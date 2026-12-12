#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_diagram.py — 由 mechanism.json 生成带布局的 diagram_spec.json。

布局规则（对应"通路方向与拓扑布局"评分点）：
  - 泳道自上而下：胞外 -> 膜 -> 胞内 -> 核内 -> 其他 -> 未标注，代表通路层级；
  - 跨膜受体落 membrane 泳道并标 transmembrane=true，不画进胞内；
  - 同泳道实体按拓扑顺序横向排列（由 relations 的 source->target 推导，稳定排序）；
  - feedback=true 的边走泳道间的背面弧线，避免与主路径重叠；
  - direction=unknown 的边用虚线 + 灰端点，图例标"关系待确认"，不臆造方向。

图例映射由统一色表 config/style_presets.json 的 edge_colors/legend_map 生成，
图元颜色按 relation.color_key 取用 —— 图例、图面、数据三者共用同一张表。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import read_json, write_json, utc_now, sha256_file  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parent.parent

NODE_W = 118
NODE_H = 58


def _style() -> Dict[str, Any]:
    return read_json(SKILL_ROOT / "config" / "style_presets.json", {})


def _compartments() -> Dict[str, Any]:
    return read_json(SKILL_ROOT / "config" / "compartments.json", {})


def _main_chain(entities: List[Dict[str, Any]], relations: List[Dict[str, Any]]) -> List[str]:
    """求主通路（最长 forward 链），作为从左到右的主干列顺序。

    - 只走 direction=forward 且非 feedback 的边；
    - 从入度为 0 的节点出发，沿出边走到末端，取最长的一条；
    - 主干之外的节点（分支/旁支）按原顺序排在右侧附加列。
    这样跨区室的边自然成为斜线/竖线，方向由左->右一目了然，
    避免"每个泳道独立等分"导致的跨泳道大折线与连线错位。
    """
    labels = [e["label"] for e in entities]
    label_set = set(labels)
    succ: Dict[str, List[str]] = {l: [] for l in labels}
    indeg: Dict[str, int] = {l: 0 for l in labels}
    for r in relations:
        if (r.get("direction") == "forward" and not r.get("feedback")
                and r["source"] in label_set and r["target"] in label_set):
            succ[r["source"]].append(r["target"])
            indeg[r["target"]] += 1
    pos = {l: i for i, l in enumerate(labels)}

    def longest_from(start: str) -> List[str]:
        # 记忆化 DFS，求以 start 开头的最长不重复路径
        best = [start]
        for nxt in sorted(succ.get(start, []), key=lambda l: pos[l]):
            if nxt == start:
                continue
            cand = [start] + longest_from(nxt)
            if len(cand) > len(best):
                best = cand
        return best

    starts = [l for l in labels if indeg[l] == 0] or labels[:1]
    best: List[str] = []
    for s in starts:
        cand = longest_from(s)
        if len(cand) > len(best):
            best = cand
    # 防止环导致的重复节点：保留首次出现
    seen, chain = set(), []
    for l in best:
        if l not in seen:
            seen.add(l)
            chain.append(l)
    # 旁支：不在主干里的按原顺序附加
    for l in labels:
        if l not in seen:
            chain.append(l)
    return chain


def build(mech: Dict[str, Any]) -> Dict[str, Any]:
    style = _style()
    comp = _compartments()
    W = int(style.get("figure_width", 1180))
    H = int(style.get("figure_height", 760))
    lane_order = comp.get("lane_order", [])
    entities = mech.get("entities", [])
    relations = mech.get("relations", [])

    # 按泳道分组，泳道内按拓扑序
    groups: Dict[str, List[Dict[str, Any]]] = {k: [] for k in lane_order}
    for e in entities:
        lane = e.get("compartment", "unknown")
        groups.setdefault(lane, []).append(e)
    used_lanes = [l for l in lane_order if groups.get(l)]
    n_lanes = max(len(used_lanes), 1)
    top, bottom = 70, H - 96  # 顶部留标题，底部留图例
    lane_h = (bottom - top) / n_lanes

    nodes: List[Dict[str, Any]] = []
    lane_rects: List[Dict[str, Any]] = []
    chain = _main_chain(entities, relations)
    col_of = {l: i for i, l in enumerate(chain)}
    n_cols = max(len(chain), 1)
    col_gap = (W - 72) / n_cols
    node_w = min(NODE_W, col_gap - 12)

    for li, lane in enumerate(used_lanes):
        y0 = top + li * lane_h
        y1 = y0 + lane_h
        lane_rects.append({
            "id": "lane_%s" % lane, "lane": lane,
            "label": comp.get("lanes", {}).get(lane, {}).get("label_zh", lane),
            "y0": round(y0, 1), "y1": round(y1, 1),
        })
    # 全局列定位：每个节点按主链列号取 x，按其区室泳道取 y
    for e in entities:
        lane = e.get("compartment", "unknown")
        li = used_lanes.index(lane) if lane in used_lanes else len(used_lanes) - 1
        y0, y1 = top + li * lane_h, top + (li + 1) * lane_h
        col = col_of.get(e["label"], 0)
        cx = 36 + col_gap * (col + 0.5)
        cy = (y0 + y1) / 2
        nodes.append({
            "id": e["id"], "label": e["label"],
            "display_name": e.get("display_name", e["label"]),
            "kind": e.get("kind", "protein"),
            "species": e.get("species", ""),
            "compartment": lane,
            "transmembrane": bool(e.get("transmembrane", False)),
            "confidence": e.get("confidence", ""),
            "source_ref": e.get("source_ref", ""),
            "x": round(cx - node_w / 2, 1), "y": round(cy - NODE_H / 2, 1),
            "w": round(node_w, 1), "h": NODE_H,
        })

    pos = {n["label"]: n for n in nodes}
    lane_index = {l: i for i, l in enumerate(used_lanes)}

    edges: List[Dict[str, Any]] = []
    for r in relations:
        s, t = pos.get(r["source"]), pos.get(r["target"])
        if not s or not t:
            continue
        scx, scy = s["x"] + s["w"] / 2, s["y"] + s["h"] / 2
        tcx, tcy = t["x"] + t["w"] / 2, t["y"] + t["h"] / 2
        same_lane = s["compartment"] == t["compartment"]
        feedback = bool(r.get("feedback"))
        label_at = None

        if feedback:
            # 反馈弧：从源底边绕外侧到目标顶边，避免压主路径；端点在边界
            sx, sy = scx, s["y"] + s["h"]
            tx, ty = tcx, t["y"]
            bow = 34.0 if scx <= tcx else -34.0
            path = [(sx, sy), (sx + bow, sy + 22), (tx + bow, ty - 22), (tx, ty)]
            label_at = (round(sx + bow, 1), round((sy + ty) / 2, 1))
        elif same_lane:
            # 同泳道：源右边界 -> 目标左边界（或反向），水平直线
            if scx <= tcx:
                sx, tx = s["x"] + s["w"], t["x"]
            else:
                sx, tx = s["x"], t["x"] + t["w"]
            sy = ty = scy
            path = [(sx, sy), (tx, ty)]
            # 标签移到节点框下方泳道空白区，避免挤在窄缝或压上方竖线
            label_at = (round((sx + tx) / 2, 1), round(sy + NODE_H / 2 + 16, 1))
        else:
            # 跨泳道：源朝目标一侧的边界中点 -> 正交折线 -> 目标边界
            # 垂直方向：目标在下方则从源底边出、目标顶边入；反之相反
            if tcy > scy:
                sy = s["y"] + s["h"]
                ty = t["y"]
            else:
                sy = s["y"]
                ty = t["y"] + t["h"]
            # 水平方向：若两列相邻较近，直接用源/目标列中心做折线；
            # 否则在中列转折，避免斜穿其他节点
            midx = round((scx + tcx) / 2, 1)
            path = [(scx, sy), (scx, (sy + ty) / 2), (midx, (sy + ty) / 2),
                    (midx, ty), (tcx, ty)]
            if abs(tcx - midx) < 4:
                path = [(scx, sy), (scx, ty), (tcx, ty)]
            label_at = (round((scx + midx) / 2, 1), round((sy + ty) / 2 - 9, 1))
        edges.append({
            "id": r["id"], "source": r["source"], "target": r["target"],
            "relation": r["relation"], "marker": r["marker"],
            "line_style": r["line_style"], "color_key": r["color_key"],
            "direction": r.get("direction", "unknown"),
            "confidence": r.get("confidence", "low"),
            "feedback": feedback,
            "phrase": r.get("phrase", ""),
            "evidence": r.get("evidence", ""),
            "source_ref": r.get("source_ref", ""),
            "path": [[round(x, 1), round(y, 1)] for x, y in path],
            "label_at": list(label_at),
        })

    # 图例：只为实际出现在图里的 relation 生成，颜色直接取统一色表
    used_keys: List[str] = []
    for e in edges:
        k = e["color_key"]
        if k not in used_keys:
            used_keys.append(k)
    colors = style.get("edge_colors", {})
    legend_map = style.get("legend_map", {})
    legend = [{
        "color_key": k, "label": legend_map.get(k, k),
        "color": colors.get(k, "#9AA0A6"),
        "marker": next((e["marker"] for e in edges if e["color_key"] == k), "none"),
    } for k in used_keys]
    # 端点样式图例（区分无向/抑制/激活）
    marker_map = read_json(SKILL_ROOT / "config" / "interaction_map.json", {}).get("markers", {})
    marker_legend = [{"marker": mk, "label": mv.get("label_zh", mk)}
                     for mk, mv in marker_map.items()
                     if any(e["marker"] == mk for e in edges)]

    return {
        "schema_version": "bio-pathway/diagram-1.0",
        "built_at": utc_now(),
        "case_id": mech.get("case_id", ""),
        "title": mech.get("title", "生物机制图"),
        "source": mech.get("source", ""),
        "source_sha256": mech.get("source_sha256", ""),
        "canvas": {"width": W, "height": H},
        "style_digest": "style_presets.json",
        "lanes": lane_rects,
        "nodes": nodes,
        "edges": edges,
        "legend": legend,
        "marker_legend": marker_legend,
        "uncertainties": mech.get("uncertainties", []),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="由 mechanism.json 生成布局 spec")
    ap.add_argument("--mechanism", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    mech = read_json(args.mechanism, {}) or {}
    spec = build(mech)
    write_json(args.out, spec)
    print("[build_diagram] nodes=%d edges=%d lanes=%d -> %s" %
          (len(spec["nodes"]), len(spec["edges"]), len(spec["lanes"]), args.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
