# aws-public

Agent Skills that keep Claude Code and Codex from causing AWS accidents: surprise bills, forgotten resources, changes in the wrong account or region, and risky permissions.

Claude Code や Codex に AWS を操作させるときの事故（思わぬ料金・消し忘れ・本番やほかのアカウントでの実行・危ない権限）を防ぐ Skill 集です。AI がリソースを作る前に料金を調べて見積もりを見せる、変更の前にどのアカウント・リージョンにつながっているかを確かめる、といった手順を決めます。

## 含まれる Skill

| Skill | 何をするか |
|---|---|
| `aws-cost-guard` | リソースを作る・大きくする・有料の機能を有効にする前に、公式の料金情報で見積もりを出し、了承を得てから実行します。止め忘れたときにかかり続ける費用と、片付けのコマンドも示します |
| `aws-account-guard` | AWS に変更を加える前に、つながっているアカウント（ID は末尾4桁だけ）・別名・プロファイル・リージョン・ログインの種類を確かめて見せます。本番なら変更のたびに了承を取り、認証情報が無いときやリージョンのずれを見つけたときは止まって聞きます |

中身は `skills/<Skill 名>/SKILL.md` にあります（[aws-cost-guard](skills/aws-cost-guard/SKILL.md)・[aws-account-guard](skills/aws-account-guard/SKILL.md)）。

## インストール

### Claude Code

ターミナルで次の2行を実行します。

```bash
claude plugin marketplace add sugawaraxx/aws-public
claude plugin install aws-public@sugawaraxx-aws-public
```

Claude Code の会話の中からは、次の1行でもインストールできます（Claude Code 2.1.275 以降）。

```
/plugin install aws-public --marketplace sugawaraxx/aws-public
```

### Codex

リポジトリを clone し、使う Skill のフォルダを `~/.agents/skills/` にシンボリックリンクで置きます。

```bash
git clone https://github.com/sugawaraxx/aws-public.git ~/aws-public
mkdir -p ~/.agents/skills
ln -s ~/aws-public/skills/aws-cost-guard ~/.agents/skills/aws-cost-guard
ln -s ~/aws-public/skills/aws-account-guard ~/.agents/skills/aws-account-guard
```

確認の方法・アップデート・アンインストールは [docs/導入手順.md](docs/導入手順.md) にあります。

## 使ってよい条件

- MIT License です。社内・社外を問わず、利用・改変・再配布できます
- この Skill は AI への指示です。料金の発生や本番の変更を確実に止める仕組みではありません。AWS Budgets の通知や IAM の権限の絞り込みと一緒に使ってください
- 見積もりは AWS の公式の料金情報に基づきますが、実際の請求額と一致することは保証しません
- 特定の組織の情報（社名・アカウント ID・社内ルール）は含めていません。組織の決まりを足すときは、フォークして各自で追記してください
