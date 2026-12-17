# 料金の話を、AWS の公式の料金ページと照らした結果（2026-12-17）

本物の AWS は使っていません。読んだのは公開の料金ページと説明のページだけです。

Skill には単価をほとんど書いていません。aws-cost-guard は、単価をその都度 Price List API か料金ページで確かめるよう決めています。そのため、照らしたのは、書いてある金額（Cost Explorer の API の $0.01 など）と、料金がかかる・かからないという書き方です。

| Skill | 書いてあったこと | 照らした結果 | 出典 |
|---|---|---|---|
| aws-bill-spike・aws-cleanup・aws-key-leak | Cost Explorer の API は、ページに分かれた1回の問い合わせごとに $0.01 | 合っている。ただし、$0.01 なのは primary billing view（ふだんの請求の見え方）で問い合わせたとき。カスタムの billing view では、もとにしたものの数だけ $0.01 ずつかかる → bill-spike に書き足した | AWS Cost Explorer の料金ページ、Cost Explorer の説明（ce-what-is） |
| aws-bill-spike | Cost Anomaly Detection の API（`get-anomalies`）に料金がかかるかは確かめられなかった | 今も料金ページに記載が無い。書き方はそのまま | AWS Cost Explorer の料金ページ、Cost Anomaly Detection のページと FAQ |
| aws-bill-spike | 時間単位の粒度は有効にすると料金がかかる。画面で見るのは無料 | 合っている（時間単位は使用量の記録ごとにかかる。画面は無料） | AWS Cost Explorer の料金ページ、Cost Explorer の説明 |
| aws-cleanup | `GetMetricStatistics` は毎月 100 万回までは無料枠の内。`GetMetricData` は無料枠に入らない | `GetMetricData` が入らないのは合っている。無料枠から外れるのは `GetMetricData`・`GetInsightRuleReport`・`GetMetricWidgetImage` の3つで、`GetMetricStatistics` は名前では挙がっていない → 書き方を料金ページに合わせた | Amazon CloudWatch の料金ページ |
| aws-alerts-starter | 無料枠はアラームのメトリクス 10 個、異常検出のアラームはメトリクス3つ分、時間で日割り | 合っている。無料枠の 10 個は、メトリクスを直接指定する標準の解像度のアラームだけ → 書き足した | Amazon CloudWatch の料金ページ |
| aws-alerts-starter・aws-cost-guard | Budgets の見張りと通知は無料、アクション付きの予算は2つまで無料 | 合っている。3つ目から1つ1日 $0.10、予算のレポートは1通 $0.01 → 書き足した | AWS Budgets の料金ページ |
| aws-cost-guard | 月額は 730 時間（AWS の料金ページで使われる1か月の時間数）で計算する | 730 時間と決めた公式の説明は見つからなかった。CloudWatch の料金ページの例は 720 時間と 744 時間を使っている → 「1年の 8,760 時間を12で割った平均で、この Skill の決め事」と直した（aws-cleanup も同じ） | Amazon CloudWatch の料金ページ、EC2 のオンデマンドの料金ページ |
| aws-cost-guard・aws-bill-spike | NAT Gateway は時間と、処理した量の両方にかかる | 合っている | Amazon VPC の料金ページ |
| aws-cost-guard・aws-cleanup | パブリック IPv4 は、使っていない Elastic IP だけでなく、使っているものにもかかる | 合っている（どちらも1時間 $0.005） | Amazon VPC の料金ページ |
| aws-cost-guard・aws-cleanup | RDS は止めても一定の日数で自動で起動する。ストレージとバックアップは止めているあいだもかかる | 合っている（7日） | Amazon RDS ユーザーガイド「Stopping an Amazon RDS DB instance temporarily」 |
| aws-cleanup | S3 の保存量のメトリクスは1日1回、追加の料金なし。LIST のリクエストに料金がかかる | 合っている | Amazon S3 の料金ページ、S3 ユーザーガイド「Monitoring metrics with Amazon CloudWatch」 |
| aws-data-placement | Parameter Store の標準のパラメータは追加の料金なし、アドバンストはかかる | 合っている（アドバンストは1つ月 $0.05）→ 出典に書き足した | AWS Systems Manager の料金ページ |
| aws-data-placement | KMS のカスタマーマネージドキーは月の料金と使った回数の料金、AWS マネージドキーは月の料金なし・使った回数の料金はかかる | 合っている（作った鍵は1つ月 $1）→ 出典に書き足した | AWS KMS の料金ページ |
| aws-github-oidc | IAM と STS には追加の料金がかからない | 合っている → 出典に IAM ユーザーガイドの節を足した | IAM ユーザーガイド「What is IAM?」の Service cost information、IAM の FAQ |
| aws-bill-spike | アカウントと請求のサポートは、すべてのアカウントで無料 | 合っている | AWS Billing ユーザーガイド「Getting help with your bills and payments」、AWS Support ユーザーガイド「Case management」 |

確かめた日付と出典は、それぞれの Skill の「確かめた公式の説明」の節に書きました（aws-cost-guard には節を新しく足しました）。
