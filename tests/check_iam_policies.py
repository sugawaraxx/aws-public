#!/usr/bin/env python3
"""policies/iam/（信頼ポリシーの policies/iam/trust/ を含む）と policies/scp/ のポリシーを、
AWS の公式の Service Reference と照らして検査する。

AWS のアカウントには接続しない。認証情報も読まない。使うのは、AWS が公開している
Service Authorization Reference の機械可読版（認証の要らない JSON）だけ。

    python3 tests/check_iam_policies.py --sar-dir <キャッシュの置き場所> [--download] [--markdown]

--download を付けると、足りない JSON を
https://servicereference.us-east-1.amazonaws.com/v1/<service>/<service>.json から取ってくる。
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POLICY_DIR = ROOT / "policies" / "iam"
TRUST_DIR = POLICY_DIR / "trust"
SCP_DIR = ROOT / "policies" / "scp"
# 管理ポリシーは空白を除いて 6,144 文字、SCP は 5,120 文字まで
SIZE_LIMIT = {"managed": 6144, "trust": 2048, "scp": 5120}
SAR_URL = "https://servicereference.us-east-1.amazonaws.com/v1/{svc}/{svc}.json"

# どのサービスにも付く、リクエストの情報の条件キー（Service Reference には載らない）
GLOBAL_REQUEST_KEYS = {
    "aws:SourceIp", "aws:SecureTransport", "aws:CurrentTime", "aws:PrincipalArn",
    "aws:RequestedRegion", "aws:MultiFactorAuthPresent", "aws:SourceIdentity", "aws:PrincipalAccount",
}

# 読み取りでも1回ごとに料金がかかるサービス（Cost Explorer の API は1回 $0.01）。
# 外したい人が文ごと外せるよう、Sid が Paid で始まる文に分け、その文には料金のかかるものだけを入れる
PAID_SERVICES = {"ce"}
PAID_SID_PREFIX = "Paid"

# DenyIamChanges が、IAM の書き込み系の操作をすべて覆っているかを見るときに、
# 覆わなくてよい操作（読み取り扱いのもの）
IAM_WRITE_OK_TO_SKIP: set[str] = set()


def load_sar(sar_dir: Path, svc: str, download: bool) -> dict:
    path = sar_dir / f"{svc}.json"
    if not path.exists():
        if not download:
            raise SystemExit(f"{path} がありません。--download を付けるか、先に置いてください")
        sar_dir.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(SAR_URL.format(svc=svc), timeout=60) as r:
            path.write_bytes(r.read())
    return json.loads(path.read_text())


def as_list(v):
    return v if isinstance(v, list) else [v]


def arn_regex(fmt: str) -> re.Pattern:
    # arn:${Partition}:ec2:${Region}:${Account}:instance/${InstanceId}
    parts = re.split(r"(\$\{[^}]+\})", fmt)
    rx = "".join(".+" if p.startswith("${") else re.escape(p) for p in parts)
    return re.compile("^" + rx + "$")


def pattern_matches_format(resource: str, fmt: str) -> bool:
    """ポリシーの Resource（* を含む）が、その資源の種類の ARN の形に当たりうるか。"""
    if resource == "*":
        return True
    # ポリシー側の * を、ARN の形の1区切り分の文字に置き換えて、形と比べる
    sample = resource.replace("*", "x")
    sample = sample.replace("arn:aws:", "arn:aws:", 1)
    if arn_regex(fmt).match(sample):
        return True
    # アカウント ID の欄が空の形（image・snapshot など）
    return False


def key_matches(policy_key: str, sar_key: str) -> bool:
    if policy_key == sar_key:
        return True
    if "${TagKey}" in sar_key or "<key>" in sar_key:
        prefix = sar_key.split("${TagKey}")[0].split("<key>")[0]
        return policy_key.startswith(prefix) and len(policy_key) > len(prefix)
    return False


def check_policy(path: Path, sars: dict[str, dict], download: bool, sar_dir: Path, rows: list, problems: list, kind: str = "managed"):
    doc = json.loads(path.read_text())
    name = str(path.relative_to(ROOT / "policies"))
    if doc.get("Version") != "2012-10-17":
        problems.append(f"{name}: Version が 2012-10-17 ではない")
    sids = [s.get("Sid") for s in doc["Statement"]]
    if len(sids) != len(set(sids)):
        problems.append(f"{name}: Sid が重複している")
    compact = len(json.dumps(doc, separators=(",", ":")))
    limit = SIZE_LIMIT[kind]
    if compact > limit:
        problems.append(f"{name}: 空白を除いて {compact} 文字（上限 {limit:,} を超える）")
    rows.append(("size", name, compact, limit))

    for st in doc["Statement"]:
        sid = st.get("Sid", "?")
        if st.get("Effect") not in ("Allow", "Deny"):
            problems.append(f"{name}/{sid}: Effect が Allow / Deny ではない")
        act_key = "Action" if "Action" in st else "NotAction"
        if act_key not in st or ("Resource" not in st and kind != "trust") or (kind == "trust" and "Principal" not in st):
            problems.append(f"{name}/{sid}: Action（NotAction）か Resource（信頼ポリシーでは Principal）が無い")
            continue
        if kind == "trust":
            st = dict(st, Resource="*")
        if kind == "scp" and st.get("Effect") == "Allow" and act_key == "NotAction":
            problems.append(f"{name}/{sid}: SCP の Allow で NotAction は使えない")
        negated = act_key == "NotAction"
        services = {act.partition(":")[0] for act in as_list(st[act_key]) if act != "*"}
        grants = st.get("Effect") == "Allow" and not negated
        if grants and services & PAID_SERVICES and not sid.startswith(PAID_SID_PREFIX):
            problems.append(f"{name}/{sid}: 料金のかかる読み取り（{', '.join(sorted(services & PAID_SERVICES))}）が、Sid が {PAID_SID_PREFIX} で始まる文に分かれていない")
        if sid.startswith(PAID_SID_PREFIX) and services - PAID_SERVICES:
            problems.append(f"{name}/{sid}: 料金のかかる読み取りの文に、ほかのサービス（{', '.join(sorted(services - PAID_SERVICES))}）が混ざっている")
        if sid.startswith(PAID_SID_PREFIX) and st.get("Effect") == "Allow":
            rows.append(("paid", name, sid))
        resources = as_list(st["Resource"])
        cond = st.get("Condition", {})
        cond_keys = [k for op in cond.values() for k in op.keys()]

        for act in as_list(st[act_key]):
            if act == "*":
                rows.append(("action", name, sid, "*", "すべて", "*（すべて）", "—"))
                continue
            svc, _, pat = act.partition(":")
            if svc not in sars:
                sars[svc] = load_sar(sar_dir, svc, download)
            sar = sars[svc]
            res_types = {r["Name"]: r for r in sar.get("Resources", [])}
            matched = [a for a in sar["Actions"] if fnmatch.fnmatchcase(a["Name"], pat)]
            if not matched:
                problems.append(f"{name}/{sid}: {act} は Service Reference に無い")
                rows.append(("action", name, sid, act, "無い", "", ""))
                continue
            for a in matched:
                full = f"{svc}:{a['Name']}"
                a_res = a.get("Resources", [])
                # Resource に当たる資源の種類
                hit_types = []
                for r in a_res:
                    fmts = res_types.get(r["Name"], {}).get("ARNFormats", [])
                    if any(pattern_matches_format(res, f) for res in resources for f in fmts):
                        hit_types.append(r["Name"])
                if a_res and not hit_types:
                    problems.append(f"{name}/{sid}: {full} の Resource {resources} が、この操作の資源の種類に当たらない")
                if resources == ["*"]:
                    types_txt = "*（すべて）"
                else:
                    types_txt = ",".join(hit_types) if a_res else "（資源の指定なし: *）"
                if negated:
                    continue  # NotAction は「この操作を除く」なので、条件キーは除いた操作には当てない
                if "*" in pat and not cond_keys:
                    continue  # ワイルドカードの展開は、下の IAM の網羅の検査で見る
                if not cond_keys:
                    rows.append(("action", name, sid, full, "ある", types_txt, "—"))
                    continue
                for ck in cond_keys:
                    where = []
                    if any(key_matches(ck, k) for k in a.get("ActionConditionKeys", [])):
                        where.append("操作")
                    for r in a_res:
                        if r["Name"] not in hit_types:
                            continue
                        keys = set(r.get("ConditionKeys", [])) | set(res_types.get(r["Name"], {}).get("ConditionKeys", []))
                        if any(key_matches(ck, k) for k in keys):
                            where.append(f"資源:{r['Name']}")
                    if ck in GLOBAL_REQUEST_KEYS:
                        where.append("全体")
                    if len(where) > 6:
                        head = [w for w in where if not w.startswith("資源:")]
                        where = head + [f"資源 {len(where) - len(head)} 種類"]
                    ok = "効く" if where else "載っていない"
                    if not where:
                        problems.append(f"{name}/{sid}: {full} で {ck} は Service Reference に載っていない")
                    rows.append(("action", name, sid, full, "ある", types_txt, f"{ck}: {ok}（{' '.join(where)}）" if where else f"{ck}: {ok}"))

        # Deny の IAM の網羅
        if sid == "DenyIamChanges":
            sar = sars["iam"]
            pats = [a.split(":", 1)[1] for a in as_list(st["Action"])]
            for a in sar["Actions"]:
                p = a.get("Annotations", {}).get("Properties", {})
                if not (p.get("IsWrite") or p.get("IsPermissionManagement") or p.get("IsTaggingOnly")):
                    continue
                covered = any(fnmatch.fnmatchcase(a["Name"], x) for x in pats)
                if not covered and a["Name"] not in IAM_WRITE_OK_TO_SKIP:
                    problems.append(f"{name}/{sid}: 書き込み系の iam:{a['Name']} が拒否されていない")
            n_write = sum(1 for a in sar["Actions"] if any(a.get("Annotations", {}).get("Properties", {}).get(k) for k in ("IsWrite", "IsPermissionManagement", "IsTaggingOnly")))
            n_read_denied = [a["Name"] for a in sar["Actions"]
                             if any(fnmatch.fnmatchcase(a["Name"], x) for x in pats)
                             and not any(a.get("Annotations", {}).get("Properties", {}).get(k) for k in ("IsWrite", "IsPermissionManagement", "IsTaggingOnly"))]
            rows.append(("iam", name, n_write, n_read_denied))
            for x in pats:
                if not any(fnmatch.fnmatchcase(a["Name"], x) for a in sar["Actions"]):
                    problems.append(f"{name}/{sid}: iam:{x} に当たる操作が無い")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sar-dir", type=Path, required=True)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--markdown", action="store_true", help="照らした結果を Markdown の表で出す")
    args = ap.parse_args()

    sars: dict[str, dict] = {"iam": load_sar(args.sar_dir, "iam", args.download)}
    rows: list = []
    problems: list = []
    for kind, folder in (("managed", POLICY_DIR), ("trust", TRUST_DIR), ("scp", SCP_DIR)):
        for path in sorted(folder.glob("*.json")):
            check_policy(path, sars, args.download, args.sar_dir, rows, problems, kind)

    if args.markdown:
        print("| ファイル | Sid | アクション | 実在 | Resource が当たる資源の種類 | 条件キー |")
        print("|---|---|---|---|---|---|")
        for r in rows:
            if r[0] == "action":
                print(f"| {r[1]} | {r[2]} | `{r[3]}` | {r[4]} | {r[5]} | {r[6]} |")
        print()
        for r in rows:
            if r[0] == "size":
                print(f"- {r[1]}: 空白を除いて {r[2]} 文字（上限 {r[3]:,}）")
            if r[0] == "paid":
                print(f"- {r[1]}: 料金のかかる読み取りは {r[2]} の文だけ（外すときはこの文ごと消す）")
            if r[0] == "iam":
                print(f"- {r[1]}: IAM の書き込み・権限管理・タグ付けの操作 {r[2]} 件をすべて拒否。読み取り扱いで拒否に入るもの: {', '.join(r[3]) or 'なし'}")
        print()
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
