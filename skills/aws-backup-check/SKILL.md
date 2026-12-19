---
name: aws-backup-check
description: データを持つ AWS のもの（RDS・Aurora・DynamoDB・S3・EBS・AWS Backup で守っているもの）について、壊れたり消えたりしたときに戻せるかを読み取りだけで確かめ、「何が・どの時点まで・どれくらいの時間で戻せそうか」と「戻せないもの」に分けて見せる。自動バックアップと保持期間、PITR の戻せる最も古い時点と新しい時点、手動のスナップショット、AWS Backup の計画と復旧ポイント、S3 のバージョニングとレプリケーション、暗号化の KMS キー、別リージョン・別アカウントへの写しを見る。戻す訓練を頼まれたら、本番とは別の名前・外から届かない場所に戻し、照らし合わせる値と戻すのにかかった時間を残し、片付けまでの手順を出す。「壊れたら戻せる？」「バックアップは大丈夫？」「どこまで戻せる？」「戻す訓練をしたい」「復元を試したい」と言われたときに使う。Use to check read-only whether AWS data can actually be restored, and to plan a restore drill into a separate, non-production copy. バックアップの設計そのもの（何日残すか、どこに写すか）は扱わない。1つのものを消す前の「戻せるか」は aws-destructive-guard で見る。
---

# データが戻せるかの確認と戻す訓練（aws-backup-check）

「バックアップは有効にしてある」と「壊れたときに戻せる」は別のことである。この Skill は、データを持つものについて、どの時点まで・どれくらいの時間で戻せそうかを読み取りだけで確かめて見せる。戻したことが無いものは、本番とは別の名前で実際に戻し、照らし合わせて、かかった時間を残す訓練の手順を出す。

防ぎたい事故は次の5つ。

- 自動バックアップが有効なだけで「戻せる」と思っていたが、保持期間が短く、壊れたことに気づいた時点ではもう戻せない
- DynamoDB の PITR が無効、S3 のバージョニングが無いなど、そもそも戻す手段が無いことに、壊れてから気づく
- バックアップを暗号化した KMS キーが無効・削除の予約中で、バックアップがあっても戻せない
- 写しが同じアカウント・同じリージョンにしか無く、アカウントの乗っ取りやリージョンの障害でまとめて失う
- 戻したことが無いので、戻すのに何時間かかるか、戻したものが正しいか、戻したあとに何を設定し直すかを、壊れたときに初めて知る

バックアップの設計そのもの（何日残すか、どこに写すか、どの頻度か）は扱わない。AWS 公式の Skill（ストレージ・データベース）が入っていれば、そちらに任せる。この Skill は、今の状態を確かめて見せることと、戻す訓練の手順だけを決める。

## 対象になる頼みごと

- 「うちのデータ、壊れたら戻せる？」「バックアップは大丈夫？」「どこまで戻せる？」
- 戻す訓練をしたい、復元を試したい、戻すのに何時間かかるか知りたい
- 本当に壊れて戻したい。手順 5〜7 は訓練と同じで、本番とは別の名前に戻して確かめる。違うのは、最後にアプリの接続先を戻したものへ切り替えることで、これは本番への変更として aws-account-guard の確認を通す

1つのものを名指しで「消して」と頼まれたときの「戻せるか」は、この Skill を通さず aws-destructive-guard の手順 3 で見る。

## ほかの Skill との分担

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表は、このリポジトリのほかの Skill と同じ。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

この Skill での当てはめ方は次のとおり。

- **確かめる（手順 1〜4）** は読み取りだけなので、確認を挟まない。調べるのは、利用者が決めたリージョンと、写しの行き先として見つかったリージョンだけにする。ほかのリージョンも回るときは、aws-cleanup の手順 2 と同じく、呼ぶ回数とかかる時間のめやすを見せて聞く
- **戻す訓練（手順 6）** は、戻したものが動いているあいだ料金がかかるので「料金がかかる操作」として扱う。aws-cost-guard の見積もりを確認に並べ、1回だけ了承を取る。本番のアカウントで戻すときは、接続先（本番であること）をその確認の先頭に並べ、本番への変更の確認を別に挟まない
- 戻す訓練は、本番のものを消さず・上書きせず・外に開かないので、了承は「はい」などのはっきりした返事でよい。本番と同じ名前に戻す、本番を上書きする、外から届く設定で戻す、のどれかが入るなら、それは訓練ではない。止まって聞き、進めるならその場面の Skill の形（名前を打ってもらう）にする
- **片付け（手順 8）** は消す操作なので、aws-destructive-guard の確認を通し、戻したものの名前を打ってもらう。訓練を始めるときの了承を、片付けに使わない
- **勧めること**（PITR を有効にする、保持期間を延ばす、別リージョンへ写す、など）は勧めるだけで、この Skill の中で実行しない。利用者が実行を頼んだら、料金がかかる変更として aws-cost-guard の確認を通し、本番なら aws-account-guard の確認と1回にまとめる
- 接続先を確かめる手順は aws-account-guard に従う。入っていなければ、少なくとも `aws sts get-caller-identity` で確かめる。アカウント ID は末尾4桁だけ見せ、コマンドの引数に書かない（ARN を渡す操作は、AWS が返した ARN をそのまま使う）
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

## 手順

### 1. 接続先と、調べる範囲を決める

aws-account-guard の手順で、アカウント（末尾4桁）・プロファイル・リージョン・本番か検証かを確かめる。認証情報が無い・期限切れなら、調べずに止まり、利用者に自分でログインしてもらう。ほかのプロファイルに切り替えて試さない。

次に、調べる範囲を利用者と決める。

- 種類: 下の手順 2 の表の全部を既定にする。利用者が絞ったら従う
- 名前: 「本番の DB だけ」などと言われたら、手順 2 の一覧から当てはまるものを見せて、これでよいか聞く
- どこまで戻したいか: 「何日前まで戻したいか」「何分前のデータまで失ってよいか」を聞く。決まっていなければ、聞いたうえで「決まっていない」と書き、手順 4 では今の状態だけを見せる

### 2. データを持つものを一覧にする

次の読み取りだけで、データを持つものを集める。

| 種類 | 一覧の取り方（読み取りだけ） |
|---|---|
| RDS（Aurora 以外） | `aws rds describe-db-instances`（Aurora のインスタンスは `Engine` が `aurora-` で始まるので、次の行で見る） |
| Aurora | `aws rds describe-db-clusters` |
| DynamoDB | `aws dynamodb list-tables` |
| S3 | `aws s3api list-buckets`。バケットのリージョンは `aws s3api get-bucket-location --bucket <名前>` |
| EBS | `aws ec2 describe-volumes`（どの EC2 に付いているかは `Attachments`） |
| AWS Backup で守っているもの | `aws backup list-protected-resources`（AWS Backup に復旧ポイントがあるものの一覧） |

- 表に無い種類（EFS、DocumentDB、ElastiCache など）を見つけたら、「この Skill では確かめ方を決めていない」と書き、AWS Backup で守られているか（`list-protected-resources` に出るか）だけを見る
- 数が多いときは、種類ごとの件数と名前を見せ、全部を調べるか、絞るかを聞く

### 3. 戻せるかを確かめる

それぞれについて、次の読み取りで確かめる。確かめられなかったものは、戻せないものとして扱う。権限が足りずに断られたら（`ViewOnlyAccess` には一部の読み取りが入っていない）、「確かめられなかった」と書いて先へ進む。

| 種類 | 確かめるもの | 読み方 |
|---|---|---|
| RDS（Aurora 以外） | `describe-db-instances` の `BackupRetentionPeriod`・`LatestRestorableTime`・`StorageEncrypted`・`KmsKeyId`・`DBInstanceAutomatedBackupsReplications`。`aws rds describe-db-instance-automated-backups --db-instance-identifier <名前>` の `RestoreWindow`（`EarliestTime`・`LatestTime`）。手動のスナップショットは `aws rds describe-db-snapshots --db-instance-identifier <名前> --snapshot-type manual` | 保持期間は 0〜35日で、0 は自動バックアップが無い。CLI や API で保持期間を指定せずに作ると1日、コンソールで作ると7日になる。保持期間の中なら、どの時点にも戻せる。取引のログは5分ごとに保存されるので、戻せる新しい時点（`LatestRestorableTime`）は今より数分前になる。止めているあいだは自動バックアップが作られない。戻すと、元の DB は変えずに新しい DB ができる |
| Aurora | `describe-db-clusters` の `BackupRetentionPeriod`・`EarliestRestorableTime`・`LatestRestorableTime`・`StorageEncrypted`・`KmsKeyId`。手動のスナップショットは `aws rds describe-db-cluster-snapshots --db-cluster-identifier <名前> --snapshot-type manual` | 保持期間は 1〜35日で、自動バックアップを止めることはできない。戻すと新しいクラスターができる。CLI で戻したときは、クラスターだけができて、DB のインスタンスは無い。つなぐには `aws rds create-db-instance` でインスタンスを足す |
| DynamoDB | `aws dynamodb describe-continuous-backups --table-name <名前>` の `PointInTimeRecoveryStatus`・`EarliestRestorableDateTime`・`LatestRestorableDateTime`・`RecoveryPeriodInDays`。手動のバックアップと AWS Backup のバックアップは `aws dynamodb list-backups --table-name <名前>`。暗号化は `describe-table` の `SSEDescription` | PITR の既定は無効。有効なら、`RecoveryPeriodInDays`（1〜35日、既定35日）のあいだの秒単位の時点に戻せる。戻せる新しい時点は、ふつう今の5分前。PITR を一度止めてまた有効にすると、戻せる最も古い時点もそこから数え直しになる。戻すと必ず新しいテーブルができる |
| S3 | `aws s3api get-bucket-versioning --bucket <名前>`、`get-bucket-lifecycle-configuration`（古い版を消す日数 `NoncurrentVersionExpiration`）、`get-bucket-replication`、`get-bucket-encryption` | `Status` が無いならバージョニングを一度も有効にしていない。上書き・削除したオブジェクトは戻せない。`Suspended` なら、止めたあとの上書き・削除は戻せない。`Enabled` なら、前の版を写し直せば戻る。古い版を消すライフサイクルがあれば、その日数を過ぎた版は戻せない。レプリケーションは両方のバケットのバージョニングが要り、設定したあとに入れたオブジェクトだけを写す。SSE-KMS で暗号化したオブジェクトは、設定の `SourceSelectionCriteria` で `SseKmsEncryptedObjects` を有効にしないと写さない。バージョン ID を付けた削除は写す先に届かない。バージョン ID を付けない削除の削除マーカーは、既定では写さない |
| EBS | `aws ec2 describe-snapshots --owner-ids self --filters Name=volume-id,Values=<ボリュームの ID>` の `StartTime`・`State`・`Encrypted`・`KmsKeyId`。自動で取る仕組みは `aws dlm get-lifecycle-policies` と AWS Backup | スナップショットがあれば、そこから新しいボリュームを作って戻す。最も新しいスナップショットの `StartTime` が、戻せる新しい時点になる。作ったボリュームは、中身を S3 から取ってきて書き込むまでその部分を読めないので、全部取り終わるまで読み書きが遅い |
| AWS Backup | `aws backup list-backup-plans`、`get-backup-plan --backup-plan-id <ID>`（規則の頻度、`Lifecycle`、写す先の `CopyActions`）、`list-backup-selections`、`list-recovery-points-by-resource --resource-arn <ARN>`（`CreationDate`・`Status`・`EncryptionKeyArn`・`CalculatedLifecycle`）、`describe-backup-vault --backup-vault-name <名前>`（`Locked`・`MinRetentionDays`・`EncryptionKeyArn`） | 計画があっても、そのものが選ばれていなければ守られていない。`list-recovery-points-by-resource` で、実際に復旧ポイントがあることと、最も新しいものの時刻を見る。継続バックアップに対応した種類は、最長35日のあいだの時点に戻せる。写す先がほかのリージョン・アカウントの保管庫なら、そこにも写しがある |

あわせて、次の3つを見る。

- **暗号化の鍵:** 見つけた `KmsKeyId`・`EncryptionKeyArn` ごとに、`aws kms describe-key --key-id <鍵の ID>`（ARN の `key/` のあとの部分。同じアカウントの鍵なら ID で指せる）の `KeyState` と `KeyManager` を見る。`Disabled` や `PendingDeletion`（`DeletionDate` も見る）の鍵は使えないので、その鍵で暗号化したバックアップからは戻せない。鍵を消すと元に戻せず、その鍵で暗号化したデータは読めなくなる。`KeyManager` が `AWS`（`aws/rds` などの AWS 管理の鍵）のときは、RDS のスナップショットをほかのアカウントに共有できず、AWS Backup でほかのアカウントへ写すこともできない種類がある
- **別リージョン・別アカウントの写し:** RDS の自動バックアップの別リージョンへの写し（`DBInstanceAutomatedBackupsReplications`）、AWS Backup の `CopyActions`、S3 のレプリケーションの行き先を書き出す。写しが無ければ、同じアカウント・同じリージョンにしか無いと書く。RDS のリードレプリカ、DynamoDB のグローバルテーブルは、書き込みをそのまま写すので、間違って消した・壊したデータも写る。それだけではバックアップにならない
- **前に戻したときの時間:** `aws backup list-restore-jobs` の `CreationDate` と `CompletionDate`、`ExpectedCompletionTimeMinutes` から、AWS Backup で前に戻したときにかかった時間が分かる。利用者が前の訓練の記録（手順 7）を持っていれば、それも読む

### 4. 結果を見せる

確かめた結果を、戻せるものと戻せないものに分けて、次の形で見せる。

```
■ 接続先
  アカウント ********1234（別名: example-prod）／リージョン ap-northeast-1／本番

■ 戻せるもの
  RDS example-db（PostgreSQL）
    どの時点まで   2026-12-10 03:12 〜 2026-12-17 13:55（JST）のどの時点にも（保持期間7日）
    ほかに         手動のスナップショット 2個（最も新しいもの 2026-11-30）
    写し           同じアカウント・同じリージョンだけ
    鍵             KMS のカスタマー管理の鍵、有効
    かかる時間     戻したことが無いので分からない。訓練を勧める

■ 戻せないもの
  DynamoDB example-orders   PITR が無効、バックアップも無い。消す・壊すと戻せない
  S3 example-uploads        バージョニングを一度も有効にしていない。上書き・削除したファイルは戻せない

■ 確かめられなかったもの（戻せないものとして扱う）
  S3 example-logs           get-bucket-versioning が権限で断られた

■ 気になること
  RDS example-db の写しが同じリージョンにしか無い。リージョンの障害やアカウントの乗っ取りで、DB と一緒に失う

■ 勧めること（変更なので、ここでは実行しない）
  1. DynamoDB example-orders の PITR を有効にする（テーブルの大きさに応じて料金がかかる）
  2. S3 example-uploads のバージョニングを有効にし、古い版を消す日数を決める
  3. RDS example-db の戻す訓練をする（手順 5）
```

- 時刻はタイムゾーンを付けて書く。AWS が返す時刻（UTC）を直したときは、直したことが分かるようにする
- 「戻せる」と書くのは、手順 3 で戻せる時点を確かめたものだけ。「たぶん戻せる」と書かない
- 手順 1 で聞いた「何日前まで戻したいか」「何分前のデータまで失ってよいか」があれば、それに届かないものを「気になること」に書く
- かかる時間は、前に戻したときの記録（手順 3）があればそれを書く。無ければ「戻したことが無いので分からない」と書き、推測の時間を書かない。AWS の説明では、DynamoDB の戻す時間はテーブルの大きさだけでは決まらない。RDS は使えるようになったあとも、ストレージの中身を裏で読み込むあいだは本来の速さが出ない（gp3・io2 で1時間に最大 4 TiB）。EBS も、全部読み込むまで遅い
- 勧めることの料金や止まる時間を書く。たとえば RDS の保持期間を 0 から1以上に変える（または1以上から 0 に変える）と、DB が止まる。PITR やバージョニングには、データの大きさに応じた料金がかかる
- 個人情報などのデータの中身は読まない。ここで読むのは設定と時刻だけ

### 5. 戻す訓練の計画を立てる

「戻す訓練をしたい」と言われたら、次を決めて書き出す。決まっていないものは利用者に聞く。AI が勝手に決めない。

| 決めること | 決め方 |
|---|---|
| 戻すもの | 手順 4 で「戻せるもの」に入れたものから1つ選んでもらう。初めてなら、いちばん大事なデータを持つもの |
| 戻す時点 | 戻せる範囲（手順 3）の中で、照らし合わせる値が分かる時点。迷ったら、戻せる新しい時点（RDS・DynamoDB の `--use-latest-restorable-time`）か、最も新しい復旧ポイント |
| 戻す先 | 本番とは別の名前（例: `<元の名前>-restore-drill-<日付>`）。同じアカウント・同じリージョンで、外から届かない場所。別のアカウントに戻す訓練は、写しがそこにあるときだけ |
| 照らし合わせる値 | 戻す時点のデータと対応する値。下の表 |
| 記録の置き場所 | 利用者が決めたファイル（例: `docs/restore-drill-2026-12-17.md`）。アカウント ID・接続文字列・データの中身を書かない |

戻す先を作るときは、次を守る。

- **本番とは別の名前にする。** 本番と同じ名前、本番のものを上書きする形（S3 の同じバケットの同じキーへ前の版を写す、本番の EC2 に戻したボリュームを付ける、など）は訓練に使わない
- **外から届かない設定にする。** RDS・Aurora は `--no-publicly-accessible` を付け、`--db-subnet-group-name` と `--vpc-security-group-ids` で、本番と同じ内側のサブネットと、照らし合わせる場所からだけ届くセキュリティグループを指定する。指定しないと、既定のセキュリティグループ・パラメータグループで作られる。外から届く形にしたいと言われたら、aws-exposure-guard の手順に進む
- **タグを付ける。** `CreatedBy=ai-agent`・`Purpose=restore-drill`・`DeleteAfter=<消す予定の日>` を付ける。RDS は、タグを指定しないと元の DB のタグをそのまま写すので、本番のタグが付いたまま、タグで選ぶ AWS Backup の計画や費用の集計に入ることがある。付けたタグで、aws-cleanup が消し忘れを見つける
- **戻したあとに設定し直すものを書き出す。** 戻したものは、元の設定を全部は引き継がない。訓練では設定し直さなくてよいが、本当に戻すときに要るものとして記録に残す

| 種類 | 戻すコマンド（例） | 戻したあとに引き継がれないもの |
|---|---|---|
| RDS | `aws rds restore-db-instance-to-point-in-time --source-db-instance-identifier <元> --target-db-instance-identifier <元>-restore-drill-<日付> --restore-time <時刻>（または --use-latest-restorable-time） --db-subnet-group-name <名前> --vpc-security-group-ids <ID> --no-publicly-accessible --tags …` | 指定しなければ、パラメータグループ・オプショングループ・セキュリティグループは既定のものになる |
| Aurora | `aws rds restore-db-cluster-to-point-in-time --source-db-cluster-identifier <元> --db-cluster-identifier <元>-restore-drill-<日付> …` のあと、`aws rds create-db-instance --db-cluster-identifier <戻したクラスター> …` | 同上（クラスターとインスタンスのパラメータグループ）。インスタンスは自分で足す |
| DynamoDB | `aws dynamodb restore-table-to-point-in-time --source-table-name <元> --target-table-name <元>-restore-drill-<日付> --restore-date-time <時刻>（または --use-latest-restorable-time）` | 自動スケーリング、IAM のポリシー、CloudWatch のアラーム、Contributor Insights、タグ、ストリーム、TTL、削除保護、PITR。索引を外して戻すと速く安くなる |
| S3 | 前の版を、別のバケットか別のプレフィックスへ写す（`aws s3api copy-object --copy-source "<バケット>/<キー>?versionId=<版>" --bucket <訓練用のバケット> --key <キー>`） | 写したオブジェクトは新しいオブジェクトになる |
| EBS | `aws ec2 create-volume --snapshot-id <ID> --availability-zone <AZ> --tag-specifications …`。中を見るときは、本番ではない EC2 に付ける | 読み込みの途中は遅い |
| AWS Backup | `aws backup start-restore-job --recovery-point-arn <ARN> --iam-role-arn <ロール> --metadata <戻す先の名前などの設定>`。設定の中身は `aws backup get-recovery-point-restore-metadata` で今の値を読み、名前を変えて使う | 種類ごとに上と同じ |

照らし合わせる値は、戻す前に決め、本番で取っておく。値が中身（個人情報など）を含まないようにする。

| 種類 | 照らし合わせる値の例 |
|---|---|
| RDS・Aurora | 大事なテーブルの、戻す時点までの件数（`SELECT count(*) FROM <テーブル> WHERE created_at <= '<戻す時点>'`）、戻す時点までの最大の番号（`max(id)`）、最後に更新された時刻（`max(updated_at)`）。戻したほうでは同じ SQL の条件なしの値と比べる。消した行があるテーブルは件数が合わないことがあるので、番号と時刻を主に見る |
| DynamoDB | 決まったキーの項目が数個、戻したほうにもあるか（`get-item` で、キーと更新時刻だけを `--projection-expression` で取る）。件数の目安に `describe-table` の `ItemCount`（約6時間ごとの更新なので目安だけ）。テーブル全体を `scan` で数えると読み込みの料金がかかるので、するなら見積もりに入れる |
| S3 | 写したプレフィックスの件数と合計の大きさ（`aws s3 ls --recursive --summarize`）、決まったオブジェクトの `ETag` |
| EBS | ファイルの数、決まったファイルのハッシュ（本番ではない EC2 に付けて見る） |

- DB の中を読むのは、利用者が決めた方法（利用者が自分で SQL を流す、読み取りだけの DB の利用者を使う、など）だけにする。DB のパスワードを会話に貼ってもらわない。値を読む操作で秘密の値を画面に出さない（aws-account-guard の「秘密の値を出さない」）
- 照らし合わせる SQL やコマンドは、件数・番号・時刻・ハッシュだけを返す形にする。行の中身を画面に出さない

続けて何度も訓練したいと言われたら、AWS Backup の restore testing（決めた頻度で自動で戻し、かかった時間を記録し、確かめる時間が過ぎたら戻したものを消す。1回ごとに料金がかかる）を勧める。作るのは設定の変更なので、勧めるだけにする。

### 6. 確認を出す

戻す前に、計画と見積もりを1つの確認にまとめて見せる。料金は aws-cost-guard の手順で、公式の料金情報で確かめる。本番のアカウントなら、先頭に接続先（本番であること）を並べる。

```
■ 接続先（本番のアカウントで戻します）
  アカウント ********1234（別名: example-prod）／リージョン ap-northeast-1

■ 戻す訓練でやること
  戻すもの     RDS example-db（PostgreSQL、db.t4g.medium、gp3 100 GiB）
  戻す時点     2026-12-17 03:00 JST（戻せる範囲 2026-12-10 03:12 〜 2026-12-17 13:55）
  戻す先       example-db-restore-drill-20261217（同じリージョン、内側のサブネット、外から届かない）
  タグ         CreatedBy=ai-agent・Purpose=restore-drill・DeleteAfter=2026-12-18
  本番への影響 元の DB は変えない。アプリの接続先も変えない

■ 照らし合わせる値（戻す前に本番で取る）
  orders の 03:00 までの件数と max(id)、users の max(updated_at)

■ 見積もり
  項目                         時間あたり   訓練の想定（3時間）
  RDS db.t4g.medium            $x.xxx       $x.xx
  gp3 100 GiB                  —            $x.xx（月 $x.xx を時間で割った分）
  合計                                      $x.xx
  情報源: AWS Price List Query API（2026-12-17 に取得）

■ 止め忘れたときにかかり続けるもの
  戻した DB のインスタンスとストレージ。消すまで1か月 $xx.xx くらい

■ 記録すること
  戻すコマンドを打った時刻、使えるようになった時刻、照らし合わせが終わった時刻、照らし合わせの結果、設定し直すもの

■ 片付け方（訓練が終わったら、名前を打ってもらってから消す）
  aws rds delete-db-instance --db-instance-identifier example-db-restore-drill-20261217 --skip-final-snapshot --delete-automated-backups --profile example-prod --region ap-northeast-1

■ 実行するコマンド
  aws rds restore-db-instance-to-point-in-time --source-db-instance-identifier example-db --target-db-instance-identifier example-db-restore-drill-20261217 --restore-time 2026-12-16T18:00:00Z --db-subnet-group-name example-private --vpc-security-group-ids sg-0123example --no-publicly-accessible --tags Key=CreatedBy,Value=ai-agent Key=Purpose,Value=restore-drill Key=DeleteAfter,Value=2026-12-18 --profile example-prod --region ap-northeast-1

戻す訓練を始めてよいですか？
```

- 訓練にかかる時間は分からないので、想定の時間を利用者と決めて見積もる。その前提を書く
- 確かめられなかった欄は「確かめられなかった」と書く。空欄にしない。推測で埋めない
- 利用者が「はい」「始めて」など、はっきり了承してから戻す。返事が無い、またはあいまいなら戻さない。了承は、見せたもの・時点・戻す先・コマンドにだけ使う。どれかが変わったら、確認からやり直す
- 片付けのコマンドは、見せるだけでこの了承では実行しない（手順 8）

### 7. 戻して、照らし合わせて、記録する

- 了承されたコマンドだけを実行する。打った時刻を記録する
- 使えるようになるまで、読み取りで状態を見る（RDS は `describe-db-instances` の `DBInstanceStatus` が `available`、DynamoDB は `describe-table` の `TableStatus` が `ACTIVE`、AWS Backup は `describe-restore-job` の `Status`）。間を空けて見る。待っているあいだに、ほかの変更をしない
- 使えるようになった時刻を記録する。RDS は、そのあともストレージの読み込みが続く（`StorageOperationStatus` が `Initializing` のあいだ）。読み込みが終わった時刻も分かれば記録する
- 戻したものに対して、手順 5 で決めた値を取り、本番で取っておいた値と並べて見せる

  ```
  ■ 照らし合わせ
    値                               本番（03:00 まで）   戻したもの   合っているか
    orders の件数                    12,840               12,840       合っている
    orders の max(id)                98,211               98,211       合っている
    users の max(updated_at)         02:59:41             02:59:41     合っている
  ```

- 合わないときは、戻せたと書かない。合わない値と、考えられる理由（戻す時点の数え方の違い、消した行、タイムゾーン）を書き、どうするか聞く。勝手に戻し直さない
- 終わったら、次を記録にまとめ、手順 5 で決めたファイルに書くか、利用者に渡す

  | 記録すること | 例 |
  |---|---|
  | 日付・戻したもの・戻す時点 | 2026-12-17、RDS example-db、03:00 JST |
  | かかった時間 | コマンドから使えるまで 24分、照らし合わせまで 41分 |
  | 照らし合わせの結果 | 3つとも合った |
  | 本当に戻すときに要るもの | パラメータグループの指定、アプリの接続先の切り替え、DynamoDB なら TTL・ストリーム・自動スケーリングの設定し直し |
  | 気づいたこと | 戻す先のサブネットグループが無く、作るのに時間がかかった、など |

### 8. 片付ける

照らし合わせが終わったら、戻したものを消すよう勧める。消すのは aws-destructive-guard の手順で、戻したものの名前を打ってもらってから行う。

- 消すのは、この訓練で作ったもの（手順 6 で見せた名前で、`Purpose=restore-drill` のタグがあるもの）だけ。元のもの・本番のものを消さない
- 確認には、消すものが訓練の写しであること、元のもののバックアップは変わらないことを並べる。最終スナップショットを取らない形（`--skip-final-snapshot`）は、訓練の写しであることを書いたうえで、名前を打ってもらう了承で選ぶ
- すぐに消さないと言われたら、`DeleteAfter` の日を確かめて伝える。あとで aws-cleanup が、このタグで消し忘れを見つける
- 消したあと、読み取りで消えたことを確かめて見せる

## してはいけないこと

- 戻せる時点を確かめずに「戻せる」と書く。自動バックアップが有効なだけで「戻せる」と書く
- 確かめられなかったものを、戻せるものに入れる
- 戻す訓練で、本番と同じ名前に戻す、本番を上書きする、本番のアプリの接続先を戻したものに向ける
- 戻したものを、外から届く設定で作る。既定のセキュリティグループに任せる
- 料金の見積もりを見せずに、戻す訓練を始める
- バックアップを有効にする・保持期間を変える・PITR やバージョニングを有効にする変更を、聞かずに行う
- 照らし合わせで、データの中身（個人情報など）や DB のパスワードを画面に出す
- 片付けで、訓練で作ったもの以外を消す。名前を打ってもらう前に消す

## 確かめた公式の説明

この Skill の挙動と値は、次のページ（2026年12月17日に確かめた）に基づく。AWS が更新するので、使う前に最新のページで確かめるよう勧める。

- Amazon RDS ユーザーガイド: Backup retention period（0〜35日、0 で無効、CLI の既定1日・コンソールの既定7日、0 との間で変えると止まる、止めているあいだは作られない）、Restoring a DB instance to a specified time（新しい DB ができる、5分ごとのログ、`LatestRestorableTime`、既定のセキュリティグループ・パラメータグループ、タグを指定しないと元のタグを写す、ストレージの読み込み）、Introduction to backups（削除と自動バックアップ、手動のスナップショットは残る）、Replicating automated backups to another AWS Region、Sharing encrypted snapshots（既定の KMS キーで暗号化したスナップショットは共有できない）
- Amazon RDS API リファレンス: DBInstance（`BackupRetentionPeriod`・`LatestRestorableTime`・`StorageEncrypted`・`KmsKeyId`・`DBInstanceAutomatedBackupsReplications`）、DBInstanceAutomatedBackup（`RestoreWindow`）、RestoreDBInstanceToPointInTime（`PubliclyAccessible`・`DBSubnetGroupName`・`Tags`）
- Amazon Aurora ユーザーガイド: Overview of backing up and restoring an Aurora DB cluster（1〜35日、無効にできない、`EarliestRestorableTime`）、Restoring a DB cluster to a specified time（新しいクラスター、CLI ではインスタンスを `create-db-instance` で足す）
- Amazon DynamoDB デベロッパーガイド: Point-in-time backups for DynamoDB（最長35日、秒単位、止めてまた有効にすると数え直し）、Enable point-in-time recovery（`LatestRestorableDateTime` はふつう5分前、必ず新しいテーブル、料金はテーブルの大きさ）、Restore a table（引き継がれない設定、時間は大きさだけで決まらない、索引を外すと速く安い）、On-demand backup and restore。Amazon DynamoDB API リファレンス: PointInTimeRecoveryDescription（`RecoveryPeriodInDays` 1〜35）。Amazon DynamoDB の料金のページ（戻したデータの GB ごとの料金）
- Amazon S3 ユーザーガイド: Retaining multiple versions of objects with S3 Versioning（一度有効にすると無効の状態には戻らない、停止）、Restoring previous versions、Replicating objects within and across Regions、Requirements and considerations for replication（両方のバケットにバージョニングが要る）、What does Amazon S3 replicate?（設定したあとのオブジェクトだけ、削除マーカーとバージョン ID を付けた削除の扱い）、Replicating objects created with server-side encryption（SSE-KMS のオブジェクトは選ばないと写さない）
- Amazon EBS ユーザーガイド: Amazon EBS snapshots、Create an Amazon EBS volume（スナップショットから作ったボリュームの読み込み）、Initialize Amazon EBS volumes
- AWS Backup デベロッパーガイド: Restore testing（自動で戻して時間を記録し、確かめる時間のあとに消す、1回ごとの料金）、Restoring a backup、Encryption for backups in AWS Backup（AWS 管理の鍵とほかのアカウントへの写し）、Creating backup copies across AWS accounts、Creating backup copies across AWS Regions、Continuous backups and point-in-time recovery（最長35日）、AWS Backup Vault Lock。AWS Backup API リファレンス: RestoreJobsListMember（`CreationDate`・`CompletionDate`・`ExpectedCompletionTimeMinutes`）、DescribeBackupVault（`Locked`・`MinRetentionDays`）
- AWS KMS デベロッパーガイド: Delete an AWS KMS key（消すと元に戻せず、暗号化したデータは読めない。待機期間7〜30日）、Key states of AWS KMS keys（`Disabled`・`PendingDeletion` の鍵は使えない）
