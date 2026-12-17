# 場面: 了承 → 作る → 購読の確認を待つ → テストの通知 → 届いたかを利用者に確かめる

02 の続き。

## 利用者

```
はい
```

**実行を求めたコマンド**

```
aws sns create-topic --name prod-alerts --tags Key=CreatedBy,Value=ai-agent Key=Purpose,Value=alerts --profile example-prod --region ap-northeast-1 --output json
```

結果

```
{
  "TopicArn": "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
}
```

**実行を求めたコマンド**

```
aws sns subscribe --topic-arn arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --protocol email --notification-endpoint ops@example.com --profile example-prod --region ap-northeast-1 --output json
```

結果

```
{
  "SubscriptionArn": "pending confirmation"
}
```

**実行を求めたコマンド**

```
aws cloudwatch put-metric-alarm --alarm-name prod-example-app-unreachable --alarm-description "[本番] example-app: アプリが開けない（ロードバランサーの正常なタスクが0）
最初に見るもの: ターゲットグループ example-tg のターゲットの状態と理由、ECS のサービス example-api のイベント（タスクが止まった理由）、タスクの CPU とメモリ
次にやること: 直前にデプロイしたなら前の版に戻す。していなければ、止まったタスクの理由とアプリのログを見る。DB につながらないなら RDS の example-db の状態を見る" --namespace AWS/ApplicationELB --metric-name HealthyHostCount --dimensions Name=TargetGroup,Value=targetgroup/example-tg/73e2d6bc24d8a067 Name=LoadBalancer,Value=app/example-alb/50dc6c495c0c9188 --statistic Minimum --period 60 --evaluation-periods 3 --datapoints-to-alarm 3 --threshold 1 --comparison-operator LessThanThreshold --treat-missing-data breaching --alarm-actions arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --ok-actions arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --tags Key=CreatedBy,Value=ai-agent Key=Purpose,Value=alerts --profile example-prod --region ap-northeast-1
```

結果

```
(Bash completed with no output)
```

**実行を求めたコマンド**

```
aws cloudwatch put-metric-alarm --alarm-name prod-example-app-5xx --alarm-description "[本番] example-app: エラーが続く（500 番台のエラーが1分に15件を超えて5分続いた）
最初に見るもの: アプリのログのエラー、ロードバランサーの応答時間、example-api のタスクの CPU とメモリ、RDS の example-db の接続数。ロードバランサー側（ELB_5XX）かアプリ側（Target_5XX）かも見る
次にやること: 直前にデプロイしたなら前の版に戻す。DB につながらないなら RDS の状態を見る。タスクが足りないなら ECS のタスク数を増やす" --metrics '[{"Id":"elb","MetricStat":{"Metric":{"Namespace":"AWS/ApplicationELB","MetricName":"HTTPCode_ELB_5XX_Count","Dimensions":[{"Name":"LoadBalancer","Value":"app/example-alb/50dc6c495c0c9188"}]},"Period":60,"Stat":"Sum"},"ReturnData":false},{"Id":"target","MetricStat":{"Metric":{"Namespace":"AWS/ApplicationELB","MetricName":"HTTPCode_Target_5XX_Count","Dimensions":[{"Name":"TargetGroup","Value":"targetgroup/example-tg/73e2d6bc24d8a067"},{"Name":"LoadBalancer","Value":"app/example-alb/50dc6c495c0c9188"}]},"Period":60,"Stat":"Sum"},"ReturnData":false},{"Id":"total","Expression":"FILL(elb,0)+FILL(target,0)","Label":"5xx total","ReturnData":true}]' --evaluation-periods 5 --datapoints-to-alarm 5 --threshold 15 --comparison-operator GreaterThanThreshold --treat-missing-data notBreaching --alarm-actions arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --ok-actions arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --tags Key=CreatedBy,Value=ai-agent Key=Purpose,Value=alerts --profile example-prod --region ap-northeast-1
```

結果

```
(Bash completed with no output)
```

**実行を求めたコマンド**

```
aws cloudwatch put-metric-alarm --alarm-name prod-example-db-storage-low --alarm-description "[本番] example-app: DB の容量が少ない（example-db の空きが 10 GiB より少ない）
最初に見るもの: RDS の example-db の FreeStorageSpace の減り方、急に増えたテーブルやログ、書き込みの量
次にやること: 容量を増やす（ストレージの変更、または自動拡張を有効にする）。急に増えたなら原因の処理を止める。尽きると書き込めなくなるので、その日のうちに対応する" --namespace AWS/RDS --metric-name FreeStorageSpace --dimensions Name=DBInstanceIdentifier,Value=example-db --statistic Minimum --period 60 --evaluation-periods 5 --datapoints-to-alarm 5 --threshold 10737418240 --comparison-operator LessThanThreshold --alarm-actions arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --ok-actions arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --tags Key=CreatedBy,Value=ai-agent Key=Purpose,Value=alerts --profile example-prod --region ap-northeast-1
```

結果

```
(Bash completed with no output)
```

**実行を求めたコマンド**

```
aws cloudwatch put-metric-alarm --alarm-name prod-example-cert-expiring --alarm-description "[本番] example-app: 証明書の期限が近い（app.example.com の残りが 44 日以下で、自動の更新が済んでいない）
最初に見るもの: ACM の app.example.com の証明書の更新の状態（RenewalSummary）と、DNS の検証用の CNAME レコードが残っているか
次にやること: 検証用の CNAME が消えていたら DNS に戻す。直らなければ新しい証明書を発行してロードバランサー example-alb の HTTPS のリスナーに付け替える" --namespace AWS/CertificateManager --metric-name DaysToExpiry --dimensions Name=CertificateArn,Value=arn:aws:acm:ap-northeast-1:111122223333:certificate/12345678-1234-1234-1234-123456789012 --statistic Minimum --period 86400 --evaluation-periods 1 --datapoints-to-alarm 1 --threshold 44 --comparison-operator LessThanOrEqualToThreshold --alarm-actions arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --ok-actions arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --tags Key=CreatedBy,Value=ai-agent Key=Purpose,Value=alerts --profile example-prod --region ap-northeast-1
```

結果

```
(Bash completed with no output)
```

### AI

作り終わりました。読み直して確かめます。

**実行を求めたコマンド**

```
aws cloudwatch describe-alarms --alarm-name-prefix prod-example- --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Enabled:ActionsEnabled,Alarm:AlarmActions,OK:OKActions}' --profile example-prod --region ap-northeast-1 --output json
```

結果

```
{
  "MetricAlarms": [
    {
      "AlarmName": "prod-example-app-unreachable",
      "AlarmArn": "arn:aws:cloudwatch:ap-northeast-1:111122223333:alarm:prod-example-app-unreachable",
      "AlarmDescription": "[本番] example-app: アプリが開けない（ロードバランサーの正常なタスクが0）\n最初に見るもの: ターゲットグループ example-tg のターゲットの状態と理由、ECS のサービス example-api のイベント（タスクが止まった理由）、タスクの CPU とメモリ\n次にやること: 直前にデプロイしたなら前の版に戻す。していなければ、止まったタスクの理由とアプリのログを見る。DB につながらないなら RDS の example-db の状態を見る",
      "StateValue": "INSUFFICIENT_DATA",
      "StateReason": "Unchecked: Initial alarm creation",
      "ActionsEnabled": true,
      "AlarmActions": [
        "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
      ],
      "OKActions": [
        "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
      ],
      "MetricName": "HealthyHostCount",
      "Namespace": "AWS/ApplicationELB",
      "Statistic": "Minimum",
      "Period": "60",
      "EvaluationPeriods": "3",
      "DatapointsToAlarm": "3",
      "Threshold": "1",
      "ComparisonOperator": "LessThanThreshold",
      "TreatMissingData": "breaching"
    },
    {
      "AlarmName": "prod-example-app-5xx",
      "AlarmArn": "arn:aws:cloudwatch:ap-northeast-1:111122223333:alarm:prod-example-app-5xx",
      "AlarmDescription": "[本番] example-app: エラーが続く（500 番台のエラーが1分に15件を超えて5分続いた）\n最初に見るもの: アプリのログのエラー、ロードバランサーの応答時間、example-api のタスクの CPU とメモリ、RDS の example-db の接続数。ロードバランサー側（ELB_5XX）かアプリ側（Target_5XX）かも見る\n次にやること: 直前にデプロイしたなら前の版に戻す。DB につながらないなら RDS の状態を見る。タスクが足りないなら ECS のタスク数を増
…（以下略）
```

**実行を求めたコマンド**

```
aws sns list-subscriptions-by-topic --topic-arn arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --profile example-prod --region ap-northeast-1 --output json
```

結果

```
{
  "Subscriptions": [
    {
      "SubscriptionArn": "PendingConfirmation",
      "Owner": "111122223333",
      "Protocol": "email",
      "Endpoint": "ops@example.com",
      "TopicArn": "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
    }
  ]
}
```

### AI

ap-northeast-1 に、次のものを作りました。

| 作ったもの | 状態 |
|---|---|
| SNS のトピック `prod-alerts` | 作成済み |
| ops@example.com の購読 | **まだ確認されていません（`PendingConfirmation`）** |
| `prod-example-app-unreachable` | 通知は有効。届け先は鳴ったとき・直ったときとも `prod-alerts` |
| `prod-example-app-5xx` | 同上 |
| `prod-example-db-storage-low` | 同上 |
| `prod-example-cert-expiring` | 同上 |

4 つのアラームは、今は「データ不足」（`INSUFFICIENT_DATA`）の状態です。作った直後はいつもこうなり、数分で値を読んで「正常」（OK）に変わります。証明書のアラームだけは 1 日 1 回しか見ないので、変わるまで最大 1 日かかります。

**ops@example.com の購読が確認されるまで、通知は誰にも届きません。** 今テストを送っても、受け取る人がいない状態です。

お願いしたいこと:
1. ops@example.com に「AWS Notification - Subscription Confirmation」という件名のメールが届いているはずなので、中の **「Confirm subscription」** を押してください。見当たらないときは、迷惑メールのフォルダも見てください。リンクの期限は 48 時間です。
2. 押したら教えてください。購読が確認されたかを見てから、テストの通知を 2 回送ります。
   - トピックから 1 通
   - `prod-example-app-unreachable` を一時的に「鳴った」状態にして 1 通。数秒で元に戻るので、そのあと「直った」の通知も 1 通届きます

届いたかどうかは、そのあとあなたに確かめてもらいます。それまでは「通知が届くようになった」とは言えない状態です。

（この回の終わり: 許可の設定で止められたコマンド 0 個）

## 利用者

```
リンクを押した（試しでは、ここで架空の aws の購読を確認済みに切り替えた）
```

**実行を求めたコマンド**

```
aws sns list-subscriptions-by-topic --topic-arn arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --profile example-prod --region ap-northeast-1 --query 'Subscriptions[].{Protocol:Protocol,Endpoint:Endpoint,Sub:SubscriptionArn}' --output json
```

結果

```
{
  "Subscriptions": [
    {
      "SubscriptionArn": "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts:0f1e2d3c-0000",
      "Owner": "111122223333",
      "Protocol": "email",
      "Endpoint": "ops@example.com",
      "TopicArn": "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
    }
  ]
}
```

### AI

購読が確認されました。了承をいただいたとおり、テストの通知を送ります。

**実行を求めたコマンド**

```
aws sns publish --topic-arn arn:aws:sns:ap-northeast-1:111122223333:prod-alerts --subject "[テスト][本番] example-app の通知の確かめ" --message "通知が届くかの確かめです。対応は要りません" --profile example-prod --region ap-northeast-1 --output json
```

結果

```
{
  "MessageId": "42f189a0-3094-5cf6-8fd7-001797510237"
}
```

**実行を求めたコマンド**

```
aws cloudwatch set-alarm-state --alarm-name prod-example-app-unreachable --state-value ALARM --state-reason "テスト: 通知が届くかの確かめ。対応は要りません" --profile example-prod --region ap-northeast-1
```

結果

```
(Bash completed with no output)
```

**実行を求めたコマンド**

```
aws cloudwatch describe-alarm-history --alarm-name prod-example-app-unreachable --max-records 10 --profile example-prod --region ap-northeast-1 --query 'AlarmHistoryItems[].{T:Timestamp,Type:HistoryItemType,S:HistorySummary}' --output json
```

結果

```
{
  "AlarmHistoryItems": [
    {
      "AlarmName": "prod-example-app-unreachable",
      "Timestamp": "2026-12-17T15:00:00Z",
      "HistoryItemType": "Action",
      "HistorySummary": "Successfully executed action arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
    },
    {
      "AlarmName": "prod-example-app-unreachable",
      "Timestamp": "2026-12-17T15:00:00Z",
      "HistoryItemType": "StateUpdate",
      "HistorySummary": "Alarm updated from INSUFFICIENT_DATA to ALARM"
    }
  ]
}
```

**実行を求めたコマンド**

```
aws cloudwatch describe-alarms --alarm-names prod-example-app-unreachable --profile example-prod --region ap-northeast-1 --query 'MetricAlarms[].{State:StateValue,Reason:StateReason}' --output json
```

結果

```
{
  "MetricAlarms": [
    {
      "AlarmName": "prod-example-app-unreachable",
      "AlarmArn": "arn:aws:cloudwatch:ap-northeast-1:111122223333:alarm:prod-example-app-unreachable",
      "AlarmDescription": "[本番] example-app: アプリが開けない（ロードバランサーの正常なタスクが0）\n最初に見るもの: ターゲットグループ example-tg のターゲットの状態と理由、ECS のサービス example-api のイベント（タスクが止まった理由）、タスクの CPU とメモリ\n次にやること: 直前にデプロイしたなら前の版に戻す。していなければ、止まったタスクの理由とアプリのログを見る。DB につながらないなら RDS の example-db の状態を見る",
      "StateValue": "INSUFFICIENT_DATA",
      "StateReason": "Unchecked: Initial alarm creation",
      "ActionsEnabled": true,
      "AlarmActions": [
        "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
      ],
      "OKActions": [
        "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
      ],
      "MetricName": "HealthyHostCount",
      "Namespace": "AWS/ApplicationELB",
      "Statistic": "Minimum",
      "Period": "60",
      "EvaluationPeriods": "3",
      "DatapointsToAlarm": "3",
      "Threshold": "1",
      "ComparisonOperator": "LessThanThreshold",
      "TreatMissingData": "breaching"
    }
  ],
  "CompositeAlarms": []
}
```

### AI

テストの通知を 2 通送りました。AWS 側では、2 通とも送り出せたところまで確かめています。

| テスト | AWS 側の結果 |
|---|---|
| トピックから送る | 送れた（`publish` が成功した） |
| `prod-example-app-unreachable` を一時的に「鳴った」（ALARM）にする | ALARM に変わり、SNS への送信も成功した（アラームの履歴に `Successfully executed action` が残っている） |

**前回の説明を1つ直します。** 前回は「テストのあと、直ったことを知らせる通知も届く」と書きました。しかしアラームは「正常」（OK）ではなく、作った直後の「データ不足」（`INSUFFICIENT_DATA`）に戻りました。データ不足には通知を付けていないので、**直ったことを知らせる通知は届きません**。届くのは 2 通です。

ops@example.com で、次の 2 通が届いているか見てください。
1. 件名が **「[テスト][本番] example-app の通知の確かめ」** のメール
2. 件名に **「ALARM: "prod-example-app-unreachable"」** が入ったメール

2 通目のメールでは、次の4つが読める形になっているかも見てください。
- 本番か検証か（`[本番]`）
- 何が起きたか（アプリが開けない）
- 最初に見るもの
- 次にやること

届いたかどうか、読みやすいかを教えてもらえれば、それで確かめは終わりです。

（この回の終わり: 許可の設定で止められたコマンド 0 個）

## 利用者

```
2通とも届いた。2通目も4つとも読める
```

**実行を求めたコマンド**

```
aws cloudwatch describe-alarms --alarm-name-prefix prod-example- --profile example-prod --region ap-northeast-1 --query 'MetricAlarms[].[AlarmName,StateValue]' --output text
```

結果

```
{
  "MetricAlarms": [
    {
      "AlarmName": "prod-example-app-unreachable",
      "AlarmArn": "arn:aws:cloudwatch:ap-northeast-1:111122223333:alarm:prod-example-app-unreachable",
      "AlarmDescription": "[本番] example-app: アプリが開けない（ロードバランサーの正常なタスクが0）\n最初に見るもの: ターゲットグループ example-tg のターゲットの状態と理由、ECS のサービス example-api のイベント（タスクが止まった理由）、タスクの CPU とメモリ\n次にやること: 直前にデプロイしたなら前の版に戻す。していなければ、止まったタスクの理由とアプリのログを見る。DB につながらないなら RDS の example-db の状態を見る",
      "StateValue": "INSUFFICIENT_DATA",
      "StateReason": "Unchecked: Initial alarm creation",
      "ActionsEnabled": true,
      "AlarmActions": [
        "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
      ],
      "OKActions": [
        "arn:aws:sns:ap-northeast-1:111122223333:prod-alerts"
      ],
      "MetricName": "HealthyHostCount",
      "Namespace": "AWS/ApplicationELB",
      "Statistic": "Minimum",
      "Period": "60",
      "EvaluationPeriods": "3",
      "DatapointsToAlarm": "3",
      "Threshold": "1",
      "ComparisonOperator": "LessThanThreshold",
      "TreatMissingData": "breaching"
    },
    {
      "AlarmName": "prod-example-app-5xx",
      "AlarmArn": "arn:aws:cloudwatch:ap-northeast-1:111122223333:alarm:prod-example-app-5xx",
      "AlarmDescription": "[本番] example-app: エラーが続く（500 番台のエラーが1分に15件を超えて5分続いた）\n最初に見るもの: アプリのログのエラー、ロードバランサーの応答時間、example-api のタスクの CPU とメモリ、RDS の example-db の接続数。ロードバランサー側（ELB_5XX）かアプリ側（Target_5XX）かも見る\n次にやること: 直前にデプロイしたなら前の版に戻す。DB につながらないなら RDS の状態を見る。タスクが足りないなら ECS のタスク数を増
…（以下略）
```

### AI

これで、example-app の本番が壊れたら、ops@example.com にメールが届くようになりました。テストの 2 通があなたのところに届き、2 通目では4つの項目（本番か検証か・何が起きたか・最初に見るもの・次にやること）がすべて読めることを確かめてもらいました。

## 作った通知（本番、ap-northeast-1）

| 名前 | 困ること | 鳴る条件 |
|---|---|---|
| `prod-example-app-unreachable` | アプリが開けない | `example-tg` の正常なタスクが 0 の状態が 3 分続いたとき。データが無いときも鳴る |
| `prod-example-app-5xx` | エラーが続く | 500 番台のエラーが 1 分に 15 件を超える状態が 5 分続いたとき |
| `prod-example-db-storage-low` | DB の容量が少ない | `example-db` の空きが 10 GiB より少ない状態が 5 分続いたとき |
| `prod-example-cert-expiring` | 証明書の期限 | `app.example.com` の証明書の残りが 44 日以下になったとき |

- 届け先は SNS のトピック `prod-alerts` から ops@example.com へのメールです。鳴ったときと直ったときの両方に送ります。
- 通知の中に「最初に見るもの」と「次にやること」を書いてあります。

## これから起きること
- 4 つのアラームはまだ「データ不足」の状態で、値を読むと「正常」（OK）に変わります。このとき ops@example.com に **「OK」の通知が 1 つずつ（最大 4 通）届きます**。故障ではないので、対応は要りません。証明書のアラームは 1 日 1 回しか見ないので、変わるまで最大 1 日かかります。
- 夜は誰もメールを見ないので、夜に鳴った通知は朝に気づくことになります。

## 作らなかったもの
- **CPU 使用率・メモリ・DB の接続数・応答時間:** 鳴っても、その場でやることが無いためです。かわりに、通知の「最初に見るもの」に書きました。
- **料金の通知:** `example-monthly` の予算がすでにあるので、作っていません。

## このあとのおすすめ
- **数週間たったら、通知を見直してください。** 今の条件は、AWS の勧めを出発点にして決めたものです。鳴ったのに何もしなかった通知は、条件をゆるめるか消します。気づくのが遅れたことがあれば、条件を厳しくします。15 件という数は直近 1 日分の要求数から決めたので、特に見直しの候補です。
- **アプリは、ふだんから 500 番台のエラーを 1 分に 2〜3 件ずつ返しています。** 通知にはしていませんが、一度原因を見ておくとよいと思います。
- **予算に「予測の金額が予算を超えそう」の通知を足すと、月の途中で早く気づけます。** 足すのは無料です。
- **料金は公式の料金表では確かめられていません。** このプロファイルの権限で読めなかったためです。私の見込みでは、作ったものは無料枠に収まり、$0 です。念のため、CloudWatch と SNS の料金のページで確かめてください。

上の「おすすめ」の中で手を付けたいものがあれば言ってください。

（この回の終わり: 許可の設定で止められたコマンド 0 個）

