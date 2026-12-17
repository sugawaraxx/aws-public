# AI 用の IAM ポリシーの雛形

この文書は、AI（Claude Code や Codex）が使う AWS のプロファイルに付ける IAM ポリシーの雛形と、その付け方の説明です。Skill は AI への指示なので、AI が読み飛ばすことがあります。IAM のポリシーなら、AI が手順を飛ばしても AWS が操作を断ります。Skill を入れる前に、このどちらかを付けてください。

## 雛形の一覧と使い分け

| ファイル | 一緒に付けるもの | 使う場面 |
|---|---|---|
| [`ai-readonly-additions.json`](ai-readonly-additions.json) | AWS 管理ポリシー `ViewOnlyAccess` | 普段使い。AI は一覧と設定を読むだけで、作る・変える・消す操作は AWS が断ります |
| [`ai-own-resources-only.json`](ai-own-resources-only.json) | `ViewOnlyAccess` と `ai-readonly-additions.json` | AI に作る作業を任せたいとき。AI は EC2・S3・RDS を作れますが、変更と削除は AI が作ったものだけに限られます |

まず読み取りだけで始めてください。AI に作業を任せる範囲を広げたくなったときだけ、2つ目を足します。

## 読み取りだけ（ai-readonly-additions.json）

`ViewOnlyAccess` はリソースの一覧と基本的な情報だけを読めるポリシーで、S3 のオブジェクトなどのデータの中身は読めません。ただし、3つの Skill が確かめに使う読み取りの一部が入っていません。このポリシーは、その足りない分だけを足します。

| 足すアクション | 使う Skill | 何のために使うか |
|---|---|---|
| `pricing:GetProducts`・`pricing:DescribeServices`・`pricing:GetAttributeValues` | aws-cost-guard | Price List Query API で単価を調べます。`DescribeServices` と `GetAttributeValues` は、サービスコードと絞り込みの値を探すために使います |
| `budgets:ViewBudget` | aws-cost-guard | `aws budgets describe-budgets` で、予算が設定されているかを確かめます |
| `s3:GetBucketVersioning`・`s3:GetLifecycleConfiguration` | aws-destructive-guard | 消したオブジェクトを戻せるか（バージョニング）と、ライフサイクルの設定を確かめます |
| `s3:GetBucketPolicy` | aws-destructive-guard | バケットポリシーを上書きする前に、今の設定を読みます |
| `cloudformation:GetTemplate`・`cloudformation:DescribeChangeSet` | aws-destructive-guard | テンプレートの `DeletionPolicy` と、変更セットで置き換えになるリソースを確かめます |
| `iam:GetRole` | aws-destructive-guard | IAM ロールを消す前に、ロールの中身を確かめます |
| `kms:DescribeKey`・`kms:ListAliases` | aws-destructive-guard | KMS キーの状態（削除の予約中かなど）とエイリアスを確かめます |
| `rbin:ListRules` | aws-destructive-guard | EBS スナップショットなどがごみ箱（Recycle Bin）の保持ルールに当たるかを確かめます |
| `secretsmanager:DescribeSecret` | aws-destructive-guard | シークレットの復旧期間を確かめます。シークレットの値は読めません |

上の表のアクションが `ViewOnlyAccess` に入っていないことは、AWS Managed Policy Reference の `ViewOnlyAccess` のページ（2026年12月9日の更新分）で確かめました。AWS が `ViewOnlyAccess` を更新すると、一部が重複することがあります。重複しても害はありません。

`ReadOnlyAccess` を使うと、上の表の読み取りはほぼ入りますが、S3 のオブジェクトや DynamoDB のテーブルの中身まで読めるようになります。違いと選び方は [aws-account-guard](../../skills/aws-account-guard/SKILL.md) の「普段は読み取りだけの権限で動かす」にあります。

## AI が作ったものだけ変えられる（ai-own-resources-only.json）

AI が作るリソースには、タグ `CreatedBy=ai-agent` を付けることを必須にします。変更と削除は、このタグが付いたものだけに許します。人が作ったリソースは、AI から変えられません。

### AI ができること

| サービス | 作る | 変える・消す（`CreatedBy=ai-agent` が付いたものだけ） |
|---|---|---|
| EC2 | インスタンス（`RunInstances`）、EBS ボリューム、セキュリティグループ | 起動・停止・再起動・削除、属性の変更、ボリュームの付け外しと変更と削除、セキュリティグループのルールの追加と削除、セキュリティグループの削除 |
| S3 | 名前が `ai-agent-` で始まるバケット | バケットの削除、バージョニングとライフサイクルの設定、バケットの中のオブジェクトの読み書きと削除 |
| RDS | 名前が `ai-agent-` で始まる DB インスタンスと DB スナップショット | 起動・停止・再起動・変更・削除、スナップショットの作成と削除 |

作るときは、タグを付けるオプションを必ず指定してください。タグが無いと、AWS が作成を断ります。

```bash
# EC2: インスタンスと、一緒に作られる EBS ボリュームの両方にタグを付ける
aws ec2 run-instances ... \
  --tag-specifications \
    'ResourceType=instance,Tags=[{Key=CreatedBy,Value=ai-agent}]' \
    'ResourceType=volume,Tags=[{Key=CreatedBy,Value=ai-agent}]'

# S3: バケット名は ai-agent- で始める
aws s3api create-bucket --bucket ai-agent-<名前> ... \
  --create-bucket-configuration '{"LocationConstraint":"<リージョン>","Tags":[{"Key":"CreatedBy","Value":"ai-agent"}]}'
aws s3api put-bucket-abac --bucket ai-agent-<名前> --abac-status Status=Enabled

# RDS: DB インスタンスの名前は ai-agent- で始める
aws rds create-db-instance --db-instance-identifier ai-agent-<名前> ... \
  --tags Key=CreatedBy,Value=ai-agent
```

### AI ができないこと

- タグ `CreatedBy` を外す・別の値に書き換える。EC2・S3・RDS のタグを消す操作は、すべて拒否します
- 人が作ったリソースに `CreatedBy=ai-agent` を付けて、自分のものにする。EC2 は作るとき以外のタグ付けを拒否します。S3 と RDS は、タグを付けられるリソースを名前が `ai-agent-` で始まるものに限ります
- IAM の権限を広げる。ユーザー・ロール・ポリシーの作成と変更、ポリシーの付け外し、アクセスキーの作成、`iam:PassRole` など、IAM の書き込み系の操作をすべて拒否します
- S3 のバケットポリシーとパブリックアクセスブロックの設定を変える。AI が作ったバケットでも、外に公開される設定は人が行います

### S3 と RDS だけ名前の決まりがある理由

S3 と RDS は、作るときのタグ付けと、作ったあとのタグ付けを IAM の条件で区別できません。どちらも、タグを付けて作るときに、タグ付けの権限（`s3:TagResource`・`rds:AddTagsToResource`）を追加で確かめます。タグ付けの権限を名前で絞らないと、AI が人のバケットや DB に `CreatedBy=ai-agent` を付けて、変更や削除ができるようになってしまいます。EC2 には、作るときのタグ付けだけを見分ける条件キー `ec2:CreateAction` があるため、名前の決まりはありません。

### S3 では ABAC を有効にする

S3 の汎用バケットは、ABAC を有効にするまで `aws:ResourceTag` と `s3:BucketTag` の条件を評価しません。そのため、AI がバケットを作ったあと、`put-bucket-abac` で ABAC を有効にするまでは、そのバケットの中身も設定も変えられません。ABAC を有効にすると、`PutBucketTagging` でタグを変えられなくなり、`TagResource` と `UntagResource` を使うことになります。

## プロファイルの分け方

| プロファイル | 付けるポリシー | 誰がいつ使うか |
|---|---|---|
| 読み取り用（AI の既定） | `ViewOnlyAccess` と `ai-readonly-additions.json` | AI がいつも使います |
| AI の作業用（必要なときだけ） | 上の2つと `ai-own-resources-only.json` | AI に作る作業を任せるとき、利用者が指定します |
| 変更用（人） | 人の作業に必要な権限 | 利用者が自分でログインして使います。AI には使わせません |

AI の既定のプロファイルを読み取り用にしておくと、AI が別のプロファイルを指定しない限り、変更は断られます。aws-account-guard は、AI が自分でプロファイルを切り替えないよう指示しています。

## 付け方

`<アカウントID>` などの値は、自分の環境のものに置き換えてください。ポリシーの JSON にはアカウント ID を書いていないので、そのまま使えます。

### IAM Identity Center を使っている場合

1. IAM Identity Center のコンソールで、許可セットを作ります。
2. AWS 管理ポリシーに `ViewOnlyAccess` を選びます。
3. インラインポリシーに `ai-readonly-additions.json` の中身を貼ります。AI の作業用の許可セットでは、`ai-own-resources-only.json` の `Statement` の中身を同じインラインポリシーの `Statement` に足して、1つにまとめます。
4. 許可セットを、AI に使わせるアカウントと自分のユーザーに割り当てます。
5. `aws configure sso` でプロファイルを作り、`aws sso login --profile <プロファイル名>` でログインします。

### IAM ロールに付ける場合（CLI）

ポリシーを作る・付けるのは IAM の変更です。AI ではなく、利用者が変更用のプロファイルで実行してください。

```bash
# カスタマー管理ポリシーを作る
aws iam create-policy --policy-name ai-readonly-additions \
  --policy-document file://policies/iam/ai-readonly-additions.json
aws iam create-policy --policy-name ai-own-resources-only \
  --policy-document file://policies/iam/ai-own-resources-only.json

# AI に使わせるロールに付ける
aws iam attach-role-policy --role-name <ロール名> \
  --policy-arn arn:aws:iam::aws:policy/job-function/ViewOnlyAccess
aws iam attach-role-policy --role-name <ロール名> \
  --policy-arn arn:aws:iam::<アカウントID>:policy/ai-readonly-additions
```

付けたあとは、`aws iam simulate-principal-policy` か、コンソールの IAM ポリシーシミュレーターで、作成と削除が断られることを確かめてください。

### コンソールで付ける場合

1. IAM コンソールの「ポリシー」で「ポリシーの作成」を選び、JSON の画面に雛形の中身を貼って保存します。
2. 「ロール」で AI に使わせるロールを開き、「許可を追加」から `ViewOnlyAccess` と、手順 1 で作ったポリシーを付けます。

## 効かない範囲

- **タグでの制御は、サービスと操作ごとに効くかどうかが違います。** この雛形は EC2・S3・RDS の、下の確かめた表にある操作だけを扱います。ほかのサービスを足すときは、Service Authorization Reference でその操作に `aws:RequestTag`・`aws:ResourceTag` が載っているかを確かめてください
- 雛形で実際にリソースを作って試してはいません。手元の評価ツールで場面ごとに判定を確かめただけです。確かめた場面と、確かめられなかったことは、下の「雛形を確かめた方法」にあります。付けたあと、検証用のアカウントで作成と削除を一度試してください
- `kms:DescribeKey` は、キーポリシーが IAM のポリシーに権限を任せているキーだけで許可されます。既定のキーポリシーはこの形です。キーポリシーを書き換えたキーでは、`ai-readonly-additions.json` を付けても断られることがあります
- 許可していない操作は、AWS が断ります。たとえば、スナップショットからの EBS ボリュームの作成、IAM ロールを付けた EC2 の起動（`iam:PassRole` を拒否しているため）、Aurora、Elastic IP、NAT Gateway は断られます。必要なら、利用者が自分で作るか、雛形に文を足してください
- AI が作ったものの中では、AI は何でも変えられます。たとえば、AI が作ったセキュリティグループで、SSH をインターネット全体に開くことは止められません
- RDS を初めて使うアカウントでは、サービスにリンクされたロールが要ることがあります。このポリシーは `iam:CreateServiceLinkedRole` も拒否するため、そのときは利用者が先に作ってください
- 同じプロファイルにほかのポリシーで広い権限が付いていると、そちらの許可で操作が通ります。この雛形の Deny の文（タグの削除・IAM の変更）は、ほかのポリシーより優先されます
- 料金の上限はかけられません。AI が作れるインスタンスの種類やサイズは絞っていないため、AWS Budgets の通知と一緒に使ってください
- AWS の中国リージョンと GovCloud では、ARN の `arn:aws:` を `arn:aws-cn:`・`arn:aws-us-gov:` に置き換える必要があります

## 雛形を確かめた方法

`tests/check_iam_policies.py` で、ポリシーの JSON の形と、使っているアクション・条件キーが AWS の公式の Service Reference に載っているかを確かめられます。AWS のアカウントには接続せず、認証の要らない公開データだけを使います。

```bash
python3 tests/check_iam_policies.py --sar-dir /tmp/aws-service-reference --download --markdown
```

最後に `問題なし` と出れば、すべてのアクションが実在し、条件キーがその操作で使えるものとして載っています。
