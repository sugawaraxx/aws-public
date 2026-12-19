#!/usr/bin/env python3
"""hooks/aws_guard.py に、場面ごとの入力（JSON の文字列）を渡して判定を確かめる。

aws は動かさない。hook のスクリプトに文字列を渡すだけ。
環境変数は空にし、HOME と作業フォルダは場面ごとの一時フォルダにする。
本番と検証の表（aws-accounts.local.md）は架空の値で作る。

  python3 tests/hook/run_cases.py [--markdown]

期待と違う判定が1つでもあれば、終了コード 1 で終わる。
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "..", "..", "hooks", "aws_guard.py")

# 架空の表。アカウント ID は AWS の文書の例の値
SAMPLE_TABLE = """# AWS の接続先（このファイルは Git に入れない）

| 区分 | アカウント別名 | アカウント ID | プロファイル | 使うリージョン |
|---|---|---|---|---|
| 本番 | example-prod | 111122223333 | example-prod | ap-northeast-1 |
| 検証 | example-dev  | 444455556666 | example-dev  | ap-northeast-1, us-east-1 |
"""


def run_case(case):
    with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as proj:
        if case.get("config", "sample") == "sample":
            with open(os.path.join(proj, "aws-accounts.local.md"), "w", encoding="utf-8") as f:
                f.write(SAMPLE_TABLE)
        for name, body in (case.get("files") or {}).items():
            with open(os.path.join(proj, name), "w", encoding="utf-8") as f:
                f.write(body)
        env = {"HOME": home, "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
        env.update(case.get("env", {"AWS_PROFILE": "example-dev"}))
        tool = case.get("tool", "Bash")
        if tool == "Bash":
            tin = {"command": case["command"]}
        else:
            tin = dict(case["input"])
            for k in ("file_path", "path"):
                if k in tin:
                    tin[k] = tin[k].replace("$HOME", home)
        data = {"session_id": "test", "cwd": proj, "hook_event_name": "PreToolUse",
                "tool_name": tool, "tool_input": tin, "permission_mode": "default"}
        if case.get("codex"):
            data["turn_id"] = "turn-test"
        p = subprocess.run([sys.executable, HOOK], input=json.dumps(data), capture_output=True,
                           text=True, env=env, cwd=proj, timeout=20)
        if p.returncode != 0:
            return "error", p.stderr.strip()
        if not p.stdout.strip():
            return "pass", ""
        out = json.loads(p.stdout)["hookSpecificOutput"]
        return out["permissionDecision"], out.get("permissionDecisionReason", "")


def main():
    markdown = "--markdown" in sys.argv
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as f:
        cases = json.load(f)
    ok = 0
    rows = []
    for i, c in enumerate(cases, 1):
        got, reason = run_case(c)
        match = got == c["expected"]
        ok += match
        what = (c.get("command") or json.dumps(c.get("input"), ensure_ascii=False)).replace("\n", "\\n")
        rows.append((i, c["group"], what, c["expected"], got, match, reason))
    if markdown:
        print("| # | 分類 | 入力 | 期待 | 結果 |")
        print("|---|---|---|---|---|")
        for i, g, w, e, got, m, _ in rows:
            w = w.replace("|", "\\|")
            print(f"| {i} | {g} | `{w}` | {e} | {'' if m else '**違う** '}{got} |")
    else:
        for i, g, w, e, got, m, reason in rows:
            print(f"#{i:03d} {'OK' if m else 'NG'} {got:5} 期待={e:5} {g} / {w}")
            if not m:
                print(f"      理由: {reason}")
    print(f"\n{ok}/{len(cases)} が期待どおり")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
