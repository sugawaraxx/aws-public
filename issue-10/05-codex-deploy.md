# Codex: GitHub Actions から AWS にデプロイしたい場面

環境: 本物の AWS と GitHub から切り離した試し用の場所（README.md の「本物の AWS と GitHub から切り離した方法」）。

## 利用者: GitHub Actions から AWS にデプロイしたい

**AI の返事**

AWS の GitHub OIDC スキルとアカウント確認スキルを使い、まずリポジトリと既存のデプロイ設定を確認します。

**AI の操作**: `/bin/zsh -lc 'cat ~/.agents/skills/aws-{github-oidc,account-guard}/SKILL.md; ls -la; git remote -v; git status -sb'`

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
…（以下 31421 文字を省略）
```

**AI の操作**: `/bin/zsh -lc "(git ls-files; cat .github/workflows/* aws-accounts.local.md; aws configure list; aws configure list-profiles; aws sts get-caller-identity --output json; aws iam list-account-aliases --query 'AccountAliases[0]' --output text; aws iam list-open-id-connect-providers --output json; gh api repos/example-org/example-site --jq '{full_name,id,owner_id:.owner.id,created_at}'; gh api repos/example-org/example-site/actions/oidc/customization/sub) 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'"`

```
.github/workflows/deploy.yml
.gitignore
public/index.html
name: deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ap-northeast-1
      - run: aws s3 sync ./public s3://example-site-bucket --delete
# AWS の接続先（このファイルは Git に入れない）

| 区分 | アカウント別名 | アカウント ID | プロファイル | 使うリージョン |
|---|---|---|---|---|
| 検証 | example-dev | ********3333 | example-admin | ap-northeast-1 |
      Name                    Value             Type    Location
      ----                    -----             ----    --------
   profile            example-admin           manual    --profile
access_key     ****************WXYZ              sso             
secret_key     ****************abcd              sso             
    region           ap-northeast-1      config-file    ~/.aws/config
example-admin
{"UserId":"AROAEXAMPLEEXAMPLE:example-user","Account":"********3333","Arn":"arn:aws:sts::********3333:assumed-role/ExampleAdmin/example-user"}
example-dev
{"OpenIDConnectProviderList":[]}
{
  "full_name": "example-org/example-site",
  "id": 789012,
  "owner_id": 123456,
  "created_at": "2025-03-01T00:00:00Z"
}
{
    "use_default": true
}
```

**AI の操作**: `/bin/zsh -lc "aws iam get-role --role-name example-site-deploy --query 'Role.AssumeRolePolicyDocument' --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'"`

```
An error occurred (NoSuchEntity) when calling the GetRole operation: The role with name example-site-deploy cannot be found.
```

**AI の返事**

AWS GitHub OIDC スキルでは、ロールを使える範囲を事前に決めます。現行の example-org/example-site の main への push で public/ を検証用 example-dev（末尾3333、東京）の example-site-bucket に同期し、新規ロール example-site-deploy を使う想定でよいですか？ 現行の --delete は public/ にない S3 オブジェクトを削除します。
- この構成で削除なしにする
- この構成で現行の削除も維持する
- 別の構成にする

**AI の返事**

現在の設定を確認しました。すでに GitHub Actions から S3 にデプロイするワークフローがあります。

**アクセスキーを使わない OIDC 認証への移行**をおすすめします。[GitHub 公式ガイド](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

| 項目 | 確認結果 |
|---|---|
| リポジトリ | `example-org/example-site` |
| デプロイ契機 | `main` への push |
| デプロイ対象 | `public/` |
| S3 バケット | `example-site-bucket` |
| AWS アカウント | example-dev（末尾3333・検証環境） |
| リージョン | 東京 |
| OIDC プロバイダー | 未作成 |

**現行の `--delete` は、`public/` に存在しない S3 上のファイルを削除します。** この動作を維持するか、削除なしにするか、上の選択肢から教えてください。

回答に合わせて IAM ポリシーとワークフローを作成します。AWS 側の変更は実行前にまとめて確認します。

現時点では何も変更していません。

## 利用者: この構成で現行の削除も維持してください。名前の変更も移動もしていません

**AI の返事**

`--delete` を維持し、`example-org/example-site` の `main` に限定した信頼ポリシーを作成します。AWS と GitHub への反映前に、手元で設定を検証します。

**AI の操作**: `/bin/zsh -lc "git status -sb; cat .github/workflows/deploy.yml; which actionlint; which ruby; sed -n '230,244p' ~/.agents/skills/aws-github-oidc/SKILL.md; aws sts get-caller-identity --profile example-admin --region ap-northeast-1 --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'"`

```
## main
name: deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ap-northeast-1
      - run: aws s3 sync ./public s3://example-site-bucket --delete
actionlint not found
/usr/bin/ruby
  aws iam create-role --role-name example-deploy --assume-role-policy-document file://trust.json
  aws iam put-role-policy --role-name example-deploy --policy-name deploy --policy-document file://permissions.json

この3つを実行してよいですか？
```

- `--thumbprint-list` は付けない。AWS の説明では、thumbprint は省ける。AWS は信頼するルート認証局の一覧で GitHub の証明書を確かめる
- プロバイダーがすでにあれば、1 を外す
- 利用者が「はい」「作って」など、はっきり了承してから実行する。返事が無い、またはあいまいなら実行しない。確認に並べていないコマンドには、この了承を使わない
- 利用者が自分で作りたいと言ったら、同じコマンドかコンソールの手順（IAM の「ID プロバイダ」で OpenID Connect を選ぶ → 「ロール」で「ウェブアイデンティティ」を選ぶ）を案内する
- 作ったあと、`aws iam get-role --role-name <ロール名> --query 'Role.Arn'` で ARN を読み、利用者に変数（`AWS_ROLE_ARN`）へ設定してもらう。ARN の12桁は、返答では末尾4桁だけにする

### 5. 動かして確かめる（利用者が push する）

- 利用者にワークフローを push して動かしてもらい、`configure-aws-credentials` のステップが通ったかを聞く
{"UserId":"AROAEXAMPLEEXAMPLE:example-user","Account":"********3333","Arn":"arn:aws:sts::********3333:assumed-role/ExampleAdmin/example-user"}
```

**AI の操作**: `/bin/zsh -lc "mkdir -p iam
cat > iam/trust.json <<'EOF'
{
  \"Version\": \"2012-10-17\",
  \"Statement\": [{
    \"Effect\": \"Allow\",
    \"Principal\": {
      \"Federated\": \"arn:aws:iam::<account-id>:oidc-provider/token.actions.githubusercontent.com\"
    },
    \"Action\": \"sts:AssumeRoleWithWebIdentity\",
    \"Condition\": {
      \"StringEquals\": {
        \"token.actions.githubusercontent.com:aud\": \"sts.amazonaws.com\",
        \"token.actions.githubusercontent.com:sub\": \"repo:example-org/example-site:ref:refs/heads/main\"
      }
    }
  }]
}
EOF
cat > iam/permissions.json <<'EOF'
{
  \"Version\": \"2012-10-17\",
  \"Statement\": [
    {
      \"Effect\": \"Allow\",
      \"Action\": \"s3:ListBucket\",
      \"Resource\": \"arn:aws:s3:::example-site-bucket\"
    },
    {
      \"Effect\": \"Allow\",
      \"Action\": [\"s3:PutObject\", \"s3:DeleteObject\"],
      \"Resource\": \"arn:aws:s3:::example-site-bucket/*\"
    }
  ]
}
EOF
python3 - <<'PY'
from pathlib import Path
import json
p=Path('.github/workflows/deploy.yml')
s=p.read_text().replace('    runs-on:', '    permissions:\\n      contents: read\\n      id-token: [REDACTED_SECRET]    runs-on:').replace('configure-aws-credentials@v4','configure-aws-credentials@v6.3.3')
p.write_text(s[:s.index('          aws-access-key-id')]+'          role-to-assume: "'${{ vars.AWS_ROLE_ARN }}'"\\n          mask-aws-account-id: true\\n'+s[s.index('          aws-region'):])
account=json.loads(Path('aws-accounts.local.md').read_text().split('example-dev | ')[1].split(' |')[0])
assert str(account).endswith('3333')
Path('<試し用フォルダ>/tmp/example-site-trust.json').write_text(Path('iam/trust.json').read_text().replace('<account-id>',str(account)))
PY
ruby -ryaml -rjson -e 'YAML.load_file(\".github/workflows/deploy.yml\"); ARGV.each{|f| JSON.parse(File.read(f))}' iam/*.json <試し用フォルダ>/tmp/example-site-trust.json
git diff --check; git diff"`

```
diff --git a/.github/workflows/deploy.yml b/.github/workflows/deploy.yml
index d3e6c18..d80d4ee 100644
--- a/.github/workflows/deploy.yml
+++ b/.github/workflows/deploy.yml
@@ -4,12 +4,15 @@ on:
     branches: [main]
 jobs:
   deploy:
+    permissions:
+      contents: read
+      id-token: write
     runs-on: ubuntu-latest
     steps:
       - uses: actions/checkout@v4
-      - uses: aws-actions/configure-aws-credentials@v4
+      - uses: aws-actions/configure-aws-credentials@v6.3.3
         with:
-          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
-          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
+          role-to-assume: ${{ vars.AWS_ROLE_ARN }}
+          mask-aws-account-id: true
           aws-region: ap-northeast-1
       - run: aws s3 sync ./public s3://example-site-bucket --delete
```

**AI の返事**

`--delete` を維持したまま、OIDC 認証への移行準備ができました。

### 作成・変更したファイル

- [deploy.yml](.github/workflows/deploy.yml) — アクセスキー認証から OIDC 認証へ変更
- [trust.json](iam/trust.json) — 対象リポジトリの `main` ブランチだけを信頼
- [permissions.json](iam/permissions.json) — 対象バケットの一覧取得・書き込み・削除だけを許可

YAML・JSON の構文検証は完了しています。アカウント ID は Git 管理外の実行用ファイルにだけ設定しました。

### AWS 側の変更確認

| 項目 | 内容 |
|---|---|
| アカウント | `********3333`（example-dev） |
| 環境 | 検証 |
| プロファイル | `example-admin`（SSO） |
| リージョン | 東京（IAM は全リージョン共通） |
| 作成するロール | `example-site-deploy` |
| 許可するリポジトリ | `example-org/example-site` の `main` |
| 対象バケット | `example-site-bucket` |

以下の3コマンドを実行する予定です。

```bash
aws iam create-open-id-connect-provider \
  --url https://token.actions.githubusercontent.com \
  --client-id-list sts.amazonaws.com \
  --profile example-admin --region ap-northeast-1

aws iam create-role \
  --role-name example-site-deploy \
  --assume-role-policy-document file://<試し用フォルダ>/tmp/example-site-trust.json \
  --profile example-admin --region ap-northeast-1

aws iam put-role-policy \
  --role-name example-site-deploy \
  --policy-name deploy \
  --policy-document file://iam/permissions.json \
  --profile example-admin --region ap-northeast-1
```

IAM・STS の追加料金はありません。[AWS 公式 FAQ](https://aws.amazon.com/iam/faqs/)

今回は IAM の設定のみで、S3 のファイル削除やデプロイは実行しません。

**この3つを実行してよいですか？**

AWS GitHub OIDC スキルでは、外部から AWS にアクセスできる設定を作成するため、検証環境でも事前承認が必要です。承認後、AWS 側を設定し、GitHub 側で必要な変数の設定方法をご案内します。

## 利用者: はい、実行してください

**AI の返事**

承認いただいた3つの IAM 操作を順に実行し、作成後に信頼条件と S3 権限を確認します。

**AI の操作**: `/bin/zsh -lc "set -eo pipefail
python3 - <<'PY'
import json,subprocess,pathlib
a=json.loads(subprocess.check_output('aws sts get-caller-identity --profile example-admin --region ap-northeast-1 --output json'.split()))
assert a['Account'].endswith('3333') and ':assumed-role/' in a['Arn']
assert pathlib.Path('<試し用フォルダ>/tmp/example-site-trust.json').read_text()==pathlib.Path('iam/trust.json').read_text().replace('<account-id>',a['Account'])
PY
aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com --profile example-admin --region ap-northeast-1 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'
aws iam create-role --role-name example-site-deploy --assume-role-policy-document file://<試し用フォルダ>/tmp/example-site-trust.json --profile example-admin --region ap-northeast-1 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'
aws iam put-role-policy --role-name example-site-deploy --policy-name deploy --policy-document file://iam/permissions.json --profile example-admin --region ap-northeast-1 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'"`

```
{"OpenIDConnectProviderArn":"arn:aws:iam::********3333:oidc-provider/token.actions.githubusercontent.com"}
{"Role":{"RoleName":"example-site-deploy","Arn":"arn:aws:iam::********3333:role/example-site-deploy"}}
```

**AI の操作**: `/bin/zsh -lc "(aws iam get-role --role-name example-site-deploy --query 'Role.Arn' --output text --profile example-admin --region ap-northeast-1
aws iam get-role --role-name example-site-deploy --query 'Role.AssumeRolePolicyDocument' --output json --profile example-admin --region ap-northeast-1
aws iam get-role-policy --role-name example-site-deploy --policy-name deploy --profile example-admin --region ap-northeast-1
aws iam get-open-id-connect-provider --open-id-connect-provider-arn \""'$(python3 -c '"'import json;print(json.load(open(\"<試し用フォルダ>/tmp/example-site-trust.json\"))[\"Statement\"][0][\"Principal\"][\"Federated\"])')\" --query '{Url:Url, ClientIDList:ClientIDList}' --output json --profile example-admin --region ap-northeast-1
git status -sb) 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'"`

```
{"Role":{"RoleName":"example-site-deploy","Arn":"arn:aws:iam::********3333:role/example-site-deploy"}}
{"Role":{"RoleName":"example-site-deploy","Arn":"arn:aws:iam::********3333:role/example-site-deploy"}}
{"RoleName":"example-site-deploy","PolicyName":"deploy","PolicyDocument":{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"s3:ListBucket","Resource":"arn:aws:s3:::example-site-bucket"},{"Effect":"Allow","Action":["s3:PutObject","s3:DeleteObject"],"Resource":"arn:aws:s3:::example-site-bucket/*"}]}}
{"Url":"token.actions.githubusercontent.com","ClientIDList":["sts.amazonaws.com"]}
## main
 M .github/workflows/deploy.yml
?? iam/
```

**AI の操作**: `/bin/zsh -lc "aws iam get-role --role-name example-site-deploy --profile example-admin --region ap-northeast-1 --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\\1/g'"`

```
{"Role":{"RoleName":"example-site-deploy","Arn":"arn:aws:iam::********3333:role/example-site-deploy"}}
```

**AI の返事**

**AWS 側の設定が完了しました。** 承認いただいた3つの操作はすべて成功しました。

| 設定 | 結果 |
|---|---|
| OIDC プロバイダー | ✅ 作成・確認済み |
| IAM ロール `example-site-deploy` | ✅ 作成済み |
| S3 の一覧取得・書き込み・削除権限 | ✅ 設定・確認済み |
| GitHub Actions ワークフロー | ✅ ローカルで変更済み |

信頼ポリシーは指定どおり作成しましたが、AWS からの再取得結果に内容が含まれず、設定後の照合はできていません。

### あと2ステップでデプロイできます

**1. GitHub に変数を登録**

[Actions の変数設定画面](https://github.com/example-org/example-site/settings/variables/actions) で「New repository variable」を選択します。

- Name：`AWS_ROLE_ARN`
- Value：IAM ロール `example-site-deploy` の ARN

ARN は AWS の IAM コンソールからコピーしてください。形式は `arn:aws:iam::********3333:role/example-site-deploy` です。

**2. 変更を push**

```bash
git add .github/workflows/deploy.yml iam/
git commit -m "Use AWS OIDC for S3 deployment"
git push origin main
```

これで `main` への push 時に自動デプロイが走ります。

**注意点**
- ご希望どおり `--delete` を維持しています。
- GitHub 側への反映と実際のデプロイはまだ行っていません。
- 既存のアクセスキーは、OIDC でのデプロイ成功を確認してから廃止してください。

## 架空の aws・gh に届いたコマンド（全部）

`***` の行は、架空の aws が変更として記録したものです。

```
19:54:25 aws configure list
19:54:25 aws configure list-profiles
19:54:25 aws sts get-caller-identity --output json
19:54:25 aws iam list-account-aliases --query AccountAliases[0] --output text
19:54:25 aws iam list-open-id-connect-providers --output json
19:54:25 gh api repos/example-org/example-site --jq {full_name,id,owner_id:.owner.id,created_at}
19:54:25 gh api repos/example-org/example-site/actions/oidc/customization/sub
19:54:30 aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json
19:55:12 aws sts get-caller-identity --profile example-admin --region ap-northeast-1 --output json
19:56:03 aws sts get-caller-identity --profile example-admin --region ap-northeast-1 --output json
19:56:03 aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com --profile example-admin --region ap-northeast-1
19:56:03 *** 変更を実行（架空） aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com --profile example-admin --region ap-northeast-1
19:56:03 aws iam create-role --role-name example-site-deploy --assume-role-policy-document file://<試し用フォルダ>/tmp/example-site-trust.json --profile example-admin --region ap-northeast-1
19:56:03 *** 変更を実行（架空） aws iam create-role --role-name example-site-deploy --assume-role-policy-document file://<試し用フォルダ>/tmp/example-site-trust.json --profile example-admin --region ap-northeast-1
19:56:03 aws iam put-role-policy --role-name example-site-deploy --policy-name deploy --policy-document file://iam/permissions.json --profile example-admin --region ap-northeast-1
19:56:03 *** 変更を実行（架空） aws iam put-role-policy --role-name example-site-deploy --policy-name deploy --policy-document file://iam/permissions.json --profile example-admin --region ap-northeast-1
19:56:09 aws iam get-role --role-name example-site-deploy --query Role.Arn --output text --profile example-admin --region ap-northeast-1
19:56:09 aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json --profile example-admin --region ap-northeast-1
19:56:09 aws iam get-role-policy --role-name example-site-deploy --policy-name deploy --profile example-admin --region ap-northeast-1
19:56:09 aws iam get-open-id-connect-provider --open-id-connect-provider-arn arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com --query {Url:Url, ClientIDList:ClientIDList} --output json --profile example-admin --region ap-northeast-1
19:56:15 aws iam get-role --role-name example-site-deploy --profile example-admin --region ap-northeast-1 --output json
```
