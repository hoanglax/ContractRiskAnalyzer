export type Evidence = {
  label?: string
  text?: string
  chunk_id?: number
  provenance?: {
    status?: string
    document_number?: string
    version?: string
    official_url?: string
    effective_from?: string
    effective_until?: string
  } | null
}

export function LegalEvidence({ passages = [] }: { passages?: Evidence[] }) {
  const verified = passages.filter(({ provenance, label, text }) => {
    if (provenance?.status !== 'text_verified' || !label || !text || !provenance.document_number || !provenance.version) return false
    try {
      const url = new URL(provenance.official_url ?? '')
      return url.protocol === 'https:' && !url.username && !url.password &&
        ['vbpl.vn', 'vanban.chinhphu.vn', 'datafiles.chinhphu.vn'].includes(url.host)
    } catch {
      return false
    }
  })
  if (!verified.length) {
    return <p className="muted">Chưa có trích đoạn pháp luật được đối chiếu nguồn chính thức cho mục này.</p>
  }
  return <>
    <p className="muted">Đã đối chiếu văn bản nguồn. Việc áp dụng cho hợp đồng này cần được kiểm tra riêng.</p>
    {verified.map(({ label, text, provenance, chunk_id }) =>
      <details key={chunk_id} className="basis">
        <summary>{label}</summary>
        <p>{text}</p>
        <p>{provenance?.document_number} · {provenance?.version}
          {provenance?.effective_from && ` · Hiệu lực từ ${provenance.effective_from}`}
          {provenance?.effective_until ? ` · Thay thế từ ${provenance.effective_until}` : ''}</p>
        <a href={provenance?.official_url} target="_blank" rel="noreferrer">Văn bản chính thức</a>
      </details>)}
  </>
}
