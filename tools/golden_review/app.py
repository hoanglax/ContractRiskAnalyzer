"""Run with Streamlit from the repository root."""
import json

import streamlit as st

from review import (CHOICES, DECISIONS, LABELS, Store, defaults, eligible,
                    export_csv, export_rows, highlight, load_inputs)

st.set_page_config(page_title="Golden Set Review Studio")
st.title("Golden Set Review Studio")

GLOSSARY = {
    "Tiền giữ chỗ": "Khoản ghi nhận việc giữ chỗ. Đối chiếu phiếu thu và hợp đồng để biết khoản này được ghi nhận vào đâu.",
    "Tiền đặt cọc": "Khoản tiền được mô tả là bảo đảm cho một cam kết. Đọc điều kiện giữ, khấu trừ và hoàn tiền.",
    "Tiền thuê trả trước": "Tiền thuê cho một kỳ chưa đến. Kiểm tra kỳ tính tiền và khoản đã trả có được trừ vào kỳ đó không.",
    "Khấu trừ": "Khoản bị trừ khỏi số tiền phải trả hoặc phải hoàn. Đối chiếu số tiền, lý do và chứng từ.",
    "Bàn giao": "Việc giao hoặc trả nhà, chìa khóa và tài sản kèm theo. Biên bản có thể ghi ngày và tình trạng tài sản.",
    "Phụ lục": "Tài liệu bổ sung hoặc điều chỉnh nội dung hợp đồng. Kiểm tra điều khoản được nhắc đến và ngày áp dụng.",
    "Ủy quyền": "Một người được giao thực hiện việc thay người khác. Kiểm tra ai giao, ai nhận và phạm vi công việc.",
    "Chấm dứt và báo trước": "Đọc điều kiện kết thúc hợp đồng, thời điểm gửi thông báo và cách tính thời hạn.",
    "Heuristic": "Một mục kiểm tra giúp tìm điều khoản liên quan và đối chiếu thông tin.",
}
STATUSES = {"PENDING": "Chưa rà", "ACCEPT": "Đã chấp nhận", "REVISE": "Cần sửa",
            "DEFER": "Tạm hoãn", "UNCERTAIN": "Chưa chắc", "DISAGREE": "Có bất đồng"}
CHOICE_LABELS = {"yes": "Có", "no": "Không", "uncertain": "Chưa chắc"}
LEGAL_LABELS = {"pending": "Chờ xác minh", "not_applicable": "Không áp dụng", "verified": "Đã xác minh"}


def case_status(entries):
    decisions = {entry["assessment"]["decision"] for entry in entries}
    if not decisions:
        return "PENDING"
    if len(decisions) > 1:
        return "DISAGREE"
    if decisions == {"ACCEPT"} and not eligible(entries):
        if any(e["assessment"]["uncertain"] or e["assessment"]["cross_clause"] == "uncertain" for e in entries):
            return "UNCERTAIN"
        return "DISAGREE"
    return next(iter(decisions))


def show_dashboard(store, grouped):
    rows = [{"Ca": c, "Loại": case["scenario_type"], "Trạng thái": STATUSES[case_status(grouped[c])],
             "Số người rà": len(grouped[c]), "Đủ điều kiện đề xuất": eligible(grouped[c])}
            for c, case in store.cases.items()]
    st.dataframe(rows, hide_index=True)
    proposed = st.checkbox("Chỉ xuất ca đủ điều kiện đề xuất")
    rows = export_rows(store, proposed)
    prefix = "golden-v1-proposed" if proposed else "golden-v1-reviewed"
    st.download_button("Tải CSV", export_csv(rows).encode("utf-8-sig"), prefix + ".csv", "text/csv")
    st.download_button("Tải JSON", json.dumps(rows, ensure_ascii=False, indent=2),
                       prefix + ".json", "application/json")


def show_case(store, history, case_id, reviewer):
    case = store.cases[case_id]
    entries = history.get((case_id, reviewer), [])
    latest = entries[-1] if entries else None
    revision = latest["revision"] if latest else 0
    initial = latest["assessment"] if latest else defaults(case)
    key = f"{case_id}:{reviewer}:{revision}"
    revealed_key = f"revealed:{case_id}:{reviewer}"
    st.header(case_id)
    st.caption("Vùng tô màu là vị trí bằng chứng trong bộ ứng viên. Hãy tự chọn các đoạn liên quan.")
    for clause in case["clauses"]:
        st.markdown(f"**{clause['clause_id']}**")
        st.html(f'<div style="white-space:pre-wrap">{highlight(case, clause)}</div>')
    with st.expander("Danh mục heuristic"):
        for hid, heuristic in store.heuristics.items():
            st.write(f"**{hid}** · {heuristic['title']}")
            st.write(heuristic["description"])
            st.caption(", ".join(heuristic["vocabulary"]))
    if not reviewer:
        st.info("Nhập mã người rà ở thanh bên để mở phiếu.")
        return
    with st.form(key):
        st.subheader("Nhãn và bằng chứng")
        options = (store.heuristics, store.heuristics, [c["clause_id"] for c in case["clauses"]], store.taxonomy)
        names = ("Heuristic phù hợp", "Heuristic loại trừ", "Điều khoản liên quan", "Mã rủi ro")
        assessment = {}
        for field, choices, name in zip(LABELS[:4], options, names):
            def display(value, field=field):
                if field == "taxonomy":
                    return f"{value} · {store.taxonomy.get(value, value)}"
                return value
            available = list(dict.fromkeys([*choices, *initial[field]]))
            assessment[field] = st.multiselect(name, available, initial[field], format_func=display)
        assessment["cross_clause"] = st.selectbox("Cần đối chiếu nhiều điều khoản?", CHOICES,
                                                   CHOICES.index(initial["cross_clause"]), format_func=CHOICE_LABELS.get)
        assessment["rationale"] = st.text_area("Lý do chọn nhãn", initial["rationale"])
        assessment["notes"] = st.text_area("Ghi chú người rà", initial["notes"])
        assessment["uncertain"] = st.checkbox("Tôi chưa chắc về nhãn hoặc bằng chứng", initial["uncertain"])
        st.subheader("Rà soát pháp lý")
        assessment["expert"] = st.selectbox("Cần chuyển chuyên gia?", CHOICES,
                                             CHOICES.index(initial["expert"]), format_func=CHOICE_LABELS.get)
        states = tuple(dict.fromkeys([case["legal_review_status"], "verified"]))
        assessment["legal_status"] = st.selectbox("Tình trạng xác minh pháp lý", states,
                                                  states.index(initial["legal_status"]), format_func=LEGAL_LABELS.get)
        assessment["legal_note"] = st.text_area("Câu hỏi pháp lý hoặc căn cứ xác minh của chuyên gia",
                                                initial["legal_note"])
        assessment["decision"] = st.selectbox("Quyết định về nhãn", DECISIONS,
                                               DECISIONS.index(initial["decision"]))
        reveal = (st.form_submit_button("Hiện gợi ý AI sau khi tự đánh giá")
                  if not st.session_state.get(revealed_key) else False)
        save = st.form_submit_button("Lưu quyết định", type="primary")
    if reveal:
        st.session_state[revealed_key] = True
    if st.session_state.get(revealed_key):
        with st.expander("Gợi ý AI", expanded=True):
            for label, field in zip((*names, "Lý do", "Câu hỏi pháp lý", "Cần đối chiếu"),
                                    ("candidate_expected_heuristic_ids", "candidate_excluded_heuristic_ids",
                                     "related_clause_ids", "relevant_taxonomy_codes", "candidate_label_rationale",
                                     "legal_question", "requires_cross_clause_comparison")):
                value = case[field]
                if isinstance(value, list):
                    value = ", ".join(value)
                if isinstance(value, bool):
                    value = "Có" if value else "Không"
                st.write(f"**{label}** · {value or '—'}")
    if save:
        try:
            store.save(case_id, reviewer, assessment, revision)
        except (ValueError, OSError) as error:
            st.error(str(error))
        else:
            st.session_state["saved"] = case_id
            st.rerun()
    if entries:
        with st.expander("Lịch sử quyết định của bạn"):
            st.json(entries)


def main():
    store = Store(load_inputs())
    history = store.history()
    grouped = {cid: [] for cid in store.cases}
    for (cid, _), entries in history.items():
        grouped[cid].append(entries[-1])
    statuses = {cid: case_status(entries) for cid, entries in grouped.items()}
    for column, (name, total) in zip(st.columns(4), (
        ("Đã rà", sum(s != "PENDING" for s in statuses.values())),
        ("Chưa rà", sum(s == "PENDING" for s in statuses.values())),
        ("Cần sửa", sum(any(e["assessment"]["decision"] == "REVISE" for e in es) for es in grouped.values())),
        ("Tạm hoãn", sum(any(e["assessment"]["decision"] == "DEFER" for e in es) for es in grouped.values())),
    )):
        column.metric(name, total)
    view = st.sidebar.radio("Màn hình", ("Rà từng ca", "Tiến độ và xuất dữ liệu", "Thuật ngữ"))
    if view == "Tiến độ và xuất dữ liệu":
        show_dashboard(store, grouped)
        return
    if view == "Thuật ngữ":
        for term, definition in GLOSSARY.items():
            st.write(f"**{term}** · {definition}")
        return
    reviewer = st.sidebar.text_input("Mã người rà", help="Dùng mã nhóm đã thống nhất, ví dụ SV01.").strip()
    query = st.sidebar.text_input("Tìm theo mã ca hoặc nội dung").strip().casefold()
    types = st.sidebar.multiselect("Loại tình huống", sorted({c["scenario_type"] for c in store.cases.values()}))
    states = st.sidebar.multiselect("Trạng thái", STATUSES, format_func=STATUSES.get)
    heuristic = st.sidebar.selectbox("Heuristic trong nhãn đã lưu", ["", *store.heuristics])
    available = [cid for cid, case in store.cases.items()
                 if query in (cid + " " + case["contract_text"]).casefold()
                 and (not types or case["scenario_type"] in types)
                 and (not states or statuses[cid] in states)
                 and (not heuristic or any(heuristic in e["assessment"]["expected"] + e["assessment"]["excluded"]
                                           for e in grouped[cid]))]
    if saved := st.session_state.pop("saved", None):
        st.success(f"Đã lưu {saved}.")
    if not available:
        st.info("Không có ca phù hợp với bộ lọc.")
        return

    def move(delta):
        index = available.index(st.session_state["case_picker"])
        st.session_state["case_picker"] = available[index + delta]

    if st.session_state.get("case_picker") not in available:
        st.session_state["case_picker"] = available[0]
    selected = st.selectbox("Ca", available, key="case_picker")
    index = available.index(selected)
    left, right = st.columns(2)
    left.button("Ca trước", on_click=move, args=(-1,), disabled=index == 0)
    right.button("Ca sau", on_click=move, args=(1,), disabled=index == len(available) - 1)
    show_case(store, history, selected, reviewer)


main()
