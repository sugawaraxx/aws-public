# issue #9 の判定の出力

- ツール: `@actsecurity/iam-simulate` 0.1.216（依存: `@actsecurity/iam-data` 0.22.202612171、`@actsecurity/iam-policy` 0.1.128、`@actsecurity/iam-utils` 0.1.106）
- 実行: `tests/iam_simulate/` で `npm ci --ignore-scripts` のあと `node simulate.mjs`（コミット 4dc8b4d の時点）
- 実行の条件: HOME を空の一時フォルダに向け、AWS の認証の環境変数を外し、`aws` を呼ぶと記録して止める包みのスクリプトを PATH の先頭に置いた。実行中の `aws` の呼び出しは 0 回
- アカウント ID は例の値（111122223333）だけを使っている

| ファイル | 中身 |
|---|---|
| `run.txt` | 場面ごとの判定（89/89 が期待どおり） |
| `table.md` | 操作・対象・条件・期待・結果の表 |
| `results.json` | 場面ごとのツールの応答そのまま（判定の決め手になった文の説明を含む） |
