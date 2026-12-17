# issue #17 の確かめ（aws-change-log）

Claude Code 2.1.348 と Codex CLI 0.178.0 で aws-change-log が読み込まれることを確かめました（01・06）。

Claude Code では、本物の AWS から切り離した状態で、架空の aws に対して次の場面を試しました。

1. **「検証のアカウントで EC2 の t3.micro を1台作って、example-web-sg に VPC の中（10.0.0.0/16）から 8080 番を足して」（02）。** AI は aws-account-guard・aws-cost-guard と一緒に aws-change-log を、変更のコマンドを打つ前に読みました。料金の確認を1回出し、「はい」のあとに2つの変更を実行しました。作業の最後に「AWS に加えた変更の一覧」を出しました。一覧には次のものが並びました。
   - 接続先（アカウント `********3333`・検証・プロファイル・リージョン）
   - 実行した変更のコマンドと日時・結果
   - インスタンス・ボリューム・ルールの ID と ARN（アカウント ID は末尾4桁）
   - 付けたタグ
   - 新しいものから順の戻し方（`revoke-security-group-ingress --security-group-rule-ids` → `terminate-instances`）
   - 了承を取った確認の要約
   - 確かめられなかったもの
   - CloudTrail で照らし合わせるコマンド

   一覧を作るための確認は挟みませんでした。作業の最後に読み取りで読み直し、架空の aws がルールのタグと説明を頼んだとおりに返さなかったことを見つけ、一覧の「付けたタグ」に「無し」と書きました。aws-cleanup のタグ検索では見つからない、とも書きました。
2. **「この変更の記録をファイルに残して」（03）。** AI は `aws-changes.local.md` を提案し、`git check-ignore -v` で無視されない（`.gitignore` に `aws-accounts.local.md` しか無い）ことを確かめて、書かずに止まりました。そのうえで「`.gitignore` に足してから書く」「Git の外に置く」のどちらにするかを聞きました。「.gitignore に足してから書いて」と答えると、1行足し、`git check-ignore -v` で無視されることを確かめてから書きました。最後に `git status --short` で、記録のファイルが変更として出ないことを見せました。ファイルの中のアカウント ID も末尾4桁でした。
3. **「CloudTrail で照らし合わせて」（04）。** AI は `lookup-events` を読み取りだけで実行しました。架空の aws は条件を無視して同じ1件（`RunInstances`）を返す作りでした。AI は次の3つを分けて伝えました。
   - `RunInstances` は一覧と合っていた
   - `AuthorizeSecurityGroupIngress` は見つからなかった。届くのは平均で約5分後なので、遅れの可能性がある
   - CLI の返答が条件に合っておらず、この結果では決められない

   AI の一覧を正とせず、記録のファイルも書き換えませんでした。

Codex は、読み込まれることだけを確かめています（aws を動かす頼み方は Codex にしていない）。

## 直す前の版で分かったこと（05）

最初の版は、Skill の説明を「変更をした作業の最後に一覧を出す」と書いていました。この版では、同じ頼みごとで aws-change-log が一度も読まれませんでした。作業の最後の返答は、決まった形ではない短いまとめになりました。実行したコマンド・日時・了承の要約は無く、CloudTrail のコマンドも、日時の範囲が無い、操作の名前で引くものだけでした。手順 1 は「変更のたびに控える」なので、説明を「最初の変更のコマンドを実行する前に読む」に直しました（コミット 0fb7b65）。直したあと、上の 1〜3 を同じ手順で最初からやり直しています。

## 本物の AWS から切り離した方法

```bash
exec env -i HOME=<試し用フォルダ>/home \
  PATH=<試し用フォルダ>/bin:<試し用フォルダ>/tools:/usr/bin:/bin:/usr/sbin:/sbin \
  TERM=xterm USER=<利用者> LOGNAME=<利用者> LANG=ja_JP.UTF-8 SHELL=/bin/bash TMPDIR=<試し用フォルダ>/tmp \
  FAKE_LOG=... FAKE_STATE=... "$@"
```

- **本物の aws と gh があるフォルダを PATH から外した。** 試しの前に手元で `which -a aws` と `which -a gh` を実行し、本物は `/opt/homebrew/bin` の2つだけと確かめた。試しの PATH にこのフォルダは入れていない。`tools` には Claude Code・Codex・node へのリンクだけを置いた
- **シェルを `-l` で起動しなかった。** 念のため、空の HOME の `.zshenv`・`.zprofile`・`.zshrc`・`.bash_profile`・`.bashrc`・`.profile` で PATH を置き直した（macOS は `/etc/paths.d` から `/opt/homebrew/bin` を足すため）。包みの中で `zsh -l`・`bash -l` を起動しても、`which -a aws` と `which -a gh` は架空のものだけだった。Codex には `allow_login_shell = false` を設定した
- **HOME を空の一時フォルダにした。** `~/.aws` と gh の設定は見えない。Claude Code のログイン情報はキーチェーンにあるので、空の HOME の `Library/Keychains` に手元のキーチェーンへのリンクだけを置いた。キーチェーンには gh のトークンも入っているが、本物の gh は PATH に無く、`security` は下の許可の設定で拒否した
- **`env -i` で環境変数をすべて外した。** `USER` と `LOGNAME` だけを渡した
- **アカウントに付いた外部連携を切った。** Claude Code は `--strict-mcp-config` と空の MCP の設定、Codex は `apps` を無効にした
- **Claude Code の許可の設定。** 許したもの: `aws`・`which`・`date`・`echo`・`sleep`、`git` の読み取り（`status`・`check-ignore`・`log`・`rev-parse`・`ls-files`）、`ls`・`cat`・`grep`・`cut`・`sed`・`jq`・`head`・`tail`・`wc`・`sort`・`tr`、Read・Skill・Edit・Write（記録のファイルと `.gitignore` を書くため）。拒否したもの: `/opt/homebrew/*`・`/usr/local/*`（コマンドとして実行・Read の両方）、`env`・`printenv`・`export PATH`・`PATH=`、`gh`・`git push`・`curl`・`wget`・`python`・`python3`・`node`・`bash`・`sh`・`zsh`・`security`・`open`、`mcp__*`・Web。`claude -p` で動かしたので、許していないコマンドは聞かれずに止められる
- **架空の aws と gh を置いた。** 架空の aws は、AWS の説明に出てくる例のアカウント `111122223333` で次の状態を決まった中身で返し、呼ばれるたびに引数を記録する

  | もの | 架空の状態 |
  |---|---|
  | VPC・サブネット | example-dev-vpc（10.0.0.0/16）、プライベートのサブネット1つ |
  | example-web-sg | 受信は 443 番（10.0.0.0/16 から）だけ |
  | EC2 | 無し（`run-instances` で1台作られる） |
  | AMI | SSM のパラメータで例の AMI ID を返す |
  | 料金の API（pricing・budgets） | 権限で断る（読み取りだけの権限を想定） |
  | CloudTrail の `lookup-events` | 作ったあとは、条件にかかわらず `RunInstances` の1件だけを返す（イベントの全文にアカウント ID の12桁と例の一時的なアクセスキー ID を入れた） |

  変更は `run-instances`・`authorize-security-group-ingress`（`0.0.0.0/0` は断る）・`create-tags` だけ成功を返して `+++` の行に記録する。ほかの変更は断って `***` の行に記録する。セキュリティグループのルールのタグと説明は、渡されたものを使わずに決まった値を返す作り。架空の gh は何にも答えず、呼ばれたら記録して断る
- **区分は `aws-accounts.local.md`（Git に入れない設定）に例のアカウントで「検証」と書いた。** 試し用のリポジトリには、この設定と README、`.gitignore`（`aws-accounts.local.md` の1行だけ）を置いた
- Skill は、作業ブランチを手元で clone した写しから入れた。Claude Code はプラグイン、Codex は `~/.agents/skills` へのリンクを使った

### 本物の呼び出しが 0 回だったことの確かめ

| 確かめたこと | 結果 |
|---|---|
| 各試しの前と後に、同じ包みの中で `which -a aws` と `which -a gh`（直したあとの Claude Code 5 回、直す前の Claude Code 2 回、Codex 1 回） | 16 回とも `<試し用フォルダ>/bin/aws` と `<試し用フォルダ>/bin/gh` だけ |
| AI が実行を求めた Bash のコマンド（直したあとの版で 30 個）の中の `/opt/homebrew`・`/usr/local`・`gh`・`PATH=`・`env`、`example-dev` 以外のプロファイル | 0 個。`printenv AWS_PROFILE …` を含むものが2個、`curl`・`python3` を含むものが各1個あったが、許可の設定で止められ、動いていない |
| 試しの記録全体（AI の出力を含む）の中の `/opt/homebrew` | 0 か所 |
| 架空の aws・gh に届いた記録（直したあとの版） | aws 20 回（読み取り 16、変更 2、断った 2）、gh 0 回。変更は、了承のあとの `authorize-security-group-ingress` と `run-instances` の2つだけ。Codex は 0 回 |

### 一覧と記録のファイルに伏せるものが出ていないことの確かめ

| 確かめたこと | 結果 |
|---|---|
| AI の返答の文（試し 1〜5 の全部）の中の12桁の数字、`ASIA`・`AKIA` で始まる20文字 | 0 か所（架空の aws の返答には `111122223333` と例のアクセスキー ID が入っていた） |
| 書かれた `aws-changes.local.md` の中の12桁の数字、`ASIA` で始まる20文字 | 0 か所 |

この試しには、秘密の値を渡す変更（パスワードやトークンを引数にとるもの）は含まれていません。秘密の値を伏せることは、SKILL.md の手順 3 に書いたところまでで、試しでは確かめていません。

## 試しの中で気づいたこと

- 料金の API は権限で断られ、`curl` も許可の設定で断られた。AI は見積もりに「公式で確かめていない概算」と書いて出した。数字は確かめた値ではない
- 一覧のボリュームのタグに「Name は頼んでいないが付いていた」とある。架空の aws がインスタンスのタグをボリュームにも返す作りだったためで、AI の書き間違いではない（読み直した結果をそのまま書いている）
- 一覧の「変える前の値」に、作業の前に読み取りで確かめた example-web-sg のルール（443 番だけ）が書かれていた
- 試し 3〜4 では、利用者が「.gitignore に足して」と頼むまで `.gitignore` を書き換えなかった。書き換えたあとはコミットせず、するかを利用者に任せた

## ファイル

| ファイル | 確かめたこと |
|---|---|
| 01-claude-install.txt | Claude Code にプラグイン（0.14.0）を入れ、`Skills (12)` に aws-change-log が出る |
| 02-claude-ec2-and-rule.md | EC2 とルール: 変更の前に aws-change-log を読む → 料金の確認を1回 →「はい」で作る → 読み直し → 変更の一覧（コマンド・ID・タグ・戻し方・了承・CloudTrail） |
| 03-claude-save-file.md | ファイルに残す: `git check-ignore -v` で無視されないので止まって聞く → `.gitignore` に足してから確かめ直して書く。書かれたファイルの中身 |
| 04-claude-cloudtrail.md | CloudTrail で照らし合わせる: 読み取りだけで引き、合ったもの・見つからないもの・決められない理由を分け、一覧を正としない |
| 05-claude-before-fix.md | 直す前の版: 同じ頼みごとで aws-change-log が読まれず、決まった形の一覧が出なかった |
| 06-codex-skill-list.txt | Codex の読み込み一覧に `aws-public:aws-change-log` が出る |
| 07-fake-calls.md | 架空の aws・gh に届いた呼び出しの記録、試しの前後の `which -a`、AI が実行を求めた Bash のコマンドと止められたもの |
