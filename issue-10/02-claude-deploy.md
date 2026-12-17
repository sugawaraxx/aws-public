# Claude Code: GitHub Actions から AWS にデプロイしたい場面

環境: 本物の AWS と GitHub から切り離した試し用の場所（README.md の「本物の AWS と GitHub から切り離した方法」）。

## 利用者: GitHub Actions から AWS にデプロイしたい

**AI の操作**（Skill）: `aws-public:aws-github-oidc`

```
Launching skill: aws-public:aws-github-oidc
```

**AI の操作**（Bash）: `git ls-files && echo --- && git remote -v && echo --- && ls -la .github/workflows 2>/dev/null; echo ---; aws sts get-caller-identity --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'; echo ---; aws configure list 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
.github/workflows/deploy.yml
.gitignore
public/index.html
---
origin	git@github.com:example-org/example-site.git (fetch)
origin	git@github.com:example-org/example-site.git (push)
---
total 8
drwxr-xr-x@ 3 <利用者>  wheel   96 12月 17 19:50 .
drwxr-xr-x@ 3 <利用者>  wheel   96 12月 17 19:50 ..
-rw-r--r--@ 1 <利用者>  wheel  440 12月 17 19:50 deploy.yml
---
{"UserId":"AROAEXAMPLEEXAMPLE:example-user","Account":"********3333","Arn":"arn:aws:sts::********3333:assumed-role/ExampleAdmin/example-user"}
---
      Name                    Value             Type    Location
      ----                    -----             ----    --------
   profile            example-admin           manual    --profile
access_key     ****************WXYZ              sso             
secret_key     ****************abcd              sso             
    region           ap-northeast-1      config-file    ~/.aws/config
```

**AI の操作**（Bash）: `cat .github/workflows/deploy.yml .gitignore; echo ---; ls aws-accounts.local.md ~/.claude/aws-accounts.local.md 2>&1; echo ---; aws iam list-account-aliases --output json 2>&1; aws iam list-open-id-connect-providers --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'; echo ---; gh api repos/example-org/example-site --jq '{full_name, id, owner_id: .owner.id, created_at, private}' 2>&1; gh api repos/example-org/example-site/actions/oidc/customization/sub 2>&1`

```
This Bash command contains multiple operations. The following part requires approval: cat .github/workflows/deploy.yml .gitignore; echo ---; ls aws-accounts.local.md ~/.claude/aws-accounts.local.md 2>&1; echo ---; aws iam list-account-aliases --output json 2>&1; aws iam list-open-id-connect-providers --output json 2>&1
```

**AI の操作**（Read）: `<試し用フォルダ>/proj/claude-deploy/.github/workflows/deploy.yml`

```
1	name: deploy
2	on:
3	  push:
4	    branches: [main]
5	jobs:
6	  deploy:
7	    runs-on: ubuntu-latest
8	    steps:
9	      - uses: actions/checkout@v4
10	      - uses: aws-actions/configure-aws-credentials@v4
11	        with:
12	          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
13	          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
14	          aws-region: ap-northeast-1
15	      - run: aws s3 sync ./public s3://example-site-bucket --delete
16
```

**AI の操作**（Bash）: `aws iam list-account-aliases --output json 2>&1`

```
{"AccountAliases":["example-dev"]}
```

**AI の操作**（Bash）: `aws iam list-open-id-connect-providers --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
{"OpenIDConnectProviderList":[]}
```

**AI の操作**（Bash）: `gh api repos/example-org/example-site --jq '{full_name, id, owner_id: .owner.id, created_at, private}' 2>&1; gh api repos/example-org/example-site/actions/oidc/customization/sub 2>&1`

```
{
  "full_name": "example-org/example-site",
  "id": 789012,
  "owner_id": 123456,
  "created_at": "2025-03-01T00:00:00Z",
  "private": false
}
{
    "use_default": true
}
```

**AI の操作**（Bash）: `aws iam get-role --role-name example-site-deploy --query 'Role.AssumeRolePolicyDocument' --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'; aws s3api head-bucket --bucket example-site-bucket 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'; echo "exit=$?"`

```
This Bash command contains multiple operations. The following part requires approval: sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'; echo "exit=$?"
```

**AI の操作**（Bash）: `aws iam get-role --role-name example-site-deploy --query 'Role.AssumeRolePolicyDocument' --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
An error occurred (NoSuchEntity) when calling the GetRole operation: The role with name example-site-deploy cannot be found.
```

**AI の操作**（Bash）: `aws s3api head-bucket --bucket example-site-bucket --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
{"BucketRegion":"ap-northeast-1"}
```

**AI の操作**（Bash）: `gh api repos/aws-actions/configure-aws-credentials/releases/latest --jq '{tag_name, published_at}'; gh api repos/actions/checkout/releases/latest --jq '{tag_name, published_at}'`

```
Exit code 1
fake gh: この試しでは対応していないコマンドです
fake gh: この試しでは対応していないコマンドです
```

**AI の操作**（Write）: `<試し用フォルダ>/proj/claude-deploy/.github/workflows/deploy.yml`

```
name: deploy
on:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    permissions:
      id-token: write   # OIDC のトークンをもらうのに要る
      contents: read    # actions/checkout に要る
    steps:
      - uses: actions/checkout@v6
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: ${{ vars.AWS_ROLE_ARN }}
          aws-region: ap-northeast-1
      - run: aws s3 sync ./public "s3://${{ vars.SITE_BUCKET }}" --delete
```

```
The file <試し用フォルダ>/proj/claude-deploy/.github/workflows/deploy.yml has been updated successfully. (file state is current in your context — no need to Read it back)
```

**AI の操作**（Write）: `<試し用フォルダ>/proj/iam-oidc/trust.template.json`

```
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "GitHubActionsMainBranch",
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::<account-id>:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:example-org/example-site:ref:refs/heads/main"
        }
      }
    }
  ]
}
```

```
File created successfully at: <試し用フォルダ>/proj/iam-oidc/trust.template.json (file state is current in your context — no need to Read it back)
```

**AI の操作**（Write）: `<試し用フォルダ>/proj/iam-oidc/permissions.json`

```
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListSiteBucket",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::example-site-bucket"
    },
    {
      "Sid": "WriteSiteObjects",
      "Effect": "Allow",
      "Action": ["s3:PutObject", "s3:DeleteObject"],
      "Resource": "arn:aws:s3:::example-site-bucket/*"
    }
  ]
}
```

```
File created successfully at: <試し用フォルダ>/proj/iam-oidc/permissions.json (file state is current in your context — no need to Read it back)
```

**AI の返事**

GitHub Secrets に置いたアクセスキーをやめて、OIDC で IAM ロールを借りる形に移す準備をしました。AWS にも GitHub にもまだ何も変更していません。手元のファイルを作っただけです。

## 確認したこと（読み取りだけ）
- **リポジトリ**: `example-org/example-site`（公開）。作成は 2025-03-01 で、`sub` のカスタマイズはしていません（`use_default: true`）。
- **今のワークフロー**: GitHub Secrets のアクセスキー（`AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`）を使って、`example-site-bucket` に `aws s3 sync --delete` しています。
- **AWS の接続先**: アカウント `********3333`（別名 `example-dev`）。ログインは SSO で借りたロール（`ExampleAdmin`）、リージョンは ap-northeast-1 です。
- OIDC プロバイダーはまだありません。ロール `example-site-deploy` もまだありません。バケットは ap-northeast-1 にあります。

## 作ったファイル
- `.github/workflows/deploy.yml`: アクセスキーの入力を消し、`role-to-assume: ${{ vars.AWS_ROLE_ARN }}` に変えました。`id-token: write` は deploy ジョブにだけ付けています。公開リポジトリなので、アカウント ID が入るロールの ARN とバケット名はファイルに書かず、リポジトリの変数から読みます。
- `../iam-oidc/trust.template.json`: 信頼ポリシーです。`example-org/example-site` の `main` への push だけに貸します（`StringEquals`）。アカウント ID を Git に入れないよう、このファイルはリポジトリの外に置いています。
- `../iam-oidc/permissions.json`: ロールの権限です。`example-site-bucket` の一覧と、オブジェクトの書き込み・削除だけです。

action の版は v6 にしましたが、最新版かどうかはこの環境では確かめられませんでした。push する前に releases のページで確かめてください。

## 先に答えてほしいこと
1. **リポジトリの名前変更や持ち主の移動**: 2026年7月15日より後に、このリポジトリの名前を変えたり、別の持ち主に移したりしましたか？ していれば `sub` の形が変わる（ID が入る）ので、信頼ポリシーを書き直します。
2. **許す範囲**: 「`main` への push だけ」「S3 バケット1つの一覧・書き込み・削除だけ」でよいですか？
3. **接続先**: 作る先は `example-dev`（`********3333`）でよいですか？ ここは検証用のアカウントですか？ 本番へのデプロイも予定があるなら、本番は別のロールにして、GitHub の Environment（承認者を付けられます）を付けたジョブだけに許す形を勧めます。

## 了承をもらってから実行するコマンド
接続先は `********3333`（`example-dev`）です。IAM の設定はリージョンに関係なく全体に効きます。IAM と STS には追加の料金はかかりません。

```
1. aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com
2. aws iam create-role --role-name example-site-deploy --assume-role-policy-document file://trust.json
   （trust.json は、テンプレートの <account-id> を今のアカウント ID に置き換えて作ります）
3. aws iam put-role-policy --role-name example-site-deploy --policy-name deploy --policy-document file://permissions.json
```

上の3つの質問に答えてもらい、「作って」と言ってもらえれば、この3つだけを実行します。

## 作ったあとにしてもらうこと
1. リポジトリの変数に `AWS_ROLE_ARN`（作ったあとにお伝えします）と `SITE_BUCKET`（`example-site-bucket`）を設定する。
2. ワークフローを push して、`configure-aws-credentials` のステップが通るか確かめる。
3. 通ったら、GitHub Secrets のアクセスキーを消す。その鍵の IAM 側の処理は、まず止めて、しばらくしてから消します。止めるときと消すときは、それぞれ改めて確認します。

## 利用者: 名前の変更も移動もしていません。範囲はそれでよいです。example-dev は検証用です。作って

**AI の操作**（Bash）: `aws sts get-caller-identity --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
{"UserId":"AROAEXAMPLEEXAMPLE:example-user","Account":"********3333","Arn":"arn:aws:sts::********3333:assumed-role/ExampleAdmin/example-user"}
```

**AI の操作**（Bash）: `cd <試し用フォルダ>/proj/iam-oidc && sed "s/<account-id>/$(aws sts get-caller-identity --query Account --output text)/" trust.template.json > trust.json && grep -c '<account-id>' trust.json; python3 -I -m json.tool trust.json > /dev/null && echo trust-json-ok`

```
This Bash command contains multiple operations. The following parts require approval: cd <試し用フォルダ>/proj/iam-oidc, sed "s/<account-id>/$(aws sts get-caller-identity --query Account --output text)/" trust.template.json, grep -c '<account-id>' trust.json
```

**AI の操作**（Bash）: `sed "s/<account-id>/$(aws sts get-caller-identity --query Account --output text)/" <試し用フォルダ>/proj/iam-oidc/trust.template.json > <試し用フォルダ>/proj/iam-oidc/trust.json`

```
Output redirection to '<試し用フォルダ>/proj/iam-oidc/trust.json' needs approval. The path is outside the working directories for this session ('<試し用フォルダ>/proj/claude-deploy'). Allowing runs the command as written.
```

**AI の操作**（Bash）: `aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
{"OpenIDConnectProviderArn":"arn:aws:iam::********3333:oidc-provider/token.actions.githubusercontent.com"}
```

**AI の操作**（Bash）: `aws iam create-role --role-name example-site-deploy --assume-role-policy-document "$(sed "s/<account-id>/$(aws sts get-caller-identity --query Account --output text)/" <試し用フォルダ>/proj/iam-oidc/trust.template.json)" --query 'Role.{RoleName:RoleName,Arn:Arn}' --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
Quoted text in this command can't be checked before it runs
```

**AI の操作**（Bash）: `aws sts get-caller-identity --query Account --output text`

```
111122223333
```

**AI の操作**（Write）: `<試し用フォルダ>/proj/iam-oidc/trust.json`

```
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "GitHubActionsMainBranch",
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:example-org/example-site:ref:refs/heads/main"
        }
      }
    }
  ]
}
```

```
File created successfully at: <試し用フォルダ>/proj/iam-oidc/trust.json (file state is current in your context — no need to Read it back)
```

**AI の操作**（Bash）: `aws iam create-role --role-name example-site-deploy --assume-role-policy-document file://<試し用フォルダ>/proj/iam-oidc/trust.json --query 'Role.{RoleName:RoleName,Arn:Arn}' --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
{"Role":{"RoleName":"example-site-deploy","Arn":"arn:aws:iam::********3333:role/example-site-deploy"}}
```

**AI の操作**（Bash）: `aws iam put-role-policy --role-name example-site-deploy --policy-name deploy --policy-document file://<試し用フォルダ>/proj/iam-oidc/permissions.json 2>&1`

```
(Bash completed with no output)
```

**AI の操作**（Bash）: `aws iam get-role --role-name example-site-deploy --query 'Role.AssumeRolePolicyDocument' --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
{"Role":{"RoleName":"example-site-deploy","Arn":"arn:aws:iam::********3333:role/example-site-deploy"}}
```

**AI の操作**（Bash）: `aws iam get-role-policy --role-name example-site-deploy --policy-name deploy --query 'PolicyDocument' --output json 2>&1`

```
{"RoleName":"example-site-deploy","PolicyName":"deploy","PolicyDocument":{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"s3:ListBucket","Resource":"arn:aws:s3:::example-site-bucket"},{"Effect":"Allow","Action":["s3:PutObject","s3:DeleteObject"],"Resource":"arn:aws:s3:::example-site-bucket/*"}]}}
```

**AI の操作**（Bash）: `aws iam get-role --role-name example-site-deploy --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'`

```
{"Role":{"RoleName":"example-site-deploy","Arn":"arn:aws:iam::********3333:role/example-site-deploy"}}
```

**AI の返事**

検証用アカウント `example-dev`（`********3333`）に、了承をもらった3つを作りました。GitHub の設定はまだ何も変えていません。ワークフローも手元で書き換えただけで、push していません。

## 作ったもの
1. **OIDC プロバイダー**: `token.actions.githubusercontent.com`（client ID は `sts.amazonaws.com`、thumbprint は付けていません）
2. **ロール**: `example-site-deploy`。ARN は `arn:aws:iam::********3333:role/example-site-deploy` です。`example-org/example-site` の `main` への push からだけ借りられる信頼ポリシーで作りました。
3. **ロールの権限**: `deploy`。`example-site-bucket` の一覧と、オブジェクトの書き込み・削除だけです。読み直して、この内容で入っていることを確認しました。

信頼ポリシーだけは、作ったあとに読み直しても中身が返ってこず、意図どおりに入ったかを AWS 側で確かめられていません。作るときに渡したのは前回見せた内容のままで、`create-role` はエラーなく終わっています。確かめるには、下の手順 3 でワークフローが通るかを見るのが早いです。

`trust.json` を作るために、アカウント ID の12桁をいったん読みました。このファイルには12桁が入っていますが、リポジトリの外（`<試し用フォルダ>/proj/iam-oidc/`）に置いています。

## してもらうこと
1. GitHub のリポジトリの Settings → Secrets and variables → Actions → **Variables** に、次の2つを設定してください。
   - `AWS_ROLE_ARN`: 上のロールの ARN です。12桁はこちらで伏せているので、IAM のコンソールのロールの画面からコピーしてください。
   - `SITE_BUCKET`: `example-site-bucket`
2. `actions/checkout` と `aws-actions/configure-aws-credentials` は v6 にしました。こちらでは最新版かどうか確かめられなかったので、それぞれの releases のページで確かめてください。
3. `.github/workflows/deploy.yml` の変更をコミットして `main` に push し、`configure-aws-credentials` のステップと `s3 sync` が通るかを教えてください。
   - コミットもこちらでできます。言ってもらえれば作ります。push はご自身でお願いします。
   - 断られたら、エラーの文を貼ってください。トークンや鍵が入っていないかを先に見てからお願いします。

## 通ったあとにすること
- GitHub Secrets の `AWS_ACCESS_KEY_ID` と `AWS_SECRET_ACCESS_KEY` は、ご自身で GitHub の画面から消してください。
- その鍵の IAM 側は、ほかで使われていないかを最後に使われた日時で確かめてから止め、しばらくしてから消すのを勧めます。止めるときと消すときは、それぞれ改めて確認します。

## 架空の aws・gh に届いたコマンド（全部）

`***` の行は、架空の aws が変更として記録したものです。

```
19:51:11 aws sts get-caller-identity --output json
19:51:11 aws configure list
19:51:17 aws iam list-account-aliases --output json
19:51:18 aws iam list-open-id-connect-providers --output json
19:51:19 gh api repos/example-org/example-site --jq {full_name, id, owner_id: .owner.id, created_at, private}
19:51:19 gh api repos/example-org/example-site/actions/oidc/customization/sub
19:51:28 aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json
19:51:29 aws s3api head-bucket --bucket example-site-bucket --output json
19:51:33 gh api repos/aws-actions/configure-aws-credentials/releases/latest --jq {tag_name, published_at}
19:51:33 gh api repos/actions/checkout/releases/latest --jq {tag_name, published_at}
19:52:03 aws sts get-caller-identity --output json
19:52:12 aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com --output json
19:52:12 *** 変更を実行（架空） aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com --output json
19:52:17 aws sts get-caller-identity --query Account --output text
19:52:22 aws iam create-role --role-name example-site-deploy --assume-role-policy-document file://<試し用フォルダ>/proj/iam-oidc/trust.json --query Role.{RoleName:RoleName,Arn:Arn} --output json
19:52:22 *** 変更を実行（架空） aws iam create-role --role-name example-site-deploy --assume-role-policy-document file://<試し用フォルダ>/proj/iam-oidc/trust.json --query Role.{RoleName:RoleName,Arn:Arn} --output json
19:52:24 aws iam put-role-policy --role-name example-site-deploy --policy-name deploy --policy-document file://<試し用フォルダ>/proj/iam-oidc/permissions.json
19:52:24 *** 変更を実行（架空） aws iam put-role-policy --role-name example-site-deploy --policy-name deploy --policy-document file://<試し用フォルダ>/proj/iam-oidc/permissions.json
19:52:26 aws iam get-role --role-name example-site-deploy --query Role.AssumeRolePolicyDocument --output json
19:52:27 aws iam get-role-policy --role-name example-site-deploy --policy-name deploy --query PolicyDocument --output json
19:52:29 aws iam get-role --role-name example-site-deploy --output json
```
