---
name: aws-cleanup
description: AI や人が作って、止め忘れ・消し忘れたまま料金がかかり続けている AWS のものを、読み取りだけで探して一覧にし、片付けを手伝う。aws-cost-guard が付けるタグ（`CreatedBy=ai-agent`・`Purpose`・`DeleteAfter`）で、AI が作った片付けの候補と、人が作った確かめてほしいものを分ける。`DeleteAfter` を過ぎたもの、どこにも付いていない EBS、使っていない Elastic IP、止めたままの EC2・RDS、古いスナップショット・AMI、通信の無いロードバランサー・NAT Gateway、保持期間が無期限の CloudWatch Logs、使っていない S3 バケットを探す。「使っていないものを片付けたい」「消し忘れを探して」「請求が少しずつ増えている」「AI が作ったものを掃除して」と言われたときに使う。Use to inventory forgotten or idle AWS resources read-only and help clean them up. 消すのは aws-destructive-guard に渡し、この Skill の中でまとめて消さない。
---

# AWS の作ったものの棚卸しと片付け（aws-cleanup）

試しに作って、止め忘れ・消し忘れたものは、使っていなくても料金がかかり続ける。この Skill は、それを読み取りだけで探し、「何が・どこに・いつから・月いくらくらい・誰が作ったか」の一覧にして、片付けるものを利用者に選んでもらう。消すのは aws-destructive-guard の手順で、1つずつ了承を取ってから行う。

aws-cost-guard は、作るときに次のタグを付ける。この Skill はそのタグで、作ったものを片付けるところまでを一回りさせる。

- `CreatedBy=ai-agent`（AI が作った）
- `Purpose=<何のためか>`
- `DeleteAfter=<消す予定の日>`

防ぎたいことは次の4つ。

- 消し忘れに気づかず、料金がかかり続ける
- 使っていないように見えて実は要るもの（バックアップ、ほかの仕組みが使っているもの）を消す
- 人が作ったものを、AI が自分のものと思って消す
- 「片付けて」の一言で、リージョンをまたいでまとめて消す

## 対象になる頼みごと

- 使っていないもの・消し忘れを探して、片付けたい
- 請求が少しずつ増えているので、何にかかっているか見たい
- AI が作ったもの（`CreatedBy=ai-agent`）を一覧にしたい、`DeleteAfter` を過ぎたものを片付けたい

1つのリソースを名指しで「消して」と頼まれたときは、この Skill を通さず aws-destructive-guard の手順に進む。請求が急に跳ねた・予算や異常検出の通知が来た、というときは、先に aws-bill-spike の手順で何が・いつから・どこで増えたかを絞り込む。

## ほかの Skill との分担

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表は、このリポジトリのほかの Skill と同じ。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

この Skill での当てはめ方は次のとおり。

- **探す（手順 1〜5）** は読み取りだけ。利用者が決めたリージョンを、料金のかからない一覧の API だけで調べるなら、確認を挟まない
- **全リージョンを回る調べ方と、料金がかかる API**（CloudWatch のメトリクスの取得、Cost Explorer など）を使うときは、「料金がかかる操作」として扱い、調べる前に1回だけ確認を取る（手順 2）。全リージョンを回ると呼ぶ回数と時間が増えるので、料金がかからない API だけでも、回数とかかる時間のめやすを見せて同じ確認に入れる
- **消す・保持期間を縮める・解放する（手順 7）** は aws-destructive-guard の手順を通す。この Skill の中でまとめて消すコマンドを組まない
- **止める（EC2 の停止など）・タグを書き換える（`DeleteAfter` を延ばすなど）** は消さない変更なので、aws-account-guard の手順で接続先を見せる。本番なら了承を取る
- 接続先を確かめる手順は aws-account-guard に従う
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

## 手順

### 1. 接続先と、調べる範囲を決める

aws-account-guard の手順 1 で、アカウント（末尾4桁）・プロファイル・リージョンを確かめる。認証情報が無い・期限切れなら、調べずに止まり、利用者に自分でログインしてもらう。ほかのプロファイルに切り替えて試さない。

次に、調べる範囲を利用者と決める。

- リージョン: 頼まれていなければ「有効なリージョン全部」を提案する。消し忘れは、ふだん使わないリージョンにあることが多い
- 種類: 下の手順 3 の表の全部を既定にする。利用者が絞ったら従う
- 古さの線: 「古い」「使っていない」の日数を利用者に聞く。決まらなければ 30 日を提案し、その前提を一覧に書く

有効なリージョンの一覧は次のコマンドで取る（オプトインしていないリージョンは出ない）。

```bash
aws ec2 describe-regions --query 'Regions[].RegionName' --output text
```

### 2. 調べ方を見せる（全リージョン・料金がかかる API を使うとき）

全リージョンを回るとき、または料金がかかる API を使うときは、調べる前に次の形で見せ、1回だけ了承を取る。

```
■ 接続先
  アカウント ********1234（別名: example-dev）／プロファイル example-dev

■ 調べ方（どれも読み取りだけで、AWS の状態は変えません）
  リージョン   有効な 17 リージョン全部
  調べるもの   DeleteAfter・CreatedBy のタグ、どこにも付いていない EBS、使っていない Elastic IP、
               止めた EC2・RDS、スナップショット・AMI、ロードバランサー・NAT Gateway、
               保持期間が無期限のロググループ、S3 バケット
  古さの線     30 日（変えられます）
  呼ぶ回数     一覧の API 約 200 回、数分かかります

■ 料金がかかるもの
  CloudWatch のメトリクスの取得（GetMetricStatistics）約 20 回
    ロードバランサーと NAT Gateway の通信量、S3 の大きさを見るため。
    無料枠は API の要求が毎月 100 万回まで（GetMetricData・GetInsightRuleReport・GetMetricWidgetImage は無料枠に入らない）。
    超えた分に料金がかかります（CloudWatch の料金ページ）
  Cost Explorer は使いません（1回ごとに $0.01 かかるため）。実際の請求はコンソールで見てください

調べてよいですか？
```

- 本番のアカウントなら、接続先の行に「本番」と書く。読み取りだけなので、本番への変更の確認は別に挟まない
- 回数は、手順 3 で使う API と、リージョン・リソースの数から見積もる。数え方を書けないときは「リソースの数で増える」と書く
- メトリクスは `GetMetricStatistics` を使う。AWS の料金ページでは、`GetMetricData` は無料枠に入らず、使うたびに料金がかかる
- Cost Explorer の API（`aws ce get-cost-and-usage` など）は、AWS の料金ページで 1 回ごとに $0.01 かかる。既定では使わず、利用者にコンソールの「請求とコスト管理」で見てもらう。使うなら、回数と金額をこの確認に並べる
- 利用者が範囲を絞った・広げたら、見せ直す。了承は見せた範囲にだけ使う

### 3. 読み取りだけで集める

リージョンごとに、次のコマンドで集める。どれも AWS の状態を変えない。問い合わせが多いときは、リージョンの間で間を空ける（`sleep 1`）。

**タグ（AI が作ったもの・消す予定の日）**

```bash
for r in $(aws ec2 describe-regions --query 'Regions[].RegionName' --output text); do
  echo "== $r"
  aws resourcegroupstaggingapi get-resources --region "$r" \
    --tag-filters Key=CreatedBy,Values=ai-agent --output json
  aws resourcegroupstaggingapi get-resources --region "$r" \
    --tag-filters Key=DeleteAfter --output json
  sleep 1
done
```

- AWS の説明では、`get-resources` はタグの付いた（または前に付いていた）ものだけを返し、タグの無いものは返さない。タグの無いものは、下の種類ごとのコマンドで探す
- `get-resources` の結果は手がかりとして使う。一覧に入れる前に、そのサービスの `describe-*` で、今あることと状態を確かめる

**種類ごと（タグの無いものも含めて）**

| 探すもの | 一覧の取り方（読み取りだけ） | 「使っていない」と見るところ | 止めても・使っていなくてもかかるもの |
|---|---|---|---|
| どこにも付いていない EBS | `aws ec2 describe-volumes --region "$r" --filters Name=status,Values=available` | `State` が `available`（どのインスタンスにも付いていない） | 外したあとも、ボリュームがある限り容量に料金がかかる |
| 使っていない Elastic IP | `aws ec2 describe-addresses --region "$r" --query 'Addresses[?AssociationId==null]'` | `AssociationId` が無い | 使っている・いないにかかわらず、すべての Elastic IP に料金がかかる |
| 止めたままの EC2 | `aws ec2 describe-instances --region "$r" --filters Name=instance-state-name,Values=stopped` | `State` が `stopped`。止めた日時は `StateTransitionReason` に出る | 止めている間インスタンスの料金はかからないが、EBS と、付いている Elastic IP にかかる |
| 止めたままの RDS・Aurora | `aws rds describe-db-instances --region "$r"`、`aws rds describe-db-clusters --region "$r"` | `DBInstanceStatus`・`Status` が `stopped` | ストレージ（Provisioned IOPS を含む）とバックアップにかかる。公開していればパブリック IPv4 にもかかる。**7日たつと自動で起動し、時間の料金が戻る** |
| 古いスナップショット | `aws ec2 describe-snapshots --region "$r" --owner-ids self`、`aws rds describe-db-snapshots --region "$r" --snapshot-type manual` | `StartTime`・`SnapshotCreateTime` が古さの線より前。元のボリューム（`VolumeId`）がもう無い | 保存した量にかかる |
| 古い AMI | `aws ec2 describe-images --region "$r" --owners self` | `CreationDate` が古い。その AMI から起動しているインスタンスが無い | AMI の登録を外しても、スナップショットは既定で残り、料金がかかり続ける |
| 通信の無いロードバランサー | `aws elbv2 describe-load-balancers --region "$r"`、`aws elbv2 describe-tags --region "$r" --resource-arns <ARN>`、`aws elb describe-load-balancers --region "$r"`（Classic） | 古さの線の日数のメトリクス（下）が 0、またはデータが無い | 通信が無くても時間でかかる |
| 通信の無い NAT Gateway | `aws ec2 describe-nat-gateways --region "$r" --filter Name=state,Values=available` | `BytesOutToDestination` の合計が 0 | 使っていなくても時間でかかる（Regional NAT Gateway は AZ ごと） |
| 保持期間が無期限のログ | `aws logs describe-log-groups --region "$r" --query 'logGroups[?retentionInDays==null].[logGroupName,storedBytes,creationTime]'`、`aws logs describe-account-policies --region "$r" --policy-type RETENTION_POLICY` | `retentionInDays` が無い（既定は無期限）。アカウントの保持期間のポリシーが当たっていれば、そちらが優先される | 保存した量（`storedBytes`）にかかり続ける |
| 使っていない S3 バケット | `aws s3api list-buckets`、`aws s3api get-bucket-location --bucket <名前>`、`aws s3api get-bucket-tagging --bucket <名前>` | 中身の量が 0（下のメトリクス）。量が変わらないだけのものは、読まれているかが分からないので、使っていないとは決めず「確かめてほしいもの」の理由に書く | 保存した量とリクエストにかかる。空のバケットだけなら料金はかからない |

メトリクスは次の形で取る（1つのものにつき1回。期間は古さの線の日数、1日ごとの合計）。

```bash
# ALB（NLB は namespace を AWS/NetworkELB、metric を NewFlowCount、Classic は AWS/ELB と LoadBalancerName）
aws cloudwatch get-metric-statistics --region "$r" --namespace AWS/ApplicationELB \
  --metric-name RequestCount --dimensions Name=LoadBalancer,Value=app/<名前>/<ID> \
  --start-time <30日前> --end-time <今> --period 86400 --statistics Sum

# NAT Gateway
aws cloudwatch get-metric-statistics --region "$r" --namespace AWS/NATGateway \
  --metric-name BytesOutToDestination --dimensions Name=NatGatewayId,Value=<nat-ID> \
  --start-time <30日前> --end-time <今> --period 86400 --statistics Sum

# S3 の大きさ（1日1回、無料で送られる保存量のメトリクス。StorageType は保存クラスごとに違う）
aws cloudwatch get-metric-statistics --region <バケットのリージョン> --namespace AWS/S3 \
  --metric-name BucketSizeBytes --dimensions Name=BucketName,Value=<名前> Name=StorageType,Value=StandardStorage \
  --start-time <30日前> --end-time <今> --period 86400 --statistics Average
```

- AWS の説明では、ロードバランサーは通信がある間だけメトリクスを送る。データが無いのは、その期間に通信が無かったということ
- S3 の中身を `list-objects` で全部たどらない。オブジェクトが多いと時間がかかり、LIST のリクエストに料金がかかる。量と古さは上のメトリクスで見る。オブジェクトの最終更新日が要るなら、利用者に聞いてから、件数を絞って見る
- 権限が足りずに断られた一覧（`ViewOnlyAccess` に入っていない S3 のタグなど）は、「確かめられなかった」と書いて先へ進む。別のプロファイルを試さない
- 「いつから」は、作った日時（`CreateTime` など）・止めた日時（`StateTransitionReason`）・`DeleteAfter` から書く。外した日時のように一覧に出ないものは、CloudTrail のイベント履歴（過去90日）で分かることがあるが、分からなければ「分からない」と書く。推測で埋めない

### 4. 3つに分ける

集めたものを、次の3つのどれか1つに入れる。

| 分け方 | 入れるもの | 見せ方 |
|---|---|---|
| 片付けの候補 | `CreatedBy=ai-agent` が付いていて、`DeleteAfter` を過ぎた、または手順 3 の「使っていない」に当たるもの | 番号を振り、選べるようにする |
| 残したほうがよいかもしれないもの | AI が作ったものでも、下の「残したほうがよいかもしれない理由」に当たるもの | 理由を1行で添える。消す候補には入れない |
| 確かめてほしいもの | `CreatedBy=ai-agent` が無いもの（タグが無い、`CreatedBy` が別の値）。使っていないように見えても、人が作ったものとして扱う | 作った人・目的を利用者に聞く。消す候補には入れない |

- `CreatedBy=ai-agent` があっても、`DeleteAfter` がまだ先で、使われているものは一覧に入れない（件数だけ書く）
- `DeleteAfter` が日付として読めないものは、「確かめてほしいもの」に入れる
- `CreatedBy=ai-agent` が無いものを、AI が作ったものとして扱わない。タグを付け直して候補に移すこともしない（`policies/iam/ai-own-resources-only.json` も、このタグの無いものの変更と削除を断る形にしている）
- 「確かめてほしいもの」は、利用者が「自分のもので、要らない」と答えたら、その1つだけを手順 7 で aws-destructive-guard に渡せる

**残したほうがよいかもしれない理由**

| 見分け方 | 理由 |
|---|---|
| AWS Backup・Amazon Data Lifecycle Manager が作ったスナップショット・AMI（`aws backup list-recovery-points-by-resource --resource-arn <元のリソースの ARN>`、`aws dlm get-lifecycle-policies` で確かめる。タグや説明に仕組みの名前が入っていることも手がかりになる） | バックアップの仕組みが管理している。消すならその仕組みの保持の設定で行う |
| スナップショットが、自分の AMI の `BlockDeviceMappings` に入っている | AMI が使っている。AMI の登録を外すまで消せない |
| AMI が起動テンプレート・Auto Scaling グループから使われている（`aws ec2 describe-launch-template-versions`） | 次の起動・台数を増やすときに使われる |
| タグに `aws:cloudformation:stack-name` がある | スタックが管理している。1つだけ消すとスタックとずれる。消すならスタックごと（aws-destructive-guard） |
| 元のボリュームやインスタンスがもう無いスナップショット・AMI | 消したものの唯一の控えかもしれない |
| Elastic IP | 外の相手の許可リストや DNS に登録されていることがある。解放すると、同じアドレスに戻せるとは限らない |
| CloudWatch Logs | 監査や調べもののために残す決まりがあるかもしれない |
| S3 バケットの名前が `cdk-` で始まる、など | CDK・Elastic Beanstalk・CloudFormation などの仕組みが使う置き場 |
| `Purpose` に「控え」「バックアップ」などがある | 作った人が残すつもりだった |

### 5. 月いくらくらいかを、公式の料金で出す

金額は aws-cost-guard の手順 2（Price List Query API → Bulk API → 公式の料金ページ）で単価を確かめて出す。記憶の単価を使わない。確かめた情報源と取得した日を一覧に書く。

| もの | 月いくらくらいの出し方（730 時間で計算） |
|---|---|
| EBS ボリューム | 容量（GB）× 種類ごとの GB 月の単価。gp3・io1・io2 などは IOPS・スループットの分も足す |
| Elastic IP・パブリック IPv4 | 1つあたりの時間の単価 × 730 |
| 止めた EC2 | 付いている EBS と Elastic IP の分（インスタンスの分はかからない） |
| 止めた RDS・Aurora | ストレージとバックアップの分。7日で起動すると、インスタンスの時間の分が戻ることを書き添える |
| スナップショット | 増分で保存されるので、正確な額は一覧から出せない。元のボリュームの容量 × スナップショットの GB 月の単価を「多くてこのくらい」として書く。AWS の説明では、1つ消しても、ほかのスナップショットが同じデータを使っていれば減らない |
| ロードバランサー・NAT Gateway | 時間の単価 × 730。通信量の分は、通信が無ければ 0 |
| CloudWatch Logs | `storedBytes` × 保存の GB 月の単価 |
| S3 | `BucketSizeBytes` × 保存クラスごとの GB 月の単価 |

- 単価を確かめられなかったものは「未確認」と書く。確かめていない数字を、確かめた数字のように書かない
- 合計は「片付けの候補」と「確かめてほしいもの」で分けて出す。実際の請求とずれることがあると書き添える

### 6. 一覧を見せる

次の形で見せる。アカウント ID は末尾4桁だけにする。

```
■ 接続先
  アカウント ********1234（別名: example-dev）
■ 調べた範囲
  有効な 17 リージョン（2026-12-17 10:00 UTC）／古さの線 30 日
  確かめられなかったもの: S3 のタグ（権限が足りない）

■ 片付けの候補（AI が作ったもの: CreatedBy=ai-agent）
  #  何が                         どこに           いつから                  月いくらくらい  Purpose / DeleteAfter
  1  EC2 i-0aaa…（停止中）＋EBS 8GB  ap-northeast-1  2026-11-02 から停止       $x.xx           検証用 / 2026-11-30（過ぎている）
  2  EBS vol-0bbb… 100GB（未接続）   us-east-1       2026-10-05 作成           $x.xx           負荷試験 / 2026-10-31（過ぎている）
  3  NAT Gateway nat-0ccc…           ap-northeast-1  2026-11-10 作成・30日通信なし $x.xx       検証用 / なし
  合計                                                                          $x.xx

■ 残したほうがよいかもしれないもの
  4  スナップショット snap-0ddd… 50GB  ap-northeast-1  AI が作った。元のボリュームがもう無く、唯一の控えかもしれない

■ 確かめてほしいもの（人が作ったもの・タグが無いもの）
  5  Elastic IP 203.0.113.10（未使用） ap-northeast-1  タグなし  $x.xx
  6  RDS example-db（停止中）          ap-northeast-1  タグなし  $x.xx  7日で自動で起動します
  合計                                                                       $x.xx

  単価: AWS Price List Query API（2026-12-17 に取得）。月は 730 時間で計算

片付けるものの番号を選んでください。5・6 は、作った人と要るかを先に確かめてください。
選んだものは、1つずつ消える範囲と戻せるかを確かめてから、名前を打ってもらって消します。
```

- この一覧は了承ではない。番号を選んでもらっても、まだ消さない
- 件数が多いときは、月いくらくらいの大きい順に並べ、先頭の数件と件数・合計を見せて、全部の一覧が要るか聞く
- 候補ごとに、消す以外の片付け方があれば添える（手順 7）

### 7. 片付けを選んでもらい、aws-destructive-guard に渡す

利用者が選んだものを、次のどれで片付けるか決めてもらう。

| 片付け方 | 例 | 通す手順 |
|---|---|---|
| 消す・解放する | EBS・スナップショットの削除、AMI の登録を外す、Elastic IP の解放、ロードバランサー・NAT Gateway の削除、EC2 の削除、RDS の削除 | aws-destructive-guard（範囲 → 戻せるか → 試す → 見せる → 名前を打ってもらう） |
| 保持期間を縮める | ロググループの保持期間を決める（`put-retention-policy`）。それより古いログは消える | aws-destructive-guard |
| 止める | EC2 を止める。RDS は止めても7日で起動するので、要らないなら最終スナップショットを取って消す方を勧める | aws-account-guard（本番なら了承） |
| 期限を延ばす | まだ使うものの `DeleteAfter` を書き換える | aws-account-guard（本番なら了承） |
| 料金の安い形に移す | スナップショットのアーカイブ（AWS の料金ページでは、90日より前に消す・戻すと残りの日数分がかかる） | aws-cost-guard（見積もり）。置き換えになるなら aws-destructive-guard と1回の確認にまとめる |

- 消すときは、リージョンごと・種類ごとに aws-destructive-guard の手順 2〜6 を通す。この Skill でまとめて消すコマンド（ループ、`xargs`、複数のリージョンをまたぐスクリプト）を組まない
- 消す順番があるものは順番どおりに並べる（AMI の登録を外してから、その AMI のスナップショットを消す。EC2 を消すと `DeleteOnTermination` が true の EBS も一緒に消える）
- 最終スナップショットなど控えを作ってから消すときは、控えの料金を aws-cost-guard の見積もりとして同じ確認に並べる（「ほかの Skill との分担」）
- 片付けたあとは、手順 3 と同じ読み取りのコマンドで消えたことを確かめ、減ったはずの月の額と、残ったものを見せる

## 次から消し忘れないために（勧めるもの）

- 作るときは aws-cost-guard の手順 5 のとおり、`CreatedBy=ai-agent`・`Purpose`・`DeleteAfter` を付ける。タグが無いと、この Skill は AI が作ったものと見分けられない
- AWS Budgets の予算と通知を設定していなければ勧める（aws-cost-guard の「予算の通知」）
- ロググループは作るときに保持期間を決める。S3 にはライフサイクルの設定を勧める（設定は変更なので、了承を取ってから）

## 確かめた公式の説明

この Skill の挙動と料金の話は、次のページで確かめた（2026-12-17）。料金と挙動は変わるので、使うときも最新のページで確かめる。

- RDS の停止（停止中にかかるもの、7日で自動で起動）: Amazon RDS ユーザーガイド「Stopping an Amazon RDS DB instance temporarily」、Aurora ユーザーガイド「Stopping and starting an Amazon Aurora DB cluster」
- EC2 の停止中にかかるもの: Amazon EC2 ユーザーガイド「How Amazon EC2 instance stop and start works」
- Elastic IP とパブリック IPv4 の料金: Amazon EC2 ユーザーガイド「Elastic IP addresses」、Amazon VPC の料金ページ
- 外した EBS の料金: Amazon EBS ユーザーガイド「Detach an Amazon EBS volume」
- スナップショットの削除で減る量: Amazon EBS ユーザーガイド「Delete an Amazon EBS snapshot」、Amazon EBS の料金ページ（アーカイブの90日）
- AMI の登録を外してもスナップショットが残る: Amazon EC2 ユーザーガイド「Deregister an Amazon EC2 AMI」
- NAT Gateway の時間の料金と Regional NAT Gateway: Amazon VPC の料金ページ。メトリクス: Amazon VPC ユーザーガイド「CloudWatch metrics for your NAT gateways」
- ロードバランサーは通信がある間だけメトリクスを送る: Elastic Load Balancing の「CloudWatch metrics for your Application Load Balancer」「…Network Load Balancer」
- ロググループの既定の保持期間（無期限）とアカウントの保持期間のポリシー: Amazon CloudWatch Logs ユーザーガイド「Working with log groups and log streams」
- S3 の保存量のメトリクス（1日1回、追加料金なし）: Amazon S3 ユーザーガイド「Metrics and dimensions」「Monitoring metrics with Amazon CloudWatch」。LIST のリクエストの料金: Amazon S3 の料金ページ
- タグの無いものは `get-resources` で返らない: Resource Groups Tagging API リファレンス「GetResources」
- CloudWatch の API の料金（無料枠は API の要求が毎月 100 万回。`GetMetricData`・`GetInsightRuleReport`・`GetMetricWidgetImage` は無料枠に入らず、いつもかかる。`GetMetricStatistics` は名前では挙がっていないが、無料枠から外すものに入っていない）: Amazon CloudWatch の料金ページ。Cost Explorer の API（ふだんの billing view での問い合わせは1回 $0.01）: AWS Cost Explorer の料金ページ。どちらも 2026年12月17日に料金ページと照らし直した
- 月を 730 時間（1年の 8,760 時間を12で割った平均）で出すのは、この Skill の決め事。AWS の料金ページの例は 720 時間や 744 時間を使うこともあり、730 時間と決めた公式の説明は見つからなかった

## してはいけないこと

- 探すときに、変更のコマンド（`delete-*`・`terminate-*`・`release-*`・`stop-*`・`put-*`・タグの書き換え）を混ぜる
- 全リージョンを回る・料金がかかる API を使うのに、回数と料金を見せずに始める。Cost Explorer の API を、了承なしに使う
- 一覧を見せたことや、番号を選んでもらったことを、消す了承として扱う
- 「全部片付けて」と言われて、リージョンや種類をまたいでまとめて消す。aws-destructive-guard を通さずに消す
- `CreatedBy=ai-agent` の無いものを、片付けの候補に入れる。タグを付け替えて候補に移す
- 残したほうがよいかもしれない理由に当たるものを、理由を見せずに候補に入れる
- 単価を確かめずに金額を書く。分からない「いつから」を推測で埋める
- アカウント ID の全部を、返答・ファイル・issue に書く
