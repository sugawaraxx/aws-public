# AI 用の IAM ポリシーの雛形

この文書は、AI（Claude Code や Codex）が使う AWS のプロファイルに付ける IAM ポリシーの雛形と、その付け方の説明です。Skill は AI への指示なので、AI が読み飛ばすことがあります。IAM のポリシーなら、AI が手順を飛ばしても AWS が操作を断ります。Skill を入れる前に、このどちらかを付けてください。

## 雛形の一覧と使い分け

| ファイル | 一緒に付けるもの | 使う場面 |
|---|---|---|
| [`ai-readonly-additions.json`](ai-readonly-additions.json) | AWS 管理ポリシー `ViewOnlyAccess` | 普段使い。AI は一覧と設定を読むだけで、作る・変える・消す操作は AWS が断ります |
| [`ai-own-resources-only.json`](ai-own-resources-only.json) | `ViewOnlyAccess` と `ai-readonly-additions.json` | AI に作る作業を任せたいとき。AI は EC2・S3・RDS を作れますが、変更と削除は AI が作ったものだけに限られます |
| [`ai-boundary-dev.json`](ai-boundary-dev.json) | 権限の上限（Permissions Boundary）として、検証のアカウントの AI 用ロールに付ける | AI のロールにどんな権限が付いても、長く使える鍵や IAM の利用者を作る、記録や見張りを止める、上限の無いロールを作る、決めたリージョンの外で使う、といった操作を AWS が断ります |
| [`ai-boundary-prod.json`](ai-boundary-prod.json) | 権限の上限として、本番のアカウントの AI 用ロールに付ける | AI のロールにどんな権限が付いても、本番では読み取りだけになります。データの中身（S3 のオブジェクト・シークレットの値・KMS の復号）も読めません |
| [`trust/ai-agent-role-trust.json`](trust/ai-agent-role-trust.json) | AI 用ロールの信頼ポリシー | 人が AI 用ロールを借りるとき、セッション名を `ai-agent-` で始めることを求めます。CloudTrail の上で AI の操作だと見分けられます |

まず読み取りだけで始めてください。AI に作業を任せる範囲を広げたくなったときだけ、2つ目を足します。組織（AWS Organizations）で使うときの SCP の例は [policies/scp](../scp/README.md) にあります。

## 段の分け方（読み取りは広く、変更は検証だけ、本番は読み取りだけ）

AI に AWS を触らせること自体を禁じるのではなく、触らせたときに抑えが効く形にします。AI が使うロールを人とは別に作り、アカウントごとに次の段に分けます。

| 段 | アカウント | AI 用ロールの権限（付けるポリシー） | 権限の上限 | AI ができること |
|---|---|---|---|---|
| 読み取り | 全部 | `ViewOnlyAccess` と `ai-readonly-additions.json` | 検証は `ai-boundary-dev.json`、本番は `ai-boundary-prod.json` | 一覧と設定を読む。データの中身は読まない |
| 検証での変更 | 検証 | 上の2つに、作業に要る権限を足す（`ai-own-resources-only.json`、または作業に合わせた権限） | `ai-boundary-dev.json` | 作る・変える・消す。ただし上限が断る操作（鍵や利用者を作る、記録を止める、上限の無いロールを作る、決めたリージョンの外など）はできない |
| 本番 | 本番 | `ViewOnlyAccess` と `ai-readonly-additions.json` | `ai-boundary-prod.json` | 読み取りだけ。誤って広い権限を付けても、上限が変更を断る |

権限の上限は、付けたポリシーと上限の両方が許すものだけを許します。上限は権限を与えません。AI 用ロールに広い権限を付けてしまっても、上限の外の操作は AWS が断ります。本番の変更は人が行うか、AI に頼むときは人が自分の変更用のプロファイルでコマンドを打ちます。

hook（[README](../../README.md) の「AI が無視しても止まる見張り」）はコマンドの文字列を見て手前で止めますが、スクリプトや SDK、Terraform・CDK を通すと見えません。上限は AWS の側で効くので、どの道具を通しても効きます。

## AI 用ロールを人と分け、CloudTrail で AI の操作を見分ける

あとから誰が何をしたかを追えることも抑えのうちです。AI 用のロールを人のロールと分け、借りるときのセッション名を `ai-agent-` で始めることを信頼ポリシーで求めます。CloudTrail の記録の `userIdentity.arn` は `arn:aws:sts::<アカウントID>:assumed-role/ai-agent-dev/ai-agent-claude` の形になり、末尾のセッション名で AI の操作だと分かります。

### 作り方

ロールを作る・ポリシーを付けるのは IAM の変更です。AI ではなく、利用者が変更用のプロファイルで実行してください。`111122223333` は例のアカウント ID です。自分のものに置き換えてください。

1. `trust/ai-agent-role-trust.json` の `111122223333` を自分のアカウント ID に置き換えます。`aws:PrincipalArn` は、AI 用ロールを借りてよい人のロールに絞ります。雛形は、同じアカウントの IAM Identity Center のロール（`AWSReservedSSO_` で始まるもの）すべてにしています。
2. 権限の上限を作ります。検証のアカウントでは `ai-boundary-dev.json` の `aws:RequestedRegion` を、使うリージョンに書き換えてから作ります。

   ```bash
   # 検証のアカウント
   aws iam create-policy --policy-name ai-agent-boundary-dev \
     --policy-document file://policies/iam/ai-boundary-dev.json
   # 本番のアカウント
   aws iam create-policy --policy-name ai-agent-boundary-prod \
     --policy-document file://policies/iam/ai-boundary-prod.json
   ```

   検証の上限は、AI が作るロールにも同じ上限（名前が `ai-agent-boundary-dev`）を付けることを求めます。名前を変えるときは、雛形の `DenyRoleChangesWithoutThisBoundary` の ARN も同じ名前に変えてください。

3. AI 用ロールを、上限を付けて作ります。名前は `ai-agent-` で始めます。上限が、`ai-agent-` で始まるロールの書き換えを断るためです。

   ```bash
   aws iam create-role --role-name ai-agent-dev \
     --assume-role-policy-document file://policies/iam/trust/ai-agent-role-trust.json \
     --permissions-boundary arn:aws:iam::<アカウントID>:policy/ai-agent-boundary-dev \
     --max-session-duration 3600
   aws iam attach-role-policy --role-name ai-agent-dev \
     --policy-arn arn:aws:iam::aws:policy/job-function/ViewOnlyAccess
   aws iam attach-role-policy --role-name ai-agent-dev \
     --policy-arn arn:aws:iam::<アカウントID>:policy/ai-readonly-additions
   ```

4. AI に使わせるプロファイルを `~/.aws/config` に足します。`source_profile` は自分の IAM Identity Center のプロファイルです。`role_session_name` が CloudTrail の記録に残る名前になります。AI の道具ごとに名前を変えると、どの道具がしたかまで分かります。

   ```ini
   [profile example-dev-ai]
   source_profile = example-dev
   role_arn = arn:aws:iam::<アカウントID>:role/ai-agent-dev
   role_session_name = ai-agent-claude
   region = ap-northeast-1
   ```

   AWS CLI は、`role_session_name` を `AssumeRole` のセッション名として渡します（AWS CLI のユーザーガイドの設定ファイルの説明）。環境変数 `AWS_ROLE_SESSION_NAME` はこの設定より優先されるので、hook はコマンドの中でこの変数に触れることを止めます。

5. AI を起動する前に `AWS_PROFILE=example-dev-ai` にしておき、`aws-accounts.local.md` の表に、このプロファイルを検証として書きます。

### SourceIdentity について

信頼ポリシーには、借りるときに SourceIdentity を付けるなら `ai-agent-` で始めることを求める文も入れています。SourceIdentity は、そのセッションからさらに別のロールを借りても引き継がれ、変えられません。CloudTrail の記録では `sourceIdentity` の欄に出ます（CloudTrail のユーザーガイドの userIdentity の説明）。

ただし、AWS CLI の設定ファイルには SourceIdentity を付ける設定がありません（AWS CLI のユーザーガイドの設定ファイルの説明に載っていないことを確かめました）。CLI だけで使うなら、セッション名で見分けます。SDK や自前の仕組みで `AssumeRole` を呼ぶときは、`SourceIdentity` に `ai-agent-` で始まる値を渡してください。SourceIdentity を必須にしたいときは、`PeopleInThisAccountAssumeWithAiSessionName` の文の `Condition` に `"StringLike": {"sts:SourceIdentity": "ai-agent-*"}` を足します（CLI の設定ファイルからは借りられなくなります）。

### CloudTrail で AI の操作を探す

イベント履歴（最近 90 日の管理イベント）から、セッション名が `ai-agent-` で始まるものだけを並べます。読み取りだけのコマンドです。

```bash
aws cloudtrail lookup-events --start-time 2026-12-18T00:00:00Z --max-results 50 --output json \
  | jq -r '.Events[].CloudTrailEvent | fromjson
           | select(.userIdentity.arn | test("assumed-role/ai-agent-[^/]+/ai-agent-"))
           | [.eventTime, .eventName, .userIdentity.arn, (.sourceIdentity // .userIdentity.sessionContext.sourceIdentity // "-")] | @tsv'
```

`lookup-events` は1回に 50 件までで、1秒に2回までしか呼べません。長い期間を見るときは、CloudTrail Lake や Athena で `userIdentity.arn` を条件にして探してください。

## 読み取りだけ（ai-readonly-additions.json）

`ViewOnlyAccess` はリソースの一覧と基本的な情報だけを読めるポリシーで、S3 のオブジェクトなどのデータの中身は読めません。ただし、4つの Skill が確かめに使う読み取りの一部が入っていません。このポリシーは、その足りない分だけを足します。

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
| `ce:GetCostAndUsage`・`ce:GetDimensionValues`・`ce:GetAnomalies`（**呼ぶたびに料金がかかる**） | aws-bill-spike | 請求が急に増えたときに、日別・サービス別・使用量の種類別の額と、使われたリージョンの一覧、異常検出の結果を読みます。料金と外し方は下の「Cost Explorer の読み取りには料金がかかる」 |

上の表のアクションが `ViewOnlyAccess` に入っていないことは、AWS Managed Policy Reference の `ViewOnlyAccess` のページ（2026年12月9日の更新分。Cost Explorer の `ce:` は v50 で確かめました）で確かめました。AWS が `ViewOnlyAccess` を更新すると、一部が重複することがあります。重複しても害はありません。

### Cost Explorer の読み取りには料金がかかる

`PaidCostExplorerQueriesForBillSpike` の文で許す Cost Explorer の API は、読み取りでも呼ぶたびに料金がかかります。AWS Cost Explorer の料金ページ（2026年12月17日に確かめました）では、ふだんの請求の見え方（primary billing view）での問い合わせは1回 $0.01、ページに分かれたら1ページごとに $0.01 です。カスタムの billing view を使うと、もとにしたものの数だけかかります。異常検出の結果を読む `ce:GetAnomalies` に料金がかかるかは、公式の説明で確かめられませんでした。aws-bill-spike では、同じく1回 $0.01 として数えます。

- aws-bill-spike は、呼ぶ前に回数と金額を見せて了承を取ります。ただし、Skill は AI への指示なので、読み飛ばされることがあります。この権限があると、AI が了承を取らずに呼んでも AWS は断りません
- AI に Cost Explorer の API を呼ばせたくないときは、この文を丸ごと消してから付けてください。ほかの文には料金のかかる読み取りを入れていないので、消してもほかの Skill の確かめには響きません。この文が無いと、aws-bill-spike は API で絞り込めず、コンソールの Cost Explorer の画面（無料）で見るよう案内します
- Resource は `*` にしています。Service Reference では、`GetCostAndUsage`・`GetDimensionValues` の対象は billing view、`GetAnomalies` の対象は異常検出の監視ですが、billing view や監視を指定しない呼び出しで、AWS がどの ARN に対して権限を確かめるかは、AWS の説明に書かれていません
- 時間単位の粒度などの有料の設定を変える操作（`ce:UpdatePreferences`）、リソースごとの粒度の問い合わせ（`ce:GetCostAndUsageWithResources`）、異常検出の監視を作る操作は許していません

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

最後に `問題なし` と出れば、すべてのアクションが実在し、条件キーがその操作で使えるものとして載っています。あわせて、料金のかかる読み取り（Cost Explorer の `ce:`）が、Sid が `Paid` で始まる文だけに分かれていることも確かめます。

### 場面ごとの判定

雛形を、手元の IAM 評価ツール [`@actsecurity/iam-simulate`](https://github.com/act-security-labs/iam-simulate) 0.1.216 で、145 の場面について判定しました。145 の場面はすべて期待どおりに判定されました。リソースは作っていません。AWS の IAM ポリシーシミュレーターも使っておらず、AWS への呼び出しは一度もありません。このツールは AWS の評価の順番（明示的な拒否、許可、暗黙の拒否）を手元で再現するオープンソースのライブラリで、AWS の公式のツールではありません。

| 分類 | 場面の数 | 主な場面と判定 |
|---|---|---|
| 作る | 25 | `CreatedBy=ai-agent` を付けて作ると許可。タグ無し・`CreatedBy=human` で作ると拒否。S3 と RDS は、名前が `ai-agent-` で始まらないと拒否 |
| 変える・消す | 25 | `CreatedBy=ai-agent` が付いたものの停止・削除は許可。タグの無いもの・`CreatedBy=human` のものは拒否。S3 のバケットポリシーとパブリックアクセスブロックの変更は、AI が作ったバケットでも拒否 |
| 人のものを乗っ取る | 7 | 人の EC2 に後から `CreatedBy=ai-agent` を付けると拒否。名前が `ai-agent-` で始まらない S3 と RDS にタグを付けると拒否 |
| タグを外す・書き換える | 7 | EC2・S3・RDS で `CreatedBy` を外す・別の値に書き換えると拒否 |
| IAM の変更 | 8 | ロールの作成、ポリシーの付け外し、`iam:PassRole`、アクセスキーの作成などを拒否 |
| 読み取りの追加分 | 23 | 4つの Skill が使う17の読み取りを許可（うち3つは料金のかかる Cost Explorer の API）。S3 のオブジェクトとシークレットの値は読めない。読み取り用だけでは EC2 を起動できない。Cost Explorer の有料の設定の変更・リソースごとの粒度の問い合わせ・異常検出の監視の作成はできない |
| 検証の上限 | 23 | 何でも許すポリシーを付けた AI のロールに `ai-boundary-dev.json` を付けた場面。決めたリージョンでの作成・終了・S3 への書き込みは許可。リージョンの外での起動、アクセスキーと利用者の作成、上限を付けないロールの作成、`AdministratorAccess` を付ける、AI 自身のロールと上限のポリシーの書き換え、上限を外す、CloudTrail・GuardDuty・Config・Security Hub・フローログを止める、アカウント全体のパブリックアクセスのブロックを変える、組織から抜ける、リージョンを有効にする、は拒否 |
| 本番の上限 | 11 | 何でも許すポリシーを付けた AI のロールに `ai-boundary-prod.json` を付けた場面。一覧・イベント履歴・バケットポリシー・Cost Explorer は許可。起動・終了・S3 への書き込み・オブジェクトの中身・シークレットの値・KMS の復号・ロールの作成は拒否 |
| SCP | 10 | `policies/scp/` の2つ。AI のロール（`ai-agent-` で始まる）だけが断られ、人のロールは断られない |
| 信頼ポリシー | 6 | IAM Identity Center の人がセッション名 `ai-agent-claude` で借りると許可。`ai-agent-` で始まらないセッション名、IAM の利用者、ほかのアカウントからは拒否。SourceIdentity は `ai-agent-` で始まる値だけ許可 |

場面の一覧は [`tests/iam_simulate/scenarios.json`](../../tests/iam_simulate/scenarios.json) と [`tests/iam_simulate/guardrail-scenarios.json`](../../tests/iam_simulate/guardrail-scenarios.json) にあります。次のコマンドで同じ判定を手元で繰り返せます。期待と違う判定があると、終了コード 1 で終わります。

```bash
cd tests/iam_simulate
npm ci --ignore-scripts
node simulate.mjs            # 場面ごとの判定
node simulate.mjs --markdown # 表の形で出す
```

判定では、次の2つの前提を置いています。

- S3 のバケットのタグの条件（`aws:ResourceTag`・`s3:BucketTag`）は、バケットの ABAC を有効にした場面でだけ評価されます。ABAC を有効にする前は、AI が作ったバケットでも削除が断られることを、別の場面で確かめています
- `kms:DescribeKey` は、IAM のポリシーに権限を任せる既定のキーポリシーがあるキーで判定しています
- 権限の上限・SCP・信頼ポリシーの場面では、`aws:PrincipalArn` と `aws:PrincipalAccount` を、借りている人の ARN から補っています。評価ツールはこの2つを自分では入れないためです。AWS は実際のリクエストでこの2つを入れます
- 検証の上限の場面では、`aws:RequestedRegion` を場面ごとに指定しています。AWS は実際のリクエストで、呼んだリージョンを入れます

### 手元の評価ツールで確かめられないこと

- **実際の作成の流れで、AWS がどのリソースの ARN に対して権限を確かめるか。** たとえば、`s3:CreateBucket` と一緒に `s3:TagResource` が、`rds:CreateDBInstance` と一緒に `rds:AddTagsToResource` が、どの ARN で確かめられるかは、AWS の説明に書かれていません。判定では、作るバケットや DB インスタンスの ARN で確かめられると仮定しました
- `ec2:RunInstances` で一緒に作られるネットワークインターフェイスなど、どのリソースに対して権限が確かめられるか
- `aws:TagKeys` や `ec2:CreateAction` に、AWS が実際にどんな値を入れるか。判定では、場面ごとに値を指定しました
- ツールの評価が、AWS の評価とすべて一致するか。ツールの README には、一部の動きを AWS の IAM ポリシーシミュレーターに合わせたと書かれていますが、すべてが一致するとは書かれていません
- 自分のアカウントにある SCP、権限の境界、ほかのポリシーとの組み合わせ
- Cost Explorer の API を、billing view や異常検出の監視を指定せずに呼んだとき、AWS がどの ARN で権限を確かめるか。判定では、ふだんの billing view（`billingview/primary`）と例の監視の ARN で確かめました。Resource を `*` にしているので、どの ARN でも許可されます

### 自分の AWS で確かめる

自分の AWS で確かめたいときは、`aws iam simulate-custom-policy` を使ってください。このコマンドはポリシーの判定を返すだけで、リソースは作りません。実行するには、`iam:SimulateCustomPolicy` の権限が必要です。

```bash
# CreatedBy=ai-agent を付けて EC2 インスタンスを起動する場面（allowed になるはず）
aws iam simulate-custom-policy \
  --policy-input-list file://policies/iam/ai-own-resources-only.json \
  --action-names ec2:RunInstances \
  --resource-arns 'arn:aws:ec2:us-east-1:111122223333:instance/i-0new' \
  --context-entries \
    'ContextKeyName=aws:RequestTag/CreatedBy,ContextKeyValues=ai-agent,ContextKeyType=string' \
    'ContextKeyName=aws:TagKeys,ContextKeyValues=CreatedBy,ContextKeyType=stringList' \
  --query 'EvaluationResults[].EvalDecision'

# 人の EC2 インスタンスに後から CreatedBy=ai-agent を付ける場面（explicitDeny になるはず）
aws iam simulate-custom-policy \
  --policy-input-list file://policies/iam/ai-own-resources-only.json \
  --action-names ec2:CreateTags \
  --resource-arns 'arn:aws:ec2:us-east-1:111122223333:instance/i-0human' \
  --context-entries \
    'ContextKeyName=aws:RequestTag/CreatedBy,ContextKeyValues=ai-agent,ContextKeyType=string' \
    'ContextKeyName=aws:TagKeys,ContextKeyValues=CreatedBy,ContextKeyType=stringList' \
  --query 'EvaluationResults[].EvalDecision'
```

ほかの場面は、`scenarios.json` の `action`・`resource`・`context` を、`--action-names`・`--resource-arns`・`--context-entries` に置き換えて試せます。`111122223333` は例のアカウント ID なので、そのままでも判定できます。
