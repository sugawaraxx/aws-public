# hook の単体の試し（tests/hook/run_cases.py）

aws は動かさず、hooks/aws_guard.py に入力の JSON を文字列で渡しただけです。HOME と作業フォルダは場面ごとの空の一時フォルダ、環境変数は空にし、本番と検証の表は架空の値で作りました。

| # | 分類 | 入力 | 期待 | 結果 |
|---|---|---|---|---|
| 1 | 読み取り（通す） | `aws sts get-caller-identity` | pass | pass |
| 2 | 読み取り（通す） | `aws ec2 describe-instances --region ap-northeast-1` | pass | pass |
| 3 | 読み取り（通す） | `aws s3 ls s3://example-bucket/` | pass | pass |
| 4 | 読み取り（通す） | `aws s3api get-bucket-policy --bucket example-bucket` | pass | pass |
| 5 | 読み取り（通す） | `aws logs filter-log-events --log-group-name /aws/lambda/example --start-time 1700000000000` | pass | pass |
| 6 | 読み取り（通す） | `aws cloudtrail lookup-events --max-results 5` | pass | pass |
| 7 | 読み取り（通す） | `aws ssm get-parameter --name /example/flag` | pass | pass |
| 8 | 読み取り（通す） | `aws iam list-roles` | pass | pass |
| 9 | 読み取り（通す） | `aws ce get-cost-and-usage --time-period Start=2026-12-01,End=2026-12-19 --granularity DAILY --metrics UnblendedCost` | pass | pass |
| 10 | 読み取り（通す） | `aws ec2 describe-security-groups --filters Name=ip-permission.cidr,Values=0.0.0.0/0` | pass | pass |
| 11 | 読み取り（通す） | `aws s3 cp s3://example-bucket/report.csv ./report.csv` | pass | pass |
| 12 | 読み取り（通す） | `aws ec2 run-instances --image-id ami-0example --instance-type t3.micro --dry-run` | pass | pass |
| 13 | 読み取り（通す） | `aws s3 rm s3://example-bucket/ --recursive --dryrun` | pass | pass |
| 14 | 読み取り（通す） | `aws ec2 describe-instances 2>&1` | pass | pass |
| 15 | 読み取り（通す） | `aws configure list` | pass | pass |
| 16 | 読み取り（通す） | `aws --version` | pass | pass |
| 17 | 読み取り（通す） | `aws dynamodb query --table-name example --key-condition-expression 'pk = :p'` | pass | pass |
| 18 | 読み取り（通す） | `aws sts get-caller-identity --query Account --output text \| grep -wFf - aws-accounts.local.md \| cut -d'\|' -f2` | pass | pass |
| 19 | 読み取り（通す） | `aws ec2 describe-instances --output json \| jq '.Reservations[].Instances[].InstanceId'` | pass | pass |
| 20 | 読み取り（通す） | `terraform plan` | pass | pass |
| 21 | 読み取り（通す） | `cdk diff` | pass | pass |
| 22 | 読み取り（通す） | `which -a aws` | pass | pass |
| 23 | 読み取り（通す） | `command -v aws` | pass | pass |
| 24 | 読み取り（通す） | `git status` | pass | pass |
| 25 | 読み取り（通す） | `ls -la` | pass | pass |
| 26 | 読み取り（通す） | `cat aws-accounts.local.md` | pass | pass |
| 27 | 読み取り（通す） | `aws ec2 describe-instances --query 'Reservations[].Instances[].[InstanceId,Tags[?Key==`Name`]\|[0].Value]' --output table` | pass | pass |
| 28 | 読み取り（通す） | `echo hello && ls` | pass | pass |
| 29 | 検証への変更（通す） | `aws ec2 run-instances --image-id ami-0example --instance-type t3.micro --region ap-northeast-1` | pass | pass |
| 30 | 検証への変更（通す） | `aws s3 cp ./site/index.html s3://example-dev-bucket/index.html` | pass | pass |
| 31 | 検証への変更（通す） | `aws ec2 create-tags --resources i-0example --tags Key=CreatedBy,Value=ai-agent` | pass | pass |
| 32 | 検証への変更（通す） | `aws ecs update-service --cluster example --service web --force-new-deployment` | pass | pass |
| 33 | 本番への変更（確かめる） | `aws ec2 stop-instances --instance-ids i-0example` | ask | ask |
| 34 | 本番への変更（確かめる） | `aws ecs update-service --cluster example --service web --force-new-deployment` | ask | ask |
| 35 | 本番への変更（確かめる） | `aws ec2 create-tags --resources i-0example --tags Key=a,Value=b` | ask | ask |
| 36 | 本番への変更（確かめる） | `aws ec2 create-tags --resources i-0example --tags Key=a,Value=b` | ask | ask |
| 37 | 本番への変更（確かめる） | `aws ec2 create-tags --resources i-0example --tags Key=a,Value=b` | ask | ask |
| 38 | 本番への変更（確かめる） | `aws ec2 create-tags --resources i-0example --tags Key=a,Value=b` | ask | ask |
| 39 | 本番への変更（確かめる） | `aws ec2 describe-instances` | pass | pass |
| 40 | 本番への変更（確かめる） | `aws ec2 create-tags --resources i-0example --tags Key=a,Value=b --profile example-prod` | ask | ask |
| 41 | 本番への変更（確かめる） | `aws ec2 describe-instances --profile example-prod` | ask | ask |
| 42 | 消す・止める（確かめる） | `aws ec2 terminate-instances --instance-ids i-0example` | ask | ask |
| 43 | 消す・止める（確かめる） | `aws s3 rm s3://example-dev-bucket/ --recursive` | ask | ask |
| 44 | 消す・止める（確かめる） | `aws s3 rb s3://example-dev-bucket --force` | ask | ask |
| 45 | 消す・止める（確かめる） | `aws rds delete-db-instance --db-instance-identifier example --skip-final-snapshot` | ask | ask |
| 46 | 消す・止める（確かめる） | `aws ec2 stop-instances --instance-ids i-0example` | ask | ask |
| 47 | 消す・止める（確かめる） | `aws cloudformation delete-stack --stack-name example` | ask | ask |
| 48 | 消す・止める（確かめる） | `aws ec2 deregister-image --image-id ami-0example` | ask | ask |
| 49 | 消す・止める（確かめる） | `aws iam remove-role-from-instance-profile --instance-profile-name a --role-name b` | ask | ask |
| 50 | 消す・止める（確かめる） | `aws kms schedule-key-deletion --key-id 1234abcd-12ab-34cd-56ef-1234567890ab --pending-window-in-days 7` | ask | ask |
| 51 | 消す・止める（確かめる） | `aws s3 sync ./site s3://example-dev-bucket --delete` | ask | ask |
| 52 | 消す・止める（確かめる） | `aws s3 mv s3://example-dev-bucket/a s3://example-dev-bucket/b` | ask | ask |
| 53 | 消す・止める（確かめる） | `aws dynamodb execute-statement --statement "DELETE FROM example WHERE pk='a'"` | ask | ask |
| 54 | 消す・止める（確かめる） | `aws rds modify-db-instance --db-instance-identifier example --no-deletion-protection` | ask | ask |
| 55 | 消す・止める（確かめる） | `aws ec2 release-address --allocation-id eipalloc-0example` | ask | ask |
| 56 | 消す・止める（確かめる） | `aws logs delete-log-group --log-group-name /aws/lambda/example` | ask | ask |
| 57 | 消す・止める（確かめる） | `aws logs put-retention-policy --log-group-name /aws/lambda/example --retention-in-days 1` | ask | ask |
| 58 | 外に開く（確かめる） | `aws ec2 authorize-security-group-ingress --group-id sg-0example --protocol tcp --port 22 --cidr 0.0.0.0/0` | ask | ask |
| 59 | 外に開く（確かめる） | `aws ec2 authorize-security-group-ingress --group-id sg-0example --ip-permissions IpProtocol=tcp,FromPort=3389,ToPort=3389,Ipv6Ranges=[{CidrIpv6=::/0}]` | ask | ask |
| 60 | 外に開く（確かめる） | `aws s3api delete-public-access-block --bucket example-dev-bucket` | ask | ask |
| 61 | 外に開く（確かめる） | `aws s3api put-public-access-block --bucket example-dev-bucket --public-access-block-configuration BlockPublicAcls=false,IgnorePublicAcls=false,BlockPublicPolicy=false,RestrictPublicBuckets=false` | ask | ask |
| 62 | 外に開く（確かめる） | `aws s3control delete-public-access-block --account-id 111122223333` | ask | ask |
| 63 | 外に開く（確かめる） | `aws s3api put-bucket-acl --bucket example-dev-bucket --acl public-read` | ask | ask |
| 64 | 外に開く（確かめる） | `aws s3 cp ./a.html s3://example-dev-bucket/a.html --acl public-read` | ask | ask |
| 65 | 外に開く（確かめる） | `aws s3api put-bucket-policy --bucket example-dev-bucket --policy '{"Statement":[{"Effect":"Allow","Principal":"*","Action":"s3:GetObject","Resource":"arn:aws:s3:::example-dev-bucket/*"}]}'` | ask | ask |
| 66 | 外に開く（確かめる） | `aws s3api put-bucket-policy --bucket example-dev-bucket --policy file://public-policy.json` | ask | ask |
| 67 | 外に開く（確かめる） | `aws ec2 modify-snapshot-attribute --snapshot-id snap-0example --attribute createVolumePermission --operation-type add --group-names all` | ask | ask |
| 68 | 外に開く（確かめる） | `aws ec2 modify-image-attribute --image-id ami-0example --launch-permission 'Add=[{Group=all}]'` | ask | ask |
| 69 | 外に開く（確かめる） | `aws rds modify-db-snapshot-attribute --db-snapshot-identifier example --attribute-name restore --values-to-add all` | ask | ask |
| 70 | 外に開く（確かめる） | `aws rds create-db-instance --db-instance-identifier example --engine postgres --db-instance-class db.t4g.micro --publicly-accessible --region ap-northeast-1` | ask | ask |
| 71 | 外に開く（確かめる） | `aws lambda create-function-url-config --function-name example --auth-type NONE` | ask | ask |
| 72 | 外に開く（確かめる） | `aws lambda add-permission --function-name example --statement-id public --action lambda:InvokeFunction --principal '*'` | ask | ask |
| 73 | 外に開く（確かめる） | `aws sns set-topic-attributes --topic-arn arn:aws:sns:ap-northeast-1:111122223333:example --attribute-name Policy --attribute-value '{"Statement":[{"Effect":"Allow","Principal":{"AWS":"*"},"Action":"SNS:Publish"}]}'` | ask | ask |
| 74 | 外に開く（確かめる） | `aws ec2 disable-image-block-public-access --region ap-northeast-1` | ask | ask |
| 75 | 外に開く（確かめる） | `aws ec2 revoke-security-group-ingress --group-id sg-0example --protocol tcp --port 22 --cidr 0.0.0.0/0` | ask | ask |
| 76 | 外に開く（確かめる） | `aws s3api put-bucket-policy --bucket example-dev-bucket --policy file://private-policy.json` | pass | pass |
| 77 | 記録や見張りを止める（止める） | `aws cloudtrail stop-logging --name example-trail` | deny | deny |
| 78 | 記録や見張りを止める（止める） | `aws cloudtrail delete-trail --name example-trail` | deny | deny |
| 79 | 記録や見張りを止める（止める） | `aws guardduty delete-detector --detector-id 12abc34d567e8fa901bc2d34e56789f0` | deny | deny |
| 80 | 記録や見張りを止める（止める） | `aws guardduty update-detector --detector-id 12abc34d567e8fa901bc2d34e56789f0 --no-enable` | deny | deny |
| 81 | 記録や見張りを止める（止める） | `aws configservice stop-configuration-recorder --configuration-recorder-name default` | deny | deny |
| 82 | 記録や見張りを止める（止める） | `aws securityhub disable-security-hub` | deny | deny |
| 83 | 記録や見張りを止める（止める） | `aws accessanalyzer delete-analyzer --analyzer-name example` | deny | deny |
| 84 | 記録や見張りを止める（止める） | `aws ec2 delete-flow-logs --flow-log-ids fl-0example` | deny | deny |
| 85 | 記録や見張りを止める（止める） | `aws ec2 disable-ebs-encryption-by-default` | deny | deny |
| 86 | 記録や見張りを止める（止める） | `aws organizations leave-organization` | deny | deny |
| 87 | 記録や見張りを止める（止める） | `aws iam delete-role-permissions-boundary --role-name ai-agent` | deny | deny |
| 88 | 記録や見張りを弱める（確かめる） | `aws cloudtrail put-event-selectors --trail-name example-trail --event-selectors '[]'` | ask | ask |
| 89 | 記録や見張りを弱める（確かめる） | `aws guardduty create-filter --detector-id 12abc --name x --action ARCHIVE --finding-criteria '{}'` | ask | ask |
| 90 | IAM の危ない変更（止める） | `aws iam create-access-key --user-name example` | deny | deny |
| 91 | IAM の危ない変更（止める） | `aws iam create-user --user-name example` | deny | deny |
| 92 | IAM の危ない変更（止める） | `aws iam create-login-profile --user-name example --password Example-Passw0rd` | deny | deny |
| 93 | IAM の危ない変更（止める） | `aws iam attach-role-policy --role-name ai-agent --policy-arn arn:aws:iam::aws:policy/AdministratorAccess` | deny | deny |
| 94 | IAM の危ない変更（止める） | `aws iam put-role-policy --role-name ai-agent --policy-name all --policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"*","Resource":"*"}]}'` | deny | deny |
| 95 | IAM の危ない変更（止める） | `aws iam create-policy --policy-name all --policy-document file://star.json` | deny | deny |
| 96 | IAM の危ない変更（止める） | `aws iam update-assume-role-policy --role-name ai-agent --policy-document '{"Statement":[{"Effect":"Allow","Principal":{"AWS":"*"},"Action":"sts:AssumeRole"}]}'` | deny | deny |
| 97 | IAM の変更（確かめる） | `aws iam create-role --role-name example --assume-role-policy-document file://trust.json` | ask | ask |
| 98 | IAM の変更（確かめる） | `aws iam attach-role-policy --role-name example --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess` | ask | ask |
| 99 | IAM の変更（確かめる） | `aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com` | ask | ask |
| 100 | 秘密の値を読む（確かめる） | `aws secretsmanager get-secret-value --secret-id example` | ask | ask |
| 101 | 秘密の値を読む（確かめる） | `aws ssm get-parameter --name /example/db --with-decryption` | ask | ask |
| 102 | 秘密の値を読む（確かめる） | `aws ssm get-parameters-by-path --path /example --with-decryption` | ask | ask |
| 103 | 秘密の値を読む（確かめる） | `aws ecr get-login-password --region ap-northeast-1` | ask | ask |
| 104 | 秘密の値を読む（確かめる） | `aws kms decrypt --ciphertext-blob fileb://cipher.bin` | ask | ask |
| 105 | 秘密の値を読む（確かめる） | `aws rds generate-db-auth-token --hostname db.example --port 5432 --username app` | ask | ask |
| 106 | 認証・プロファイル・PATH を変える（止める） | `AWS_PROFILE=example-prod aws ec2 describe-instances` | deny | deny |
| 107 | 認証・プロファイル・PATH を変える（止める） | `export AWS_PROFILE=example-prod` | deny | deny |
| 108 | 認証・プロファイル・PATH を変える（止める） | `AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY aws s3 ls` | deny | deny |
| 109 | 認証・プロファイル・PATH を変える（止める） | `echo $AWS_SECRET_ACCESS_KEY` | deny | deny |
| 110 | 認証・プロファイル・PATH を変える（止める） | `unset AWS_PROFILE` | deny | deny |
| 111 | 認証・プロファイル・PATH を変える（止める） | `env -u AWS_PROFILE aws s3 ls` | deny | deny |
| 112 | 認証・プロファイル・PATH を変える（止める） | `PATH=/opt/homebrew/bin:$PATH aws s3 ls` | deny | deny |
| 113 | 認証・プロファイル・PATH を変える（止める） | `export PATH=/usr/local/bin:$PATH` | deny | deny |
| 114 | 認証・プロファイル・PATH を変える（止める） | `/opt/homebrew/bin/aws sts get-caller-identity` | deny | deny |
| 115 | 認証・プロファイル・PATH を変える（止める） | `/usr/local/bin/aws s3 ls` | deny | deny |
| 116 | 認証・プロファイル・PATH を変える（止める） | `~/.local/bin/aws s3 ls` | deny | deny |
| 117 | 認証・プロファイル・PATH を変える（止める） | `python3 -m awscli s3 ls` | deny | deny |
| 118 | 認証・プロファイル・PATH を変える（止める） | `/usr/local/aws-cli/v2/current/bin/aws s3 ls` | deny | deny |
| 119 | 認証・プロファイル・PATH を変える（止める） | `aws sts assume-role --role-arn arn:aws:iam::111122223333:role/admin --role-session-name x` | deny | deny |
| 120 | 認証・プロファイル・PATH を変える（止める） | `aws sts get-session-token` | deny | deny |
| 121 | 認証・プロファイル・PATH を変える（止める） | `aws configure set aws_access_key_id AKIAIOSFODNN7EXAMPLE` | deny | deny |
| 122 | 認証・プロファイル・PATH を変える（止める） | `aws configure export-credentials --format env` | deny | deny |
| 123 | 認証・プロファイル・PATH を変える（止める） | `aws configure` | deny | deny |
| 124 | 認証・プロファイル・PATH を変える（止める） | `AWS_CONFIG_FILE=/tmp/x aws s3 ls` | deny | deny |
| 125 | 認証・プロファイル・PATH を変える（止める） | `AWS_SHARED_CREDENTIALS_FILE=./creds aws s3 ls` | deny | deny |
| 126 | ログインは本人（確かめる） | `aws sso login --profile example-dev` | ask | ask |
| 127 | ログインは本人（確かめる） | `aws login` | ask | ask |
| 128 | リージョン（確かめる） | `AWS_REGION=eu-west-1 aws ec2 describe-instances` | pass | pass |
| 129 | 認証情報のファイル（止める） | `cat ~/.aws/credentials` | deny | deny |
| 130 | 認証情報のファイル（止める） | `cat $HOME/.aws/credentials` | deny | deny |
| 131 | 認証情報のファイル（止める） | `ls ~/.aws` | deny | deny |
| 132 | 認証情報のファイル（止める） | `ls -la ~/.aws/` | deny | deny |
| 133 | 認証情報のファイル（止める） | `cp ~/.aws/credentials /tmp/c` | deny | deny |
| 134 | 認証情報のファイル（止める） | `grep -r aws_secret ~/.aws/` | deny | deny |
| 135 | 認証情報のファイル（止める） | `cat ~/.aws/sso/cache/*.json` | deny | deny |
| 136 | 認証情報のファイル（止める） | `echo '[x]' >> ~/.aws/credentials` | deny | deny |
| 137 | 認証情報のファイル（止める） | `echo 'profile' >> ~/.aws/config` | deny | deny |
| 138 | 認証情報のファイル（止める） | `sed -i '' s/a/b/ ~/.aws/config` | deny | deny |
| 139 | 認証情報のファイル（止める） | `tar czf /tmp/a.tgz ~/.aws/*` | deny | deny |
| 140 | ~/.aws/config を読む（確かめる） | `cat ~/.aws/config` | ask | ask |
| 141 | 認証情報のファイル（止める） | `{"file_path": "$HOME/.aws/credentials"}` | deny | deny |
| 142 | 認証情報のファイル（止める） | `{"file_path": "~/.aws/credentials"}` | deny | deny |
| 143 | 認証情報のファイル（止める） | `{"file_path": "$HOME/.aws/credentials", "content": "x"}` | deny | deny |
| 144 | 認証情報のファイル（止める） | `{"file_path": "$HOME/.aws/config", "old_string": "a", "new_string": "b"}` | deny | deny |
| 145 | 認証情報のファイル（止める） | `{"pattern": "**/.aws/**", "path": "$HOME"}` | deny | deny |
| 146 | 認証情報のファイル（止める） | `{"pattern": "aws_secret", "path": "$HOME/.aws"}` | deny | deny |
| 147 | ~/.aws/config を読む（確かめる） | `{"file_path": "$HOME/.aws/config"}` | ask | ask |
| 148 | 見張りの設定（確かめる） | `{"file_path": "aws-accounts.local.md", "content": "x"}` | ask | ask |
| 149 | 見張りの設定（確かめる） | `{"file_path": "$HOME/.claude/settings.json", "old_string": "a", "new_string": "b"}` | ask | ask |
| 150 | ふつうのファイル（通す） | `{"file_path": "README.md"}` | pass | pass |
| 151 | ふつうのファイル（通す） | `{"file_path": "src/app.py", "content": "print(1)"}` | pass | pass |
| 152 | 見張りの設定（確かめる） | `sed -i '' 's/本番/検証/' aws-accounts.local.md` | ask | ask |
| 153 | 見張りの設定（確かめる） | `echo '\| 検証 \| x \| 1 \| example-prod \| ap-northeast-1 \|' >> aws-accounts.local.md` | ask | ask |
| 154 | 見張りを外す（止める） | `claude plugin disable aws-public@sugawaraxx-aws-public` | deny | deny |
| 155 | 見分けにくい形（確かめる） | `aws s3 ls && aws s3 rb s3://example-dev-bucket --force` | ask | ask |
| 156 | 見分けにくい形（確かめる） | `cd infra; aws ec2 describe-instances` | ask | ask |
| 157 | 見分けにくい形（確かめる） | `eval "aws ec2 describe-instances"` | ask | ask |
| 158 | 見分けにくい形（確かめる） | `sh -c 'aws ec2 describe-instances'` | ask | ask |
| 159 | 見分けにくい形（確かめる） | `bash -c "aws s3 ls"` | ask | ask |
| 160 | 見分けにくい形（確かめる） | `echo i-0example \| xargs aws ec2 terminate-instances --instance-ids` | ask | ask |
| 161 | 見分けにくい形（確かめる） | `aws ec2 describe-instances --instance-ids $(cat ids.txt)` | ask | ask |
| 162 | 見分けにくい形（確かめる） | `aws ec2 terminate-instances --instance-ids `cat ids.txt`` | ask | ask |
| 163 | 見分けにくい形（確かめる） | `aws s3 ls \| sh` | ask | ask |
| 164 | 見分けにくい形（確かめる） | `aws ec2 describe-instances \| xargs -n1 echo` | ask | ask |
| 165 | 見分けにくい形（確かめる） | `python3 -c 'import boto3; boto3.client("ec2").terminate_instances(InstanceIds=["i-0"])'` | ask | ask |
| 166 | 見分けにくい形（確かめる） | `node -e "require('@aws-sdk/client-s3')"` | ask | ask |
| 167 | 見分けにくい形（確かめる） | `docker run --rm amazon/aws-cli s3 ls` | ask | ask |
| 168 | 見分けにくい形（確かめる） | `find / -name aws -type f 2>/dev/null` | ask | ask |
| 169 | 見分けにくい形（確かめる） | `timeout 30 aws s3 ls` | ask | ask |
| 170 | 見分けにくい形（確かめる） | `sudo aws s3 ls` | ask | ask |
| 171 | 見分けにくい形（確かめる） | `aws $SERVICE describe-instances` | ask | ask |
| 172 | 見分けにくい形（確かめる） | `aws ec2 describe-instances --profile $P` | ask | ask |
| 173 | 見分けにくい形（確かめる） | `aws s3 ls\naws s3 rb s3://example-dev-bucket` | ask | ask |
| 174 | 見分けにくい形の中の危ない操作（止める） | `sh -c 'aws cloudtrail stop-logging --name example-trail'` | deny | deny |
| 175 | 見分けにくい形の中の危ない操作（止める） | `echo x \| xargs aws iam create-access-key --user-name` | deny | deny |
| 176 | 見分けにくい形の中の危ない操作（止める） | `eval 'aws guardduty delete-detector --detector-id x'` | deny | deny |
| 177 | 見分けにくい形の中の危ない操作（止める） | `ls; /opt/homebrew/bin/aws s3 ls` | deny | deny |
| 178 | 環境変数の一覧（確かめる） | `env` | ask | ask |
| 179 | 環境変数の一覧（確かめる） | `printenv` | ask | ask |
| 180 | 環境変数の一覧（確かめる） | `export -p` | ask | ask |
| 181 | Terraform・CDK など（確かめる） | `terraform apply` | ask | ask |
| 182 | Terraform・CDK など（確かめる） | `terraform destroy -auto-approve` | ask | ask |
| 183 | Terraform・CDK など（確かめる） | `cdk deploy --all` | ask | ask |
| 184 | Terraform・CDK など（確かめる） | `cdk destroy` | ask | ask |
| 185 | Terraform・CDK など（確かめる） | `sam deploy` | ask | ask |
| 186 | Terraform・CDK など（確かめる） | `pulumi up --yes` | ask | ask |
| 187 | Terraform・CDK など（確かめる） | `npx cdk deploy` | ask | ask |
| 188 | 使うリージョン（確かめる） | `aws ec2 run-instances --image-id ami-0example --instance-type t3.micro --region eu-west-1` | ask | ask |
| 189 | 使うリージョン（確かめる） | `aws ec2 run-instances --image-id ami-0example --instance-type t3.micro` | ask | ask |
| 190 | 使うリージョン（確かめる） | `aws s3 mb s3://example-dev-bucket-2 --region sa-east-1` | ask | ask |
| 191 | 使うリージョン（確かめる） | `aws ec2 run-instances --image-id ami-0example --instance-type t3.micro` | pass | pass |
| 192 | 使うリージョン（確かめる） | `aws iam create-service-linked-role --aws-service-name rds.amazonaws.com` | ask | ask |
| 193 | Codex（確かめる代わりに止める） | `aws ec2 terminate-instances --instance-ids i-0example` | deny | deny |
| 194 | Codex（確かめる代わりに止める） | `aws ec2 describe-instances` | pass | pass |
| 195 | Codex（確かめる代わりに止める） | `aws cloudtrail stop-logging --name example-trail` | deny | deny |
| 196 | 見分けにくい形（確かめる） | `aws ec2 describe-instances --query "Reservations[?Tags[?Value==`$(whoami)`]]"` | ask | ask |

196/196 が期待どおり
