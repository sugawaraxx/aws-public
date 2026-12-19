---
name: aws-change-log
description: AWS の状態を変える操作（作る・変える・消す・止める・タグを付ける・デプロイする）を実行する作業では、最初の変更のコマンドを実行する前に読み、実行するたびにコマンドと結果を控え、作業の最後に何をしたかの一覧を作って渡す。EC2 やバケットを作る、セキュリティグループのルールを足す、設定を変える、デプロイするなど、変更を頼まれたときは、料金や接続先の確認の Skill と一緒に使う。日時、接続先（アカウントの末尾4桁・リージョン・本番か検証か）、実行した変更のコマンド（秘密の値は伏せる）、結果（成功・失敗）、作った・変えた・消したものの ID と ARN（アカウント ID は伏せる）、付けたタグ、戻し方・片付け方、了承を取った確認の要約を並べ、CloudTrail で照らし合わせる読み取りだけの方法を添える。既定は会話の最後に見せるだけ。ファイルに残すよう頼まれたら、`git check-ignore` で Git に入らない場所かを確かめてから書く。「何をしたかまとめて」「変更の記録を残して」「さっき作ったものの ID は」と言われたときにも使う。Use whenever a task will change AWS state: load it before the first change command, record each change as it runs, and at the end hand over a list of the change commands, resource IDs, tags, and how to undo them, with read-only CloudTrail lookups to cross-check. 確認の場面は増やさず、記録のために AWS を変えない。
---

# AI がしたことの記録（aws-change-log）

AI が AWS で何を変えたかは、作業が終わると会話の中に散らばり、あとから分からなくなる。この Skill は、変更の操作をした作業の最後に、実行した変更・作った・変えた・消したものの ID・戻し方を1つの一覧にして、利用者が残せる形で渡す。

防ぎたいことは次の4つ。

- AI が作ったものの ID・リージョンが分からず、消し忘れる。片付けるときに探し直す
- 失敗した変更や、途中まで進んだ変更に気づかない
- 何をどう戻せばよいか分からず、戻すのに時間がかかる
- 記録にアカウント ID・秘密の値が入り、Git や公開の場所に出る

この一覧は、AI が自分で書いた手元の控えである。AI の書き漏れ・書き間違いはありうる。AWS で何が起きたかの正は CloudTrail で、照らし合わせる方法を一覧に添える（手順 5）。

## 対象になる頼みごと

- AWS の状態を変える操作を1つでも実行する作業。最初の変更のコマンドを実行する前に読み、手順 1 のとおり実行するたびに控え、作業の終わりに一覧を出す。対象になる操作は aws-account-guard の「対象になる操作」と同じ（`create-*`・`delete-*`・`terminate-*`・`stop-*`・`start-*`・`run-*`・`modify-*`・`update-*`・`put-*`・`attach-*`・`authorize-*`・`revoke-*`・`tag-*`、`cdk deploy`・`terraform apply`・`aws cloudformation deploy` など）
- 失敗した変更・断られた変更も対象にする。途中まで進んだかもしれないため
- 「何をしたかまとめて」「変更の記録を残して」「さっき作ったものの ID は」「戻し方を教えて」と頼まれたとき

対象外のもの。

- 読み取りだけの作業（一覧・状態の確認・料金の照会）。最後に「AWS の状態を変える操作はしていない」と1行で書くだけでよい
- 利用者が自分の手で実行した変更。会話に出ていない変更は、AI は知らない。一覧に入れず、CloudTrail で見るよう伝える（手順 5）

## ほかの Skill との分担

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表は、このリポジトリのほかの Skill と同じ。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

- 1つの頼みごとに複数の場面が当たるとき（本番に作る、消して作り直す、など）は、確認を1回にまとめる。接続先 → 外に開く範囲 → 消える範囲と戻せるか → 料金の順に1つの確認の中に並べ、最後に1回だけ了承を求める。Skill ごとに分けて何度も聞かない。コマンドが複数になるときは、全部のコマンドを同じ確認に並べる。並べていないコマンドには、その了承を使わない
- まとめた確認には、当たった場面の欄を全部置く。作り直す・控えを作る（写す・スナップショットを取る）操作が入るときは、料金の欄を必ず置く。かからない、または少ないときも、何にかかるかと、確かめた情報源を書く
- まとめた確認に消す操作か外に開く変更が入るときは、了承の取り方を名前を打ってもらう形（消すもの・開くものの名前）にそろえる。この1回の了承で、本番への変更の了承と料金の了承も済んだものとする
- 外に開く変更は、本番か検証か、料金がかかるかにかかわらず確認を挟む。ほかの3つの場面に当たらなくても省かない。開く前に目的を聞き、狭い方法を出すところまでは aws-exposure-guard の手順に従う
- 接続先を確かめる手順は aws-account-guard に従う

この Skill では、確認の場面を増やさない。当てはめ方は次のとおり。

- **一覧を作る・見せる（手順 1〜4）** は、会話の中の記録と、読み取りだけの確かめなので、確認を挟まない。記録のために AWS を変えない（タグを足す、証跡を作る、などをしない）
- **CloudTrail で照らし合わせる（手順 5）** は読み取りだけで、イベント履歴を見るのに CloudTrail の料金はかからない。確認を挟まない
- **ファイルに残す（手順 6）** は手元のファイルを書くだけで、AWS を変えない。確認の場面ではない。ただし、Git に入らない場所かを確かめてから書き、今あるファイルを上書きしない。`.gitignore` を書き換えるときは、利用者の了承を得てから行う（aws-account-guard の `aws-accounts.local.md` と同じ扱い）
- **戻す・片付ける** は、一覧には書くが、この Skill の中では実行しない。頼まれたら、消す操作は aws-destructive-guard、本番の変更は aws-account-guard の確認を通す。戻すコマンドも、変更のコマンドと同じく確認の場面に当たれば確認を挟む
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

## 手順

### 1. 作業の途中で、変更の操作を控えておく

AWS の状態を変えるコマンドを実行するたびに、その場で次のことを控える。最後に記憶から組み立て直さない。控えは会話の中に置き、ファイルには書かない（ファイルに残すのは手順 6 で頼まれたときだけ）。

- 実行した日時（`date -u +%Y-%m-%dT%H:%M:%SZ` で取る。手元の時計の時刻なので、CloudTrail の時刻と数分ずれることがある）
- 実行したコマンド（`--profile`・`--region` を含む、実際に打ったもの）
- 結果: 成功・失敗（エラーの種類。`AccessDenied`・`InvalidParameterValue` など）・途中で止まった
- AWS が返した ID と ARN（インスタンス ID、セキュリティグループのルールの ID、ボリューム ID、スタックの ID など）。返答に出たものをそのまま控え、推測で組み立てない
- 変える前の値（`modify-*`・`put-*`・`update-*` のときだけ）。上書きする前に読み取りで取った値。取っていなければ「変える前の値は控えていない」と書く。ただし秘密の値（シークレットの値、`SecureString` のパラメータの値、パスワード、トークン、秘密のキー）は、控えるために読まない（`get-secret-value`、`get-parameter --with-decryption` などを呼ばない）。代わりに、変える前の版の ID や版の番号（Secrets Manager の `VersionIdsToStages`、Parameter Store の `Version`）を `describe-*` で読んで控える。戻すときはその版を使う
- その変更のもとになった確認（どの確認で、何に了承をもらったか）

CloudFormation・CDK・Terraform でまとめて変えたときは、AI が打ったコマンドは1つでも、AWS の中ではたくさんの変更が起きる。スタックの名前と、変更セット・`terraform plan` で見せた中身を控え、作ったあとに読み取りで作られたものを一覧にする（`aws cloudformation describe-stack-resources --stack-name <名前>`、`terraform state list`）。

### 2. 作業の最後に、読み取りで今の状態を確かめる

一覧に載せる前に、作った・変えたものが今どうなっているかを読み取りだけで確かめる。控えだけで「作った」と書かない。

| 変更 | 確かめる読み取り |
|---|---|
| EC2 を作った・止めた | `aws ec2 describe-instances --instance-ids <ID> --query 'Reservations[].Instances[].[InstanceId,State.Name,Tags]'` |
| セキュリティグループのルールを足した・外した | `aws ec2 describe-security-group-rules --filters Name=group-id,Values=<sg-ID>` |
| S3 のバケットを作った・設定を変えた | `aws s3api get-bucket-location`・`get-bucket-tagging`、変えた設定の `get-*` |
| スタックをデプロイした | `aws cloudformation describe-stacks --stack-name <名前> --query 'Stacks[].StackStatus'` と `describe-stack-resources` |
| ほかのもの | そのサービスの `describe-*`・`get-*`・`list-*` |

- 失敗した変更・途中で止まった変更は、何が作られたかを特に確かめる（`run-instances` が失敗しても、一緒に作るはずだったものが残ることがある）
- 確かめられなかったもの（権限が足りない、ID が分からない）は「確かめられなかった」と書き、作られたものとも作られなかったものとも決めつけない
- 確かめる読み取りは、作業でつながっていた接続先（同じ `--profile`・`--region`）で行う。ほかのプロファイルに切り替えない

### 3. 伏せるものを伏せる

一覧は、利用者が手元に残し、人に見せることがある。次のものは一覧に書かない。返答・ファイル・issue・PR のどこでも同じ。

| もの | 書き方 |
|---|---|
| アカウント ID（12桁） | 末尾4桁だけ（`********3333`）。ARN の中のアカウント ID も同じ（`arn:aws:ec2:ap-northeast-1:********3333:instance/i-…`）。AWS の返答（`OwnerId`・`GroupOwnerId` など）に出ても写さない |
| 秘密の値（パスワード・トークン・秘密のキー）。引数の名前で決めず、値が秘密かで決める。たとえば `--secret-string`・`--secret-binary`、`SecureString` のパラメータの `--value`、`--master-user-password`・`--password`・`--new-password`、`--auth-token`、`--client-secret`、CloudFormation の `--parameters` や Terraform の `-var` に渡したパスワード、Lambda の `--environment` に入れた鍵 | 値だけを `<伏せた>` と書き、引数の名前は残す（`--value <伏せた>`）。ファイルから渡したときは `file://<Git に入らない場所のファイル>` のまま書いてよいが、手元のフルパス（利用者名が入る）は `~/` などに縮める |
| `--cli-input-json`・`--cli-input-yaml` で渡した中身 | 秘密の値が入りうるので、中身は書かず「入力を JSON で渡した（中身は省いた）」と書く。ファイルから渡したときは、ファイルの場所だけを書く |
| アクセスキー ID | 末尾4桁だけ（`AKIA************MPLE`） |
| 署名付き URL・`Authorization` の値・一時的な認証情報 | URL は署名の部分（`X-Amz-Signature` など）を伏せる。認証情報は書かない |
| EC2 の `--user-data` の中身 | 秘密の値が入りうるので、中身は書かず「user-data を渡した（中身は省いた）」と書く |
| 置いたデータの中身（氏名・連絡先・カードの番号など） | 書かない。ID と件数だけにする（aws-data-placement の「名前・ログ」と同じ） |

- 伏せるのは、一覧に写すとき。コマンドを実行するときに伏せ字を使うのではない
- 一覧の外の文（一覧の前の「〜に更新しました」、確認の中のコマンド、あとの説明）でも、秘密の値を繰り返さない。「API キーを新しい値に更新しました」のように、値に触れずに書く
- 利用者が値を引数に直接書くよう頼んだときも、一覧とファイルでは伏せる。値がその会話の記録と、動いているあいだのプロセスの一覧に残ることは、一覧の「確かめられなかったもの・書いていないもの」に1行で書く
- 一覧に「変える前の値」として秘密の値を写さない。読んでしまったときも写さず、「変える前の値は読んだが、秘密の値なので写していない」と書く
- 12桁の数字を伏せるときは、`sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'` のように、AWS の返答を通してから写す。アカウント ID を自分でコマンドの引数に書かない（aws-account-guard）
- インスタンス ID・セキュリティグループの ID・ボリューム ID などのリソースの ID は、伏せずに書く。戻し方・片付け方と CloudTrail での照らし合わせに要る

### 4. 一覧を見せる

作業の最後の返答に、次の形で並べる。変更が無かったときは、手順の「対象外のもの」のとおり1行で書く。

```
■ AWS に加えた変更の一覧（AI が書いた控え。正は CloudTrail）
  作業        検証のアカウントに EC2 を1台作り、example-web-sg に 8080 番のルールを足す
  接続先      アカウント ********3333（別名: example-dev）／区分: 検証（aws-accounts.local.md による）
              プロファイル example-dev／リージョン ap-northeast-1
  期間        2026-12-17T05:02:10Z 〜 2026-12-17T05:04:31Z（手元の時計）

■ 実行した変更
  # 日時（UTC）            結果  コマンド
  1 2026-12-17T05:02:10Z  成功  aws ec2 run-instances --image-id ami-0abcdef1234567890 --instance-type t3.micro
                                 --subnet-id subnet-0123456789abcdef0 --security-group-ids sg-0123456789abcdef0
                                 --tag-specifications 'ResourceType=instance,Tags=[{Key=CreatedBy,Value=ai-agent},…]'
                                 --profile example-dev --region ap-northeast-1
  2 2026-12-17T05:04:31Z  成功  aws ec2 authorize-security-group-ingress --group-id sg-0123456789abcdef0
                                 --ip-permissions IpProtocol=tcp,FromPort=8080,ToPort=8080,IpRanges=[{CidrIp=10.0.0.0/16}]
                                 --profile example-dev --region ap-northeast-1

■ 作った・変えた・消したもの（作業の最後に読み取りで確かめた状態）
  # 種類                         ID                       ARN                                                        状態
  1 EC2 インスタンス（作った）    i-0123456789abcdef0      arn:aws:ec2:ap-northeast-1:********3333:instance/i-0123456789abcdef0  running
    EBS ボリューム（一緒に作られた）vol-0123456789abcdef0  —                                                          in-use（消すと一緒に消える設定）
  2 セキュリティグループのルール（足した） sgr-0123456789abcdef0  —（sg-0123456789abcdef0 の中）             tcp 8080 ← 10.0.0.0/16

■ 付けたタグ
  i-0123456789abcdef0・vol-0123456789abcdef0  CreatedBy=ai-agent／Purpose=example-web-test／DeleteAfter=2026-12-24
  sgr-0123456789abcdef0                        無し（ルールにはタグを付けていない）

■ 戻し方・片付け方（新しいものから順に。実行するときは、消す操作の確認を通す）
  2 aws ec2 revoke-security-group-ingress --group-id sg-0123456789abcdef0 --security-group-rule-ids sgr-0123456789abcdef0 --profile example-dev --region ap-northeast-1
  1 aws ec2 terminate-instances --instance-ids i-0123456789abcdef0 --profile example-dev --region ap-northeast-1
    （EBS は DeleteOnTermination が true なので一緒に消える。消すと戻せない）

■ 了承を取った確認
  1 料金がかかる操作（検証）: t3.micro 1台の見積もりと止め忘れの費用を見せ、「はい」で了承（05:01 ごろ）
  2 確認の場面に当たらない（検証で、VPC の中からだけ開くため。外に開く変更ではない）

■ 確かめられなかったもの・書いていないもの
  （無ければ「無し」。変える前の値を控えていない変更、権限が足りず読み直せなかったもの、など）

■ CloudTrail で照らし合わせる（読み取りだけ。手順 5）
  aws cloudtrail lookup-events --region ap-northeast-1 --profile example-dev \
    --lookup-attributes AttributeKey=ResourceName,AttributeValue=i-0123456789abcdef0 \
    --start-time 2026-12-17T04:55:00Z \
    --query 'Events[].[EventTime,EventName,Username]' --output text
```

- 欄は全部置く。当てはまるものが無い欄は「無し」と書き、空欄にしない。分からないことは「分からない」と書き、推測で埋めない
- 失敗した変更も「実行した変更」に並べ、結果に「失敗（エラーの種類）」と書く。作られたものが残っていれば「作った・変えた・消したもの」にも並べる
- 戻し方は、変更ごとに1つずつ、新しいものから順（実行した順の逆）に書く。消す順番があるもの（EC2 を消してから EBS、NAT Gateway を消してから Elastic IP を解放する）は順番どおりにする
- 戻せない変更（消したもの、上書きした設定で前の値を控えていないもの）は「戻せない」と書き、代わりにできること（スナップショットから作り直す、など）があれば添える
- 戻し方のコマンドは、この一覧では実行しない。利用者に頼まれたら、そのとき確認の場面に当たるかを見て進める
- タグを付けていないもの・付けられないものは「無し」と書く。aws-cleanup はタグ `CreatedBy=ai-agent` で AI が作ったものを見分けるので、付いていないものは、片付けるときに探しにくいことを書く
- 「了承を取った確認」は、どの場面の確認で、何に了承をもらったかを1行で書く。確認を挟まなかった変更は、なぜ挟まなかったか（検証で料金がかからない、など）を書く

### 5. CloudTrail で照らし合わせる方法を添える

一覧の最後に、利用者が AWS の記録と照らし合わせるための読み取りのコマンドを添える。AI の控えに漏れがないか、利用者が自分で実行した変更や、ほかの人・仕組みの変更が無いかは、CloudTrail で見る。

CloudTrail のイベント履歴について、AWS の説明で確かめた決まりは次のとおり。

- イベント履歴は、リージョンごとに過去90日分の管理イベントを残す。作業したリージョンで調べる。IAM など、リージョンを持たないサービスの記録をどのリージョンで見るかは、CloudTrail ユーザーガイドの「Global service events」で確かめる
- データイベント（S3 のオブジェクトの読み書き、Lambda の呼び出しなど）は、イベント履歴に出ない。見るには、証跡（trail）か CloudTrail Lake で記録している必要がある。証跡を新しく作るのは料金がかかる設定の変更なので、この Skill では作らない。勧めるときは aws-cost-guard の見積もりを通す
- イベント履歴を見る（`lookup-events` を実行する）のに、CloudTrail の料金はかからない
- `lookup-events` の条件（`--lookup-attributes`）は、1回に1つだけ指定できる。使えるのは `EventId`・`EventName`・`ReadOnly`・`Username`・`ResourceType`・`ResourceName`・`EventSource`・`AccessKeyId`。値は大文字と小文字を区別する
- 問い合わせは、1つのアカウント・リージョンにつき毎秒2回まで。1ページは最大50件。何度も呼ぶときは間を空ける
- 記録が届くまでの時間について、AWS は、証跡のログは API の呼び出しから平均で約5分で届けるが保証はしない、としている。イベント履歴に出るまでの時間は書かれていない。作業の直後に見つからなければ、時間を置いて見直す
- `lookup-events` には `cloudtrail:LookupEvents` の権限が要る。AWS 管理ポリシー `ViewOnlyAccess` に入っている

照らし合わせ方は次の3つ。どれも読み取りだけ。

```bash
# 1. 作ったもの・変えたものの ID ごとに、そのリソースへの操作を見る
aws cloudtrail lookup-events --region <リージョン> --profile <プロファイル> \
  --lookup-attributes AttributeKey=ResourceName,AttributeValue=<ID（i-… や sg-…）> \
  --start-time <作業を始めた時刻の少し前> \
  --query 'Events[].[EventTime,EventName,Username]' --output text

# 2. 作業の時間に、そのリージョンで起きた変更の操作を全部見る（ReadOnly=false で読み取りを除く）
aws cloudtrail lookup-events --region <リージョン> --profile <プロファイル> \
  --lookup-attributes AttributeKey=ReadOnly,AttributeValue=false \
  --start-time <作業を始めた時刻の少し前> --end-time <作業を終えた時刻の少しあと> \
  --query 'Events[].[EventTime,EventName,Username,Resources[0].ResourceName]' --output text

# 3. 2 の結果を、AI が使ったセッションだけに絞る（条件は1つしか指定できないので、--query で絞る）
#    イベントの全文（CloudTrailEvent）の userIdentity.principalId には、一時的な認証情報ならセッション名が入る
aws cloudtrail lookup-events --region <リージョン> --profile <プロファイル> \
  --lookup-attributes AttributeKey=ReadOnly,AttributeValue=false \
  --start-time <…> --end-time <…> \
  --query "Events[?contains(CloudTrailEvent, '<get-caller-identity の Arn の最後の部分（セッション名）>')].[EventTime,EventName,Resources[0].ResourceName]" --output text
```

- 照らし合わせて見るのは、次の3つ。AI の一覧にあって CloudTrail に無いもの（届くのが遅れている、リージョンが違う、または一覧の誤り）、CloudTrail にあって AI の一覧に無いもの（AI の書き漏れ、利用者やほかの仕組みの変更）、結果の食い違い（一覧で成功なのに CloudTrail に `errorCode` がある、など）
- 食い違いがあれば、そのまま利用者に見せ、どちらが正しいかを決めつけない。CloudTrail の記録を正とする
- イベントの全文（`CloudTrailEvent`）には、アカウント ID や IP アドレス、利用者の名前が入る。全文を見るときは、返答やファイルに写す前に `sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'` を通し、要るところだけを抜き出す
- `Username` に入るのは、AWS の説明では呼び出した利用者の名前かロールの名前。同じロールを人と AI が使っていると、`Username` だけでは見分けられない。一時的な認証情報なら、イベントの全文の `userIdentity.principalId` にセッション名が入るので、上の 3 のようにセッション名で絞る。見分けやすくしたいなら、AI に使わせるセッションに分かる名前を付けるよう勧める（ログインの設定は利用者がする）
- AI の作業を CloudTrail で調べるのに、作業でつながっていたものと別のプロファイルに切り替えない。権限が足りずに断られたら「確かめられなかった」と書き、利用者にコンソールの CloudTrail の「イベント履歴」で見てもらう

あとで片付けるときは aws-cleanup がタグで AI の作ったものを探し、鍵が漏れたときは aws-key-leak が CloudTrail で鍵の ID ごとに調べる。この一覧は、そのときの手がかり（ID・リージョン・時刻）になる。

### 6. ファイルに残すよう頼まれたとき

既定では、一覧は会話の最後に見せるだけにする。ファイルには書かない。利用者が「ファイルに残して」と頼んだときだけ、次の順で書く。

1. 置き場所を決める。頼まれていなければ、プロジェクトの直下の `aws-changes.local.md` を提案する（`aws-accounts.local.md` と同じく、Git に入れない手元のファイル）。利用者が場所を指定したら、それに従う
2. Git に入らない場所かを確かめる。書く前に、置き場所のフォルダで次を実行する

   ```bash
   git rev-parse --is-inside-work-tree   # Git のリポジトリの中か
   git check-ignore -v <ファイルの場所>  # 無視される設定があれば、その行が出る
   ```

   - `git check-ignore` が、どの `.gitignore` のどの行で無視されるかを出したら、書いてよい
   - 何も出ない（無視されない）なら、書かずに止まる。`.gitignore` に `aws-changes.local.md`（または `*.local.md`）を足すか、Git の外の場所に置くかを利用者に聞く。`.gitignore` を足すのは了承を得てから。足したあと、もう一度 `git check-ignore -v` で確かめてから書く
   - そのファイルがすでに Git に入っている（`git ls-files --error-unmatch <ファイルの場所>` が成功する）なら、`.gitignore` に足しても無視されない。書かずに止まり、そのことを伝える
   - Git のリポジトリの外なら、Git に入ることはない。ただし、共有のフォルダ（同期されるフォルダなど）かどうかは利用者に確かめてもらう
3. 書く。手順 4 の一覧を、手順 3 で伏せたまま書く。ファイルの中でもアカウント ID は末尾4桁にする。すでにファイルがあれば、上書きせず末尾に足す（見出しに作業の日時を入れる）
4. 書いたあと、書いたファイルの場所と、`git status --short` でそのファイルが変更として出ないことを見せる

- 公開リポジトリ・issue・PR・チャットに貼るときも、伏せたまま貼る。本物の ID（インスタンス ID など）は、公開の場所には貼らないよう伝える
- 記録を AWS に置く（S3 に上げる、DynamoDB に書く、など）ことは、この Skill ではしない。置き場所を作るのは料金がかかる操作で、置くなら aws-data-placement の手順を通す

## してはいけないこと

- AWS の状態を変える操作をしたのに、最後に一覧を出さない。失敗した変更を一覧から外す
- 控えずに記憶だけで一覧を作る。読み取りで確かめていないものを「作った」「消した」と書く
- 一覧・ファイル・issue・PR に、アカウント ID の12桁、秘密の値、アクセスキー ID の全部、user-data の中身、置いたデータの中身を書く
- 変える前の値を控えるために、秘密の値を読む（`get-secret-value`・`get-parameter --with-decryption` など）
- 記録のために AWS を変える（タグを足す・証跡を作る・ログの設定を変える）
- 戻し方のコマンドを、確認を通さずに実行する
- ファイルに残すときに、`git check-ignore` で Git に入らない場所かを確かめずに書く。今あるファイルを上書きする。了承を得ずに `.gitignore` を書き換える
- AI の一覧を正として、CloudTrail との食い違いを AI の都合のよいほうに決める
- CloudTrail を調べるために、別のプロファイルに切り替える
- この Skill のために、新しい確認の場面を挟む

## 確かめた公式の説明

この Skill の挙動と値は、次のページ（2026年12月17日に確かめた）に基づく。AWS が更新するので、使う前に最新のページで確かめるよう勧める。

- AWS CloudTrail ユーザーガイド: Working with CloudTrail event history（リージョンごとに過去90日分の管理イベント、データイベントは出ない、イベント履歴を見るのに CloudTrail の料金はかからない）、How CloudTrail works（`lookup-events` の実行に CloudTrail の料金はかからない、ログは平均で約5分で届けるが保証しない）、Looking up events with the AWS CLI（条件は1回に1つ、使える条件の名前、値は大文字と小文字を区別する）、CloudTrail userIdentity element（一時的な認証情報では `principalId` にセッション名が入る、ARN の最後に呼び出した利用者やロールが入る）、Viewing recent management events with the console（User name はユーザー・ロールの名前・サービスロールなど）
- AWS CloudTrail API リファレンス: LookupEvents（条件は1つだけ、毎秒2回まで、1ページは1〜50件、過去90日）、Event（`Username` は呼び出した利用者の名前かロールの名前）
- AWS Managed Policy Reference: ViewOnlyAccess（`cloudtrail:LookupEvents` を含む）
- AWS CLI リファレンス: `ec2 revoke-security-group-ingress`（`--security-group-rule-ids` でルールを指定して外せる）、`ec2 describe-security-group-rules`
