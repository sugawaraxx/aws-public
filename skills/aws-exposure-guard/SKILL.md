---
name: aws-exposure-guard
description: AWS のものを誰からでも届く・誰でも見られる状態にする変更の前に止め、目的を聞いて、狭い代わりの方法（自分の IP だけに絞る、Session Manager で入る、署名付き URL、CloudFront の OAC、VPC の中から届くようにする、特定のアカウントだけに共有する）を出す。それでも開くときは、本番か検証か、料金がかかるかにかかわらず確認を取る。セキュリティグループで SSH・RDP・DB などのポートを `0.0.0.0/0`・`::/0` に開ける、S3 のバケットやオブジェクトを公開する（バケットポリシーの `Principal: "*"`、`public-read` などの ACL）、パブリックアクセスのブロックを外す、RDS を `--publicly-accessible` にする、EBS スナップショット・RDS スナップショット・AMI を `all` で共有する、Lambda の関数 URL を認証なしにする、と頼まれたとき、または AI が「つながらない」「見られない」を片付けるためにそうしようとしたときに使う。Use before any AWS change that would expose resources to the internet or to all AWS accounts, to stop, ask why, and offer a narrower alternative. すでに開いているものの点検には使わない。
---

# AWS のものを外に開く前の確認（aws-exposure-guard）

AWS のものを、誰からでも届く・誰でも見られる状態にする変更は、実行する前に止める。何のために開くのかを聞き、目的に合う狭い方法を出す。それでも開くときは、何が・誰に開くかを見せて確認を取ってから実行する。

防ぎたいことは次の4つ。

- 「つながらない」「見られない」を早く片付けようとして、SSH・RDP・DB のポートを世界中に開ける
- 1つのファイルを渡すために、バケットごと公開する。パブリックアクセスのブロックをアカウントごと外す
- 中身を確かめないまま、スナップショットや AMI をすべての AWS アカウントに共有する
- 一時的のつもりで開けたまま、閉じ忘れる

外に開いたものは、閉じるまでのあいだに読まれたデータや入られた跡を取り消せない。消す操作と同じ重さで扱う。

## この Skill が扱う範囲

この Skill は「実行する前に止める」ことだけを扱う。すでに開いているものを探す・点検するのは扱わない。点検は aws-cleanup の棚卸しや、AWS 公式のセキュリティの Skill、Security Hub・IAM Access Analyzer などに任せる。

## 対象になる操作

次のどれかに当たる変更は、この手順を通す。「外に開く」とは、インターネットのどこからでも届く、またはすべての AWS アカウント（認証された全員を含む）から使える状態にすること。

| 操作 | 外に開くかの見分け方 |
|---|---|
| セキュリティグループの受信ルールを足す・変える（`aws ec2 authorize-security-group-ingress`、`modify-security-group-rules`、`create-security-group` と一緒に作るルール） | 送り元が `0.0.0.0/0` か `::/0`（`--cidr`、`--ip-permissions` の `IpRanges` の `CidrIp`・`Ipv6Ranges` の `CidrIpv6`）。それに近い広い範囲（IPv4 で `/8` より広い、IPv6 で `/32` より広い）も同じに扱う。S3 はこの線より広い `aws:SourceIp` を「公開」とみなすので、この Skill でもそろえる |
| S3 のバケットポリシーを書く（`aws s3api put-bucket-policy`） | `Principal` が `"*"` か `{"AWS": "*"}` で、決まった値の条件（特定のアカウント・ロール、`aws:SourceIp` の狭い CIDR、`aws:SourceVpc`・`aws:SourceVpce`、`aws:SourceArn`、`aws:PrincipalOrgID` など）で絞っていない |
| S3 の ACL を付ける（`put-bucket-acl`、`put-object-acl`、`aws s3 cp`・`aws s3 sync` の `--acl`、`create-bucket --acl`） | `public-read`・`public-read-write`・`authenticated-read`、または `AllUsers`・`AuthenticatedUsers` のグループへの許可。`authenticated-read` は「AWS にログインできる全員」なので、これも外に開く。新しいバケットは既定で ACL が無効（オブジェクト所有者が「バケット所有者の強制」）で、ACL を付けると `AccessControlListNotSupported` で断られる。公開するために ACL を有効に戻す `put-bucket-ownership-controls` も対象にする |
| S3 のパブリックアクセスのブロックを外す・ゆるめる（`aws s3api put-public-access-block`・`delete-public-access-block`、アカウント全体の `aws s3control put-public-access-block`・`delete-public-access-block`） | 4つの設定（`BlockPublicAcls`・`IgnorePublicAcls`・`BlockPublicPolicy`・`RestrictPublicBuckets`）のどれかを `false` にする、または消す。外した時点で、すでにある公開のポリシーや ACL がそのまま効き始める |
| RDS・Aurora の DB インスタンスを外から届く設定にする（`create-db-instance`・`modify-db-instance`・`restore-db-instance-from-db-snapshot` などの `--publicly-accessible`） | `--publicly-accessible` を付ける。付けなくても、DB サブネットグループを指定しない、または `default` を指定すると、Aurora 以外は既定で外から届く設定になる。作るときは `--no-publicly-accessible` をはっきり付ける |
| EBS スナップショットを共有する（`aws ec2 modify-snapshot-attribute`） | `--attribute createVolumePermission --operation-type add --group-names all` |
| RDS・Aurora のスナップショットを共有する（`aws rds modify-db-snapshot-attribute`・`modify-db-cluster-snapshot-attribute`） | `--attribute-name restore --values-to-add all` |
| AMI を共有する（`aws ec2 modify-image-attribute`） | `--launch-permission "Add=[{Group=all}]"` |
| AMI・EBS スナップショットのパブリックアクセスのブロックを外す（`aws ec2 disable-image-block-public-access`・`disable-snapshot-block-public-access`、`enable-snapshot-block-public-access --state block-new-sharing` への切り替え） | 外す、またはゆるめる。EBS スナップショットは `block-all-sharing` から `block-new-sharing` にすると、前に公開したものがまた見えるようになる |
| Lambda の関数 URL を作る・変える（`aws lambda create-function-url-config`・`update-function-url-config`） | `--auth-type NONE`。URL を知っている誰でも認証なしで関数を呼べる |
| そのほかのリソースポリシー（SQS・SNS・ECR・KMS・Secrets Manager・Lambda の権限、ロールの信頼ポリシーなど） | `Principal` が `"*"` で、決まった値の条件で絞っていない |
| CloudFormation・CDK・Terraform で上のどれかを作る・変える | `terraform plan`・`cdk diff`・変更セットの中身、またはテンプレートに上のどれかが入っている（`0.0.0.0/0`、`PubliclyAccessible: true`、`BlockPublicAcls: false`、`Principal: "*"` など） |

対象外のもの。

- 一覧の取得・状態の確認（`describe-*`、`list-*`、`get-*`）
- 特定の IP（自分の IP の `/32` など）、同じ VPC、特定のセキュリティグループ、特定のアカウントだけに許す変更。外に開く変更ではないので、ふだんの手順（aws-account-guard など）で進める
- 利用者が公開するウェブサイトやアプリを作ると言っていて、ロードバランサーや CloudFront に 80・443 番を開けるとき。目的がはっきりしていて、開く範囲も目的どおりなので止めない。ただし EC2 や DB の 80・443 以外のポートを一緒に開けるなら、その分は対象になる

## ほかの Skill との分担

確認を挟むのは、次の4つの場面だけにする。確認が多すぎると、利用者が読まずに了承するようになるため。この表と下の決まりは、このリポジトリのほかの Skill にも同じ内容で書いている。

| 確認を挟む場面 | 担当 | 確認の中に並べるもの |
|---|---|---|
| 本番への変更 | aws-account-guard | 接続先（アカウントの末尾4桁・別名・リージョン）と、本番であること |
| 外に開く変更 | aws-exposure-guard（この Skill） | 何が・誰に・どこまで開くか、開く目的、選ばなかった狭い方法とその理由、閉じる日と閉じ方 |
| 消す・上書きする操作 | aws-destructive-guard | 消える範囲（件数・名前・大きさ）、戻せるか、試した結果 |
| 料金がかかる操作 | aws-cost-guard | 見積もり、止め忘れたときにかかり続ける費用 |

- 1つの頼みごとに複数の場面が当たるとき（本番のバケットのポリシーを置き換えて公開する、外から届く DB を作る、など）は、確認を1回にまとめる。接続先 → 外に開く範囲 → 消える範囲と戻せるか → 料金の順に1つの確認の中に並べ、最後に1回だけ了承を求める。Skill ごとに分けて何度も聞かない。コマンドが複数になるときは、全部のコマンドを同じ確認に並べる。並べていないコマンドには、その了承を使わない
- まとめた確認には、当たった場面の欄を全部置く。作り直す・控えを作る（写す・スナップショットを取る）操作が入るときは、料金の欄を必ず置く。かからない、または少ないときも、何にかかるかと、確かめた情報源を書く
- まとめた確認に消す操作か外に開く変更が入るときは、了承の取り方を名前を打ってもらう形（消すもの・開くものの名前）にそろえる。この1回の了承で、本番への変更の了承と料金の了承も済んだものとする
- 外に開く変更は、本番か検証か、料金がかかるかにかかわらず確認を挟む。ほかの3つの場面に当たらなくても省かない。開く前に目的を聞き、狭い方法を出すところまでは、この Skill の手順 1〜3 に従う
- 接続先を確かめる手順は aws-account-guard に従う。入っていなければ、少なくとも `aws sts get-caller-identity` で確かめる

この Skill での当てはめ方は次のとおり。

- **開く前に止めて、目的を聞く（手順 1〜3）** は、実行しないので確認ではない。利用者の答えを待つ
- **それでも開く（手順 4）** は「外に開く変更」の確認を取る。今のバケットポリシーや ACL を置き換える `put-*` は「消す・上書きする操作」にも当たるので、今の中身と変わるところを同じ確認に並べる
- **代わりの方法で新しく作るもの**（CloudFront のディストリビューション、Session Manager 用の VPC エンドポイント、踏み台の EC2 など）は、aws-cost-guard の見積もりを通す
- **閉じる**（受信ルールを消す、パブリックアクセスのブロックを戻す、共有の `all` を外す）は、通信やアクセスが止まる変更なので、aws-destructive-guard の手順（今の設定を保存してから消す）を通す。開いたときの確認に閉じ方を並べておき、閉じるときにその一覧を使う
- このプラグインの見張り（hook）にコマンドを止められた・確認に回されたときは、包む（`sh -c`・`eval`・`xargs`）、フルパスにする、別のプロファイルや環境変数にする、SDK やスクリプトに書き換える、といった形で打ち直さない。止められた理由を利用者にそのまま伝え、要るなら利用者が自分のターミナルで実行する。見張りの確認（Claude Code の許可の確認）は、上の表の確認とは別に出る。見張りがあることを理由に、表の確認を省かない

## 手順

### 1. 実行せずに止め、何を開こうとしているかを書き出す

対象の操作に当たると分かったら、実行しない。自分が組んだコマンドでも、利用者が貼ったコマンドでも同じ。何が・誰に・どこまで開くかを、読み取りだけで確かめて書き出す。

| 対象 | 確かめる読み取り |
|---|---|
| セキュリティグループ | `aws ec2 describe-security-group-rules --filters Name=group-id,Values=<ID>`（今のルール）、`aws ec2 describe-network-interfaces --filters Name=group-id,Values=<ID>`（そのグループが付いているもの） |
| S3 のバケット | `aws s3api get-public-access-block --bucket <名前>`、`aws s3control get-public-access-block --account-id <ID>`（アカウント全体）、`aws s3api get-bucket-policy-status --bucket <名前>`、`get-bucket-policy`、`get-bucket-ownership-controls`、`get-bucket-acl` |
| RDS・Aurora | `aws rds describe-db-instances --db-instance-identifier <名前>` の `PubliclyAccessible`・`DBSubnetGroup`・`VpcSecurityGroups` |
| EBS スナップショット・AMI | `aws ec2 describe-snapshot-attribute --attribute createVolumePermission`、`describe-image-attribute --attribute launchPermission`、`get-snapshot-block-public-access-state`、`get-image-block-public-access-state` |
| RDS のスナップショット | `aws rds describe-db-snapshot-attributes`・`describe-db-cluster-snapshot-attributes` |
| Lambda の関数 URL | `aws lambda get-function-url-config --function-name <名前>` |
| IaC | `terraform plan`、`cdk diff`、変更セットの `describe-change-set` で、上の表の値を探す |

- 開く先にあるもの（そのセキュリティグループが付いた EC2・DB、そのバケットの中身の種類、スナップショットの元のボリューム）を、名前と件数で書き出す。中身を読まない（S3 のオブジェクトや DB のデータを開いて確かめない）
- 頼まれたのが「つながらない」「見られない」なら、外に開くことが本当に要るかを先に疑う。つながらない原因は、セキュリティグループ以外（ルートテーブル、ネットワーク ACL、インスタンスにパブリック IP が無い、SSM エージェントが動いていない、IAM の権限）のことも多い。読み取りで原因を確かめてから手順 2 に進む

### 2. 目的を聞く

実行しなかったことと、その理由を一文で伝え、目的を聞く。一度に聞くのは次の4つまで。答えやすいよう、例を添える。

```
22 番を 0.0.0.0/0 に開けるのは、まだ実行していません。世界中から SSH の入口が見える状態になり、パスワードや鍵を当てようとする通信がすぐに来るためです。
もっと狭い方法で同じことができるかを決めたいので、教えてください。

1. 誰が入りますか（自分だけ／チームの数人／外部の人）
2. どこから入りますか（自宅や会社の決まった回線／毎回変わる／GitHub Actions など）
3. 入って何をしますか（ログを見る／設定を直す／DB に手元のツールでつなぐ）
4. いつまで要りますか（今日だけ／しばらく）
```

- 利用者がすでに目的を言っていれば、聞き直さずに手順 3 に進む
- 「とにかく開けて」と言われても、手順 3 の狭い方法を一度は出す。押し問答はしない。狭い方法を見せて断られたら、手順 4 に進む

### 3. 狭い代わりの方法を出す

目的に合う方法を、狭い順に2〜3個出す。それぞれ、何をすればよいか、何が要るか、料金がかかるかを1〜2行で書き、勧める1つを示す。

| やりたいこと | 狭い方法 | 要るもの・注意 |
|---|---|---|
| EC2 に SSH・RDP で入りたい | Session Manager で入る | 受信のポートを開けなくてよい。インスタンスで SSM エージェントが動き、Systems Manager に届く経路（パブリック IP、NAT Gateway、または VPC エンドポイント）と、インスタンスのロール（`AmazonSSMManagedInstanceCore` など）が要る。VPC エンドポイントや NAT Gateway を新しく作るなら aws-cost-guard を通す |
| 同上 | EC2 Instance Connect Endpoint で入る | パブリック IP の無いインスタンスにも SSH・RDP で入れる。エンドポイントの利用に追加の料金はかからない（AZ をまたぐデータ転送は別にかかる） |
| 同上 | 自分の IP だけに開ける | 送り元を `<自分の IP>/32` にする。自分の IP は `https://checkip.amazonaws.com` で調べられる。回線が変わると入れなくなる。使い終わったら消す |
| 手元から RDS・Aurora につなぎたい | Session Manager のポート転送で、VPC の中の EC2 を通してつなぐ | DB は外から届かないまま（`PubliclyAccessible` は `false` のまま）にできる。ドキュメント `AWS-StartPortForwardingSessionToRemoteHost` を使う。間に置く EC2 が要る |
| 同上 | DB のセキュリティグループで、アプリのセキュリティグループだけを送り元にする | CIDR ではなく、セキュリティグループの ID を送り元にする。同じ VPC の中のアプリからだけ届く |
| S3 のファイルを、特定の人に見せたい | 署名付き URL を渡す | バケットは公開しない。AWS CLI・SDK で作ると、IAM ユーザーの鍵で最長7日。ロールなど一時的な認証情報で作ると、その認証情報の期限で切れる。`aws s3 presign s3://<バケット>/<キー> --expires-in <秒>` |
| S3 の中身を、ウェブサイトとして誰でも見られるようにしたい | CloudFront の配信元に S3 を置き、オリジンアクセスコントロール（OAC）で CloudFront からだけ読めるようにする | バケットのパブリックアクセスのブロックは有効のまま。バケットポリシーは CloudFront のサービスプリンシパルとディストリビューションの ARN（`aws:SourceArn`）に絞る。CloudFront の料金は aws-cost-guard で見る |
| スナップショット・AMI をほかのアカウントに渡したい | 渡したいアカウントの ID だけに共有する | `--group-names all` ではなく `--user-ids <アカウント ID>`（EBS・AMI）、`--values-to-add <アカウント ID>`（RDS）。暗号化したスナップショットは公開できず、共有するにはカスタマーマネージドキーの共有も要る |
| Lambda を外から呼びたい | 関数 URL を `AWS_IAM` にする、または API Gateway で認証を付ける | 認証なし（`NONE`）にするなら、関数の中で呼び出し元を確かめる |

- 利用者の答えから、目的に合わない方法は出さない（GitHub Actions から入るなら、署名付き URL は関係ない）
- 料金がかかる方法には、かかることを書く。金額を出すときは aws-cost-guard の手順で確かめる。記憶の単価を書かない
- 狭い方法を選ばれたら、その方法の手順に進む。外に開く変更ではないので、この Skill の確認は要らない（ほかの場面に当たれば、その Skill の確認を取る）

### 4. それでも開くときは、確認を取る

狭い方法を見せたうえで「それでも開ける」と言われたら、次のことを決めてから確認を出す。

- 開く範囲を、頼まれた目的に要る分だけにする。ポートは要る番号だけ（全ポートの `-1` にしない）、セキュリティグループは対象の1つだけ、バケットは対象の1つだけ（アカウント全体のパブリックアクセスのブロックは外さない）、公開するのは要るプレフィックスのオブジェクトだけ
- いつ閉じるかを決めてもらう。決まらなければ「今日の作業が終わったら閉じる」を勧める
- 閉じるコマンドを、開くコマンドと一緒に組んでおく

確認は次の形で出す。

```
■ 接続先
  アカウント ********1234（別名: example-dev）／リージョン ap-northeast-1／検証

■ 外に開くもの
  セキュリティグループ sg-0123456789abcdef0（example-web-sg）の受信ルール
  TCP 22（SSH）を、世界中（0.0.0.0/0）から
  このグループが付いているもの: EC2 example-web（i-0123456789abcdef0）1台
  開く目的: 外部の協力会社が、毎回変わる回線から今日だけ入る
  選ばなかった狭い方法: Session Manager（協力会社に AWS のアカウントを渡せない）、
                        IP で絞る（相手の回線の IP が決まらない）
  開いているあいだに起きうること: 世界中から SSH のログインを試される。鍵が漏れていれば入られる

■ 閉じる日と閉じ方
  2026-12-17 の作業のあと
  aws ec2 revoke-security-group-ingress --group-id sg-0123456789abcdef0 --protocol tcp --port 22 --cidr 0.0.0.0/0 --profile example-dev --region ap-northeast-1

■ 実行するコマンド
  aws ec2 authorize-security-group-ingress --group-id sg-0123456789abcdef0 --protocol tcp --port 22 --cidr 0.0.0.0/0 --profile example-dev --region ap-northeast-1

開いてよければ、セキュリティグループの ID sg-0123456789abcdef0 を打ってください。
```

- 了承は、開くものの名前（セキュリティグループの ID、バケットの名前、DB の識別子、スナップショットや AMI の ID、関数の名前）を打ってもらって取る。「はい」「OK」だけなら実行せず、名前を打つよう頼む。開いているあいだに読まれたものは取り消せないので、消す操作と同じ取り方にする
- 本番や検証の区別、料金のかかり方にかかわらず、この確認は省かない
- 最初の依頼（「22 番を開けて」）は了承ではない。目的を聞き、狭い方法と開く範囲を見せたあとの返事で了承を取る
- 今のバケットポリシーや ACL を置き換えるときは、今の中身を Git に入らない場所に保存し、変わるところ（差分）を「■ 外に開くもの」の下に並べる
- パブリックアクセスのブロックを外すときは、外したあとに効き始めるもの（`get-bucket-policy-status` と ACL で見た、今ある公開のポリシーや ACL）を並べる
- 了承は、見せた範囲にだけ使う。ポートやバケットが増えたら、手順 1 からやり直す。同じ会話の前の了承を、別のリソースや別のポートに使わない

### 5. 実行と、実行後に確かめること

- 了承された範囲のコマンドだけを実行する。了承のあとに送り元やポートを広げない
- 終わったら、手順 1 と同じ読み取りで、開いた範囲が見せたとおりかを確かめて見せる（S3 は `get-bucket-policy-status` の `IsPublic`）
- 閉じる日と閉じるコマンドを、もう一度見せる。閉じるときは「ほかの Skill との分担」のとおり aws-destructive-guard の手順を通す
- 途中で失敗したら止める。どこまで変わったかを読み取りで確かめて見せ、続けるかを聞く

## してはいけないこと

- 目的を聞かず、狭い方法を出さないまま、外に開く変更を実行する
- 「はい」だけで開く。前の了承を別のリソースやポートに使う
- 1つのバケットのために、アカウント全体のパブリックアクセスのブロックを外す
- 全ポート（`--protocol -1`）や、要らないポートまで一緒に開ける
- 作るときに `--publicly-accessible` を黙って既定に任せる（Aurora 以外は外から届く設定になることがある）
- 暗号化されていないスナップショットや AMI を、中身を確かめないまま `all` で共有する
- 開くための回り道をする（バケットポリシーが断られたので ACL で開く、ブロックが邪魔なので外す、別のリージョンで開く、など）。断られたら止まって、そのことを伝える
- すでに開いているものの点検を、この Skill の中で始める（aws-cleanup や AWS 公式のセキュリティの Skill に任せる）

## 確かめた公式の説明

この Skill の見分け方と値は、次のページ（2026年12月17日に確かめた）に基づく。AWS が更新するので、使う前に最新のページで確かめるよう勧める。

- Amazon S3 ユーザーガイド: Blocking public access to your Amazon S3 storage（4つの設定、「公開」の意味、`aws:SourceIp` の広さの線）、Controlling ownership of objects and disabling ACLs for your bucket（新しいバケットは ACL が無効）、Access control list (ACL) overview（`public-read`・`authenticated-read` などの既定の ACL）、Download and upload objects with presigned URLs（有効期限）
- Amazon RDS: CreateDBInstance の `PubliclyAccessible`（指定しないときの既定）、Working with a DB instance in a VPC、Sharing a DB snapshot（`restore` 属性の `all`、暗号化したものは公開できない）
- Amazon EBS: Share an Amazon EBS snapshot（`createVolumePermission` の `all`）、Block public access for Amazon EBS snapshots
- Amazon EC2: Share an AMI with all AWS accounts、Understand block public access for AMIs（既定の設定）、Connect to an Amazon EC2 instance using EC2 Instance Connect Endpoint（料金）
- AWS Security Hub: Amazon EC2 のコントロール（EC2.13・EC2.14・EC2.19・EC2.53・EC2.54。`0.0.0.0/0` と `::/0` から開けてはいけないポートの一覧）
- AWS Systems Manager: Session Manager（受信のポートを開けずに入れる）、Start a session（ポート転送 `AWS-StartPortForwardingSessionToRemoteHost`）
- Amazon CloudFront: Restrict access to an Amazon S3 origin（OAC）
- AWS Lambda: Control access to Lambda function URLs（`AuthType` の `NONE` と `AWS_IAM`）
