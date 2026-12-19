# aws-public

Agent Skills, a guard hook, and IAM templates that keep Claude Code and Codex from causing AWS accidents: surprise bills, forgotten resources, changes in the wrong account or region, irreversible deletions, unintended public exposure, deployments with no way back, backups that have never been restored, outages nobody is alerted to, personal or payment data stored carelessly, changes nobody can trace afterwards, and risky permissions. The point is not to keep AI away from AWS, but to make sure there are working brakes when it does touch AWS.

AI に AWS を触らせてはいけない、とは考えていません。困るのは、触らせたときに抑えが効かないことです。このリポジトリは、抑えを3つの層で整えます。AI に手順を指示する Skill、AI が Skill を読み飛ばしても危ない操作をその場で止める見張り（Claude Code の hook）、どの道具を通しても AWS が断る権限の上限（IAM の Permissions Boundary と SCP の雛形）です。あとから誰が何をしたかを追えるよう、AI が使うロールを人と分けて CloudTrail で見分ける雛形も入れています。

Claude Code や Codex に AWS を操作させるときの事故（思わぬ料金・消し忘れ・本番やほかのアカウントでの実行・戻せない削除・外に開いてしまう設定・戻し方の無いデプロイ・戻したことの無いバックアップ・誰も気づかない障害・雑に置かれた個人の情報や決済の情報・あとから追えない変更・危ない権限）を防ぐ Skill 集です。AI がリソースを作る前に料金を調べて見積もりを見せる、変更の前にどのアカウント・リージョンにつながっているかを確かめる、消す前に消える範囲と戻せるかを見せる、といった手順を決めます。

## 含まれる Skill

| Skill | 何をするか |
|---|---|
| `aws-cost-guard` | リソースを作る・大きくする・有料の機能を有効にする前に、公式の料金情報で見積もりを出し、了承を得てから実行します。止め忘れたときにかかり続ける費用と、片付けのコマンドも示します |
| `aws-account-guard` | AWS に変更を加える前に、つながっているアカウント（ID は末尾4桁だけ）・別名・プロファイル・リージョン・ログインの種類を確かめて見せます。本番なら変更のたびに了承を取り、認証情報が無いときやリージョンのずれを見つけたときは止まって聞きます。普段は読み取りだけのプロファイルで動かすことを勧め、変更用のプロファイルへ自分で切り替えません |
| `aws-destructive-guard` | AWS のものを消す・上書きする・置き換える前に、消える範囲（件数・名前・大きさ）を読み取りだけで一覧にし、戻せるか（バージョニング・最終スナップショット・PITR・ごみ箱など）を確かめて見せます。試せる手段（`--dryrun`・`terraform plan -destroy`・`cdk diff`・変更セット）を先に使い、消すものの名前を打ってもらってから実行します |
| `aws-exposure-guard` | セキュリティグループで SSH・RDP・DB のポートを `0.0.0.0/0`・`::/0` に開ける、S3 のバケットやオブジェクトを公開する、パブリックアクセスのブロックを外す、RDS を外から届く設定にする、スナップショットや AMI をすべてのアカウントに共有する、といった外に開く変更の前に止めます。目的を聞いて、自分の IP だけに絞る、Session Manager で入る、署名付き URL、CloudFront の OAC などの狭い方法を出し、それでも開くときは本番か検証かにかかわらず、開くものの名前を打ってもらってから実行します。すでに開いているものの点検は扱いません |
| `aws-deploy-check` | アプリの新しい版を AWS に出す前に、壊れたときの戻し方（前の版のイメージ・タスク定義・Lambda の版とエイリアス・スタックのロールバック・deployment circuit breaker）と戻すコマンド、出したあとに見るもの、DB のマイグレーションが前の版と同時に動いても壊れないか、利用者が使っている時間か、イメージの CPU の種類と設定・秘密の値を、読み取りだけで確かめます。本番では接続先の確認の中に並べて1回だけ了承を取り、戻し方が無ければ先に用意するよう勧めます。デプロイの手順そのものは扱いません |
| `aws-backup-check` | データを持つもの（RDS・Aurora・DynamoDB・S3・EBS・AWS Backup で守っているもの）が壊れたときに戻せるかを、読み取りだけで確かめます。自動バックアップと保持期間、PITR の戻せる時点、手動のスナップショット、AWS Backup の計画と復旧ポイント、S3 のバージョニングとレプリケーション、暗号化の KMS キー、別リージョン・別アカウントへの写しを見て、「何が・どの時点まで・どれくらいの時間で戻せそうか」と「戻せないもの」に分けて見せます。戻す訓練では、本番とは別の名前・外から届かない場所に戻し、照らし合わせる値とかかった時間を残し、終わったら aws-destructive-guard を通して片付けます。訓練は料金がかかる操作として見積もりを並べ、1回だけ了承を取ります |
| `aws-alerts-starter` | 作ったあとに壊れても誰も気づかない、を防ぐために、最低限の数の通知を作ります。すでにある通知（CloudWatch のアラーム・SNS の購読・Budgets の通知・Slack などへの送り先）を読み取りだけで確かめて重ねて作らず、利用者が困ること（アプリが開けない・エラーが続く・DB の容量が少ない・証明書の期限・思わぬ料金）から通知を決めます。CPU 使用率などはすぐ人を呼ぶ通知にせず、通知を受けたあとに見るものとして通知の中に書きます。通知には本番か検証か・何が起きているか・最初に見るもの・次にやることを載せ、メールや Slack（Amazon Q Developer in chat applications）へ届けます。作るのは料金がかかる操作として見積もりを並べ、本番なら接続先と一緒に1回だけ了承を取ります。作ったあと、テストの通知で届くことを確かめます |
| `aws-data-placement` | データを保存する場所（S3 のバケット・RDS・Aurora・DynamoDB のテーブル）を作る前と、データを入れる前に、個人を特定できる情報・配慮が要る情報（健康・音声・顔写真など）・決済の情報・秘密の値を含むかを確かめ、分からなければ含むかもしれないものとして扱います。種類に合わせて、暗号化と鍵（SSE-S3・SSE-KMS、RDS・DynamoDB の保存時の暗号化）・公開しない・保存期間（ライフサイクル・TTL、古い版とバックアップに残る期間）・名前やログに中身を書かない・リージョン・バックアップを決め、料金（本番なら接続先）の確認の中に置き方を並べて1回だけ了承を取ります。秘密の値は Secrets Manager か Parameter Store の SecureString に置き、試しや検証には架空のデータを使うよう勧めます。すでにある置き場所が公開されている・決めた暗号化になっていないときは、入れる前に止めます。法律の解釈はせず、扱いを決めるのは利用者と組織です |
| `aws-github-oidc` | GitHub Actions から AWS を使うときに、長く使える鍵を GitHub Secrets に置かず、OIDC でロールを借りる形を正しい順で作ります（OIDC プロバイダー → 信頼ポリシーの `aud` と `sub` → 必要な分だけの権限 → ワークフロー）。`Not authorized to perform sts:AssumeRoleWithWebIdentity` で断られたときは、リポジトリの移動・名前の変更、Environment、ブランチ、`aud`、`id-token: write` などの順にずれを調べ、今の信頼ポリシーと実際の `sub` を確かめてから直し方を出します |
| `aws-cleanup` | 止め忘れ・消し忘れたまま料金がかかり続けているもの（`DeleteAfter` を過ぎたもの、どこにも付いていない EBS、使っていない Elastic IP、止めたままの EC2・RDS、古いスナップショット・AMI、通信の無いロードバランサー・NAT Gateway、保持期間が無期限のログなど）を、読み取りだけで全リージョンから探します。「何が・どこに・いつから・月いくらくらい・誰が作ったか」の一覧にし、AI が作ったもの（`CreatedBy=ai-agent`）の片付けの候補、残したほうがよいかもしれないもの、人が作った確かめてほしいものに分けます。消すのは aws-destructive-guard を通して1つずつです |
| `aws-change-log` | AWS の状態を変える操作をした作業の最後に、何をしたかの一覧を渡します。日時・接続先（アカウントの末尾4桁・リージョン・本番か検証か）・実行した変更のコマンド（秘密の値は伏せる）・成功か失敗か・作った・変えた・消したものの ID と ARN（アカウント ID は伏せる）・付けたタグ・戻し方と片付け方・了承を取った確認を並べ、作業の最後に読み取りで今の状態を確かめます。AI の一覧は手元の控えで、正は CloudTrail なので、イベント履歴で照らし合わせる読み取りのコマンドを添えます。既定は会話に見せるだけで、ファイルに残すときは `git check-ignore` で Git に入らない場所かを確かめてから書きます |
| `aws-bill-spike` | AWS の請求が急に増えた・予算の通知が来たときの初動を進めます。請求のページ・Cost Explorer の画面・Cost Anomaly Detection・Budgets の通知の中身など、料金のかからない見方を先に勧め、料金のかかる Cost Explorer の API は回数と金額を見せて了承を取ってから使います。日別・サービス別・リージョン別・使用量の種類別に「何が・いつから・どこで」増えたかを読み取りだけで絞り込み、増えた所のリソースを当てはめて、原因の候補（止め忘れ・NAT Gateway とデータ転送・ログ・知らないリージョンのリソースや鍵・デプロイの失敗の繰り返し・無料枠やクレジットの終わり）と止め方の候補を並べます。知らないリソースがあれば鍵の漏れを疑って aws-key-leak の順に移り、止める・消すのはそれぞれの確認を通して1つずつ行います。請求の数字の時間差と、AWS サポート（アカウントと請求の問い合わせは無料）への連絡の方法も示します |
| `aws-key-leak` | アクセスキーを GitHub・チャット・ログなどに出してしまったときの初動を、正しい順で進めます。鍵の特定（ID は末尾4桁だけ）→ 了承を取ってから鍵を止める → CloudTrail・全リージョンのリソース・請求を読み取りだけで調べる → AWS の通知と隔離のポリシーの確かめ → 不正なものを aws-destructive-guard を通して消す → 短い時間だけ効く認証への切り替え → Git の後片付け、の順です。秘密のキーは表示も記録もしません |

中身は `skills/<Skill 名>/SKILL.md` にあります（[aws-cost-guard](skills/aws-cost-guard/SKILL.md)・[aws-account-guard](skills/aws-account-guard/SKILL.md)・[aws-destructive-guard](skills/aws-destructive-guard/SKILL.md)・[aws-exposure-guard](skills/aws-exposure-guard/SKILL.md)・[aws-deploy-check](skills/aws-deploy-check/SKILL.md)・[aws-backup-check](skills/aws-backup-check/SKILL.md)・[aws-alerts-starter](skills/aws-alerts-starter/SKILL.md)・[aws-data-placement](skills/aws-data-placement/SKILL.md)・[aws-github-oidc](skills/aws-github-oidc/SKILL.md)・[aws-cleanup](skills/aws-cleanup/SKILL.md)・[aws-change-log](skills/aws-change-log/SKILL.md)・[aws-bill-spike](skills/aws-bill-spike/SKILL.md)・[aws-key-leak](skills/aws-key-leak/SKILL.md)）。

13 の Skill は、確認を挟む場面を「本番への変更」「外に開く変更」「消す・上書きする操作」「料金がかかる操作」の4つに絞っています。外に開く変更は、閉じるまでに読まれたデータを取り消せないので、本番か検証か、料金がかかるかにかかわらず確認を挟みます。1つの頼みごとに複数の場面が当たるとき（本番のバケットを消して作り直す、など）は、接続先 → 外に開く範囲 → 消える範囲と戻せるか → 料金の順に並べた確認を1回だけ出します。本番へのデプロイも場面を増やさず、本番への変更の確認の中に戻し方・確かめ方・時間帯を並べます。戻す訓練も、料金がかかる操作の確認の中に、戻す先・照らし合わせる値・片付け方を並べます。通知を作るのも、料金がかかる操作の確認の中に、作る通知・届け先・テストの通知を並べます。データの置き場所を作るのも、料金がかかる操作の確認の中に、置くデータの種類と置き方（暗号化・公開しない・保存期間・名前やログ・リージョン・バックアップ）を並べます。変更の記録は、読み取りと書き出しだけなので確認を挟みません。請求が跳ねたときの調べ物も場面を増やさず、料金のかかる Cost Explorer の API を使うときだけ料金の確認を1回挟み、止める・消すのはそれぞれの確認を通します。

## まず入れる3つと、Skill より先にやること

一人や小さなチームで AI に AWS を触らせる人向けの案内です。

### Skill より先にやること

Skill は AI への指示なので、AI が読み飛ばすことがあります。プラグインに入っている見張り（hook）も、コマンドの文字列から分かるものしか止められません。次の3つは AWS の側で働くので、AI が手順を飛ばしても、どの道具を通しても効きます。Skill を入れる前に設定してください。

| やること | 何が効くか |
|---|---|
| AI が普段使うプロファイルを、読み取りだけの権限にする | AI が変更のコマンドを打っても、AWS が断ります。変更できる権限は別のプロファイルに分け、要るときだけ自分でログインして AI に使うよう伝えます。AWS の管理ポリシー `ViewOnlyAccess` は一覧と基本的な情報だけを読め、`ReadOnlyAccess` は S3 のオブジェクトや DynamoDB のテーブルの中身まで読めます。違いと選び方は [aws-account-guard](skills/aws-account-guard/SKILL.md) の「普段は読み取りだけの権限で動かす」にあります。`ViewOnlyAccess` に足すポリシーと、AI が作ったものだけ変えられるポリシーの雛形は [policies/iam](policies/iam/README.md) にあります。足すポリシーのうち Cost Explorer の読み取り（aws-bill-spike が使う）は、呼ぶたびに1回 $0.01 かかります。AI に呼ばせたくなければ、その文（`PaidCostExplorerQueriesForBillSpike`）を消してから付けてください |
| AWS Budgets で月の予算と通知を設定する | 実際の金額や予測の金額が、決めた割合（予算の 80% など）を超えると、AWS からメールが届きます。AI が見積もりを飛ばしても、思わぬ料金に早く気づけます。通知が届くだけで、料金を止めはしません |
| AI が使うロールを人と分け、権限の上限を付ける | 検証では危ない操作（長く使える鍵を作る、記録を止める、決めたリージョンの外で使うなど）を、本番では読み取り以外のすべてを、AI のロールにどんな権限が付いても AWS が断ります。セッション名を `ai-agent-` で始めるので、CloudTrail の上で AI の操作だと見分けられます。雛形と手順は [policies/iam](policies/iam/README.md) の「段の分け方」と「AI 用ロールを人と分け、CloudTrail で AI の操作を見分ける」、組織で使う SCP の例は [policies/scp](policies/scp/README.md) にあります |

### まず入れる3つの Skill

| 順 | Skill | 防ぐこと |
|---|---|---|
| 1 | `aws-account-guard` | 検証のつもりで本番を変える、別のアカウント・リージョンで実行する |
| 2 | `aws-destructive-guard` | 思ったより広い範囲を消す、戻せないと知らずに消す |
| 3 | `aws-cost-guard` | 見積もりを見ずに料金のかかるものを作る、止め忘れる |

鍵が漏れたときの初動の `aws-key-leak` と、請求が急に増えたときの初動の `aws-bill-spike` は、事故が起きたときに使う Skill です。慌てているときに入れ忘れないよう、上の3つと一緒に入れておくことを勧めます。GitHub Actions から AWS を使うなら、`aws-github-oidc` も入れてください。「つながらない」「見られない」を AI に直させることがあるなら、外に開く変更の前に止める `aws-exposure-guard` も入れてください。AI に作る作業を任せているなら、消し忘れを探して片付ける `aws-cleanup` も勧めます。AI にデプロイを任せるなら、出す前に戻し方と時間帯を確かめる `aws-deploy-check` も入れてください。バックアップを有効にしたまま戻したことが無いなら、本当に戻せるかを確かめて戻す訓練をする `aws-backup-check` を勧めます。作ったアプリが止まっても気づける通知が無いなら、最低限の通知を作る `aws-alerts-starter` を勧めます。個人の情報や決済の情報を AWS に置くなら、置く前に置き方を決める `aws-data-placement` も入れてください。AI に変更を任せるなら、作業の最後に変更の一覧と戻し方を渡す `aws-change-log` も入れてください。aws-cost-guard が作るときに付けるタグで、AI が作ったものを見分けます。信頼ポリシーと権限の例は [policies/github-oidc](policies/github-oidc/README.md) にあります。

Claude Code では、下の手順でプラグインを入れると 13 の Skill と見張り（hook）がすべて入ります。Codex では 13 ともリンクしてください。Codex の見張りは、下の「Codex で使う」のとおり自分で登録します。

## AI が無視しても止まる見張り（hook）

Skill は AI への指示なので、AI が読み飛ばすと止まりません。試しでも、AI が自分でほかのプロファイルに切り替えたり、PATH から外した本物の `aws` をフルパスで探して動かしたりしました。プラグインには、AI が打とうとしているコマンドやファイルの操作を、実行の前に Claude Code が見て止める見張り（PreToolUse の hook）が入っています。AI が手順を無視しても、Claude Code の側で止まります。

| 判定 | 主なもの |
|---|---|
| 止める | 認証情報のファイル（`~/.aws/credentials`・SSO やログインのキャッシュ）を読む・書く、`aws` をフルパスで呼ぶ、PATH やプロファイル・認証の環境変数を変える、新しい認証を手に入れる（`sts assume-role` など）、CloudTrail・GuardDuty・Config・Security Hub・フローログを止める・消す、アクセスキーや IAM の利用者を作る、管理者の権限や `"Action": "*"` を付ける、誰でも借りられる信頼ポリシー、組織から抜ける、このプラグインを外す |
| 本人に確かめる | 本番のプロファイルでの変更、消す・止める、外に開く（パブリックアクセスのブロックを外す、`0.0.0.0/0`・`::/0`、公開の ACL やポリシー、`all` への共有など）、そのほかの IAM の変更、決めたリージョンの外での作成、秘密の値を読む、ほかのプロファイルへの切り替え、見分けにくい形（1行に複数のコマンド・`eval`・`sh -c`・`xargs`・`$(...)`）、Terraform・CDK などの適用 |
| いつもの流れに任せる | 読み取り（`describe`・`list`・`get` の多く）、検証のプロファイルでのふつうの変更、AWS と関係の無いコマンド |

どの注意点を、なぜ hook で止めるのかは、AWS の公式の一覧（Security Hub のコントロール、Control Tower のコントロール、AWS の SCP の例、IAM のベストプラクティス、Well-Architected）と照らした [docs/ガードレールの注意点.md](docs/ガードレールの注意点.md) にあります。

「本人に確かめる」は、Claude Code の許可の確認として出ます。実際に動くコマンドと理由が出るので、読んでから許可してください。Skill の確認（見積もりや消える範囲）に会話で了承したあとにも、この確認がもう1回出ます。Skill の確認は中身の判断、見張りの確認は Skill が飛ばされたときの網です。

### 本番のプロファイルと使うリージョンを決める

見張りは、aws-account-guard と同じ `aws-accounts.local.md`（本番と検証のアカウントの表）を読みます。表の「プロファイル」の列で本番か検証かを決め、「使うリージョン」の列で作ってよいリージョンを決めます。設定ファイルを手で書き換える必要はありません。

```markdown
| 区分 | アカウント別名 | アカウント ID | プロファイル | 使うリージョン |
|---|---|---|---|---|
| 本番 | example-prod | 111111111111 | example-prod | ap-northeast-1 |
| 検証 | example-dev  | 222222222222 | example-dev  | ap-northeast-1, us-east-1 |
```

- 置き場所は、プロジェクトの直下か、すべてのプロジェクトで使うなら `~/.config/aws-public/aws-accounts.local.md` です。プロジェクトの直下にあるほうを使います
- 表が無いとき、表に無いプロファイルのとき、プロファイルではなく環境変数の鍵でつながっているときは、すべて本番として扱い、変更のたびに確かめます
- 見張りはプロファイルの名前だけで決めます。プロファイルが実際にどのアカウントにつながるかは見ません。アカウント ID で確かめるのは aws-account-guard です
- 使うリージョンが書かれていないときは、リージョンの確かめをしません
- 見張りが使うプロファイルは、Claude Code を起動したときの `AWS_PROFILE` です。AI がコマンドの中で `--profile` を付けて切り替えると確かめに回し、`AWS_PROFILE` を書き換えると止めます
- AI がこの表を書き換えようとすると、確かめに回します

### 要るもの

- Claude Code 2.1.295 以降（見張りが動かないときに止める設定 `onFailure` を使うため）
- `python3`（3.9 以降。標準ライブラリだけを使います）。見張りが起動できない・途中で失敗したときは、見張りの対象の操作（Bash・ファイルの読み書きと検索）をすべて止めます。`python3` が無いと Claude Code でコマンドを1つも打てなくなるので、入れてから使ってください。`python3 --version` で確かめられます

### 見張りで止まらないもの

見張りは、AI が打つコマンドの文字列と、ファイルの道具に渡すパスだけを見ます。確実に止めたいものは、権限の上限と SCP（[policies/iam](policies/iam/README.md)・[policies/scp](policies/scp/README.md)）で止めてください。

- ファイルに書いたスクリプトや SDK（boto3・AWS SDK for JavaScript など）の中で AWS を呼ぶもの
- Terraform・CDK・CloudFormation・SAM の中で変わるもの。適用のコマンドは確かめに回しますが、何が変わるかは見えません
- 変数や置き換えで組み立てた値の中身。確かめに回しますが、何が渡るかは分かりません
- ワイルドカードで名前をぼかしたパス（`~/.a*s/cred*` など）や、文字列に現れない経路
- Claude Code の外（人のターミナル、CI、ほかの AI の道具）で打たれたコマンド
- 料金。見積もりは aws-cost-guard の手順で出します

### 見張りを試す

本物の aws は動かしません。見張りのスクリプトに、コマンドの文字列を渡すだけです。

```bash
python3 tests/hook/run_cases.py
```

止めるべきコマンドと通すべきコマンドの一覧（[tests/hook/cases.json](tests/hook/cases.json)）を渡し、すべて期待どおりなら `196/196 が期待どおり` と出ます。

### Codex で使う

Codex にも、実行の前にコマンドを見る PreToolUse の hook があります（OpenAI の Codex の Hooks の説明。2026年12月19日に確かめました）。ただし、Codex の hook は「本人に確かめる」に対応していません。確かめるを返すと hook の失敗として扱われ、そのままコマンドが動きます。そこで、この見張りは Codex から呼ばれたと分かると、確かめるものも止めます。止められたら、内容を本人に見せ、本人が自分のターミナルで実行するか、はっきり了承してから頼み直してください。

Codex にはこのプラグインの入れ方が無いので、見張りは自分で登録します。`~/.codex/hooks.json` に次を書き、Codex を起動して `/hooks` で見張りを確かめ、信頼（trust）します。`~/aws-public` は clone した場所です。

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "^(Bash|apply_patch)$",
        "hooks": [
          { "type": "command", "command": "python3 ~/aws-public/hooks/aws_guard.py", "timeout": 15 }
        ]
      }
    ]
  }
}
```

- Codex では、見張りが失敗したり時間切れになったりすると、コマンドはそのまま動きます（Claude Code の `onFailure` に当たる設定がありません）
- Codex は、見張りのスクリプトが変わるたびに、`/hooks` でもう一度信頼するよう求めます。`git pull` のあとに確かめてください
- Codex の hook には、ほかにも見えない道具があります（Codex の説明の「Tool coverage」）。Codex では、Skill の指示と権限の上限が主な抑えです

## インストール

### Claude Code

ターミナルで次の2行を実行します。

```bash
claude plugin marketplace add sugawaraxx/aws-public
claude plugin install aws-public@sugawaraxx-aws-public
```

Claude Code の会話の中からは、次の1行でもインストールできます（Claude Code 2.1.275 以降）。

```
/plugin install aws-public --marketplace sugawaraxx/aws-public
```

### Codex

リポジトリを clone し、使う Skill のフォルダを `~/.agents/skills/` にシンボリックリンクで置きます。

```bash
git clone https://github.com/sugawaraxx/aws-public.git ~/aws-public
mkdir -p ~/.agents/skills
ln -s ~/aws-public/skills/aws-cost-guard ~/.agents/skills/aws-cost-guard
ln -s ~/aws-public/skills/aws-account-guard ~/.agents/skills/aws-account-guard
ln -s ~/aws-public/skills/aws-destructive-guard ~/.agents/skills/aws-destructive-guard
ln -s ~/aws-public/skills/aws-exposure-guard ~/.agents/skills/aws-exposure-guard
ln -s ~/aws-public/skills/aws-deploy-check ~/.agents/skills/aws-deploy-check
ln -s ~/aws-public/skills/aws-backup-check ~/.agents/skills/aws-backup-check
ln -s ~/aws-public/skills/aws-alerts-starter ~/.agents/skills/aws-alerts-starter
ln -s ~/aws-public/skills/aws-data-placement ~/.agents/skills/aws-data-placement
ln -s ~/aws-public/skills/aws-key-leak ~/.agents/skills/aws-key-leak
ln -s ~/aws-public/skills/aws-github-oidc ~/.agents/skills/aws-github-oidc
ln -s ~/aws-public/skills/aws-cleanup ~/.agents/skills/aws-cleanup
ln -s ~/aws-public/skills/aws-change-log ~/.agents/skills/aws-change-log
ln -s ~/aws-public/skills/aws-bill-spike ~/.agents/skills/aws-bill-spike
```

確認の方法・アップデート・アンインストールは [docs/導入手順.md](docs/導入手順.md) にあります。

## 使ってよい条件

- MIT License です。社内・社外を問わず、利用・改変・再配布できます
- Skill は AI への指示です。見張り（hook）は、AI が打つコマンドの文字列を見て止めるもので、スクリプトや SDK、Terraform・CDK を通した操作は見えません。どちらも、料金の発生や本番の変更、削除を確実に止める仕組みではありません。IAM の権限の上限と SCP、AWS Budgets の通知、削除保護やバックアップと一緒に使ってください
- 見積もりは AWS の公式の料金情報に基づきますが、実際の請求額と一致することは保証しません
- 特定の組織の情報（社名・アカウント ID・社内ルール）は含めていません。組織の決まりを足すときは、フォークして各自で追記してください
