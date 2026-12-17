# GitHub Actions から借りるロールのポリシーの例

この文書は、GitHub Actions から OIDC で借りる IAM ロールに付ける、信頼ポリシーと権限の例の説明です。作る順と、断られたときの調べ方は [aws-github-oidc](../../skills/aws-github-oidc/SKILL.md) にあります。

## 例の一覧と使い分け

| ファイル | 種類 | 借りられるジョブ | 使う場面 |
|---|---|---|---|
| [`trust-branch.json`](trust-branch.json) | 信頼ポリシー | `<owner>/<repo>` の `main` で動くジョブだけ | 2026年7月15日より前に作り、名前の変更も移動もしていないリポジトリ |
| [`trust-environment.json`](trust-environment.json) | 信頼ポリシー | `<owner>/<repo>` で、Environment `production` を付けたジョブだけ | 本番へのデプロイ。Environment の承認者や使えるブランチを GitHub の側で絞れます |
| [`trust-immutable.json`](trust-immutable.json) | 信頼ポリシー | ID 入りの形の `sub` で、`main` で動くジョブだけ | 2026年7月15日より後に作った・名前を変えた・移したリポジトリと、ID 入りの形にオプトインしたリポジトリ |
| [`permissions-s3-deploy.json`](permissions-s3-deploy.json) | ロールの権限 | — | S3 のバケット1つに静的サイトを置き、CloudFront のキャッシュを消す |

`trust-environment.json` を ID 入りの形で使うときは、`repo:<owner>/<repo>` の部分を `repo:<owner>@<owner-id>/<repo>@<repo-id>` に書き換えます。

## 置き換える値

| 値 | 置き換えるもの | 調べ方 |
|---|---|---|
| `<account-id>` | ロールを作る AWS アカウントの ID | `aws sts get-caller-identity --query Account --output text` |
| `<owner>`・`<repo>` | リポジトリの持ち主（個人または Organization）と名前 | リポジトリの URL |
| `<owner-id>`・`<repo-id>` | 持ち主とリポジトリの番号の ID（ID 入りの形のときだけ） | `gh api repos/<owner>/<repo> --jq '{id, owner_id: .owner.id}'` |
| `<bucket>`・`<distribution-id>` | デプロイ先の S3 バケットと CloudFront のディストリビューション | 使っているもの |

アカウント ID を入れたファイルは、公開リポジトリにコミットしないでください。ロールの ARN は、ワークフローに直書きせず、リポジトリの変数（`vars.AWS_ROLE_ARN` など）に置きます。

## 書き方の決まり

- `aud` は `StringEquals` で `sts.amazonaws.com` にします
- `sub` は必ず入れます。AWS は、GitHub の OIDC プロバイダーを信頼するロールで、`sub` の条件が無いか、値がワイルドカードだけの信頼ポリシーを断ります
- `sub` は、まず `StringEquals` で、ブランチや Environment まで決めた値にします。複数を許すときは配列に並べます
- ワイルドカードは `StringLike` のときだけ使い、持ち主とリポジトリの部分には使いません。`repo:*` は GitHub のどのリポジトリからでも、`repo:<owner>/*` はその持ち主のどのリポジトリからでも借りられます
- デプロイ用のロールに `pull_request` の `sub` を許しません

## 例を確かめた方法

### 形の検査

```bash
python3 tests/check_github_oidc.py --sar-dir /tmp/aws-service-reference --download
```

AWS のアカウントにも GitHub にも接続しません。信頼ポリシーは、上の「書き方の決まり」に合うかと、空白を除いた長さが既定の上限（2,048 文字）に収まるかを見ます。権限の例は、`tests/check_iam_policies.py` と同じく、アクションと Resource が AWS の公式の Service Reference に載っているかを照らします。最後に `問題なし` と出れば通っています。

### 場面ごとの判定

3つの信頼ポリシーと、危ない書き方の例を、手元の IAM 評価ツール [`@actsecurity/iam-simulate`](https://github.com/act-security-labs/iam-simulate) 0.1.216 で、27 の場面について判定しました。27 の場面はすべて期待どおりでした。AWS への呼び出しは一度もありません。このツールは AWS の公式のツールではありません。

| 分類 | 場面の数 | 主な場面と判定 |
|---|---|---|
| ブランチだけ（`trust-branch.json`） | 12 | `main` への push は許可。別のブランチ、`master`、タグ、`pull_request`、Environment を付けたジョブ、別のリポジトリ、別の Organization に移したあと、ID 入りの形になったあと、`aud` の違い、別のアカウントのプロバイダーは拒否 |
| Environment（`trust-environment.json`） | 4 | `production` は許可。`staging`、大文字・小文字の違い、Environment を外したジョブは拒否 |
| ID 入り（`trust-immutable.json`） | 5 | ID 入りの形の `main` は許可。前の形、名前を使い回した別の持ち主、別の Organization に移したあとは拒否 |
| 危ない書き方 | 4 | `repo:*` は他人のリポジトリから、`repo:<owner>/*` は同じ持ち主の別のリポジトリから、`repo:<owner>/<repo>:*` は `pull_request` から借りられる。`StringEquals` に `*` を書くと `main` からも借りられない |
| 移るあいだ | 2 | `StringEquals` に前の形と ID 入りの形を並べると、どちらでも借りられる |

場面の一覧は [`tests/iam_simulate/oidc-scenarios.json`](../../tests/iam_simulate/oidc-scenarios.json) にあります。

```bash
cd tests/iam_simulate
npm ci --ignore-scripts
node simulate_oidc.mjs            # 場面ごとの判定
node simulate_oidc.mjs --markdown # 表の形で出す
```

### 確かめられないこと

- GitHub が実際のトークンに入れる `sub` の値。判定では、GitHub の説明にある形の値を場面ごとに指定しました
- AWS が信頼ポリシーを作るとき・更新するときに行う検査（`sub` の条件があるか、など）。手元の評価ツールは、この検査をしません。`tests/check_github_oidc.py` で同じ考え方の検査をしています
- ツールの評価が、AWS の評価とすべて一致するか

自分の AWS で確かめるときは、検証用のアカウントでロールを作り、ワークフローを動かしてください。
