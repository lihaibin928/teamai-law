#!/usr/bin/env python3
"""按组件、按节取 antd 官方快照里的内容。

两份快照很大（llms-full-cn.txt 2.0MB，llms-semantic-cn.md 728KB），体积几乎全在
「代码演示」：整节读 table 就有 138KB。缺的是 API 属性表（table 12KB、form 4KB）。
所以默认只打印组件的 API 部分，要示例再显式加 --part 代码演示。

    python3 scripts/antd_section.py table
    python3 scripts/antd_section.py button --part 代码演示
    python3 scripts/antd_section.py table --semantic
    python3 scripts/antd_section.py --list

stdout 只放正文，便于重定向和 wc -c；组件名、节名、字节数走 stderr。
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANTD = ROOT / "references" / "antd"
FULL = ANTD / "llms-full-cn.txt"
SEMANTIC = ANTD / "llms-semantic-cn.md"

# 节头正则与 scripts/split_antd_docs.py 同源，但这里不 import 它：两个脚本各管各的，
# 拆分脚本改了内部实现也不会连带弄坏按节取用的入口。
COMPONENT_HEAD = re.compile(r"^## ([a-z0-9_-]+)-cn[ \t]*$", re.M)
SECTION_HEAD = re.compile(r"^## (.+?)[ \t]*$", re.M)
# --part 同时认二级和三级标题：全文快照的节在二级，语义快照里有用的是三级（Semantic Parts 等）
PART_HEAD = re.compile(r"^(#{2,3}) (.+?)[ \t]*$", re.M)
SEMANTIC_HEAD = re.compile(
    r"^# ([a-z0-9]+(?:-[a-z0-9]+)*)-cn(?: \S+)? Semantic[ \t]*$", re.M
)
ANCHOR = re.compile(r"\s*\{#[^}]*\}\s*$")

# 不是组件文档的节：接口工具、更新日志和总览
NON_COMPONENTS = {"_util", "changelog", "overview"}

# 「API」块的终止标题：从这里往后是语义槽、设计变量和 FAQ，不再属于属性表。
# Form.Item / Form.List / Hooks / Interface 这类不在其中，要一并留在 API 里。
API_STOP_EXACT = {"Semantic DOM", "全局 Token", "FAQ", "设计指引", "注意"}
API_STOP_PREFIX = ("主题变量",)
API_STOP_TOKEN = re.compile(r"^组件 Token\s*\(.*\)$")


def heading_name(raw: str) -> str:
    """去掉 `{#anchor}` 后缀和首尾空白，得到可比较的标题名。"""
    return ANCHOR.sub("", raw).strip()


def is_api_stop(raw: str) -> bool:
    name = heading_name(raw)
    return (
        name in API_STOP_EXACT
        or name.startswith(API_STOP_PREFIX)
        or bool(API_STOP_TOKEN.match(name))
    )


def component_bounds(text: str) -> dict[str, tuple[int, int]]:
    matches = list(COMPONENT_HEAD.finditer(text))
    bounds: dict[str, tuple[int, int]] = {}
    for index, match in enumerate(matches):
        slug = match.group(1)
        if slug in NON_COMPONENTS:
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        bounds[slug] = (match.end(), end)
    return bounds


def semantic_bounds(text: str) -> dict[str, list[tuple[int, int]]]:
    matches = list(SEMANTIC_HEAD.finditer(text))
    bounds: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        bounds[match.group(1)].append((match.start(), end))
    return bounds


def api_block(text: str, start: int, end: int) -> str | None:
    """从 `## API` 起到下一个终止标题之前；带上中间的 Form.Item 之类的子节。"""
    body = text[start:end]
    heads = list(SECTION_HEAD.finditer(body))
    api = next((m for m in heads if heading_name(m.group(1)) == "API"), None)
    if api is None:
        return None
    stop = len(body)
    for match in heads:
        if match.start() > api.start() and is_api_stop(match.group(1)):
            stop = match.start()
            break
    return body[api.start() : stop]


def part_block(text: str, start: int, end: int, part: str) -> str | None:
    """只取标题名匹配的二级（或三级）节，到下一个同级或更高级标题之前。"""
    body = text[start:end]
    heads = list(PART_HEAD.finditer(body))
    wanted = heading_name(part)
    for index, match in enumerate(heads):
        if heading_name(match.group(2)) != wanted:
            continue
        level = len(match.group(1))
        stop = len(body)
        for later in heads[index + 1 :]:
            if len(later.group(1)) <= level:
                stop = later.start()
                break
        return body[match.start() : stop]
    return None


def part_names(text: str, start: int, end: int, deep: bool = False) -> list[str]:
    pattern = PART_HEAD if deep else SECTION_HEAD
    group = 2 if deep else 1
    return [heading_name(m.group(group)) for m in pattern.finditer(text[start:end])]


def suggest(name: str, names: list[str]) -> list[str]:
    """前缀或包含匹配优先，兜底用 difflib 的近似匹配。"""
    wanted = name.strip().lower()
    hits = [n for n in names if n.startswith(wanted) or wanted in n]
    if not hits and len(wanted) >= 2:
        hits = [n for n in names if n.startswith(wanted[:2])]
    if not hits:
        hits = difflib.get_close_matches(wanted, names, n=5, cutoff=0.5)
    return hits[:5]


def kb(block: str) -> float:
    return len(block.encode("utf-8")) / 1024


def report(component: str, label: str, block: str, source: str) -> None:
    size = len(block.encode("utf-8"))
    print(f"antd_section: {component} · {label} · {size} 字节 · {source}", file=sys.stderr)


def emit(block: str) -> None:
    # 节与节之间的 `---` 分隔线不属于正文，取单节时去掉
    text = re.sub(r"\n---[ \t]*\n*$", "\n", block.rstrip("\n"))
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def list_components(full_text: str, semantic_text: str) -> None:
    components = component_bounds(full_text)
    semantics = semantic_bounds(semantic_text)
    for slug in sorted(components):
        start, end = components[slug]
        block = api_block(full_text, start, end)
        api = f"{kb(block):5.1f}KB" if block else "    -"
        sem = (
            f"{sum(kb(semantic_text[s:e]) for s, e in semantics[slug]):5.1f}KB"
            if slug in semantics
            else "    -"
        )
        print(f"{slug:<22} API {api}  semantic {sem}")
    with_semantic = sum(1 for slug in components if slug in semantics)
    print(
        f"\n{len(components)} 个组件；semantic 有对应节的 {with_semantic} 个。"
        "默认输出 API，体积全在「代码演示」，只在要抄示例时加 --part。"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="按组件、按节取 antd 官方快照；默认只打印该组件的 API 部分。",
    )
    parser.add_argument("component", nargs="?", help="组件名，如 table、date-picker")
    parser.add_argument("--part", help="只取指定的二级节，如 代码演示、何时使用")
    parser.add_argument("--semantic", action="store_true", help="改从 llms-semantic-cn.md 取语义节")
    parser.add_argument("--list", action="store_true", help="列出所有组件和默认输出的体积")
    args = parser.parse_args(argv)

    for path in (FULL, SEMANTIC):
        if not path.is_file():
            print(f"antd_section: 找不到快照 {path}", file=sys.stderr)
            return 2

    full_text = FULL.read_text(encoding="utf-8")
    semantic_text = SEMANTIC.read_text(encoding="utf-8")

    if args.list:
        list_components(full_text, semantic_text)
        return 0

    if not args.component:
        parser.error("需要组件名，或用 --list 看全部组件")

    components = component_bounds(full_text)
    semantics = semantic_bounds(semantic_text)
    name = args.component.strip().lower()

    if args.semantic:
        chunks = semantics.get(name)
        if not chunks:
            if name in components:
                print(
                    f"antd_section: 语义快照里没有 {name} 的节（官方未提供语义描述），不必去取",
                    file=sys.stderr,
                )
                return 2
            candidates = suggest(name, sorted(set(components) | set(semantics)))
            hint = "、".join(candidates) or "（没有相近的名字）"
            print(f"antd_section: 语义快照里没有组件 {args.component!r}；候选：{hint}", file=sys.stderr)
            return 2
        if args.part:
            picked = [
                block
                for start, end in chunks
                if (block := part_block(semantic_text, start, end, args.part)) is not None
            ]
            if not picked:
                available: list[str] = []
                for start, end in chunks:
                    available += part_names(semantic_text, start, end, deep=True)
                print(
                    f"antd_section: {name} 的语义节里没有 {args.part!r}；可选：{'、'.join(available)}",
                    file=sys.stderr,
                )
                return 2
            block = "\n".join(picked)
            label = f"semantic · {heading_name(args.part)}"
        else:
            block = "\n".join(semantic_text[start:end] for start, end in chunks)
            label = "semantic"
        report(name, label, block, SEMANTIC.name)
        emit(block)
        return 0

    if name not in components:
        candidates = suggest(name, sorted(components))
        hint = "、".join(candidates) or "（没有相近的名字）"
        print(f"antd_section: 没有组件 {args.component!r}；候选：{hint}", file=sys.stderr)
        return 2

    start, end = components[name]
    if args.part:
        block = part_block(full_text, start, end, args.part)
        if block is None:
            available = part_names(full_text, start, end)
            print(
                f"antd_section: {name} 没有 {args.part!r} 这一节；可选：{'、'.join(available)}",
                file=sys.stderr,
            )
            return 2
        label = heading_name(args.part)
    else:
        block = api_block(full_text, start, end)
        if block is None:
            print(f"antd_section: {name} 没有 API 一节；可用 --part 指定小节", file=sys.stderr)
            return 2
        label = "API"

    report(name, label, block, FULL.name)
    emit(block)
    return 0


if __name__ == "__main__":
    sys.exit(main())
