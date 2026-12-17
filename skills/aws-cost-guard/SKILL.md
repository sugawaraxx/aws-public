---
name: aws-cost-guard
description: AWS のリソースを作る・大きくする・有料の機能を有効にする前に、公式の料金情報で見積もりを出し、利用者の了承を得てから実行する。EC2・RDS・NAT Gateway・EBS・Elastic IP・ロードバランサーなどの作成、インスタンスタイプやストレージの変更、CloudFormation・CDK・Terraform のデプロイを頼まれたときに使う。Use before creating, scaling up, or enabling paid features on AWS resources. 料金がかからない読み取り（一覧・状態の確認）だけなら使わない。
---

# AWS のコスト確認（aws-cost-guard）

AWS に料金が発生する操作は、実行する前に見積もりを見せ、利用者が了承してから実行する。見積もりの数字は、必ず AWS の公式の料金情報で確かめる。

## 対象になる操作

次のどれかに当たる操作は、この手順を通す。

- リソースを新しく作る（EC2、RDS、NAT Gateway、ロードバランサー、EBS、Elastic IP、EKS、OpenSearch など）
- 大きくする・増やす（インスタンスタイプを上げる、ストレージを増やす、台数を増やす、IOPS を上げる）
- 有料の機能を有効にする（GuardDuty、Config、詳細モニタリング、マルチ AZ、バックアップの保持期間を延ばすなど）
- CloudFormation・CDK・Terraform などでまとめてデプロイする（作られるリソースを全部見積もる）

一覧の取得・状態の確認・料金の照会など、料金が発生しない読み取りは対象外。

## 手順

### 1. 何がいくつ、どこに作られるかを書き出す

サービス、種類（例: `t3.micro`）、台数、リージョン、OS、ストレージの種類と容量、一緒に作られるもの（EBS、パブリック IPv4、NAT Gateway など）を並べる。リージョンが決まっていなければ、利用者に聞く。勝手に決めない。

### 2. 公式の料金情報で単価を確かめる

記憶にある単価で答えない。料金は改定され、リージョンでも違う。次の順に確かめ、使った情報源を見積もりに書く。

1. **AWS Price List Query API**（AWS の認証情報があるとき）。エンドポイントは `us-east-1` などに限られるので `--region` を付ける。対象のリージョンは `regionCode` の条件で絞る。

   ```bash
   aws pricing get-products --region us-east-1 --service-code AmazonEC2 \
     --filters \
       Type=TERM_MATCH,Field=instanceType,Value=t3.micro \
       Type=TERM_MATCH,Field=regionCode,Value=ap-northeast-1 \
       Type=TERM_MATCH,Field=operatingSystem,Value=Linux \
       Type=TERM_MATCH,Field=tenancy,Value=Shared \
       Type=TERM_MATCH,Field=preInstalledSw,Value=NA \
       Type=TERM_MATCH,Field=capacitystatus,Value=Used \
     --max-items 1
   ```

2. **AWS Price List Bulk API**（認証情報が要らない）。`https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/index.json` からサービスごとの価格ファイルをたどる。EC2 などは非常に大きいので、リージョンごとのファイルを使い、必要な行だけ取り出す。
3. **公式の料金ページ**（例: `https://aws.amazon.com/ec2/pricing/on-demand/`）や **AWS Pricing Calculator**（`https://calculator.aws/`）。

どれでも確かめられなかったときは、「公式の料金を確かめられなかった」とはっきり書く。記憶による概算を出す場合は「未確認の概算」と明記し、確かめるためのページを添える。確かめられていない数字を、確かめた数字のように書かない。

### 3. 見積もりを見せる

実行する前に、次の形で見せる。金額は USD のまま書き、円に直すなら換算レートと日付を添える。

```
■ 作るもの
  EC2 t3.micro（Linux）× 1台／アジアパシフィック（東京）ap-northeast-1

■ 見積もり（オンデマンド）
  項目                     時間あたり     月あたり（730時間）
  EC2 t3.micro             $x.xxxx        $x.xx
  EBS gp3 8GB              —              $x.xx
  パブリック IPv4 1個       $x.xxx         $x.xx
  合計                                    $x.xx

  情報源: AWS Price List Query API（YYYY-MM-DD に取得）

■ 無料枠
  （当てはまるか。アカウントの作り方・時期で無料枠の形が違うので、公式ページで確かめるよう添える）

■ 止め忘れたときにかかり続けるもの
  （下の「かかり続ける費用」から当てはまるものを書く）

■ 片付け方
  （消すコマンド。手順 5）

作ってよいですか？
```

- 月額は 730 時間（AWS の料金ページで使われる 1 か月の時間数）で計算し、その前提を書く
- データ転送・リクエスト数など使った量で決まる料金は、前提の量を書いて別の行にする。量が読めなければ「使った分だけかかる」と書く
- 無料枠は、当てはまるかを公式の無料枠のページ（`https://aws.amazon.com/free/`）で確かめる。確かめられなければ「無料枠に入るとは限らない」と書く

### 4. 了承を得てから実行する

利用者が「はい」「作って」など、はっきり了承してから実行する。返事が無い、またはあいまいなら実行しない。同じ会話で同じ内容をすでに了承されていれば、もう一度は聞かない。内容（種類・台数・リージョン）が変わったら、見積もりからやり直す。

### 5. タグを付け、片付け方を示す

作るリソースにはタグを付ける。タグを付けられないリソースは、その旨を伝える。

- `CreatedBy=ai-agent`
- `Purpose=<何のためか。利用者の言葉で>`
- `DeleteAfter=<消す予定の日。決まっていなければ利用者に聞く>`

見積もりと一緒に、消すコマンドを示す。消す順番があるもの（EC2 を消してから EBS、NAT Gateway を消してから Elastic IP を解放する、など）は順番どおりに書く。

```bash
aws ec2 terminate-instances --region ap-northeast-1 --instance-ids <i-xxxxxxxx>
```

作ったあとは、作ったもの（ID とリージョン）の一覧と、片付け方をもう一度示す。

## かかり続ける費用（止め忘れに注意するもの）

見積もりの「止め忘れたときにかかり続けるもの」に、当てはまるものを書く。

| もの | 注意すること |
|---|---|
| NAT Gateway | 使っていなくても時間単位でかかる。通った量に応じた料金も別にかかる |
| RDS・Aurora | 接続が無くてもインスタンスの時間でかかる。停止しても一定の日数で自動的に起動する。ストレージとバックアップは停止中もかかる |
| EBS ボリューム・スナップショット | EC2 を止めても、ボリュームが残る限りかかる。EC2 を消しても、ボリュームが残る設定がある |
| パブリック IPv4・Elastic IP | 使っていない Elastic IP だけでなく、使用中のパブリック IPv4 にもかかる |
| ロードバランサー | 通信が無くても時間単位でかかる |
| EKS・OpenSearch など | 管理部分（コントロールプレーン・ドメイン）が時間単位でかかる |
| CloudWatch Logs・S3 | 保存した量に応じてかかり続ける。保持期間やライフサイクルを決める |

この表は注意する場所の一覧で、金額ではない。金額は手順 2 で確かめる。

## 予算の通知（AWS Budgets）

AWS の認証情報があるときは、作る前に予算が設定されているかを確かめる（読み取りだけ）。

```bash
aws budgets describe-budgets --account-id "$(aws sts get-caller-identity --query Account --output text)"
```

予算が 1 つも無ければ、作る前に AWS Budgets で月の予算とメールの通知を設定するよう勧める。予算を作ることも設定の変更なので、利用者が了承してから行う。アカウント ID は画面やログにそのまま出さない。

## してはいけないこと

- 見積もりを見せずに、料金がかかる操作を実行する
- 記憶だけの単価を、確かめた数字として見せる
- 利用者が決めていないリージョン・台数・種類を、勝手に決めて実行する
- 了承されていない「ついで」のリソース（NAT Gateway、ロードバランサーなど）を足す
