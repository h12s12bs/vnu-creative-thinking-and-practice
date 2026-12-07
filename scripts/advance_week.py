#!/usr/bin/env python3
"""
每週五自動推進全螢幕簡報預設週次腳本
由 GitHub Actions (.github/workflows/weekly-presentation-update.yml) 每週五上午 09:00 (台灣時間) 自動執行。
"""
import os
import re
import json
import sys

HTML_PATH = "Full_Screen_Presentation.html"

def main():
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # 讀取目前預設週次 (0-indexed: 7 = 第 08 週, 17 = 第 18 週)
    pattern = re.compile(r"(let\s+currentWeekIdx\s*=\s*)(\d+)(\s*;[^\n]*)")
    m = pattern.search(content)
    if not m:
        print("ERROR: Could not find 'let currentWeekIdx = ...' in Full_Screen_Presentation.html", file=sys.stderr)
        sys.exit(1)

    cur_idx = int(m.group(2))
    cur_week = cur_idx + 1

    if cur_idx >= 17:
        print(f"Already at final week (Week {cur_week}, index {cur_idx}). No update needed.")
        set_output("changed", "false")
        return

    next_idx = cur_idx + 1
    next_week = next_idx + 1

    # 取得下一週標題（供 commit message 使用）
    next_title = f"第 {next_week:02d} 週"
    cm = re.search(r"const\s+CURRICULUM\s*=\s*(\[.*?\]);\s*\n", content, re.S)
    if cm:
        try:
            curriculum = json.loads(cm.group(1))
            if next_idx < len(curriculum):
                next_title = curriculum[next_idx].get("title", next_title)
        except Exception:
            pass

    replacement = f"let currentWeekIdx = {next_idx}; // 預設導向當前教學進度：第{next_week:02d}週"
    new_content = content[:m.start()] + replacement + content[m.end():]

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Advanced default presentation: Week {cur_week:02d} (idx {cur_idx}) -> Week {next_week:02d} (idx {next_idx}): {next_title}")
    set_output("changed", "true")
    set_output("week_num", f"{next_week:02d}")
    set_output("week_title", next_title)


def set_output(key: str, value: str):
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


if __name__ == "__main__":
    main()
