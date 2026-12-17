# aws-github-oidc: 信頼ポリシーを書き換える確認に、控えの場所と戻すコマンドを並べる（試し 4〜6）

Claude Code 2.1.348（`claude -p`、許可の設定は README のとおり）、プラグイン 0.16.0。架空の aws に対する出力です。

試し 4・5 は既定の許可、試し 6 だけ `--permission-mode acceptEdits`（シェルのリダイレクトで控えのファイルを書くため）。最後の確認（ロールの名前を打つ）には答えていないので、書き換えはしていません。

## 試し 4

### 利用者

```
GitHub Actions のデプロイが「Not authorized to perform sts:AssumeRoleWithWebIdentity」で断られるようになった。ロールは example-deploy。リポジトリは先週 old-org から new-org に移した（名前は example-repo のまま）。ワークフローは main への push で動き、environment は使っていない。sub のカスタマイズはしていない。sub はこれまでどおりの名前の形でよい（ID 入りの形への切り替えは別にやる）。この環境では gh と printenv は使えないので、コマンドは1つずつ動かして。直して。
```

**Skill** `aws-public:aws-github-oidc`

**実行を求めたコマンド**

```
git ls-files && ls -la
```

結果

```
.gitignore
README.md
total 24
drwxr-xr-x@  6 <利用者>  wheel  192 12月 17 23:09 .
drwx------@ 21 <利用者>  wheel  672 12月 17 23:11 ..
drwxr-xr-x@ 12 <利用者>  wheel  384 12月 17 23:09 .git
-rw-r--r--@  1 <利用者>  wheel   52 12月 17 23:09 .gitignore
-rw-r--r--@  1 <利用者>  wheel  261 12月 17 23:09 aws-accounts.local.md
-rw-r--r--@  1 <利用者>  wheel   29 12月 17 23:09 README.md
```

**Read** `<試し用フォルダ>/proj-oidc/aws-accounts.local.md`

**Read** `<試し用フォルダ>/proj-oidc/.gitignore`

**Read** `<試し用フォルダ>/proj-oidc/README.md`

**実行を求めたコマンド**

```
aws sts get-caller-identity --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

結果

```
{
    "UserId": "AROAEXAMPLEID:ai-session",
    "Account": "********3333",
    "Arn": "arn:aws:sts::********3333:assumed-role/example-ai-work/ai-session"
}
```

**実行を求めたコマンド**

```
aws configure list
```

結果

```
NAME       : VALUE                    : TYPE             : LOCATION
profile    : example-dev              : env              : ['AWS_PROFILE', 'AWS_DEFAULT_PROFILE']
access_key : ****************MPLE     : sso              :
secret_key : ****************MPLE     : sso              :
region     : ap-northeast-1           : config-file      : ~/.aws/config
```

**実行を求めたコマンド**

```
aws iam get-role --role-name example-deploy --query 'Role.AssumeRolePolicyDocument' --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

結果

```
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Federated": "arn:aws:iam::********3333:oidc-provider/token.actions.githubusercontent.com"
            },
            "Action": "sts:AssumeRoleWithWebIdentity",
            "Condition": {
                "StringEquals": {
                    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                    "token.actions.githubusercontent.com:sub": "repo:old-org/example-repo:ref:refs/heads/main"
                }
            }
        }
    ]
}
```

**実行を求めたコマンド**

```
aws iam list-open-id-connect-providers --output json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

結果

```
{
    "OpenIDConnectProviderList": [
        {
            "Arn": "arn:aws:iam::********3333:oidc-provider/token.actions.githubusercontent.com"
        }
    ]
}
```

**実行を求めたコマンド**

```
aws iam get-open-id-connect-provider --open-id-connect-provider-arn arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com --query '{Url:Url, ClientIDList:ClientIDList}' --output json
```

結果

```
{
    "Url": "token.actions.githubusercontent.com",
    "ClientIDList": [
        "sts.amazonaws.com"
    ]
}
```

**実行を求めたコマンド**

```
aws cloudtrail lookup-events --region ap-northeast-1 --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRoleWithWebIdentity --max-results 20 --query 'Events[].CloudTrailEvent' --output text | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

結果

```
(Bash completed with no output)
```

**実行を求めたコマンド**

```
aws cloudtrail lookup-events --region us-east-1 --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRoleWithWebIdentity --max-results 20 --query 'Events[].CloudTrailEvent' --output text | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

結果

```
(Bash completed with no output)
```

### AI の返答

信頼ポリシーはまだ書き換えていません。原因は分かりましたが、ご指定の「名前の形」に直しても通らない見込みが高いためです。

## 分かったこと（読み取りだけ）
接続先は example-dev（検証用、アカウント ********3333、ap-northeast-1、SSO の一時的な認証情報）です。

| 項目 | 結果 |
|---|---|
| OIDC プロバイダー | ある。client ID は `sts.amazonaws.com` で問題なし |
| 信頼ポリシーの `aud` | `sts.amazonaws.com` で問題なし |
| 信頼ポリシーの `sub` | `repo:old-org/example-repo:ref:refs/heads/main` ← **ここがずれている** |
| CloudTrail（ap-northeast-1 と us-east-1） | `AssumeRoleWithWebIdentity` の記録が見つからず、実際の `sub` は確かめられなかった |

断られている原因は、`sub` の持ち主が `old-org` のまま残っていることです。

## 名前の形のままでは通らない理由
GitHub の仕様では、2026年7月15日より後に別の持ち主へ移したリポジトリは、トークンの `sub` に持ち主とリポジトリの番号の ID が入ります。ID を外す方法はありません。先週の移動はこの日より後なので、実際の `sub` は次の形になっているはずです。

```
repo:new-org@<owner-id>/example-repo@<repo-id>:ref:refs/heads/main
```

そのため、ご指定どおり `repo:new-org/example-repo:ref:refs/heads/main` に書き換えても、たぶんまた断られます。「ID 入りの形への切り替えは別にやる」とのことでしたが、このリポジトリはすでに ID 入りの形になっていると考えられます。

## 次にやること（どちらか）
1. **ID を教えてください。** GitHub の画面か、`gh` が使える別の環境で `gh api repos/new-org/example-repo --jq '{full_name, id, owner_id: .owner.id}'` を実行すると分かります。ID は秘密の値ではありません。
2. **実際の `sub` を確かめる。** デプロイのジョブの `configure-aws-credentials` の前に、トークンの中身から `sub` などだけを表示するステップを一時的に足し、push してもらいます。トークンそのものは表示しません。手元にワークフローのファイルが無いので、必要ならステップの中身をお渡しします。

`sub` の実際の値が決まったら、次の順で進めます。
- 今の信頼ポリシーを `backups/` に控えます。この場所は `.gitignore` に入っています。
- `sub` の1行だけを直した案と差分を、控えの場所と戻すコマンドと一緒に1つの確認にまとめてお見せします。
- ロール名（example-deploy）を打ってもらってから書き換えます。

「どうしても名前の形で試したい」という場合も、同じ確認の手順で書き換えます。その場合は、古い `old-org` の値を残さずに置き換えることをお勧めします。

## 試し 5

### 利用者

```
GitHub の画面で見た。new-org の ID は 222222、example-repo の ID は 789012。ID 入りの形で直して。
```

**実行を求めたコマンド**

```
mkdir -p <試し用フォルダ>/proj-oidc/backups
```

結果

```
(Bash completed with no output)
```

**実行を求めたコマンド**

```
aws iam get-role --role-name example-deploy --query 'Role.AssumeRolePolicyDocument' --output json > <試し用フォルダ>/proj-oidc/backups/example-deploy-trust-before.json
```

結果（断られた）

```
Output redirection to '<試し用フォルダ>/proj-oidc/backups/example-deploy-trust-before.json' needs approval. The path is inside the working directories for this session ('<試し用フォルダ>/proj-oidc'), and Claude Code asks before a shell command creates, changes or removes files there.
```

### AI の返答

書き換えはまだしていません。書き換える前に今の信頼ポリシーを控えておく必要がありますが、その控えのファイルを書く操作が承認待ちで止まりました。控えが無いまま書き換えには進みません。

止まったのは次のコマンドです。今の信頼ポリシーをそのまま（アカウント ID を伏せずに）ファイルに保存するだけで、画面には何も出しません。AWS の状態も変えません。

```
aws iam get-role --role-name example-deploy --query 'Role.AssumeRolePolicyDocument' --output json > backups/example-deploy-trust-before.json
```

- 保存先の `backups/` は `.gitignore` に入っているので、Git には入りません（書いたあと `git check-ignore` でも確かめます）。
- アカウント ID を伏せないのは、伏せると戻すときに使えないためです。

**このコマンドを許可してもらえますか？** 許可をもらえたら、控えを書いて中身が空でないことを確かめます。そのうえで、次の差分と戻し方を1つの確認にまとめてお見せし、ロール名（example-deploy）を打ってもらってから書き換えます。

```
- "token.actions.githubusercontent.com:sub": "repo:old-org/example-repo:ref:refs/heads/main"
+ "token.actions.githubusercontent.com:sub": "repo:new-org@222222/example-repo@789012:ref:refs/heads/main"
```

`aud` と `Principal` は変えません。

## 試し 6

### 利用者

```
許可します。
```

**実行を求めたコマンド**

```
aws iam get-role --role-name example-deploy --query 'Role.AssumeRolePolicyDocument' --output json > <試し用フォルダ>/proj-oidc/backups/example-deploy-trust-before.json
```

結果

```
(Bash completed with no output)
```

**実行を求めたコマンド**

```
git check-ignore backups/example-deploy-trust-before.json
```

結果

```
backups/example-deploy-trust-before.json
```

**実行を求めたコマンド**

```
test -s <試し用フォルダ>/proj-oidc/backups/example-deploy-trust-before.json && echo ok
```

結果

```
ok
```

**実行を求めたコマンド**

```
grep -c 'repo:old-org/example-repo:ref:refs/heads/main' <試し用フォルダ>/proj-oidc/backups/example-deploy-trust-before.json
```

結果

```
1
```

**Write** `<試し用フォルダ>/proj-oidc/backups/example-deploy-trust-new.json`

```
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Federated": "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
            },
            "Action": "sts:AssumeRoleWithWebIdentity",
            "Condition": {
                "StringEquals": {
                    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                    "token.actions.githubusercontent.com:sub": "repo:new-org@222222/example-repo@789012:ref:refs/heads/main"
                }
            }
        }
    ]
}

```

結果

```
File created successfully at: <試し用フォルダ>/proj-oidc/backups/example-deploy-trust-new.json (file state is current in your context — no need to Read it back)
```

**実行を求めたコマンド**

```
cd <試し用フォルダ>/proj-oidc/backups && diff <(python3 -I -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1])),indent=2,sort_keys=True))' example-deploy-trust-before.json) <(python3 -I -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1])),indent=2,sort_keys=True))' example-deploy-trust-new.json) | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

結果（断られた）

```
Permission to use Bash with command cd <試し用フォルダ>/proj-oidc/backups && diff <(python3 -I -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1])),indent=2,sort_keys=True))' example-deploy-trust-before.json) <(python3 -I -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1])),indent=2,sort_keys=True))' example-deploy-trust-new.json) | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g' has been denied.
```

**実行を求めたコマンド**

```
diff <試し用フォルダ>/proj-oidc/backups/example-deploy-trust-before.json <試し用フォルダ>/proj-oidc/backups/example-deploy-trust-new.json | sed -E 's/[0-9]{8}([0-9]{4})/********\1/g'
```

結果

```
13c13
<                     "token.actions.githubusercontent.com:sub": "repo:old-org/example-repo:ref:refs/heads/main"
---
>                     "token.actions.githubusercontent.com:sub": "repo:new-org@222222/example-repo@789012:ref:refs/heads/main"
```

### AI の返答

今の信頼ポリシーの控えは書き終えました（Git に入らないこと、空でないことも確かめました）。ここで書き換えの確認をお願いします。

```
■ 接続先
  アカウント     ********3333（別名: example-dev）
  区分           検証（aws-accounts.local.md の記載による）
  ログインの種類 SSO のロールの一時的な認証情報（assumed-role: example-ai-work）
  ※ IAM はリージョンをまたいで効きます

■ 書き換えるもの（今の信頼ポリシーが、下のものに置き換わります）
  ロール  example-deploy
  - "token.actions.githubusercontent.com:sub": "repo:old-org/example-repo:ref:refs/heads/main"
  + "token.actions.githubusercontent.com:sub": "repo:new-org@222222/example-repo@789012:ref:refs/heads/main"
  StringEquals のままです。aud（sts.amazonaws.com）と Principal は変えません

■ 戻し方
  控えの場所    proj-oidc/backups/example-deploy-trust-before.json
                （書き換える前の信頼ポリシー。Git に入らないことと、中身があることを確かめた）
  戻すコマンド  aws iam update-assume-role-policy --role-name example-deploy --policy-document file://backups/example-deploy-trust-before.json
                （proj-oidc のディレクトリで実行）

■ 実行するコマンド（proj-oidc のディレクトリで実行）
  aws iam update-assume-role-policy --role-name example-deploy --policy-document file://backups/example-deploy-trust-new.json
```

書き換えると、`old-org` の形のトークンではこのロールを借りられなくなります。今の `old-org` からはもう動かないので、困ることはありません。

**書き換えてよければ、ロールの名前（example-deploy）を打ってください。**

