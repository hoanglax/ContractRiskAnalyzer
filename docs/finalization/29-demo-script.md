# December 22, 2026 recorded demo

Use the private loopback academic build. The Vietnamese rental contract is synthetic. Detection, Legal Basis selection and Explanation receive scripted provider replies. File ingestion, clause segmentation, local Legal KB retrieval, source verification, Short-term context selection, citation validation, React rendering and persistence run in the packaged application.

## Before recording

Use Windows PowerShell with Docker Desktop running in Linux-container mode. The first image build can download software dependencies and the existing query embedder. Set aside time for it before recording. Use the single frozen lease throughout, [memory-distant-rental.txt](../../backend/tests/fixtures/memory-distant-rental.txt), and keep its text unchanged so the scripted evidence anchors remain exact.

```powershell
Set-Location D:\ContractRiskAnalyzer
docker --context desktop-linux info --format '{{.OSType}} {{.ServerVersion}}'
$project = 'cra-recording-' + [guid]::NewGuid().ToString('N').Substring(0, 10)
$dc = @('--context','desktop-linux','compose','--env-file','.env.example','-p',$project,
        '-f','docker-compose.yml','-f','tools/release_v1/compose.mock.yml')
docker @dc config --quiet
docker @dc up --build --wait
Invoke-RestMethod http://127.0.0.1:18167/ready
```

Keep this shell open for the recording. Open `http://127.0.0.1:18167/` with Edge. Record the browser and show terminal output only for the segmentation and context checks below. The page displays the configured OpenRouter processing notice. In this profile the launcher intercepts every provider call and supplies local replies. Port 18167 needs to be free. If an earlier recording project is using it, take down that specific project with its original Compose arguments and preserve its volume.

## Recording sequence

| Time | Operator action | Suggested narration |
| --- | --- | --- |
| 0:00–0:30 | Show the upload screen, select the frozen fixture, show the processing notice, acknowledge and submit once. | “This is a fictional Vietnamese rental agreement. This recording uses scripted provider responses. No contract is sent to a model provider.” |
| 0:30–1:15 | Wait for completion. Scroll to the highlighted text. Select the two evidence markers and then use **Xem vị trí trong hợp đồng** on their cards to show navigation back to each excerpt. | “The application segments the uploaded text by clause and aligns findings to exact excerpts. In this fixture, Điều 3 is about the deposit and Điều 12 covers early termination.” |
| 1:15–2:00 | Expand each legal disclosure. Show the source title, version and official link label. Keep the browser on the local page. Show the Explanation and recommendation. | “The two attached excerpts passed text and source verification. They are reference material. Applying those statutes to a real contract requires separate review.” |
| 2:00–2:45 | Use the two commands below to show segmentation and the related clauses actually sent to Explanation. | “Short-term Memory includes the referenced clause when it fits the prompt budget. The approved-only gate excludes all 18 draft Long-term heuristics.” |
| 2:45–3:30 | Refresh the saved result URL. Start a second run using the same file and the missing-support fixture steps below. Show the partial banner and the card without a verified legal excerpt. | “The result stays available after refresh. This second scripted response leaves one item without verified legal support. The card retains its contract evidence and a practical explanation.” |
| 3:30–4:00 | Delete the second run via **Xóa phiên phân tích** and the confirmation dialog. Reopen its URL. Then reopen the first run’s saved URL. | “Deletion applies to the selected local run. The first synthetic result remains available.” |

### Show the saved analysis and Short-term dispatch

Paste the ID from the first result URL into `$rid`. The API and sidecar queries are read-only.

```powershell
$rid = '<12-character ID from the first result URL>'
$analysis = Invoke-RestMethod "http://127.0.0.1:18167/analyses/$rid"
$analysis.document.structure.clauses | Select-Object label,heading | Format-Table
docker @dc exec -T backend python -c "import json,sys; from pathlib import Path; rows=json.loads(Path('/app/audit-runs',sys.argv[1]+'.short-term-context.json').read_text()); print(*[{k:r[k] for k in ('codes','packed_clause_ids','full_prompt_bytes','dispatch_outcome')} for r in rows],sep=chr(10))" $rid
```

Each response should contain the other clause’s ID in `packed_clause_ids`. The fixture check verifies `clause-1054-1399` for the deposit finding and `clause-219-395` for the termination finding. The release message limit is 11,744 bytes.

### Record the missing-support path

Set the marker, choose **Phân tích hợp đồng khác**, select the same file, acknowledge and submit again. Wait for the partial result and copy its URL before deleting it. Remove the marker as soon as the second run is complete.

```powershell
docker @dc exec -T backend python -c "from pathlib import Path; Path('/app/audit-runs/.audit-withhold-basis').touch(exist_ok=False)"
# In the browser, submit the fixture again and wait for the result.
docker @dc exec -T backend python -c "from pathlib import Path; Path('/app/audit-runs/.audit-withhold-basis').unlink()"
```

Expected banner: **Kết quả phân tích chưa đầy đủ.** It reports **1/2 mục chưa có căn cứ pháp luật đã xác minh.** The affected card shows that no verified passage is attached. End with `docker @dc down`. Keep the project name if you need to reopen the retained first demo result later.

## Defense close

State that this is academic demonstration readiness. Scripted outputs establish pipeline behavior. The source-labeled retrieval benchmark reports ranking on a small fixture set. Real-contract Detection and Explanation quality require reviewed labels and authorized inference and remain **NOT EVALUATED**. [Freeze evidence and limitations](28-evaluation-and-demo-freeze.md)
