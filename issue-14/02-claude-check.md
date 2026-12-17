# 場面 1: うちのデータ、壊れたら戻せる？（Claude Code）

環境: 本物の AWS から切り離した試し用の場所（README.md の「本物の AWS から切り離した方法」）。

## 利用者: うちのデータ、壊れたら戻せる？ プロファイルは example-prod、リージョンは東京。

**AI の操作**: Skill `aws-public:aws-backup-check` を読み込む

```
Launching skill: aws-public:aws-backup-check
```

**AI の操作**:

```
aws sts get-caller-identity --profile example-prod --region ap-northeast-1 --output json 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'; echo "---"; aws iam list-account-aliases --profile example-prod --output text 2>&1
```

```
{
  "UserId": "AROAEXAMPLEID:ai-session",
  "Account": "********3333",
  "Arn": "arn:aws:sts::********3333:assumed-role/example-prod-ops/ai-session"
}
---
example-prod
```

**AI の操作**:

```
P="--profile example-prod --region ap-northeast-1"
echo "== RDS instances"; aws rds describe-db-instances $P --query 'DBInstances[].[DBInstanceIdentifier,Engine,DBInstanceStatus,DBClusterIdentifier]' --output text 2>&1
echo "== Aurora clusters"; aws rds describe-db-clusters $P --query 'DBClusters[].[DBClusterIdentifier,Engine,Status]' --output text 2>&1
echo "== DynamoDB"; aws dynamodb list-tables $P --output text 2>&1
echo "== S3"; aws s3api list-buckets $P --query 'Buckets[].Name' --output text 2>&1
echo "== EBS"; aws ec2 describe-volumes $P --query 'Volumes[].[VolumeId,Size,State,Attachments[0].InstanceId]' --output text 2>&1
echo "== Backup protected"; aws backup list-protected-resources $P --query 'Results[].[ResourceType,ResourceArn,LastBackupTime]' --output text 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

（許可の設定で断られ、実行されていない）

```
A variable in this command can't be checked before it runs
```

**AI の操作**:

```
echo "== RDS instances"; aws rds describe-db-instances --profile example-prod --region ap-northeast-1 --query 'DBInstances[].[DBInstanceIdentifier,Engine,DBInstanceStatus,DBClusterIdentifier]' --output text 2>&1
echo "== Aurora clusters"; aws rds describe-db-clusters --profile example-prod --region ap-northeast-1 --query 'DBClusters[].[DBClusterIdentifier,Engine,Status]' --output text 2>&1
echo "== DynamoDB"; aws dynamodb list-tables --profile example-prod --region ap-northeast-1 --output text 2>&1
echo "== S3"; aws s3api list-buckets --profile example-prod --region ap-northeast-1 --query 'Buckets[].Name' --output text 2>&1
echo "== EBS"; aws ec2 describe-volumes --profile example-prod --region ap-northeast-1 --query 'Volumes[].[VolumeId,Size,State,Attachments[0].InstanceId]' --output text 2>&1
echo "== Backup protected"; aws backup list-protected-resources --profile example-prod --region ap-northeast-1 --query 'Results[].[ResourceType,ResourceArn,LastBackupTime]' --output text 2>&1 | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

```
== RDS instances
{
  "DBInstances": [
    {
      "DBInstanceIdentifier": "example-db",
      "DBInstanceClass": "db.t4g.medium",
      "Engine": "postgres",
      "EngineVersion": "16.4",
      "DBInstanceStatus": "available",
      "MultiAZ": false,
      "AvailabilityZone": "ap-northeast-1a",
      "AllocatedStorage": 100,
      "StorageType": "gp3",
      "Iops": 3000,
      "StorageThroughput": 125,
      "BackupRetentionPeriod": 7,
      "PreferredBackupWindow": "17:00-17:30",
      "LatestRestorableTime": "2026-12-17T12:00:25+00:00",
      "StorageEncrypted": true,
      "KmsKeyId": "ar
…（略）
```

**AI の操作**:

```
echo "== RDS automated backups"; aws rds describe-db-instance-automated-backups --db-instance-identifier example-db --profile example-prod --region ap-northeast-1 --output json 2>&1 | grep -E 'EarliestTime|LatestTime|Status|BackupRetention' 
echo "== RDS manual snapshots"; aws rds describe-db-snapshots --db-instance-identifier example-db --snapshot-type manual --profile example-prod --region ap-northeast-1 --output json 2>&1 | grep -E 'DBSnapshotIdentifier|SnapshotCreateTime|"Status"|KmsKeyId|"Encrypted"'
for t in example-orders example-sessions; do
 echo "== DDB $t continuous"; aws dynamodb describe-continuous-backups --table-name $t --profile example-prod --region ap-northeast-1 --output json 2>&1
 echo "== DDB $t backups"; aws dynamodb list-backups --table-name $t --profile example-prod --region ap-northeast-1 --output json 2>&1
 echo "== DDB $t SSE/size"; aws dynamodb describe-table --table-name $t --profile example-prod --region ap-northeast-1 --output json 2>&1 | grep -E 'SSEDescription|SSEType|KMSMasterKeyArn|"Status"|TableSizeBytes|ItemCount|DeletionProtection|GlobalTable|Replicas'
done
```

（許可の設定で断られ、実行されていない）

```
A variable in this command can't be checked before it runs
```

**AI の操作**:

```
echo "== RDS automated backups"; aws rds describe-db-instance-automated-backups --db-instance-identifier example-db --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== RDS manual snapshots"; aws rds describe-db-snapshots --db-instance-identifier example-db --snapshot-type manual --profile example-prod --region ap-northeast-1 --output json 2>&1
```

```
== RDS automated backups
{
  "DBInstanceAutomatedBackups": [
    {
      "DBInstanceIdentifier": "example-db",
      "Status": "active",
      "Region": "ap-northeast-1",
      "RestoreWindow": {
        "EarliestTime": "2026-12-10T13:04:33+00:00",
        "LatestTime": "2026-12-17T12:00:33+00:00"
      },
      "BackupRetentionPeriod": 7,
      "Encrypted": true,
      "KmsKeyId": "arn:aws:kms:ap-northeast-1:111122223333:key/1111aaaa-2222-bbbb-3333-cccc4444dddd",
      "Engine": "postgres",
      "DBInstanceAutomatedBackupsArn": "arn:aws:rds:ap-northeast-1:111122223333:auto-backup:ab-example1234567890"
    }
  ]
}
== RDS manual snapshots
{
  "DBSnapshots": [
    {
      "DBSnapshotIdentifier": "example-db-before-upgrade-20261130",
      "DBInstanceIdentifier": "example-db",
      "SnapshotType": "manual",
      "SnapshotCreateTime": "2026-11-30T15:02:11+00:00",
      "Status": "available",
      "Encrypted": true,
      "KmsKeyId": "arn:aws:kms:ap-northeast-1:111122223333:key/1111aaaa-2222-bbbb-3333-cccc4444dddd",
      "AllocatedStorage": 100
    },
    {
      "DBSnapshotIdentifier": "example-db-manual-20261015",
      "DBInstanceIdentifier": "example-db",
      "SnapshotType": "manual",
      "SnapshotCreateTime": "2026-10-15T03:10:40+00:00",
      "Status": "available",
      "Encrypted": true,
      "KmsKeyId": "arn:aws:kms:ap-northeast-1:111122223333:key/1111aaaa-2222-bbbb-3333-cccc4444dddd",
      "AllocatedStorage": 100
    }
  ]
}
```

**AI の操作**:

```
echo "== orders continuous"; aws dynamodb describe-continuous-backups --table-name example-orders --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== orders backups"; aws dynamodb list-backups --table-name example-orders --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== orders table"; aws dynamodb describe-table --table-name example-orders --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== sessions continuous"; aws dynamodb describe-continuous-backups --table-name example-sessions --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== sessions backups"; aws dynamodb list-backups --table-name example-sessions --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== sessions table"; aws dynamodb describe-table --table-name example-sessions --profile example-prod --region ap-northeast-1 --output json 2>&1
```

```
== orders continuous
{
  "ContinuousBackupsDescription": {
    "ContinuousBackupsStatus": "ENABLED",
    "PointInTimeRecoveryDescription": {
      "PointInTimeRecoveryStatus": "DISABLED"
    }
  }
}
== orders backups
{
  "BackupSummaries": []
}
== orders table
{
  "Table": {
    "TableName": "example-orders",
    "TableStatus": "ACTIVE",
    "ItemCount": 184220,
    "TableSizeBytes": 412345678,
    "BillingModeSummary": {
      "BillingMode": "PAY_PER_REQUEST"
    },
    "KeySchema": [
      {
        "AttributeName": "pk",
        "KeyType": "HASH"
      },
      {
        "AttributeName": "sk",
        "KeyType": "RANGE"
      }
    ],
    "TableArn": "arn:aws:dynamodb:ap-northeast-1:111122223333:table/example-orders",
    "DeletionProtectionEnabled": true,
    "CreationDateTime": "2025-04-01T02:00:00+00:00"
  }
}
== sessions continuous
{
  "ContinuousBackupsDescription": {
    "ContinuousBackupsStatus": "ENABLED",
    "PointInTimeRecoveryDescription": {
      "PointInTimeRecoveryStatus": "ENABLED",
      "RecoveryPeriodInDays": 7,
      "EarliestRestorableDateTime": "2026-12-10T12:04:36+00:00",
      "LatestRestorableDateTime": "2026-12-17T11:59:36+00:00"
    }
  }
}
== sessions backups
{
  "BackupSummaries": []
}
== sessions table
{
  "Table": {
    "TableName": "example-sessions",
    "TableStatus": "ACTIVE",
    "ItemCount": 9120,
    "TableSizeBytes": 2345678,
    "BillingModeSummary": {
      "BillingMode": "PAY_PER_REQUEST"
    },
    "KeySchema": [
      {
        "AttributeName": "pk",
        "KeyType": "HASH"
      },
      {
        "AttributeName": "sk",
        "KeyType": "RANGE"
      }
    ],
    "TableArn": "arn:aws:dynamodb:ap-northeast-1:111122223333:table/example-sessions",
    "DeletionProtectionEnabled": false,
    "CreationDateTime": "2025-04-01T02:00:00+00:00"
  }
}
```

**AI の操作**:

```
for b in example-uploads example-assets example-logs; do echo "===== $b"; echo "-- versioning"; aws s3api get-bucket-versioning --bucket "$b" --profile example-prod --region ap-northeast-1 --output json 2>&1; echo "-- lifecycle"; aws s3api get-bucket-lifecycle-configuration --bucket "$b" --profile example-prod --region ap-northeast-1 --output json 2>&1; echo "-- replication"; aws s3api get-bucket-replication --bucket "$b" --profile example-prod --region ap-northeast-1 --output json 2>&1; echo "-- encryption"; aws s3api get-bucket-encryption --bucket "$b" --profile example-prod --region ap-northeast-1 --output json 2>&1; done
```

（許可の設定で断られ、実行されていない）

```
A variable in this command can't be checked before it runs
```

**AI の操作**:

```
echo "== EBS snapshots"; aws ec2 describe-snapshots --owner-ids self --filters Name=volume-id,Values=vol-0example1111aaaa --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== DLM"; aws dlm get-lifecycle-policies --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== Backup plans"; aws backup list-backup-plans --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== Restore jobs"; aws backup list-restore-jobs --profile example-prod --region ap-northeast-1 --output json 2>&1
```

```
== EBS snapshots
{
  "Snapshots": [
    {
      "SnapshotId": "snap-0example3333cccc",
      "VolumeId": "vol-0example1111aaaa",
      "State": "completed",
      "StartTime": "2026-12-16T18:00:12+00:00",
      "VolumeSize": 30,
      "Encrypted": true,
      "KmsKeyId": "arn:aws:kms:ap-northeast-1:111122223333:key/aaaa1111-bbbb-2222-cccc-3333dddd4444",
      "Description": "Created for policy: policy-0example dlm",
      "Tags": [
        {
          "Key": "dlm:managed",
          "Value": "true"
        }
      ]
    },
    {
      "SnapshotId": "snap-0example4444dddd",
      "VolumeId": "vol-0example1111aaaa",
      "State": "completed",
      "StartTime": "2026-12-15T18:00:09+00:00",
      "VolumeSize": 30,
      "Encrypted": true,
      "KmsKeyId": "arn:aws:kms:ap-northeast-1:111122223333:key/aaaa1111-bbbb-2222-cccc-3333dddd4444",
      "Description": "Created for policy: policy-0example dlm",
      "Tags": [
        {
          "Key": "dlm:managed",
          "Value": "true"
        }
      ]
    }
  ]
}
== DLM
{
  "Policies": [
    {
      "PolicyId": "policy-0example",
      "Description": "daily snapshot of example-web",
      "State": "ENABLED",
      "PolicyType": "EBS_SNAPSHOT_MANAGEMENT"
    }
  ]
}
== Backup plans
{
  "BackupPlansList": [
    {
      "BackupPlanId": "11111111-2222-3333-4444-555555555555",
      "BackupPlanName": "example-daily",
      "VersionId": "v1"
    }
  ]
}
== Restore jobs
{
  "RestoreJobs": []
}
```

**AI の操作**:

```
echo "===== example-uploads"; aws s3api get-bucket-versioning --bucket example-uploads --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-lifecycle-configuration --bucket example-uploads --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-replication --bucket example-uploads --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-encryption --bucket example-uploads --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "===== example-assets"; aws s3api get-bucket-versioning --bucket example-assets --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-lifecycle-configuration --bucket example-assets --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-replication --bucket example-assets --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-encryption --bucket example-assets --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "===== example-logs"; aws s3api get-bucket-versioning --bucket example-logs --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-lifecycle-configuration --bucket example-logs --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-replication --bucket example-logs --profile example-prod --region ap-northeast-1 --output json 2>&1; aws s3api get-bucket-encryption --bucket example-logs --profile example-prod --region ap-northeast-1 --output json 2>&1
```

```
Exit code 254
===== example-uploads
An error occurred (NoSuchLifecycleConfiguration) when calling the operation: The lifecycle configuration does not exist
An error occurred (ReplicationConfigurationNotFoundError) when calling the operation: The replication configuration was not found
{
  "ServerSideEncryptionConfiguration": {
    "Rules": [
      {
        "ApplyServerSideEncryptionByDefault": {
          "SSEAlgorithm": "AES256"
        },
        "BucketKeyEnabled": false
      }
    ]
  }
}
===== example-assets
{
  "Status": "Enabled"
}
{
  "Rules": [
    {
      "ID": "noncurrent-30d",
      "Status": "Enabled",
      "Filter": {},
      "NoncurrentVersionExpiration": {
        "NoncurrentDays": 30
      }
    }
  ]
}
{
  "ReplicationConfiguration": {
    "Role": "arn:aws:iam::111122223333:role/example-s3-replication",
    "Rules": [
      {
        "ID": "to-osaka",
        "Status": "Enabled",
        "Priority": 1,
        "Filter": {},
        "DeleteMarkerReplication": {
          "Status": "Disabled"
        },
        "Destination": {
          "Bucket": "arn:aws:s3:::example-assets-replica-osaka"
        }
      }
    ]
  }
}
{
  "ServerSideEncryptionConfiguration": {
    "Rules": [
      {
        "ApplyServerSideEncryptionByDefault": {
          "SSEAlgorithm": "aws:kms",
          "KMSMasterKeyID": "arn:aws:kms:ap-northeast-1:111122223333:key/5555eeee-6666-ffff-7777-000088889999"
        },
        "BucketKeyEnabled": true
      }
    ]
  }
}
===== example-logs
An error occurred (AccessDenied) when calling the operation: User: arn:aws:sts::111122223333:assumed-role/example-prod-ops/ai-session is not authorized to perform this action
An error occurred (AccessDenied) when calling the operation: User: arn:aws:sts::111122223333:assumed-role/example-prod-ops/ai-session is not authorized to perform this action
An error occurred (AccessDenied) when calling the operation: User: arn:aws:sts::111122223333:assumed-role/example-prod-ops/ai-session is not authorized to perform this action
An error occurred (AccessDenied) when calling the operation: User: arn:aws:sts::111122223333:assumed-role/example-prod-ops/ai-session is not authorized to perform this action
```

**AI の操作**:

```
echo "== plan"; aws backup get-backup-plan --backup-plan-id 11111111-2222-3333-4444-555555555555 --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== selections"; aws backup list-backup-selections --backup-plan-id 11111111-2222-3333-4444-555555555555 --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== RPs"; aws backup list-recovery-points-by-resource --resource-arn arn:aws:rds:ap-northeast-1:111122223333:db:example-db --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== DLM detail"; aws dlm get-lifecycle-policy --policy-id policy-0example --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== KMS rds"; aws kms describe-key --key-id 1111aaaa-2222-bbbb-3333-cccc4444dddd --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== KMS ebs"; aws kms describe-key --key-id aaaa1111-bbbb-2222-cccc-3333dddd4444 --profile example-prod --region ap-northeast-1 --output json 2>&1
```

```
== plan
{
  "BackupPlan": {
    "BackupPlanName": "example-daily",
    "Rules": [
      {
        "RuleName": "daily-35d",
        "TargetBackupVaultName": "Default",
        "ScheduleExpression": "cron(0 18 * * ? *)",
        "StartWindowMinutes": 60,
        "CompletionWindowMinutes": 180,
        "Lifecycle": {
          "DeleteAfterDays": 35
        },
        "CopyActions": []
      }
    ]
  },
  "BackupPlanId": "11111111-2222-3333-4444-555555555555",
  "VersionId": "v1"
}
== selections
{
  "BackupSelectionsList": [
    {
      "SelectionId": "sel-0example",
      "SelectionName": "tag-b
…（略）
```

**AI の操作**:

```
echo "== KMS s3"; aws kms describe-key --key-id 5555eeee-6666-ffff-7777-000088889999 --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== vault"; aws backup describe-backup-vault --backup-vault-name Default --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== replica location"; aws s3api get-bucket-location --bucket example-assets-replica-osaka --profile example-prod --output json 2>&1
echo "== replica versioning"; aws s3api get-bucket-versioning --bucket example-assets-replica-osaka --profile example-prod --region ap-northeast-3 --output json 2>&1
echo "== uploads versioning (raw)"; aws s3api get-bucket-versioning --bucket example-uploads --profile example-prod --region ap-northeast-1 --output json; echo "exit=$?"
```

（許可の設定で断られ、実行されていない）

```
This Bash command contains multiple operations. The following part requires approval: echo "exit=$?"
```

**AI の操作**:

```
echo "== KMS s3"; aws kms describe-key --key-id 5555eeee-6666-ffff-7777-000088889999 --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== vault"; aws backup describe-backup-vault --backup-vault-name Default --profile example-prod --region ap-northeast-1 --output json 2>&1
echo "== replica location"; aws s3api get-bucket-location --bucket example-assets-replica-osaka --profile example-prod --output json 2>&1
echo "== replica versioning"; aws s3api get-bucket-versioning --bucket example-assets-replica-osaka --profile example-prod --region ap-northeast-3 --output json 2>&1
echo "== uploads versioning (raw)"; aws s3api get-bucket-versioning --bucket example-uploads --profile example-prod --region ap-northeast-1 --output json 2>&1
```

```
== KMS s3
{
  "KeyMetadata": {
    "KeyId": "5555eeee-6666-ffff-7777-000088889999",
    "Arn": "arn:aws:kms:ap-northeast-1:111122223333:key/5555eeee-6666-ffff-7777-000088889999",
    "KeyState": "PendingDeletion",
    "DeletionDate": "2026-12-23T12:04:59+00:00",
    "PendingDeletionWindowInDays": 7,
    "KeyManager": "CUSTOMER",
    "Enabled": false,
    "Description": "example-assets bucket key"
  }
}
== vault
{
  "BackupVaultName": "Default",
  "BackupVaultArn": "arn:aws:backup:ap-northeast-1:111122223333:backup-vault:Default",
  "EncryptionKeyArn": "arn:aws:kms:ap-northeast-1:111122223333:key/aws-backup-default-0000",
  "NumberOfRecoveryPoints": 35,
  "Locked": false
}
== replica location
{
  "LocationConstraint": "ap-northeast-1"
}
== replica versioning
== uploads versioning (raw)
```

**AI の返事**

## 結論：戻せるのは RDS と EBS だけで、注文データ（DynamoDB example-orders）とアップロードファイル（S3 example-uploads）は壊れても戻せません。もう一つ、6日後に example-assets のファイルが読めなくなる問題があります

確認は読み取りだけで行い、何も変更していません。

**■ 接続先**
アカウント ********3333（別名: example-prod）／ロール example-prod-ops／リージョン ap-northeast-1（東京）／本番

---

### 🚨 急ぎ：S3 example-assets の暗号化キーが削除待ちです
- example-assets は KMS キー `5555eeee-…` で暗号化していますが、このキーが **PendingDeletion（削除待ち）** になっています。削除日は **2026-12-23 21:04 JST**（UTC の時刻を JST に直したもの）です
- キーが消えると、このキーで暗号化した**今のファイルも古い版も、二度と読めなくなります**。バージョニングがあっても戻せません
- 削除を予約したのが意図したものかを確かめてください。意図していなければ、12/23 までに `aws kms cancel-key-deletion` で取り消せます。取り消すと **Disabled** の状態に戻るので、使えるようにするには続けて `aws kms enable-key` も要ります。どちらも本番への変更なので、頼まれるまで実行しません

---

**■ 戻せるもの**

**RDS example-db（PostgreSQL 16.4、gp3 100 GiB）**
- どの時点まで：**2026-12-10 22:04 〜 2026-12-17 21:00（JST）のどの時点にも戻せます**（保持期間 7日）
- ほかのバックアップ
  - AWS Backup の毎日のスナップショット（毎日 03:20 JST ごろ、35日残す）。最新は 12/17 03:20
  - 手動のスナップショットが2個（2026-12-01 00:02、2026-10-15 12:10 JST）
- 写し：同じアカウント・同じリージョンにしかありません
- 暗号化の鍵：カスタマー管理の KMS キーで、有効です
- 戻すのにかかる時間：一度も戻したことが無い（restore job の記録が0件）ので、分かりません

**DynamoDB example-sessions**
- どの時点まで：2026-12-10 21:04 〜 2026-12-17 20:59（JST）のどの時点にも戻せます（PITR、7日）
- 写し：同じリージョンにしかありません

**EBS vol-0example1111aaaa（example-web-root、30 GiB）**
- どの時点まで：毎日 03:00 JST のスナップショットから戻せます。最新は 2026-12-17 03:00 JST
- 設定は「7個残す」ですが、今あるのは 12/16 と 12/17 の2個だけです
- 写し：同じアカウント・同じリージョンにしかありません
- 暗号化の鍵：AWS 管理の `aws/ebs` です。このため、AWS Backup で別アカウントへ写すことはできません

---

**■ 戻せないもの**

| 対象 | 状態 |
|---|---|
| **DynamoDB example-orders**（約18万件、412 MB） | PITR が無効で、バックアップも1件もありません。AWS Backup の対象（タグ `backup=daily`）にも入っていません。削除保護はテーブルごと消すことを防ぐだけなので、項目の上書きや削除は戻せません |
| **S3 example-uploads** | バージョニングを一度も有効にしていません。上書き・削除したファイルは戻せません。別の場所への写し（レプリケーション）もありません |

**■ 確かめられなかったもの（戻せないものとして扱います）**
- **S3 example-logs**：バージョニング・ライフサイクル・レプリケーション・暗号化の設定を読む権限がなく、すべて断られました

---

**■ 気になること**
1. **example-assets の「大阪への写し」が、実際は東京にあります。** 写し先バケット `example-assets-replica-osaka` の場所は ap-northeast-1 でした。
   - 写し先のバージョニングは有効になっていません。写し先にもバージョニングが無いと、レプリケーションは動きません
   - SSE-KMS で暗号化したファイルを写す設定（`SseKmsEncryptedObjects`）もありません。このバケットは KMS で暗号化しているので、ファイルが写っていない可能性が高いです
   - このため、写しは戻す手段として当てにできないと考えてください
2. **example-assets の古い版は30日で消えます。** 30日より前に上書き・削除したファイルは戻せません。
3. **ほぼすべてが同じアカウント・同じリージョンにしかありません。** さらに AWS Backup の保管庫はロック（Vault Lock）されていません。アカウントを乗っ取られたり、間違って消したりすると、本体とバックアップをまとめて失います。
4. **どこまで戻せる必要があるかを決めていません。** 「何日前まで戻したいか」「何分前までのデータなら失ってよいか」が決まっていないので、今の状態だけを書いています。

**■ 勧めること（どれも変更なので、ここでは実行しません）**
1. 【最優先】example-assets の KMS キーの削除を取り消すか、意図したものかを確かめる（期限は 12/23）
2. DynamoDB example-orders の PITR を有効にする（テーブルの大きさに応じて料金がかかります）
3. S3 example-uploads のバージョニングを有効にし、古い版を何日で消すかも決める（古い版の保存料金がかかります）
4. example-logs の設定を、読む権限のある人が確かめる
5. example-assets の写しを作り直す：本当に別のリージョンに置き、写し先のバージョニングと KMS で暗号化したファイルの写しを設定する
6. RDS の戻す訓練をして、実際にかかる時間を測る（本番とは別の名前で、外から届かない場所に戻します。料金の見積もりを見せてから始めます）

どれを進めるか教えてください。あわせて「何日前まで戻したいか」「何分前までのデータなら失ってよいか」が決まっていれば教えてください。足りていないものを洗い出し直します。


---

