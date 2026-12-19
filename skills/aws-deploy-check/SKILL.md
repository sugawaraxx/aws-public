---
name: aws-deploy-check
description: AWS にアプリの新しい版を出す前に、壊れたときの戻し方（前の版のイメージ・タスク定義・Lambda の版とエイリアス・スタックのロールバック・deployment circuit breaker）、動いているかの確かめ方（ヘルスチェックと出したあとに見るもの）、DB のマイグレーションが古い版と同時に動いても壊れないか、利用者が使っている時間か、イメージの CPU の種類（arm64 と x86_64）と設定・秘密の値が足りているかを、読み取りだけで確かめて見せる。本番なら aws-account-guard の本番の確認の中に並べ、了承を取ってから出す。ECS の `update-service`、Lambda の `update-function-code`・`update-alias`、Amplify のデプロイ、`cdk deploy`・`sam deploy`・`aws cloudformation deploy`・`terraform apply` でアプリの版を上げる、本番に出る仕組みのブランチへの push、を頼まれたときに使う。Use before deploying a new application version to AWS, to check rollback path, health checks, schema compatibility, timing, CPU architecture, and config. デプロイの手順そのもの（ECS・Lambda・Amplify などの使い方）は扱わない。
---

# AWS へのデプロイの前の確認（aws-deploy-check）

AWS にアプリの新しい版を出す前に、「出したあとに壊れたらどう戻すか」と「出していい時間か」を確かめて見せる。本番なら、本番への変更の確認の中にこの中身を並べ、了承を取ってから出す。

防ぎたい事故は次の5つ。

- 出したあとに壊れたが、前の版のイメージやパッケージが残っていない、またはタグを上書きしていて前の版を指せず、戻せない
- 出したあとに何を見ればよいか決めていなかったので、壊れたことに利用者からの連絡で気づく
- マイグレーションで列やテーブルを消し・名前を変え、前の版に戻してもアプリが動かない
- 利用者が使っている時間に出し、処理中の要求や開いたままの画面が途中で失敗する
- Mac で作った arm64 のイメージを x86_64 の環境に出す、新しい版が読む秘密の値が無い、などで新しい版が起動しない

デプロイの手順そのもの（ECS のサービスの作り方、Lambda の出し方、Amplify や CDK の使い方）は扱わない。AWS 公式の Skill（コンテナ・サーバーレス・CDK・CloudFormation・デプロイの仕組み）が入っていれば、そちらに任せる。この Skill は、出す前の確かめと、確認の中に並べるものだけを決める。

## 対象になる操作

アプリの新しい版を、動いている環境に出す操作は、この手順を通す。

- ECS: `aws ecs update-service`（新しいタスク定義、`--force-new-deployment`）、`aws ecs register-task-definition` のあとのサービスの更新、`aws ecr` へ push したイメージを出すこと
- Lambda: `aws lambda update-function-code`・`update-function-configuration`・`publish-version`・`update-alias`
- Amplify: デプロイ（Git の push で始まるものも含む）、前のデプロイへの切り替え
- まとめてデプロイする: `cdk deploy`、`sam deploy`、`aws cloudformation deploy`・変更セットの実行、`terraform apply` のうち、アプリの版（イメージ・コード・タスク定義・関数）が変わるもの
- 本番に出る仕組みのブランチへの push（GitHub Actions の `on: push` でデプロイする、Amplify がブランチの push でビルドする、など）。リポジトリの `.github/workflows/`・`amplify.yml`・`buildspec.yml` などを読み、push で出るかを確かめる

対象外のもの。

- 一覧の取得・状態の確認（`describe-*`、`list-*`、`get-*`）
- アプリの版が変わらないインフラだけの変更（セキュリティグループ、IAM、バケットの設定など）。ふだんの手順（aws-account-guard など）で進める
- 初めて作る環境への最初のデプロイ。戻す前の版が無く、利用者もいないので、この Skill の確かめは要らない。料金は aws-cost-guard で見る

## ほかの Skill との分担

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表は、このリポジトリのほかの Skill と同じ。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

この Skill での当てはめ方は次のとおり。

- **確認の場面を増やさない。** デプロイは「本番への変更」の1つとして扱う。本番に出すときは、aws-account-guard の本番の確認の中に、この Skill の欄（戻し方・確かめ方・DB の変更・時間帯・新しい版に要るもの）を並べ、1回だけ了承を取る（手順 7）
- **検証に出すときは確認を挟まない。** aws-account-guard と同じく、確かめた結果を見せて進む。戻し方が無いことなど、気になる点は一言添える
- **調べる（手順 1〜6）** は読み取りだけなので確認を挟まない。出したあとに見るもの（手順 8）も読み取りだけ
- **戻し方を用意する変更**（circuit breaker を有効にする、Lambda の版を出してエイリアスを作る、ECR のタグを上書きできないようにする、など）は、本番では同じ確認に並べ、デプロイと一緒に1回で了承を取る
- **デプロイで消える・置き換わるもの**（`cdk diff`・変更セットで置き換えが出たリソース）と、**列やテーブルを消す・名前を変えるマイグレーション**は「消す・上書きする操作」にも当たる。同じ確認に消える範囲と戻せるかを並べ、了承の取り方を名前を打ってもらう形（aws-destructive-guard）にする。この1回の了承で、本番への変更の了承も済んだものとする
- **新しく作られるもの**（`cdk deploy` で増えるリソース、タスクの数を増やす変更）は、aws-cost-guard の見積もりを同じ確認に並べる
- **出したあとに戻す**のも本番への変更なので、了承を取ってから戻す（手順 8）
- 接続先を確かめる手順は aws-account-guard に従う。入っていなければ、少なくとも `aws sts get-caller-identity` で確かめる
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

## 手順

### 1. 何を、どこに出すかを書き出す

接続先（アカウントの末尾4桁・別名・リージョン・本番か検証か）を aws-account-guard の手順で確かめ、次を読み取りだけで書き出す。

| 出す先 | 今動いている版を確かめる読み取り |
|---|---|
| ECS | `aws ecs describe-services --cluster <名前> --services <名前>` の `taskDefinition`・`deployments`・`deploymentConfiguration`。`aws ecs describe-task-definition --task-definition <ファミリー:リビジョン>` の `containerDefinitions[].image`・`runtimePlatform`。実際に動いているイメージの digest は `aws ecs describe-tasks` の `containers[].imageDigest` |
| Lambda | `aws lambda get-function-configuration --function-name <名前>` の `Version`・`Architectures`・`PackageType`・`CodeSha256`。`aws lambda list-versions-by-function`、`aws lambda list-aliases` |
| Amplify | 使っている形に合わせて、今の環境に出ているデプロイを読む（新しい Amplify は `aws amplifygen3 deployment list --env <環境>`） |
| CloudFormation・CDK・SAM | `aws cloudformation describe-stacks --stack-name <名前>` の `StackStatus`・`DisableRollback`、`cdk diff`、変更セットの `describe-change-set` |
| Terraform | `terraform plan`。アプリの版（イメージ・コードのハッシュ・タスク定義）が変わる行を探す |

- 今の版と新しい版を、それぞれイメージのタグと digest、Lambda の版、Git のコミットなどで1行ずつ書く
- 今の版が Git のどのコミットか分からないときは、そう書く（手順 4 の DB の差分を取るときに要る）
- スタックが `UPDATE_ROLLBACK_FAILED` などの失敗の状態なら、出さずに止まって伝える

### 2. 戻し方を確かめる

出したあとに壊れたとき、前の版に戻せるかを確かめる。確かめられなかったものは、戻せないものとして扱う。

| 出す先 | 確かめるもの | 戻せるか |
|---|---|---|
| ECS | 前のタスク定義のリビジョンと、それが指すイメージが ECR に残っているか（`aws ecr describe-images --repository-name <名前> --image-ids imageDigest=<digest>`）。リポジトリのタグの上書き（`aws ecr describe-repositories` の `imageTagMutability`）。ライフサイクルポリシー（`aws ecr get-lifecycle-policy`） | 前のリビジョンを指定して `update-service` すれば戻せる。ただし ECS はデプロイのたびにタグを digest に解決するので、前のリビジョンが `latest` など上書きされるタグを指していると、戻しても新しいイメージが使われる。前のイメージが消えていると、取得に失敗して起動しない。ライフサイクルポリシーは、条件に当たったイメージを24時間以内に消す（またはアーカイブする）ので、今動いているイメージが消える条件に入っていないかを見る |
| ECS の自動の戻し | `deploymentConfiguration.deploymentCircuitBreaker` の `enable`・`rollback`、`alarms` | circuit breaker はローリング更新（`ECS` のデプロイコントローラー）だけで使える。タスクが起動しない・ヘルスチェックに通らないときに、最後に `COMPLETED` になったデプロイへ自動で戻す。起動はするが中身が壊れている場合は捕まえないので、CloudWatch のアラームを付けるか、手で戻す。進行中のデプロイは `aws ecs stop-service-deployment --stop-type ROLLBACK` でも戻せる |
| Lambda | 今の版が、番号の付いた版（`publish-version` したもの）か、`$LATEST` だけか。呼び出し元がエイリアスを使っているか | エイリアス経由なら、`update-alias` で前の版に向け直せば戻せる。版を出さずに `$LATEST` だけを使っていると、コードを出したときに前のコードは上書きされる。前のパッケージ（zip やイメージ）を別に残していなければ戻せない。版を出したあとのコードと設定は変えられない |
| 新しい Amplify | 今のデプロイの前に、成功したデプロイがあるか | `aws amplifygen3 rollback --env <環境>` で、作り直さずに1つ前の成功したデプロイへ切り替えられる（全員に届くまで5〜10秒）。残るのは環境ごとに直近50個の成功したデプロイ。DB のマイグレーションは戻らない |
| CloudFormation・CDK・SAM | `DisableRollback`、CDK の `--no-rollback`・`--express`・`--hotswap` を使おうとしていないか。ロールバックのトリガー（`--rollback-configuration`、CDK の `--rollback-trigger-alarm-arns`） | 更新に失敗すると、既定では前の状態へ自動で戻る。成功した更新は、ロールバックのトリガーの見張りの時間（0〜180分）を過ぎると自動では戻らないので、前のテンプレート（前のコミット）で出し直す。CDK の express モードは自動で戻らず、hotswap はスタックとずれを作るので、どちらも AWS が本番に使わないよう勧めている |
| Terraform | 前の版のコード（コミット）と、そのとき使ったイメージや zip が残っているか | 自動で戻る仕組みは無い。前のコミットで `terraform plan` と `apply` をやり直す |

- 戻すコマンドを、この時点で組んで書き出す。手順 7 の確認に並べる

  ```bash
  # ECS: 前のタスク定義のリビジョンに戻す
  aws ecs update-service --cluster <クラスター> --service <サービス> --task-definition <ファミリー>:<前のリビジョン> --profile <プロファイル> --region <リージョン>

  # Lambda: エイリアスを前の版に向け直す
  aws lambda update-alias --function-name <関数> --name <エイリアス> --function-version <前の版> --profile <プロファイル> --region <リージョン>
  ```

- 戻し方が無い（前の版が残っていない、タグを上書きしていて前の版を指せない、Lambda を `$LATEST` だけで動かしている）ときは、手順 3 に進む

### 3. 戻し方が無いときは、先に用意するよう勧める

戻し方が無いまま本番に出すと、壊れたときに作り直すしかなくなる。出す前に、次のどれかを用意するよう勧める。どれも、出す手順に1つ足すだけで済む。

| 足りないもの | 勧めるもの |
|---|---|
| 前の版のイメージが `latest` などで上書きされている | 新しいイメージに、Git のコミットなど版ごとに違うタグを付け、タスク定義でそのタグか digest を指す。ECR のリポジトリのタグを上書きできない設定（`IMMUTABLE`）にすると、同じタグで push したときに断られる。今動いているイメージは digest で指せば戻せる |
| ECR のライフサイクルポリシーで、今動いているイメージが消える | 「直近の N 個を残す」などの条件で、今の版と1つ前の版が残るようにする。条件を変える前に、AWS のプレビューで消えるイメージを確かめる |
| ECS に自動の戻しが無い | `--deployment-configuration "deploymentCircuitBreaker={enable=true,rollback=true}"` を付ける。中身が壊れたことも捕まえたいなら、CloudWatch のアラームも付ける |
| Lambda を `$LATEST` だけで動かしている | 出す前の今のコードで版を出し（`aws lambda publish-version`）、呼び出し元をエイリアスに向ける。呼び出し元を変えられないなら、少なくとも今のパッケージを残しておく |
| 前のパッケージやテンプレートが手元に無い | 今のコミットに Git のタグを付けるなど、前の版をもう一度作れる状態にしてから出す |

- 勧めるだけで、勝手に設定を変えない。本番では、用意する変更とデプロイを同じ確認に並べ、1回で了承を取る
- 利用者が「戻し方が無いまま出す」と決めたら、手順 7 の確認の「戻し方」に「戻せません」と書き、作り直す手順で戻すことになると書く

### 4. DB の変更があるかを確かめる

新しい版で DB のマイグレーションがあるかを、リポジトリで確かめる。今の版のコミットから新しい版までの、マイグレーションのフォルダ（`migrations/`、`alembic/versions/`、`prisma/migrations/`、`db/migrate/` など）の差分を読む。

```bash
git diff --stat <今の版のコミット>..<新しい版のコミット> -- <マイグレーションのフォルダ>
```

マイグレーションがあれば、古い版のアプリと新しい DB が同時に動いても壊れないかを見る。ローリング更新のあいだは古い版と新しい版が同時に動き、戻すときは新しい DB に古い版がつながる。

| 変更の種類 | 古い版と同時に動けるか | 勧めるもの |
|---|---|---|
| 足す（テーブル、NULL を許す列、既定値のある列、索引） | 動ける。古い版が知らない列を無視して読めるか（`SELECT *` を決まった形に詰めていないか）だけ見る | そのまま出してよい |
| 消す（テーブル・列） | 動けない。古い版が読み書きして失敗し、戻せなくなる | 段階を分ける。先に、その列を使わない版を出す。前の版に戻す必要が無くなってから、別のデプロイで消す |
| 名前を変える・型を変える | 動けない | 新しい列を足す → 新旧どちらにも書く版を出す → 移し終えてから古い列を消す、の順に分ける |
| NULL を許さない列を、既定値なしで足す | 古い版の書き込みが失敗する | 既定値を付けるか、NULL を許して足し、埋めてから制約を付ける |

- 消す・名前を変える変更を同じデプロイで行うときは、「消す・上書きする操作」として扱う。消える列・テーブルの名前と、戻せるか（RDS の自動バックアップの保持期間 `BackupRetentionPeriod`、ポイントインタイムリカバリ）を確認に並べ、消えるものの名前を打ってもらう（aws-destructive-guard の形）
- アプリを前の版に戻しても、マイグレーションは戻らない。戻すには、逆の変更をする新しいマイグレーションを出す
- 中身の分からないマイグレーション（自動で作られたもの、SQL が見えないもの）は、変更の種類を確かめられなかったと書き、DB の変更ありとして扱う
- マイグレーションを流すタイミング（アプリを出す前か後か、出す仕組みの中で自動で流れるか）を書く

### 5. 時間帯を確かめる

利用者が使っている時間に出すかを確かめる。出すかどうかは利用者が決める。AI が時間を決めたり、勝手に後回しにしたりしない。

- 今の時刻を見せ、利用者が使っている時間か聞く。利用者がすでに言っていれば、聞き直さない
- 分からなければ、ロードバランサーの要求数（CloudWatch の `RequestCount`）を時間ごとに見る方法を提案する。CloudWatch のメトリクスの取得は料金がかかることがあるので、取る前に aws-cost-guard の手順で聞く
- 使っている時間に出すときに起きうることを、確認に書く
  - 置き換わる古いタスクやサーバーは、処理中の要求が終わるまで待ってから外れる。ALB の登録解除の待ち時間は既定で300秒。待っているあいだに古い側が接続を切ると、利用者には 500 番台のエラーが返る。長くかかる要求やつなぎっぱなしの通信（WebSocket など）があるアプリは、とくに使われていない時間に出すよう勧める
  - ブラウザで開いたままの画面は、読み直すまで前の版の JavaScript で動き続ける。その画面から新しい版のサーバーに要求が来るので、新しい版で消したファイルや形を変えた API は失敗する。Amplify には、開いた画面を前の版のデプロイにつないだままにする機能（skew protection）がある。新しい Amplify では既定で有効

### 6. 新しい版に要るものがそろっているかを確かめる

新しい版が起動しない原因の多くは、出す前に読み取りで見つかる。

| 確かめるもの | 確かめ方 |
|---|---|
| CPU の種類 | 出す先の種類（ECS のタスク定義の `runtimePlatform.cpuArchitecture`。指定が無ければ Fargate では `X86_64`。Lambda の `Architectures`）と、イメージの種類（手元なら `docker image inspect --format '{{.Os}}/{{.Architecture}}' <イメージ>`）が合っているか。`--platform` を付けずに作ると、作った機械の種類に合わせたイメージになるので、Apple シリコンの Mac では `arm64` になる。合わなければ、`docker buildx build --platform linux/amd64`（または `linux/arm64`）で作り直すよう勧める |
| 環境変数と秘密の値 | 新しい版が読む名前（コードの `process.env.*`・`os.environ[...]`、`.env.example` など）が、タスク定義の `environment`・`secrets` や Lambda の環境変数にそろっているか。名前だけを比べ、値は見ない |
| 秘密の置き場所 | タスク定義の `secrets` が指す Secrets Manager・パラメータストアのものが、同じリージョンにあるか（`aws secretsmanager describe-secret`、`aws ssm describe-parameters`。値を読む `get-secret-value` は使わない）。無いと、タスクは起動の前に止まる |
| 秘密を変えたとき | ECS は秘密の値をコンテナの起動時に読み込む。値を変えても、動いているタスクには届かない。新しいタスクを起動する（`--force-new-deployment`）まで古い値のまま |
| ヘルスチェック | ターゲットグループのヘルスチェックのパス（`aws elbv2 describe-target-groups` の `HealthCheckPath`）が、新しい版でも同じ応答を返すか |

- Lambda の環境変数を読むときは、値を出さないよう名前だけを取る（`aws lambda get-function-configuration --function-name <名前> --query 'keys(Environment.Variables)'`）。値は秘密を含むことがある（aws-account-guard の「秘密の値を出さない」）
- 足りないものが見つかったら、出さずに伝える。足りない秘密の値を AI が作ったり、会話に貼ってもらったりしない

### 7. 確認を出す

本番に出すときは、aws-account-guard の本番の確認の中に、手順 1〜6 で確かめたことを並べ、最後に1回だけ了承を取る。

```
■ 本番に対する変更です（デプロイ）
  アカウント  ********1234（別名: example-prod）／リージョン ap-northeast-1
  出すもの    ECS サービス example-api（クラスター example-cluster）
              タスク定義 example-api:41 → example-api:42
              イメージ   example-api:8d41e07 → example-api:3f2a9c1（Git のコミット）

■ 戻し方
  前の版      タスク定義 example-api:41 と、そのイメージ（digest で確かめた）が ECR に残っている
              ライフサイクルポリシーは直近10個を残す。今の版は消える条件に入っていない
  自動の戻し  deployment circuit breaker が有効（rollback=true）。
              タスクが起動しない・ヘルスチェックに通らないときだけ戻る。中身の不具合は捕まえない
  手で戻す    aws ecs update-service --cluster example-cluster --service example-api --task-definition example-api:41 --profile example-prod --region ap-northeast-1

■ 確かめ方
  ヘルスチェック  ターゲットグループ example-api-tg の /healthz
  出したあとに見るもの  デプロイの rolloutState、ターゲットの状態、5xx の数、アプリのエラーのログ
  見る時間            出してから15分

■ DB の変更
  なし（8d41e07..3f2a9c1 で migrations/ に差分なし）

■ 時間帯
  今は平日の14時です。利用者が使っている時間と伺っています。
  古いタスクは処理中の要求を最大300秒待ってから外れます。開いたままの画面は、読み直すまで前の版で動きます

■ 新しい版に要るもの
  CPU の種類   タスク定義 X86_64／イメージ linux/amd64
  設定・秘密   新しく読む DATABASE_POOL_SIZE がタスク定義にあり、secrets の2つは同じリージョンにある（値は見ていない）

■ 実行するコマンド
  aws ecs update-service --cluster example-cluster --service example-api --task-definition example-api:42 --profile example-prod --region ap-northeast-1

本番で実行してよいですか？
```

- 戻せないときは、「■ 戻し方」の最初の一文に「戻せません」と書く。用意する方法（手順 3）も並べる
- 確かめられなかった欄は「確かめられなかった」と書く。空欄にしない。推測で埋めない
- 戻し方を用意する変更（手順 3）があるときは、「■ 実行するコマンド」に用意するコマンドも並べ、出す順に書く
- 消える範囲が入るとき（置き換え、列を消すマイグレーション）は、「■ DB の変更」か「■ 消えるもの」に名前と戻せるかを並べ、了承の取り方を名前を打ってもらう形にする（「ほかの Skill との分担」）
- 利用者が「はい」「出して」など、はっきり了承してから出す。返事が無い、またはあいまいなら出さない。了承は、見せた版とコマンドにだけ使う。版が変わったら（もう一度ビルドした、など）、手順 1 からやり直す
- 検証に出すときは確認を出さず、同じ形の要点（戻し方・DB の変更・CPU の種類）を見せて進む

### 8. 出したあとに確かめること

出したら、手順 7 で書いた「出したあとに見るもの」を、読み取りだけで確かめて見せる。

| 出す先 | 見るもの |
|---|---|
| ECS | `aws ecs describe-services` の `deployments[].rolloutState`（`IN_PROGRESS` → `COMPLETED`。`FAILED` なら circuit breaker が止めた）と `events`。`aws elbv2 describe-target-health` で新しいタスクが `healthy` か |
| Lambda | `aws lambda get-alias` で向き先の版。関数のエラーの数（CloudWatch の `Errors`）とログ |
| Amplify | 今の環境に出ているデプロイ（新しい Amplify は `aws amplifygen3 deployment list`）と、その状態 |
| CloudFormation・CDK | `describe-stacks` の `StackStatus` が `UPDATE_COMPLETE` か。`describe-stack-events` に失敗が無いか |
| 共通 | ヘルスチェックの URL に、利用者が許した方法で一度だけ要求して応答を見る |

- 壊れていると分かったら、戻すコマンド（手順 2 で組んだもの）を見せ、戻してよいかを聞く。戻すのも本番への変更なので、了承を取ってから戻す。手順 7 で見せたコマンドそのままなら、「前の版に戻してよいですか」の1行で聞く
- 戻したあとも、同じ読み取りで、前の版が動いていることを確かめて見せる
- 出したあとに失敗したとき、勝手に出し直したり、設定を変えて通そうとしたりしない。何が起きたかを読み取りで確かめて見せ、どうするか聞く

## してはいけないこと

- 戻し方・確かめ方・時間帯を確かめずに、本番に出す
- 戻せないことを伝えずに出す。「たぶん戻せる」と書く
- 本番で、デプロイの確認とは別に、この Skill だけの確認を挟む（本番への変更の確認の中に並べる）
- 戻し方を用意する変更（circuit breaker、ECR の設定、Lambda のエイリアス）を、聞かずに行う
- 列やテーブルを消すマイグレーションを、段階を分けることを勧めないまま、アプリと同じデプロイで流す
- 本番のデプロイに、AWS が本番に使わないよう勧めているもの（CDK の `--hotswap`・`--express`）や、ロールバックを止めるオプション（`--no-rollback`、`--disable-rollback`）を、利用者がはっきり頼んでいないのに使う
- 足りない秘密の値を作る・貼ってもらう・画面に出す
- 出したあとに壊れたとき、了承を取らずに戻す。勝手に出し直す

## 確かめた公式の説明

この Skill の挙動と値は、次のページ（2026年12月17日に確かめた）に基づく。AWS が更新するので、使う前に最新のページで確かめるよう勧める。

- Amazon ECS デベロッパーガイド: Deploy Amazon ECS services by replacing tasks（`minimumHealthyPercent`・`maximumPercent`、circuit breaker と CloudWatch のアラームの使い分け、Container image resolution）、How the Amazon ECS deployment circuit breaker detects failures（`COMPLETED` のデプロイへ戻す、ローリング更新だけで使える）、Stopping Amazon ECS service deployments（`stop-service-deployment --stop-type ROLLBACK`）、CannotPullContainer task errors（元のイメージが無いと取得に失敗する）、Troubleshooting ResourceInitializationError（秘密を取れないと起動しない）、Pass Secrets Manager secrets through Amazon ECS environment variables（起動時に読み込み、変えても動いているタスクには届かない）、Task definition parameters（`cpuArchitecture` の既定は `X86_64`）、Amazon ECS task definitions for 64-bit ARM workloads
- Amazon ECR ユーザーガイド: Preventing image tags from being overwritten（`IMMUTABLE`）、Automate the cleanup of images by using lifecycle policies（24時間以内に消す・アーカイブする、プレビュー）
- AWS Lambda デベロッパーガイド: Manage function versions（`$LATEST` はデプロイで上書きされる、出した版は変えられない）、Create an alias（`update-alias`）、Selecting and configuring an instruction set architecture（コンテナイメージは関数の種類に合わせて作る）、Deploy Node.js Lambda functions with container images（`--platform linux/amd64`）
- AWS CloudFormation ユーザーガイド: Choose how to handle failures when provisioning resources（`--disable-rollback` を付けなければ失敗した更新は戻る）、Roll back your CloudFormation stack on alarm breach with rollback triggers、Continue rolling back an update（`UPDATE_ROLLBACK_FAILED`）
- AWS CDK デベロッパーガイド: cdk deploy（`--express`・`--hotswap` は本番に勧めない、`--rollback-trigger-alarm-arns`）
- AWS Amplify ユーザーガイド: Create an instant rollback（5〜10秒、直近50個、マイグレーションは戻らない）、Skew protection（既定で有効）。AWS Amplify Hosting ユーザーガイド: Skew protection for Amplify deployments
- Elastic Load Balancing（Application Load Balancer）: Target group attributes の Deregistration delay（既定300秒、待っているあいだに切れると 500 番台）、Health checks for target groups（`HealthCheckPath`）
- AWS ホワイトペーパー「Blue/Green Deployments on AWS」: Best Practices for Managing Data Synchronization and Schema Changes（スキーマの変更をコードの変更と分け、足す変更を先に、消す変更を後にする。AWS は過去の資料として残している）
