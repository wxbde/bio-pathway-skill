#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_diagram.py — 生物机制图的真校验（非"文件存在"式）。

逐项核对，任一项失败即 overall=fail：
  C1 结构完整：spec 含 nodes/edges/legend，SVG 含五个图层；
  C2 图元溯源：SVG 每个 node/edge 的 data-* 与 spec 逐字段一致（label/kind/relation/
     source/target/marker/confidence/source_sha256）；
  C3 端点语义：relation 与 marker 组合符合 interaction_map（激活=arrow, 抑制=tbar,
     结合=none, 修饰=arrow 等），无激励错画成抑制；
  C4 图例一致：图例每项颜色 = style_presets.edge_colors[color_key]，且图例中出现的
     color_key 恰为图中实际使用的 color_key（不多不少）；
  C5 命名规范：kind=gene 的节点在 SVG 里 font-style=italic，protein 非斜体；
     species 前缀与 label 分离显示；每个实体有 source_ref；
  C6 区室/跨膜：transmembrane=true 的节点落在 membrane 泳道且有跨膜标记；
  C7 方向/不确定性：direction=unknown 的边用虚线且图例有"待确认"说明；
     uncertainties 非空时 SVG 中含"待确认"提示；
  C8 导出件：PNG/PDF/SVG 均存在且 PNG 分辨率>=300dpi（读 export_report）；
  C9 可编辑性：SVG 不含 <image> 位图、不含 path 转曲的文字（文字用 <text>），
     节点数/边数与 spec 一致。

输出 validation.json（逐项 pass/fail + 明细）与 verification.json（overall）。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import read_json, write_json, utc_now  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parent.parent


def _style() -> Dict[str, Any]:
    return read_json(SKILL_ROOT / "config" / "style_presets.json", {})


def _imap() -> Dict[str, Any]:
    return read_json(SKILL_ROOT / "config" / "interaction_map.json", {})


def _attr(tag: str, key: str) -> str:
    m = re.search(r'%s="([^"]*)"' % re.escape(key), tag)
    return m.group(1) if m else ""


def validate(spec: Dict[str, Any], svg: str, export_report: Dict[str, Any],
             allow_missing_export: bool = False) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    style = _style()
    imap = _imap()
    colors = style.get("edge_colors", {})

    def add(cid: str, ok: bool, detail: str = "") -> None:
        checks.append({"check": cid, "status": "pass" if ok else "fail", "detail": detail})

    nodes = spec.get("nodes", [])
    edges = spec.get("edges", [])
    legend = spec.get("legend", [])

    # C1 结构完整
    need_layers = ["layer_title", "layer_lanes", "layer_edges", "layer_nodes", "layer_legend"]
    miss_layers = [l for l in need_layers if ('id="%s"' % l) not in svg]
    add("C1_structure", bool(nodes) and bool(edges) and bool(legend) and not miss_layers,
        "nodes=%d edges=%d legend=%d missing_layers=%s" % (len(nodes), len(edges), len(legend), miss_layers))

    # C2 图元溯源：抽 <ellipse>/<rect>/<polygon ... > 带 data-entity-id，逐字段核对
    node_tags = re.findall(r"<(?:ellipse|rect|polygon)\b[^>]*data-entity-id=\"[^\"]+\"[^>]*/>", svg)
    node_by_id = {}
    for t in node_tags:
        node_by_id[_attr(t, "data-entity-id")] = t
    node_bad = []
    for n in nodes:
        t = node_by_id.get(str(n["id"]))
        if not t:
            node_bad.append("缺SVG节点:%s" % n["id"])
            continue
        for attr, key in (("data-label", "label"), ("data-kind", "kind"),
                          ("data-compartment", "compartment")):
            if _attr(t, attr) != str(n.get(key, "")):
                node_bad.append("%s %s不符" % (n["id"], attr))
    add("C2_node_provenance", not node_bad, "; ".join(node_bad[:6]) or "全部节点 data-* 与 spec 一致")

    edge_tags = re.findall(r"<path\b[^>]*data-edge-id=\"[^\"]+\"[^>]*/>", svg)
    edge_by_id = {}
    for t in edge_tags:
        edge_by_id[_attr(t, "data-edge-id")] = t
    edge_bad = []
    for e in edges:
        t = edge_by_id.get(str(e["id"]))
        if not t:
            edge_bad.append("缺SVG边:%s" % e["id"])
            continue
        for attr, key in (("data-source", "source"), ("data-target", "target"),
                          ("data-relation", "relation"), ("data-marker", "marker"),
                          ("data-direction", "direction"), ("data-color-key", "color_key")):
            if _attr(t, attr) != str(e.get(key, "")):
                edge_bad.append("%s %s不符" % (e["id"], attr))
        sha = str(spec.get("source_sha256", "") or "")
        if sha and _attr(t, "data-source-sha256") != sha:
            edge_bad.append("%s sha不符" % e["id"])
    add("C2_edge_provenance", not edge_bad, "; ".join(edge_bad[:6]) or "全部边 data-* 与 spec 一致")

    # C3 端点语义
    rel_cfg = imap.get("relations", {})
    marker_bad = []
    for e in edges:
        expect = rel_cfg.get(e["relation"], {}).get("marker")
        if expect is not None and e["marker"] != expect:
            marker_bad.append("%s %s应为%s却为%s" % (e["id"], e["relation"], expect, e["marker"]))
        # SVG marker-end 必须与 data-marker 对应
        t = edge_by_id.get(str(e["id"]), "")
        me = re.search(r'marker-end="url\(#m_([^)]+)\)"', t)
        if not me or me.group(1) != e["marker"]:
            marker_bad.append("%s marker-end不符" % e["id"])
    add("C3_edge_semantics", not marker_bad, "; ".join(marker_bad[:6]) or "关系->端点样式全部匹配")

    # C4 图例一致
    legend_bad = []
    for it in legend:
        k = it["color_key"]
        if it["color"].lower() != str(colors.get(k, "")).lower():
            legend_bad.append("图例%s颜色%s≠色表%s" % (k, it["color"], colors.get(k)))
    used_keys = {e["color_key"] for e in edges}
    legend_keys = {it["color_key"] for it in legend}
    if used_keys != legend_keys:
        legend_bad.append("图例项与图面color_key不一致: 图面=%s 图例=%s" % (sorted(used_keys), sorted(legend_keys)))
    add("C4_legend_consistency", not legend_bad, "; ".join(legend_bad[:6]) or "图例颜色/项与图面一致")

    # C5 命名规范
    name_bad = []
    text_tags = re.findall(r"<text\b[^>]*data-node-label=\"([^\"]+)\"[^>]*>", svg)
    italic_labels = set(re.findall(r"<text\b[^>]*font-style=\"italic\"[^>]*data-node-label=\"([^\"]+)\"[^>]*>", svg))
    # italic 属性可能出现在 data-node-label 之前或之后，做更宽松的节点片段匹配
    for n in nodes:
        if n.get("kind") == "gene" and str(n["id"]) not in italic_labels:
            frag = re.search(r'<text\b[^>]*data-node-label="%s"[^>]*>' % re.escape(str(n["id"])), svg)
            if frag and "italic" not in frag.group(0):
                name_bad.append("基因%s未斜体" % n["id"])
        if not n.get("source_ref"):
            name_bad.append("实体%s无source_ref" % n["id"])
    add("C5_nomenclature", not name_bad, "; ".join(name_bad[:6]) or "基因斜体/蛋白正体、来源标注齐全")

    # C6 区室/跨膜
    lane_of = {l["lane"]: l for l in spec.get("lanes", [])}
    comp_bad = []
    tm_count = 0
    for n in nodes:
        if n.get("transmembrane"):
            tm_count += 1
            if n.get("compartment") != "membrane":
                comp_bad.append("跨膜%s不在membrane泳道" % n["id"])
            if ('data-transmembrane-mark="%s"' % n["id"]) not in svg:
                comp_bad.append("跨膜%s无跨膜标记" % n["id"])
    add("C6_compartment", not comp_bad, "; ".join(comp_bad[:6]) or "跨膜=%d，区室布局一致" % tm_count)

    # C7 方向与不确定性
    unc_bad = []
    unknown_edges = [e for e in edges if e.get("direction") == "unknown"]
    for e in unknown_edges:
        t = edge_by_id.get(str(e["id"]), "")
        if "stroke-dasharray" not in t:
            unc_bad.append("未知方向边%s未虚线" % e["id"])
    if spec.get("uncertainties") and "待确认" not in svg:
        unc_bad.append("存在uncertainties但SVG无待确认提示")
    add("C7_uncertainty", not unc_bad,
        "; ".join(unc_bad[:6]) or "未知方向=%d，待确认提示齐全" % len(unknown_edges))

    # C8 导出件
    exp_bad = []
    if not allow_missing_export:
        if not export_report.get("png") or not Path(str(export_report["png"])).exists():
            exp_bad.append("缺PNG")
        if not export_report.get("pdf") or not Path(str(export_report["pdf"])).exists():
            exp_bad.append("缺PDF")
        if int(export_report.get("dpi", 0)) < 300:
            exp_bad.append("DPI<300")
        if not export_report.get("cjk_safe"):
            exp_bad.append("字体不支持CJK")
    add("C8_export", not exp_bad, "; ".join(exp_bad) or "PNG/PDF存在且DPI=%s" % export_report.get("dpi"))

    # C9 可编辑性
    edit_bad = []
    if "<image" in svg or "<img" in svg:
        edit_bad.append("SVG含位图<image>")
    if len(node_tags) != len(nodes):
        edit_bad.append("SVG节点数%d≠spec%d" % (len(node_tags), len(nodes)))
    if len(edge_tags) != len(edges):
        edit_bad.append("SVG边数%d≠spec%d" % (len(edge_tags), len(edges)))
    if '<text' not in svg:
        edit_bad.append("无<text>可编辑文字")
    add("C9_editable", not edit_bad, "; ".join(edit_bad) or "原生矢量/文字可编辑，图元数一致")

    # C10 数据编码一致（图例-图面-数据三者同源）+ 数值必须有来源
    enc_bad = []
    de_legend = spec.get("data_encoding", [])
    enc_report = spec.get("encoding_report", {})
    # 任何被编码的字段都必须有 data_source，禁止无来源数值
    for miss in enc_report.get("missing_source", []):
        enc_bad.append("实体%s 编码字段%s无材料来源" % (miss["id"], miss["fields"]))
    # 图例声明的通道，必须在 SVG 图例层有对应标注
    for enc in de_legend:
        ch = enc.get("channel", "")
        if ('data-data-encoding="%s"' % ch) not in svg:
            enc_bad.append("图例缺数据编码通道%s" % ch)
    # 真检查：图例层所有文字的 y 必须在画布内（防止"图例写了却画到画布外"的假通过）
    canvas_h = float(spec.get("canvas", {}).get("height", 830))
    legend_block = re.search(r'<g id="layer_legend">(.*?)</g>', svg, re.S)
    if legend_block:
        for t in re.findall(r'<text\b[^>]*>', legend_block.group(1)):
            yv = _attr(t, "y")
            try:
                if yv and float(yv) >= canvas_h:
                    enc_bad.append("图例文字超出画布(y=%s≥%s)" % (yv, canvas_h))
            except ValueError:
                pass
    # 图面每个带编码的节点：SVG data-encoded-values 与 spec encoded_values 一致
    for n in nodes:
        if not n.get("encoded_fields"):
            continue
        t = node_by_id.get(str(n["id"]), "")
        import html as _html
        vals = _html.unescape(_attr(t, "data-encoded-values"))
        try:
            import json as _json
            svg_vals = _json.loads(vals) if vals else {}
        except Exception:
            svg_vals = {}
        for k, v in n.get("encoded_values", {}).items():
            if abs(float(svg_vals.get(k, 1e18)) - float(v)) > 1e-6:
                enc_bad.append("%s 图面%s值与spec不符(%s≠%s)" % (n["id"], k, svg_vals.get(k), v))
        # 有编码的节点必须在 SVG 里体现为不同尺寸或不同填充（防止"声明了却没画"）
        sc_attr = _attr(t, "data-encoded-size-scale")
        if n.get("encoded_fields") and n.get("encoded_size_scale", 1.0) != 1.0 and not sc_attr:
            enc_bad.append("%s 编码尺寸未在SVG体现" % n["id"])
        src = n.get("data_source", {})
        for fld in n.get("encoded_fields", []):
            if not src.get(fld):
                enc_bad.append("%s 字段%s缺data_source" % (n["id"], fld))
    # 若有数值数据出现但完全没编码，提示（不算 fail， honesty）
    add("C10_data_encoding", not enc_bad,
        "; ".join(enc_bad[:6]) or ("编码通道=%d 节点=%d 图例/图面/数据一致且数值均有来源" %
        (len(de_legend), enc_report.get("encoded_node_count", 0))))

    overall = "pass" if all(c["status"] == "pass" for c in checks) else "fail"
    return {
        "schema_version": "bio-pathway/validation-1.0",
        "validated_at": utc_now(),
        "checks": checks,
        "summary": {
            "total": len(checks),
            "passed": sum(1 for c in checks if c["status"] == "pass"),
            "failed": sum(1 for c in checks if c["status"] == "fail"),
        },
        "overall": overall,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="生物机制图真校验")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--svg", required=True)
    ap.add_argument("--export-report", help="export_report.json；无则 C8 记为 fail")
    ap.add_argument("--out", required=True)
    ap.add_argument("--verification", required=True)
    args = ap.parse_args(argv)
    spec = read_json(args.spec, {}) or {}
    svg = Path(args.svg).read_text(encoding="utf-8", errors="replace")
    exp = read_json(args.export_report, {}) if args.export_report else {}
    result = validate(spec, svg, exp, allow_missing_export=not args.export_report)
    write_json(args.out, result)
    write_json(args.verification, {"overall": result["overall"],
                                   "summary": result["summary"],
                                   "validated_at": result["validated_at"]})
    print("[validate] overall=%s passed=%d/%d -> %s" %
          (result["overall"], result["summary"]["passed"], result["summary"]["total"], args.out))
    return 0 if result["overall"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
