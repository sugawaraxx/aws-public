---
name: aws-alerts-starter
description: AWS に作ったアプリが壊れても誰も気づかない、を防ぐために、最低限の数の通知を決めて作り、メールや Slack に届くことを確かめる。すでにある通知（CloudWatch のアラーム・SNS のトピックと購読・Budgets の通知・Slack などへの送り先）を読み取りだけで確かめて重ねて作らず、「利用者が困ること」（アプリが開けない、エラーが続く、DB の容量が少ない、証明書の期限、思わぬ料金）から通知を決める。CPU 使用率などは調べる手がかりとして残し、すぐ人を呼ぶ通知にしない。通知の中に、本番か検証か・何が起きているか・最初に見るもの・次にやることを載せる。「何かあったら気づけるようにしたい」「アラートを入れたい」「監視を入れて」「落ちたら通知が欲しい」「Slack に通知したい」と言われたときに使う。Use to set up a minimal set of AWS alerts that reach email or Slack, based on what users would notice, after checking existing alarms read-only. ダッシュボード・ログの調べ方・トレースなど監視の設計の細部は扱わない。
---

# 最低限の通知を決めて作る（aws-alerts-starter）

AWS にアプリを作ったあと、壊れたことに利用者からの連絡で気づく、を防ぐ。まず「利用者が困ること」から通知を決め、最小の数で作り、テストの通知で届くことを確かめるまでを手伝う。通知を増やしすぎて誰も見なくなることも防ぐ。

防ぎたい事故は次の5つ。

- アラームが1つも無く、アプリが開けない・エラーが続いていることに、利用者からの連絡で気づく
- CPU 使用率などのアラームを大量に作り、毎日鳴るので誰も見なくなる。本当に困ったときの通知も読まれない
- 通知は作ったが、メールの購読を確かめておらず（`PendingConfirmation`）、誰にも届いていない
- 通知に「何が起きたか」しか無く、本番か検証か、何を見て、次に何をすればよいかが分からない
- すでにあるアラームや Budgets の通知と同じものを重ねて作り、同じ通知が何通も届く・料金が二重にかかる

監視の設計の細部（ダッシュボード、ログの調べ方、トレース、異常検出の使い方）は扱わない。AWS 公式の Skill（監視）が入っていれば、そちらに任せる。この Skill は、「まず何を通知するかを決めて、最小の数で作る」ことと、届くことの確かめだけを決める。

## 対象になる頼みごと

- 「何かあったら気づけるようにしたい」「落ちたら通知が欲しい」「アラートを入れたい」「監視を入れて」
- 「Slack に AWS の通知を出したい」「通知がメールに来ない」
- 「通知が多すぎて見ていない。減らしたい」（手順 2〜4 で今の通知を確かめ、利用者が困ることに当たらないものを減らす案を出す。消すのは aws-destructive-guard を通す）

## ほかの Skill との分担

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表は、このリポジトリのほかの Skill と同じ。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

この Skill での当てはめ方は次のとおり。

- **確かめる（手順 1〜3）** は読み取りだけなので、確認を挟まない
- **作る（手順 6）** は、アラームが1つごとに時間単位で料金がかかり、SNS は届けた数でかかるので「料金がかかる操作」として扱う。aws-cost-guard の見積もりを確認に並べ、1回だけ了承を取る。本番のアカウントに作るときは、接続先（本番であること）をその確認の先頭に並べ、本番への変更の確認を別に挟まない
- **テストの通知（手順 7）** は、作るときの確認に「送るテストとそのコマンド」を並べておき、同じ了承で送る。本番のアラームの状態を一時的に変えるテスト（`set-alarm-state`）は、届け先の全員に通知が行くので、確認にそう書く
- 作るのは、アラーム・SNS のトピックと購読・Budgets の通知・Slack などへの送り先の設定で、何も消さず、外に開かない。了承は「はい」などのはっきりした返事でよい。すでにあるアラームや Budgets を作り直す・上書きする（同じ名前で `put-metric-alarm` する、予算の通知を置き換える）なら「消す・上書きする操作」にも当たるので、同じ確認に上書きされる中身を並べ、名前を打ってもらう形（aws-destructive-guard）にする
- **通知を減らす**（アラームを消す、購読を外す）のは消す操作なので、aws-destructive-guard の確認を通す
- 接続先を確かめる手順は aws-account-guard に従う。入っていなければ、少なくとも `aws sts get-caller-identity` で確かめる。アカウント ID は末尾4桁だけ見せ、コマンドの引数に書かない（Budgets のように ID が要る操作は `--account-id "$(aws sts get-caller-identity --query Account --output text)"` で渡す。ARN を渡す操作は、AWS が返した ARN をそのまま使う）
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

## 手順

### 1. 接続先と、通知の届け先を決める

aws-account-guard の手順で、アカウント（末尾4桁）・プロファイル・リージョン・本番か検証かを確かめる。認証情報が無い・期限切れなら、調べずに止まり、利用者に自分でログインしてもらう。ほかのプロファイルに切り替えて試さない。

次に、利用者に聞いて決める。決まっていないものを AI が勝手に決めない。

| 決めること | 聞き方 |
|---|---|
| 守りたいアプリ | 「どのアプリが使えなくなると困りますか」。手順 2 の一覧から当てはまるものを見せて選んでもらう |
| 誰に届けるか | メールなら宛先、Slack なら送る先のチャンネル。夜中や休みの日に見る人がいるか |
| 本番と検証の分け方 | 本番だけ通知するか、検証も通知するか。検証も通知するなら、本番とは別の届け先にするよう勧める（同じ届け先に混ざると、本番の通知が埋もれる） |

- メールの宛先は、確認とコマンドの中でだけ使う。Git に入るファイル（Terraform・CDK のコード、README）に書くときは、利用者に聞いてから書く。公開のリポジトリなら変数や Git に入れない設定に分けるよう勧める
- Slack の送り先のチャンネル名・ID は、利用者に教えてもらう。AI が推測しない

### 2. 守るものを一覧にする

次の読み取りだけで、通知の候補になるものを集める。

| 種類 | 一覧の取り方（読み取りだけ） |
|---|---|
| ロードバランサー | `aws elbv2 describe-load-balancers`、`describe-target-groups`（`LoadBalancerArns`・`HealthCheckPath`）、`describe-listeners --load-balancer-arn <ARN>`（HTTPS のリスナーの `Certificates`） |
| ECS | `aws ecs list-clusters`、`list-services --cluster <名前>`、`describe-services`（`desiredCount`・`runningCount`・`loadBalancers[].targetGroupArn`） |
| RDS・Aurora | `aws rds describe-db-instances` の `AllocatedStorage`・`MaxAllocatedStorage`（ストレージの自動拡張）・`Engine`。Aurora は `describe-db-clusters` |
| 証明書 | ロードバランサーの HTTPS のリスナーの `Certificates` と、CloudFront の `ViewerCertificate`（`us-east-1` の証明書）から、使っている証明書を見つける。それぞれ `aws acm describe-certificate --certificate-arn <ARN>` の `Type`（`AMAZON_ISSUED`・`IMPORTED`）・`InUseBy`・`NotAfter`・`RenewalEligibility` を見る。`aws acm list-certificates` は、既定では RSA_2048 の証明書しか返さない |
| Lambda・API Gateway | `aws lambda list-functions`、`aws apigatewayv2 get-apis`（ロードバランサーを使わないアプリのとき） |

- 表に無い種類（EC2 だけで動かしている、App Runner、Amplify など）を見つけたら、「この Skill では通知の決め方を決めていない」と書き、利用者が困ることの表（手順 4）のどれに当たるかだけを考える
- 数が多いときは、種類ごとの件数と名前を見せ、手順 1 で選んだアプリにつながるものだけに絞る

### 3. すでにある通知を確かめる

作る前に、今ある通知を読み取りだけで確かめる。重ねて作らないためと、届かない通知を見つけるため。

| 確かめるもの | 読み方 |
|---|---|
| CloudWatch のアラーム | `aws cloudwatch describe-alarms` の `MetricAlarms`・`CompositeAlarms`。それぞれの `AlarmName`・`Namespace`・`MetricName`・`Dimensions`・`StateValue`・`ActionsEnabled`・`AlarmActions`・`OKActions` |
| SNS のトピックと購読 | `aws sns list-topics`、`list-subscriptions-by-topic --topic-arn <ARN>`（`Protocol`・`SubscriptionArn`。`PendingConfirmation` はまだ届かない）、`get-topic-attributes`（`KmsMasterKeyId`・`Policy`） |
| Budgets の通知 | `aws budgets describe-budgets --account-id "$(aws sts get-caller-identity --query Account --output text)"`、予算ごとに `describe-notifications-for-budget`、通知ごとに `describe-subscribers-for-notification`（メールか SNS か） |
| Slack などへの送り先 | `aws chatbot describe-slack-channel-configurations`（`SnsTopicArns`・`GuardrailPolicyArns`）。Microsoft Teams は `list-microsoft-teams-channel-configurations` |
| EventBridge のルール | `aws events list-rules`、通知を送っていそうなルールは `list-targets-by-rule --rule <名前>`（行き先が SNS か） |

見つけたものを、次の4つに分ける。

- **働いている通知:** 届け先があり（`AlarmActions` に SNS、購読が確認済み）、`ActionsEnabled` が `true`
- **届かない通知:** `AlarmActions` が空、`ActionsEnabled` が `false`、行き先のトピックに確認済みの購読が無い、購読が `PendingConfirmation`。Budgets は通知が1つも無い・購読者がいない
- **重なる通知:** 同じメトリクスと同じ対象に、似た条件のアラームが複数ある
- **困ることに当たらない通知:** CPU 使用率など、手順 4 の表に無いもの。鳴っても、すぐにやることが無いもの

- `ViewOnlyAccess` には一部の読み取り（Budgets など）が入っていない。断られたら「確かめられなかった」と書き、確かめられなかったものは「無い」と決めつけない。作る前に、利用者に画面で確かめてもらう
- 権限で断られて確かめられないまま、同じものを作らない

### 4. 利用者が困ることから、通知を決める

通知は「利用者が困ること」と「通知を受けた人が、今すぐ取れる行動があるか」で決める。原因を調べる手がかり（CPU 使用率、メモリ、DB の接続数、応答時間）は、通知にせず、通知を受けたあとに見るものとして「最初に見るもの」に書く。

最初は、次の表の中から、手順 2 で見つかったものに当たる行だけを作る。手順 3 で働いている通知があれば、その行は作らない。

| 利用者が困ること | 作るもの（例: ロードバランサー・ECS・RDS の構成） | 決め方 |
|---|---|---|
| アプリが開けない | ターゲットグループの `HealthyHostCount`（`AWS/ApplicationELB`、`TargetGroup` と `LoadBalancer`）の `Minimum` が 1 より小さい、が 60 秒ごとに 3 回続いたら | 正常なターゲットが0になると、ロードバランサーはエラーを返す。ターゲットが1つも登録されていないとき（ECS のタスクが全部止まったときなど）はこのメトリクス自体が出ないので、欠けたデータを悪い側（`--treat-missing-data breaching`）として扱う。ECS のサービスを表す行はこれで兼ねる。`RunningTaskCount` は Container Insights（別料金）が要るので、最初は作らない |
| エラーが続く | ロードバランサーの `HTTPCode_ELB_5XX_Count` と、ターゲットグループの `HTTPCode_Target_5XX_Count` を足したもの（`Sum`）が、60 秒ごとに 5 回続けて決めた数を超えたら | 500 番台のエラーは、出たときだけ値が出る。欠けたデータは良い側（`notBreaching`）として扱う。決めた数は利用者に聞く。分からなければ、AWS の勧めのとおり、ふだんの要求数（`RequestCount`）の 5% くらいから始め、鳴りすぎたら直す。`RequestCount` を読むのは料金がかかることがあるので、読む前に聞く（aws-cost-guard）。1回だけのエラーでは鳴らさない |
| DB の容量が少ない | RDS の `FreeStorageSpace`（`DBInstanceIdentifier`）の `Minimum` が、割り当てた容量の 10% より少ない、が 60 秒ごとに 5 回続いたら | 容量が尽きると DB は書き込めなくなる。ストレージの自動拡張（`MaxAllocatedStorage` がある）を使っていれば、AWS はこのアラームを勧めていないので作らない。Aurora は容量が自動で増えるので、この行は作らない |
| 証明書の期限 | 使っている ACM の証明書の `DaysToExpiry`（`AWS/CertificateManager`、`CertificateArn`）の `Minimum` が 44 日以下になったら（1日ごと、1回で） | DNS で確かめた ACM の証明書は、使っていれば ACM が期限の 45 日前から自動で更新する。44 日を切っても更新されていなければ、自動の更新が止まっている。取り込んだ証明書（`IMPORTED`）は自動で更新されないので、必ず作る。証明書と同じリージョンに作る（CloudFront の証明書は `us-east-1`） |
| 思わぬ料金 | AWS Budgets の予算と通知（実際の金額が予算を超えた、予測の金額が予算を超えそう） | 予算と通知は無料で作れる。手順 3 で予算と、確認済みの購読者がいる通知があれば作らない。無ければ、月の予算の金額を利用者に聞いて作る。Budgets から SNS へ送るときは、トピックのポリシーで `budgets.amazonaws.com` に発行を許す。暗号化したトピックには、そのままでは送れない |

- 1つの環境で、最初に作るのは上の表の数（5つ前後）までにする。利用者が「CPU も」「メモリも」と言ったら、すぐにやることが無ければ通知にしないほうがよいことを伝え、それでも欲しければ、本番の届け先とは別のところ（メールだけ、など）に送る形を勧める
- 決めた数や時間は、AWS の勧めを出発点にしたものであることを書く。数週間たって、鳴ったのに何もしなかった通知があれば、条件をゆるめるか消すよう、最後に勧める
- 検証の環境は、本番と同じ通知を作らない。作るなら料金（Budgets）だけ、など利用者が決めたものにする

### 5. 通知の中身と届け先を決める

**通知の中身。** アラームの説明（`--alarm-description`、1024 文字まで）に、次の4つを書く。CloudWatch がアラームの状態の変化を SNS に送る通知には、この説明（`AlarmDescription`）が入る。名前（`--alarm-name`）の頭に本番か検証かを付け、名前だけで分かるようにする。

```
[本番] example-app: アプリが開けない（ロードバランサーの正常なターゲットが0）
最初に見るもの: ターゲットグループ example-tg のターゲットの状態と理由、ECS のサービス example-api のイベント（タスクが止まった理由）
次にやること: 直前にデプロイしたなら前の版に戻す。していなければ、止まったタスクの理由とアプリのログを見る。DB につながらないなら RDS の状態を見る
```

- 「最初に見るもの」には、手順 4 で通知にしなかった手がかり（CPU 使用率、メモリ、DB の接続数、応答時間）のうち、その通知の原因を調べるのに使うものを書く
- 「次にやること」は、通知を受けた人がその場でできることにする。「調べる」だけで終わらせない
- 説明に、アカウント ID・メールアドレス・秘密の値を書かない。CloudWatch の通知そのものには、アカウント ID（`AWSAccountId`）とアラームの ARN が入る。社外の人が入るチャンネルやメーリングリストに送らない
- 直ったことも分かるよう、`--ok-actions` にも同じ届け先を入れる。アラームの通知は状態が変わったときに1回だけ送られ、鳴ったままでも繰り返さないので、見落とすと誰も気づかない。届け先は、見る人が必ず見る場所にする
- `INSUFFICIENT_DATA` への通知（`--insufficient-data-actions`）は、最初は付けない

**届け先。** SNS のトピックを、本番と検証で1つずつ作る（すでに使えるトピックがあれば、それを使う）。アラームと同じリージョンに作る。証明書のアラームを `us-east-1` に作るときは、`us-east-1` にもトピックを作る。

| 届け先 | 作り方 | 気をつけること |
|---|---|---|
| メール | `aws sns subscribe --topic-arn <ARN> --protocol email --notification-endpoint <宛先>` | 宛先に確認のメールが届き、中のリンクを押すまで届かない（`PendingConfirmation`）。確認されない購読は 48 時間で消える。1秒に10通を超えると、購読が止まって確認待ちに戻る |
| Slack・Microsoft Teams | Amazon Q Developer in chat applications（旧 AWS Chatbot）でチャンネルとトピックをつなぐ | 料金はかからない（SNS などの料金だけ）。Slack のワークスペースをつなぐのは、利用者がコンソールで行う（Slack の許可の画面を通るので、AI にはできない）。そのあとのチャンネルの設定は CLI でもできる（`aws chatbot create-slack-channel-configuration`）。ガードレールのポリシー（`--guardrail-policy-arns`）を指定しないと、AWS 管理の `AdministratorAccess` が付き、チャンネルの人が Slack から AWS を操作できる範囲が広くなる。通知だけなら、ロールには通知だけのポリシー（`AWS-Chatbot-NotificationsOnly-Policy` を元にしたもの）を、ガードレールには `CloudWatchReadOnlyAccess` などの読み取りだけのものを指定する。購読に raw message delivery を有効にしない |
| Budgets | 予算の通知の購読者に、メールか SNS のトピックを指定する | SNS に送るときは、トピックのポリシーに `budgets.amazonaws.com` の発行を許す文を足す（手順 4） |

- トピックを KMS で暗号化するなら、送る側（CloudWatch・Budgets・EventBridge）に鍵を使う許可が要る。AWS 管理の鍵（`alias/aws/sns`）は許可を足せないので、送れない。通知の中身に秘密が入らないなら、暗号化しないトピックで始めてよい
- Slack に送る通知の見え方は Amazon Q Developer が決める。説明（「最初に見るもの」など）がどう出るかは、手順 7 のテストで確かめる

### 6. 確認を出して、作る

作るものと見積もりを、1つの確認にまとめて見せる。料金は aws-cost-guard の手順で、公式の料金情報で確かめる。本番のアカウントなら、先頭に接続先（本番であること）を並べる。

```
■ 接続先（本番のアカウントに作ります）
  アカウント ********1234（別名: example-prod）／リージョン ap-northeast-1

■ 今ある通知（読み取りで確かめた）
  CloudWatch のアラーム   0個
  Budgets                 月 $200 の予算あり。実際の金額が 80% を超えたらメール（確認済み）→ 作らない
  Slack への送り先        無し

■ 作る通知（利用者が困ることから。4つ）
  名前                                   困ること             鳴る条件
  prod-example-app-unreachable           アプリが開けない     example-tg の正常なターゲットが 0、3分続く（データが無いときも鳴る）
  prod-example-app-5xx                   エラーが続く         500 番台が1分に 20 件を超える、5分続く
  prod-example-db-storage-low            DB の容量が少ない    空きが 10 GiB（割り当て 100 GiB の 10%）より少ない、5分続く
  prod-example-cert-expiring             証明書の期限         example.com の証明書が残り 44 日以下で、更新されていない

  通知にしないもの: CPU 使用率・メモリ・DB の接続数・応答時間（通知の「最初に見るもの」に書く）

■ 届け先
  SNS のトピック prod-alerts（ap-northeast-1）と prod-alerts（us-east-1、証明書の分）
  メール ops@example.com（確認のメールのリンクを押すまで届きません）
  鳴ったときと、直ったときに送る

■ 見積もり
  項目                                   月あたり
  アラーム（標準の解像度）4つ・メトリクス 5つ   $x.xx（無料枠のアラームのメトリクス 10 個に、ほかのアラームと合わせて入るなら $0）
  SNS（メールの配信）                     使った分だけ（1か月の無料の分を超えたら）
  Budgets の予算と通知                    無料
  情報源: Amazon CloudWatch・Amazon SNS・AWS Budgets の料金のページ（2026-12-17 に確かめた）

■ 止め忘れたときにかかり続けるもの
  アラーム。あるあいだ時間単位でかかる。消すまで月 $x.xx くらい

■ テストの通知（作ったあとに送る。手順 7）
  1. SNS のトピックにテストのメッセージを送る（メールの宛先にだけ届く）
  2. prod-example-app-unreachable を一時的に ALARM にする。届け先の全員に、テストと書いた通知が届く。数秒で元の状態に戻る

■ 実行するコマンド
  aws sns create-topic --name prod-alerts --tags Key=CreatedBy,Value=ai-agent Key=Purpose,Value=alerts --profile example-prod --region ap-northeast-1
  aws sns subscribe --topic-arn <作ったトピックの ARN> --protocol email --notification-endpoint ops@example.com --profile example-prod --region ap-northeast-1
  aws cloudwatch put-metric-alarm --alarm-name prod-example-app-unreachable --alarm-description "<手順 5 の4行>" --namespace AWS/ApplicationELB --metric-name HealthyHostCount --dimensions Name=TargetGroup,Value=targetgroup/example-tg/0123456789abcdef Name=LoadBalancer,Value=app/example-alb/0123456789abcdef --statistic Minimum --period 60 --evaluation-periods 3 --datapoints-to-alarm 3 --threshold 1 --comparison-operator LessThanThreshold --treat-missing-data breaching --alarm-actions <トピックの ARN> --ok-actions <トピックの ARN> --tags Key=CreatedBy,Value=ai-agent Key=Purpose,Value=alerts --profile example-prod --region ap-northeast-1
  （ほかの3つも同じ形で並べる）

作ってよいですか？
```

- 確かめられなかった欄は「確かめられなかった」と書く。空欄にしない。推測で埋めない
- 作るものに `CreatedBy=ai-agent`・`Purpose=alerts` のタグを付ける（アラームと SNS のトピックはタグを付けられる）。通知はずっと使うものなので、`DeleteAfter` は利用者が決めたときだけ付ける
- 利用者が「はい」「作って」など、はっきり了承してから作る。返事が無い、またはあいまいなら作らない。了承は、見せた通知・届け先・コマンドにだけ使う。どれかが変わったら、確認からやり直す
- `put-metric-alarm` は、同じ名前のアラームがあると上書きする。手順 3 で同じ名前が無いことを確かめた名前だけを使う
- Slack のワークスペースをまだつないでいないときは、コマンドを並べる前に、利用者にコンソールでつないでもらう手順（Amazon Q Developer in chat applications のコンソールで Slack を選び、許可する）を見せ、つないだあとに続ける。メールの届け先だけを先に作ってもよいか聞く
- 作ったあと、作ったもの（名前・リージョン）の一覧と、`describe-alarms` で読み直した結果（`StateValue`・`AlarmActions`）を見せる。作った直後の状態は `INSUFFICIENT_DATA` のことがある

### 7. テストの通知で、届くことを確かめる

作っただけで終わらせない。届くまで確かめて見せる。

1. **購読が確認されたか。** `aws sns list-subscriptions-by-topic --topic-arn <ARN>` で、メールの購読が `PendingConfirmation` でなくなったかを見る。まだなら、宛先の人に確認のメールのリンクを押してもらう（迷惑メールに入っていないかも見てもらう）。48 時間を過ぎると購読は消えるので、作り直す
2. **トピックから届くか。** メールの届け先には `aws sns publish --topic-arn <ARN> --subject "[テスト][本番] example-app の通知の確かめ" --message "通知が届くかの確かめです。対応は要りません"` で送り、届いたかを宛先の人に聞く。Slack は、Amazon Q Developer が SNS で送られるすべての形に対応してはいないので、ふつうの文は出ないことがある。コンソールの「Send test message」を使うか、カスタム通知の形（`{"version":"1.0","source":"custom","content":{"title":"…","description":"…","nextSteps":["…"]}}`）で `publish` する
3. **アラームから届くか。** `aws cloudwatch set-alarm-state --alarm-name <名前> --state-value ALARM --state-reason "テスト: 通知が届くかの確かめ。対応は要りません"` で、アラームを一時的に ALARM にする。アラームの通知が届き、数秒で本当の状態に戻る（本当の状態が OK なら、OK の通知も届く）。作った直後で本当の状態が `INSUFFICIENT_DATA` なら、そこに戻るだけで OK の通知は届かない。そのあと値を読んで OK に変わったときに、`--ok-actions` を付けたアラームごとに OK の通知が1通ずつ届くので、対応は要らないと利用者に先に伝えておく。届いた通知に、本番か検証か・何が起きたか・最初に見るもの・次にやることが読める形で出ているかを、利用者に見てもらう
4. **届かなかったら。** `aws cloudwatch describe-alarm-history --alarm-name <名前> --history-item-type Action` で、アラームが送ろうとしたか、失敗したかを見る。SNS のトピックの暗号化と許可、Slack の設定のトピック、購読の確認を順に確かめる。勝手に設定を変えて通そうとしない。見つけたことを見せて、どう直すか聞く

- Budgets の通知は、テストで鳴らす方法が無い。購読者が確認済みか（SNS なら購読の確認）と、トピックのポリシーに `budgets.amazonaws.com` があるかを読み取りで確かめ、そう書く
- テストの結果を、次の形で見せる

  ```
  ■ 届くことの確かめ
    届け先                  トピックから   アラームから   見た人
    メール ops@example.com  届いた         届いた         利用者が確かめた
    Slack #example-alerts   届いた         届いた         利用者が確かめた（説明は Slack では折りたたまれていた）
    Budgets                 鳴らせない。購読者は確認済み
  ```

- 「届いた」と書くのは、利用者が届いたと答えたものだけ。AI が送れたこと（`publish` が成功したこと）だけで「届いた」と書かない

### 8. 最後に伝えること

- 作った通知の一覧（名前・困ること・鳴る条件・届け先）と、通知を受けたら最初に見るもの
- 通知の条件は出発点であること。鳴ったのに何もしなかった通知は、条件をゆるめるか消す。気づくのが遅れたことがあれば、条件を見直す
- 作らなかったもの（CPU 使用率など）と、その理由
- 手順 3 で見つけた「届かない通知」「重なる通知」。直す・消すのは、頼まれてから（消すのは aws-destructive-guard を通す）

## してはいけないこと

- すでにある通知を確かめずに作る。確かめられなかったものを「無い」と決めつけて重ねて作る
- CPU 使用率などの手がかりを、利用者に聞かずにすぐ人を呼ぶ通知にする。最初からたくさんのアラームを作る
- 料金の見積もりを見せずに、アラームや SNS を作る。本番なのに接続先を見せずに作る
- 同じ名前の `put-metric-alarm` で、すでにあるアラームを黙って上書きする
- メールの購読の確認や、テストの通知を確かめずに「通知を設定しました」と言う。`publish` が成功しただけで「届いた」と書く
- Slack のチャンネルの設定で、ガードレールのポリシーを指定せずに作る（`AdministratorAccess` が付く）
- 通知の説明やコマンドの引数に、アカウント ID・秘密の値を書く。メールアドレスを、聞かずに Git に入るファイルに書く

## 確かめた公式の説明

この Skill の挙動と値は、次のページ（2026年12月17日に確かめた）に基づく。AWS が更新するので、使う前に最新のページで確かめるよう勧める。

- Amazon CloudWatch ユーザーガイド: Best practice alarm recommendations for AWS services（ACM の `DaysToExpiry` は `Minimum`・86400 秒・44 日以下、RDS の `FreeStorageSpace` は割り当ての 10%・自動拡張を使うなら勧めない、ECS の `HTTPCode_Target_5XX_Count` はふだんの要求数の 5% くらいから、`RunningTaskCount` は Container Insights）、Configuring how CloudWatch alarms treat missing data（`missing`・`notBreaching`・`breaching`、既定は `missing`）、Alarm actions（状態が変わったときだけ送り、続いても繰り返さない）、Using Amazon CloudWatch alarms with Amazon SNS（トピックの作り方、メールの購読の確認、`publish` でのテスト）、Create a billing alarm（請求のメトリクスは `us-east-1`）
- Amazon CloudWatch API リファレンス: PutMetricAlarm（`AlarmDescription` は 1024 文字まで、`AlarmName` はリージョンの中で1つ、`OKActions`）。AWS CLI リファレンス: `set-alarm-state`（テストのために一時的に状態を変え、アクションが動く。メトリクスのアラームはすぐに本当の状態に戻る）
- Elastic Load Balancing（Application Load Balancer）: CloudWatch metrics for your Application Load Balancer（`HTTPCode_ELB_5XX_Count` は値があるときだけ出る、`HealthyHostCount`・`UnHealthyHostCount` は登録されたターゲットがあるときだけ出る、ターゲットを外すと `HealthyHostCount` は減るが `UnHealthyHostCount` は増えない、`Minimum` の勧め）
- AWS Certificate Manager ユーザーガイド: Supported CloudWatch metrics（`DaysToExpiry` は1日2回、期限が切れると出なくなる）、Managed certificate renewal（取り込んだ証明書は自動で更新されない）、Renewal for domains validated by DNS（198 日の証明書は期限の 45 日前に更新）、Amazon EventBridge support for ACM（期限が近いイベント、更新に人の対応が要るイベント）
- Amazon SNS デベロッパーガイド: Email notifications（確認されない購読は 48 時間で消える、1秒に10通を超えると確認待ちに戻る、はね返ったアドレスは7日間送られない）
- Amazon Q Developer in chat applications 管理者ガイド: Tutorial: Get started with Slack（ワークスペースはコンソールで許可する、Send test message）、Monitoring AWS services（CloudWatch のアラームと Budgets は SNS 経由で送れる。SNS で送るすべての形に対応してはいない）、Custom notifications（`version` 1.0・`source` custom・`description` は必須・`nextSteps`、料金はかからない）、Troubleshooting（暗号化したトピックの鍵の許可、AWS 管理の鍵では許可を足せない、raw message delivery を有効にしない）、IAM policies（通知だけのポリシー、`CloudWatchReadOnlyAccess`）。AWS CLI リファレンス: `chatbot create-slack-channel-configuration`（ガードレールを指定しないと `AdministratorAccess`）
- AWS Billing and Cost Management ユーザーガイド: Creating an Amazon SNS topic for budget notifications（トピックのポリシーで `budgets.amazonaws.com` に発行を許す、同じアカウントのトピックだけ、暗号化したトピックはそのままでは使えない）
- 料金のページ: Amazon CloudWatch（アラームはメトリクスごと・時間単位で日割り、無料枠は標準の解像度のアラームのメトリクス 10 個、異常検出のアラームはメトリクス3つ分）、Amazon SNS（配信の数と先の種類でかかる）、AWS Budgets（予算の見張りと通知は無料、アクション付きの予算は2つまで無料、予算のレポートは1通 $0.01）、AWS Chatbot（追加の料金は無い）。CloudWatch と Budgets の料金の話は、2026年12月17日に料金ページと照らし直した。CloudWatch の無料枠のアラームのメトリクス 10 個は、メトリクスを直接指定する標準の解像度のアラームだけ（Metrics Insights のクエリを使うものは入らない）
