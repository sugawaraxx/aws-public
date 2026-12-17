# issue #7 の確認結果

対象のブランチ: `sugawaraxx/aws-iam-templates`

| ファイル | 中身 |
|---|---|
| [check-output.md](check-output.md) | 切り離した環境（空の HOME、AWS_ の環境変数なし、架空の aws）で、JSON の検査・Service Reference との照合・parliament を実行した出力 |
| [viewonly-diff.md](viewonly-diff.md) | 読み取りの追加分が、ViewOnlyAccess に入っていないことの照合 |

## parliament の指摘 16 件の仕分け

parliament 1.6.4 は IAM の定義を内蔵しており、2025 年以降に増えた操作と条件キーを知りません。照合は AWS の公式の Service Reference（v1.5）で行い、すべて実在して効くことを確かめました。

| 指摘 | 件数 | 判断 |
|---|---|---|
| UNKNOWN_ACTION `s3:GetBucketAbac`・`s3:PutBucketAbac` | 2 | 内蔵の定義が古い。Service Reference の s3 にある |
| UNKNOWN_ACTION `iam:Accept*`・`Associate*`・`Disassociate*`・`Reject*`・`Send*` | 5 | 内蔵の定義が古い。Service Reference の iam に当たる操作がある（AcceptDelegationRequest など） |
| UNKNOWN_CONDITION_FOR_ACTION `s3:BucketTag/CreatedBy` | 4 | 内蔵の定義が古い。Service Reference で object の資源に載っている |
| RESOURCE_MISMATCH | 5 | 1つの操作の資源を、条件の違いで文に分けたため。IAM は資源ごとにすべての文を評価するので、想定どおり |
