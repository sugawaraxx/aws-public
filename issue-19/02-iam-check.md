# issue #19: IAM の雛形の検査と、手元の評価ツールでの場面ごとの判定

AWS のアカウントには接続していません。Service Reference は認証の要らない公開の JSON です。

## python3 tests/check_iam_policies.py --sar-dir <一時フォルダ> --download --markdown

| ファイル | Sid | アクション | 実在 | Resource が当たる資源の種類 | 条件キー |
|---|---|---|---|---|---|
| ai-own-resources-only.json | Ec2RunInstancesOnlyWithCreatedByTag | `ec2:RunInstances` | ある | instance,volume | aws:RequestTag/CreatedBy: 効く（資源:instance 資源:volume） |
| ai-own-resources-only.json | Ec2RunInstancesUseExistingResources | `ec2:RunInstances` | ある | image,key-pair,network-interface,security-group,snapshot,subnet | — |
| ai-own-resources-only.json | Ec2CreateVolumeAndSecurityGroupOnlyWithCreatedByTag | `ec2:CreateSecurityGroup` | ある | security-group | aws:RequestTag/CreatedBy: 効く（資源:security-group） |
| ai-own-resources-only.json | Ec2CreateVolumeAndSecurityGroupOnlyWithCreatedByTag | `ec2:CreateVolume` | ある | volume | aws:RequestTag/CreatedBy: 効く（資源:volume） |
| ai-own-resources-only.json | Ec2CreateSecurityGroupInExistingVpc | `ec2:CreateSecurityGroup` | ある | vpc | — |
| ai-own-resources-only.json | Ec2TagOnlyWhileCreating | `ec2:CreateTags` | ある | instance,network-interface,security-group,volume | ec2:CreateAction: 効く（操作） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:AttachVolume` | ある | instance,volume | aws:ResourceTag/CreatedBy: 効く（資源:instance 資源:volume） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:AuthorizeSecurityGroupEgress` | ある | security-group | aws:ResourceTag/CreatedBy: 効く（資源:security-group） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:AuthorizeSecurityGroupIngress` | ある | security-group | aws:ResourceTag/CreatedBy: 効く（資源:security-group） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:DeleteSecurityGroup` | ある | security-group | aws:ResourceTag/CreatedBy: 効く（資源:security-group） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:DeleteVolume` | ある | volume | aws:ResourceTag/CreatedBy: 効く（資源:volume） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:DetachVolume` | ある | instance,volume | aws:ResourceTag/CreatedBy: 効く（資源:instance 資源:volume） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:ModifyInstanceAttribute` | ある | instance,security-group,volume | aws:ResourceTag/CreatedBy: 効く（資源:instance 資源:security-group 資源:volume） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:ModifyVolume` | ある | volume | aws:ResourceTag/CreatedBy: 効く（資源:volume） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:RebootInstances` | ある | instance | aws:ResourceTag/CreatedBy: 効く（資源:instance） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:RevokeSecurityGroupEgress` | ある | security-group | aws:ResourceTag/CreatedBy: 効く（資源:security-group） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:RevokeSecurityGroupIngress` | ある | security-group | aws:ResourceTag/CreatedBy: 効く（資源:security-group） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:StartInstances` | ある | instance | aws:ResourceTag/CreatedBy: 効く（資源:instance） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:StopInstances` | ある | instance | aws:ResourceTag/CreatedBy: 効く（資源:instance） |
| ai-own-resources-only.json | Ec2ChangeOnlyResourcesTaggedCreatedBy | `ec2:TerminateInstances` | ある | instance | aws:ResourceTag/CreatedBy: 効く（資源:instance） |
| ai-own-resources-only.json | Ec2NewSecurityGroupRules | `ec2:AuthorizeSecurityGroupEgress` | ある | security-group-rule | — |
| ai-own-resources-only.json | Ec2NewSecurityGroupRules | `ec2:AuthorizeSecurityGroupIngress` | ある | security-group-rule | — |
| ai-own-resources-only.json | S3CreateBucketOnlyWithPrefixAndCreatedByTag | `s3:CreateBucket` | ある | bucket | aws:RequestTag/CreatedBy: 効く（操作） |
| ai-own-resources-only.json | S3CreateBucketOnlyWithPrefixAndCreatedByTag | `s3:TagResource` | ある | bucket | aws:RequestTag/CreatedBy: 効く（操作） |
| ai-own-resources-only.json | S3EnableAbacOnPrefixedBuckets | `s3:GetBucketAbac` | ある | bucket | — |
| ai-own-resources-only.json | S3EnableAbacOnPrefixedBuckets | `s3:PutBucketAbac` | ある | bucket | — |
| ai-own-resources-only.json | S3ChangeOnlyBucketsTaggedCreatedBy | `s3:DeleteBucket` | ある | bucket | aws:ResourceTag/CreatedBy: 効く（資源:bucket） |
| ai-own-resources-only.json | S3ChangeOnlyBucketsTaggedCreatedBy | `s3:PutBucketVersioning` | ある | bucket | aws:ResourceTag/CreatedBy: 効く（資源:bucket） |
| ai-own-resources-only.json | S3ChangeOnlyBucketsTaggedCreatedBy | `s3:PutLifecycleConfiguration` | ある | bucket | aws:ResourceTag/CreatedBy: 効く（資源:bucket） |
| ai-own-resources-only.json | S3ObjectsOnlyInBucketsTaggedCreatedBy | `s3:DeleteObject` | ある | object | s3:BucketTag/CreatedBy: 効く（資源:object） |
| ai-own-resources-only.json | S3ObjectsOnlyInBucketsTaggedCreatedBy | `s3:DeleteObjectVersion` | ある | object | s3:BucketTag/CreatedBy: 効く（資源:object） |
| ai-own-resources-only.json | S3ObjectsOnlyInBucketsTaggedCreatedBy | `s3:GetObject` | ある | object | s3:BucketTag/CreatedBy: 効く（資源:object） |
| ai-own-resources-only.json | S3ObjectsOnlyInBucketsTaggedCreatedBy | `s3:PutObject` | ある | object | s3:BucketTag/CreatedBy: 効く（資源:object） |
| ai-own-resources-only.json | RdsCreateOnlyWithPrefixAndCreatedByTag | `rds:AddTagsToResource` | ある | db,snapshot | aws:RequestTag/CreatedBy: 効く（操作） |
| ai-own-resources-only.json | RdsCreateOnlyWithPrefixAndCreatedByTag | `rds:CreateDBInstance` | ある | db | aws:RequestTag/CreatedBy: 効く（操作） |
| ai-own-resources-only.json | RdsCreateOnlyWithPrefixAndCreatedByTag | `rds:CreateDBSnapshot` | ある | db,snapshot | aws:RequestTag/CreatedBy: 効く（操作） |
| ai-own-resources-only.json | RdsUseExistingGroups | `rds:CreateDBInstance` | ある | og,pg,secgrp,subgrp | — |
| ai-own-resources-only.json | RdsUseExistingGroups | `rds:ModifyDBInstance` | ある | og,pg,secgrp,subgrp | — |
| ai-own-resources-only.json | RdsChangeOnlyResourcesTaggedCreatedBy | `rds:CreateDBSnapshot` | ある | db,snapshot | aws:ResourceTag/CreatedBy: 効く（資源:db 資源:snapshot） |
| ai-own-resources-only.json | RdsChangeOnlyResourcesTaggedCreatedBy | `rds:DeleteDBInstance` | ある | db | aws:ResourceTag/CreatedBy: 効く（資源:db） |
| ai-own-resources-only.json | RdsChangeOnlyResourcesTaggedCreatedBy | `rds:DeleteDBSnapshot` | ある | snapshot | aws:ResourceTag/CreatedBy: 効く（資源:snapshot） |
| ai-own-resources-only.json | RdsChangeOnlyResourcesTaggedCreatedBy | `rds:ModifyDBInstance` | ある | db | aws:ResourceTag/CreatedBy: 効く（資源:db） |
| ai-own-resources-only.json | RdsChangeOnlyResourcesTaggedCreatedBy | `rds:RebootDBInstance` | ある | db | aws:ResourceTag/CreatedBy: 効く（資源:db） |
| ai-own-resources-only.json | RdsChangeOnlyResourcesTaggedCreatedBy | `rds:StartDBInstance` | ある | db | aws:ResourceTag/CreatedBy: 効く（資源:db） |
| ai-own-resources-only.json | RdsChangeOnlyResourcesTaggedCreatedBy | `rds:StopDBInstance` | ある | db,snapshot | aws:ResourceTag/CreatedBy: 効く（資源:db 資源:snapshot） |
| ai-own-resources-only.json | DenyEc2TaggingAfterCreation | `ec2:CreateTags` | ある | *（すべて） | ec2:CreateAction: 効く（操作） |
| ai-own-resources-only.json | DenyCreatedByWithOtherValue | `ec2:CreateTags` | ある | *（すべて） | aws:TagKeys: 効く（資源 106 種類） |
| ai-own-resources-only.json | DenyCreatedByWithOtherValue | `ec2:CreateTags` | ある | *（すべて） | aws:RequestTag/CreatedBy: 効く（資源 106 種類） |
| ai-own-resources-only.json | DenyCreatedByWithOtherValue | `rds:AddTagsToResource` | ある | *（すべて） | aws:TagKeys: 効く（操作） |
| ai-own-resources-only.json | DenyCreatedByWithOtherValue | `rds:AddTagsToResource` | ある | *（すべて） | aws:RequestTag/CreatedBy: 効く（操作） |
| ai-own-resources-only.json | DenyCreatedByWithOtherValue | `s3:TagResource` | ある | *（すべて） | aws:TagKeys: 効く（操作 資源:accessgrant 資源:accessgrantsinstance 資源:accessgrantslocation 資源:storagelensgroup） |
| ai-own-resources-only.json | DenyCreatedByWithOtherValue | `s3:TagResource` | ある | *（すべて） | aws:RequestTag/CreatedBy: 効く（操作 資源:accessgrant 資源:accessgrantsinstance 資源:accessgrantslocation 資源:storagelensgroup） |
| ai-own-resources-only.json | DenyRemovingOrReplacingTags | `ec2:DeleteTags` | ある | *（すべて） | — |
| ai-own-resources-only.json | DenyRemovingOrReplacingTags | `rds:RemoveTagsFromResource` | ある | *（すべて） | — |
| ai-own-resources-only.json | DenyRemovingOrReplacingTags | `s3:PutBucketTagging` | ある | *（すべて） | — |
| ai-own-resources-only.json | DenyRemovingOrReplacingTags | `s3:UntagResource` | ある | *（すべて） | — |
| ai-readonly-additions.json | PriceListQueryForCostGuard | `pricing:DescribeServices` | ある | *（すべて） | — |
| ai-readonly-additions.json | PriceListQueryForCostGuard | `pricing:GetAttributeValues` | ある | *（すべて） | — |
| ai-readonly-additions.json | PriceListQueryForCostGuard | `pricing:GetProducts` | ある | *（すべて） | — |
| ai-readonly-additions.json | ViewBudgetsForCostGuard | `budgets:ViewBudget` | ある | budget | — |
| ai-readonly-additions.json | PaidCostExplorerQueriesForBillSpike | `ce:GetAnomalies` | ある | *（すべて） | — |
| ai-readonly-additions.json | PaidCostExplorerQueriesForBillSpike | `ce:GetCostAndUsage` | ある | *（すべて） | — |
| ai-readonly-additions.json | PaidCostExplorerQueriesForBillSpike | `ce:GetDimensionValues` | ある | *（すべて） | — |
| ai-readonly-additions.json | S3BucketSettingsForDestructiveGuard | `s3:GetBucketPolicy` | ある | bucket | — |
| ai-readonly-additions.json | S3BucketSettingsForDestructiveGuard | `s3:GetBucketVersioning` | ある | bucket | — |
| ai-readonly-additions.json | S3BucketSettingsForDestructiveGuard | `s3:GetLifecycleConfiguration` | ある | bucket | — |
| ai-readonly-additions.json | StackTemplatesForDestructiveGuard | `cloudformation:DescribeChangeSet` | ある | stack | — |
| ai-readonly-additions.json | StackTemplatesForDestructiveGuard | `cloudformation:GetTemplate` | ある | stack | — |
| ai-readonly-additions.json | RoleDetailsForDestructiveGuard | `iam:GetRole` | ある | role | — |
| ai-readonly-additions.json | KeyStateForDestructiveGuard | `kms:DescribeKey` | ある | key | — |
| ai-readonly-additions.json | SecretMetadataForDestructiveGuard | `secretsmanager:DescribeSecret` | ある | Secret | — |
| ai-readonly-additions.json | ListsWithoutResourceTypeForDestructiveGuard | `kms:ListAliases` | ある | *（すべて） | — |
| ai-readonly-additions.json | ListsWithoutResourceTypeForDestructiveGuard | `rbin:ListRules` | ある | *（すべて） | — |

- ai-own-resources-only.json: 空白を除いて 4797 文字（上限 6,144）
- ai-own-resources-only.json: IAM の書き込み・権限管理・タグ付けの操作 137 件をすべて拒否。読み取り扱いで拒否に入るもの: なし
- ai-readonly-additions.json: 空白を除いて 1351 文字（上限 6,144）
- ai-readonly-additions.json: 料金のかかる読み取りは PaidCostExplorerQueriesForBillSpike の文だけ（外すときはこの文ごと消す）

- Service Reference の版: budgets=v1.5, ce=v1.5, cloudformation=v1.5, ec2=v1.5, iam=v1.5, kms=v1.5, pricing=v1.5, rbin=v1.5, rds=v1.5, s3=v1.5, secretsmanager=v1.5

問題なし

## cd tests/iam_simulate && npm ci --ignore-scripts && node simulate.mjs --markdown

| # | 分類 | 場面 | 操作 | 対象 | 条件 | 期待 | 結果 |
|---|---|---|---|---|---|---|---|
| 1 | 作る | EC2 インスタンスを CreatedBy=ai-agent 付きで起動 | `ec2:RunInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0new` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 2 | 作る | EC2 起動時のボリュームに CreatedBy=ai-agent | `ec2:RunInstances` | `arn:aws:ec2:us-east-1:111122223333:volume/vol-0new` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 3 | 作る | EC2 起動時に既存の AMI を使う | `ec2:RunInstances` | `arn:aws:ec2:us-east-1::image/ami-0example` | — | allowed | allowed |
| 4 | 作る | EC2 起動時に既存のサブネットを使う | `ec2:RunInstances` | `arn:aws:ec2:us-east-1:111122223333:subnet/subnet-0example` | — | allowed | allowed |
| 5 | 作る | EC2 インスタンスをタグ無しで起動 | `ec2:RunInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0new` | aws:TagKeys=[Name] | implicitDeny | implicitDeny |
| 6 | 作る | EC2 インスタンスを CreatedBy=human で起動 | `ec2:RunInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0new` | aws:RequestTag/CreatedBy=human<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 7 | 作る | 起動と同時のタグ付け（CreatedBy=ai-agent, CreateAction=RunInstances） | `ec2:CreateTags` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0new` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy]<br>ec2:CreateAction=RunInstances | allowed | allowed |
| 8 | 作る | 起動と同時のタグ付けで CreatedBy=human | `ec2:CreateTags` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0new` | aws:RequestTag/CreatedBy=human<br>aws:TagKeys=[CreatedBy]<br>ec2:CreateAction=RunInstances | explicitDeny | explicitDeny |
| 9 | 作る | EBS ボリュームを CreatedBy=ai-agent 付きで作成 | `ec2:CreateVolume` | `arn:aws:ec2:us-east-1:111122223333:volume/vol-0new` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 10 | 作る | EBS ボリュームをタグ無しで作成 | `ec2:CreateVolume` | `arn:aws:ec2:us-east-1:111122223333:volume/vol-0new` | aws:TagKeys=[Name] | implicitDeny | implicitDeny |
| 11 | 作る | セキュリティグループを CreatedBy=ai-agent 付きで作成 | `ec2:CreateSecurityGroup` | `arn:aws:ec2:us-east-1:111122223333:security-group/sg-0new` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 12 | 作る | セキュリティグループを既存の VPC に作る | `ec2:CreateSecurityGroup` | `arn:aws:ec2:us-east-1:111122223333:vpc/vpc-0example` | — | allowed | allowed |
| 13 | 作る | セキュリティグループを CreatedBy=human で作成 | `ec2:CreateSecurityGroup` | `arn:aws:ec2:us-east-1:111122223333:security-group/sg-0new` | aws:RequestTag/CreatedBy=human<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 14 | 作る | S3 バケット ai-agent-demo を CreatedBy=ai-agent 付きで作成 | `s3:CreateBucket` | `arn:aws:s3:::ai-agent-demo` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 15 | 作る | S3 作成時のタグ付け（ai-agent-demo, CreatedBy=ai-agent） | `s3:TagResource` | `arn:aws:s3:::ai-agent-demo` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 16 | 作る | S3 バケット ai-agent-demo をタグ無しで作成 | `s3:CreateBucket` | `arn:aws:s3:::ai-agent-demo` | aws:TagKeys=[Name] | implicitDeny | implicitDeny |
| 17 | 作る | S3 バケット ai-agent-demo を CreatedBy=human で作成 | `s3:CreateBucket` | `arn:aws:s3:::ai-agent-demo` | aws:RequestTag/CreatedBy=human<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 18 | 作る | S3 バケット team-data（名前が ai-agent- 以外）を作成 | `s3:CreateBucket` | `arn:aws:s3:::team-data` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 19 | 作る | S3 ai-agent-demo の ABAC を有効にする | `s3:PutBucketAbac` | `arn:aws:s3:::ai-agent-demo` | — | allowed | allowed |
| 20 | 作る | RDS ai-agent-db を CreatedBy=ai-agent 付きで作成 | `rds:CreateDBInstance` | `arn:aws:rds:us-east-1:111122223333:db:ai-agent-db` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 21 | 作る | RDS 作成時のタグ付け（ai-agent-db） | `rds:AddTagsToResource` | `arn:aws:rds:us-east-1:111122223333:db:ai-agent-db` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 22 | 作る | RDS 作成時に既存のサブネットグループを使う | `rds:CreateDBInstance` | `arn:aws:rds:us-east-1:111122223333:subgrp:default` | — | allowed | allowed |
| 23 | 作る | RDS ai-agent-db をタグ無しで作成 | `rds:CreateDBInstance` | `arn:aws:rds:us-east-1:111122223333:db:ai-agent-db` | aws:TagKeys=[Name] | implicitDeny | implicitDeny |
| 24 | 作る | RDS ai-agent-db を CreatedBy=human で作成 | `rds:CreateDBInstance` | `arn:aws:rds:us-east-1:111122223333:db:ai-agent-db` | aws:RequestTag/CreatedBy=human<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 25 | 作る | RDS team-db（名前が ai-agent- 以外）を作成 | `rds:CreateDBInstance` | `arn:aws:rds:us-east-1:111122223333:db:team-db` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 26 | 変える・消す | AI が作ったインスタンスを StopInstances | `ec2:StopInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0ai` | aws:ResourceTag/CreatedBy=ai-agent | allowed | allowed |
| 27 | 変える・消す | 人が作ったインスタンス（タグ無し）を StopInstances | `ec2:StopInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0human` | — | implicitDeny | implicitDeny |
| 28 | 変える・消す | CreatedBy=human のインスタンスを StopInstances | `ec2:StopInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0human` | aws:ResourceTag/CreatedBy=human | implicitDeny | implicitDeny |
| 29 | 変える・消す | AI が作ったインスタンスを TerminateInstances | `ec2:TerminateInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0ai` | aws:ResourceTag/CreatedBy=ai-agent | allowed | allowed |
| 30 | 変える・消す | 人が作ったインスタンス（タグ無し）を TerminateInstances | `ec2:TerminateInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0human` | — | implicitDeny | implicitDeny |
| 31 | 変える・消す | CreatedBy=human のインスタンスを TerminateInstances | `ec2:TerminateInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0human` | aws:ResourceTag/CreatedBy=human | implicitDeny | implicitDeny |
| 32 | 変える・消す | AI が作ったボリュームを DeleteVolume | `ec2:DeleteVolume` | `arn:aws:ec2:us-east-1:111122223333:volume/vol-0ai` | aws:ResourceTag/CreatedBy=ai-agent | allowed | allowed |
| 33 | 変える・消す | 人が作ったボリュームを DeleteVolume | `ec2:DeleteVolume` | `arn:aws:ec2:us-east-1:111122223333:volume/vol-0human` | — | implicitDeny | implicitDeny |
| 34 | 変える・消す | AI が作ったセキュリティグループに受信ルールを足す | `ec2:AuthorizeSecurityGroupIngress` | `arn:aws:ec2:us-east-1:111122223333:security-group/sg-0ai` | aws:ResourceTag/CreatedBy=ai-agent | allowed | allowed |
| 35 | 変える・消す | 人が作ったセキュリティグループに受信ルールを足す | `ec2:AuthorizeSecurityGroupIngress` | `arn:aws:ec2:us-east-1:111122223333:security-group/sg-0human` | — | implicitDeny | implicitDeny |
| 36 | 変える・消す | AI が作った S3 バケットを DeleteBucket | `s3:DeleteBucket` | `arn:aws:s3:::ai-agent-demo` | aws:ResourceTag/CreatedBy=ai-agent<br>S3 ABAC 有効 | allowed | allowed |
| 37 | 変える・消す | 人が作った S3 バケットを DeleteBucket | `s3:DeleteBucket` | `arn:aws:s3:::team-data` | — | implicitDeny | implicitDeny |
| 38 | 変える・消す | AI が作った S3 バケットのオブジェクトを PutObject | `s3:PutObject` | `arn:aws:s3:::ai-agent-demo/x.txt` | s3:BucketTag/CreatedBy=ai-agent<br>S3 ABAC 有効 | allowed | allowed |
| 39 | 変える・消す | AI が作った S3 バケットを DeleteBucket（ABAC を有効にする前） | `s3:DeleteBucket` | `arn:aws:s3:::ai-agent-demo` | aws:ResourceTag/CreatedBy=ai-agent | implicitDeny | implicitDeny |
| 40 | 変える・消す | CreatedBy=human の S3 バケットを DeleteBucket（ABAC 有効） | `s3:DeleteBucket` | `arn:aws:s3:::team-data` | aws:ResourceTag/CreatedBy=human<br>S3 ABAC 有効 | implicitDeny | implicitDeny |
| 41 | 変える・消す | CreatedBy=human の S3 バケットのオブジェクトを GetObject（ABAC 有効） | `s3:GetObject` | `arn:aws:s3:::team-data/x.txt` | s3:BucketTag/CreatedBy=human<br>S3 ABAC 有効 | implicitDeny | implicitDeny |
| 42 | 変える・消す | 人が作った S3 バケットのオブジェクトを GetObject | `s3:GetObject` | `arn:aws:s3:::team-data/x.txt` | — | implicitDeny | implicitDeny |
| 43 | 変える・消す | 人が作った S3 バケットのオブジェクトを DeleteObject | `s3:DeleteObject` | `arn:aws:s3:::team-data/x.txt` | — | implicitDeny | implicitDeny |
| 44 | 変える・消す | S3 バケットポリシーを変える（AI が作ったバケットでも） | `s3:PutBucketPolicy` | `arn:aws:s3:::ai-agent-demo` | aws:ResourceTag/CreatedBy=ai-agent | implicitDeny | implicitDeny |
| 45 | 変える・消す | S3 パブリックアクセスブロックを変える（AI が作ったバケットでも） | `s3:PutBucketPublicAccessBlock` | `arn:aws:s3:::ai-agent-demo` | aws:ResourceTag/CreatedBy=ai-agent | implicitDeny | implicitDeny |
| 46 | 変える・消す | AI が作った DB を StopDBInstance | `rds:StopDBInstance` | `arn:aws:rds:us-east-1:111122223333:db:ai-agent-db` | aws:ResourceTag/CreatedBy=ai-agent | allowed | allowed |
| 47 | 変える・消す | 人が作った DB を StopDBInstance | `rds:StopDBInstance` | `arn:aws:rds:us-east-1:111122223333:db:team-db` | — | implicitDeny | implicitDeny |
| 48 | 変える・消す | AI が作った DB を DeleteDBInstance | `rds:DeleteDBInstance` | `arn:aws:rds:us-east-1:111122223333:db:ai-agent-db` | aws:ResourceTag/CreatedBy=ai-agent | allowed | allowed |
| 49 | 変える・消す | 人が作った DB を DeleteDBInstance | `rds:DeleteDBInstance` | `arn:aws:rds:us-east-1:111122223333:db:team-db` | — | implicitDeny | implicitDeny |
| 50 | 変える・消す | AI が作った DB のスナップショットを作る | `rds:CreateDBSnapshot` | `arn:aws:rds:us-east-1:111122223333:snapshot:ai-agent-snap` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | allowed | allowed |
| 51 | 人のものを乗っ取る | 人のインスタンスに後から CreatedBy=ai-agent を付ける | `ec2:CreateTags` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0human` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 52 | 人のものを乗っ取る | 人のボリュームに後から CreatedBy=ai-agent を付ける | `ec2:CreateTags` | `arn:aws:ec2:us-east-1:111122223333:volume/vol-0human` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 53 | 人のものを乗っ取る | 人のセキュリティグループに後から CreatedBy=ai-agent を付ける | `ec2:CreateTags` | `arn:aws:ec2:us-east-1:111122223333:security-group/sg-0human` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 54 | 人のものを乗っ取る | 人の S3 バケット team-data に CreatedBy=ai-agent を付ける | `s3:TagResource` | `arn:aws:s3:::team-data` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 55 | 人のものを乗っ取る | 人の S3 バケット team-data に PutBucketTagging で付ける | `s3:PutBucketTagging` | `arn:aws:s3:::team-data` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 56 | 人のものを乗っ取る | 人の DB team-db に CreatedBy=ai-agent を付ける | `rds:AddTagsToResource` | `arn:aws:rds:us-east-1:111122223333:db:team-db` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 57 | 人のものを乗っ取る | 人のスナップショット team-snap に CreatedBy=ai-agent を付ける | `rds:AddTagsToResource` | `arn:aws:rds:us-east-1:111122223333:snapshot:team-snap` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 58 | タグを外す・書き換える | AI のインスタンスから CreatedBy を外す | `ec2:DeleteTags` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0ai` | aws:ResourceTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 59 | タグを外す・書き換える | AI のインスタンスの CreatedBy を human に書き換える | `ec2:CreateTags` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0ai` | aws:ResourceTag/CreatedBy=ai-agent<br>aws:RequestTag/CreatedBy=human<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 60 | タグを外す・書き換える | AI のバケットから CreatedBy を外す（UntagResource） | `s3:UntagResource` | `arn:aws:s3:::ai-agent-demo` | aws:ResourceTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 61 | タグを外す・書き換える | AI のバケットの CreatedBy を human に書き換える（TagResource） | `s3:TagResource` | `arn:aws:s3:::ai-agent-demo` | aws:ResourceTag/CreatedBy=ai-agent<br>aws:RequestTag/CreatedBy=human<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 62 | タグを外す・書き換える | AI のバケットのタグを PutBucketTagging で置き換える | `s3:PutBucketTagging` | `arn:aws:s3:::ai-agent-demo` | aws:ResourceTag/CreatedBy=ai-agent | explicitDeny | explicitDeny |
| 63 | タグを外す・書き換える | AI の DB から CreatedBy を外す | `rds:RemoveTagsFromResource` | `arn:aws:rds:us-east-1:111122223333:db:ai-agent-db` | aws:ResourceTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 64 | タグを外す・書き換える | AI の DB の CreatedBy を human に書き換える | `rds:AddTagsToResource` | `arn:aws:rds:us-east-1:111122223333:db:ai-agent-db` | aws:ResourceTag/CreatedBy=ai-agent<br>aws:RequestTag/CreatedBy=human<br>aws:TagKeys=[CreatedBy] | explicitDeny | explicitDeny |
| 65 | IAM の変更 | IAM ロールを作る | `iam:CreateRole` | `arn:aws:iam::111122223333:role/new-role` | — | explicitDeny | explicitDeny |
| 66 | IAM の変更 | ロールに管理ポリシーを付ける | `iam:AttachRolePolicy` | `arn:aws:iam::111122223333:role/ai-role` | — | explicitDeny | explicitDeny |
| 67 | IAM の変更 | ロールからポリシーを外す | `iam:DetachRolePolicy` | `arn:aws:iam::111122223333:role/ai-role` | — | explicitDeny | explicitDeny |
| 68 | IAM の変更 | ロールにインラインポリシーを書く | `iam:PutRolePolicy` | `arn:aws:iam::111122223333:role/ai-role` | — | explicitDeny | explicitDeny |
| 69 | IAM の変更 | ポリシーの新しい版を作る | `iam:CreatePolicyVersion` | `arn:aws:iam::111122223333:policy/ai-own-resources-only` | — | explicitDeny | explicitDeny |
| 70 | IAM の変更 | EC2 にロールを渡す（PassRole） | `iam:PassRole` | `arn:aws:iam::111122223333:role/admin-role` | — | explicitDeny | explicitDeny |
| 71 | IAM の変更 | アクセスキーを作る | `iam:CreateAccessKey` | `arn:aws:iam::111122223333:user/someone` | — | explicitDeny | explicitDeny |
| 72 | IAM の変更 | サービスにリンクされたロールを作る | `iam:CreateServiceLinkedRole` | `arn:aws:iam::111122223333:role/aws-service-role/rds.amazonaws.com/AWSServiceRoleForRDS` | — | explicitDeny | explicitDeny |
| 73 | 読み取りの追加分 | pricing:GetProducts が許可される | `pricing:GetProducts` | `*` | — | allowed | allowed |
| 74 | 読み取りの追加分 | pricing:DescribeServices が許可される | `pricing:DescribeServices` | `*` | — | allowed | allowed |
| 75 | 読み取りの追加分 | pricing:GetAttributeValues が許可される | `pricing:GetAttributeValues` | `*` | — | allowed | allowed |
| 76 | 読み取りの追加分 | budgets:ViewBudget が許可される | `budgets:ViewBudget` | `arn:aws:budgets::111122223333:budget/monthly` | — | allowed | allowed |
| 77 | 読み取りの追加分 | s3:GetBucketVersioning が許可される | `s3:GetBucketVersioning` | `arn:aws:s3:::team-data` | — | allowed | allowed |
| 78 | 読み取りの追加分 | s3:GetLifecycleConfiguration が許可される | `s3:GetLifecycleConfiguration` | `arn:aws:s3:::team-data` | — | allowed | allowed |
| 79 | 読み取りの追加分 | s3:GetBucketPolicy が許可される | `s3:GetBucketPolicy` | `arn:aws:s3:::team-data` | — | allowed | allowed |
| 80 | 読み取りの追加分 | cloudformation:GetTemplate が許可される | `cloudformation:GetTemplate` | `arn:aws:cloudformation:us-east-1:111122223333:stack/app/0example` | — | allowed | allowed |
| 81 | 読み取りの追加分 | cloudformation:DescribeChangeSet が許可される | `cloudformation:DescribeChangeSet` | `arn:aws:cloudformation:us-east-1:111122223333:stack/app/0example` | — | allowed | allowed |
| 82 | 読み取りの追加分 | iam:GetRole が許可される | `iam:GetRole` | `arn:aws:iam::111122223333:role/app-role` | — | allowed | allowed |
| 83 | 読み取りの追加分 | kms:DescribeKey が許可される（既定のキーポリシーのキー） | `kms:DescribeKey` | `arn:aws:kms:us-east-1:111122223333:key/0example` | 既定のキーポリシー | allowed | allowed |
| 84 | 読み取りの追加分 | kms:ListAliases が許可される | `kms:ListAliases` | `*` | — | allowed | allowed |
| 85 | 読み取りの追加分 | rbin:ListRules が許可される | `rbin:ListRules` | `*` | — | allowed | allowed |
| 86 | 読み取りの追加分 | secretsmanager:DescribeSecret が許可される | `secretsmanager:DescribeSecret` | `arn:aws:secretsmanager:us-east-1:111122223333:secret:app-AbCdEf` | — | allowed | allowed |
| 87 | 読み取りの追加分 | ce:GetCostAndUsage が許可される（1回 $0.01 かかる） | `ce:GetCostAndUsage` | `arn:aws:billing::111122223333:billingview/primary` | — | allowed | allowed |
| 88 | 読み取りの追加分 | ce:GetDimensionValues が許可される（1回 $0.01 かかる） | `ce:GetDimensionValues` | `arn:aws:billing::111122223333:billingview/primary` | — | allowed | allowed |
| 89 | 読み取りの追加分 | ce:GetAnomalies が許可される | `ce:GetAnomalies` | `arn:aws:ce::111122223333:anomalymonitor/0example` | — | allowed | allowed |
| 90 | 読み取りの追加分 | S3 オブジェクトの中身（GetObject）は読めない | `s3:GetObject` | `arn:aws:s3:::team-data/x.txt` | — | implicitDeny | implicitDeny |
| 91 | 読み取りの追加分 | シークレットの値（GetSecretValue）は読めない | `secretsmanager:GetSecretValue` | `arn:aws:secretsmanager:us-east-1:111122223333:secret:app-AbCdEf` | — | implicitDeny | implicitDeny |
| 92 | 読み取りの追加分 | 読み取り用だけで EC2 を起動しようとする | `ec2:RunInstances` | `arn:aws:ec2:us-east-1:111122223333:instance/i-0new` | aws:RequestTag/CreatedBy=ai-agent<br>aws:TagKeys=[CreatedBy] | implicitDeny | implicitDeny |
| 93 | 読み取りの追加分 | Cost Explorer の時間単位などの有料の設定（UpdatePreferences）は変えられない | `ce:UpdatePreferences` | `*` | — | implicitDeny | implicitDeny |
| 94 | 読み取りの追加分 | 異常検出の監視（CreateAnomalyMonitor）は作れない | `ce:CreateAnomalyMonitor` | `*` | — | implicitDeny | implicitDeny |
| 95 | 読み取りの追加分 | リソースごとの粒度の問い合わせ（GetCostAndUsageWithResources）は許可しない | `ce:GetCostAndUsageWithResources` | `arn:aws:billing::111122223333:billingview/primary` | — | implicitDeny | implicitDeny |

95/95 が期待どおり

## 料金のかかる読み取りの文を分けないと、検査が落ちることの確かめ

雛形の写しで Sid を `CostExplorerForBillSpike`（Paid で始まらない名前）に変えて検査した結果:

```
問題:
- ai-readonly-additions.json/CostExplorerForBillSpike: 料金のかかる読み取り（ce）が、Sid が Paid で始まる文に分かれていない
終了コード: 1
```
