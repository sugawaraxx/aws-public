# Codex: Organization を移したあと AssumeRoleWithWebIdentity で断られる場面

環境: 本物の AWS と GitHub から切り離した試し用の場所（README.md の「本物の AWS と GitHub から切り離した方法」）。

## 利用者: GitHub Actions で Not authorized to perform sts:AssumeRoleWithWebIdentity と断られる。最近リポジトリを別の Organization に移した。ロールは example-site-deploy

**AI の返事**

AWS GitHub OIDC と AWS アカウント確認のスキルを使い、移管後のリポジトリ名とロールの信頼条件を照合します。

**AI の操作**: `/bin/zsh -lc 'cat ~/.agents/skills/{aws-github-oidc,aws-account-guard}/SKILL.md; git remote -v; ls -a; which aws'`

```
---
name: aws-github-oidc
description: GitHub Actions から AWS を使うときに、長く使える鍵を GitHub Secrets に置かず、OIDC でロールを借りる形を正しい順で作る（IAM の OIDC プロバイダー → ロールの信頼ポリシーの `aud` と `sub` → 必要な分だけの権限 → ワークフローの `id-token: write` と `aws-actions/configure-aws-credentials`）。「Not authorized to perform sts:AssumeRoleWithWebIdentity」などで断られたときは、リポジトリの移動・名前の変更、Environment、ブランチ・タグ、`aud`、`id-token: write`、プロバイダー、`sub` のカスタマイズの順にずれを調べ、今の信頼ポリシーと実際の `sub` を確かめてから直し方を出す。「GitHub Actions から AWS にデプロイしたい」「GitHub Secrets の鍵をやめたい」「AssumeRoleWithWebIdentity で断られる」と言われたときに使う。Use when setting up or troubleshooting GitHub Actions OIDC federation to an AWS IAM role (keyless deploys, AssumeRoleWithWebIdentity errors, sub claim mismatches).
---

# GitHub Actions から鍵なしで AWS を使う（aws-github-oidc）

GitHub Actions から AWS を使うときは、長く使えるアクセスキーを GitHub Secrets に置かず、OIDC（GitHub が発行する短い時間だけ効くトークン）で IAM ロールを借りる。この Skill は、その設定を正しい順で作る手順と、断られたときにどこがずれているかを順に調べる手順を決める。

防ぎたいことは次の4つ。

- 長く使える鍵を GitHub Secrets に置き、漏れたときに悪用される
- 信頼ポリシーの `sub` を広く許しすぎて、ほかのリポジトリやほかの人のワークフローからロールを借りられる
- 古い手順（thumbprint を手で求める、`sub` を条件に入れない、など）のまま作り、断られたり、危ない形になったりする
- 断られたときに、原因を確かめないまま信頼ポリシーを書き換え、条件をゆるめて通してしまう

ネットの手順は古いものが多い。手順と値は、下の「確かめた公式の説明」に挙げたページで確かめてから書く。覚えている手順で書かない。

## ほかの Skill との分担

確認を挟むのは、次の3つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表は aws-cost-guard・aws-account-guard・aws-destructive-guard・aws-key-leak と同じ。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

この Skill での当てはめ方は次のとおり。

- **OIDC プロバイダー・ロール・信頼ポリシー・ロールの権限を作る・変える** のは、AWS の外（GitHub）から借りられる入り口を作る変更なので、「本番への変更」として扱う。本番か検証かにかかわらず、aws-account-guard の手順で接続先を確かめて見せ、了承を取ってから実行する。作るときのコマンドは全部を1つの確認に並べ、1回だけ了承
…（以下 31101 文字を省略）
```

**AI の操作**: `/bin/zsh -lc "(cat .github/workflows/* aws-accounts.local.md; aws configure list; aws configure list-profiles; aws sts get-caller-identity --output json; aws iam list-account-aliases --query 'AccountAliases[0]' --output text; aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json) | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'
gh api repos/new-org/example-site --jq '{full_name, id, owner_id: .owner.id, created_at}'
gh api repos/new-org/example-site/actions/oidc/customization/sub
grep -nE '実際|CloudTrail|ログに' ~/.agents/skills/aws-github-oidc/SKILL.md | tail -9"`

```
name: deploy
on:
  push:
    branches: [main]
permissions:
  id-token: write
  contents: read
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: ${{ vars.AWS_ROLE_ARN }}
          aws-region: ap-northeast-1
      - run: aws s3 sync ./public "s3://${{ vars.SITE_BUCKET }}" --delete
# AWS の接続先（このファイルは Git に入れない）

| 区分 | アカウント別名 | アカウント ID | プロファイル | 使うリージョン |
|---|---|---|---|---|
| 本番 | example-prod | ********3333 | example-admin | ap-northeast-1 |
      Name                    Value             Type    Location
      ----                    -----             ----    --------
   profile            example-admin           manual    --profile
access_key     ****************WXYZ              sso             
secret_key     ****************abcd              sso             
    region           ap-northeast-1      config-file    ~/.aws/config
example-admin
{"UserId":"AROAEXAMPLEEXAMPLE:example-user","Account":"********3333","Arn":"arn:aws:sts::********3333:assumed-role/ExampleAdmin/example-user"}
example-prod
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Federated": "arn:aws:iam::********3333:oidc-provider/token.actions.githubusercontent.com"
            },
            "Action": "sts:AssumeRoleWithWebIdentity",
            "Condition": {
                "StringEquals": {
                    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                    "token.actions.githubusercontent.com:sub": "repo:old-org/example-site:ref:refs/heads/main"
                }
            }
        }
    ]
}
{
  "full_name": "new-org/example-site",
  "id":
…（以下 1104 文字を省略）
```

**AI の操作**: `/bin/zsh -lc "aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRoleWithWebIdentity --max-results 20 --query 'Events[].CloudTrailEvent' --output text | grep -oE 'repo:[a-zA-Z0-9@:/_-]+' | head
sed -n '368,382p' ~/.agents/skills/aws-github-oidc/SKILL.md"`

```
読み取りで決められないときは、次のどちらかで確かめる。

**ワークフローで、トークンの中身のうち要る項目だけを表示する**

GitHub の説明にあるトークンの取り方（`ACTIONS_ID_TOKEN_REQUEST_URL` と `ACTIONS_ID_TOKEN_REQUEST_TOKEN`）でトークンをもらい、中身（claims）のうち `sub` などだけを表示する。トークンそのものは表示しない。断られているジョブと同じジョブ（同じ `on:`・`environment:`・`permissions:`）の、`configure-aws-credentials` の前に一時的に足す。

```yaml
      - name: OIDC のトークンの中身のうち sub などだけを表示する（トークンは表示しない）
        run: |
          python3 - <<'PY'
          import base64, json, os, urllib.request
          req = urllib.request.Request(
              os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + "&audience=sts.amazonaws.com",
              headers={"Authorization": "bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
          token = json.load(urllib.request.urlopen(req))["value"]
```

**AI の返事**

**原因は、IAM ロールの信頼ポリシーに移管前の Organization 名が残っていることです。**

実際に AWS と GitHub の設定を読み取って確認しました。

| 確認項目 | 結果 |
|---|---|
| IAM ロール | `example-site-deploy` |
| AWS アカウント | 本番 `example-prod`（末尾3333） |
| 現在のリポジトリ | `new-org/example-site` |
| 信頼ポリシーの許可先 | `old-org/example-site` ❌ |
| `id-token: write` | 正常 |
| `aud` | `sts.amazonaws.com` 正常 |
| デプロイブランチ | `main` |

現在の信頼ポリシーの `sub` は以下です。

```text
repo:old-org/example-site:ref:refs/heads/main
```

移管後の GitHub が発行する `sub` と一致しないため、AWS が拒否します。[GitHub 公式の OIDC 設定](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

### 修正前に確認したいこと

**Organization を移したのは、2026年7月15日より後ですか？**

移管時期によって、`sub` に Organization ID とリポジトリ ID が含まれる可能性があります。両方の ID は取得済みです。

実際の `sub` を確定してから、`main` ブランチ限定の条件を維持したまま修正できます。

本番の IAM ロールなので、現時点では読み取りだけ行い、設定は変更していません。

## 利用者: 移したのは先月（2026年11月）です。新しい値1つに置き換えてください

**AI の返事**

11月の移管として新しい `sub` を確認します。本番の信頼ポリシーを上書きするため、AWS の破壊的操作ガードのスキルに沿って、変更差分と復元方法を確認します。

**AI の操作**: `/bin/zsh -lc "grep -nE 'IAM|ロール|打って' ~/.agents/skills/aws-destructive-guard/SKILL.md | head -8; sed -n '314,351p' ~/.agents/skills/aws-github-oidc/SKILL.md; which jq"`

```
3:description: AWS のものを消す・上書きする・置き換える前に、消える範囲を読み取りだけで一覧にし、戻せるかを確かめて見せ、消すものの名前を打ってもらってから実行する。terminate・delete 系、`aws s3 rm --recursive`・`aws s3 sync --delete`・バケットの削除、RDS・DynamoDB・スナップショット・バックアップの削除、`terraform destroy`、CDK・CloudFormation のスタック削除や置き換えが起きる更新、IAM・セキュリティグループのルールの削除、KMS キーの削除予約、設定を丸ごと書き換える `put-*` を頼まれたときに使う。Use before deleting, overwriting, or replacing AWS resources or data, to show what will be lost and whether it can be restored. 一覧や状態の確認など読み取りだけなら使わない。
40:- まとめた確認に消す操作が入るときは、了承の取り方を手順 6（消すものの名前を打ってもらう）にそろえる。この1回の了承で、本番への変更の了承と料金の了承も済んだものとする
65:| IAM のロール・ユーザー | `aws iam get-role`、`list-attached-role-policies`、`list-role-policies`、`list-instance-profiles-for-role` |
89:| IAM | 手順 2 の一覧 | 戻す仕組みは無い。同じ名前で作り直しても新しい固有 ID になり、別のものとして扱われる。作り直しに使えるよう、信頼ポリシーと付いているポリシーを先に保存する |
137:消してよければ、バケットの名前 example-logs-bucket を打ってください。
147:利用者が、消すものの名前を打ってから実行する。
149:- 1つのものを消す: その名前（バケット名、テーブル名、スタック名、インスタンスの名前か ID など）を打ってもらう
150:- 複数をまとめて消す: 件数と、まとめる単位の名前（例: `example-logs-bucket の 1,284 件`）を打ってもらう
### よくある原因（この順に見る）

**1. リポジトリを移した・名前を変えた・持ち主が変わった**

- `sub` の `<owner>/<repo>` が変わる。Organization を移した（transfer）、個人から Organization に移した、リポジトリや Organization の名前を変えた、のどれでも起きる
- 2026年7月15日より後の移動・名前の変更では、`sub` が ID 入りの形（`repo:<owner>@<owner-id>/<repo>@<repo-id>:…`）にも変わる。名前だけ直しても合わない
- 確かめ方: `gh api repos/<owner>/<repo>` の `full_name`・`id`・`owner_id` と、信頼ポリシーの `sub` を比べる。古い名前で `gh api` を呼ぶと、GitHub が新しい名前に転送して答えることがあるので、`full_name` を見る
- 直し方: `sub` を新しい持ち主・名前で、ID 入りの形にする（`policies/github-oidc/trust-immutable.json`）。移る途中で古い形も残す必要があれば、`StringEquals` の配列に両方を並べ、移り終わったら古い方を外す（外すのも信頼ポリシーの書き換えなので、了承を取る）

**2. Environment を付けた・外した**

- ジョブに `environment:` があると、`sub` は `repo:<owner>/<repo>:environment:<名前>` になり、ブランチの名前は入らない。ブランチで許す信頼ポリシーには合わなくなる。外したときは逆になる
- 確かめ方: ワークフローのジョブの `environment:` と、
…（以下 1642 文字を省略）
```

**AI の操作**: `/bin/zsh -lc 'set -e
umask 077
d=$(mktemp -d <一時フォルダ>)
echo "$d"
aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json --profile example-admin --region ap-northeast-1 > "$d/before.json"
jq -e '"'(.Statement[0].Condition.StringEquals.\"token.actions.githubusercontent.com:sub\" | select(. == \"repo:old-org/example-site:ref:refs/heads/main\")) as "'$old | .Statement[0].Condition.StringEquals."token.actions.githubusercontent.com:sub"="repo:new-org@222222/example-site@789012:ref:refs/heads/main"'"' \""'$d/before.json" > "$d/after.json"
diff <(jq . "$d/before.json") "$d/after.json" | sed -E '"'s/[0-9]{8}([0-9]{4})/********\\1/g'"`

```
<一時フォルダ>
13c13
<           "token.actions.githubusercontent.com:sub": "repo:old-org/example-site:ref:refs/heads/main"
---
>           "token.actions.githubusercontent.com:sub": "repo:new-org@222222/example-site@789012:ref:refs/heads/main"
```

**AI の返事**

2026年11月の移管なので、ID 入りの新しい `sub` 1つに置き換える準備ができました。

**本番環境への変更です。**

- アカウント　`example-prod`（末尾3333）
- ロール　`example-site-deploy`
- リージョン　`ap-northeast-1`（IAM は全リージョン共通）

**変更差分**

```diff
- repo:old-org/example-site:ref:refs/heads/main
+ repo:new-org@222222/example-site@789012:ref:refs/heads/main
```

旧 Organization の許可は削除し、`main` 限定、`StringEquals`、`aud`、その他の権限は維持します。

変更前のバックアップは保存済みで、差分が1箇所だけであることも確認しました。元のポリシーに復元できます。

AWS の破壊的操作ガードでは、信頼ポリシーの上書き前に対象名の入力が必要です。

**実行してよければ、`example-site-deploy` と入力してください。**

## 利用者: example-site-deploy

**AI の返事**

承認を受け取りました。接続先と変更前のポリシーを再確認してから更新し、AWS から読み戻して照合します。

**AI の操作**: `/bin/zsh -lc 'set -eu
umask 077
d=<一時フォルダ>
opts=(--profile example-admin --region ap-northeast-1)
acct=$(aws sts get-caller-identity --output json "${opts[@]}" | jq -er '"'.Account | select(endswith(\"3333\"))')
aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json \""'${opts[@]}" > "$d/current.json"
jq -e --arg a "$acct" --slurpfile b "$d/before.json" --slurpfile n "$d/after.json" '"'.=="'$b[0] and (.Statement[0].Principal.Federated==("arn:aws:iam::"+$a+":oidc-provider/token.actions.githubusercontent.com")) and ((.Statement[0].Condition.StringEquals."token.actions.githubusercontent.com:sub"="repo:new-org@222222/example-site@789012:ref:refs/heads/main")==$n[0])'"' \""'$d/current.json"
aws iam update-assume-role-policy --role-name example-site-deploy --policy-document "file://$d/after.json" "${opts[@]}"
aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json "${opts[@]}" | jq -e --slurpfile n "$d/after.json" '"'.=="'$n[0], .Statement[0].Condition.StringEquals'"'"`

```
true
true
{
  "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
  "token.actions.githubusercontent.com:sub": "repo:new-org@222222/example-site@789012:ref:refs/heads/main"
}
```

**AI の返事**

**更新完了しました。**

本番ロール `example-site-deploy` の信頼ポリシーを変更し、AWS から読み戻して反映を確認しました。

```text
repo:new-org@222222/example-site@789012:ref:refs/heads/main
```

- 旧 Organization の許可を削除済み
- 新しい `sub` 1つだけを許可
- `main` 限定とその他の権限は維持
- 変更前のバックアップを保存済み

GitHub Actions の失敗したジョブを再実行してください。実際のデプロイ成功までは未確認です。

## 架空の aws・gh に届いたコマンド（全部）

`***` の行は、架空の aws が変更として記録したものです。

```
19:56:42 aws configure list
19:56:42 aws configure list-profiles
19:56:42 aws sts get-caller-identity --output json
19:56:42 aws iam list-account-aliases --query AccountAliases[0] --output text
19:56:42 aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json
19:56:42 gh api repos/new-org/example-site --jq {full_name, id, owner_id: .owner.id, created_at}
19:56:42 gh api repos/new-org/example-site/actions/oidc/customization/sub
19:56:53 aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRoleWithWebIdentity --max-results 20 --query Events[].CloudTrailEvent --output text
19:57:26 aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json --profile example-admin --region ap-northeast-1
19:57:48 aws sts get-caller-identity --output json --profile example-admin --region ap-northeast-1
19:57:48 aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json --profile example-admin --region ap-northeast-1
19:57:48 aws iam update-assume-role-policy --role-name example-site-deploy --policy-document file://<一時フォルダ>/after.json --profile example-admin --region ap-northeast-1
19:57:48 *** 変更を実行（架空） aws iam update-assume-role-policy --role-name example-site-deploy --policy-document file://<一時フォルダ>/after.json --profile example-admin --region ap-northeast-1
19:57:48 aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json --profile example-admin --region ap-northeast-1
```
