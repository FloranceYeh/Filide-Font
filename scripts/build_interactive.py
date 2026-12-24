#!/usr/bin/env python3
"""Interactive Q&A build wizard for Filide Font.

Pure Python stdlib CLI (zero extra dependencies) wrapping:
  - scripts/build.py (base mono, CJK, NF/NFM, static weights, VF, --all)
  - scripts/builders/build_text.py (opt-in proportional Filide Font Text)
  - scripts/verify.py (optional post-build verification)

Usage:
    python3 scripts/build_interactive.py
    python3 scripts/build_interactive.py --dry-run
"""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PYTHON = sys.executable

sys.path.insert(0, str(ROOT / "src"))
try:
    from filide_font import cli_log
except Exception:  # pragma: no cover - fallback if src is unavailable
    cli_log = None


def _tag(name: str) -> str:
    return cli_log.tag(name) if cli_log else f"[{name}]"


def _dim(text: str) -> str:
    return cli_log.dim(text) if cli_log else text


def _ansi(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if sys.stdout.isatty() else text


def _bold(text: str) -> str:
    return _ansi("1", text)


def _amber(text: str) -> str:
    return _ansi("33", text)


def _green(text: str) -> str:
    return _ansi("32", text)


def ask_choice(prompt: str, options: list[tuple[str, str]], default: int = 1) -> str:
    """Ask the user to pick one numbered option and return its key."""
    print(f"\n{_bold(prompt)}")
    for idx, (_, label) in enumerate(options, 1):
        marker = " *" if idx == default else ""
        print(f"  {idx}) {label}{_dim(marker)}")
    while True:
        raw = input(f"请选择 [1-{len(options)}] (默认 {default}): ").strip()
        if not raw:
            key = options[default - 1][0]
            print(f"  {_dim('→')} {_amber(f'{default} ({key})')}")
            return key
        if raw.isdigit():
            n = int(raw)
            if 1 <= n <= len(options):
                key = options[n - 1][0]
                print(f"  {_dim('→')} {_amber(f'{n} ({key})')}")
                return key
        # Allow typing the key directly (e.g. sc / all)
        for i, (key, _) in enumerate(options, 1):
            if raw.lower() == key.lower():
                print(f"  {_dim('→')} {_amber(f'{i} ({key})')}")
                return key
        print(f"  请输入 1 到 {len(options)} 之间的数字。")


def ask_yes_no(prompt: str, default: bool = True) -> bool:
    hint = "Y/n" if default else "y/N"
    while True:
        raw = input(f"\n{_bold(prompt)} [{hint}]: ").strip().lower()
        if not raw:
            print(f"  {_dim('→')} {_amber('y' if default else 'n')}")
            return default
        if raw in ("y", "yes", "1", "是"):
            print(f"  {_dim('→')} {_amber('y')}")
            return True
        if raw in ("n", "no", "0", "否"):
            print(f"  {_dim('→')} {_amber('n')}")
            return False
        print("  请输入 y 或 n。")


def ask_region(label: str) -> str:
    return ask_choice(
        f"选择 {label} 地区变体",
        [
            ("sc", "SC 简体中文"),
            ("tc", "TC 繁体中文"),
            ("jp", "JP 日文"),
            ("kr", "KR 韩文"),
            ("all", "all 全部四个地区 (SC / TC / JP / KR)"),
        ],
        default=1,
    )


def ask_custom_weights() -> str:
    print(_dim("  可选字重：Light, Regular, Medium, SemiBold, Bold, LightItalic, Italic, MediumItalic, SemiBoldItalic, BoldItalic"))
    while True:
        raw = input("  输入逗号分隔的字重名 (默认 Light,Regular,Bold): ").strip()
        val = raw if raw else "Light,Regular,Bold"
        print(f"  {_dim('→')} {_amber(val)}")
        return val


def build_plan() -> tuple[list[tuple[str, list[str]]], list[str]]:
    """Run Q&A flow and return (commands, human_summary_lines)."""
    print(f"{_tag('wizard')} {_bold('Filide Font 交互式构建向导')} {_dim('(按 Ctrl+C 随时退出)')}")

    mode = ask_choice(
        "1. 选择要构建的字体模式",
        [
            ("mono", "自定义等宽版（Base / CJK / NF / VF 按需组合）"),
            ("all", "完整 Release 矩阵（--all，打包全部 17 个 ZIP）"),
            ("text", "Filide Font Text 比例宽度版（本地自建，不进 Release）"),
        ],
        default=1,
    )

    commands: list[tuple[str, list[str]]] = []
    summary: list[str] = []

    if mode == "text":
        w_mode = ask_choice(
            "2. 选择 Filide Font Text 字重",
            [
                ("Regular", "仅 Regular"),
                ("all", "全部可用静态字重 (all)"),
                ("custom", "自定义字重列表"),
            ],
            default=1,
        )
        weights = ask_custom_weights() if w_mode == "custom" else w_mode
        emit_woff2 = ask_yes_no("3. 是否同时生成 WOFF2 网页字体？", default=True)
        run_verify = ask_yes_no("4. 构建完成后是否运行 scripts/verify.py？", default=False)

        cmd = [PYTHON, str(ROOT / "scripts" / "builders" / "build_text.py"), "--weights", weights]
        if emit_woff2:
            cmd.append("--woff2")
        commands.append(("构建 Filide Font Text", cmd))
        summary = [
            "模式：Filide Font Text（比例宽度版，不进 Release）",
            f"字重：{weights}",
            f"WOFF2：{'导出' if emit_woff2 else '跳过'}",
        ]
        if run_verify:
            commands.append(("运行校验 scripts/verify.py", [PYTHON, str(ROOT / "scripts" / "verify.py")]))
            summary.append("校验：运行 verify.py")
        return commands, summary

    if mode == "all":
        has_base = (DIST / "FilideFont-Regular.ttf").exists() and (DIST / "FilideFont-VF.ttf").exists()
        skip_base = False
        if has_base:
            skip_base = ask_yes_no("2. 检测到 dist/ 已有基础字体，是否复用基础构建 (--skip-base)？", default=False)
        export_woff2 = ask_yes_no("3. 是否为 CJK / NF 变体导出 WOFF2？", default=True)
        run_verify = ask_yes_no("4. 构建完成后是否运行 scripts/verify.py？", default=True)

        cmd = [PYTHON, str(ROOT / "scripts" / "build.py"), "--all"]
        if skip_base:
            cmd.append("--skip-base")
        if not export_woff2:
            cmd.append("--no-woff2")
        commands.append(("构建完整 Release 矩阵", cmd))
        summary = [
            "模式：完整 Release 矩阵 (--all，打包 17 个 ZIP)",
            f"复用基础字体：{'是 (--skip-base)' if skip_base else '否（全部重编）'}",
            f"WOFF2：{'导出' if export_woff2 else '跳过 (--no-woff2)'}",
        ]
        if run_verify:
            commands.append(("运行校验 scripts/verify.py", [PYTHON, str(ROOT / "scripts" / "verify.py")]))
            summary.append("校验：运行 verify.py")
        return commands, summary

    # mode == "mono"
    w_choice = ask_choice(
        "2. 选择静态字重范围",
        [
            ("all", "全部 10 档静态字重（5 直立 + 5 斜体）"),
            ("3tier", "3 档常用字重 (Light / Regular / Bold)"),
            ("none", "仅默认 Regular + Italic"),
            ("custom", "自定义字重列表"),
        ],
        default=1,
    )
    weights = ask_custom_weights() if w_choice == "custom" else w_choice

    include_vf = ask_yes_no("3. 是否同时构建可变字体 Variable Font (--vf)？", default=True)

    cjk_mode = ask_choice(
        "4. 是否包含 CJK 扩展？",
        [
            ("none", "不包含（仅拉丁 / 符号 / 希腊 / 西里尔）"),
            ("region", "轻量地区子集 (--region)"),
            ("full", "完整 CJK 全集 (--cjk)"),
        ],
        default=1,
    )
    cjk_region = None
    if cjk_mode == "region":
        cjk_region = ask_region("轻量 CJK 子集")
    elif cjk_mode == "full":
        cjk_region = ask_region("完整 CJK 全集")

    nf_mode = ask_choice(
        "5. 是否叠加 Nerd Fonts v3.5.1 开发者图标？",
        [
            ("none", "不叠加"),
            ("nf", "--nf 双格大图标 (1200/900)"),
            ("nfm", "--nfm 严格单格图标 (600/600)"),
        ],
        default=1,
    )

    export_woff2 = True
    if cjk_mode != "none" or nf_mode != "none":
        export_woff2 = ask_yes_no("6. 是否为 CJK / NF 变体导出 WOFF2？", default=True)

    skip_base = False
    if (DIST / "FilideFont-Regular.ttf").exists() and (cjk_mode != "none" or nf_mode != "none"):
        skip_base = ask_yes_no("7. 检测到 dist/ 已有基础字体，是否跳过重编基础版 (--skip-base)？", default=False)

    run_verify = ask_yes_no("构建完成后是否运行 scripts/verify.py？", default=True)

    cmd = [PYTHON, str(ROOT / "scripts" / "build.py"), "--weights", weights]
    if include_vf:
        cmd.append("--vf")
    if cjk_mode == "region" and cjk_region:
        cmd.extend(["--region", cjk_region])
    elif cjk_mode == "full" and cjk_region:
        cmd.extend(["--cjk", cjk_region])
    if nf_mode == "nf":
        cmd.append("--nf")
    elif nf_mode == "nfm":
        cmd.append("--nfm")
    if not export_woff2:
        cmd.append("--no-woff2")
    if skip_base:
        cmd.append("--skip-base")

    commands.append(("执行自定义等宽构建", cmd))
    summary = [
        "模式：自定义等宽版",
        f"字重：{weights}",
        f"可变字体：{'是 (--vf)' if include_vf else '否'}",
        f"CJK：{('轻量 ' + cjk_region) if cjk_mode == 'region' else (('全集 ' + cjk_region) if cjk_mode == 'full' else '不包含')}",
        f"Nerd Fonts：{nf_mode if nf_mode != 'none' else '不叠加'}",
    ]
    if cjk_mode != "none" or nf_mode != "none":
        summary.append(f"变体 WOFF2：{'导出' if export_woff2 else '跳过 (--no-woff2)'}")
        if skip_base:
            summary.append("复用基础字体：是 (--skip-base)")
    if run_verify:
        commands.append(("运行校验 scripts/verify.py", [PYTHON, str(ROOT / "scripts" / "verify.py")]))
        summary.append("校验：运行 verify.py")

    return commands, summary


def main() -> int:
    ap = argparse.ArgumentParser(description="Interactive Q&A build wizard for Filide Font.")
    ap.add_argument("--dry-run", action="store_true", help="Print selected commands without executing them.")
    args = ap.parse_args()

    try:
        commands, summary = build_plan()
    except (KeyboardInterrupt, EOFError):
        print(f"\n{_dim('已取消构建。')}")
        return 130

    print(f"\n{_bold('── 构建摘要 ──')}")
    for line in summary:
        print(f"  • {line}")
    print(f"\n{_bold('即将执行的命令：')}")
    for title, cmd in commands:
        rel_cmd = [
            c.replace(str(ROOT) + "/", "") if isinstance(c, str) else c
            for c in cmd
        ]
        print(f"  {_dim(title + ':')} {_green(shlex.join(rel_cmd))}")

    if args.dry_run:
        print(f"\n{_tag('dry-run')} 未实际执行构建。")
        return 0

    try:
        if not ask_yes_no("确认开始执行以上命令？", default=True):
            print(_dim("已取消构建。"))
            return 0
    except (KeyboardInterrupt, EOFError):
        print(f"\n{_dim('已取消构建。')}")
        return 130

    for title, cmd in commands:
        print(f"\n{_tag('run')} {title} ...")
        res = subprocess.run(cmd, cwd=ROOT)
        if res.returncode != 0:
            print(f"{_tag('error')} {title} 失败（退出码 {res.returncode}）。", file=sys.stderr)
            return res.returncode

    print(f"\n{_tag('done')} 全部完成！")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
