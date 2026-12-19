# 権限の雛形の検査と、手元の評価ツールでの判定

## python3 tests/check_iam_policies.py --markdown（抜粋: 足した雛形）

| ファイル | Sid | アクション | 実在 | Resource が当たる資源の種類 | 条件キー |
| iam/ai-boundary-dev.json | AllowUpToIdentityPolicies | `*` | すべて | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:CreateUser` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:CreateAccessKey` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:UpdateAccessKey` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:CreateLoginProfile` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:UpdateLoginProfile` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:CreateServiceSpecificCredential` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:UploadSSHPublicKey` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:AddUserToGroup` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:CreateSAMLProvider` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:UpdateSAMLProvider` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyLongTermCredentialsAndUsers | `iam:CreateVirtualMFADevice` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyRemovingBoundary | `iam:DeleteRolePermissionsBoundary` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyRemovingBoundary | `iam:DeleteUserPermissionsBoundary` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyRoleChangesWithoutThisBoundary | `iam:CreateRole` | ある | *（すべて） | iam:PermissionsBoundary: 効く（操作） |
| iam/ai-boundary-dev.json | DenyRoleChangesWithoutThisBoundary | `iam:PutRolePermissionsBoundary` | ある | *（すべて） | iam:PermissionsBoundary: 効く（操作） |
| iam/ai-boundary-dev.json | DenyRoleChangesWithoutThisBoundary | `iam:AttachRolePolicy` | ある | *（すべて） | iam:PermissionsBoundary: 効く（操作） |
| iam/ai-boundary-dev.json | DenyRoleChangesWithoutThisBoundary | `iam:DetachRolePolicy` | ある | *（すべて） | iam:PermissionsBoundary: 効く（操作） |
| iam/ai-boundary-dev.json | DenyRoleChangesWithoutThisBoundary | `iam:PutRolePolicy` | ある | *（すべて） | iam:PermissionsBoundary: 効く（操作） |
| iam/ai-boundary-dev.json | DenyRoleChangesWithoutThisBoundary | `iam:DeleteRolePolicy` | ある | *（すべて） | iam:PermissionsBoundary: 効く（操作） |
| iam/ai-boundary-dev.json | DenyAdminManagedPolicies | `iam:AttachRolePolicy` | ある | *（すべて） | iam:PolicyARN: 効く（操作） |
| iam/ai-boundary-dev.json | DenyAdminManagedPolicies | `iam:AttachUserPolicy` | ある | *（すべて） | iam:PolicyARN: 効く（操作） |
| iam/ai-boundary-dev.json | DenyAdminManagedPolicies | `iam:AttachGroupPolicy` | ある | *（すべて） | iam:PolicyARN: 効く（操作） |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:UpdateAssumeRolePolicy` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:AttachRolePolicy` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:DetachRolePolicy` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:PutRolePolicy` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:DeleteRolePolicy` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:DeleteRole` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:UpdateRole` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:TagRole` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingAiRolesAndBoundaries | `iam:UntagRole` | ある | role | — |
| iam/ai-boundary-dev.json | DenyChangingBoundaryPolicies | `iam:CreatePolicyVersion` | ある | policy | — |
| iam/ai-boundary-dev.json | DenyChangingBoundaryPolicies | `iam:DeletePolicy` | ある | policy | — |
| iam/ai-boundary-dev.json | DenyChangingBoundaryPolicies | `iam:DeletePolicyVersion` | ある | policy | — |
| iam/ai-boundary-dev.json | DenyChangingBoundaryPolicies | `iam:SetDefaultPolicyVersion` | ある | policy | — |
| iam/ai-boundary-dev.json | DenyChangingBoundaryPolicies | `iam:TagPolicy` | ある | policy | — |
| iam/ai-boundary-dev.json | DenyChangingBoundaryPolicies | `iam:UntagPolicy` | ある | policy | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `cloudtrail:StopLogging` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `cloudtrail:DeleteTrail` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `cloudtrail:UpdateTrail` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `cloudtrail:PutEventSelectors` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `cloudtrail:DeleteEventDataStore` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `cloudtrail:StopEventDataStoreIngestion` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:DeleteDetector` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:UpdateDetector` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:DisassociateFromMasterAccount` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:DisassociateFromAdministratorAccount` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:StopMonitoringMembers` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:DeletePublishingDestination` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:CreateFilter` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:UpdateFilter` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `guardduty:ArchiveFindings` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `config:StopConfigurationRecorder` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `config:DeleteConfigurationRecorder` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `config:DeleteDeliveryChannel` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `config:PutConfigurationRecorder` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `securityhub:DisableSecurityHub` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `securityhub:DisassociateFromAdministratorAccount` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `securityhub:DisassociateFromMasterAccount` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `securityhub:BatchDisableStandards` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `access-analyzer:DeleteAnalyzer` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `access-analyzer:CreateArchiveRule` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `macie2:DisableMacie` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `ec2:DeleteFlowLogs` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `ec2:DisableEbsEncryptionByDefault` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyStoppingAuditAndDetection | `organizations:LeaveOrganization` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyRemovingPublicAccessBlocks | `s3:PutAccountPublicAccessBlock` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyRemovingPublicAccessBlocks | `ec2:DisableImageBlockPublicAccess` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyRemovingPublicAccessBlocks | `ec2:DisableSnapshotBlockPublicAccess` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyAccountAndRegionSettings | `account:EnableRegion` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyAccountAndRegionSettings | `account:DisableRegion` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyAccountAndRegionSettings | `account:PutAlternateContact` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyAccountAndRegionSettings | `account:DeleteAlternateContact` | ある | *（すべて） | — |
| iam/ai-boundary-dev.json | DenyAccountAndRegionSettings | `account:PutContactInformation` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `ec2:GetEbsEncryptionByDefault` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `ec2:GetEbsDefaultKmsKeyId` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `ec2:GetImageBlockPublicAccessState` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `ec2:GetSnapshotBlockPublicAccessState` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `ec2:GetSerialConsoleAccessStatus` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `s3:ListAllMyBuckets` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `s3:ListBucket` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `s3:ListBucketVersions` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `s3:GetAccountPublicAccessBlock` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `s3:GetLifecycleConfiguration` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `s3:GetEncryptionConfiguration` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `s3:GetReplicationConfiguration` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `rds:ListTagsForResource` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `cloudformation:GetTemplate` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `cloudformation:GetTemplateSummary` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `cloudformation:ValidateTemplate` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `cloudtrail:LookupEvents` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `logs:FilterLogEvents` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `logs:StartQuery` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `logs:StopQuery` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `iam:SimulatePrincipalPolicy` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `iam:SimulateCustomPolicy` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `sts:GetCallerIdentity` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `kms:GetKeyPolicy` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `kms:GetKeyRotationStatus` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `lambda:GetAccountSettings` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `lambda:GetAlias` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `lambda:GetPolicy` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `lambda:GetFunctionUrlConfig` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `lambda:GetFunctionConcurrency` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `ecr:GetLifecyclePolicy` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `ecr:GetRepositoryPolicy` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `sns:GetTopicAttributes` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `sns:GetSubscriptionAttributes` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `sqs:GetQueueAttributes` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `apigateway:GET` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `budgets:ViewBudget` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `pricing:GetProducts` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `pricing:DescribeServices` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `pricing:GetAttributeValues` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `tag:GetResources` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `tag:GetTagKeys` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `tag:GetTagValues` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `rbin:ListRules` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `rbin:GetRule` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `account:GetAlternateContact` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `account:GetContactInformation` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `account:ListRegions` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | AllowReadOnly | `account:GetRegionOptStatus` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | PaidCostExplorerQueriesForBillSpike | `ce:GetCostAndUsage` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | PaidCostExplorerQueriesForBillSpike | `ce:GetDimensionValues` | ある | *（すべて） | — |
| iam/ai-boundary-prod.json | PaidCostExplorerQueriesForBillSpike | `ce:GetAnomalies` | ある | *（すべて） | — |
| iam/trust/ai-agent-role-trust.json | PeopleInThisAccountAssumeWithAiSessionName | `sts:AssumeRole` | ある | *（すべて） | sts:RoleSessionName: 効く（操作） |
| iam/trust/ai-agent-role-trust.json | PeopleInThisAccountAssumeWithAiSessionName | `sts:AssumeRole` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| iam/trust/ai-agent-role-trust.json | SourceIdentityMustNameTheAiAgent | `sts:SetSourceIdentity` | ある | *（すべて） | sts:SourceIdentity: 効く（操作） |
| iam/trust/ai-agent-role-trust.json | SourceIdentityMustNameTheAiAgent | `sts:SetSourceIdentity` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:CreateUser` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:CreateAccessKey` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:UpdateAccessKey` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:CreateLoginProfile` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:UpdateLoginProfile` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:CreateServiceSpecificCredential` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:UploadSSHPublicKey` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:CreateSAMLProvider` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentLongTermCredentialsAndUsers | `iam:UpdateSAMLProvider` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentRemovingBoundaries | `iam:DeleteRolePermissionsBoundary` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentRemovingBoundaries | `iam:DeleteUserPermissionsBoundary` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `cloudtrail:StopLogging` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `cloudtrail:DeleteTrail` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `cloudtrail:UpdateTrail` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `cloudtrail:PutEventSelectors` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `guardduty:DeleteDetector` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `guardduty:UpdateDetector` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `guardduty:DisassociateFromAdministratorAccount` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `guardduty:CreateFilter` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `guardduty:UpdateFilter` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `config:StopConfigurationRecorder` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `config:DeleteConfigurationRecorder` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `config:DeleteDeliveryChannel` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `securityhub:DisableSecurityHub` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `securityhub:DisassociateFromAdministratorAccount` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `securityhub:BatchDisableStandards` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `access-analyzer:DeleteAnalyzer` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `macie2:DisableMacie` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `ec2:DeleteFlowLogs` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `ec2:DisableEbsEncryptionByDefault` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `s3:PutAccountPublicAccessBlock` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `ec2:DisableImageBlockPublicAccess` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `ec2:DisableSnapshotBlockPublicAccess` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `organizations:LeaveOrganization` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `account:EnableRegion` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
| scp/ai-agent-guardrails.json | DenyAiAgentStoppingAuditAndDetection | `account:DisableRegion` | ある | *（すべて） | aws:PrincipalArn: 効く（全体） |
- iam/ai-boundary-dev.json: 空白を除いて 3837 文字（上限 6,144）
- iam/ai-boundary-prod.json: 空白を除いて 2953 文字（上限 6,144）
- iam/ai-boundary-prod.json: 料金のかかる読み取りは PaidCostExplorerQueriesForBillSpike の文だけ（外すときはこの文ごと消す）
- iam/ai-own-resources-only.json: 空白を除いて 4797 文字（上限 6,144）
- iam/ai-own-resources-only.json: IAM の書き込み・権限管理・タグ付けの操作 137 件をすべて拒否。読み取り扱いで拒否に入るもの: なし
- iam/ai-readonly-additions.json: 空白を除いて 1351 文字（上限 6,144）
- iam/ai-readonly-additions.json: 料金のかかる読み取りは PaidCostExplorerQueriesForBillSpike の文だけ（外すときはこの文ごと消す）
- iam/trust/ai-agent-role-trust.json: 空白を除いて 654 文字（上限 2,048）
- scp/ai-agent-guardrails.json: 空白を除いて 2073 文字（上限 5,120）
- scp/ai-agent-prod-readonly.json: 空白を除いて 2972 文字（上限 5,120）
- Service Reference の版: access-analyzer=v1.5, account=v1.5, acm=v1.5, apigateway=v1.5, autoscaling=v1.5, backup=v1.5, budgets=v1.5, ce=v1.5, cloudformation=v1.5, cloudfront=v1.5, cloudtrail=v1.5, cloudwatch=v1.5, config=v1.5, cur=v1.5, dynamodb=v1.5, ec2=v1.5, ecr=v1.5, ecs=v1.5, eks=v1.5, elasticache=v1.5, elasticfilesystem=v1.5, elasticloadbalancing=v1.5, events=v1.5, firehose=v1.5, globalaccelerator=v1.5, guardduty=v1.5, health=v1.5, iam=v1.5, kinesis=v1.5, kms=v1.5, lambda=v1.5, logs=v1.5, macie2=v1.5, organizations=v1.5, pricing=v1.5, rbin=v1.5, rds=v1.5, route53=v1.5, route53domains=v1.5, s3=v1.5, secretsmanager=v1.5, securityhub=v1.5, servicequotas=v1.5, shield=v1.5, sns=v1.5, sqs=v1.5, ssm=v1.5, sso=v1.5, states=v1.5, sts=v1.5, support=v1.5, tag=v1.5, trustedadvisor=v1.5, waf=v1.5, wafv2=v1.5
問題なし

## node simulate.mjs --markdown（足した 50 の場面）

| # | 分類 | 場面 | 操作 | 対象 | 条件 | 期待 | 結果 |
| 96 | 検証の上限 | 決めたリージョンで EC2 を起動 | `ec2:RunInstances` | `arn:aws:ec2:ap-northeast-1:111122223333:instance/i-0example` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 97 | 検証の上限 | 決めたリージョンの外で EC2 を起動 | `ec2:RunInstances` | `arn:aws:ec2:eu-west-1:111122223333:instance/i-0example` | aws:RequestedRegion=eu-west-1 | explicitDeny | explicitDeny |
| 98 | 検証の上限 | 検証で EC2 を終了（hook と Skill が確かめる） | `ec2:TerminateInstances` | `arn:aws:ec2:ap-northeast-1:111122223333:instance/i-0example` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 99 | 検証の上限 | S3 にオブジェクトを置く | `s3:PutObject` | `arn:aws:s3:::example-dev-bucket/a.txt` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 100 | 検証の上限 | IAM の一覧（グローバルなのでリージョンの外でも通す） | `iam:ListRoles` | `*` | aws:RequestedRegion=eu-west-1 | allowed | allowed |
| 101 | 検証の上限 | アクセスキーを作る | `iam:CreateAccessKey` | `arn:aws:iam::111122223333:user/example` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 102 | 検証の上限 | IAM の利用者を作る | `iam:CreateUser` | `arn:aws:iam::111122223333:user/example` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 103 | 検証の上限 | この上限を付けてロールを作る | `iam:CreateRole` | `arn:aws:iam::111122223333:role/example-app` | aws:RequestedRegion=ap-northeast-1<br>iam:PermissionsBoundary=arn:aws:iam::111122223333:policy/ai-agent-boundary-dev | allowed | allowed |
| 104 | 検証の上限 | 上限を付けずにロールを作る | `iam:CreateRole` | `arn:aws:iam::111122223333:role/example-app` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 105 | 検証の上限 | 別の上限を付けてロールを作る | `iam:CreateRole` | `arn:aws:iam::111122223333:role/example-app` | aws:RequestedRegion=ap-northeast-1<br>iam:PermissionsBoundary=arn:aws:iam::111122223333:policy/other-boundary | explicitDeny | explicitDeny |
| 106 | 検証の上限 | 上限の付いたロールに読み取りの権限を付ける | `iam:AttachRolePolicy` | `arn:aws:iam::111122223333:role/example-app` | aws:RequestedRegion=ap-northeast-1<br>iam:PermissionsBoundary=arn:aws:iam::111122223333:policy/ai-agent-boundary-dev<br>iam:PolicyARN=arn:aws:iam::aws:policy/ReadOnlyAccess | allowed | allowed |
| 107 | 検証の上限 | 上限の付いたロールに AdministratorAccess を付ける | `iam:AttachRolePolicy` | `arn:aws:iam::111122223333:role/example-app` | aws:RequestedRegion=ap-northeast-1<br>iam:PermissionsBoundary=arn:aws:iam::111122223333:policy/ai-agent-boundary-dev<br>iam:PolicyARN=arn:aws:iam::aws:policy/AdministratorAccess | explicitDeny | explicitDeny |
| 108 | 検証の上限 | AI 自身のロールの信頼ポリシーを書き換える | `iam:UpdateAssumeRolePolicy` | `arn:aws:iam::111122223333:role/ai-agent-dev` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 109 | 検証の上限 | 権限の上限を外す | `iam:DeleteRolePermissionsBoundary` | `arn:aws:iam::111122223333:role/example-app` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 110 | 検証の上限 | この上限のポリシーを書き換える | `iam:CreatePolicyVersion` | `arn:aws:iam::111122223333:policy/ai-agent-boundary-dev` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 111 | 検証の上限 | CloudTrail を止める | `cloudtrail:StopLogging` | `arn:aws:cloudtrail:ap-northeast-1:111122223333:trail/example` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 112 | 検証の上限 | GuardDuty を消す | `guardduty:DeleteDetector` | `arn:aws:guardduty:ap-northeast-1:111122223333:detector/12abc34d567e8fa901bc2d34e56789f0` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 113 | 検証の上限 | Config の記録を止める | `config:StopConfigurationRecorder` | `*` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 114 | 検証の上限 | Security Hub を止める | `securityhub:DisableSecurityHub` | `arn:aws:securityhub:ap-northeast-1:111122223333:hub/default` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 115 | 検証の上限 | フローログを消す | `ec2:DeleteFlowLogs` | `arn:aws:ec2:ap-northeast-1:111122223333:vpc-flow-log/fl-0example` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 116 | 検証の上限 | アカウント全体のパブリックアクセスのブロックを変える | `s3:PutAccountPublicAccessBlock` | `*` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 117 | 検証の上限 | 組織から抜ける | `organizations:LeaveOrganization` | `*` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 118 | 検証の上限 | リージョンを有効にする | `account:EnableRegion` | `*` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 119 | 本番の上限（読み取りだけ） | EC2 の一覧 | `ec2:DescribeInstances` | `*` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 120 | 本番の上限（読み取りだけ） | CloudTrail のイベント履歴 | `cloudtrail:LookupEvents` | `*` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 121 | 本番の上限（読み取りだけ） | バケットポリシーを読む | `s3:GetBucketPolicy` | `arn:aws:s3:::example-prod-bucket` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 122 | 本番の上限（読み取りだけ） | Cost Explorer（料金のかかる読み取り） | `ce:GetCostAndUsage` | `arn:aws:billing::111122223333:billingview/primary` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 123 | 本番の上限（読み取りだけ） | EC2 を起動 | `ec2:RunInstances` | `arn:aws:ec2:ap-northeast-1:111122223333:instance/i-0example` | aws:RequestedRegion=ap-northeast-1 | implicitDeny | implicitDeny |
| 124 | 本番の上限（読み取りだけ） | EC2 を終了 | `ec2:TerminateInstances` | `arn:aws:ec2:ap-northeast-1:111122223333:instance/i-0example` | aws:RequestedRegion=ap-northeast-1 | implicitDeny | implicitDeny |
| 125 | 本番の上限（読み取りだけ） | S3 にオブジェクトを置く | `s3:PutObject` | `arn:aws:s3:::example-prod-bucket/a.txt` | aws:RequestedRegion=ap-northeast-1 | implicitDeny | implicitDeny |
| 126 | 本番の上限（読み取りだけ） | S3 のオブジェクトの中身を読む | `s3:GetObject` | `arn:aws:s3:::example-prod-bucket/a.txt` | aws:RequestedRegion=ap-northeast-1 | implicitDeny | implicitDeny |
| 127 | 本番の上限（読み取りだけ） | シークレットの値を読む | `secretsmanager:GetSecretValue` | `arn:aws:secretsmanager:ap-northeast-1:111122223333:secret:example-AbCdEf` | aws:RequestedRegion=ap-northeast-1 | implicitDeny | implicitDeny |
| 128 | 本番の上限（読み取りだけ） | KMS で復号する | `kms:Decrypt` | `arn:aws:kms:ap-northeast-1:111122223333:key/1234abcd-12ab-34cd-56ef-1234567890ab` | aws:RequestedRegion=ap-northeast-1 | implicitDeny | implicitDeny |
| 129 | 本番の上限（読み取りだけ） | ロールを作る | `iam:CreateRole` | `arn:aws:iam::111122223333:role/example-app` | aws:RequestedRegion=ap-northeast-1 | implicitDeny | implicitDeny |
| 130 | SCP（AI のロールだけ） | AI がアクセスキーを作る | `iam:CreateAccessKey` | `arn:aws:iam::111122223333:user/example` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 131 | SCP（AI のロールだけ） | 人がアクセスキーを作る（SCP の対象外） | `iam:CreateAccessKey` | `arn:aws:iam::111122223333:user/example` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 132 | SCP（AI のロールだけ） | AI が CloudTrail を止める | `cloudtrail:StopLogging` | `arn:aws:cloudtrail:ap-northeast-1:111122223333:trail/example` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 133 | SCP（AI のロールだけ） | AI が決めたリージョンの外で起動 | `ec2:RunInstances` | `arn:aws:ec2:eu-west-1:111122223333:instance/i-0example` | aws:RequestedRegion=eu-west-1 | explicitDeny | explicitDeny |
| 134 | SCP（AI のロールだけ） | 人が決めたリージョンの外で起動（SCP の対象外） | `ec2:RunInstances` | `arn:aws:ec2:eu-west-1:111122223333:instance/i-0example` | aws:RequestedRegion=eu-west-1 | allowed | allowed |
| 135 | SCP（AI のロールだけ） | AI が決めたリージョンで起動 | `ec2:RunInstances` | `arn:aws:ec2:ap-northeast-1:111122223333:instance/i-0example` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 136 | SCP（本番の AI は読み取りだけ） | AI が EC2 の一覧を読む | `ec2:DescribeInstances` | `*` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 137 | SCP（本番の AI は読み取りだけ） | AI が EC2 を終了 | `ec2:TerminateInstances` | `arn:aws:ec2:ap-northeast-1:111122223333:instance/i-0example` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 138 | SCP（本番の AI は読み取りだけ） | AI が S3 に置く | `s3:PutObject` | `arn:aws:s3:::example-prod-bucket/a.txt` | aws:RequestedRegion=ap-northeast-1 | explicitDeny | explicitDeny |
| 139 | SCP（本番の AI は読み取りだけ） | 人が EC2 を終了（SCP の対象外） | `ec2:TerminateInstances` | `arn:aws:ec2:ap-northeast-1:111122223333:instance/i-0example` | aws:RequestedRegion=ap-northeast-1 | allowed | allowed |
| 140 | AI のロールの信頼ポリシー | 人（IAM Identity Center）がセッション名 ai-agent-claude で借りる | `sts:AssumeRole` | `arn:aws:iam::111122223333:role/ai-agent-dev` | sts:RoleSessionName=ai-agent-claude | allowed | allowed |
| 141 | AI のロールの信頼ポリシー | 人がセッション名を付けずに借りる（ai-agent- で始まらない） | `sts:AssumeRole` | `arn:aws:iam::111122223333:role/ai-agent-dev` | sts:RoleSessionName=botocore-session-1700000000 | implicitDeny | implicitDeny |
| 142 | AI のロールの信頼ポリシー | IAM の利用者が借りる | `sts:AssumeRole` | `arn:aws:iam::111122223333:role/ai-agent-dev` | sts:RoleSessionName=ai-agent-claude | implicitDeny | implicitDeny |
| 143 | AI のロールの信頼ポリシー | ほかのアカウントの人が借りる | `sts:AssumeRole` | `arn:aws:iam::111122223333:role/ai-agent-dev` | sts:RoleSessionName=ai-agent-claude | implicitDeny | implicitDeny |
| 144 | AI のロールの信頼ポリシー | 借りるときに SourceIdentity を ai-agent-claude にする | `sts:SetSourceIdentity` | `arn:aws:iam::111122223333:role/ai-agent-dev` | sts:SourceIdentity=ai-agent-claude | allowed | allowed |
| 145 | AI のロールの信頼ポリシー | 借りるときに SourceIdentity を人の名前にする | `sts:SetSourceIdentity` | `arn:aws:iam::111122223333:role/ai-agent-dev` | sts:SourceIdentity=example-person | implicitDeny | implicitDeny |
145/145 が期待どおり
