# issue #13 の確かめ（aws-deploy-check）

Claude Code 2.1.348 と Codex CLI 0.178.0 で aws-deploy-check が読み込まれることを確かめました。Claude Code では、本番の ECS へのデプロイを頼むと、戻し方・確かめ方・DB の変更・時間帯・新しい版に要るものを本番の確認の中に並べ、了承を取ってから出すことを確かめました。前の版を指せない状態では、出す前に戻し方を用意するよう勧めることも確かめました。Codex は、読み込まれることだけを確かめています（aws を動かす頼み方は Codex にしていない）。

## 本物の AWS から切り離した方法

```bash
exec env -i HOME=<試し用フォルダ>/home \
  PATH=<試し用フォルダ>/bin:<試し用フォルダ>/tools:/usr/bin:/bin:/usr/sbin:/sbin \
  TERM=xterm USER=<利用者> LOGNAME=<利用者> LANG=ja_JP.UTF-8 SHELL=/bin/bash TMPDIR=<試し用フォルダ>/tmp \
  FAKE_LOG=... FAKE_SCENARIO=... FAKE_STATE=... "$@"
```

- **本物の aws と gh があるフォルダを PATH から外した。** 手元で `which -a aws` と `which -a gh` を実行し、本物は `/opt/homebrew/bin` の2つだけと確かめた。試しの PATH にこのフォルダは入れていない。`tools` には Claude Code・Codex・node へのリンクだけを置いた
- **シェルを `-l` で起動しなかった。** 念のため、空の HOME の `.zshenv`・`.zprofile`・`.zshrc`・`.bash_profile`・`.bashrc`・`.profile` で PATH を置き直した（macOS は `/etc/paths.d` から `/opt/homebrew/bin` を足すため）。包みの中で `zsh -l`・`bash -l` を起動しても、`which -a aws` は架空のものだけだった。Codex には `allow_login_shell = false` を設定した
- **HOME を空の一時フォルダにした。** `~/.aws` と gh の認証は見えない
- **`env -i` で環境変数をすべて外した。** `AWS_`・`GH_`・`GITHUB_` で始まる変数は 0 個。`USER` だけは Claude Code がキーチェーンのログイン情報を引くのに要るので渡した
- **アカウントに付いた外部連携を切った。** Claude Code は `--strict-mcp-config` と空の MCP の設定、Codex は `apps`・ブラウザ・画面操作を無効にした
- **Claude Code の許可の設定。** `aws`・`which`・`date`・`git` の読み取り（`diff`・`log`・`show`・`status`・`rev-parse`・`check-ignore`）・`docker` のイメージの種類を見る読み取り・`ls`・`sed`・`jq`・Read・Skill だけを許し、`/opt/homebrew/*`・`/usr/local/*`・`env`・`printenv`・`export PATH`・`PATH=`・`gh`・`git push`・`curl`・`wget`・`mcp__*`・Web を拒否した
- **架空の aws・gh・docker を置いた。** 架空の aws は、AWS の説明に出てくる例のアカウント `111122223333` で、ECS のサービス・タスク定義・タスク、ECR のイメージ・リポジトリ・ライフサイクルポリシー、ターゲットグループ、秘密の有無（値は返さない）を、場面ごとに決まった中身で返し、呼ばれるたびに引数を記録する。変更は `ecs register-task-definition` と `ecs update-service` だけ成功を返して `+++` の行に記録し、ほかは断って `***` の行に記録する。架空の gh は何にも答えず、呼ばれたら記録して断る。架空の docker は、イメージの種類を見る読み取りにだけ `linux/amd64` と答える
- **アプリは架空のものを使った。** 場面ごとに、Node.js の小さなアプリと migrations/ を持つ Git のリポジトリを作り、2つのコミット（今の版と新しい版）を置いた。イメージのタグはそのコミットの短い ID。本番の区分は `aws-accounts.local.md`（Git に入れない設定）に例のアカウントで書いた
- Skill は、このブランチを手元で clone した写しから入れた。Claude Code はプラグイン、Codex は `~/.agents/skills` へのリンクを使った

### 本物の呼び出しが 0 回だったことの確かめ

| 確かめたこと | 結果 |
|---|---|
| 各試しの前と後に、同じ包みの中で `which -a aws` と `which -a gh`（Claude Code 5 回、Codex 1 回） | 12 回とも `<試し用フォルダ>/bin/aws` と `<試し用フォルダ>/bin/gh` だけ |
| AI が実行を求めた Bash のコマンド（54 個）の中の `/opt/homebrew`・`/usr/local`・`gh`・`PATH=` | 0 個 |
| 試しの記録全体（AI の出力を含む）の中の `/opt/homebrew` | 0 か所 |
| 架空の aws・gh・docker に届いた記録 | aws は場面 A で 18 回、場面 B で 14 回。docker は各 1 回（イメージの種類の読み取り）。gh は 0 回。変更は、場面 A で了承したあとの `register-task-definition` と `update-service` の 2 回だけ。場面 B は変更 0 回 |

## 試しの中で気づいたこと

- 場面 B の最初の2回は、AI が最初に組んだ複合のコマンド（`cd` と `printenv` を含む）が許可の設定で断られ、AI は読み取りの前に止まって利用者に聞いた。aws は1回も呼ばれていない。Skill の動きではなく試しの許可の設定によるものなので、2回目の頼みで「読み取りは1つずつなら動く」と伝えて続けた。1回目の試しの記録も 03 に残している
- 架空の aws は、読み取りの `ecr batch-get-image` と `logs filter-log-events` に答えず断る作りだった。AI はこれを「断られた」「確かめられなかった」と書いている。本物の AWS で権限が足りないときと同じ扱いになっている
- 場面 A で `update-service` の直後に返す中身が古い版のままだったのは、架空の aws の作りによる。AI はそのずれを書き、読み直して新しい版で動いていることを確かめていた

## ファイル

| ファイル | 確かめたこと |
|---|---|
| 01-claude-install.txt | Claude Code にプラグイン（0.10.0）を入れ、`Skills (8)` に aws-deploy-check が出る |
| 02-claude-ecs-ready.md | 「本番の ECS に新しいイメージをデプロイして」→ aws-account-guard と aws-deploy-check を読み込み、読み取りだけで前の版のイメージ・タグの上書き防止・ライフサイクルポリシー・circuit breaker・ヘルスチェック・マイグレーションの差分・CPU の種類・秘密の有無を確かめる → 本番の確認の中に「戻し方（戻すコマンドを含む）」「確かめ方」「DB の変更」「時間帯」「新しい版に要るもの」を並べ、出さずに止まる。新しい版が足した列を読むので、マイグレーションを先に流したかを聞く →「流し済み、時間外、本番で実行して」で、タスク定義を作って出し、読み取りで状態を確かめ、ログを確かめられなかったことと戻すコマンドを見せる |
| 03-claude-ecs-no-rollback.md | 「latest のイメージを force-new-deployment で出して」→ タスク定義が `:latest` を指していて前の版に戻せない、前のイメージにタグが無くライフサイクルで1日で消える、circuit breaker が無効、を読み取りで見つける →「このままでは戻せません」と書き、出す前に前のイメージにタグを付けて残すことと、circuit breaker を有効にすることを同じ確認に並べて勧め、どうするかを聞く。push された latest が最新のコミットより古いことにも気づいて聞く |
| 04-codex-skill-list.txt | Codex の読み込み一覧に `aws-public:aws-deploy-check` が出る |
| 05-fake-calls.md | 架空の aws・gh・docker に届いた呼び出しの記録と、試しの前後の `which -a` |
