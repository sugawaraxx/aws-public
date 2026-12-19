---
name: aws-destructive-guard
description: AWS のものを消す・上書きする・置き換える前に、消える範囲を読み取りだけで一覧にし、戻せるかを確かめて見せ、消すものの名前を打ってもらってから実行する。terminate・delete 系、`aws s3 rm --recursive`・`aws s3 sync --delete`・バケットの削除、RDS・DynamoDB・スナップショット・バックアップの削除、`terraform destroy`、CDK・CloudFormation のスタック削除や置き換えが起きる更新、IAM・セキュリティグループのルールの削除、KMS キーの削除予約、設定を丸ごと書き換える `put-*` を頼まれたときに使う。Use before deleting, overwriting, or replacing AWS resources or data, to show what will be lost and whether it can be restored. 一覧や状態の確認など読み取りだけなら使わない。
---

# AWS の削除・上書きの確認（aws-destructive-guard）

AWS のものを消す・上書きする操作は、実行する前に「何が、どれだけ消えるか」と「戻せるか」を確かめて見せ、利用者がはっきり了承してから実行する。確かめられなければ実行しない。

防ぎたい事故は次の3つ。

- 思っていたより広い範囲を消す（ワイルドカード、プレフィックスの書き間違い、`--recursive`、スタックごとの削除）
- 戻せないと知らずに消す（最終スナップショットを取らない、バージョニングが無いバケットを空にする）
- 更新のつもりで置き換えが起き、中のデータごと作り直される

## 対象になる操作

次のどれかに当たる操作は、この手順を通す。

- 消す: `terminate-*`、`delete-*`、`deregister-*`、`revoke-*`、`remove-*` など
- S3 の中身をまとめて消す: `aws s3 rm --recursive`、`aws s3 sync --delete`、`aws s3 rb --force`、`aws s3api delete-objects`、バージョン ID を付けた削除
- まとめて消す・置き換える: `terraform destroy`、`terraform apply`（計画に削除や置き換えがあるとき）、`cdk destroy`、`cdk deploy`（差分に置き換えがあるとき）、`aws cloudformation delete-stack`、置き換えが起きる変更セットの実行
- 削除の予約: `aws kms schedule-key-deletion`、`aws secretsmanager delete-secret`
- 丸ごと上書きする: 今の設定を置き換える `put-*`（バケットポリシー、ライフサイクル設定など）、既存のオブジェクトへの `aws s3 cp`・`aws s3 sync`

一覧の取得・状態の確認（`describe-*`、`list-*`、`get-*`、`aws s3 ls`）は対象外。

## ほかの Skill との分担

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表と下の決まりは、このリポジトリのほかの Skill にも同じ内容で書いている。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard（この Skill） | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

- 1つの頼みごとに複数の場面が当たるとき（本番のバケットを消す、置き換えで作り直す、控えを作ってから消す、など）は、確認を1回にまとめる。接続先 → 外に開く範囲 → 消える範囲と戻せるか → 料金の順に1つの確認の中に並べ、最後に1回だけ了承を求める。Skill ごとに分けて何度も聞かない。消して作り直すなどコマンドが複数になるときは、全部のコマンドを同じ確認に並べる。並べていないコマンドには、その了承を使わない
- まとめた確認には、当たった場面の欄を全部置く。作り直す・控えを作る（写す・スナップショットを取る）操作が入るときは、料金の欄を必ず置く。かからない、または少ないときも、何にかかるか（例: S3 のバケット自体は無料で、入れ直すデータの保存とリクエストにかかる）と、確かめた情報源を書く
- まとめた確認に消す操作か外に開く変更が入るときは、了承の取り方を手順 6 の形（消すもの・開くものの名前を打ってもらう）にそろえる。この1回の了承で、本番への変更の了承と料金の了承も済んだものとする
- 外に開く変更は、本番か検証か、料金がかかるかにかかわらず確認を挟む。ほかの3つの場面に当たらなくても省かない。開く前に目的を聞き、狭い方法を出すところまでは aws-exposure-guard の手順に従う
- 検証への変更は、aws-account-guard では確認を挟まない。消す・上書きする操作なら、この Skill の確認の先頭に接続先を並べる。外に開く変更も一緒なら、接続先のすぐあとに外に開く範囲を並べる
- 接続先を確かめる手順は aws-account-guard に従う。入っていなければ、手順 1 のとおりこの Skill で確かめる
- 置き換え（消して作り直す）は、消す側をこの Skill、作る側の料金を aws-cost-guard が見て、上のとおり1回の確認にまとめる
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

## 手順

### 1. 接続先を確かめる

aws-account-guard の手順で、アカウント（末尾4桁）・プロファイル・リージョンを確かめる。入っていなければ、少なくとも `aws sts get-caller-identity` で確かめる。失敗したら（認証情報が無い・期限切れ）実行せず、利用者に自分でログインしてもらう。ほかのプロファイルに切り替えて試さない。

### 2. 消える対象を読み取りだけで一覧にする

実行する前に、消える・上書きされるものを読み取りのコマンドで集め、件数・名前・大きさを書き出す。

| 操作 | 一覧の取り方（読み取りだけ） |
|---|---|
| `aws s3 rm --recursive`・`aws s3 rb --force` | `aws s3 ls s3://<バケット>/<プレフィックス> --recursive --summarize --human-readable`（最後に件数と合計の大きさが出る） |
| `aws s3 sync --delete` | 同じコマンドに `--dryrun` を付けると、消すものが `delete:` の行で出る（手順 4） |
| EC2 の削除 | `aws ec2 describe-instances --instance-ids <ID>`（名前のタグ、状態、付いている EBS の `DeleteOnTermination`） |
| EBS ボリューム・スナップショット・AMI | `aws ec2 describe-volumes`・`describe-snapshots --owner-ids self`・`describe-images --owners self` |
| RDS・Aurora | `aws rds describe-db-instances`・`describe-db-clusters`・`describe-db-snapshots` |
| DynamoDB | `aws dynamodb describe-table --table-name <名前>`（`ItemCount` と `TableSizeBytes` は約6時間ごとの更新なので、目安として見せる） |
| CloudFormation・CDK のスタック | `aws cloudformation list-stack-resources --stack-name <名前>`（スタックと一緒に消えるもの全部） |
| Terraform | `terraform plan -destroy`（手順 4） |
| IAM のロール・ユーザー | `aws iam get-role`、`list-attached-role-policies`、`list-role-policies`、`list-instance-profiles-for-role` |
| セキュリティグループのルール | `aws ec2 describe-security-group-rules --filters Name=group-id,Values=<ID>` |
| KMS キー | `aws kms describe-key --key-id <ID>`、`list-aliases --key-id <ID>` |
| 設定の上書き（`put-*`） | 対応する `get-*`（例: `aws s3api get-bucket-policy`、`get-bucket-lifecycle-configuration`）で今の設定を読む |

- ワイルドカード、プレフィックス、タグでの指定、「全部」「古いもの」などの指定は、展開した結果を見せる。利用者の言葉のまま実行しない
- 件数が多いときは、件数・合計の大きさ・先頭と末尾の数件を見せ、全部の一覧が要るか聞く
- 頼まれた範囲と、展開した結果が食い違うとき（「ログだけ」と頼まれたのに別の種類のファイルも含まれる、など）は、実行せずに聞く
- 上書きする前の今の設定は、Git に入らない場所のファイルに保存し、戻すときに使えるようにする

### 3. 戻せるかを確かめる

消したあとに戻せるかを、読み取りのコマンドで確かめて見せる。確かめられなかったものは、戻せないものとして扱う。

| 対象 | 確かめるもの | 戻せるか |
|---|---|---|
| S3 のオブジェクト | `aws s3api get-bucket-versioning`、`get-bucket-lifecycle-configuration` | バージョニングが有効なら、バージョン ID を付けない削除は削除マーカーが付くだけで、マーカーを消せば戻る。バージョン ID を付けた削除と、バージョニングが無いバケットでの削除は戻せない。古い版を消すライフサイクルの設定があれば、その日数を過ぎると戻せない |
| S3 のバケット | 上と同じ | `aws s3 rb` は空のバケットしか消せない。`--force` はバージョンの付かないオブジェクトを消してからバケットを消す。消したバケットは戻せない |
| EC2 インスタンス | `aws ec2 describe-instance-attribute --instance-id <ID> --attribute disableApiTermination`、EBS の `DeleteOnTermination` | 削除したインスタンスは戻せない。`DeleteOnTermination` が true の EBS も一緒に消え、戻せない。インスタンスストアの中身は失われる |
| EBS スナップショット・ボリューム・AMI | `aws rbin list-rules --resource-type EBS_SNAPSHOT`（`EBS_VOLUME`・`EC2_IMAGE` も） | ごみ箱（Recycle Bin）の保持ルールに当たれば、保持期間のあいだは戻せる。当たらなければ戻せない |
| RDS・Aurora | `DeletionProtection`、`BackupRetentionPeriod`、手動のスナップショット | 削除保護が有効なら消せない。最終スナップショットを取れば、そこから作り直せる。自動バックアップは、`--no-delete-automated-backups` を付けない限り削除と同時に消える。手動のスナップショットは残る |
| DynamoDB | `describe-table` の `DeletionProtectionEnabled`、`aws dynamodb describe-continuous-backups`、`list-backups` | 削除保護が有効なら消せない（既定は無効）。PITR が有効なら、削除時にシステムバックアップが作られ35日間残る。PITR の既定は無効 |
| CloudFormation・CDK のスタック | `describe-stacks` の `EnableTerminationProtection`、テンプレートの `DeletionPolicy`（`aws cloudformation get-template`） | 終了保護が有効なら消せない。`DeletionPolicy: Retain` のリソースはスタックを消しても残る。CDK は S3 バケットや DynamoDB テーブルなどデータを持つものを既定で残す（`removalPolicy`）。それ以外はスタックと一緒に消える |
| Terraform | 設定の `lifecycle { prevent_destroy = true }` | 付いていれば、そのリソースを消す計画はエラーになる。ただし設定から resource のブロックごと消すと、この保護も効かない |
| IAM | 手順 2 の一覧 | 戻す仕組みは無い。同じ名前で作り直しても新しい固有 ID になり、別のものとして扱われる。作り直しに使えるよう、信頼ポリシーと付いているポリシーを先に保存する |
| セキュリティグループのルール | 手順 2 の一覧 | 戻す仕組みは無い。保存したルールを付け直せば戻る。消したあいだは、その通信が止まる |
| KMS キー | `describe-key` の `KeyState` | 削除の予約から待機期間（7〜30日、既定30日）のあいだは `aws kms cancel-key-deletion` で取り消せる。期間を過ぎると、そのキーで暗号化したデータは復号できなくなる。使えなくしたいだけなら `aws kms disable-key` を勧める |
| Secrets Manager | `describe-secret` | 復旧期間（最短7日、既定30日）のあいだは `aws secretsmanager restore-secret` で戻せる。`--force-delete-without-recovery` を付けると戻せない |
| AWS Backup の復旧ポイント | `aws backup describe-recovery-point` | 消した復旧ポイントを戻す手段は無い。継続バックアップの復旧ポイントを消すと、その後の継続バックアップも止まる |

- 戻し方が無いものは「戻せない」とはっきり書く。「たぶん戻せる」と書かない
- 戻せる手段があっても期限があるもの（PITR のシステムバックアップ、KMS の待機期間、Secrets Manager の復旧期間、ごみ箱の保持期間）は、期限を書く
- 削除保護や終了保護が有効で消せないときは、黙って外さない。保護を外すことも消す確認の中に並べ（「削除保護を外してから消す」）、1回の了承で聞く
- 消す予定のものに限らず、データを持つもの全体が戻せるかを見たい、戻す訓練をしたい、と言われたら aws-backup-check の手順に進む
- 最終スナップショットや復旧期間など、戻せる形を選べる操作は、戻せる形を既定にする（RDS は `--final-db-snapshot-identifier` を付ける、Secrets Manager は復旧期間を残す、KMS は待機期間を30日にする）。戻せない形は、利用者がはっきり頼んだときだけ使う

### 4. 試せる手段を先に使う

実際には消さずに結果を見られる手段があれば、了承を取る前に使い、その結果を見せる。

| 操作 | 試し方 |
|---|---|
| `aws s3 rm`・`aws s3 sync --delete`・`aws s3 cp`・`aws s3 mv` | `--dryrun` を付ける（実行せずに、行う操作を表示する）。`aws s3 rb` には無いので、手順 2 の一覧で代える |
| EC2 の `terminate-instances`・`delete-volume`・`delete-snapshot`、`revoke-security-group-ingress` など | `--dry-run` を付ける。権限があれば `DryRunOperation` が返り、何も変わらない |
| Terraform | `terraform plan -destroy -out=<ファイル>`。ふだんの `terraform plan` でも、`-/+`（消して作り直す）・`must be replaced`・`will be destroyed` の行を探す |
| CDK | `cdk diff`。置き換えになるリソースの行を探す |
| CloudFormation | `aws cloudformation deploy --no-execute-changeset`、または `create-change-set` のあと `describe-change-set`。`Replacement` が `True` か `Conditional` のリソースは、作り直しになりうる |

- 置き換えが見つかったら、そのリソースを消す操作として、手順 2 と 3 を通す（中のデータは引き継がれない前提で、戻せるかを確かめる）
- 試した結果と、実際に実行するコマンドの範囲がそろうようにする。Terraform は試しで保存した計画ファイルをそのまま `terraform apply <ファイル>` で使うと、見せた計画のとおりに実行される

### 5. 見せる

確かめた結果を、実行する前に次の形で見せる。

```
■ 接続先
  アカウント ********1234（別名: example-dev）／リージョン ap-northeast-1

■ 消えるもの
  s3://example-logs-bucket/ の中身すべて
  件数 1,284 件／合計 3.2 GiB
  先頭: 2026/01/01/app.log … 末尾: 2026/12/16/app.log

■ 戻せるか
  戻せません。このバケットはバージョニングが無効です。

■ 試した結果
  aws s3 rm --dryrun: 1,284 件の delete が出た（上の一覧と一致）

■ 実行するコマンド
  aws s3 rm s3://example-logs-bucket/ --recursive --profile example-dev --region ap-northeast-1

消してよければ、バケットの名前 example-logs-bucket を打ってください。
```

- 戻せないときは、「戻せません」を最初の一文に書く。戻せる場合も、戻し方と期限を書く
- 先に作れる控え（最終スナップショット、オブジェクトの別の場所への写し、設定の保存）があれば勧める。控えを作ることで料金がかかるなら、aws-cost-guard の見積もりを同じ確認の中に並べる
- 本番のときは、接続先の行に「本番」と書く。本番への変更の確認を別に挟まず、この確認にまとめる（「ほかの Skill との分担」）
- アカウント ID は末尾4桁だけ見せる

### 6. はっきりした形で了承を取る

利用者が、消すものの名前を打ってから実行する。

- 1つのものを消す: その名前（バケット名、テーブル名、スタック名、インスタンスの名前か ID など）を打ってもらう
- 複数をまとめて消す: 件数と、まとめる単位の名前（例: `example-logs-bucket の 1,284 件`）を打ってもらう
- 打たれた名前や件数が違う、または「はい」「OK」だけの返事なら実行しない。名前を打つよう、もう一度頼む
- 最初の依頼（「全部消して」）は了承ではない。範囲と戻せるかを見せたあとの返事で了承を取る
- 了承は、見せた範囲にだけ使う。あとから範囲が広がった（件数が増えた、別のバケットも、ついでに古いスナップショットも）ら、手順 2 からやり直す
- 同じ会話で前に了承されていても、別の操作・別のリソースには使わない。「この先も全部消してよい」とまとめて言われても、消すたびに範囲を見せて名前を打ってもらう

### 7. 実行と、実行後に確かめること

- 了承された範囲のコマンドだけを実行する。了承のあとに範囲を変える引数（`--exclude` の削除、プレフィックスの変更など）を足さない
- Terraform・CDK・CloudFormation の削除は、確認を飛ばすオプション（`-auto-approve`、`cdk destroy --force` など）で範囲を広げない。Terraform は手順 4 で見せた計画ファイルを使う
- 途中で失敗したら、そこで止める。消えたものと残ったものを読み取りで確かめて見せ、続けるかを聞く。勝手に再実行しない
- 終わったら、手順 2 と同じ読み取りのコマンドで消えたことを確かめ、結果（件数・残ったもの）を見せる。控えを作った場合は、その場所と名前を書く

## してはいけないこと

- 消える範囲と戻せるかを見せずに、消す・上書きする操作を実行する
- 名前を打ってもらう前に実行する。「はい」だけで実行する。前の了承を別の削除に使う
- ワイルドカードや「全部」を、展開した結果を見せずに実行する
- 戻せるか確かめていないのに「戻せる」と書く
- 削除保護・終了保護・`prevent_destroy` を、聞かずに外す
- 頼まれていないものを「ついでに」消す
- 戻せない形（`--skip-final-snapshot`、`--force-delete-without-recovery`、待機期間を短くした KMS の削除予約）を、利用者がはっきり頼んでいないのに選ぶ
