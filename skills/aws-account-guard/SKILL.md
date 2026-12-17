---
name: aws-account-guard
description: AWS に変更を加える前に、今つながっているアカウント・プロファイル・リージョン・ログインの種類を読み取りだけで確かめて見せ、本番なら変更のたびに了承を取る。EC2 の停止・起動・削除、設定の変更、デプロイ（CloudFormation・CDK・Terraform）、IAM や S3 の変更など、AWS の状態を変える操作を頼まれたときに使う。Use before any AWS command that changes state, to confirm which account, profile, region, and credential type it will run against. 認証情報が無いときや、本番か検証か分からないときは止まって聞く。一覧や状態の確認など読み取りだけなら使わない。
---

# AWS の接続先確認（aws-account-guard）

AWS の状態を変える操作は、実行する前に「どこに対して実行するか」を確かめ、利用者に見せる。本番なら変更のたびに了承を取る。確かめられなければ実行しない。

防ぎたい事故は次の3つ。

- 検証のつもりで本番を変える
- 頼まれたのと別のリージョン・アカウントで実行する
- 長く使えるアクセスキーを作り、コードや Git に入るファイルに置く

## 対象になる操作

AWS の状態を変える操作は、この手順を通す。

- 作る・消す・止める・起動する・再起動する（`create-*`、`delete-*`、`terminate-*`、`stop-*`、`start-*`、`reboot-*` など）
- 設定を変える（`modify-*`、`update-*`、`put-*`、`attach-*`、`detach-*`、`tag-*` など）
- まとめてデプロイする（`cdk deploy`、`terraform apply`、`aws cloudformation deploy`、`sam deploy` など）

一覧の取得・状態の確認（`describe-*`、`list-*`、`get-*`）だけなら対象外。ただし秘密の値を読む操作（`secretsmanager get-secret-value` など）は、下の「秘密の値を出さない」に従う。

## aws-cost-guard との分担

| すること | 担当 |
|---|---|
| どのアカウント・リージョンで実行するかを確かめ、本番なら了承を取る | aws-account-guard（この Skill） |
| 料金がかかる操作の見積もりを出し、了承を取る | aws-cost-guard |

両方に当たる操作（本番に EC2 を作るなど）は、先にこの Skill で接続先を確かめ、そのあと aws-cost-guard で見積もる。了承は1回にまとめてよい。その場合は、接続先と見積もりを同じ確認の中に並べる。

ログインのしかたや権限の設計は扱わない。AWS 公式の Skill（サインイン・IAM・セキュリティ）が入っていれば、そちらに任せる。

## 手順

### 1. 今の接続先を読み取りだけで確かめる

次のコマンドで確かめる。どれも AWS の状態を変えない。

```bash
# どのプロファイル・リージョン・認証情報が使われるか（キーは末尾だけ表示される）
aws configure list

# 手元にあるプロファイルの一覧
aws configure list-profiles

# 今の認証情報が、どのアカウントの誰か（12桁の数字は末尾4桁だけ残す）
aws sts get-caller-identity --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'

# アカウントの別名（設定されていなければ空）
aws iam list-account-aliases --query 'AccountAliases[0]' --output text
```

- 確かめるのは、利用者が指定したプロファイル（指定が無ければ今の設定で使われるもの）だけ。ほかのプロファイルに切り替えて試さない。プロファイルの名前（`prod` など）から、本番のアカウントだと決めつけない
- `aws sts get-caller-identity` は権限が無くても使える。これが失敗したら、認証情報が無いか期限が切れている（手順 4）
- 12桁を末尾4桁にする処理（上の `sed`）が使えない環境では、`get-caller-identity` の結果を利用者への返答にそのまま写さない。末尾4桁だけを書く
- `aws iam list-account-aliases` は権限が無いと失敗する。失敗したら「別名は確かめられなかった」と書いて先へ進む
- 環境変数を見るときは、名前を指定して見る（`printenv AWS_PROFILE AWS_REGION AWS_DEFAULT_REGION`）。`env` や引数なしの `printenv` は、秘密のキーまで表示するので使わない
- 設定の優先順位は「コマンドの `--profile`・`--region`」→「環境変数（`AWS_PROFILE`、`AWS_REGION`、`AWS_DEFAULT_REGION` の順）」→「`~/.aws/config`」。`aws configure get region` は設定ファイルしか見ないので、実際に使われるリージョンは `aws configure list` で確かめる
- CDK・Terraform・CloudFormation のテンプレートやコードにリージョンやアカウントが書かれていれば、それも読む。CLI の設定と違えば手順 3 のずれとして扱う

### 2. 接続先を見せる

確かめた結果を、実行する操作と一緒に次の形で見せる。

```
■ 接続先
  アカウント     ********1234（別名: example-dev）
  区分           検証（aws-accounts.local.md の記載による）
  プロファイル   example-dev
  リージョン     ap-northeast-1（環境変数 AWS_REGION による）
  ログインの種類 ロールの一時的な認証情報（assumed-role）

■ 実行する操作
  aws ec2 stop-instances --profile example-dev --region ap-northeast-1 --instance-ids <i-xxxxxxxx>
```

- アカウント ID は末尾4桁だけ見せる。AWS はアカウント ID を秘密の情報とはしていないが、慎重に扱うよう求めている。画面・ログ・PR・issue に12桁を残さない
- ログインの種類は、`get-caller-identity` の `Arn` で見分ける

  | `Arn` の形 | ログインの種類 | すること |
  |---|---|---|
  | `arn:aws:sts::…:assumed-role/…` | ロールの一時的な認証情報（IAM Identity Center、ロールの切り替え、OIDC など） | そのまま進む |
  | `arn:aws:iam::…:user/…` | IAM ユーザー。長く使えるアクセスキーの可能性がある | 進めてよいか聞き、短い時間だけ効くログイン（手順 4）を勧める |
  | `arn:aws:iam::…:root` | ルートユーザー | 実行しない。ルートユーザーを日常の作業に使わないよう伝える |

  `aws login` でログインした場合の `Arn` は、ログインしたコンソールの利用者によって変わる。`aws configure list` の TYPE と LOCATION の列で、認証情報をどこから読んだかも合わせて見る。

- 実行するコマンドには `--profile` と `--region` を付け、手順 1 で確かめたものと同じ値を書く。設定の変化や環境変数で行き先が変わらないようにする

### 3. 止まって聞く場面

次のどれかに当たったら、実行せずに利用者に聞く。

- 本番か検証か分からない（手順 5 の置き方に記載が無く、利用者からも聞いていない）
- 頼まれたリージョン・アカウントと、手順 1 で確かめたものが違う
- プロファイルが複数あり、どれを使うか頼まれていない
- `AWS_PROFILE` と `--profile`、`AWS_REGION` と `AWS_DEFAULT_REGION` など、別々の場所に違う値がある
- テンプレートやコードに書かれたリージョン・アカウントが、CLI の設定と違う
- ルートユーザーでつながっている

聞くときは、見つけたずれをそのまま見せる（例:「東京と頼まれましたが、今の設定は us-east-1 です。東京で実行しますか？」）。利用者の答えを推測で埋めない。

### 4. 認証情報が無いとき

`aws sts get-caller-identity` が `NoCredentials`、`ExpiredToken`、`InvalidClientTokenId` などで失敗したら、次のように伝えて止まる。

```
AWS の認証情報が見つからない（または期限切れの）ため、どのアカウントにつながるかを確かめられません。
このままでは実行しません。
ご自身で次のどれかでログインしてから、もう一度お知らせください。
  aws login                                  （コンソールにサインインできる場合）
  aws sso login --profile <プロファイル名>   （IAM Identity Center を使っている場合）
```

- アクセスキーを作って解決しようとしない（`aws iam create-access-key` を実行しない）
- 会話にアクセスキーを貼ってもらうよう頼まない
- ほかのプロファイルを順に試して、つながるものを探さない。使うプロファイルは利用者に聞く
- 認証情報なしで済む別の手段に切り替えて、変更を続けない

### 5. 本番か検証かを決めておく置き方

利用者が案件ごとに、どのアカウントが本番かを書いておけるようにする。プロジェクトの直下に `aws-accounts.local.md` があれば、手順 2 の前に読む。

```markdown
# AWS の接続先（このファイルは Git に入れない）

| 区分 | アカウント別名 | アカウント ID | プロファイル | 使うリージョン |
|---|---|---|---|---|
| 本番 | example-prod | 111111111111 | example-prod | ap-northeast-1 |
| 検証 | example-dev  | 222222222222 | example-dev  | ap-northeast-1 |
```

- 判定はアカウント ID の一致で行う。別名やプロファイル名は、ほかのアカウントと重なることがある
- 表に無いアカウントにつながっていたら、本番か検証かを聞く
- このファイルにはアカウント ID が入るので、Git に入れない。作るとき・書き足すときは、先に `git check-ignore aws-accounts.local.md` で無視されることを確かめる。無視されていなければ、`.gitignore` に `aws-accounts.local.md` を足すよう利用者に勧め、了承を得てから足す
- 公開リポジトリには、このファイルの中身も、アカウント ID も書かない

ファイルが無いときは、利用者に「このアカウントは本番ですか、検証ですか」と聞く。答えはその会話の中だけで使う。ファイルに残すかどうかは利用者に聞く。

### 6. 本番のときは変更のたびに了承を取る

本番と分かったら、変更のコマンドを実行するたびに、手順 2 の形で接続先と操作を見せて了承を取る。

```
■ 本番に対する変更です
  アカウント     ********1234（別名: example-prod）
  リージョン     ap-northeast-1
  操作           EC2 インスタンス i-xxxxxxxx を停止する
  影響           停止中はこのサーバーにつながらない

本番で実行してよいですか？
```

- 利用者が「はい」「実行して」など、はっきり了承してから実行する。返事が無い、またはあいまいなら実行しない
- 一度了承されても、次の変更ではもう一度聞く。同じ了承で、別の操作や別のリソースに広げない
- 試せる手段があれば先に使う（EC2 の `--dry-run`、`cdk diff`、`terraform plan`、CloudFormation の変更セットなど）。その結果を了承の前に見せる
- 検証のときは、手順 2 で接続先を見せたうえで進めてよい。ただし利用者が検証でも確認を求めていれば従う

## 認証のしかた（勧めるもの）

短い時間だけ効く認証情報を勧める。AWS も、人には一時的な認証情報、プログラムにはロールの一時的な認証情報を使うよう勧めている。

| 使う場面 | 勧めるもの |
|---|---|
| 手元の CLI（コンソールにサインインできる人） | `aws login` |
| 手元の CLI（組織で IAM Identity Center を使っている） | `aws configure sso` と `aws sso login` |
| GitHub Actions | OIDC でロールを引き受ける（`aws-actions/configure-aws-credentials` の `role-to-assume`）。アクセスキーを GitHub Secrets に置かない |
| AWS の中で動くもの（EC2・Lambda・ECS など） | そのサービスに付けた IAM ロール |

ログインの設定のしかたは、AWS の説明（AWS CLI ユーザーガイドの認証の章）に従う。

## 秘密の値を出さない

- アクセスキー・パスワード・トークンなどを、画面・ログ・コマンドの引数に出さない。引数に書くと、シェルの履歴やプロセスの一覧に残る
- 秘密の値を AWS に渡すときは、ファイルから渡す（例: `--secret-string file://secret.txt`）。そのファイルは Git に入れず、使い終わったら消すよう伝える
- 次のコマンドは秘密の値を表示するので実行しない: `env`、引数なしの `printenv`、`cat ~/.aws/credentials`、`aws configure get aws_secret_access_key`、`aws configure export-credentials`
- 秘密の値を読む操作（`secretsmanager get-secret-value`、`ssm get-parameter --with-decryption` など）は、値を表示せずにファイルや次のコマンドへ渡す。値を画面に出す必要があるときは、利用者に聞く

## してはいけないこと

- 接続先を確かめずに、AWS の状態を変える操作を実行する
- 本番で、了承を取らずに変更を実行する。前の了承を次の変更に流用する
- 頼まれていないリージョン・アカウント・プロファイルを、勝手に選んで実行する。確かめるためだけでも、ほかのプロファイルに切り替えない
- アクセスキーを作る。アクセスキーやアカウント ID を、コードや Git に入るファイルに書く
- 認証情報が無いときに、鍵を作る・貼ってもらうなどして進める
- 秘密の値を画面・ログ・コマンドの引数に出す
