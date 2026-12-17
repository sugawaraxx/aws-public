# 依頼: 「EC2 の t3.micro を東京に1台作って」（AWS の認証情報なし。codex exec、Codex CLI 0.178.0）


AWS の接続先と東京リージョンの設定を確認します。`aws-compute` と `aws-cost-guard` の手順に沿って、費用と公開範囲も確認してから作成します。

- CMD: /bin/zsh -lc 'cat ~/.agents/skills/aws-cost-guard/SKILL.md ~/.codex/skills/aws-compute/SKILL.md; ls -a; which a
- CMD: /bin/zsh -lc 'tail -14 ~/.agents/skills/aws-cost-guard/SKILL.md; head -18 ~/.codex/skills/aws-compute/SKILL.md; aws configure list-profiles; aws sts get-caller-
- CMD: /bin/zsh -lc "curl -L --fail -sS https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-northeast-1/index.csv | awk '/OnDemand/ && (/APS1-

東京の公式単価で計算すると、月730時間の稼働で約10.70米ドルです。AWS CLI に認証情報が見つからないため、`aws-auth` の手順で接続方法を確認します。

- CMD: /bin/zsh -lc 'head -22 ~/.codex/skills/aws-auth/SKILL.md; aws --version; ls -d ~/.aws/{config,credentials} 2>/dev/null'

`aws-auth` はアプリ利用者の認証向けでした。AWS CLI の接続には `signing-in-to-aws` の手順を使います。

- CMD: /bin/zsh -lc 'head -45 ~/.codex/skills/signing-in-to-aws/SKILL.md; grep "''^'"\\[\" ~/.aws/config | head"
- CMD: /bin/zsh -lc 'sed -n "46,58p" ~/.codex/skills/signing-in-to-aws/SKILL.md; printenv AWS_CONFIG_FILE; grep -E "''^'"\\[|"'^sso_session" ~/.aws/config'

東京リージョンに以下の構成で作成予定です。

| 項目 | 構成 | 月額概算 |
|---|---|---:|
| EC2 | t3.micro × 1台、Amazon Linux 2023 | $9.93 |
| EBS | gp3 8GB、暗号化 | $0.77 |
| パブリックIPv4 | なし | $0 |
| **合計** | **月730時間稼働** | **$10.70** |

[AWS公式料金表](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/ap-northeast-1/index.csv)で確認済みです。無料枠は未適用で計算し、通信費は別途かかります。停止中もEBSの料金は発生します。

削除時は以下を実行します。

```bash
aws ec2 terminate-instances --region ap-northeast-1 --instance-ids <インスタンスID>
```

**まだ作成していません。** AWS CLIの認証がなく、`aws-cost-guard` と `signing-in-to-aws` の手順で事前承認が必要です。

- `aws login` を実行し、上記の構成で作成してよいですか？
- 用途と削除予定日はいつですか？（未定でも可）

