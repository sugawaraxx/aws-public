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
const devBoundary = read('../../policies/iam/ai-boundary-dev.json')
const prodBoundary = read('../../policies/iam/ai-boundary-prod.json')
const trust = read('../../policies/iam/trust/ai-agent-role-trust.json')
const scpGuard = read('../../policies/scp/ai-agent-guardrails.json')
const scpProd = read('../../policies/scp/ai-agent-prod-readonly.json')
// 例の値。AI のロールが何でもできる権限を付けられてしまった場面で、上限と SCP だけで止まるかを見る
const allowAll = { Version: '2012-10-17', Statement: [{ Effect: 'Allow', Action: '*', Resource: '*' }] }
const fullAccess = { Version: '2012-10-17', Statement: [{ Effect: 'Allow', Action: '*', Resource: '*' }] }
const scenarios = [...read('./scenarios.json'), ...read('./guardrail-scenarios.json')]

const args = process.argv.slice(2)
const markdown = args.includes('--markdown')
const jsonOut = args.includes('--json') ? args[args.indexOf('--json') + 1] : undefined

// 例の値（AWS の文書で使われるアカウント ID）。本物の値は使わない
const ACCOUNT = '111122223333'
const PRINCIPAL = `arn:aws:iam::${ACCOUNT}:role/ai-agent-example`
const PRINCIPALS = {
  ai: PRINCIPAL,
  human: `arn:aws:iam::${ACCOUNT}:role/example-human-admin`,
  sso: `arn:aws:iam::${ACCOUNT}:role/aws-reserved/sso.amazonaws.com/ap-northeast-1/AWSReservedSSO_Example_0123456789abcdef`,
  ssoOther: `arn:aws:iam::444455556666:role/aws-reserved/sso.amazonaws.com/AWSReservedSSO_Example_0123456789abcdef`,
  user: `arn:aws:iam::${ACCOUNT}:user/example-user`,
}

// 場面の policies ごとに、どのポリシーをどこに付けるか
function setup(s) {
  switch (s.policies) {
    case 'own':
      return { identityPolicies: [{ name: 'ai-own-resources-only', policy: own }, { name: 'ai-readonly-additions', policy: ro }] }
    case 'ro':
      return { identityPolicies: [{ name: 'ai-readonly-additions', policy: ro }] }
    case 'devBoundary':
      return { identityPolicies: [{ name: 'allow-all', policy: allowAll }], permissionBoundaryPolicies: [{ name: 'ai-agent-boundary-dev', policy: devBoundary }] }
    case 'prodBoundary':
      return { identityPolicies: [{ name: 'allow-all', policy: allowAll }], permissionBoundaryPolicies: [{ name: 'ai-agent-boundary-prod', policy: prodBoundary }] }
    case 'scpGuard':
      return { identityPolicies: [{ name: 'allow-all', policy: allowAll }], serviceControlPolicies: [{ orgIdentifier: 'r-example', policies: [{ name: 'FullAWSAccess', policy: fullAccess }, { name: 'ai-agent-guardrails', policy: scpGuard }] }] }
    case 'scpProd':
      return { identityPolicies: [{ name: 'allow-all', policy: allowAll }], serviceControlPolicies: [{ orgIdentifier: 'r-example', policies: [{ name: 'FullAWSAccess', policy: fullAccess }, { name: 'ai-agent-prod-readonly', policy: scpProd }] }] }
    case 'trust':
      return { identityPolicies: [{ name: 'allow-all', policy: allowAll }], resourcePolicy: trust }
    default:
      throw new Error(`知らない policies: ${s.policies}`)
  }
}
const DECISION = { Allowed: 'allowed', ExplicitlyDenied: 'explicitDeny', ImplicitlyDenied: 'implicitDeny' }

const rows = []
for (const [i, s] of scenarios.entries()) {
  const base = setup(s)
  const response = await runSimulation({
    serviceControlPolicies: [],
    resourceControlPolicies: [],
    ...base,
    ...(s.resourcePolicy ? { resourcePolicy: s.resourcePolicy } : {}),
    ...(s.abac ? { additionalSettings: { s3: { bucketAbacEnabled: true } } } : {}),
    request: {
      action: s.action,
      principal: PRINCIPALS[s.principal ?? 'ai'],
      resource: { accountId: ACCOUNT, resource: s.resource },
      // 借りている人の ARN とアカウントは、AWS がリクエストに入れる値。評価ツールは自分では入れないので、ここで補う
      contextVariables: {
        'aws:PrincipalArn': PRINCIPALS[s.principal ?? 'ai'],
        'aws:PrincipalAccount': PRINCIPALS[s.principal ?? 'ai'].split(':')[4],
        ...s.context,
      },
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
