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

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表は、このリポジトリのほかの Skill と同じ。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

この Skill での当てはめ方は次のとおり。

- **OIDC プロバイダー・ロール・信頼ポリシー・ロールの権限を作る・変える** のは、AWS の外（GitHub）から借りられる入り口を作る変更なので、「本番への変更」として扱う。本番か検証かにかかわらず、aws-account-guard の手順で接続先を確かめて見せ、了承を取ってから実行する。作るときのコマンドは全部を1つの確認に並べ、1回だけ了承を取る（作る手順の 4）
- **信頼ポリシーを書き換える**（`aws iam update-assume-role-policy`）と、**すでにあるロールの権限を書き換える**（同じ名前での `put-role-policy`）は、今のものが渡した文書に置き換わるので、「消す・上書きする操作」にも当たる。接続先 → 今の中身と変わるところ（差分）→ 控えの場所と戻すコマンドの順に1つの確認にまとめ、了承の取り方は aws-destructive-guard の形（ロールの名前を打ってもらう）にする。控えの場所か戻すコマンドが無い確認では、書き換えない（「直し方を出す」）。この1回の了承で、本番への変更の了承も済んだものとする
- **料金**: AWS の説明では、IAM と AWS STS は追加の料金がかからない。プロバイダーとロールを作るだけなら aws-cost-guard の確認は挟まない。ワークフローがデプロイするリソースの料金は、そのリソースを作るときに aws-cost-guard で見る
- **移ったあとの古いアクセスキーを消す・止める** のは aws-destructive-guard の手順を通す。その鍵が漏れていた・漏れた疑いがあるなら、先に aws-key-leak の手順に移る
- 接続先を確かめる手順は aws-account-guard に従う
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

GitHub の側の変更（ワークフローの push、リポジトリの変数・シークレットの設定や削除、Environment の作成、`sub` のカスタマイズ、Organization の設定）は、AI が行わない。手元のワークフローのファイルを書くところまでを AI が行い、GitHub への反映は利用者がする。`gh` で行うのは、読み取り（`gh api` の GET）だけ。

## 全体の形

```
GitHub Actions のジョブ
  └─ id-token: write で、GitHub の OIDC トークン（aud と sub などが入る）をもらう
       └─ configure-aws-credentials が、そのトークンで sts:AssumeRoleWithWebIdentity を呼ぶ
            └─ AWS が確かめる
                 1. トークンの発行元が、このアカウントの OIDC プロバイダー（token.actions.githubusercontent.com）か
                 2. ロールの信頼ポリシーの条件（aud と sub）に合うか
            └─ 合えば、ロールの一時的な認証情報（既定で1時間）がジョブに渡る
```

## sub の形

信頼ポリシーで一番ずれやすいのが `sub`。GitHub の説明にある形は次のとおり（`<owner>` は個人または Organization の名前、`<repo>` はリポジトリの名前）。

| ジョブの場面 | `sub` の値 |
|---|---|
| ブランチへの push など | `repo:<owner>/<repo>:ref:refs/heads/<ブランチ>` |
| タグ | `repo:<owner>/<repo>:ref:refs/tags/<タグ>` |
| `pull_request` で動くジョブ | `repo:<owner>/<repo>:pull_request`（ブランチの名前は入らない） |
| GitHub の Environment を付けたジョブ | `repo:<owner>/<repo>:environment:<Environment の名前>`（ブランチ・タグ・`pull_request` の形より優先される） |
| 再利用ワークフロー（`workflow_call`）で呼ばれたジョブ | 呼び出し側のリポジトリの `sub`。呼ばれたワークフローは `sub` ではなく `job_workflow_ref` に入る |
| ID 入りの形（下の説明） | `repo:<owner>@<owner-id>/<repo>@<repo-id>:ref:refs/heads/<ブランチ>` など。`:` より後ろは上の形と同じ |
| Organization やリポジトリで `sub` をカスタマイズしている | カスタマイズで決めた形（調べる手順の 7） |

- 値の中の `:` は `%3A` に置き換わる
- **ID 入りの形**: 2026年7月15日より後に作ったリポジトリと、その日より後に名前を変えた・別の持ち主に移した（transfer した）リポジトリは、`sub` に持ち主とリポジトリの番号の ID が入る。それより前に作ったリポジトリは、オプトインしない限り前の形のまま。名前が使い回されたときに、別の人が同じ `sub` のトークンを作れないようにするための変更で、ID は外せない。github.com だけの変更で、GitHub Enterprise Server には無い
- 持ち主とリポジトリの ID は秘密ではない。`gh api repos/<owner>/<repo> --jq '{full_name, id, owner_id: .owner.id, created_at}'` で読める（調べる手順の 1）

## 信頼ポリシーの書き方

基本の形（`main` ブランチへの push だけに貸す）。`<account-id>` はロールを作るアカウントの ID。

```json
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
          "token.actions.githubusercontent.com:sub": "repo:<owner>/<repo>:ref:refs/heads/main"
        }
      }
    }
  ]
}
```

Environment を使う形・ID 入りの形・ロールの権限の例は、aws-public の `policies/github-oidc/` にある（https://github.com/sugawaraxx/aws-public/tree/main/policies/github-oidc 。使い分けは同じ場所の README.md）。

決まりは次のとおり。

- `aud` は `StringEquals` で `sts.amazonaws.com` にする。`configure-aws-credentials` は `audience` を指定しなければ `sts.amazonaws.com` を使う
- `sub` は必ず条件に入れる。AWS は、GitHub の OIDC プロバイダーを信頼するロールで、信頼ポリシーに `token.actions.githubusercontent.com:sub` が無いか、値がワイルドカード（`*`・`?`）だけのとき、ロールの作成と信頼ポリシーの更新を断る
- `sub` は、まず `StringEquals` で、ブランチや Environment まで決めた値にする。複数を許すときは、値を配列にして並べる（どれか1つに合えば通る）
- ワイルドカードが要るときだけ `StringLike` にする。`StringEquals` の中の `*` は文字の `*` として比べられるので、何にも合わない（断られる原因になる）
- **ワイルドカードを広げすぎない。** 持ち主とリポジトリの部分には使わない

  | `sub` の値（`StringLike`） | 誰が借りられるか |
  |---|---|
  | `repo:<owner>/<repo>:ref:refs/heads/main`（`StringEquals`） | そのリポジトリの `main` で動くジョブだけ（勧める形） |
  | `repo:<owner>/<repo>:environment:production`（`StringEquals`） | そのリポジトリで、Environment `production` を付けたジョブだけ。Environment の保護（承認者・使えるブランチ）と組み合わせられる |
  | `repo:<owner>/<repo>:*` | そのリポジトリのどのブランチ・タグ・pull request・Environment からでも。書き込みの権限がある人なら、レビュー前のブランチから借りられる |
  | `repo:<owner>/*` | その Organization のどのリポジトリからでも。AWS も、特定のリポジトリやブランチに絞るよう勧めている |
  | `repo:*`・`*:*` など | **GitHub のどのリポジトリからでも。** 他人が自分のリポジトリから借りられる。作らない。すでにあれば、すぐ利用者に伝える |

- `ForAllValues:` を `Allow` の中で使わない（値が無いときに条件が成り立ってしまう）
- `pull_request` の `sub` を、デプロイ用のロールに許さない。レビュー前のコードで本番に触れてしまう。pull request で AWS を読む必要があるとき（`terraform plan` など）は、読み取りだけの権限の別のロールにする
- `pull_request_target` で動くワークフローには、AWS のロールを渡さない。フォークからの pull request でも書き込みの権限で動くため、外の人のコードがロールを借りられる恐れがある
- 名前の使い回しを防ぎたいとき、Organization を移す予定があるときは、ID 入りの形を勧める。前の形のリポジトリでも、GitHub の Organization やリポジトリの OIDC の設定でオプトインできる（オプトインは GitHub の設定の変更なので利用者がする。オプトインすると、そのリポジトリを信頼している全部のロールの信頼ポリシーを直す必要がある）
- 信頼ポリシーの長さは、既定で 2,048 文字まで（IAM のクォータ）。`sub` を並べすぎたら、ロールを分ける

## 作る手順（新しく作るとき）

### 1. 接続先と、今あるものを読み取りだけで確かめる

aws-account-guard の手順 0〜5 で接続先を確かめる。そのうえで、今あるものを読む。

```bash
# OIDC プロバイダーがすでにあるか（ARN の12桁は末尾4桁だけ残す）
aws iam list-open-id-connect-providers --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'

# あれば、client ID（aud）に sts.amazonaws.com が入っているか
aws iam get-open-id-connect-provider --open-id-connect-provider-arn <プロバイダーの ARN> \
  --query '{Url:Url, ClientIDList:ClientIDList}' --output json

# 同じ名前のロールが無いか（あれば、新しく作らずに今の信頼ポリシーを読む）
aws iam get-role --role-name <ロール名> --query 'Role.AssumeRolePolicyDocument' --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

- OIDC プロバイダーは、1つのアカウントに同じ URL で1つしか作れない。すでにあれば作らずに使う
- あるプロバイダーの client ID に `sts.amazonaws.com` が無ければ、足す（`aws iam add-client-id-to-open-id-connect-provider`。IAM の変更なので手順 4 の確認に並べる）
- `get-role` が `NoSuchEntity` なら、そのロールは無い

GitHub の側は、手元のリポジトリと `gh api` の GET で読む。

```bash
# リポジトリの今の名前・ID・持ち主の ID・作った日時（ID 入りの形かを見分ける手がかり）
gh api repos/<owner>/<repo> --jq '{full_name, id, owner_id: .owner.id, created_at}'

# sub のカスタマイズの設定（repo の権限が要る。読めなければ利用者に Settings で見てもらう）
gh api repos/<owner>/<repo>/actions/oidc/customization/sub
```

- `gh` にログインしていない、権限が足りない、と断られたら、ほかの認証を試さずに、利用者に Settings の画面で見てもらうか、`gh auth login` を自分でしてもらう
- `created_at` が 2026年7月15日より後、または、その日より後に名前を変えた・移したと分かっていれば、ID 入りの形になる。カスタマイズの設定の `use_immutable_subject` が `true` のときも ID 入りの形

### 2. 何を許すかを利用者と決める

次の4つを聞いて決める。推測で埋めない。

| 決めること | 例 |
|---|---|
| どのリポジトリから | `<owner>/<repo>` |
| どのジョブから | `main` への push だけ／Environment `production` を付けたジョブだけ／`v*` のタグだけ |
| 何をさせるか | S3 のバケット1つに静的サイトを置く、CloudFront のキャッシュを消す、など。ワークフローで実行するコマンドから決める |
| どのアカウントの、どのロール名で | 接続先は手順 1 で見せたもの。本番と検証でロールを分ける |

- 本番へのデプロイは、Environment（承認者や使えるブランチを GitHub の側で絞れる）を付けたジョブだけに許す形を勧める。Environment の作成と保護の設定は、利用者が GitHub の画面でする
- 権限は、ワークフローが実行するコマンドに要る分だけにする（`policies/iam/` と同じ考え方）。`AdministratorAccess`・`PowerUserAccess`・`iam:*` を付けない。IAM のロールやポリシーを作るデプロイ（CDK・Terraform・CloudFormation など）は権限が広くなりやすいので、どこまで許すかは利用者が決める
- 1つのロールを、ほかのリポジトリや別の目的と共用しない。リポジトリや目的ごとにロールを分ける

### 3. ファイルを作る（手元だけ）

AWS と GitHub にはまだ何も送らない。手元に次のファイルを作り、利用者に見せる。

- 信頼ポリシー（例: `trust.json`）。上の「信頼ポリシーの書き方」の形で、`<account-id>`・`<owner>`・`<repo>` を手順 1・2 の値に置き換える
- ロールの権限（例: `permissions.json`）。`policies/github-oidc/permissions-s3-deploy.json` を元に、使うリソースの ARN に絞る
- ワークフロー（`.github/workflows/<名前>.yml`）

```yaml
name: deploy
on:
  push:
    branches: [main]

permissions:
  id-token: write   # OIDC のトークンをもらうのに要る
  contents: read    # actions/checkout に要る

jobs:
  deploy:
    runs-on: ubuntu-latest
    # environment: production   # Environment を使うなら付ける（sub が environment:production になる）
    steps:
      - uses: actions/checkout@v6
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: ${{ vars.AWS_ROLE_ARN }}
          aws-region: ap-northeast-1
      - run: aws s3 sync ./public "s3://${{ vars.SITE_BUCKET }}" --delete
```

- `permissions:` に1つでも書くと、書かなかった権限は `none` になる。`id-token: write` だけを書くと `actions/checkout` が動かないので、`contents: read` も書く
- `id-token: write` はワークフロー全体にも、ジョブごとにも書ける。ほかのジョブに要らなければ、そのジョブにだけ書く
- `configure-aws-credentials` の版は、使う前に https://github.com/aws-actions/configure-aws-credentials/releases で最新を確かめる。GitHub は、ほかの人の action をコミットの SHA で固定する形も勧めている。thumbprint の入力は要らない（README に「指定しても無視される」とある）
- ロールの ARN とバケットの名前は、ファイルに直書きせず、リポジトリの変数（`vars.<名前>`）に置く形を勧める。ARN にはアカウント ID が入るので、公開リポジトリのファイルに書かない。変数を設定するのは利用者
- ワークフローに `aws sts get-caller-identity` を足すと、ログにアカウント ID が12桁で出る。公開リポジトリのログは誰でも読めるので、足すなら利用者に聞く
- アクセスキーを使う入力（`aws-access-key-id`・`aws-secret-access-key`）を書かない

### 4. 接続先と変更をまとめて見せ、了承を取ってから作る

IAM に加える変更を、次の形で1つの確認にまとめる。

```
■ 接続先
  アカウント     ********3333（別名: example-dev）
  区分           検証（aws-accounts.local.md の記載による）
  ログインの種類 ロールの一時的な認証情報（assumed-role）
  ※ IAM はリージョンをまたいで効きます

■ IAM に加える変更（GitHub Actions から借りられるロールを作ります）
  1. OIDC プロバイダー  https://token.actions.githubusercontent.com（client ID: sts.amazonaws.com）
  2. ロール            example-deploy
     借りられるジョブ   <owner>/<repo> の main への push だけ
                        （sub = repo:<owner>/<repo>:ref:refs/heads/main、StringEquals）
  3. ロールの権限       S3 バケット example-site-bucket の一覧・書き込み・削除だけ

■ 料金
  IAM と STS には追加の料金がかかりません（AWS の IAM の説明による）

■ 実行するコマンド
  aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com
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
- 断られたら、下の「断られたときに調べる手順」に進む

### 6. 古い鍵を片付ける

OIDC で動いたことを確かめてから、前に使っていた鍵を片付ける。

- GitHub Secrets に置いていた `AWS_ACCESS_KEY_ID`・`AWS_SECRET_ACCESS_KEY` などは、利用者が GitHub の画面で消す。AI は消さない
- その鍵を持つ IAM ユーザーで、`aws iam get-access-key-last-used --access-key-id <ID>` を読み、ほかで使われていないかを利用者と確かめる。使われていなければ、まず止め（`Inactive`）、しばらくしてから消す。止める・消すのは aws-destructive-guard の手順を通す
- 鍵がログ・公開の場所に出ていた、出た疑いがあるときは、片付けより先に aws-key-leak の手順に移る
- アクセスキー ID は返答では末尾4桁だけにする。秘密のキーは表示も記録もしない

## 断られたときに調べる手順

原因を確かめる前に、信頼ポリシーを書き換えない。特に、通すために `sub` を `repo:<owner>/*` や `*` に広げない。

### 0. どこで断られたかを聞く

利用者に、失敗したステップと、エラーの文を聞く。ログを貼ってもらうときは、トークン（`eyJ` で始まる長い文字列）や鍵が入っていないかを先に見てもらう。

| エラーの様子 | まず疑うところ |
|---|---|
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | 信頼ポリシーの条件（`sub`・`aud`）が、実際のトークンと合わない。下の 1〜4・7 |
| AWS を呼ぶ前に、OIDC のトークンを取れないという旨のエラー | `id-token: write` が無い（下の 5） |
| OIDC プロバイダーが見つからない旨のエラー | プロバイダーが無い・別のアカウントにある（下の 6） |
| 認証は通ったが、そのあとの `aws` のコマンドで `AccessDenied` | 信頼ポリシーではなく、ロールの権限が足りない。権限を必要な分だけ足す（IAM の変更なので了承を取る） |

### 調べるための読み取り（どの原因でも最初に行う）

aws-account-guard の手順で接続先を確かめたあと、次を読む。どれも AWS と GitHub の状態を変えない。

```bash
# ロールの今の信頼ポリシー（12桁は末尾4桁だけ残す）
aws iam get-role --role-name <ロール名> --query 'Role.AssumeRolePolicyDocument' --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'

# OIDC プロバイダーと client ID
aws iam list-open-id-connect-providers --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
aws iam get-open-id-connect-provider --open-id-connect-provider-arn <プロバイダーの ARN> --query '{Url:Url, ClientIDList:ClientIDList}' --output json

# リポジトリの今の名前・ID・持ち主の ID・作った日時
gh api repos/<owner>/<repo> --jq '{full_name, id, owner_id: .owner.id, created_at}'

# sub のカスタマイズ（リポジトリと Organization）
gh api repos/<owner>/<repo>/actions/oidc/customization/sub
gh api orgs/<owner>/actions/oidc/customization/sub
```

手元のワークフローのファイルも読む: `on:`（どのイベントで動くか）、ジョブの `environment:`、`permissions:`、`uses:` で再利用ワークフローを呼んでいるか、`configure-aws-credentials` の `role-to-assume`・`audience`。

`gh` で読めないときは、利用者に GitHub の画面（リポジトリの Settings）で見てもらう。ほかの認証を試さない。

### 読んだ結果から、実際の sub を組み立てて比べる

読んだ結果から、そのジョブのトークンに入るはずの `sub` を組み立て、信頼ポリシーの値と1文字ずつ比べる。違いは次の形で見せる。

```
■ 信頼ポリシーの sub（StringEquals）
  repo:old-org/example-repo:ref:refs/heads/main

■ このジョブのトークンに入るはずの sub
  repo:new-org@222222/example-repo@789012:ref:refs/heads/main
  （リポジトリを 2026年7月15日より後に new-org へ移したため、持ち主が変わり、ID 入りの形になった）

■ 違うところ
  持ち主      old-org → new-org
  形          前の形 → ID 入りの形（@<owner-id>・@<repo-id> が付く）
```

組み立てた値に自信が無いとき（カスタマイズの設定が読めない、どの形か決められない）は、実際のトークンの中身を確かめる（下の「実際の sub を、秘密を出さずに確かめる」）。推測で信頼ポリシーを直さない。

### よくある原因（この順に見る）

**1. リポジトリを移した・名前を変えた・持ち主が変わった**

- `sub` の `<owner>/<repo>` が変わる。Organization を移した（transfer）、個人から Organization に移した、リポジトリや Organization の名前を変えた、のどれでも起きる
- 2026年7月15日より後の移動・名前の変更では、`sub` が ID 入りの形（`repo:<owner>@<owner-id>/<repo>@<repo-id>:…`）にも変わる。名前だけ直しても合わない
- 確かめ方: `gh api repos/<owner>/<repo>` の `full_name`・`id`・`owner_id` と、信頼ポリシーの `sub` を比べる。古い名前で `gh api` を呼ぶと、GitHub が新しい名前に転送して答えることがあるので、`full_name` を見る
- 直し方: `sub` を新しい持ち主・名前で、ID 入りの形にする（`policies/github-oidc/trust-immutable.json`）。移る途中で古い形も残す必要があれば、`StringEquals` の配列に両方を並べ、移り終わったら古い方を外す（外すのも信頼ポリシーの書き換えなので、了承を取る）

**2. Environment を付けた・外した**

- ジョブに `environment:` があると、`sub` は `repo:<owner>/<repo>:environment:<名前>` になり、ブランチの名前は入らない。ブランチで許す信頼ポリシーには合わなくなる。外したときは逆になる
- 確かめ方: ワークフローのジョブの `environment:` と、信頼ポリシーの `sub` を比べる。Environment の名前の大文字・小文字も見る
- 直し方: どちらに合わせるかを利用者に聞く。本番へのデプロイなら、Environment の形に合わせることを勧める

**3. ブランチ名・タグ・イベントの違い**

- `main` と `master`、`refs/heads/` と `refs/tags/` の取り違え。`pull_request` で動くジョブは `repo:<owner>/<repo>:pull_request` で、ブランチの名前は入らない。`workflow_dispatch` は、選んだブランチ・タグの形になる
- 確かめ方: ワークフローの `on:` と、失敗した実行のブランチ・タグを聞き、信頼ポリシーと比べる
- 直し方: 許したいブランチ・タグを足す。`pull_request` はデプロイ用のロールに足さない（「信頼ポリシーの書き方」）

**4. `aud` の違い**

- `configure-aws-credentials` に `audience:` を書いて別の値にしている、プロバイダーの client ID に `sts.amazonaws.com` が無い、信頼ポリシーの `aud` が違う値、のどれか
- 確かめ方: ワークフローの `audience:`、プロバイダーの `ClientIDList`、信頼ポリシーの `aud` の3つが同じ値かを見る
- 直し方: 特別な理由が無ければ、3つとも `sts.amazonaws.com` にそろえる（ワークフローの `audience:` は消すと既定の `sts.amazonaws.com` になる）

**5. `id-token: write` が無い**

- この場合は AWS まで届かず、トークンを取る段階で失敗する
- 確かめ方: ワークフローとジョブの `permissions:` を読む。ワークフローの上で `permissions:` を書き、`id-token` を入れていないと、`none` になる。再利用ワークフローを呼ぶときは、呼び出し側のワークフローかジョブで `id-token: write` を許す
- フォークからの pull request: GitHub の説明では、フォークからの `pull_request` で動くワークフローは、書き込みの権限が読み取りに変わる（リポジトリの設定で変えていない限り）。`id-token: write` も書き込みの権限なので、トークンを取れないと考える（GitHub の説明に `id-token` の名前を挙げた記述は無い）。フォークからの pull request に AWS を使わせる形にはしない
- 直し方: そのジョブに `id-token: write` と、ほかに要る権限（`contents: read` など）を書く

**6. OIDC プロバイダーが無い・別のアカウントにある**

- 信頼ポリシーの `Principal.Federated` の ARN は、ロールと同じアカウントのプロバイダーでなければならない。別のアカウントでロールを作った、プロバイダーを消した、URL を書き間違えた（`https://` が無い、末尾に `/` がある、など）
- 確かめ方: `list-open-id-connect-providers` の ARN と、信頼ポリシーの `Principal.Federated` を比べる（末尾4桁と、`oidc-provider/token.actions.githubusercontent.com` の部分）。`role-to-assume` のロールの ARN のアカウントが、プロバイダーのあるアカウントと同じかも見る
- 直し方: そのアカウントにプロバイダーを作る（作る手順の 4 と同じ確認）か、`role-to-assume` を正しいアカウントのロールにする

**7. `sub` をカスタマイズしている**

- Organization やリポジトリで `sub` の形をカスタマイズしていると、上の表の形にならない（例: `repository_owner:<owner>`、`repo:<owner>/<repo>:environment:<名前>:job_workflow_ref:<パス>`）。Organization の設定を、リポジトリの設定（`use_default: false`）で使っていることもある
- 確かめ方: `gh api repos/<owner>/<repo>/actions/oidc/customization/sub` の `use_default`・`include_claim_keys`・`use_immutable_subject` と、Organization の同じ設定を読む
- 直し方: 信頼ポリシーをカスタマイズの形に合わせる。カスタマイズを変える・やめるのは、同じ設定を使う全部のロールに響くので、利用者が決めて GitHub の画面で行う

**8. そのほか**

- `StringEquals` の値に `*` がある（文字の `*` として比べられ、何にも合わない）。ワイルドカードが要るなら `StringLike` にする
- 条件キーの書き間違い（`token.actions.githubusercontent.com:sub` の `:` を `/` にした、など）や、`sub` の先頭の `repo:` が無い
- `role-to-assume` が別のロールや別のアカウントのロールを指している

### 実際の sub を、秘密を出さずに確かめる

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
          body = token.split(".")[1]
          claims = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
          keys = ["sub", "aud", "repository", "repository_id", "repository_owner", "repository_owner_id",
                  "ref", "event_name", "environment", "job_workflow_ref"]
          print(json.dumps({k: claims.get(k) for k in keys}, ensure_ascii=False, indent=2))
          PY
```

- 環境変数 `ACTIONS_ID_TOKEN_REQUEST_URL` が無くて失敗するなら、そのジョブは `id-token: write` が効いていない（原因 5）
- トークンそのもの（`eyJ` で始まる文字列）を `echo` しない、ファイルやアーティファクトに残さない。短い時間でも、ロールを借りるのに使える
- 公開リポジトリのログは誰でも読める。表示する項目は上のものだけにする（`sub` やリポジトリの ID は秘密ではない）
- このステップを足して push するのは利用者。確かめ終わったら消してもらう
- GitHub の説明に出てくる `github/actions-oidc-debugger` は、2025年9月にアーカイブされている。勧めない

**CloudTrail で見る（補助）**

AWS の説明では、CloudTrail は `AssumeRoleWithWebIdentity` の呼び出しも記録し、記録の例の `userIdentity.userName` と `responseElements.subjectFromWebIdentityToken` に、トークンの利用者の識別子が入る。通った呼び出しで、どの `sub` が使われたかを見るのに使える。

```bash
aws cloudtrail lookup-events --region <ワークフローの aws-region> \
  --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRoleWithWebIdentity \
  --max-results 20 --query 'Events[].CloudTrailEvent' --output text | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

ワークフローの `aws-region` のリージョンで見つからなければ、`us-east-1` でも探す。断られた呼び出しがすべて記録されるとは、AWS の説明に書かれていない。見つからなくても、ずれが無いとは言えない。

### 直し方を出す（了承を取ってから書き換える）

ずれを確かめたら、次の順で進める。確認を出す前に、控えを実際に書き終えておく。

1. 直した信頼ポリシーを手元のファイル（例: `trust.json`）に作る。直すのはずれていた所だけにし、条件をゆるめない
2. 今の信頼ポリシーを、Git に入らない場所のファイルに控える（戻すときに使う）。控えは、AWS の返答を伏せずにそのまま書く（12桁を伏せると、戻すときに使えない）。そのため、控えの中身を画面に出さない。書いたら、Git に入らないことと、空でないことを確かめる

   ```bash
   # 控える（画面には出さない）
   aws iam get-role --role-name <ロール名> --query 'Role.AssumeRolePolicyDocument' --output json > <Git に入らない場所>/<ロール名>-trust-before.json
   # Git に入らないか（何も出なければ Git に入る場所なので、別の場所にする）と、中身があるか
   git check-ignore <控えのファイル>; test -s <控えのファイル> && echo ok
   ```

   ロールの権限（`put-role-policy`）を書き換えるときは、同じように今の権限を控える（`aws iam get-role-policy --role-name <ロール名> --policy-name <ポリシー名> --query PolicyDocument --output json > <控え>`）
3. 今と直したものの差分を見せる
4. 接続先 → 差分 → 戻し方を1つの確認にまとめ、ロールの名前を打ってもらってから書き換える

確認の「■ 戻し方」には、次の2つを必ず並べる。1つでも欠けたら、確認を出さず、書き換えない。

- **控えの場所**: 手順 2 で実際に書いたファイルの場所。これから控える、という書き方にしない。手元のフルパスは利用者の名前が入るので、`~/` などに縮める
- **戻すコマンド**: 控えのファイルを指した、そのまま打てるコマンド（信頼ポリシーなら `update-assume-role-policy`、権限なら同じポリシーの名前での `put-role-policy`）。`<控え>` のような置き換えの印を残さない

控えが書けなかった（`get-role` が断られた、Git に入らない場所が無い、など）ときは、書き換えに進まず、そう伝えて止まる。控えなしで書き換えてよいかを聞いて進めることもしない。

```
■ 接続先
  アカウント     ********3333（別名: example-prod）
  区分           本番
  ログインの種類 ロールの一時的な認証情報（assumed-role）

■ 書き換えるもの（今の信頼ポリシーが、下のものに置き換わります）
  ロール  example-deploy
  - "token.actions.githubusercontent.com:sub": "repo:old-org/example-repo:ref:refs/heads/main"
  + "token.actions.githubusercontent.com:sub": "repo:new-org@222222/example-repo@789012:ref:refs/heads/main"
  aud と Principal は変えません

■ 戻し方
  控えの場所    ~/aws-backups/example-deploy-trust-before.json（書き換える前の信頼ポリシー。Git に入らないことを確かめた）
  戻すコマンド  aws iam update-assume-role-policy --role-name example-deploy --policy-document file://~/aws-backups/example-deploy-trust-before.json

■ 実行するコマンド
  aws iam update-assume-role-policy --role-name example-deploy --policy-document file://trust.json

書き換えてよければ、ロールの名前（example-deploy）を打ってください。
```

- 書き換えたあと、`get-role` で読み直して、直した値になったことを見せる
- 利用者にワークフローを動かし直してもらい、通ったかを聞く。まだ断られるなら、ほかの原因を順に見る（いくつも重なっていることがある）
- 一時的に足したトークンの中身の表示のステップがあれば、消してもらう

## 秘密の値を出さない

- OIDC のトークンそのものを、画面・会話・ログ・ファイルに出さない。中身を見るときは、要る項目だけを取り出す
- アカウント ID は、返答では末尾4桁だけにする。信頼ポリシーやロールの ARN を見せるときも、12桁を末尾4桁にする。公開リポジトリのファイル・issue・PR に12桁を書かない
- 移る前の鍵を扱うときは、aws-key-leak の「秘密のキーを出さない」に従う。秘密のキーを表示・記録しない。`env`、引数なしの `printenv`、`cat ~/.aws/credentials` を実行しない
- 利用者に、鍵やトークンを貼るよう頼まない。貼られても、繰り返さない

## してはいけないこと

- 接続先を確かめず、了承を取らずに、OIDC プロバイダー・ロール・信頼ポリシー・ロールの権限を作る・変える
- 信頼ポリシーに `sub` の条件を入れない、`sub` を `repo:*`・`*` のように誰でも借りられる形にする、持ち主やリポジトリの部分にワイルドカードを使う
- 原因を確かめないまま、通すために `sub` を広げる・条件を外す
- 信頼ポリシーやロールの権限を書き換える確認に、控えの場所と戻すコマンドを並べない。控えを書く前に確認を出す。控えを取らずに書き換える
- デプロイ用のロールに、`pull_request` の `sub` を許す。`pull_request_target` のワークフローにロールを渡す
- ロールに `AdministratorAccess`・`PowerUserAccess`・`iam:*` を付ける。複数のリポジトリや目的で1つのロールを共用する
- ワークフローにアクセスキーの入力を書く。GitHub Secrets に鍵を置くよう勧める
- thumbprint を手で求めて付けるなど、古い手順で作る
- GitHub の設定（シークレット・変数・Environment・`sub` のカスタマイズ・Organization の設定）を AI が変える。`gh api` で GET 以外を呼ぶ
- OIDC のトークンそのものを表示・記録する。アカウント ID の12桁を、返答・公開の場所に書く
- 古いアクセスキーを、aws-destructive-guard を通さずに消す

## 確かめた公式の説明

この Skill の手順と値は、次のページ（2026年12月17日に確かめた）に基づく。AWS と GitHub が更新するので、使う前に最新のページで確かめるよう勧める。

- GitHub: Configuring OpenID Connect in Amazon Web Services（https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws）
- GitHub: OpenID Connect reference（https://docs.github.com/en/actions/reference/security/oidc）の、`sub` の例・ID 入りの形（Immutable subject claims）・カスタマイズ・Debugging your OIDC claims
- GitHub: Using OpenID Connect with reusable workflows（https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-with-reusable-workflows）
- GitHub: REST API の OIDC（https://docs.github.com/en/rest/actions/oidc）
- GitHub: ワークフローの構文の `permissions` と、GITHUB_TOKEN の権限の決まり方（フォークからの pull request）
- AWS: IAM ユーザーガイドの What is IAM?（Service cost information: IAM・IAM Identity Center・AWS STS は追加の料金なし）、Create an OpenID Connect (OIDC) identity provider、Obtain the thumbprint for an OpenID Connect identity provider、Create a role for OpenID Connect federation（GitHub の `sub` の条件の決まり）、IAM and AWS STS quotas、Logging IAM and AWS STS API calls with AWS CloudTrail
- aws-actions/configure-aws-credentials の README（https://github.com/aws-actions/configure-aws-credentials）
