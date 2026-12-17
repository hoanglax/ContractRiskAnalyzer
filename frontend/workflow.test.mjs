import assert from 'node:assert/strict'
import test from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

const vite = await createServer({ server: { middlewareMode: true, ws: false }, appType: 'custom' })
const workflow = await vite.ssrLoadModule('/src/workflow.ts')
const { Results } = await vite.ssrLoadModule('/src/Results.tsx')
const limit = 10485760
const processing = { providers: [{ name: 'Fixture', external: true }], upload_max_bytes: limit, available: true }

test.after(() => vite.close())

test('validates file types and byte boundaries locally', () => {
  for (const name of ['lease.TXT', 'lease.doc', 'lease.docx', 'lease.pdf']) {
    assert.equal(workflow.fileProblem({ name, size: limit }, limit), '')
  }
  assert.match(workflow.fileProblem({ name: 'lease.txt', size: limit + 1 }, limit), /10 MiB/)
  assert.match(workflow.fileProblem({ name: 'lease.txt', size: 0 }, limit), /rỗng/)
  assert.match(workflow.fileProblem({ name: 'lease.pdf.png', size: 10 }, limit), /TXT/)
})

test('starts upload only for supported acknowledged files and never retries errors', async context => {
  const calls = []
  let fail = false
  context.mock.method(globalThis, 'fetch', async (path, options) => {
    calls.push({ path, options })
    if (fail) throw new TypeError('PRIVATE_PROFILE_PATH')
    return Response.json({ id: '0123456789ab', status: 'queued' }, { status: 201 })
  })
  const file = new File(['Nội dung thử.'], 'lease.txt')
  await assert.rejects(workflow.uploadContract(file, processing, false), { status: 409 })
  await assert.rejects(workflow.uploadContract(file, { ...processing, available: false }, true), { status: 503 })
  await assert.rejects(workflow.uploadContract(new File(['test'], 'lease.png'), processing, true), { status: 415 })
  assert.equal(calls.length, 0)
  assert.deepEqual(await workflow.uploadContract(file, processing, true), { id: '0123456789ab', status: 'queued' })
  assert.equal(calls[0].path, '/analyses')
  assert.equal(calls[0].options.headers['X-Contract-Processing'], 'external')
  assert.equal(calls[0].options.body.get('file').name, 'lease.txt')
  fail = true
  await assert.rejects(workflow.uploadContract(file, processing, true), error => {
    const value = workflow.uploadFailure(error, limit)
    assert.equal(value.uncertain, true)
    assert.doesNotMatch(value.message, /PRIVATE_PROFILE_PATH/)
    return true
  })
  assert.equal(calls.length, 2)
})

test('keeps missing run, interrupted run, delete conflict and confirmed deletion distinct', async context => {
  const status = [404, 200, 409, 204]
  const id = '0123456789ab'
  const fetch = context.mock.method(globalThis, 'fetch', async () => {
    const code = status.shift()
    return code === 204 ? new Response(null, { status: code }) : Response.json(
      code === 200 ? { id, status: 'failed', error: { code: 'interrupted' } } : { detail: 'internal path' }, { status: code },
    )
  })
  assert.equal(workflow.isRunId('..\\unknown'), false)
  await assert.rejects(workflow.getRun(id), { status: 404 })
  const run = await workflow.getRun(id)
  assert.equal(workflow.isTerminal(run.status), true)
  assert.match(workflow.analysisFailure(run.error.code), /gián đoạn/)
  assert.equal(await workflow.deleteAnalysis(id, () => false), false)
  assert.equal(fetch.mock.callCount(), 2)
  await assert.rejects(workflow.deleteAnalysis(id, () => true), { status: 409 })
  assert.equal(await workflow.deleteAnalysis(id, () => true), true)
})

test('renders exact Unicode evidence and discloses missing or inconsistent results', () => {
  const text = '🏠 Điều 3. Cọc được giữ.'
  const quote = 'Cọc được giữ.'
  const start = [...'🏠 Điều 3. '].length
  const items = [
    { kind: 'present', clause: 'Điều 3', codes: ['B-DEP-02'], severity: 'HIGH', quote,
      char_start: start, char_end: start + [...quote].length, risks: [{ name: 'Điều kiện giữ tiền cọc' }] },
    { kind: 'present', quote: 'Unmatched evidence', char_start: 0, char_end: 1 },
    { kind: 'present', quote: 'Extra offset', char_start: 0, char_end: 5000 },
  ]
  assert.deepEqual(workflow.getHighlights(text, items).map(evidence => text.slice(evidence.start, evidence.end)), [quote])
  const html = renderToStaticMarkup(createElement(Results, {
    run: { status: 'done', document: { text }, items, warnings: [{ stage: 'explain', message: 'internal path' }] },
  }))
  assert.match(html, /id="evidence-0"[^>]*>Cọc được giữ\./)
  assert.doesNotMatch(html, /id="evidence-[12]"|internal path/)
  assert.match(html, /Không xác định được vị trí chính xác/)
  assert.match(html, /Chưa có trích đoạn pháp luật/)
  assert.match(html, /Chưa có lời giải thích tự động/)
})
