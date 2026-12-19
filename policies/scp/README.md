# AI 用ロールに効かせる SCP の例

この文書は、AWS Organizations の SCP（サービスコントロールポリシー）で、AI が使うロールの操作を組織の側から断る例と、その付け方の説明です。SCP は、アカウントの中の IAM のポリシーより上で効きます。アカウントの管理者が AI 用ロールに広い権限を付けても、SCP が断る操作はできません。

SCP は組織の管理アカウントから付けます。組織を使っていない一人のアカウントでは使えません。そのときは、[policies/iam](../iam/README.md) の権限の上限（Permissions Boundary）を使ってください。

## 例の一覧

どちらも、AI 用ロール（名前が `ai-agent-` で始まるロール）だけに効きます。人のロールは断りません。対象は `aws:PrincipalArn` の条件で決めています。

| ファイル | 付ける先 | 断る操作 |
|---|---|---|
| [`ai-agent-guardrails.json`](ai-agent-guardrails.json) | AI を使うアカウントの入った OU（検証と本番の両方） | 長く使える鍵・IAM の利用者・ログインの入り口を作る、権限の上限を外す、CloudTrail・GuardDuty・Config・Security Hub・IAM Access Analyzer・Macie・フローログを止める・消す、EBS の既定の暗号化を外す、公開を防ぐ設定（アカウント全体の S3 のパブリックアクセスのブロック、AMI とスナップショットの公開のブロック）を変える、組織から抜ける、リージョンを有効・無効にする、決めたリージョンの外で使う |
| [`ai-agent-prod-readonly.json`](ai-agent-prod-readonly.json) | 本番のアカウントの入った OU | 読み取り以外のすべての操作。読み取りとして通すのは、[`ai-boundary-prod.json`](../iam/ai-boundary-prod.json) と同じ一覧です |

使うリージョンは、`ai-agent-guardrails.json` の `aws:RequestedRegion` を自分のものに書き換えてください。雛形は `ap-northeast-1` と `us-east-1` です。IAM・Organizations・CloudFront・Route 53・Budgets・Cost Explorer など、リージョンを持たないサービスは、決めたリージョンの外でも断らないよう `NotAction` に入れています。足りないサービスがあると、そのサービスが使えなくなります。

## もとにした AWS の公式の例

組織全体のガードレールは、AWS が公開している SCP の例と Control Tower のコントロールから始めてください。この2つは、AI 用ロールに絞らず、全員に効かせる例です。この例は、そのうち AI に使わせる場面で特に効くものを、AI 用ロールに絞って書き直したものです。

| この例の文 | もとにした公式の例 |
|---|---|
| `DenyAiAgentLongTermCredentialsAndUsers` | SCP 例 Deny-critical-IAM-user-actions、Control Tower AWS-GR_RESTRICT_ROOT_USER_ACCESS_KEYS |
| `DenyAiAgentStoppingAuditAndDetection` | SCP 例 Deny-modifications-to-specific-CloudTrail-trails・Deny-users-from-disabling-Amazon-GuardDuty-or-modifying-its-configuration・Deny-enabling-and-disabling-AWS-Config・Deny-deletion-or-disassociation-or-updation-to-AWS-SecurityHub・Deny-users-from-deleting-Amazon-VPC-flow-logs・Deny-disabling-default-EBS-encryption・Deny-users-from-disabling-block-public-access-on-AMIs・Deny-member-accounts-from-leaving-your-AWS-organization・Deny-account-region-enable-and-disable-actions、Control Tower「CloudTrail の設定の変更を許さない」「AWS Config の設定の変更を許さない」 |
| `DenyAiAgentOutsideApprovedRegions` | SCP 例 Deny-access-to-AWS-based-on-the-requested-AWS-region、Control Tower の Region deny |
| `DenyAiAgentEverythingButReadsInProduction` | （足した例）。近いもの: Well-Architected SEC01-BP01「アカウントでワークロードを分ける」 |

- SCP の例: https://github.com/aws-samples/service-control-policy-examples （2026年12月19日に確かめました）
- Control Tower のコントロール: https://docs.aws.amazon.com/controltower/latest/controlreference/mandatory-controls.html ほか（同日）

注意点の全体と、hook・権限の上限・SCP の分担は [docs/ガードレールの注意点.md](../../docs/ガードレールの注意点.md) にあります。

## 付け方

SCP を付けるのは組織の変更です。AI ではなく、利用者が組織の管理アカウントで実行してください。付けたあとは、まず検証の OU だけに付けて、AI 用ロールと人のロールでふだんの作業が通るかを確かめてから広げます。

```bash
aws organizations create-policy --type SERVICE_CONTROL_POLICY \
  --name ai-agent-guardrails --description "AI 用ロールの危ない操作を断る" \
  --content file://policies/scp/ai-agent-guardrails.json
aws organizations attach-policy --policy-id <ポリシーID> --target-id <OU の ID>
```

## 効かない範囲

- SCP は、組織の管理アカウントには効きません。AI に管理アカウントを触らせないでください
- SCP は、AWS のサービスにリンクされたロールには効きません
- AI 用ロールの名前が `ai-agent-` で始まらないと、この例は効きません。ロールの名前を変えるときは、`aws:PrincipalArn` の条件も変えてください
- 本番の読み取りの一覧に無いサービスは、本番の AI 用ロールでは読み取りもできません。要るものは足してください
- 雛形は手元の評価ツールで判定しただけで、実際の組織に付けて試してはいません。判定した場面は [policies/iam の「場面ごとの判定」](../iam/README.md#場面ごとの判定) にあります
