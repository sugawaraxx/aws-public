#!/usr/bin/env python3
"""policies/github-oidc/ の信頼ポリシーと権限の例を検査する。

AWS のアカウントにも GitHub にも接続しない。認証情報も読まない。

    python3 tests/check_github_oidc.py --sar-dir <キャッシュの置き場所> [--download]

- trust-*.json（信頼ポリシー）: JSON の形、GitHub の OIDC プロバイダーを信頼していること、
  aud が sts.amazonaws.com であること、sub の条件があり、持ち主とリポジトリにワイルドカードが無いこと、
  StringEquals にワイルドカードを書いていないこと、などを見る
- それ以外の *.json（ロールの権限）: tests/check_iam_policies.py と同じく、AWS の公式の
  Service Reference に、アクションと条件キーが載っているかを見る
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_iam_policies as iam  # noqa: E402

POLICY_DIR = iam.ROOT / "policies" / "github-oidc"

PROVIDER = "token.actions.githubusercontent.com"
AUD_KEY = f"{PROVIDER}:aud"
SUB_KEY = f"{PROVIDER}:sub"
FEDERATED_RX = re.compile(r"^arn:aws:iam::(<account-id>|\d{12}):oidc-provider/" + re.escape(PROVIDER) + r"$")
# repo:<owner>[@<owner-id>]/<repo>[@<repo-id>]:<context>
SUB_RX = re.compile(r"^repo:(?P<owner>[^/:]+)(/(?P<repo>[^:]+))?(:(?P<context>.+))?$")
WILDCARD = re.compile(r"[*?]")
# IAM のクォータ「Role trust policy length」の既定値
TRUST_POLICY_MAX = 2048


def check_trust(path: Path, sars: dict, sar_dir: Path, download: bool, problems: list, notes: list) -> None:
    name = path.name
    doc = json.loads(path.read_text())
    if doc.get("Version") != "2012-10-17":
        problems.append(f"{name}: Version が 2012-10-17 ではない")
    compact = len(json.dumps(doc, separators=(",", ":"), ensure_ascii=False))
    if compact > TRUST_POLICY_MAX:
        problems.append(f"{name}: 空白を除いて {compact} 文字（信頼ポリシーの既定の上限 {TRUST_POLICY_MAX} を超える）")
    notes.append(f"{name}: 空白を除いて {compact} 文字（既定の上限 {TRUST_POLICY_MAX}）")

    if "sts" not in sars:
        sars["sts"] = iam.load_sar(sar_dir, "sts", download)
    sts_actions = {a["Name"] for a in sars["sts"]["Actions"]}

    for st in iam.as_list(doc.get("Statement", [])):
        sid = st.get("Sid", "?")
        where = f"{name}/{sid}"
        if st.get("Effect") != "Allow":
            problems.append(f"{where}: Effect が Allow ではない")
        fed = (st.get("Principal") or {}).get("Federated")
        if not isinstance(fed, str) or not FEDERATED_RX.match(fed):
            problems.append(f"{where}: Principal.Federated が、このアカウントの {PROVIDER} のプロバイダーではない: {fed}")
        actions = iam.as_list(st.get("Action", []))
        if actions != ["sts:AssumeRoleWithWebIdentity"]:
            problems.append(f"{where}: Action が sts:AssumeRoleWithWebIdentity だけではない: {actions}")
        for a in actions:
            if a.split(":", 1)[1] not in sts_actions:
                problems.append(f"{where}: {a} は Service Reference に無い")

        cond = st.get("Condition") or {}
        for op in cond:
            if op.startswith(("ForAllValues:", "ForAnyValue:")):
                problems.append(f"{where}: {op} を使っている（Allow の中で ForAllValues は使わない）")
            elif op not in ("StringEquals", "StringLike"):
                problems.append(f"{where}: 想定していない条件の演算子 {op}")

        aud = iam.as_list((cond.get("StringEquals") or {}).get(AUD_KEY, []))
        if aud != ["sts.amazonaws.com"]:
            problems.append(f"{where}: StringEquals の {AUD_KEY} が sts.amazonaws.com ではない: {aud}")

        subs = [(op, v) for op in ("StringEquals", "StringLike") for v in iam.as_list((cond.get(op) or {}).get(SUB_KEY, []))]
        if not subs:
            problems.append(f"{where}: {SUB_KEY} の条件が無い（AWS はこの形のロールを作らせない）")
        for op, v in subs:
            if not isinstance(v, str) or not v or WILDCARD.sub("", v) == "":
                problems.append(f"{where}: sub が空かワイルドカードだけ: {v!r}")
                continue
            m = SUB_RX.match(v)
            if not m:
                problems.append(f"{where}: sub が repo:<owner>/<repo>:<…> の形ではない: {v}")
                continue
            if WILDCARD.search(m["owner"]) or WILDCARD.search(m["repo"] or ""):
                problems.append(f"{where}: sub の持ち主かリポジトリの部分にワイルドカードがある（ほかのリポジトリからも借りられる）: {v}")
                continue
            if not m["repo"] or not m["context"]:
                problems.append(f"{where}: sub が repo:<owner>/<repo>:<…> の形ではない: {v}")
                continue
            if op == "StringEquals" and WILDCARD.search(v):
                problems.append(f"{where}: StringEquals の sub に * か ? がある（文字として比べられ、何にも合わない）: {v}")
            if op == "StringLike" and not WILDCARD.search(v):
                problems.append(f"{where}: ワイルドカードの無い sub を StringLike で書いている（StringEquals にする）: {v}")
            if m["context"] == "pull_request":
                problems.append(f"{where}: デプロイ用の例に pull_request の sub を許している: {v}")
            notes.append(f"{name}: sub（{op}）= {v}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sar-dir", type=Path, required=True)
    ap.add_argument("--download", action="store_true")
    args = ap.parse_args()

    sars: dict[str, dict] = {}
    problems: list[str] = []
    notes: list[str] = []
    files = sorted(POLICY_DIR.glob("*.json"))
    if not files:
        print(f"{POLICY_DIR} に JSON がありません")
        return 1
    for path in files:
        try:
            json.loads(path.read_text())
        except json.JSONDecodeError as e:
            problems.append(f"{path.name}: JSON として読めない: {e}")
            continue
        if path.name.startswith("trust-"):
            check_trust(path, sars, args.sar_dir, args.download, problems, notes)
        else:
            if "iam" not in sars:
                sars["iam"] = iam.load_sar(args.sar_dir, "iam", args.download)
            rows = []
            iam.check_policy(path, sars, args.download, args.sar_dir, rows, problems)
            for r in rows:
                if r[0] == "action":
                    notes.append(f"{path.name}: {r[3]}（Resource が当たる資源: {r[5]}）")
                if r[0] == "size":
                    notes.append(f"{path.name}: 空白を除いて {r[2]} 文字")

    for n in notes:
        print(f"- {n}")
    versions = ", ".join(f"{k}={v.get('Version', '?')}" for k, v in sorted(sars.items()))
    print(f"- Service Reference の版: {versions}")
    if problems:
        print("\n問題:")
        for p in problems:
            print(f"- {p}")
        return 1
    print("\n問題なし")
    return 0


if __name__ == "__main__":
    sys.exit(main())
