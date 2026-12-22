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

function isVerified(provenance?: Evidence['provenance']): boolean {
  if (provenance?.status !== 'text_verified' || !provenance.document_number || !provenance.version) return false
  try {
    const url = new URL(provenance.official_url ?? '')
    return url.protocol === 'https:' && !url.username && !url.password &&
      ['vbpl.vn', 'vanban.chinhphu.vn', 'datafiles.chinhphu.vn'].includes(url.host)
  } catch {
    return false
  }
}

export function LegalEvidence({ passages = [] }: { passages?: Evidence[] }) {
  const valid = passages.filter(({ label, text }) => Boolean(label && text))
  if (!valid.length) {
    return <p className="muted">Chưa có căn cứ pháp luật trong kho văn bản cho mục này.</p>
  }
  return <>
    <p className="muted">Trích đoạn từ kho văn bản pháp luật. Việc áp dụng cho hợp đồng này cần được kiểm tra riêng.</p>
    {valid.map(({ label, text, provenance, chunk_id }, index) => {
      const verified = isVerified(provenance)
      return <details key={chunk_id ?? index} className="basis">
        <summary>{label}</summary>
        <p>{text}</p>
        {verified && <>
          <p>{provenance?.document_number} · {provenance?.version}
            {provenance?.effective_from && ` · Hiệu lực từ ${provenance.effective_from}`}
            {provenance?.effective_until ? ` · Thay thế từ ${provenance.effective_until}` : ''}</p>
          <a href={provenance?.official_url} target="_blank" rel="noreferrer">Văn bản chính thức</a>
        </>}
      </details>
    })}
  </>
}
