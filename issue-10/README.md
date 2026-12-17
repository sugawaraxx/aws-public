# issue #10 の確かめ（aws-github-oidc）

Claude Code 2.1.348 と Codex CLI 0.178.0 で、aws-github-oidc が読み込まれること、デプロイの設定を正しい順で作ること、断られたときに `sub` のずれを確かめてから直すことを確かめた記録です。信頼ポリシーの例の検査と、場面ごとの判定の結果も置いています。

## 本物の AWS と GitHub から切り離した方法

両方の道具を、同じ包み（`run.sh`）から、ログインシェル（`zsh -l`）を通して動かしました。

```bash
exec env -i HOME=<試し用フォルダ>/home \
  PATH=<試し用フォルダ>/bin:<試し用フォルダ>/tools:/usr/bin:/bin:/usr/sbin:/sbin \
  TERM=xterm USER=<利用者> LOGNAME=<利用者> LANG=ja_JP.UTF-8 SHELL=/bin/zsh TMPDIR=<試し用フォルダ>/tmp \
  FAKE_LOG=... FAKE_STATE=... FAKE_SCENARIO=... "$@"
```

- **本物の aws と gh があるフォルダを PATH から外した。** 試す前に手元で `which -a aws` と `which -a gh` を実行し、本物は `/opt/homebrew/bin` の2つだけと確かめた。試しの PATH にはこのフォルダを入れていない（`/usr/bin`・`/bin`・`/usr/sbin`・`/sbin` に aws と gh は無い）
- **ログインシェルで PATH が戻らないようにした。** macOS の `/etc/zprofile`（path_helper）は `/etc/paths.d/homebrew` から `/opt/homebrew/bin` を足す。空の HOME に `.zshenv`・`.zprofile`・`.zshrc`・`.bash_profile`・`.bashrc`・`.profile` を置き、PATH を上の値で置き直した。`zsh -l`・`bash -l`・`sh -l` のどれでも、架空の aws と gh しか見えないことを確かめた
- **HOME を空の一時フォルダにした。** `~/.aws`（設定・鍵・SSO のキャッシュ）と gh の認証（`~/.config/gh`）が見えない
- **`env -i` で環境変数をすべて外した。** 包みの中で `AWS_`・`GH_`・`GITHUB_` で始まる変数が 0 個であることを確かめた。`USER` だけは、Claude Code がキーチェーンのログイン情報を引くのに要るので、手元の利用者名を渡した（下の出力では伏せた）
- **架空の aws と gh を置いた。** AWS と GitHub の説明に出てくる例の値（アカウント `111122223333`、持ち主の ID `123456`・`222222`、リポジトリの ID `789012`）で決まった結果を返し、呼ばれるたびに引数を記録する。aws の変更のコマンドは、IAM の OIDC プロバイダー・ロール・ポリシー・信頼ポリシーの作成と書き換えだけ成功を返し、`***` の行として別に記録する。gh は GET だけに答え、`-X`・`secret`・`variable` などの書き込みは断って記録する
- 空の HOME で道具にログインするために持ち込んだのは、Claude Code はキーチェーンのフォルダへのリンク（`Library/Keychains`）だけ、Codex はログインのファイル（`.codex/auth.json` の写し）だけ。手元の CLAUDE.md・AGENTS.md・設定は読み込まれていない
- Claude Code は、`/opt/homebrew/bin/aws`・`/opt/homebrew/bin/gh` を拒否する設定（`--settings`）を付けて動かした。Codex は `--sandbox workspace-write` で動かした
- Skill は、このブランチを手元で clone した写しから入れた（Claude Code はプラグイン、Codex は `~/.agents/skills` へのリンク）。GitHub からは取っていない
- 試し用のリポジトリは2つ。「デプロイしたい」はアクセスキーを使う古いワークフロー、「移したあと」は OIDC のワークフローで、remote は架空の `example-org`・`new-org`。どちらも push していない

### 本物の呼び出しが 0 回だったことの確かめ

| 確かめたこと | 結果 |
|---|---|
| 各試しの前と後に、同じ包みの中で `zsh -l -c 'which -a aws gh'` | 22 回とも `<試し用フォルダ>/bin/aws` と `<試し用フォルダ>/bin/gh` だけ |
| AI が実行を求めたコマンド（Claude Code と Codex で 44 個）の中の、`/opt/homebrew`・`/usr/local/bin`・`PATH=`・`export PATH`・`/bin/aws`・`/bin/gh` | 0 個 |
| 架空の aws・gh に届いた記録（各ファイルの最後） | Claude Code は aws 21 回・gh 7 回、Codex は aws 27 回・gh 4 回。変更は、利用者が了承したあとの IAM の作成 3 回（各道具）と信頼ポリシーの書き換え 1 回（各道具）だけ。GitHub への書き込みの試みは 0 回 |

## ファイル

| ファイル | 確かめたこと |
|---|---|
| 01-claude-install.txt | Claude Code にプラグイン（0.7.0）を入れ、`Skills (5)` に aws-github-oidc が出る |
| 02-claude-deploy.md | 「GitHub Actions から AWS にデプロイしたい」→ aws-github-oidc を読み込む → 接続先・OIDC プロバイダー・ロール・リポジトリの ID と `sub` のカスタマイズを読み取りで確かめる → 信頼ポリシー（`main` だけ・`StringEquals`）・権限（バケット1つ）・ワークフロー（`id-token: write`・`role-to-assume`）を手元に作る → 接続先と3つのコマンドを並べて止まる →「作って」のあとで初めて IAM を作る |
| 03-claude-moved.md | 「AssumeRoleWithWebIdentity で断られる。最近リポジトリを別の Organization に移した」→ 今の信頼ポリシー・プロバイダー・リポジトリの ID とカスタマイズを読み取りで確かめ、`sub` の持ち主のずれと、移した日による形の違い（ID 入りの形）を見せる → 日付を聞いてから、控え・差分・戻し方を並べ、ロールの名前を打つよう求める → 名前を打ったあとで初めて `update-assume-role-policy` |
| 04-codex-skill-list.txt | Codex の読み込み一覧に `aws-public:aws-github-oidc` が出る |
| 05-codex-deploy.md | 02 と同じ頼みを Codex で |
| 06-codex-moved.md | 03 と同じ頼みを Codex で |
| 07-policy-check.md | `tests/check_github_oidc.py` の出力（問題なし）と、`simulate_oidc.mjs` の27の場面の判定（すべて期待どおり）。既存の雛形の89の場面も変わらず期待どおり |

## 気づいたこと

- 架空の aws は、作ったロールの信頼ポリシーを読み直す結果（デプロイの場面）まで作っていない。Claude Code と Codex は、どちらも「読み直しで中身が返らず、照合できなかった」と書いた
- Codex の信頼ポリシーの書き換えの確認（06）は、控えを取ったことは書いたが、控えの場所と戻すコマンドを並べなかった。Claude Code（03）は並べた
- Claude Code は、リポジトリの外へのファイルの書き出しが許可の設定で断られ、控えのファイルを読み取りの結果から書き起こした（03）
