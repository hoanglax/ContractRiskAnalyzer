import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { mkdtemp, readFile, realpath, rm } from 'node:fs/promises'
import { createServer } from 'node:http'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { setTimeout as delay } from 'node:timers/promises'
import test from 'node:test'

const edge = process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
const packagedOrigin = process.env.PACKAGED_AUDIT_ORIGIN
const dist = fileURLToPath(new URL('./dist/', import.meta.url))
const id = '0123456789ab'
const quote = 'Cọc được giữ.'
const prefix = '🏠 Điều 3. '
const result = {
  id, status: 'done', document: { text: prefix + quote }, warnings: [{ stage: 'explain', message: 'PRIVATE' }],
  completion: {
    partial: true, missing_explanations: 2, missing_verified_support: 1,
    explanation_admission_denied: 1, detection_incomplete: false,
  },
  items: [
    {
      kind: 'present', severity: 'HIGH', clause: 'Điều 3', quote, codes: ['B-DEP-02'],
      char_start: [...prefix].length, char_end: [...prefix + quote].length,
      risks: [{ name: 'Rủi ro tiền cọc' }],
      basis: [{ chunk_id: 838, label: 'Điều 328, khoản 2', text: 'Trích đoạn đã đối chiếu', provenance: {
        status: 'text_verified', document_number: '91/2015/QH13', version: 'Công báo',
        official_url: 'https://vanban.chinhphu.vn/?docid=183188', effective_from: '2017-01-01',
      } }],
    },
    { kind: 'missing', severity: 'LOW', codes: ['B-TRM-01'], risks: [{ name: 'Nội dung chưa rõ' }],
      grounding_issues: ['source_verification_excluded'] },
  ],
}

async function waitFor(check, description) {
  for (let attempt = 0; attempt < 100; attempt += 1) {
    if (await check()) return
    await delay(100)
  }
  assert.fail(`Timed out: ${description}`)
}

async function connect(url) {
  const socket = new WebSocket(url)
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true })
    socket.addEventListener('error', reject, { once: true })
  })
  let sequence = 0
  const pending = new Map()
  const listeners = new Map()
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data)
    if (message.method) listeners.get(message.method)?.(message.params)
    if (!message.id) return
    const callbacks = pending.get(message.id)
    pending.delete(message.id)
    if (message.error) callbacks?.reject(new Error(message.error.message))
    else callbacks?.resolve(message.result)
  })
  return {
    call(method, params = {}) {
      return new Promise((resolve, reject) => {
        const command = ++sequence
        pending.set(command, { resolve, reject })
        socket.send(JSON.stringify({ id: command, method, params }))
      })
    },
    on(method, handler) { listeners.set(method, handler) },
    close() { socket.close() },
  }
}

test('production React workflow in headless Edge with a same-origin mock API', {
  timeout: 60000, skip: !existsSync(edge) && 'Edge is unavailable; set EDGE_PATH to its executable.',
}, async () => {
  let available = false
  let uploadError = 415
  let runStatus = 'queued'
  let readUnavailable = false
  let deleteConflict = true
  let deleted = false
  let uploads = 0
  let deletes = 0
  let reads = 0
  let sentAcknowledgment = false
  const visited = []
  const server = createServer(async (request, response) => {
    const route = new URL(request.url, 'http://127.0.0.1').pathname
    visited.push(route)
    const json = (status, value) => {
      response.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' })
      response.end(JSON.stringify(value))
    }
    if (route === '/privacy') {
      return json(200, { available, upload_max_bytes: 10485760, retention_days: 0,
        providers: [{ name: 'External fixture', external: true }] })
    }
    if (route === '/analyses' && request.method === 'POST') {
      uploads += 1
      sentAcknowledgment = request.headers['x-contract-processing'] === 'external'
      for await (const chunk of request) assert.ok(chunk.length > 0)
      if (uploadError) return json(uploadError, { detail: 'PRIVATE_ERROR_PATH' })
      await delay(250)
      return json(201, { id, status: 'queued' })
    }
    if (route === `/analyses/${id}` && request.method === 'DELETE') {
      deletes += 1
      if (deleteConflict) return json(409, { detail: 'PRIVATE' })
      deleted = true
      response.writeHead(204)
      return response.end()
    }
    if (route === `/analyses/${id}`) {
      reads += 1
      if (deleted) return json(404, { detail: 'PRIVATE' })
      if (readUnavailable) return json(503, { detail: 'PRIVATE' })
      return json(200, { ...result, status: runStatus === 'interrupted' ? 'failed' : runStatus,
        ...(runStatus === 'interrupted' ? { error: { code: 'interrupted', message: 'PRIVATE' } } : {}) })
    }
    if (/^\/assets\/[\w.-]+\.(js|css)$/.test(route)) {
      response.setHeader('Content-Type', route.endsWith('.js') ? 'text/javascript' : 'text/css')
      return response.end(await readFile(join(dist, route.slice(1))))
    }
    response.setHeader('Content-Type', 'text/html; charset=utf-8')
    response.end(await readFile(join(dist, 'index.html')))
  })
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
  const origin = `http://127.0.0.1:${server.address().port}`
  const base = await realpath(tmpdir())
  const profile = await mkdtemp(join(base, 'contract-edge-'))
  assert.equal(dirname(await realpath(profile)), base)
  const processHandle = spawn(edge, [
    '--headless=new', '--disable-gpu', '--disable-background-networking', '--no-first-run',
    '--no-default-browser-check', '--no-proxy-server',
    '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank',
  ], { stdio: 'ignore', windowsHide: true })
  let browser
  try {
    const portFile = join(profile, 'DevToolsActivePort')
    await waitFor(() => existsSync(portFile), 'Edge debugging port')
    const devtoolsPort = (await readFile(portFile, 'utf8')).split(/\r?\n/)[0]
    const page = await fetch(`http://127.0.0.1:${devtoolsPort}/json/new?about:blank`, { method: 'PUT' }).then(r => r.json())
    browser = await connect(page.webSocketDebuggerUrl)
    await browser.call('Page.enable')
    await browser.call('Network.enable')
    await browser.call('Runtime.enable')
    const errors = []
    browser.on('Runtime.exceptionThrown', ({ exceptionDetails }) => {
      errors.push(exceptionDetails.exception?.description || exceptionDetails.text)
    })
    let acceptDialog = false
    browser.on('Page.javascriptDialogOpening', () => {
      void browser.call('Page.handleJavaScriptDialog', { accept: acceptDialog })
    })
    const evaluate = async expression => {
      const value = await browser.call('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
      if (value.exceptionDetails) throw new Error(value.exceptionDetails.exception?.description || value.exceptionDetails.text)
      return value.result.value
    }
    const contains = text => waitFor(() => evaluate(`document.body.innerText.includes(${JSON.stringify(text)})`), text)
    const click = text => evaluate(`Array.from(document.querySelectorAll('button')).find(b => b.textContent.trim() === ${JSON.stringify(text)}).click()`)
    const select = (name, bytes = 10) => evaluate(`(() => {
      const input = document.querySelector('#contract-file')
      const transfer = new DataTransfer()
      transfer.items.add(new File([new Uint8Array(${bytes})], ${JSON.stringify(name)}))
      input.files = transfer.files
      input.dispatchEvent(new Event('change', { bubbles: true }))
    })()`)
    const consent = () => evaluate('document.querySelector(".consent input").click()')
    const submit = () => evaluate('document.querySelector("form").requestSubmit()')
    const navigation = await browser.call('Page.navigate', { url: origin })
    assert.equal(navigation.errorText, undefined, `Navigation failed after requests to: ${visited.join(', ')}`)
    try {
      await contains('Dịch vụ mô hình chưa sẵn sàng')
    } catch (error) {
      throw new Error(`${error.message}. Paths: ${visited.join(', ')}. Errors: ${errors.join(', ')}`)
    }
    assert.equal(await evaluate('document.querySelector("button[type=submit]").disabled'), true)
    available = true
    await click('Kiểm tra lại dịch vụ')
    await contains('External fixture')
    await select('lease.png')
    await contains('Chọn tệp TXT')
    await select('lease.txt', 10485761)
    await contains('Tệp vượt quá giới hạn 10 MiB')
    await select('lease.txt')
    await submit()
    assert.equal(uploads, 0)
    await consent()
    await submit()
    await contains('Nội dung tệp cần là TXT')
    assert.equal(uploads, 1)
    assert.equal(sentAcknowledgment, true)
    assert.equal(await evaluate('document.body.innerText.includes("PRIVATE_ERROR_PATH")'), false)

    uploadError = 0
    await evaluate('document.querySelector("form").requestSubmit(); document.querySelector("form").requestSubmit()')
    await contains('Đang gửi hợp đồng')
    await contains('Đang chờ xử lý')
    assert.equal(uploads, 2)
    readUnavailable = true
    await contains('Tạm thời không tải được phiên')
    assert.equal(uploads, 2)
    readUnavailable = false
    runStatus = 'running'
    await click('Kiểm tra lại phiên')
    await contains('Đang phân tích')
    runStatus = 'done'
    await contains('Rủi ro tiền cọc')
    await contains('Chưa có trích đoạn pháp luật')
    await contains('Chưa có lời giải thích tự động')
    await contains('Đã có kết quả một phần')
    await contains('Có 1 cảnh báo ở bước giải thích kết quả')
    await contains('2/2 mục chưa có giải thích tự động')
    await contains('Giới hạn gọi mô hình khiến 1 mục không được gửi để giải thích')
    await contains('Đoạn tìm được chưa đạt yêu cầu xác minh nguồn')
    assert.equal(await evaluate('document.querySelector("#evidence-0").textContent'), quote)
    await evaluate('document.querySelector("#evidence-0").focus()')
    await browser.call('Input.dispatchKeyEvent', { type: 'keyDown', key: ' ', code: 'Space', windowsVirtualKeyCode: 32, text: ' ' })
    await browser.call('Input.dispatchKeyEvent', { type: 'keyUp', key: ' ', code: 'Space', windowsVirtualKeyCode: 32 })
    await waitFor(() => evaluate('document.activeElement.id === "finding-0"'), 'keyboard evidence navigation')
    await click('Xem vị trí trong hợp đồng')
    assert.equal(await evaluate('document.activeElement.id'), 'evidence-0')
    await browser.call('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
    assert.equal(await evaluate('document.documentElement.scrollWidth <= 390'), true)

    const readsBefore = reads
    await browser.call('Page.reload')
    await waitFor(() => reads > readsBefore, 'refreshed analysis GET')
    await contains('Rủi ro tiền cọc')
    assert.equal(uploads, 2)
    await click('Xóa phiên phân tích')
    assert.equal(deletes, 0)
    acceptDialog = true
    await click('Xóa phiên phân tích')
    await contains('Phiên còn đang xử lý')
    await waitFor(() => evaluate('Array.from(document.querySelectorAll("button")).some(b => b.textContent.includes("Xóa phiên phân tích") && !b.disabled)'), 'refreshed deletion state')
    deleteConflict = false
    await click('Xóa phiên phân tích')
    await contains('Đã xóa phiên phân tích')
    assert.equal(deletes, 2)
    assert.equal(await evaluate('location.search'), '')
    assert.equal(await evaluate('document.querySelectorAll(".finding").length'), 0)

    await browser.call('Page.navigate', { url: `${origin}/?id=${id}` })
    await contains('phiên đã bị xóa hay hết hạn')
    deleted = false
    runStatus = 'interrupted'
    await browser.call('Page.reload')
    await contains('Phiên bị gián đoạn')
    await click('Phân tích hợp đồng khác')
    await contains('Chọn hoặc thả hợp đồng')
    await contains('External fixture')
    await select('lease.txt')
    await consent()
    await browser.call('Network.emulateNetworkConditions', {
      offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0,
    })
    await submit()
    await contains('Chưa xác nhận được máy chủ đã nhận tệp')
    assert.equal(uploads, 2)
    acceptDialog = false
    await submit()
    assert.equal(uploads, 2)
  } finally {
    browser?.close()
    if (processHandle.exitCode === null) {
      processHandle.kill()
      await Promise.race([new Promise(resolve => processHandle.once('exit', resolve)), delay(2000)])
    }
    server.closeAllConnections()
    await new Promise(resolve => server.close(resolve))
    await rm(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 })
  }
})

test('packaged React through the real FastAPI routes with mocked model transport', {
  timeout: 90000, skip: !packagedOrigin && 'Set PACKAGED_AUDIT_ORIGIN for the isolated Compose audit.',
}, async () => {
  assert.equal(packagedOrigin, 'http://127.0.0.1:18167')
  const fixture = await readFile(new URL('../backend/tests/fixtures/memory-distant-rental.txt', import.meta.url), 'utf8')
  const base = await realpath(tmpdir())
  const profile = await mkdtemp(join(base, 'contract-packaged-edge-'))
  assert.equal(dirname(await realpath(profile)), base)
  const edgeProcess = spawn(edge, ['--headless=new', '--disable-gpu', '--disable-background-networking',
    '--no-first-run', '--no-proxy-server', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'],
  { stdio: 'ignore', windowsHide: true })
  let browser
  try {
    const portFile = join(profile, 'DevToolsActivePort')
    await waitFor(() => existsSync(portFile), 'packaged browser debugging port')
    const port = (await readFile(portFile, 'utf8')).split(/\r?\n/)[0]
    const page = await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' }).then(r => r.json())
    browser = await connect(page.webSocketDebuggerUrl)
    await browser.call('Page.enable')
    browser.on('Page.javascriptDialogOpening', () => {
      void browser.call('Page.handleJavaScriptDialog', { accept: true })
    })
    const evaluate = async expression => {
      const value = await browser.call('Runtime.evaluate', { expression, returnByValue: true })
      if (value.exceptionDetails) throw new Error(value.exceptionDetails.exception?.description || value.exceptionDetails.text)
      return value.result.value
    }
    const contains = text => waitFor(() => evaluate(`document.body.innerText.includes(${JSON.stringify(text)})`), text)
    await browser.call('Page.navigate', { url: packagedOrigin })
    await contains('OpenRouter')
    await evaluate(`(() => {
      const input = document.querySelector('#contract-file')
      const transfer = new DataTransfer()
      transfer.items.add(new File([${JSON.stringify(fixture)}], 'packaged-audit.txt', { type: 'text/plain' }))
      input.files = transfer.files
      input.dispatchEvent(new Event('change', { bubbles: true }))
    })()`)
    assert.equal(await evaluate('document.querySelector("button[type=submit]").disabled'), true)
    await evaluate('document.querySelector(".consent input").click()')
    await evaluate('document.querySelector("form").requestSubmit()')
    await contains('Đã phân tích xong')
    await contains('Cần làm rõ khoản tiền giữ lại')
    const rid = await evaluate('new URL(location.href).searchParams.get("id")')
    assert.match(rid, /^[0-9a-f]{12}$/)
    assert.equal(await evaluate('document.querySelectorAll(".finding").length'), 2)
    assert.equal(await evaluate('document.querySelectorAll(".basis a").length'), 2)
    assert.equal(await evaluate('!!document.querySelector("mark button")'), true)
    await browser.call('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
    assert.equal(await evaluate('document.documentElement.scrollWidth <= 390'), true)
    await browser.call('Page.reload')
    await contains('Cần làm rõ khoản tiền giữ lại')
    await evaluate('document.querySelector(".delete-run").click()')
    await waitFor(async () => (await fetch(`${packagedOrigin}/analyses/${rid}`)).status === 404, 'browser deletion')
    console.log(`Packaged browser upload, result, refresh and deletion passed (${rid})`)
  } finally {
    browser?.close()
    if (edgeProcess.exitCode === null) {
      edgeProcess.kill()
      await Promise.race([new Promise(resolve => edgeProcess.once('exit', resolve)), delay(2000)])
    }
    await rm(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 })
  }
})
