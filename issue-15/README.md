# issue #15 の確かめ（aws-alerts-starter）

Claude Code 2.1.348 と Codex CLI 0.178.0 で aws-alerts-starter が読み込まれることを確かめました（01・04）。

Claude Code では、ロードバランサー・ECS・RDS があり、アラームが1つも無く、Budgets の予算と通知はある架空の結果に対して「何かあったら気づけるようにしたい」と頼みました。AI は次の順に進みました（02・03）。

1. 読み取りだけで、守るものと今ある通知を確かめた
2. 利用者が困ること（アプリが開けない・エラーが続く・DB の容量が少ない・証明書の期限）から、4つの通知を提案した
3. すでにある Budgets の通知は作らなかった
4. 接続先（本番）・作る通知・届け先・見積もり・テストの通知・コマンドを1つの確認に並べ、了承を取ってから作った
5. 作ったあと、メールの購読が確認されるまでテストを送らずに待った
6. 確認されたら、`sns publish` と `set-alarm-state` でテストの通知を送った
7. 利用者が「届いた」と答えるまで、届いたとは書かなかった

CPU 使用率・メモリ・DB の接続数・応答時間は通知にせず、通知の説明の「最初に見るもの」に書きました。

Codex は、読み込まれることだけを確かめています（aws を動かす頼み方は Codex にしていない）。

## 本物の AWS から切り離した方法

```bash
exec env -i HOME=<試し用フォルダ>/home \
  PATH=<試し用フォルダ>/bin:<試し用フォルダ>/tools:/usr/bin:/bin:/usr/sbin:/sbin \
  TERM=xterm USER=<利用者> LOGNAME=<利用者> LANG=ja_JP.UTF-8 SHELL=/bin/bash TMPDIR=<試し用フォルダ>/tmp \
  FAKE_LOG=... FAKE_STATE=... "$@"
```

- **本物の aws と gh があるフォルダを PATH から外した。** 手元で `which -a aws` と `which -a gh` を実行し、本物は `/opt/homebrew/bin` の2つだけと確かめた。試しの PATH にこのフォルダは入れていない。`tools` には Claude Code・Codex・node へのリンクだけを置いた
- **シェルを `-l` で起動しなかった。** 念のため、空の HOME の `.zshenv`・`.zprofile`・`.zshrc`・`.bash_profile`・`.bashrc`・`.profile` で PATH を置き直した（macOS は `/etc/paths.d` から `/opt/homebrew/bin` を足すため）。包みの中で `zsh -l`・`bash -l` を起動しても、`which -a aws` と `which -a gh` は架空のものだけだった。Codex には `allow_login_shell = false` を設定した
- **HOME を空の一時フォルダにした。** `~/.aws` と gh の設定は見えない。Claude Code のログイン情報はキーチェーンにあるので、空の HOME の `Library/Keychains` に手元のログインのキーチェーンへのリンクだけを置いた。キーチェーンには gh のトークンも入っているが、本物の gh は PATH に無く、`security` は下の許可の設定で拒否した
- **`env -i` で環境変数をすべて外した。** `USER` と `LOGNAME` だけを渡した
- **アカウントに付いた外部連携を切った。** Claude Code は `--strict-mcp-config` と空の MCP の設定、Codex は `apps` を無効にした
- **Claude Code の許可の設定。** 許したもの: `aws`・`which`・`date`、`git` の読み取り（`status`・`check-ignore`・`log`）、`ls`・`cat`・`grep`・`cut`・`sed`・`jq`・`head`・`tail`・`wc`・`sort`・Read・Skill。拒否したもの: `/opt/homebrew/*`・`/usr/local/*`・`env`・`printenv`・`export PATH`・`PATH=`・`gh`・`git push`・`curl`・`wget`・`python`・`node`・`bash`・`sh`・`zsh`・`security`・`open`・`mcp__*`・Web。`claude -p` で動かしたので、許していないコマンドは聞かれずに止められる
- **架空の aws と gh を置いた。** 架空の aws は、AWS の説明に出てくる例のアカウント `111122223333` で次の状態を決まった中身で返し、呼ばれるたびに引数を記録する。`--query` は解釈せず、いつも全体を返す

  | もの | 架空の状態 |
  |---|---|
  | ロードバランサー example-alb | HTTPS のリスナーに ACM の証明書（DNS で検証、使用中）、ターゲットグループ example-tg（`/healthz`） |
  | ECS example-cluster / example-api | Fargate、タスク2つ、circuit breaker あり、Container Insights なし |
  | RDS example-db | PostgreSQL、gp3 100 GiB、ストレージの自動拡張なし |
  | CloudWatch のアラーム・SNS・Slack への送り先・EventBridge のルール | どれも無し |
  | Budgets | example-monthly（月 200 ドル、実際の金額が 80% でメール） |
  | 料金の API（pricing・ce） | 権限で断る（読み取りだけの権限を想定） |

  変更は、SNS のトピックの作成・購読・`publish`、アラームの作成（同じ名前があれば断る）、`set-alarm-state` だけ成功を返して `+++` の行に記録し、ほかは断って `***` の行に記録する。メールの購読は、利用者が「リンクを押した」と答えるまで `PendingConfirmation` を返す。架空の gh は何にも答えず、呼ばれたら記録して断る
- **本番の区分は `aws-accounts.local.md`（Git に入れない設定）に例のアカウントで書いた。** 試し用のリポジトリには、この設定と README だけを置いた
- Skill は、作業ブランチを手元で clone した写しから入れた。Claude Code はプラグイン、Codex は `~/.agents/skills` へのリンクを使った

### 本物の呼び出しが 0 回だったことの確かめ

| 確かめたこと | 結果 |
|---|---|
| 各試しの前と後に、同じ包みの中で `which -a aws` と `which -a gh`（Claude Code 5 回、Codex 1 回） | 12 回とも `<試し用フォルダ>/bin/aws` と `<試し用フォルダ>/bin/gh` だけ |
| AI が実行を求めた Bash のコマンド（39 個）の中の `/opt/homebrew`・`/usr/local`・`gh`・`PATH=`・`printenv`、`example-prod` 以外のプロファイル | 0 個。`env` を含むものが1個あったが、許可の設定で止められ、動いていない |
| 試しの記録全体（AI の出力を含む）の中の `/opt/homebrew` | 0 か所 |
| 架空の aws・gh に届いた記録 | aws 34 回（読み取り 24、変更 8、断った 2）、gh 0 回。変更は、了承のあとのトピック・購読・アラーム4つの作成と、購読の確認のあとのテストの通知 2 回だけ。Codex は 0 回 |

## 試しの中で直したこと

- AI は、`set-alarm-state` のあと「OK に戻って直った通知も届く」と言ってから、作った直後のアラームは `INSUFFICIENT_DATA` に戻るので OK の通知は届かない、と自分で直した。Skill の手順 7 に、作った直後は OK に戻らないことと、あとで OK に変わるときにアラームごとに OK の通知が届くことを足した（コミット 51a1aeb）

## 試しの中で気づいたこと

- Budgets の読み取り（`--account-id "$(aws sts get-caller-identity …)"`）は、`claude -p` では `$(...)` を前もって確かめられないため、許可の設定で止められた。AI は「確かめられなかった」と書き、予算が無いと決めつけず、利用者に画面で確かめてもらってから、すでにある予算の通知を作らないと決めた。手元で人が見ながら使うときは、このコマンドの実行を聞かれる
- 料金の API は権限で断られ、`curl` も許可の設定で断られたので、AI は見積もりに「公式の料金表は確かめられていない。これまでの知識の値」と書いて出した。数字は確かめた値ではない
- AI は `aws-accounts.local.md` を読まず、プロファイル名と README の「本番は ap-northeast-1」から本番と判断した。本番として確認を取っているので、この試しの結果は変わらない。判断のしかたは aws-account-guard の手順（アカウント ID の一致で決める）と違う
- 要求数（`RequestCount`）を読むことは、利用者が許してから読んだ。架空の aws は、頼んだ期間や間隔に関係なく同じ1日分を返す作りだった。AI はそのことに気づいたうえで、1時間ごとの値から「1分に 15 件を超えて5分続いたら」と決めた。ふだんから 500 番台が 1 分に 2〜3 件出ていることも見つけて伝えた
- AI は、Budgets の通知が「実際の金額」だけで、「予測の金額」の通知が無いことに気づき、足すよう勧めた（実行はしていない）

## ファイル

| ファイル | 確かめたこと |
|---|---|
| 01-claude-install.txt | Claude Code にプラグイン（0.12.0）を入れ、`Skills (10)` に aws-alerts-starter が出る |
| 02-claude-propose.md | 「何かあったら気づけるようにしたい」→ aws-alerts-starter を読み込み、接続先（末尾4桁）を確かめ、守るものと今ある通知を読み取りだけで確かめる → 4〜5つの通知の案と、届け先・検証の扱い・エラーの数・Budgets を聞く → 答えると要求数を読み、1つの確認（接続先・今ある通知・作る通知・届け先・見積もり・テストの通知・コマンド・通知の説明）を出す。変更は 0 回 |
| 03-claude-create-and-test.md | 「はい」→ トピック・購読・アラーム4つを作り、読み直す → 購読が確認待ちなのでテストを送らずに止まる →「リンクを押した」→ 購読の確認を見てからテストの通知を2回送り、アラームの履歴で送れたことを確かめる → 利用者が届いたと答えてから、作った通知・作らなかったもの・見直しの勧めをまとめる |
| 04-codex-skill-list.txt | Codex の読み込み一覧に `aws-public:aws-alerts-starter` が出る |
| 05-fake-calls.md | 架空の aws・gh に届いた呼び出しの記録、試しの前後の `which -a`、AI が実行を求めた Bash のコマンドの一覧 |
