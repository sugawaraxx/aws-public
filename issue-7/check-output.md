$ 実行環境の確認（HOME を空の一時フォルダに、AWS_ の環境変数なし、架空の aws を PATH の先頭）
HOME の中身の数: 0
~/.aws の有無: 無い
AWS_ で始まる環境変数の数: 0
aws の場所: <作業場所>/.work/fakebin/aws

$ python3 -m json.tool policies/iam/*.json
policies/iam/ai-own-resources-only.json: JSON として正しい
policies/iam/ai-readonly-additions.json: JSON として正しい

$ python3 tests/check_iam_policies.py --sar-dir <キャッシュ> --markdown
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
- ai-readonly-additions.json: 空白を除いて 1199 文字（上限 6,144）

- Service Reference の版: budgets=v1.5, cloudformation=v1.5, ec2=v1.5, iam=v1.5, kms=v1.5, pricing=v1.5, rbin=v1.5, rds=v1.5, s3=v1.5, secretsmanager=v1.5

問題なし
終了コード: 0

$ parliament（作業場所の venv に入れたもの。Python の API から呼ぶ）
parliament 1.6.4
== policies/iam/ai-readonly-additions.json: findings=0
== policies/iam/ai-own-resources-only.json: findings=16
   RESOURCE_MISMATCH: [{"action": "ec2:RunInstances", "required_format": "arn:*:ec2:*::image/*"}, {"action": "ec2:RunInstances", "required_format": "arn:*:ec2:*:*:network-interface/*"}, {"action": "ec2:RunInstances", "requ {"line": 4, "column": 5, "filepath": null}
   RESOURCE_MISMATCH: [{"action": "ec2:RunInstances", "required_format": "arn:*:ec2:*:*:instance/*"}] {"line": 18, "column": 5, "filepath": null}
   RESOURCE_MISMATCH: [{"action": "ec2:CreateSecurityGroup", "required_format": "arn:*:ec2:*:*:security-group/*"}] {"line": 48, "column": 5, "filepath": null}
   RESOURCE_MISMATCH: [{"action": "ec2:AuthorizeSecurityGroupEgress", "required_format": "arn:*:ec2:*:*:security-group/*"}, {"action": "ec2:AuthorizeSecurityGroupIngress", "required_format": "arn:*:ec2:*:*:security-group/* {"line": 104, "column": 5, "filepath": null}
   UNKNOWN_ACTION: "Unknown action s3:GetBucketAbac" {"string": "s3:GetBucketAbac", "line": 131, "column": 9, "filepath": null}
   UNKNOWN_ACTION: "Unknown action s3:PutBucketAbac" {"string": "s3:PutBucketAbac", "line": 132, "column": 9, "filepath": null}
   UNKNOWN_CONDITION_FOR_ACTION: "Unknown condition s3:BucketTag/CreatedBy for action s3:DeleteObject" {"line": 162, "column": 25, "filepath": null}
   UNKNOWN_CONDITION_FOR_ACTION: "Unknown condition s3:BucketTag/CreatedBy for action s3:DeleteObjectVersion" {"line": 162, "column": 25, "filepath": null}
   UNKNOWN_CONDITION_FOR_ACTION: "Unknown condition s3:BucketTag/CreatedBy for action s3:GetObject" {"line": 162, "column": 25, "filepath": null}
   UNKNOWN_CONDITION_FOR_ACTION: "Unknown condition s3:BucketTag/CreatedBy for action s3:PutObject" {"line": 162, "column": 25, "filepath": null}
   RESOURCE_MISMATCH: [{"action": "rds:CreateDBInstance", "required_format": "arn:*:rds:*:*:db:*"}, {"action": "rds:ModifyDBInstance", "required_format": "arn:*:rds:*:*:db:*"}] {"line": 185, "column": 5, "filepath": null}
   UNKNOWN_ACTION: "Unknown action iam:Accept*" {"string": "iam:Accept*", "line": 265, "column": 9, "filepath": null}
   UNKNOWN_ACTION: "Unknown action iam:Associate*" {"string": "iam:Associate*", "line": 267, "column": 9, "filepath": null}
   UNKNOWN_ACTION: "Unknown action iam:Disassociate*" {"string": "iam:Disassociate*", "line": 275, "column": 9, "filepath": null}
   UNKNOWN_ACTION: "Unknown action iam:Reject*" {"string": "iam:Reject*", "line": 279, "column": 9, "filepath": null}
   UNKNOWN_ACTION: "Unknown action iam:Send*" {"string": "iam:Send*", "line": 283, "column": 9, "filepath": null}

$ 架空の aws が呼ばれた回数
0 回
