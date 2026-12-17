import { useState, type ReactNode } from 'react'
import { LegalEvidence } from './LegalEvidence'
import { getHighlights, SEVERITIES, SEVERITY_VI, STAGES, type Finding, type Run } from './workflow'

const GROUNDING_ISSUES = {
  instrument_absent: 'Văn bản được tham chiếu chưa có trong kho pháp luật.',
  article_absent: 'Điều được tham chiếu chưa có trong kho pháp luật.',
  source_verification_excluded: 'Đoạn tìm được chưa đạt yêu cầu xác minh nguồn.',
  no_passage_retrieved: 'Chưa truy xuất được đoạn pháp luật liên quan.',
  no_applicable_passage_selected: 'Chưa chọn được đoạn phù hợp.',
  invalid_model_reference: 'Đã loại tham chiếu do mô hình đưa ra ngoài tập ứng viên.',
} as const

function focusEvidence(id: string) {
  const element = document.getElementById(id)
  element?.focus({ preventScroll: true })
  element?.scrollIntoView({ block: 'center' })
}

function FindingCard({ finding, index, selected, openEvidence }: {
  finding: Finding; index: number; selected: boolean; openEvidence?: () => void
}) {
  const risks = finding.risks ?? []
  const parties = [...new Set(risks.map(risk => risk.party === 'A' ? 'Bên cho thuê' :
    risk.party === 'B' ? 'Bên thuê' : '').filter(Boolean))]
  return <article id={`finding-${index}`} tabIndex={-1} aria-labelledby={`risk-${index}`}
    className={`finding ${finding.severity || ''} ${selected ? 'selected' : ''}`}>
    <div className="chips">
      {finding.severity && <span className={`severity ${finding.severity}`}>{SEVERITY_VI[finding.severity] ?? finding.severity}</span>}
      {finding.clause && <span className="chip">{finding.clause}</span>}
      {parties.length > 0 && <span className="chip">Rủi ro cho: {parties.join(', ')}</span>}
      {(finding.codes ?? []).map(code => <span className="chip" key={code}>{code}</span>)}
    </div>
    <h3 className="risk-name" id={`risk-${index}`}>{risks.map(risk => risk.name).filter(Boolean).join(' · ') || 'Rủi ro cần kiểm tra'}</h3>
    <h4>Trích đoạn hợp đồng</h4>
    {finding.quote && <blockquote>“{finding.quote}”</blockquote>}
    {openEvidence
      ? <button className="text-action" type="button" aria-controls={`evidence-${index}`} onClick={openEvidence}>Xem vị trí trong hợp đồng</button>
      : <p className="muted">{finding.kind === 'present'
        ? 'Không xác định được vị trí chính xác của trích đoạn trong văn bản.'
        : 'Không có trích đoạn tương ứng. Hãy kiểm tra cả nội dung diễn đạt khác và phụ lục.'}</p>}
    <h4>Căn cứ pháp luật</h4>
    <LegalEvidence passages={finding.basis} />
    {!finding.basis?.length && finding.grounding_issues?.map(issue =>
      Object.hasOwn(GROUNDING_ISSUES, issue) && <p className="muted" key={issue}>
        {GROUNDING_ISSUES[issue as keyof typeof GROUNDING_ISSUES]}
      </p>)}
    <h4>Giải thích của AI</h4>
    {finding.explanation?.summary
      ? <p>{finding.explanation.summary}</p>
      : <p className="muted">Chưa có lời giải thích tự động cho mục này.</p>}
    {finding.explanation?.recommendation && <><h4>Khuyến nghị của AI</h4><p>{finding.explanation.recommendation}</p></>}
  </article>
}

export function Results({ run }: { run: Run }) {
  const [selected, setSelected] = useState<number | null>(null)
  const items = run.items ?? []
  const completion = run.completion
  const ordered = items.map((item, index) => ({ item, index })).sort((a, b) =>
    (a.item.severity ? SEVERITIES.indexOf(a.item.severity) : SEVERITIES.length) -
    (b.item.severity ? SEVERITIES.indexOf(b.item.severity) : SEVERITIES.length))
  const present = ordered.filter(({ item }) => item.kind === 'present')
  const missing = ordered.filter(({ item }) => item.kind === 'missing')
  const text = run.document?.text ?? ''
  const highlights = getHighlights(text, items)
  const targets = new Set(highlights.map(({ index }) => index))
  const parts: ReactNode[] = []
  let cursor = 0
  for (const { start, end, item, index } of highlights) {
    parts.push(text.slice(cursor, start))
    parts.push(<mark key={index} className={`highlight ${item.severity || ''}`}>
      <button id={`evidence-${index}`} type="button" title="Xem rủi ro tương ứng" aria-controls={`finding-${index}`}
        onClick={() => { setSelected(index); focusEvidence(`finding-${index}`) }}>
        {text.slice(start, end)}
      </button>
    </mark>)
    cursor = end
  }
  parts.push(text.slice(cursor))
  const warningStages = STAGES.filter(([stage]) => run.warnings?.some(warning => warning.stage === stage))
  const cards = (findings: typeof ordered) => findings.map(({ item, index }) =>
    <FindingCard key={index} finding={item} index={index} selected={selected === index}
      openEvidence={targets.has(index) ? () => { setSelected(index); focusEvidence(`evidence-${index}`) } : undefined} />)
  return <section className="results" aria-label="Kết quả phân tích">
    {completion?.partial && <div className="panel warnings" role="status">
      <strong>Kết quả phân tích chưa đầy đủ.</strong>
      {completion.detection_incomplete && <p>Một phần phát hiện rủi ro chưa hoàn tất.</p>}
      {completion.missing_verified_support > 0 &&
        <p>{completion.missing_verified_support}/{items.length} mục chưa có căn cứ pháp luật đã xác minh.</p>}
      {completion.missing_explanations > 0 &&
        <p>{completion.missing_explanations}/{items.length} mục chưa có giải thích tự động.</p>}
      {completion.explanation_admission_denied > 0 &&
        <p>Giới hạn gọi mô hình khiến {completion.explanation_admission_denied} mục không được gửi để giải thích.</p>}
    </div>}
    <div className="stats">
      <div><strong>{present.length}</strong><span>Điều khoản có rủi ro</span></div>
      <div><strong>{missing.length}</strong><span>Nội dung có thể còn thiếu</span></div>
      {SEVERITIES.map(severity => {
        const count = items.filter(item => item.severity === severity).length
        return count > 0 ? <div key={severity}><strong>{count}</strong><span>{SEVERITY_VI[severity]}</span></div> : null
      })}
    </div>
    {!!run.warnings?.length && <p className="panel warnings" role="status">
      Có {run.warnings.length} cảnh báo{warningStages.length ? ` ở bước ${warningStages.map(([, label]) => label.toLowerCase()).join(', ')}` : ' trong phiên phân tích'}.
      Hãy kiểm tra trích đoạn, căn cứ và phần giải thích của từng mục.
    </p>}
    <div className="result-grid">
      <section className="panel source" aria-labelledby="contract-heading" tabIndex={text ? 0 : undefined}>
        <h2 id="contract-heading">Văn bản hợp đồng</h2>
        {text ? <>
          {!!highlights.length && <p className="muted">Chọn đoạn đánh dấu để xem rủi ro tương ứng.</p>}
          <div className="contract-text">{parts}</div>
        </> : <p>Không có văn bản trích xuất để hiển thị.</p>}
      </section>
      <section className="findings" aria-label="Danh sách rủi ro">
        <h2>Điều khoản có rủi ro</h2>
        {present.length ? cards(present) : <p className="panel muted">Không phát hiện điều khoản rủi ro trong phạm vi phân tích.</p>}
        <h2 className="missing-title">Nội dung có thể còn thiếu</h2>
        {missing.length ? cards(missing) : <p className="panel muted">Không phát hiện mục nào.</p>}
      </section>
    </div>
  </section>
}
