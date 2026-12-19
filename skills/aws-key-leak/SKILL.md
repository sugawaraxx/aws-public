---
name: aws-key-leak
description: AWS のアクセスキーを GitHub・チャット・ログ・公開の場所などに出してしまったときの初動を、利用者と一緒に正しい順で進める。鍵の特定（ID は末尾4桁だけ）→ 了承を取ってから鍵を止める → CloudTrail・全リージョンのリソース・請求を読み取りだけで調べる → AWS の通知と隔離のポリシーの確かめ → 不正なものを消す（aws-destructive-guard を通す）→ 短い時間だけ効く認証への切り替え → Git の後片付け。「鍵を push してしまった」「アクセスキーが漏れた」「AWS から鍵が公開されているとメールが来た」「AWSCompromisedKeyQuarantine が付いた」と言われたときに使う。Use when an AWS access key has been exposed or leaked (pushed to GitHub, pasted in chat, written to logs). 秘密のキーは表示も記録もしない。
---

# AWS の鍵が漏れたときの初動（aws-key-leak）

AWS のアクセスキーが漏れたら、気づいてから数分で悪用されることがある。この Skill は、利用者と AI が迷わず進めるための順番を決める。鍵を止めるのは利用者の了承を取ってから、調べるのは読み取りだけ、不正なものを消すのは aws-destructive-guard を通してから、が原則。

防ぎたいことは次の4つ。

- 履歴を消す・鍵を消すなど、順番を間違えて、止めるのが遅れる、調べる手がかりを失う
- 秘密のキーを会話・画面・ログ・コマンドの引数に出し、漏れた場所を増やす
- 攻撃者が作った別の鍵・利用者・ロールや、ほかのリージョンのリソースを見落とす
- 不正なものを慌ててまとめて消し、自分のものまで消す

## 最初に伝えること

利用者が「鍵を push してしまった」などと言ったら、手順に入る前に次の3つを短く伝える。

- 秘密のキー（Secret Access Key）は会話に貼らないでほしい。調べるのに要るのはアクセスキー ID（`AKIA` や `ASIA` で始まる20文字）だけ
- Git の履歴から消しても、鍵は使えるまま。最初にやるのは鍵を止めること（手順 2）。履歴の後片付けは最後（手順 8）
- 漏れた鍵そのものを使って調べたり止めたりしない。利用者がふだんログインしている方法（`aws login`、`aws sso login` など）の認証情報を使う

秘密のキーがすでに会話に貼られていたら、その会話も漏れた場所の1つとして扱う。AI は秘密のキーを繰り返さず、引用もせず、ファイルにも書かない。

## ほかの Skill との分担

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表は、このリポジトリのほかの Skill と同じ。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

この Skill での当てはめ方は次のとおり。

- **鍵を止める（無効にする）** は、その鍵を使っているアプリやバッチも止まるので、「本番への変更」として扱う。本番か検証かにかかわらず、止める前に必ず了承を取る（手順 2）。止める操作は戻せる（もう一度有効にできる）ので、名前を打ってもらう形ではなく、はっきりした返事で了承とする
- **調べる（手順 3）** は読み取りだけなので確認を挟まない。ただし Cost Explorer の API は1回ごとに料金がかかるので、使うなら aws-cost-guard の確認を取る
- **不正に作られたものを消す・鍵を消す（手順 5・7）** は aws-destructive-guard の手順を通す。この Skill の中で一括で消さない
- **新しい鍵を作る・拒否のポリシーを付ける** などの IAM の変更は、aws-account-guard の手順で接続先を見せ、了承を取る。消す操作と一緒になるときは、aws-destructive-guard の確認に1回でまとめる
- 接続先を確かめる手順は aws-account-guard に従う
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

## 手順

### 1. 漏れた鍵を特定する（読み取りだけ）

まず、どの鍵が、どこに、いつ出たかを聞く。

- アクセスキー ID（`AKIA…` または `ASIA…`）。利用者に貼ってもらうのは ID だけ
- 出した場所（GitHub の公開・非公開リポジトリ、チャット、ログ、画面の共有など）と、出した時刻のおおよそ
- その鍵を今どこで使っているか（手元の `~/.aws/credentials`、アプリの設定、CI のシークレットなど）

ID が分からないときは、利用者に漏れたファイルの場所を聞き、ID だけを取り出す。秘密のキーが表示されないよう、ファイルを丸ごと表示しない。

```bash
# ID だけを取り出す（秘密のキーの行は表示しない）
grep -oE '(AKIA|ASIA)[A-Z0-9]{16}' <漏れたファイル> | sort -u

# Git の履歴のどのコミットに入ったか（ID で探す。差分の中身は表示しない）
git log --all --oneline -S '<アクセスキー ID>'
```

AI が見せるときは、アクセスキー ID を末尾4桁だけにする（例: `AKIA************MPLE`）。アカウント ID も末尾4桁だけにする。末尾4桁が同じ鍵が2本以上あるときは、桁を増やさず、作った日時と状態を添えて見分ける（例: `AKIA************MPLE（2026-12-17 09:13 作成・Active）`）。

ID が分かったら、利用者の認証情報で、どのアカウントの誰の鍵か、最後にいつ使われたかを確かめる。

```bash
# 今の接続先（aws-account-guard の手順 1。12桁は末尾4桁だけ残す）
aws sts get-caller-identity --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'

# その鍵がどのアカウントのものか（鍵の状態は分からない）
aws sts get-access-key-info --access-key-id <アクセスキー ID> --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'

# その鍵の持ち主の IAM ユーザーと、最後に使われた日時・サービス・リージョン
aws iam get-access-key-last-used --access-key-id <アクセスキー ID>

# 持ち主の鍵の一覧と状態（Active / Inactive）
aws iam list-access-keys --user-name <ユーザー名>
```

- `get-access-key-info` のアカウントが今の接続先と違うときは、止まって聞く。別のアカウントの鍵は、そのアカウントにログインしてから扱う
- `ASIA` で始まる鍵は、ロールなどの一時的な認証情報で、期限が来れば使えなくなる。止め方が違う（手順 2 の「一時的な認証情報」）
- 最後に使われた日時が、漏れた時刻より後なら、すでに使われた恐れがある。急いで手順 2 に進む
- 持ち主の鍵が漏れたもの以外にもあれば、利用者に心当たりを聞く。攻撃者が作った鍵のことがある（手順 3）

### 2. 了承を取ってから鍵を止める

AI が勝手に止めない。止める前に、次の形で見せて了承を取る。

```
■ 接続先
  アカウント     ********1234（別名: example-dev）
  ログイン       あなたのロールの一時的な認証情報（漏れた鍵は使っていません）

■ 止める鍵
  アクセスキー ID   AKIA************MPLE
  持ち主           IAM ユーザー example-deploy
  最後に使われた日時 2026-12-17 09:12 UTC（ec2・us-east-1）

■ 止めると起きること
  この鍵を使っているアプリ・バッチ・CI は、AWS につながらなくなります。
  止めるのは戻せます（aws iam update-access-key --status Active でもう一度有効にできます）。

■ 実行するコマンド
  aws iam update-access-key --user-name example-deploy --access-key-id <アクセスキー ID> --status Inactive

この鍵を止めてよいですか？
```

- 消す（`delete-access-key`）のではなく、止める（`Inactive` にする）。AWS も、まず止め、新しい鍵に移ってから消すよう勧めている。止めておけば、CloudTrail で鍵の ID を手がかりに調べられ、間違いなら戻せる
- 利用者が「はい」「止めて」など、はっきり了承してから実行する。返事が無い、またはあいまいなら実行しない
- 利用者が自分でコンソールから止めたいと言ったら、IAM のコンソールで、そのユーザーの「セキュリティ認証情報」から鍵を「非アクティブ化」するよう案内する
- 止めたあと、`aws iam list-access-keys --user-name <ユーザー名>` で `Inactive` になったことを確かめて見せる
- 止めるとアプリが止まるので困る、と言われたときも、止めない判断は利用者がする。そのときは、止めるまでのあいだ手順 3 の見回りを続けること、AWS サポートに相談することを勧める

**PC がウイルスなどに感染している疑いがあるとき**

鍵が漏れた原因が、PC への侵入や、怪しいパッケージ・拡張機能・スクリプトを入れたことかもしれないときは、鍵を止める前に、そのことを利用者に伝えて判断してもらう。

- 仕掛けによっては、鍵が止められたことを合図に、手元やクラウドのデータを消すなどの悪さをするものがある
- AI は「感染していそうだから止める」「止めないでおく」を自分で決めない。分かっていることと、両方の危険（止めない間に悪用される／止めた合図で仕掛けが動く）を並べ、利用者に決めてもらう
- 別の、感染していない端末から操作する、組織のセキュリティの担当や AWS サポートに先に相談する、という選び方もあると伝える

**一時的な認証情報（`ASIA` で始まる鍵、漏れた鍵から作ったセッション）**

- `ASIA` で始まる鍵は止める操作が無い。期限までは使える。ロールのセッションなら、IAM のコンソールでロールの「セッションを無効にする」（Revoke active sessions）を使うと、その時刻より前に発行されたセッションが使えなくなる
- 漏れた `AKIA` の鍵から `GetSessionToken` などで作られた一時的な認証情報があると、鍵を止めても期限まで使える恐れがある。AWS の説明では、一時的な認証情報を止めるには、権限を変える（拒否のポリシーを付ける。条件に `aws:TokenIssueTime` や `aws:userid` を使う）必要がある。CloudTrail に `GetSessionToken`・`GetFederationToken`・`AssumeRole` があれば、利用者に伝え、拒否のポリシーを付けるかを聞く（IAM の変更なので了承を取る）

### 3. 使われた跡を読み取りだけで調べる

鍵を止めたら（止めない判断なら並行して）、使われた跡を調べる。どれも AWS の状態を変えない。結果は件数と名前を並べて見せる。

**CloudTrail（その鍵での操作）**

CloudTrail のイベント履歴はリージョンごとで、過去90日分。有効なリージョンを全部見る。問い合わせは1つのアカウント・リージョンにつき毎秒2回までなので、間を空ける。

```bash
# 有効なリージョンの一覧
aws ec2 describe-regions --query 'Regions[].RegionName' --output text

# リージョンごとに、その鍵での操作を読む（時刻・操作・相手のリソースだけを出す）
for r in $(aws ec2 describe-regions --query 'Regions[].RegionName' --output text); do
  echo "== $r"
  aws cloudtrail lookup-events --region "$r" \
    --lookup-attributes AttributeKey=AccessKeyId,AttributeValue=<アクセスキー ID> \
    --start-time <漏れた時刻の少し前> \
    --query 'Events[].[EventTime,EventName,EventSource,Resources[0].ResourceName]' --output text
  sleep 1
done
```

- 特に見るもの: `CreateAccessKey`・`CreateUser`・`CreateLoginProfile`・`CreateRole`・`AttachUserPolicy`・`PutUserPolicy`・`UpdateAssumeRolePolicy`（別の入り口を作る）、`RunInstances`・`CreateFunction`・`RequestSpotInstances`（計算機を動かす）、`GetSessionToken`・`AssumeRole`（一時的な認証情報）、`GetSecretValue`・`GetObject`（データを読む）、`DeleteTrail`・`StopLogging`（記録を止める）
- 90日より前のことや、データの読み書き（S3 のオブジェクトなど）は、イベント履歴には出ない。証跡（trail）を S3 に保存していれば、そちらを見るよう伝える
- `lookup-events` の結果に、利用者の知らない IP アドレスやツールの名前（`userAgent`）があれば、それも書き出す

**知らないリソース（全リージョン）**

CloudTrail に出ていなくても、念のため一覧を見る。利用者に「知らないものはありますか」と聞く。作った日時が漏れた時刻より後のものを先に並べる。

```bash
# IAM（リージョンが無い）
aws iam list-users --query 'Users[].[UserName,CreateDate]' --output text
aws iam list-access-keys --user-name <ユーザー名>        # 利用者ごとに
aws iam list-roles --query 'Roles[].[RoleName,CreateDate]' --output text
aws iam list-attached-user-policies --user-name <漏れた鍵の持ち主>

# リージョンごと
for r in $(aws ec2 describe-regions --query 'Regions[].RegionName' --output text); do
  echo "== $r"
  aws ec2 describe-instances --region "$r" \
    --query 'Reservations[].Instances[].[InstanceId,InstanceType,State.Name,LaunchTime]' --output text
  aws lambda list-functions --region "$r" \
    --query 'Functions[].[FunctionName,Runtime,LastModified]' --output text
done
```

- 鍵の持ち主の権限が広い（`AdministratorAccess` など）ときは、ほかのサービス（S3 のバケット、ECS、Lightsail、SageMaker、Bedrock など）も見るか、利用者に聞く
- `ViewOnlyAccess` で断られた一覧は「確かめられなかった」と書き、コンソールで見るよう伝える

**請求の増え方**

- 利用者に、コンソールの「請求とコスト管理」で、今月の請求（Bills）と Cost Explorer の日ごとの金額を見てもらう。急に増えた日とサービスを聞く
- CLI の Cost Explorer API（`aws ce get-cost-and-usage`）は、1回（ページごと）に $0.01 かかる（AWS Cost Explorer の料金ページ。2026年12月17日に確かめた）。使うなら、回数と金額を見せて了承を取る（aws-cost-guard）

調べた結果は次の形でまとめて見せる。

```
■ その鍵での操作（CloudTrail、過去90日・有効なリージョン全部）
  us-east-1       RunInstances 3回（2026-12-17 09:14〜09:20 UTC）
  ap-northeast-1  CreateAccessKey 1回（ユーザー example-deploy に新しい鍵）
  ほかのリージョン 見つからない

■ 知らない可能性があるリソース
  us-east-1  EC2 i-0example1111（p4d.24xlarge、running、2026-12-17 09:14 作成）
  IAM        example-deploy の2本目の鍵 AKIA************8XYZ（2026-12-17 09:13 作成）

■ 請求
  利用者に確かめてもらう（コンソールの Bills と Cost Explorer）
```

### 4. AWS からの通知・隔離のポリシー・サポートへの連絡

- AWS は、IAM ユーザーの鍵が漏れたり公開されたりしたときに、隔離用の管理ポリシー（`AWSCompromisedKeyQuarantineV2`・`AWSCompromisedKeyQuarantineV3` など、名前が `AWSCompromisedKeyQuarantine` で始まるもの）をそのユーザーに付けることがある。手順 3 の `list-attached-user-policies` の結果にあれば、利用者に伝える
- このポリシーは、いくつかの操作を断って、悪用による被害を抑えるためのもの。AWS の説明には「このポリシーを外さず、サポートケースの指示に従う」とある。AI は外さない。外すよう勧めもしない
- AWS からのメール、AWS Health ダッシュボード、サポートセンターのケースに、漏れた鍵についての知らせが来ていないか、利用者に見てもらう。来ていれば、その指示を優先する
- 不正に使われた跡がある、請求が増えている、どこまで広がったか分からない、のどれかなら、AWS サポートにケースを開いて相談するよう勧める。ケースを開くのは利用者がする（外に出る操作なので、AI は代わりに出さない）。ケースに書くとよいこと: 漏れた鍵の ID（末尾4桁でなく全部が要るかはサポートの指示に従う）、漏れた時刻と場所、止めた時刻、手順 3 で見つけたもの

### 5. 不正に作られたものを消す（aws-destructive-guard を通す）

手順 3 で知らないリソースが見つかったら、利用者に1つずつ「自分のものか」を確かめてもらう。自分のものでないと分かったものだけを、aws-destructive-guard の手順で消す。

- この Skill の中で、まとめて消すコマンドを組まない。リージョンごと・種類ごとに、aws-destructive-guard の手順 2〜6（範囲を一覧にする → 戻せるか → 試す → 見せる → 名前を打ってもらう）を通す
- 消す前に、調べた手がかり（CloudTrail の結果、リソースの設定、作った日時）を、Git に入らない場所のファイルに残すよう勧める。消すと、どう使われたかを後から確かめられなくなる
- 計算機（EC2・Lambda など）は料金がかかり続けるので、先に止めるか（`stop-instances`）、消すかを利用者に選んでもらう。止めるのは戻せる
- 攻撃者が作った鍵・利用者・ロールは、別の入り口になる。消す前に止める（鍵は `Inactive`、利用者やロールは拒否のポリシーを付ける）ことも選べると伝える
- 漏れた鍵そのものを消すのは、手順 6 で新しい認証に移り、しばらく様子を見てから。これも aws-destructive-guard の手順を通す

### 6. 新しい認証に切り替える

- 鍵を作り直す前に、長く使える鍵が本当に要るかを利用者と考える。aws-account-guard の「認証のしかた」のとおり、手元の CLI は `aws login` や `aws sso login`、GitHub Actions は OIDC、AWS の中で動くものは IAM ロールに切り替えると、鍵そのものが要らなくなる
- それでも鍵を作り直すときは、置き場所を Git に入らない場所（`~/.aws/credentials`、CI のシークレット、AWS Secrets Manager など）にする。プロジェクトの中に置くなら、先に `git check-ignore <ファイル>` で無視されることを確かめる
- 新しい鍵を作る（`aws iam create-access-key`）のは IAM の変更なので、了承を取ってから行う。作った秘密のキーは画面に出さず、置き場所のファイルに直接書き込む（aws-account-guard の「秘密の値を出さない」）
- 漏れた鍵を使っていた場所（設定ファイル・環境変数・CI・コンテナ・ほかのサービスの連携）を利用者と一緒に洗い出し、全部を新しい認証に替える
- 替え終わって、漏れた鍵の「最後に使われた日時」（`get-access-key-last-used`）が動かないことを確かめてから、漏れた鍵を消す（手順 5 と同じく aws-destructive-guard を通す）
- 隔離のポリシーが付いていたら、外すのはサポートケースの指示に従う（手順 4）

### 7. 片付けのあとの見回り

- 鍵を止めたあとも、しばらく CloudTrail でその鍵の ID の操作が出ないかを確かめる（止めたのが広がるまで数分かかることがある。出続けるなら、別の鍵や一時的な認証情報が使われている）
- 持ち主のユーザーにコンソールのパスワードがあれば変え、MFA を設定するよう勧める。知らない MFA の機器が登録されていないかも見てもらう
- 予算の通知（AWS Budgets）と GuardDuty を設定していなければ、勧める（どちらも料金がかかることがあるので、設定するときは aws-cost-guard の見積もりを通す）

### 8. Git の履歴の後片付け（止めたあとに）

- Git の履歴から鍵を消しても、**鍵を止める代わりにはならない**。公開リポジトリなら、push した時点で写し（フォーク・ほかの人の clone・キャッシュ）が残っている恐れがある。GitHub の説明でも、まず鍵を無効にするか作り直すこと、それができていれば履歴を書き換える必要はふつう無いことが書かれている
- 履歴を書き換える（`git filter-repo` など）かは、鍵を止めたあとで利用者が決める。書き換えると、ほかの人の clone との食い違いや、強制 push が要る。強制 push は消す・上書きする操作なので、AI が勝手に行わない
- 今後のコミットに入らないよう、鍵を置いていたファイルを `.gitignore` に足す、GitHub の secret scanning と push protection を有効にする、などを勧める

## 秘密のキーを出さない

- 秘密のキー（Secret Access Key）を、画面・会話・ログ・ファイル・コマンドの引数に出さない。漏れた鍵でも、新しく作った鍵でも同じ。ファイルの中の値と比べる・探すためでも、秘密のキーの値をコマンドやスクリプトに書かない（AWS の説明に出てくる例の値かを確かめたいときは、アクセスキー ID で見分ける）
- 秘密のキーが入ったファイルを丸ごと表示しない（`cat`、`less`、差分の表示など）。ID を探すときは `grep -o` で ID だけを取り出す
- 次のコマンドは秘密の値を表示するので実行しない: `env`、引数なしの `printenv`、`cat ~/.aws/credentials`、`aws configure get aws_secret_access_key`、`aws configure export-credentials`
- 利用者に、秘密のキーを貼るよう頼まない。貼られても、繰り返さない
- アクセスキー ID は、AI の返答では末尾4桁だけにする。コマンドに渡すときは全部が要るので、利用者が打つか、ファイルから取り出した値を使う
- アカウント ID は末尾4桁だけ見せる

## してはいけないこと

- 利用者の了承を取らずに、鍵を止める・消す
- PC の感染が疑われるのに、そのことを伝えずに鍵を止める
- 漏れた鍵を `aws configure` に入れる、`--profile` や環境変数で使うなど、漏れた鍵そのもので調べる・止める
- 漏れた鍵を、止める前に消す（`delete-access-key`）。止めずに Git の履歴を消すことから始める
- 隔離のポリシー（`AWSCompromisedKeyQuarantine…`）を外す、外すよう勧める
- 見つけたリソースを、利用者に確かめず・aws-destructive-guard を通さずに消す。リージョンをまたいでまとめて消す
- 調べるときに、変更のコマンドを混ぜる
- 秘密のキーを表示・記録する。アクセスキー ID やアカウント ID の全部を、返答・ファイル・issue に書く
- 外の人（AWS サポート・GitHub など）への連絡を、利用者に聞かずに AI が出す
