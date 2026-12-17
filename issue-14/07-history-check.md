# アカウント ID がシェルの履歴に残るかの確かめ（aws-account-guard の直しの前に行った）

空の一時フォルダを HOME にし、`env -i` で環境変数を外して、架空の aws（例のアカウント ID `111122223333` を返すだけ）を置いた。zsh（`zsh -f -i`）と bash（`bash --norc --noprofile -i`）を対話の形で起動し、次の4行を流して、履歴のファイル（`HISTFILE`）に残ったものを見た。

```
cd ~
aws sts get-caller-identity --query "Account=='111122223333'" --output text
acct=$(aws sts get-caller-identity --query Account --output text); [ "$acct" = "$(sed -n 's/^| 本番 | \([0-9]*\) |$/\1/p' aws-accounts.local.md)" ] && echo 本番
aws sts get-caller-identity --query Account --output text | grep -qwFf - aws-accounts.local.md && echo 表にある
```

## 結果

| シェル | 12桁を直接書いた行 | `$(...)` で受けた行 | パイプで `grep -f -` に渡した行 |
|---|---|---|---|
| zsh | 履歴に12桁が残った | 履歴には `$(aws sts …)` の文字のまま残り、12桁は無い | 12桁は無い |
| bash | 履歴に12桁が残った | 同上 | 12桁は無い |

履歴のファイルで12桁を含む行の数は、zsh・bash とも1行（直接書いた行）だけだった。

別に、`perl -e 'sleep 2' 111122223333` を動かしているあいだに `ps -axo args=` を見ると、12桁が出た（引数に書いた値はプロセスの一覧に出る）。

aws-account-guard に足した形は、上の表の「パイプで `grep -f -` に渡した行」と同じ。架空の aws で、本番の ID を返すときは区分（本番）だけが出て、表に無い ID を返すときは何も出ないことを確かめた。

Claude Code が動かしたコマンドは、シェルの履歴ではなく会話の記録（`~/.claude/projects/` の jsonl）に残る。この試しの会話の記録にも、AI が動かした `restore-db-instance-to-point-in-time` のコマンドの行がそのまま入っていた。
