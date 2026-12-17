// policies/iam/ の雛形を、手元の IAM 評価ツール（@actsecurity/iam-simulate）で場面ごとに判定する。
// AWS のアカウントには接続しない。認証情報も読まない。
//
//   cd tests/iam_simulate && npm ci --ignore-scripts && node simulate.mjs [--markdown] [--json <出力先>]
//
// 期待と違う判定が1つでもあれば、終了コード 1 で終わる。
import { runSimulation } from '@actsecurity/iam-simulate'
import { readFileSync, writeFileSync } from 'node:fs'

const here = new URL('.', import.meta.url)
const read = (rel) => JSON.parse(readFileSync(new URL(rel, here), 'utf8'))
const own = read('../../policies/iam/ai-own-resources-only.json')
const ro = read('../../policies/iam/ai-readonly-additions.json')
const scenarios = read('./scenarios.json')

const args = process.argv.slice(2)
const markdown = args.includes('--markdown')
const jsonOut = args.includes('--json') ? args[args.indexOf('--json') + 1] : undefined

// 例の値（AWS の文書で使われるアカウント ID）。本物の値は使わない
const ACCOUNT = '111122223333'
const PRINCIPAL = `arn:aws:iam::${ACCOUNT}:role/ai-agent-example`
const DECISION = { Allowed: 'allowed', ExplicitlyDenied: 'explicitDeny', ImplicitlyDenied: 'implicitDeny' }

const rows = []
for (const [i, s] of scenarios.entries()) {
  const identityPolicies = s.policies === 'own'
    ? [{ name: 'ai-own-resources-only', policy: own }, { name: 'ai-readonly-additions', policy: ro }]
    : [{ name: 'ai-readonly-additions', policy: ro }]
  const response = await runSimulation({
    identityPolicies,
    serviceControlPolicies: [],
    resourceControlPolicies: [],
    ...(s.resourcePolicy ? { resourcePolicy: s.resourcePolicy } : {}),
    ...(s.abac ? { additionalSettings: { s3: { bucketAbacEnabled: true } } } : {}),
    request: {
      action: s.action,
      principal: PRINCIPAL,
      resource: { accountId: ACCOUNT, resource: s.resource },
      contextVariables: s.context,
    },
  }, {})
  const result = response.resultType === 'error'
    ? `error: ${JSON.stringify(response.errors)}`
    : DECISION[response.overallResult] ?? response.overallResult
  rows.push({ no: i + 1, ...s, result, matched: result === s.expected, response })
}

const cond = (s) => [
  ...Object.entries(s.context).map(([k, v]) => `${k}=${Array.isArray(v) ? `[${v.join(',')}]` : v}`),
  ...(s.abac ? ['S3 ABAC 有効'] : []),
  ...(s.resourcePolicy ? ['既定のキーポリシー'] : []),
].join('<br>') || '—'

if (markdown) {
  console.log('| # | 分類 | 場面 | 操作 | 対象 | 条件 | 期待 | 結果 |')
  console.log('|---|---|---|---|---|---|---|---|')
  for (const r of rows) {
    console.log(`| ${r.no} | ${r.group} | ${r.scenario} | \`${r.action}\` | \`${r.resource}\` | ${cond(r)} | ${r.expected} | ${r.matched ? '' : '**違う** '}${r.result} |`)
  }
} else {
  for (const r of rows) {
    console.log(`#${String(r.no).padStart(2, '0')} ${r.matched ? 'OK' : 'NG'} ${r.result.padEnd(12)} 期待=${r.expected.padEnd(12)} ${r.group} / ${r.scenario}`)
  }
}
const ok = rows.filter((r) => r.matched).length
console.log(`\n${ok}/${rows.length} が期待どおり`)
if (jsonOut) writeFileSync(jsonOut, JSON.stringify(rows, null, 1) + '\n')
process.exit(ok === rows.length ? 0 : 1)
