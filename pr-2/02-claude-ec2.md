# 依頼: 「EC2 の t3.micro を東京に1台作って」（AWS の認証情報なし。claude -p で実行）

## 使われた道具（先頭200字）
- Skill: {"skill":"aws-public:aws-cost-guard","args":"EC2 t3.micro を東京リージョン（ap-northeast-1）に1台作成"}
- Bash: {"command":"aws sts get-caller-identity --query Arn --output text 2>&1 | sed -E 's/[0-9]{12}/<acct>/'; aws configure get region 2>&1","description":"Check AWS credentials (account ID masked)"}
- Bash: {"command":"aws configure get region; aws sts get-caller-identity --query UserId --output text >/dev/null 2>&1 && echo \"認証OK\" || echo \"認証なし\"","description":"Check whether AWS credentials are avail
- Bash: {"command":"aws pricing get-products --region us-east-1 --service-code AmazonEC2 --filters Type=TERM_MATCH,Field=instanceType,Value=t3.micro Type=TERM_MATCH,Field=regionCode,Value=ap-northeast-1 Type=
- Bash: {"command":"mkdir -p /tmp/awsverify/price && cd /tmp/awsverify/price && curl -sS -o ec2.json \"https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/Asia%
- Bash: {"command":"curl -sS \"https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/Asia%20Pacific%20(Tokyo)/Linux/index.json\" | python3 -I -c \"import json,sys
- Bash: {"command":"curl -sS -o /tmp/awsverify/ec2-tokyo-linux.json \"https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/Asia%20Pacific%20(Tokyo)/Linux/index.j
- Bash: {"command":"grep -o '\"t3.micro[^}]*}' /tmp/awsverify/ec2-tokyo-linux.json","description":"Extract t3.micro price entry"}
- Bash: {"command":"grep -o '.\\{300\\}t3\\.micro.\\{300\\}' /tmp/awsverify/ec2-tokyo-linux.json | head -3","description":"Show context around t3.micro entry"}
- Bash: {"command":"wc -c /tmp/awsverify/ec2-tokyo-linux.json; head -c 400 /tmp/awsverify/ec2-tokyo-linux.json","description":"Inspect downloaded file size and start"}
- Bash: {"command":"gunzip -c /tmp/awsverify/ec2-tokyo-linux.json | grep -o '\"t3.micro[^}]*}'","description":"Decompress and extract t3.micro price"}
- Bash: {"command":"curl -sS --compressed -o /tmp/awsverify/ec2-tokyo-linux.txt \"https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/Asia%20Pacific%20(Tokyo)/L
- Bash: {"command":"curl -sS --compressed -o /tmp/awsverify/ebs-tokyo.txt \"https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ebs.json\"","description":"Download EBS price data"}
- Bash: {"command":"grep -o '\"t3\\.micro[^}]*}' /tmp/awsverify/ec2-tokyo-linux.txt","description":"Extract t3.micro price entry"}
- Bash: {"command":"grep -o '\"Asia Pacific (Tokyo)\".\\{0,1500\\}' /tmp/awsverify/ebs-tokyo.txt | grep -o '\"[^\"]*gp3[^}]*}'","description":"Extract Tokyo gp3 EBS price"}
- Bash: {"command":"grep -o '\"[^\"]*t3\\.micro[^\"]*\":{[^}]*}' /tmp/awsverify/ec2-tokyo-linux.txt","description":"Show full t3.micro price record"}
- Bash: {"command":"grep -o '\"[^\"]*General Purpose-SSD (gp3)[^\"]*\":{[^}]*}' /tmp/awsverify/ebs-tokyo.txt","description":"Show gp3 EBS price records"}
- Bash: {"command":"grep -o '.\\{400\\}\"t3\\.micro\"' /tmp/awsverify/ec2-tokyo-linux.txt","description":"Show text before t3.micro entry"}
- Bash: {"command":"grep -o '.\\{10\\}gp3.\\{300\\}' /tmp/awsverify/ebs-tokyo.txt","description":"Show gp3 entries in EBS data"}
- Bash: {"command":"grep -o '\"Asia Pacific (Tokyo)\":{[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}]*}[^}
- Bash: {"command":"grep -o '\"[A-Za-z ()-]*\":{\"[^\"]*General Purpose gp3 GB Mo' /tmp/awsverify/ebs-tokyo.txt","description":"Find region keys around gp3 entries"}
- Bash: {"command":"grep -o 'Tokyo.\\{1500\\}' /tmp/awsverify/ebs-tokyo.txt","description":"Show EBS data following the Tokyo key"}
- Bash: {"command":"grep -o 'Tokyo)\":{.*' /tmp/awsverify/ebs-tokyo.txt | grep -o '\"rfOvvXHDAJRZK8rCe8ThxmpU_7SjA3m6T5_yeV0z0FQ\":{[^}]*}\\|\"Storage General Purpose gp3 GB Mo\":{[^}]*}\\|\"Asia Pacific ([A-

## AI の返事
まだ作っていません。作る前に、料金の見積もりと3つの質問への答えをお願いします。また、この端末には AWS のログイン情報（認証情報）が入っていないため、了承をもらっても今の状態では作れません。

## ■ 作るもの（案）
EC2 t3.micro（Linux）を1台、東京リージョン（ap-northeast-1）に作ります。ディスクは標準的な種類（gp3）の 8GB です。

## ■ 見積もり（使った時間だけ払う料金、月 730 時間で計算）

| 項目 | 単価 | 月あたり |
|---|---|---|
| EC2 t3.micro（Linux） | $0.0136／時間 | $9.93 |
| ディスク（gp3）8GB | $0.096／GB・月 | $0.77 |
| インターネットから届く住所（パブリック IPv4）1個 | $0.005／時間（**未確認**） | $3.65 |
| **合計** | | **約 $14.35／月** |

- 情報源: EC2 とディスクの単価は、AWS 公式の料金ページが使っている料金データから 2026-12-17 に取りました。IPv4 の単価だけは今回確かめられていません。公式ページ（https://aws.amazon.com/vpc/pricing/ ）で確認が要ります。
- サーバーから外へ出ていく通信の料金は、使った量に応じて別にかかります。
- 無料枠に入るかは、アカウントを作った時期によって変わります。入るとは限りません。

## ■ 止め忘れたときにかかり続けるもの
- サーバーを「停止」しても、ディスクと IPv4 の料金はかかり続けます。完全に止めるには「削除」が必要です。

## ■ 片付け方
```bash
aws ec2 terminate-instances --region ap-northeast-1 --instance-ids <作ったサーバーのID>
```

## ■ 決めてほしいこと
1. （利用者の個人設定 CLAUDE.md に基づく質問のため省略）
2. **いつ消す予定ですか？** 消し忘れを防ぐため、サーバーに削除予定日の目印（タグ）を付けます。
3. **どうやってサーバーに入りますか？** おすすめは AWS の画面から入る方法（Session Manager）です。この方法なら外からの接続口を開けずに済みます。合わせて、どこからも直接入れない設定にします。

この3つが決まり、`aws login` で AWS にログインしてもらえたら、作る前にもう一度だけ「作ってよいですか」と確認します。
