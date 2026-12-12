#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bio-pathway-skill 公共工具：依赖检测、文件哈希、JSON 读写、日志、文本归一。

所有脚本共享本模块，保证版本记录、路径处理和错误格式一致。
本文件为纯文本源码，随提交包交付。
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def sha256_file(path: str | Path) -> str:
    p = Path(path)
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_json(path: str | Path, default: Any = None) -> Any:
    p = Path(path)
    if not p.exists():
        if default is not None:
            return default
        raise FileNotFoundError("找不到 JSON 文件：%s" % p)
    with p.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: str | Path, data: Any) -> Path:
    p = Path(path)
    ensure_dir(p.parent)
    with p.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return p


def write_text(path: str | Path, text: str) -> Path:
    p = Path(path)
    ensure_dir(p.parent)
    with p.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return p


def read_text(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8", errors="replace")


def utc_now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def optional_import(module_name: str):
    try:
        return __import__(module_name), None
    except Exception as exc:  # noqa: BLE001
        return None, "%s: %s" % (module_name, exc)


def get_pymupdf():
    error = "未安装 PyMuPDF"
    for name in ("pymupdf", "fitz"):
        module, error = optional_import(name)
        if module is not None:
            return module, None
    return None, error


class RunLogger:
    """同时写入控制台与 run.log，记录阶段耗时与状态。"""

    def __init__(self, log_path: str | Path):
        self.path = Path(log_path)
        ensure_dir(self.path.parent)
        self._lines: List[str] = []
        self._stage_start: Optional[float] = None
        self.info("run logger initialized: %s" % self.path)

    def _emit(self, level: str, message: str) -> None:
        line = "[%s] %-5s %s" % (utc_now(), level, message)
        self._lines.append(line)
        try:
            print(line, flush=True)
        except UnicodeEncodeError:
            print(line.encode("ascii", "replace").decode("ascii"), flush=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")

    def info(self, message: str) -> None:
        self._emit("INFO", message)

    def warn(self, message: str) -> None:
        self._emit("WARN", message)

    def error(self, message: str) -> None:
        self._emit("ERROR", message)

    def stage(self, name: str) -> None:
        if self._stage_start is not None:
            self.info("stage done in %.2fs" % (time.time() - self._stage_start))
        self.info("=== stage: %s ===" % name)
        self._stage_start = time.time()

    def finish(self) -> None:
        if self._stage_start is not None:
            self.info("stage done in %.2fs" % (time.time() - self._stage_start))
            self._stage_start = None


# ---------------------------------------------------------------------------
# 文本归一：基因/蛋白/物种前缀/同义名
# ---------------------------------------------------------------------------
def slugify(text: str, max_len: int = 48) -> str:
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "_", str(text)).strip("_")
    return (s[:max_len] or "item")


def split_sentences(text: str) -> List[str]:
    """按中英文句末标点切句，保留标点（中文标点后无空格也切）。"""
    normalized = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[。！？；])|(?<=[!?;])\s+|(?<=\.)\s+", normalized)
    return [p.strip() for p in parts if p.strip()]


def guess_kind(name: str) -> str:
    """从名称形态粗判实体类型（供人工/Agent 复核，不作最终断言）。

    - 含 '复合物/complex' 字样 → complex
    - 含 '细胞/系' 或常见细胞系名 → cell_type
    - 含 '区室/膜/核/质' 字样 → compartment
    - 全大写字母数字（含数字后缀如 EGFRvIII）→ gene（基因/转录本写法）
    - 首字母大写其余小写（如 Ras、Akt）→ protein
    - 其余 → protein（保守默认，需人工确认）
    """
    s = str(name).strip()
    low = s.lower()
    if any(k in low for k in ("complex", "复合物", "复合体")):
        return "complex"
    if any(k in low for k in ("细胞系", "cell line", "t细胞", "b细胞", "巨噬细胞")):
        return "cell_type"
    if any(k in low and len(s) <= 8 for k in ("细胞质", "细胞核", "细胞膜", "线粒体", "胞外", "胞内")):
        return "compartment"
    if re.fullmatch(r"[A-Z][A-Z0-9\-]*", s) and len(s) >= 2:
        return "gene"
    if re.match(r"^[A-Z][a-z0-9]+$", s):
        return "protein"
    return "protein"


def species_prefix(name: str) -> Optional[str]:
    """识别 hsa:/mmu:/mMu 等物种前缀，返回规范前缀。"""
    m = re.match(r"^(hsa|mmu|rno|dre|cel|dme|sce|spo):", str(name), re.I)
    return m.group(1).lower() if m else None


def strip_species(name: str) -> str:
    return re.sub(r"^(hsa|mmu|rno|dre|cel|dme|sce|spo):", "", str(name), flags=re.I).strip()


def normalize_label(name: str) -> str:
    """去掉物种前缀并规整空白，作为图面显示名候选。"""
    return strip_species(name)
