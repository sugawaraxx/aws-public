// policies/github-oidc/ の信頼ポリシーを、手元の IAM 評価ツール（@actsecurity/iam-simulate）で場面ごとに判定する。
// AWS のアカウントにも GitHub にも接続しない。認証情報も読まない。
//
//   cd tests/iam_simulate && npm ci --ignore-scripts && node simulate_oidc.mjs [--markdown] [--json <出力先>]
//
// 例の値（<account-id> などの置き換え先）は、AWS と GitHub の説明に出てくる形の架空の値。
// 期待と違う判定が1つでもあれば、終了コード 1 で終わる。
import { runSimulation } from '@actsecurity/iam-simulate'
import { readFileSync, writeFileSync } from 'node:fs'

const here = new URL('.', import.meta.url)
const ACCOUNT = '111122223333'
const PLACEHOLDERS = {
  '<account-id>': ACCOUNT, '<owner>': 'example-org', '<repo>': 'example-repo',
  '<owner-id>': '123456', '<repo-id>': '789012',
}
const readPolicy = (file) => {
  let text = readFileSync(new URL(`../../policies/github-oidc/${file}`, here), 'utf8')
  for (const [k, v] of Object.entries(PLACEHOLDERS)) text = text.replaceAll(k, v)
  return JSON.parse(text)
}
const provider = (account) => `arn:aws:iam::${account}:oidc-provider/token.actions.githubusercontent.com`
const AUD = 'token.actions.githubusercontent.com:aud'
const SUB = 'token.actions.githubusercontent.com:sub'
// 危ない書き方・移るあいだの例は、ファイルに置かず、ここで組み立てる
const inlinePolicy = ({ op, value }) => {
  const cond = { StringEquals: { [AUD]: 'sts.amazonaws.com' } }
  cond[op] = { ...(cond[op] ?? {}), [SUB]: value }
  return {
    Version: '2012-10-17',
    Statement: [{ Effect: 'Allow', Principal: { Federated: provider(ACCOUNT) }, Action: 'sts:AssumeRoleWithWebIdentity', Condition: cond }],
  }
}

const scenarios = JSON.parse(readFileSync(new URL('./oidc-scenarios.json', here), 'utf8'))
const args = process.argv.slice(2)
const markdown = args.includes('--markdown')
const jsonOut = args.includes('--json') ? args[args.indexOf('--json') + 1] : undefined
const DECISION = { Allowed: 'allowed', ExplicitlyDenied: 'explicitDeny', ImplicitlyDenied: 'implicitDeny' }

const rows = []
for (const [i, s] of scenarios.entries()) {
  const trust = s.policy ? readPolicy(s.policy) : inlinePolicy(s.inlineSub)
  const response = await runSimulation({
    identityPolicies: [],
    serviceControlPolicies: [],
    resourceControlPolicies: [],
    resourcePolicy: trust,
    request: {
      action: 'sts:AssumeRoleWithWebIdentity',
      principal: provider(s.providerAccount ?? ACCOUNT),
      resource: { accountId: ACCOUNT, resource: `arn:aws:iam::${ACCOUNT}:role/example-deploy` },
      contextVariables: { [AUD]: s.aud ?? 'sts.amazonaws.com', [SUB]: s.sub },
    },
  }, {})
  const result = response.resultType === 'error'
    ? `error: ${JSON.stringify(response.errors)}`
    : DECISION[response.overallResult] ?? response.overallResult
  rows.push({ no: i + 1, ...s, result, matched: result === s.expected })
}

const policyLabel = (r) => r.policy ?? `${r.inlineSub.op} ${JSON.stringify(r.inlineSub.value)}`
const extra = (r) => [r.aud ? `aud=${r.aud}` : '', r.providerAccount ? `プロバイダーのアカウント=${r.providerAccount}` : ''].filter(Boolean).join('<br>') || '—'
if (markdown) {
  console.log('| # | 分類 | 場面 | 信頼ポリシー | トークンの sub | そのほか | 期待 | 結果 |')
  console.log('|---|---|---|---|---|---|---|---|')
  for (const r of rows) {
    console.log(`| ${r.no} | ${r.group} | ${r.scenario} | \`${policyLabel(r)}\` | \`${r.sub}\` | ${extra(r)} | ${r.expected} | ${r.matched ? '' : '**違う** '}${r.result} |`)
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
