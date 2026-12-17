import assert from 'node:assert/strict'
import test from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

test('legal evidence discloses missing and unverified sources and links verified text', async () => {
  const vite = await createServer({ server: { middlewareMode: true, ws: false }, appType: 'custom' })
  try {
    const { LegalEvidence } = await vite.ssrLoadModule('/src/LegalEvidence.tsx')
    const render = (passages) => renderToStaticMarkup(createElement(LegalEvidence, { passages }))
    const unsupported = { label: 'Điều giả', text: 'Unverified passage', provenance: { status: 'uncertain' } }
    assert.match(render([]), /Chưa có trích đoạn/)
    assert.match(render([unsupported]), /Chưa có trích đoạn/)
    assert.doesNotMatch(render([unsupported]), /Điều giả|Unverified passage/)
    const html = render([unsupported, {
      chunk_id: 838, label: 'Điều 328, khoản 2', text: 'Verified excerpt',
      provenance: {
        status: 'text_verified', document_number: '91/2015/QH13', version: 'Công báo',
        effective_from: '2017-01-01', official_url: 'https://vanban.chinhphu.vn/?docid=183188',
      },
    }])
    assert.match(html, /Điều 328, khoản 2/)
    assert.match(html, /91\/2015\/QH13/)
    assert.match(html, /https:\/\/vanban\.chinhphu\.vn/)
    assert.match(html, /áp dụng cho hợp đồng này cần được kiểm tra riêng/)
    assert.doesNotMatch(html, /Điều giả/)
  } finally {
    await vite.close()
  }
})
