import type { Evidence } from './LegalEvidence'

export type Status = 'queued' | 'running' | 'done' | 'failed'
export type Severity = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW'
export type Processing = {
  providers: { name: string; external: boolean }[]
  available: boolean; upload_max_bytes: number; retention_days: number
}
type Risk = { party?: string; name?: string }
export type Finding = {
  kind?: string; severity?: Severity; clause?: string; quote?: string
  char_start?: number; char_end?: number; codes?: string[]; risks?: Risk[]
  explanation?: { summary?: string; recommendation?: string } | null; basis?: Evidence[]
  grounding_issues?: string[]
}
export type Run = {
  id: string; status: Status; stage?: string | null; filename?: string
  error?: { code?: string } | null
  document?: { text?: string } | null; items?: Finding[]
  warnings?: { stage?: string }[]; seconds?: number
  completion?: {
    partial: boolean; missing_explanations: number; missing_verified_support: number
    explanation_admission_denied: number; detection_incomplete: boolean
  }
}

export const STAGES = [
  ['ingest', 'Đọc và trích xuất'], ['detect', 'Phát hiện rủi ro'],
  ['legal_basis', 'Truy xuất căn cứ'], ['explain', 'Giải thích kết quả'],
] as const
export const SEVERITIES: Severity[] = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
export const SEVERITY_VI: Record<Severity, string> = { CRITICAL: 'Nghiêm trọng', HIGH: 'Cao', MEDIUM: 'Trung bình', LOW: 'Thấp' }
const ERROR_VI: Record<string, string> = {
  empty: 'Tệp rỗng.', too_large: 'Tệp quá lớn.', unsupported_type: 'Định dạng tệp chưa được hỗ trợ.',
  encrypted: 'Tệp có mật khẩu. Hãy bỏ mật khẩu và tải lại.',
  no_text: 'Không đọc được văn bản. Hãy thử tệp có lớp chữ hoặc bản TXT/DOCX.',
  conversion_failed: 'Không chuyển đổi được tệp. Hãy thử bản DOCX hoặc PDF có lớp chữ.',
  llm_error: 'Dịch vụ mô hình không phản hồi. Hãy thử lại khi dịch vụ sẵn sàng.',
  detection_failed: 'Mô hình không trả về kết quả có thể dùng. Bạn có thể tạo phiên mới để thử lại.',
  provider_unavailable: 'Dịch vụ mô hình chưa sẵn sàng. Hãy kiểm tra cấu hình hoặc khóa dịch vụ.',
  interrupted: 'Phiên bị gián đoạn. Hãy tạo phiên mới và chọn lại hợp đồng để thử lại.',
  storage_error: 'Không đọc được tệp đã lưu. Hãy chọn lại hợp đồng trong một phiên mới.',
}

export const isActive = (status?: Status) => status === 'queued' || status === 'running'
export const isTerminal = (status?: Status) => status === 'done' || status === 'failed'
export const isRunId = (value: unknown): value is string => typeof value === 'string' && /^[0-9a-f]{12}$/.test(value)

export function analysisFailure(code?: string) {
  return (code && Object.hasOwn(ERROR_VI, code) ? ERROR_VI[code] : null) ??
    'Phiên phân tích thất bại. Bạn có thể tạo phiên mới để thử lại.'
}

export function formatLimit(bytes: number) {
  const [divisor, unit] = bytes >= 1048576 ? [1048576, 'MiB'] as const :
    bytes >= 1024 ? [1024, 'KiB'] as const : [1, 'byte'] as const
  return `${new Intl.NumberFormat('vi-VN', { maximumFractionDigits: 2 }).format(bytes / divisor)} ${unit}`
}

export function fileProblem(file: Pick<File, 'name' | 'size'>, limit: number) {
  if (!/\.(txt|docx?|pdf)$/i.test(file.name)) return 'Chọn tệp TXT, DOCX, DOC hoặc PDF có lớp chữ.'
  if (file.size === 0) return 'Tệp rỗng. Hãy chọn tệp khác.'
  if (file.size > limit) return `Tệp vượt quá giới hạn ${formatLimit(limit)}.`
  return ''
}

export class RequestError extends Error {
  readonly status: number
  readonly reason?: 'provider' | 'storage' | 'encrypted'
  constructor(status: number, reason?: RequestError['reason']) {
    super('Yêu cầu không hoàn tất.')
    this.status = status
    this.reason = reason
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const timeout = AbortSignal.timeout(20000)
  const signal = init?.signal ? AbortSignal.any([init.signal, timeout]) : timeout
  try {
    const response = await fetch(path, { ...init, signal })
    if (!response.ok) {
      const data = await response.json().catch(() => null)
      const detail = data?.detail
      const reason = detail === 'Model configuration or credentials are unavailable.' ? 'provider' :
        detail === 'The upload could not be stored. Try again after checking storage.' ? 'storage' :
        detail === 'Remove document password protection and upload again.' ? 'encrypted' : undefined
      throw new RequestError(response.status, reason)
    }
    if (response.status === 204) return undefined as T
    return await response.json() as T
  } catch (err) {
    if (err instanceof RequestError) throw err
    throw new RequestError(0)
  }
}

export async function getProcessing(signal?: AbortSignal) {
  const config = await request<Processing>('/privacy', { signal })
  if (!Array.isArray(config?.providers) || typeof config.available !== 'boolean' ||
      !Number.isSafeInteger(config.upload_max_bytes) || config.upload_max_bytes <= 0 ||
      !Number.isSafeInteger(config.retention_days) || config.retention_days < 0 ||
      !config.providers.every(provider => typeof provider?.name === 'string' && typeof provider.external === 'boolean')) {
    throw new RequestError(0)
  }
  return config
}

export async function getRun(id: string, signal?: AbortSignal) {
  const result = await request<Run>(`/analyses/${encodeURIComponent(id)}`, { signal })
  if (result?.id !== id || (!isActive(result?.status) && !isTerminal(result?.status))) throw new RequestError(0)
  return result
}

export async function uploadContract(file: File, processing: Processing, consent: boolean) {
  if (fileProblem(file, processing.upload_max_bytes)) throw new RequestError(file.size > processing.upload_max_bytes ? 413 : file.size ? 415 : 400)
  if (!processing.available) throw new RequestError(503, 'provider')
  const external = processing.providers.some(provider => provider.external)
  if (external && !consent) throw new RequestError(409)
  const body = new FormData()
  body.append('file', file)
  const result = await request<Pick<Run, 'id' | 'status'>>('/analyses', {
    method: 'POST', body, headers: external ? { 'X-Contract-Processing': 'external' } : undefined,
  })
  if (!isRunId(result?.id) || !isActive(result.status)) throw new RequestError(0)
  return result
}

export async function deleteAnalysis(id: string, confirm: () => boolean) {
  if (!confirm()) return false
  await request<void>(`/analyses/${encodeURIComponent(id)}`, { method: 'DELETE' })
  return true
}

export function uploadFailure(error: unknown, limit: number) {
  const err = error instanceof RequestError ? error : new RequestError(0)
  if (err.reason === 'provider') return { message: analysisFailure('provider_unavailable'), uncertain: false }
  if (err.reason === 'storage') return { message: 'Không lưu được tệp. Kiểm tra nơi lưu trữ rồi thử lại.', uncertain: false }
  if (err.reason === 'encrypted') return { message: analysisFailure('encrypted'), uncertain: false }
  const messages: Record<number, string> = {
    400: 'Tệp rỗng hoặc tải lên chưa đầy đủ. Hãy chọn lại một tệp.',
    403: 'Hãy mở giao diện tải hợp đồng từ địa chỉ ứng dụng cục bộ.',
    409: 'Bạn cần xác nhận cho phép xử lý hợp đồng bên ngoài thiết bị.',
    413: `Giới hạn tải lên là ${formatLimit(limit)}. Tệp hoặc nội dung Word sau khi giải nén quá lớn.`,
    415: 'Nội dung tệp cần là TXT, DOCX, DOC hoặc PDF có lớp chữ.',
    422: 'Không đọc được tệp. Hãy chọn bản TXT, DOCX hoặc PDF có lớp chữ khác.',
  }
  if (messages[err.status]) return { message: messages[err.status], uncertain: false }
  return { message: 'Chưa xác nhận được máy chủ đã nhận tệp hay chưa. Gửi lại có thể tạo thêm một phiên.', uncertain: true }
}

export function getHighlights(text: string, items: Finding[]) {
  // The backend stores offsets in Unicode code points; JS slice expects UTF-16 units.
  const offsets = [0]
  for (const point of text) offsets.push(offsets[offsets.length - 1] + point.length)
  const valid = items.flatMap((item, index) => {
    if (item.kind !== 'present' || !Number.isSafeInteger(item.char_start) || !Number.isSafeInteger(item.char_end)) return []
    const start = offsets[item.char_start ?? -1]
    const end = offsets[item.char_end ?? -1]
    if (start === undefined || end === undefined || start >= end ||
        !item.quote || text.slice(start, end) !== item.quote) return []
    return [{ start, end, item, index }]
  }).sort((a, b) => a.start - b.start || a.index - b.index)
  let cursor = 0
  return valid.filter(({ start, end }) => {
    if (start < cursor) return false
    cursor = end
    return true
  })
}
