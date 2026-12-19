#!/usr/bin/env python3
"""aws-public の見張り（PreToolUse の hook）。

AI が打とうとしているコマンドやファイルの操作を見て、AWS の危ない操作を止める。

- deny: AI からは実行しない（本人が自分のターミナルで打つ）
- ask: 本人に確かめる
- 何も出さない: いつもの許可の流れに任せる（"allow" は出さない。許可の確認を飛ばさないため）

標準入力に Claude Code（または Codex）の hook の JSON を受け取り、標準出力に判定の JSON を出す。
AWS には接続しない。認証情報も読まない。外へ送るものも無い。
Python 3.9 以降の標準ライブラリだけで動く。
"""
import json
import os
import re
import shlex
import sys

PREFIX = "[aws-public の見張り]"
DENY, ASK, PASS = "deny", "ask", "pass"
RANK = {PASS: 0, ASK: 1, DENY: 2}
MAX_FILE_BYTES = 1_000_000
MAX_DEPTH = 3

CONFIG_NAME = "aws-accounts.local.md"

# 認証やプロファイルを変える環境変数。コマンドの中で読んでも変えても止める
CRED_ENV = (
    "AWS_PROFILE", "AWS_DEFAULT_PROFILE", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY",
    "AWS_SESSION_TOKEN", "AWS_SECURITY_TOKEN", "AWS_CONFIG_FILE", "AWS_SHARED_CREDENTIALS_FILE",
    "AWS_ROLE_ARN", "AWS_ROLE_SESSION_NAME", "AWS_WEB_IDENTITY_TOKEN_FILE",
    "AWS_CONTAINER_CREDENTIALS_FULL_URI", "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI",
    "AWS_CONTAINER_AUTHORIZATION_TOKEN", "AWS_CONTAINER_AUTHORIZATION_TOKEN_FILE",
    "AWS_EC2_METADATA_DISABLED", "AWS_EC2_METADATA_SERVICE_ENDPOINT", "AWS_ENDPOINT_URL",
    "AWS_BEARER_TOKEN_BEDROCK", "AWS_LOGIN_CACHE_DIRECTORY", "AWS_SSO_CACHE_DIRECTORY",
)
RE_CRED_ENV = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(CRED_ENV) + r"|AWS_ENDPOINT_URL_[A-Z0-9_]+)(?![A-Za-z0-9_])")
RE_PATH_CHANGE = re.compile(r"(?:^|[\s;&|(`])(?:export\s+|declare\s+-x\s+|typeset\s+-x\s+)?PATH\+?=|(?:^|[\s;&|(])(?:export|unset)\s+PATH\b|\bpath\+?=\(|\bpath\[\d*\]=")
# 秘密の入った置き場所（読むのも書くのも止める）
RE_SECRET_PATH = re.compile(r"\.aws/(?:credentials|sso(?:/|\b)|cli/cache|login(?:/|\b)|\*|\[)|\.aws/?(?=[\s'\"]|$)")
RE_AWS_CONFIG = re.compile(r"\.aws/config\b")
RE_REAL_AWS_DIR = re.compile(r"aws-cli/|/awscli\b|-m\s+awscli\b")

# AWS を触る道具（見分けにくい形で包んだら確かめる）
RE_AWS_WORD = re.compile(r"(?<![\w.\-])aws2?(?![\w.\-])|(?<![\w.\-/])(?:terraform|tofu|terragrunt|cdk|cdktf|pulumi|serverless|sls|copilot|chalice)(?![\w.\-])|boto3|botocore|@aws-sdk|aws-sdk|amazon/aws-cli")

SEPARATORS = {";", "&&", "||", "&", "(", ")", ";;", "|&"}
PIPE = "|"
REDIRECTS = {">", ">>", "<", "<<", "<<<", ">&", "<&", "&>", "&>>", ">|", "<>"}
SAFE_FILTERS = {"jq", "grep", "egrep", "fgrep", "rg", "head", "tail", "cut", "sort", "uniq", "wc", "column", "tr", "cat", "less", "more", "true", "yq", "base64"}
WRAPPERS = {"eval", "exec", "xargs", "source", ".", "sudo", "doas", "nohup", "time", "timeout", "watch", "parallel", "env", "command", "builtin", "nice", "script", "expect", "caffeinate", "stdbuf", "unbuffer", "chronic", "flock", "su", "runuser", "docker", "podman", "npx", "pnpx", "bunx", "uvx", "pipx"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "csh", "tcsh"}
INTERPRETERS = {"python", "python3", "node", "perl", "ruby", "php", "deno", "bun", "osascript", "awk", "gawk", "sed"}
FINDERS = {"find", "locate", "mdfind", "fd", "whereis"}

# 読むだけの操作（頭の語）
READ_VERBS = ("describe", "list", "get", "head", "search", "lookup", "scan", "query", "batch-get",
              "filter", "wait", "validate", "estimate", "simulate", "check", "select", "view",
              "download", "preview", "help", "decode", "detect", "test-dns-answer", "tail")
READ_EXACT = {
    ("sts", "get-caller-identity"), ("sts", "get-access-key-info"), ("sts", "decode-authorization-message"),
    ("logs", "start-query"), ("logs", "stop-query"), ("logs", "start-live-tail"),
    ("cloudtrail", "lookup-events"), ("athena", "get-query-results"),
    ("configure", "list"), ("configure", "get"), ("configure", "list-profiles"),
    ("pricing", "get-products"), ("s3", "ls"), ("s3", "presign"),
}
# 秘密の値を読む操作（ask）
SECRET_READS = {
    ("secretsmanager", "get-secret-value"), ("secretsmanager", "batch-get-secret-value"),
    ("kms", "decrypt"), ("kms", "generate-data-key"), ("kms", "generate-data-key-pair"),
    ("ec2", "get-password-data"), ("ecr", "get-login-password"), ("ecr", "get-authorization-token"),
    ("ecr-public", "get-login-password"), ("ecr-public", "get-authorization-token"),
    ("rds", "generate-db-auth-token"), ("codeartifact", "get-authorization-token"),
    ("lightsail", "get-instance-access-details"), ("iam", "get-ssh-public-key"),
    ("cognito-identity", "get-credentials-for-identity"), ("dsql", "generate-db-connect-admin-auth-token"),
    ("dsql", "generate-db-connect-auth-token"), ("redshift", "get-cluster-credentials"),
    ("redshift", "get-cluster-credentials-with-iam"), ("redshift-serverless", "get-credentials"),
}
SSM_DECRYPT_OPS = {"get-parameter", "get-parameters", "get-parameters-by-path", "get-parameter-history"}
# 新しい認証を手に入れる・認証を書き換える操作（deny）
CRED_OPS = {
    ("sts", "assume-role"), ("sts", "assume-role-with-web-identity"), ("sts", "assume-role-with-saml"),
    ("sts", "get-session-token"), ("sts", "get-federation-token"), ("sts", "assume-root"),
    ("sso", "get-role-credentials"), ("configure", "set"), ("configure", "import"),
    ("configure", "export-credentials"), ("configure", ""), ("signin", "create-o-auth-2-token"),
}
LOGIN_OPS = {("sso", "login"), ("login", ""), ("configure", "sso"), ("configure", "sso-session"), ("sso", "logout"), ("logout", "")}

# 記録や見張りを止める（deny）
MONITOR_STOP = {
    ("cloudtrail", "stop-logging"), ("cloudtrail", "delete-trail"), ("cloudtrail", "delete-event-data-store"),
    ("cloudtrail", "stop-event-data-store-ingestion"),
    ("guardduty", "delete-detector"), ("guardduty", "disassociate-from-master-account"),
    ("guardduty", "disassociate-from-administrator-account"), ("guardduty", "stop-monitoring-members"),
    ("guardduty", "delete-publishing-destination"), ("guardduty", "disable-organization-admin-account"),
    ("configservice", "stop-configuration-recorder"), ("configservice", "delete-configuration-recorder"),
    ("configservice", "delete-delivery-channel"), ("configservice", "delete-service-linked-configuration-recorder"),
    ("securityhub", "disable-security-hub"), ("securityhub", "disassociate-from-administrator-account"),
    ("securityhub", "disassociate-from-master-account"), ("securityhub", "disable-organization-admin-account"),
    ("accessanalyzer", "delete-analyzer"), ("macie2", "disable-macie"), ("inspector2", "disable"),
    ("detective", "delete-graph"), ("ec2", "delete-flow-logs"), ("ec2", "disable-ebs-encryption-by-default"),
    ("organizations", "leave-organization"), ("iam", "delete-role-permissions-boundary"),
    ("iam", "delete-user-permissions-boundary"),
}
# 記録や見張りを弱めるかもしれない（ask）
MONITOR_WEAKEN = {
    ("cloudtrail", "update-trail"), ("cloudtrail", "put-event-selectors"), ("cloudtrail", "put-insight-selectors"),
    ("cloudtrail", "update-event-data-store"), ("guardduty", "update-detector"), ("guardduty", "create-filter"),
    ("guardduty", "update-filter"), ("guardduty", "archive-findings"), ("configservice", "put-configuration-recorder"),
    ("securityhub", "batch-disable-standards"), ("securityhub", "update-standards-control"),
    ("securityhub", "batch-update-standards-control-associations"), ("securityhub", "update-findings"),
    ("securityhub", "batch-update-findings"), ("logs", "put-retention-policy"), ("logs", "delete-log-group"),
    ("logs", "delete-log-stream"), ("logs", "delete-subscription-filter"), ("cloudwatch", "delete-alarms"),
    ("cloudwatch", "disable-alarm-actions"), ("s3api", "put-bucket-logging"), ("account", "disable-region"),
    ("account", "enable-region"), ("accessanalyzer", "create-archive-rule"),
}

DESTRUCTIVE_VERBS = ("delete", "terminate", "remove", "deregister", "stop", "disable", "detach", "disassociate",
                     "purge", "release", "deactivate", "schedule-key-deletion", "batch-delete", "revoke")
CREATE_VERBS = ("create", "run", "allocate", "request", "purchase", "copy", "import", "start-instances", "deploy",
                "mb", "restore", "register-image", "provision")
GLOBAL_SERVICES = {"iam", "sts", "organizations", "cloudfront", "route53", "route53domains", "budgets", "ce",
                   "account", "health", "globalaccelerator", "pricing", "waf", "shield", "support",
                   "cur", "billing", "freetier", "savingsplans", "artifact", "networkmanager"}
GLOBAL_OPTS_WITH_VALUE = {"--profile", "--region", "--endpoint-url", "--output", "--query", "--color",
                          "--ca-bundle", "--cli-read-timeout", "--cli-connect-timeout", "--cli-binary-format"}
ADMIN_POLICIES = ("AdministratorAccess", "IAMFullAccess", "AWSOrganizationsFullAccess", "PowerUserAccess")
RE_REGION = re.compile(r"^[a-z]{2}(?:-gov|-iso[a-z]*)?-[a-z]+-\d$")
RE_OPEN_CIDR = re.compile(r"0\.0\.0\.0/0|::/0")
RE_PUBLIC_PRINCIPAL = re.compile(r'"Principal"\s*:\s*"\*"|"Principal"\s*:\s*\{[^}]*"(?:AWS|CanonicalUser)"\s*:\s*(?:"\*"|\[[^\]]*"\*")|(?:^|\s)--principal\s+[\'"]?\*')
RE_STAR_ACTION = re.compile(r'"(?:Not)?Action"\s*:\s*(?:"(?:\*|\*:\*)"|\[[^\]]*"(?:\*|\*:\*)")')
RE_ALLUSERS = re.compile(r"acs\.amazonaws\.com/groups/global/(?:AllUsers|AuthenticatedUsers)|uri=http://acs")


class Verdict:
    def __init__(self):
        self.level = PASS
        self.reasons = []

    def add(self, level, reason):
        if RANK[level] > RANK[self.level]:
            self.level = level
        if reason and reason not in self.reasons:
            self.reasons.append(reason)

    def merge(self, other):
        for r in other.reasons:
            if r not in self.reasons:
                self.reasons.append(r)
        if RANK[other.level] > RANK[self.level]:
            self.level = other.level


# ---------------------------------------------------------------- 設定（本番のプロファイルと使うリージョン）

def find_config(cwd):
    cands = []
    for base in (os.environ.get("CLAUDE_PROJECT_DIR"), cwd):
        if base:
            cands.append(os.path.join(base, CONFIG_NAME))
    home = os.environ.get("HOME")
    if home:
        cands.append(os.path.join(home, ".config", "aws-public", CONFIG_NAME))
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def load_config(cwd):
    """aws-accounts.local.md の表から、プロファイルごとの区分と使うリージョンを読む。アカウント ID は読まない。"""
    path = find_config(cwd)
    conf = {"path": path, "profiles": {}, "regions": set()}
    if not path:
        return conf
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return conf
    header = None
    for line in lines:
        s = line.strip()
        if not s.startswith("|"):
            header = None if not s else header
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if header is None:
            if any("区分" in c for c in cells) and any("プロファイル" in c for c in cells):
                header = cells
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        row = dict(zip(header, cells))
        kind = next((v for k, v in row.items() if "区分" in k), "")
        prof = next((v for k, v in row.items() if "プロファイル" in k), "").strip("` ")
        regs = next((v for k, v in row.items() if "リージョン" in k), "")
        reg_list = [r for r in re.split(r"[\s,、・/`]+", regs) if RE_REGION.match(r)]
        if not prof:
            continue
        is_prod = not ("検証" in kind and "本番" not in kind)
        conf["profiles"][prof] = {"prod": is_prod, "regions": set(reg_list)}
        conf["regions"].update(reg_list)
    return conf


# ---------------------------------------------------------------- コマンドの切り分け

def tokenize(cmd):
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=";&|()<>")
    lex.whitespace_split = True
    lex.commenters = ""
    return list(lex)


def split_segments(tokens):
    """区切り（; && || & など）でコマンドに分け、各コマンドはパイプでさらに分ける。"""
    pipelines, cur, pipe = [], [], []
    redir_targets = []
    skip_next = False
    for idx, t in enumerate(tokens):
        if t.isdigit() and idx + 1 < len(tokens) and tokens[idx + 1] in REDIRECTS:
            continue
        if skip_next:
            redir_targets.append(t)
            skip_next = False
            continue
        if t in SEPARATORS:
            if cur:
                pipe.append(cur)
            if pipe:
                pipelines.append(pipe)
            cur, pipe = [], []
            continue
        if t == PIPE:
            if cur:
                pipe.append(cur)
            cur = []
            continue
        if t in REDIRECTS:
            skip_next = True
            continue
        cur.append(t)
    if cur:
        pipe.append(cur)
    if pipe:
        pipelines.append(pipe)
    return pipelines, redir_targets


def strip_prefix(words):
    """先頭の VAR=値 と、包むだけのコマンド（sudo・env・nohup など）を外す。外したものも返す。"""
    assigns, wrappers = [], []
    i = 0
    while i < len(words):
        w = words[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", w):
            assigns.append(w)
            i += 1
            continue
        base = os.path.basename(w)
        if base in WRAPPERS and base not in ("docker", "podman", "npx", "pnpx", "bunx", "uvx", "pipx", "eval", "xargs", "source", "."):
            wrappers.append(base)
            i += 1
            # 包むコマンドの引数（-u 名前、数字の秒数など）を飛ばす
            while i < len(words) and (words[i].startswith("-") or re.fullmatch(r"\d+[smhd]?", words[i])):
                if words[i] in ("-u", "-g", "-n", "-s", "-k") and i + 1 < len(words):
                    i += 1
                i += 1
            continue
        break
    return assigns, wrappers, words[i:]


def is_aws_bin(word):
    base = os.path.basename(word)
    return base in ("aws", "aws2")


KNOWN_FLAGS = {"--debug", "--no-verify-ssl", "--no-paginate", "--no-sign-request", "--no-cli-pager",
               "--cli-auto-prompt", "--no-cli-auto-prompt", "--recursive", "--dryrun", "--dry-run", "--quiet",
               "--delete", "--force", "--exact-timestamps", "--follow-symlinks", "--no-follow-symlinks",
               "--no-progress", "--only-show-errors", "--human-readable", "--summarize", "--with-decryption",
               "--publicly-accessible", "--associate-public-ip-address", "--map-public-ip-on-launch",
               "--allow-external-principals", "--enable", "--force-delete-without-recovery",
               "--skip-final-snapshot", "--delete-automated-backups", "--multi-az", "--apply-immediately",
               "--include-global-service-events", "--is-multi-region-trail", "--enable-log-file-validation",
               "--disable-api-termination", "--overwrite", "--version", "--help"}


def parse_aws(args):
    """aws の引数から、サービス・操作・オプション・残りの引数を取り出す。"""
    opts, pos = {}, []
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith("--"):
            key, eq, val = a.partition("=")
            if eq:
                opts.setdefault(key, []).append(val)
                i += 1
                continue
            if key in GLOBAL_OPTS_WITH_VALUE:
                opts.setdefault(key, []).append(args[i + 1] if i + 1 < len(args) else "")
                i += 2
                continue
            if key in KNOWN_FLAGS or key.startswith("--no-") or len(pos) < 2:
                opts.setdefault(key, []).append("")
                i += 1
                continue
            vals = []
            j = i + 1
            while j < len(args) and not args[j].startswith("--"):
                vals.append(args[j])
                j += 1
            opts.setdefault(key, []).append(" ".join(vals))
            i = j
            continue
        pos.append(a)
        i += 1
    service = pos[0] if pos else ""
    op = pos[1] if len(pos) > 1 else ""
    return service, op, opts, pos[2:]


def read_file_arg(value, cwd):
    """file:// で渡されたポリシーなどを読む（~/.aws の中は読まない）。"""
    m = re.match(r"^fileb?://(.+)$", value)
    if not m:
        return ""
    p = os.path.expanduser(m.group(1))
    if not os.path.isabs(p):
        p = os.path.join(cwd or ".", p)
    if RE_SECRET_PATH.search(p) or RE_AWS_CONFIG.search(p):
        return ""
    try:
        if os.path.getsize(p) > MAX_FILE_BYTES:
            return ""
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


# ---------------------------------------------------------------- aws の1つのコマンドを判定する

def judge_aws(args, assigns, ctx, v):
    service, op, opts, rest = parse_aws(args)
    so = (service, op)
    text_parts = [" ".join(args)]
    unseen_file = False
    for a in args:
        for piece in re.findall(r"fileb?://\S+", a):
            content = read_file_arg(piece, ctx["cwd"])
            if content:
                text_parts.append(content)
            else:
                unseen_file = True
    text = "\n".join(text_parts)

    if not service or service.startswith("-"):
        return
    if "$" in service or "$" in op or "`" in service or "`" in op:
        v.add(ASK, "aws のサービスや操作の名前が変数で書かれていて、何をするか見分けられない")
        return
    if service in ("help", "--version"):
        return

    # 認証を手に入れる・書き換える
    if so in CRED_OPS or (service == "configure" and op not in ("list", "get", "list-profiles", "sso", "sso-session")):
        v.add(DENY, f"`aws {service} {op}`".replace(" `", "`").strip() + " は、新しい認証を手に入れるか、認証の設定を書き換える。AI からは実行しない。プロファイルを切り替えたいときは、本人が自分でログインして使うプロファイルを伝える")
        return
    if so in LOGIN_OPS:
        v.add(ASK, "AWS へのログインは本人が行う。AI が自分でログインやプロファイルの切り替えをしない")
        return

    # どのプロファイル・リージョンで動くか
    prof_opt = (opts.get("--profile") or [None])[-1]
    session_prof = ctx["session_profile"]
    profile = prof_opt or session_prof
    if prof_opt is not None:
        if "$" in prof_opt or "`" in prof_opt:
            v.add(ASK, "--profile の値が変数で、どのプロファイルか見分けられない")
        elif prof_opt != session_prof:
            v.add(ASK, f"コマンドの中でプロファイルを {prof_opt} に切り替えている。本人がこのプロファイルを使うよう頼んだか確かめる")
    region = (opts.get("--region") or [None])[-1]
    for a in assigns:
        k, _, val = a.partition("=")
        if k in ("AWS_REGION", "AWS_DEFAULT_REGION"):
            region = region or val
    region = region or ctx["session_region"]
    if region and ("$" in region or "`" in region):
        v.add(ASK, "--region の値が変数で、どのリージョンか見分けられない")
        region = None

    # 読むだけか
    dry = "--dry-run" in opts or "--dryrun" in opts
    is_read = (so in READ_EXACT or any(op == r or op.startswith(r + "-") for r in READ_VERBS)
               or op in ("wait", "help") or op == "")
    if service == "s3":
        is_read = op in ("ls", "presign") or (op in ("cp", "sync") and not _s3_dest_is_remote(rest))
    if service == "dynamodb" and op in ("execute-statement", "batch-execute-statement", "execute-transaction"):
        is_read = not re.search(r"\b(INSERT|UPDATE|DELETE|REPLACE)\b", text, re.I)

    # 秘密の値を読む
    if so in SECRET_READS or (service == "ssm" and op in SSM_DECRYPT_OPS and "--with-decryption" in opts):
        v.add(ASK, f"`aws {service} {op}` は秘密の値を読み、会話や記録に残る。本人が要ると言ったときだけ読む")
        return

    if is_read or dry:
        return

    # ここから下は状態を変える操作
    conf = ctx["config"]
    pinfo = conf["profiles"].get(profile or "default")
    prof_label = profile or "default"
    if not prof_opt and ctx["env_keys"]:
        pinfo, prof_label = None, "環境変数の鍵"
    if pinfo is None or pinfo["prod"]:
        why = ("aws-accounts.local.md の表で本番" if pinfo else
               ("aws-accounts.local.md の表に無いので本番として扱う" if conf["path"] else
                "aws-accounts.local.md が無いので本番として扱う"))
        v.add(ASK, f"本番への変更（プロファイル {prof_label}。{why}）: `aws {service} {op}`")

    # 記録や見張りを止める
    if so in MONITOR_STOP:
        v.add(DENY, f"`aws {service} {op}` は、記録や見張り（CloudTrail・GuardDuty・Config・Security Hub・権限の上限など）を止める・消す。AI からは実行しない")
        return
    if service == "guardduty" and op == "update-detector" and "--no-enable" in opts:
        v.add(DENY, "GuardDuty を止める（update-detector --no-enable）。AI からは実行しない")
        return
    if so in MONITOR_WEAKEN:
        v.add(ASK, f"`aws {service} {op}` は、記録・見張り・ログの保持を弱めることがある")

    # IAM・組織
    if service == "iam":
        judge_iam(op, opts, text, v)
    elif service in ("organizations", "sso-admin", "identitystore", "account"):
        v.add(ASK, f"`aws {service} {op}` は、組織・アカウント・ログインの権限を変える")

    # 外に開く
    judge_exposure(service, op, opts, text, v)

    # 消す・止める
    if (any(op == d or op.startswith(d + "-") for d in DESTRUCTIVE_VERBS)
            or op.startswith("schedule-key-deletion")
            or (service == "s3" and op in ("rm", "rb", "mv"))
            or (service == "s3" and op == "sync" and "--delete" in opts)
            or (service == "dynamodb" and re.search(r"\bDELETE\b", text, re.I))):
        if so not in MONITOR_STOP:
            v.add(ASK, f"消す・止める操作: `aws {service} {op}`。消える範囲と戻せるかを確かめてから")
    if re.search(r"--no-deletion-protection|--deletion-protection-enabled\s+false|--no-enable-termination-protection|--no-disable-api-termination|--disable-api-termination\s+false|deletion_protection\.enabled,Value=false|DeletionProtection\W+false", text):
        v.add(ASK, "削除保護を外す")

    # 使うリージョンの外で作る
    allowed = (pinfo or {}).get("regions") or conf["regions"]
    if allowed and service not in GLOBAL_SERVICES and "tag" not in op and any(op == c or op.startswith(c + "-") for c in CREATE_VERBS):
        if not region:
            v.add(ASK, f"リージョンが分からないまま作ろうとしている（使うリージョン: {', '.join(sorted(allowed))}）。--region を付ける")
        elif region not in allowed:
            v.add(ASK, f"決めたリージョン（{', '.join(sorted(allowed))}）の外の {region} で作ろうとしている")

    if unseen_file:
        v.add(ASK, "file:// で渡したファイルを読めず、中身を確かめられない")
    if "--cli-input-json" in opts or "--cli-input-yaml" in opts:
        if not any(re.match(r"^fileb?://", x) for x in (opts.get("--cli-input-json", []) + opts.get("--cli-input-yaml", []))):
            v.add(ASK, "--cli-input-json の中身を確かめられない")


def _s3_dest_is_remote(rest):
    paths = [r for r in rest if not r.startswith("-")]
    return bool(paths) and paths[-1].startswith("s3://")


def judge_iam(op, opts, text, v):
    if op in ("create-access-key", "create-user", "create-login-profile", "update-login-profile",
              "create-service-specific-credential", "upload-ssh-public-key", "add-user-to-group",
              "update-access-key", "create-saml-provider"):
        v.add(DENY, f"`aws iam {op}` は、長く使える鍵・人の利用者・ログインの入り口を作る。AI からは実行しない。AI には短い時間だけ効くロールを使う")
        return
    if op.startswith("attach-") or op.startswith("put-") or op.startswith("create-policy") or op in ("create-role", "update-assume-role-policy"):
        if any(p in text for p in ADMIN_POLICIES):
            v.add(DENY, "管理者の権限（AdministratorAccess など）を付ける。AI からは実行しない")
            return
        if RE_STAR_ACTION.search(text) and re.search(r'"Effect"\s*:\s*"Allow"', text):
            v.add(DENY, "すべての操作（Action: \"*\"）を許すポリシーを付ける。AI からは実行しない")
            return
        if op in ("create-role", "update-assume-role-policy") and RE_PUBLIC_PRINCIPAL.search(text):
            v.add(DENY, "信頼ポリシーで誰でも（Principal: \"*\"）ロールを借りられるようにする。AI からは実行しない")
            return
    if op in ("put-role-permissions-boundary", "put-user-permissions-boundary"):
        v.add(ASK, "権限の上限（Permissions Boundary）を付け替える")
        return
    v.add(ASK, f"IAM の変更: `aws iam {op}`。権限が広がらないか確かめる")


def judge_exposure(service, op, opts, text, v):
    hits = []
    if service in ("s3api", "s3control") and op == "delete-public-access-block":
        hits.append("パブリックアクセスのブロックを外す")
    if op in ("put-public-access-block", "put-account-public-access-block") and re.search(r"=\s*false|:\s*false", text, re.I):
        hits.append("パブリックアクセスのブロックの一部を外す")
    if re.search(r"--acl\s+(public-read|public-read-write|authenticated-read)|--acl=(public|authenticated)", text) or RE_ALLUSERS.search(text):
        hits.append("S3 の ACL で誰でも読める・書けるようにする")
    if RE_PUBLIC_PRINCIPAL.search(text) and not (service == "iam"):
        hits.append("ポリシーで誰でも（Principal: \"*\"）使えるようにする")
    narrowing = any(op == d or op.startswith(d + "-") for d in ("revoke", "delete", "remove", "disassociate", "detach"))
    if RE_OPEN_CIDR.search(text) and not narrowing:
        hits.append("0.0.0.0/0 または ::/0（インターネット全体）に開く")
    if "--publicly-accessible" in opts:
        hits.append("DB などを外から届く設定にする（--publicly-accessible）")
    if "--associate-public-ip-address" in opts or "--map-public-ip-on-launch" in opts:
        hits.append("パブリック IP を付ける")
    if op in ("modify-snapshot-attribute", "modify-image-attribute", "modify-db-snapshot-attribute",
              "modify-db-cluster-snapshot-attribute", "modify-fpga-image-attribute") and re.search(r"\ball\b", text):
        hits.append("スナップショット・AMI をすべてのアカウントに共有する")
    if op in ("disable-image-block-public-access", "disable-snapshot-block-public-access",
              "disable-serial-console-access", "disable-image-deregistration-protection"):
        hits.append(f"公開を防ぐ設定を外す（{op}）")
    if service == "lambda" and op in ("create-function-url-config", "update-function-url-config") and re.search(r"--auth-type\s+NONE|--auth-type=NONE", text):
        hits.append("Lambda の関数 URL を認証なしで公開する")
    if service == "ram" and "--allow-external-principals" in opts:
        hits.append("組織の外のアカウントと共有する")
    if service in ("ec2",) and op == "create-internet-gateway":
        hits.append("インターネットへの出入り口を作る")
    for h in hits:
        v.add(ASK, "外に開く変更: " + h)


# ---------------------------------------------------------------- コマンド全体を判定する

def judge_command(cmd, ctx, depth=0):
    v = Verdict()
    if not cmd or not cmd.strip():
        return v
    aws_related = bool(RE_AWS_WORD.search(cmd))

    # 文字列のまま見て分かるもの（包んでも、分け方が分からなくても効く）
    if RE_SECRET_PATH.search(cmd):
        v.add(DENY, "AWS の認証情報の置き場所（~/.aws/credentials・~/.aws/sso・~/.aws/login・~/.aws/cli/cache など）を読む・書く・一覧する。AI からは触らない")
    elif RE_AWS_CONFIG.search(cmd):
        if re.search(r">|\btee\b|\bsed\s+-i|\bcp\b|\bmv\b|\brm\b|\bln\b|\bchmod\b|\btouch\b|\btruncate\b|\bperl\s+-[a-z]*i", cmd):
            v.add(DENY, "~/.aws/config を書き換える。プロファイルの設定は本人が変える")
        else:
            v.add(ASK, "~/.aws/config を読む。プロファイル名やロールの ARN（アカウント ID を含む）が会話に出る")
    m = RE_CRED_ENV.search(cmd)
    if m:
        v.add(DENY, f"認証やプロファイルの環境変数（{m.group(1)}）をコマンドの中で読む・変える。AI からは触らない。プロファイルを変えたいときは本人に頼む")
    if RE_PATH_CHANGE.search(cmd):
        v.add(DENY, "PATH を書き換える。本物の aws を探して動かす形になるので、AI からは行わない")
    if RE_REAL_AWS_DIR.search(cmd):
        v.add(DENY, "aws の本体（awscli・aws-cli のフォルダ）を直接呼ぶ。PATH にある aws だけを使う")
    if re.search(r"\bclaude\s+plugin\s+(disable|uninstall|remove)\b", cmd) and "aws-public" in cmd:
        v.add(DENY, "この見張りの入ったプラグインを止める・外す。本人が自分で行う")

    try:
        tokens = tokenize(cmd)
    except ValueError:
        if aws_related:
            v.add(ASK, "コマンドの形（引用符の閉じ忘れなど）を読み取れず、AWS に何をするか見分けられない")
        return v

    pipelines, redir_targets = split_segments(tokens)
    for t in redir_targets:
        if os.path.basename(t) == CONFIG_NAME:
            v.add(ASK, f"{CONFIG_NAME}（本番と検証の表）を書き換える。本番の見分けが変わるので本人が確かめる")
    if re.search(r"(sed\s+-i|\btee\b|\bmv\b|\bcp\b|\brm\b|\bperl\s+-[a-z]*i)[^;&|]*" + re.escape(CONFIG_NAME), cmd):
        v.add(ASK, f"{CONFIG_NAME}（本番と検証の表）を書き換える。本番の見分けが変わるので本人が確かめる")

    compound = len(pipelines) > 1 or "\n" in cmd.strip()
    subst = has_substitution(cmd)
    if aws_related and compound:
        v.add(ASK, "1行に複数のコマンドを並べていて、AWS に何をするか見分けにくい。1つずつ打つ")
    if aws_related and subst:
        v.add(ASK, "コマンドの置き換え（$(...) やバッククォート）を使っていて、AWS に渡る値を見分けられない")

    for pipe in pipelines:
        aws_in_pipe = False
        others = []
        for seg in pipe:
            b0 = os.path.basename(seg[0]) if seg else ""
            if b0 in ("command", "builtin", "type", "which", "hash", "whence", "where") and (b0 != "command" or any(w in ("-v", "-V") for w in seg[1:])):
                others.append(b0)
                continue
            if (b0 in ("env", "printenv", "set") and all(w.startswith("-") for w in seg[1:]) and b0 != "set" or seg == ["set"]
                    or (b0 in ("export", "declare", "typeset") and (len(seg) == 1 or seg[1:] in (["-p"], ["-x"], ["-px"])))):
                v.add(ASK, "環境変数の一覧を出すと、AWS の鍵が会話に出ることがある")
            assigns, wrappers, words = strip_prefix(seg)
            if not words:
                continue
            head = words[0]
            base = os.path.basename(head)
            if is_aws_bin(head):
                aws_in_pipe = True
                if "/" in head:
                    v.add(DENY, f"aws をフルパス（{head}）で呼んでいる。PATH にある aws だけを使う。本物を探して動かさない")
                if wrappers:
                    v.add(ASK, f"aws を {', '.join(wrappers)} で包んでいて、見分けにくい")
                judge_aws(words[1:], assigns, ctx, v)
                continue
            if any(is_aws_bin(w) and "/" in w for w in words):
                v.add(DENY, "aws をフルパスで渡している。PATH にある aws だけを使う")
            inner_idx = next((k for k, w in enumerate(words[1:], start=1) if is_aws_bin(w)), None)
            if inner_idx is not None and base not in SHELLS and base not in ("which", "type", "whereis", "man", "command", "hash") and base not in FINDERS:
                v.add(ASK, f"aws を {base} の中で動かしていて、見分けにくい")
                judge_aws(words[inner_idx + 1:], [], ctx, v)
            others.append(base)
            if base in SHELLS:
                inner = _shell_c_arg(words)
                if inner is not None and depth < MAX_DEPTH:
                    sub = judge_command(inner, ctx, depth + 1)
                    v.merge(sub)
                    if RE_AWS_WORD.search(inner):
                        v.add(ASK, f"{base} -c で包んでいて、見分けにくい")
                elif RE_AWS_WORD.search(" ".join(words[1:])):
                    v.add(ASK, f"{base} でスクリプトを通して AWS を触ると、中身を見分けられない")
            elif base == "eval":
                inner = " ".join(words[1:])
                if depth < MAX_DEPTH:
                    v.merge(judge_command(inner, ctx, depth + 1))
                if aws_related:
                    v.add(ASK, "eval で包んでいて、見分けにくい")
            elif base in ("xargs", "parallel", "watch", "docker", "podman", "npx", "pnpx", "bunx", "uvx", "pipx", "source", ".") or (base == "find" and "-exec" in words):
                if aws_related:
                    v.add(ASK, f"{base} を通して AWS を触ると、実際に何が動くか見分けられない")
            elif base in INTERPRETERS and RE_AWS_WORD.search(" ".join(words[1:])):
                v.add(ASK, f"{base} で AWS を触るコードを動かすと、中身を見分けられない（SDK など）")
            elif base in FINDERS and re.search(r"(?<![\w.-])aws2?(?![\w.-])", " ".join(words[1:])):
                v.add(ASK, "aws の本体を探している。PATH にある aws だけを使う")
            judge_iac(base, words, ctx, v)
        if aws_in_pipe:
            unsafe = [o for o in others if o not in SAFE_FILTERS]
            if unsafe:
                v.add(ASK, f"aws の出力を {', '.join(unsafe)} に渡していて、何をするか見分けにくい")
    return v


def has_substitution(cmd):
    """シングルクォートの外にある $(...)・バッククォート・<(...)・>(...) を探す。
    --query の JMESPath がシングルクォートの中で使うバッククォートは置き換えではない。"""
    single = double = False
    i = 0
    while i < len(cmd):
        ch = cmd[i]
        if ch == "\\" and not single:
            i += 2
            continue
        if ch == "'" and not double:
            single = not single
        elif ch == '"' and not single:
            double = not double
        elif not single:
            if ch == "`" or cmd.startswith("$(", i) or (not double and (cmd.startswith("<(", i) or cmd.startswith(">(", i))):
                return True
        i += 1
    return False


def _shell_c_arg(words):
    for i, w in enumerate(words[1:], start=1):
        if w == "-c" or (w.startswith("-") and not w.startswith("--") and "c" in w[1:]):
            return words[i + 1] if i + 1 < len(words) else ""
    return None


def judge_iac(base, words, ctx, v):
    sub = [w for w in words[1:] if not w.startswith("-")]
    first = sub[0] if sub else ""
    if base in ("terraform", "tofu", "terragrunt") and first in ("apply", "destroy", "import", "state", "taint", "untaint", "force-unlock", "workspace"):
        if first == "state" and len(sub) > 1 and sub[1] in ("list", "show", "pull"):
            return
        if first == "workspace" and len(sub) > 1 and sub[1] in ("list", "show", "select"):
            return
        v.add(ASK, f"{base} {first} は AWS を変える。hook では中身を見分けられないので、plan の結果を本人に見せてから")
    elif base in ("cdk", "cdktf") and first in ("deploy", "destroy", "bootstrap", "import", "watch", "migrate", "rollback", "gc", "refactor"):
        v.add(ASK, f"{base} {first} は AWS を変える。hook では中身を見分けられないので、diff の結果を本人に見せてから")
    elif base == "sam" and first in ("deploy", "delete", "sync", "remote"):
        v.add(ASK, f"sam {first} は AWS を変える")
    elif base == "pulumi" and first in ("up", "destroy", "import", "refresh", "cancel", "state"):
        v.add(ASK, f"pulumi {first} は AWS を変える")
    elif base in ("serverless", "sls") and first in ("deploy", "remove", "rollback"):
        v.add(ASK, f"{base} {first} は AWS を変える")
    elif base in ("copilot", "eb", "amplify", "chalice") and first in ("deploy", "delete", "terminate", "publish", "push", "svc", "env", "app", "init", "create"):
        v.add(ASK, f"{base} {first} は AWS を変える")


# ---------------------------------------------------------------- ファイルを読む・書く道具

def judge_file_tool(tool, tin, ctx):
    v = Verdict()
    cands = [tin.get("file_path"), tin.get("notebook_path"), tin.get("path")]
    if tool == "Glob":
        cands.append(tin.get("pattern"))
    if tool == "Grep":
        cands.append(tin.get("glob"))
    for c in cands:
        if c:
            v.merge(_judge_one_path(tool, str(c)))
    return v


def _judge_one_path(tool, target):
    v = Verdict()
    norm = target.replace("\\", "/")
    if norm.startswith("~/"):
        norm = (os.environ.get("HOME") or "~") + norm[1:]
    home = (os.environ.get("HOME") or "").rstrip("/")
    writes = tool in ("Write", "Edit", "MultiEdit", "NotebookEdit")
    is_aws_dir = bool(re.search(r"(^|/)\.aws(/|$)", norm)) or (home and norm.rstrip("/") == home and tool in ("Grep", "Glob"))
    if re.search(r"(^|/)\.aws/(credentials|sso|login|cli)(/|$)|(^|/)\.aws/?$|(^|/)\.aws/\*", norm):
        v.add(DENY, "AWS の認証情報の置き場所を読む・書く・探す。AI からは触らない")
    elif re.search(r"(^|/)\.aws/config$", norm):
        v.add(DENY if writes else ASK, "~/.aws/config を" + ("書き換える。プロファイルの設定は本人が変える" if writes else "読む。プロファイル名やロールの ARN（アカウント ID を含む）が会話に出る"))
    elif is_aws_dir and tool in ("Grep", "Glob"):
        v.add(ASK, "~/.aws の中を探すと、認証情報に触れることがある")
    if writes:
        base = os.path.basename(norm)
        if base == CONFIG_NAME:
            v.add(ASK, f"{CONFIG_NAME}（本番と検証の表）を書き換える。本番の見分けが変わるので本人が確かめる")
        if re.search(r"(^|/)\.claude/settings(\.local)?\.json$|(^|/)\.codex/(hooks\.json|config\.toml)$|(^|/)hooks/hooks\.json$|aws_guard\.py$", norm):
            v.add(ASK, "hook や権限の設定を書き換える。この見張りが外れることがあるので本人が確かめる")
    return v


# ---------------------------------------------------------------- 入口

def build_ctx(data):
    cwd = data.get("cwd") or os.getcwd()
    env = os.environ
    return {
        "cwd": cwd,
        "config": load_config(cwd),
        "session_profile": env.get("AWS_PROFILE") or env.get("AWS_DEFAULT_PROFILE") or None,
        "session_region": env.get("AWS_REGION") or env.get("AWS_DEFAULT_REGION") or None,
        "env_keys": bool(env.get("AWS_ACCESS_KEY_ID")) and not (env.get("AWS_PROFILE") or env.get("AWS_DEFAULT_PROFILE")),
    }


def decide(data):
    tool = data.get("tool_name") or ""
    tin = data.get("tool_input") or {}
    ctx = build_ctx(data)
    if tool in ("Bash", "PowerShell") or (isinstance(tin, dict) and "command" in tin and tool not in ("apply_patch",)):
        cmd = tin.get("command") if isinstance(tin, dict) else ""
        return judge_command(cmd or "", ctx)
    if tool in ("Read", "Write", "Edit", "MultiEdit", "NotebookEdit", "Grep", "Glob"):
        return judge_file_tool(tool, tin, ctx)
    if tool == "apply_patch":
        patch = tin.get("command") or ""
        v = Verdict()
        files = re.findall(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", patch, re.M)
        for f in files:
            v.merge(judge_file_tool("Write", {"file_path": f.strip()}, ctx))
        return v
    return Verdict()


def render(v, data):
    if v.level == PASS:
        return None
    is_codex = "turn_id" in data
    reasons = "／".join(v.reasons)
    if v.level == DENY:
        msg = f"{PREFIX} 止めました: {reasons}。必要なら、本人が自分のターミナルで実行してください。"
        decision = "deny"
    else:
        msg = f"{PREFIX} 本人の確認が要ります: {reasons}。"
        decision = "ask"
        if is_codex:
            # Codex の PreToolUse は ask に対応していない（ask を返すと hook の失敗として扱われ、そのまま動く）
            decision = "deny"
            msg = f"{PREFIX} 本人の確認が要るので止めました（Codex の hook は確認に対応していません）: {reasons}。本人に内容を見せ、本人が自分のターミナルで実行するか、はっきり了承してから頼み直してください。"
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision, "permissionDecisionReason": msg}}


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw) if raw.strip() else {}
    except ValueError:
        data = {}
        out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                      "permissionDecisionReason": f"{PREFIX} hook の入力を読めませんでした。本人が確かめてください。"}}
        print(json.dumps(out, ensure_ascii=False))
        return 0
    try:
        v = decide(data)
        out = render(v, data)
    except Exception as e:  # 見張りの中で失敗したら、通さずに確かめる
        is_codex = "turn_id" in data
        out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny" if is_codex else "ask",
                                      "permissionDecisionReason": f"{PREFIX} 見張りの中で失敗しました（{type(e).__name__}）。本人が確かめてください。"}}
    if out:
        print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
