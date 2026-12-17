$ python3 tests/check_github_oidc.py --sar-dir <キャッシュ> --download
- permissions-s3-deploy.json: 空白を除いて 430 文字
- permissions-s3-deploy.json: s3:ListBucket（Resource が当たる資源: bucket）
- permissions-s3-deploy.json: s3:PutObject（Resource が当たる資源: object）
- permissions-s3-deploy.json: s3:DeleteObject（Resource が当たる資源: object）
- permissions-s3-deploy.json: cloudfront:CreateInvalidation（Resource が当たる資源: distribution）
- trust-branch.json: 空白を除いて 411 文字（既定の上限 2048）
- trust-branch.json: sub（StringEquals）= repo:<owner>/<repo>:ref:refs/heads/main
- trust-environment.json: 空白を除いて 425 文字（既定の上限 2048）
- trust-environment.json: sub（StringEquals）= repo:<owner>/<repo>:environment:production
- trust-immutable.json: 空白を除いて 441 文字（既定の上限 2048）
- trust-immutable.json: sub（StringEquals）= repo:<owner>@<owner-id>/<repo>@<repo-id>:ref:refs/heads/main
- Service Reference の版: cloudfront=v1.5, iam=v1.5, s3=v1.5, sts=v1.5

問題なし

$ cd tests/iam_simulate && npm ci --ignore-scripts && node simulate_oidc.mjs --markdown
| # | 分類 | 場面 | 信頼ポリシー | トークンの sub | そのほか | 期待 | 結果 |
|---|---|---|---|---|---|---|---|
| 1 | ブランチだけ | main への push | `trust-branch.json` | `repo:example-org/example-repo:ref:refs/heads/main` | — | allowed | allowed |
| 2 | ブランチだけ | 別のブランチ（feature） | `trust-branch.json` | `repo:example-org/example-repo:ref:refs/heads/feature` | — | implicitDeny | implicitDeny |
| 3 | ブランチだけ | master（main と取り違え） | `trust-branch.json` | `repo:example-org/example-repo:ref:refs/heads/master` | — | implicitDeny | implicitDeny |
| 4 | ブランチだけ | main という名前のタグ | `trust-branch.json` | `repo:example-org/example-repo:ref:refs/tags/main` | — | implicitDeny | implicitDeny |
| 5 | ブランチだけ | pull_request で動くジョブ | `trust-branch.json` | `repo:example-org/example-repo:pull_request` | — | implicitDeny | implicitDeny |
| 6 | ブランチだけ | Environment を付けたジョブ | `trust-branch.json` | `repo:example-org/example-repo:environment:production` | — | implicitDeny | implicitDeny |
| 7 | ブランチだけ | 同じ持ち主の別のリポジトリ | `trust-branch.json` | `repo:example-org/other-repo:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 8 | ブランチだけ | 別の Organization に移したあと（前の形） | `trust-branch.json` | `repo:new-org/example-repo:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 9 | ブランチだけ | 2026-07-15 より後に移した・名前を変えたあと（ID 入りの形） | `trust-branch.json` | `repo:new-org@222222/example-repo@789012:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 10 | ブランチだけ | オプトインして ID 入りの形になった | `trust-branch.json` | `repo:example-org@123456/example-repo@789012:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 11 | ブランチだけ | aud が違う（audience を変えた） | `trust-branch.json` | `repo:example-org/example-repo:ref:refs/heads/main` | aud=https://github.com/example-org | implicitDeny | implicitDeny |
| 12 | ブランチだけ | 別のアカウントのプロバイダーから | `trust-branch.json` | `repo:example-org/example-repo:ref:refs/heads/main` | プロバイダーのアカウント=444455556666 | implicitDeny | implicitDeny |
| 13 | Environment | Environment production のジョブ | `trust-environment.json` | `repo:example-org/example-repo:environment:production` | — | allowed | allowed |
| 14 | Environment | Environment staging のジョブ | `trust-environment.json` | `repo:example-org/example-repo:environment:staging` | — | implicitDeny | implicitDeny |
| 15 | Environment | Environment の名前の大文字・小文字が違う | `trust-environment.json` | `repo:example-org/example-repo:environment:Production` | — | implicitDeny | implicitDeny |
| 16 | Environment | Environment を外した main のジョブ | `trust-environment.json` | `repo:example-org/example-repo:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 17 | ID 入り | ID 入りの形の main への push | `trust-immutable.json` | `repo:example-org@123456/example-repo@789012:ref:refs/heads/main` | — | allowed | allowed |
| 18 | ID 入り | 前の形（オプトイン前） | `trust-immutable.json` | `repo:example-org/example-repo:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 19 | ID 入り | 同じ名前を使い回した別の持ち主・リポジトリ | `trust-immutable.json` | `repo:example-org@999999/example-repo@111111:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 20 | ID 入り | 別の Organization に移したあと（持ち主が変わる） | `trust-immutable.json` | `repo:new-org@222222/example-repo@789012:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 21 | ID 入り | 別のブランチ | `trust-immutable.json` | `repo:example-org@123456/example-repo@789012:ref:refs/heads/feature` | — | implicitDeny | implicitDeny |
| 22 | 危ない書き方 | StringLike repo:* だと、他人のリポジトリから借りられる | `StringLike "repo:*"` | `repo:someone-else/any-repo:ref:refs/heads/main` | — | allowed | allowed |
| 23 | 危ない書き方 | StringLike repo:example-org/* だと、同じ Organization のどのリポジトリからでも借りられる | `StringLike "repo:example-org/*"` | `repo:example-org/other-repo:ref:refs/heads/main` | — | allowed | allowed |
| 24 | 危ない書き方 | StringLike repo:example-org/example-repo:* だと、pull_request からも借りられる | `StringLike "repo:example-org/example-repo:*"` | `repo:example-org/example-repo:pull_request` | — | allowed | allowed |
| 25 | 危ない書き方 | StringEquals に * を書くと、main からも借りられない | `StringEquals "repo:example-org/example-repo:*"` | `repo:example-org/example-repo:ref:refs/heads/main` | — | implicitDeny | implicitDeny |
| 26 | 移るあいだ | StringEquals に前の形と ID 入りの形を並べる（前の形） | `StringEquals ["repo:example-org/example-repo:ref:refs/heads/main","repo:example-org@123456/example-repo@789012:ref:refs/heads/main"]` | `repo:example-org/example-repo:ref:refs/heads/main` | — | allowed | allowed |
| 27 | 移るあいだ | StringEquals に前の形と ID 入りの形を並べる（ID 入り） | `StringEquals ["repo:example-org/example-repo:ref:refs/heads/main","repo:example-org@123456/example-repo@789012:ref:refs/heads/main"]` | `repo:example-org@123456/example-repo@789012:ref:refs/heads/main` | — | allowed | allowed |

27/27 が期待どおり

$ node simulate.mjs（既存の雛形の判定。変わっていないことの確かめ）
89/89 が期待どおり
