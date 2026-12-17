import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Results } from './Results'
import {
  analysisFailure, deleteAnalysis, fileProblem, formatLimit, getProcessing, getRun,
  isActive, isRunId, isTerminal, RequestError, STAGES, uploadContract, uploadFailure,
  type Processing, type Run,
} from './workflow'
import './App.css'

type Lookup = 'idle' | 'loading' | 'ready' | 'missing' | 'retry'
type Pending = 'upload' | 'delete' | null

function setLocation(id?: string) {
  const url = new URL(window.location.href)
  if (id) url.searchParams.set('id', id)
  else url.searchParams.delete('id')
  window.history.replaceState(null, '', url)
}

function App() {
  const [runId, setRunId] = useState(() => new URLSearchParams(window.location.search).get('id') ?? '')
  const [lookup, setLookup] = useState<Lookup>(() => !runId ? 'idle' : isRunId(runId) ? 'loading' : 'missing')
  const [readAttempt, setReadAttempt] = useState(0)
  const [run, setRun] = useState<Run | null>(null)
  const [processing, setProcessing] = useState<Processing | null>(null)
  const [processingError, setProcessingError] = useState(false)
  const [processingAttempt, setProcessingAttempt] = useState(0)
  const [file, setFile] = useState<File | null>(null)
  const [consent, setConsent] = useState(false)
  const [pending, setPending] = useState<Pending>(null)
  const [actionError, setActionError] = useState('')
  const [notice, setNotice] = useState('')
  const [uploadUncertain, setUploadUncertain] = useState(false)
  const fileInput = useRef<HTMLInputElement>(null)
  const mutation = useRef(false)
  const externalProviders = processing?.providers.filter(provider => provider.external) ?? []
  const localProviders = processing?.providers.filter(provider => !provider.external) ?? []
  const external = externalProviders.length > 0
  const inputError = file && processing ? fileProblem(file, processing.upload_max_bytes) : ''
  const stageIndex = STAGES.findIndex(([stage]) => stage === run?.stage)
  const interrupted = run?.status === 'failed' && run.error?.code === 'interrupted'
  const terminal = isTerminal(run?.status)
  const mayStartNew = lookup === 'missing' || (lookup === 'ready' && terminal)
  const statusLabel = interrupted ? 'Phiên bị gián đoạn' : run?.status === 'failed' ? 'Phân tích thất bại' :
    run?.status === 'done' ? (run.completion?.partial ? 'Đã có kết quả một phần' : 'Đã phân tích xong') :
      run?.status === 'queued' ? 'Đang chờ xử lý' :
    stageIndex >= 0 ? STAGES[stageIndex][1] : 'Đang phân tích'

  useEffect(() => {
    const controller = new AbortController()
    void getProcessing(controller.signal).then(config => {
      if (!controller.signal.aborted) setProcessing(config)
    }).catch(() => {
      if (!controller.signal.aborted) setProcessingError(true)
    })
    return () => controller.abort()
  }, [processingAttempt])

  useEffect(() => {
    if (!isRunId(runId)) return
    const controller = new AbortController()
    let timer: ReturnType<typeof setTimeout> | undefined
    async function poll() {
      try {
        const result = await getRun(runId, controller.signal)
        if (controller.signal.aborted) return
        setRun(result)
        setLookup('ready')
        if (isActive(result.status)) timer = setTimeout(() => { void poll() }, 2500)
      } catch (err) {
        if (controller.signal.aborted) return
        if (err instanceof RequestError && err.status === 404) {
          setRun(null)
          setLookup('missing')
          return
        }
        setLookup('retry')
      }
    }
    void poll()
    return () => { controller.abort(); if (timer !== undefined) clearTimeout(timer) }
  }, [runId, readAttempt])

  function checkAgain() {
    setLookup('loading')
    setReadAttempt(value => value + 1)
  }

  function refreshProcessing() {
    setProcessing(null)
    setProcessingError(false)
    setConsent(false)
    setProcessingAttempt(value => value + 1)
  }

  function chooseFile(selection: FileList | null) {
    setFile(selection?.length === 1 ? selection[0] : null)
    setConsent(false)
    setNotice('')
    if (selection && selection.length > 1) {
      setActionError('Chỉ chọn một hợp đồng cho mỗi phiên phân tích.')
      if (fileInput.current) fileInput.current.value = ''
    } else if (!uploadUncertain) setActionError('')
  }

  function resetView(message = '') {
    setLocation()
    setRunId('')
    setRun(null)
    setLookup('idle')
    setFile(null)
    setConsent(false)
    setUploadUncertain(false)
    setActionError('')
    setNotice(message)
    if (fileInput.current) fileInput.current.value = ''
    requestAnimationFrame(() => fileInput.current?.focus())
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (mutation.current || runId || !file || inputError || !processing?.available || (external && !consent)) return
    if (uploadUncertain && !window.confirm('Máy chủ có thể đã nhận tệp trước đó. Bạn có muốn gửi thêm một phiên không?')) return
    mutation.current = true
    setPending('upload')
    setActionError('')
    setNotice('')
    try {
      const response = await uploadContract(file, processing, consent)
      setLocation(response.id)
      setRun(response)
      setLookup('ready')
      setRunId(response.id)
      setConsent(false)
      setUploadUncertain(false)
      setFile(null)
      if (fileInput.current) fileInput.current.value = ''
    } catch (err) {
      const failure = uploadFailure(err, processing.upload_max_bytes)
      setActionError(failure.message)
      setUploadUncertain(failure.uncertain)
      if (err instanceof RequestError && (err.reason === 'provider' || err.status === 409)) refreshProcessing()
    } finally {
      setPending(null)
      mutation.current = false
    }
  }

  async function removeRun() {
    if (mutation.current || !run || lookup !== 'ready' || !terminal) return
    mutation.current = true
    try {
      const removed = await deleteAnalysis(run.id, () => {
        if (!window.confirm('Xóa tệp đã tải, kết quả và dấu vết xử lý của phiên này trên ứng dụng?')) return false
        setPending('delete')
        setActionError('')
        return true
      })
      if (removed) resetView('Đã xóa phiên phân tích trên ứng dụng.')
    } catch (err) {
      if (err instanceof RequestError && err.status === 409) {
        setActionError('Phiên còn đang xử lý. Hãy đợi phiên kết thúc rồi xóa.')
        checkAgain()
      } else {
        setActionError('Chưa xác nhận được phiên đã được xóa. Hãy thử xóa lại.')
      }
    } finally {
      setPending(null)
      mutation.current = false
    }
  }

  return <main className="app">
    <header className="app-header">
      <div><h1>Rà soát hợp đồng thuê nhà</h1><p>Phân tích rủi ro và tham chiếu căn cứ pháp luật Việt Nam.</p></div>
      <span className="header-label">Contract Risk Analyzer</span>
    </header>
    <p className="disclaimer">Kết quả do AI hỗ trợ tạo ra và chỉ mang tính tham khảo, không thay thế tư vấn pháp lý chuyên nghiệp.</p>
    <section className="panel upload-panel" aria-labelledby="upload-heading">
      <h2 id="upload-heading">Phân tích hợp đồng</h2>
      {!runId && <>
        {processing ? <div className="privacy-notice">
          {external && <p>Văn bản hợp đồng có thể được gửi ra ngoài thiết bị đến {externalProviders.map(provider => provider.name).join(', ')} và nhà cung cấp mô hình của họ.</p>}
          {!!localProviders.length && <p>Dịch vụ mô hình trên máy này: {localProviders.map(provider => provider.name).join(', ')}.</p>}
          <p>Tệp, nội dung trích xuất và kết quả được lưu trên máy chạy ứng dụng. {processing.retention_days
            ? `Phiên đã kết thúc đủ ${processing.retention_days} ngày sẽ được tự động xóa.`
            : 'Phiên được giữ đến khi bạn xóa.'} Xóa phiên tại đây không xóa bản sao do nhà cung cấp bên ngoài giữ.</p>
          {!processing.available && <p role="alert">{analysisFailure('provider_unavailable')}</p>}
        </div> : processingError ? <p role="alert">Không tải được thông tin xử lý dữ liệu.</p> :
          <p role="status">Đang tải thông tin xử lý dữ liệu…</p>}
        {(processingError || processing?.available === false) &&
          <button className="text-action" type="button" onClick={refreshProcessing}>Kiểm tra lại dịch vụ</button>}
        <form onSubmit={event => { void submit(event) }}>
          <div className="upload-form">
            <div className="file-field" onDragOver={event => event.preventDefault()} onDrop={event => {
              event.preventDefault()
              if (mutation.current) return
              chooseFile(event.dataTransfer.files)
              if (fileInput.current) fileInput.current.value = ''
            }}>
              <label htmlFor="contract-file">Chọn hoặc thả hợp đồng tại đây</label>
              <p id="file-format">TXT, DOCX, DOC hoặc PDF có lớp chữ. {processing && `Tối đa ${formatLimit(processing.upload_max_bytes)}.`}</p>
              <input id="contract-file" ref={fileInput} type="file" accept=".pdf,.docx,.doc,.txt"
                aria-describedby={inputError ? 'file-format file-error' : 'file-format'} aria-invalid={!!inputError}
                disabled={!!pending} onChange={event => chooseFile(event.target.files)} />
              {file && <strong className="chosen-file">{file.name}</strong>}
            </div>
            <button className="primary" disabled={!file || !!inputError || !!pending || !processing?.available || (external && !consent)} type="submit">
              {pending === 'upload' ? 'Đang gửi hợp đồng…' : uploadUncertain ? 'Gửi lại hợp đồng' : 'Phân tích hợp đồng'}
            </button>
          </div>
          {external && <label className="consent">
            <input type="checkbox" checked={consent} disabled={!!pending} onChange={event => setConsent(event.target.checked)} />
            Tôi đồng ý gửi hợp đồng để xử lý bên ngoài thiết bị.
          </label>}
          {inputError && <p className="error" id="file-error" role="alert">{inputError}</p>}
        </form>
        {pending === 'upload' && <p role="status">Đang chờ máy chủ xác nhận đã nhận tệp…</p>}
      </>}
      {lookup === 'loading' && <p role="status">Đang tải phiên phân tích…</p>}
      {lookup === 'missing' && <p className="error" role="alert">
        Không tìm thấy phiên phân tích. Mã phiên có thể sai hoặc phiên đã bị xóa hay hết hạn.
      </p>}
      {lookup === 'retry' && <>
        <p className="error" role="alert">Tạm thời không tải được phiên. Bạn có thể kiểm tra lại phiên này.</p>
        <button className="text-action" type="button" onClick={checkAgain}>Kiểm tra lại phiên</button>
      </>}
      {run && <div className="progress">
        <div className="progress-title" role="status"><strong>{statusLabel}</strong><span>Mã phiên {run.id}{run.seconds !== undefined && ` · ${run.seconds} giây`}</span></div>
        {isActive(run.status) && <ol className="steps" aria-label="Các bước phân tích">
          {STAGES.map(([key, label], index) => <li key={key} aria-current={index === stageIndex ? 'step' : undefined}
            className={`step ${index < stageIndex ? 'completed' : index === stageIndex ? 'current' : ''}`}>{label}</li>)}
        </ol>}
        {run.status === 'failed' && <p className="error" role="alert">{analysisFailure(run.error?.code)}</p>}
      </div>}
      {mayStartNew && <div className="run-actions">
        <button type="button" className="primary" disabled={!!pending} onClick={() => resetView()}>Phân tích hợp đồng khác</button>
        {lookup === 'ready' && terminal && <button type="button" className="delete-run" disabled={!!pending} onClick={() => { void removeRun() }}>
          {pending === 'delete' ? 'Đang xóa phiên…' : 'Xóa phiên phân tích'}
        </button>}
      </div>}
      {actionError && <p className="error" role="alert">{actionError}</p>}
      {notice && <p role="status">{notice}</p>}
    </section>
    {run?.status === 'done' && <Results key={run.id} run={run} />}
  </main>
}

export default App
