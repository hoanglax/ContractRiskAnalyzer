"""Compare offline selectors. This module is never imported by the application."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import file_digest
import math
import os
from pathlib import Path
import platform
import statistics
import sys
import time
import unicodedata

from labels import COHORT, HERE, SOURCE, digest, encode, freeze, read, reconcile

ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from application.modules.context_packet.models import ReasoningGuidance, SelectionReason, encode as packet_encode
from application.modules.explain.packet_context import DOMAIN, INSTRUCTIONS, VERIFIED_CITATION_INSTRUCTIONS, message_size
from application.modules.heuristic_memory import Clause, HeuristicRetriever, load
from application.modules.heuristic_memory.rental_matching import RULES, Passage, normalize
from application.modules.taxonomy import taxonomy

MODEL = "intfloat/multilingual-e5-base"
REVISION = "d128750597153bb5987e10b1c3493a34e5a4502a"
K = 2
GUIDANCE_BYTES = 2000
PROMPT_BYTES = 11744
METHODS = ("exact_v2", "taxonomy_only", "hybrid")
HARD_NEGATIVE_TYPES = {"negative", "negation"}


def canonical(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


class LocalE5:
    kind = "local_multilingual_e5"
    minimum = 0.77

    def __init__(self, snapshot):
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        required = ("config.json", "tokenizer.json", "tokenizer_config.json", "model.safetensors")
        if snapshot.name != REVISION or not all((snapshot / name).is_file() for name in required):
            raise FileNotFoundError("The pinned local E5 snapshot is incomplete or absent.")
        import torch
        import transformers
        from transformers import AutoModel, AutoTokenizer
        torch.set_num_threads(2)
        self.torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False)
        self.model = AutoModel.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False,
                                               use_safetensors=True).eval()
        config = self.model.config
        if config.model_type != "xlm-roberta" or config.hidden_size != 768:
            raise ValueError("Unexpected E5 model configuration.")
        fingerprint = {}
        for name in required:
            with (snapshot / name).open("rb") as file:
                fingerprint[name] = file_digest(file, "sha256").hexdigest()
        self.metadata = dict(kind=self.kind, model=MODEL, revision=REVISION, files_sha256=fingerprint,
                             torch=torch.__version__, transformers=transformers.__version__,
                             device="cpu", threads=2, dimensions=768, max_tokens=512)

    def encode(self, texts, prefix):
        torch = self.torch
        vectors = []
        with torch.inference_mode():
            for start in range(0, len(texts), 16):
                batch = self.tokenizer([prefix + canonical(text) for text in texts[start:start + 16]],
                                       padding=True, truncation=True, max_length=512, return_tensors="pt")
                state = self.model(**batch).last_hidden_state
                mask = batch.attention_mask.unsqueeze(-1).to(state.dtype)
                pooled = (state * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1)
                vectors.extend(torch.nn.functional.normalize(pooled, dim=1).tolist())
        return vectors

    @staticmethod
    def similarity(a, b):
        return sum(x * y for x, y in zip(a, b))


class LexicalFallback:
    kind = "character_trigram_hybrid"
    minimum = 0.10
    metadata = {"kind": kind, "semantic_embeddings_evaluated": False}

    def encode(self, texts, prefix):
        result = []
        for text in texts:
            value = normalize(text)
            grams = Counter(value[i:i + 3] for i in range(len(value) - 2))
            scale = math.sqrt(sum(n * n for n in grams.values())) or 1
            result.append({gram: count / scale for gram, count in grams.items()})
        return result

    @staticmethod
    def similarity(a, b):
        return sum(value * b.get(gram, 0) for gram, value in a.items())


def negative_evidence(h, passage):
    rule = RULES.get(h.id)
    excluded = passage.find(h.exclusions, positive=False)
    distractors = passage.find(rule.distractors, positive=False) if rule else set()
    phrases = tuple(dict.fromkeys(
        (*h.vocabulary, *(p for group in h.triggers for p in group),
         *(p for group in rule.aliases for p in group)) if rule else
        (*h.vocabulary, *(p for group in h.triggers for p in group))
    ))
    raw = passage.find(phrases, positive=False)
    affirmative = passage.find(phrases)
    negated = raw - affirmative
    return dict(excluded=sorted(excluded), distractors=sorted(distractors), negated=sorted(negated),
                negation_only=bool(negated and not affirmative))


class Experiment:
    def __init__(self, knowledge, tax, encoder):
        self.knowledge = knowledge
        self.tax = tax
        self.encoder = encoder
        self.exact = HeuristicRetriever(knowledge, tax=tax)
        self.entries = {h.id: h for h in knowledge.heuristics}
        self.groups = {h.id: set(h.categories) | {tax.by_code[code].group for code in h.risk_codes}
                       for h in knowledge.heuristics}
        docs = [" ".join((h.title, h.description, *h.required_context, *h.cross_clause_checks,
                          *h.reasoning_checklist, h.expected_behavior,
                          *(tax.by_code[code].name for code in h.risk_codes), *h.vocabulary))
                for h in knowledge.heuristics]
        self.bank = dict(zip(self.entries, encoder.encode(docs, "passage: ")))

    def code_matches(self, h, codes):
        return sorted(set(h.risk_codes) & codes), sorted(self.groups[h.id] & {
            self.tax.by_code[code].group for code in codes
        })

    def rank(self, method, case):
        clauses = case["clauses"]
        codes = set(case["assumed_risk_codes"])
        if method == "exact_v2":
            return [dict(id=hit.id, codes=list(hit.matched_codes), groups=list(hit.matched_categories),
                         clause_ids=list(hit.matched_clause_ids), triggers=hit.matched_triggers,
                         vocabulary=hit.matched_vocabulary)
                    for hit in self.exact.select(domain=DOMAIN, clauses=[Clause(p["clause_id"], p["text"]) for p in clauses],
                                                 risk_codes=codes, top_k=len(self.entries), include_drafts=True)], {}
        if method == "taxonomy_only":
            matches = [(h.id, *self.code_matches(h, codes)) for h in self.entries.values()]
            return [dict(id=hid, codes=exact, groups=groups, clause_ids=[])
                    for hid, exact, groups in sorted(matches, key=lambda row: (-len(row[1]), -len(row[2]), row[0]))
                    if exact], {}

        # All singles and adjacent pairs are embedded once for a case. A pair must
        # have a sufficiently similar single anchor and no explicitly vetoed clause.
        passages = [Passage(p["clause_id"], normalize(p["text"])) for p in clauses]
        texts = [p["text"] for p in clauses]
        windows = [(i,) for i in range(len(texts))] + [(i, i + 1) for i in range(len(texts) - 1)]
        vectors = self.encoder.encode([" ".join(texts[i] for i in window) for window in windows], "query: ")
        ranked, diagnostics = [], {}
        for h in self.entries.values():
            exact, groups = self.code_matches(h, codes)
            signals = [negative_evidence(h, p) for p in passages]
            scores = [round(self.encoder.similarity(self.bank[h.id], vector), 6) for vector in vectors]
            options = []
            for window, similarity in zip(windows, scores):
                if any(s["excluded"] or s["distractors"] or s["negation_only"] for s in (signals[i] for i in window)):
                    continue
                anchor = max(scores[i] for i in window)
                if anchor < self.encoder.minimum:
                    continue
                triggers = [sorted(set().union(*(passages[i].find(group) for i in window))) for group in h.triggers]
                value = round(0.75 * anchor + 0.25 * similarity + 0.02 * bool(exact)
                              + 0.01 * bool(groups) + 0.005 * any(triggers), 6)
                options.append(dict(id=h.id, codes=exact, groups=groups, score=value, anchor_similarity=anchor,
                                    triggers=triggers, clause_ids=[passages[i].id for i in window]))
            diagnostics[h.id] = dict(best_unfiltered_similarity=max(scores, default=None), positive_windows=len(options),
                                     negative_by_clause={p.id: s for p, s in zip(passages, signals)
                                                         if s["excluded"] or s["distractors"] or s["negated"]})
            if options:
                ranked.append(min(options, key=lambda row: (-row["score"], len(row["clause_ids"]), row["clause_ids"])))
        return sorted(ranked, key=lambda row: (-row["score"], row["id"])), diagnostics

    def guide(self, row):
        h = self.entries[row["id"]]
        reason = SelectionReason(tuple(row["codes"]), tuple(row["groups"]), tuple(map(tuple, row.get("triggers", []))),
                                 tuple(row.get("vocabulary", [])), tuple(row["clause_ids"]))
        return asdict(ReasoningGuidance(h.id, h.version, self.knowledge.version, h.provenance.status, reason,
                                       h.required_context, h.cross_clause_checks,
                                       h.reasoning_checklist, h.expected_behavior))

    def pack(self, ranked, case):
        selected, skipped, guides = [], [], []

        def sizes(guidance):
            data = {"contract": case["clauses"], "assumed_risk_codes": case["assumed_risk_codes"],
                    "legal_passages": [], "guidance": guidance}
            messages = [{"role": "system", "content": INSTRUCTIONS + VERIFIED_CITATION_INSTRUCTIONS},
                        {"role": "user", "content": packet_encode(data)}]
            return len(packet_encode(guidance).encode("utf-8")), message_size(messages)

        for row in ranked:
            if len(selected) == K:
                break
            candidate = guides + [self.guide(row)]
            guidance_bytes, prompt_bytes = sizes(candidate)
            if guidance_bytes > GUIDANCE_BYTES or prompt_bytes > PROMPT_BYTES:
                skipped.append(row["id"])
                continue
            selected.append(row["id"])
            guides = candidate
        guidance_bytes, prompt_bytes = sizes(guides)
        return dict(selected=selected, budget_skipped=skipped, guidance_bytes=guidance_bytes, prompt_bytes=prompt_bytes)


def metrics(choices, reference, ids):
    def ratio(n, d):
        return round(n / d, 6) if d else None

    pairs = [(set(row["selected"]), set(reference[cid])) for cid, row in choices.items() if cid in reference]
    if not pairs:
        return None
    tp = sum(len(found & ref) for found, ref in pairs)
    fp = sum(len(found - ref) for found, ref in pairs)
    fn = sum(len(ref - found) for found, ref in pairs)
    negatives = sum(len(ids) - len(ref) for _, ref in pairs)
    candidate_tp = sum(len({entry["id"] for entry in row.get("ranked", [])} & set(reference[cid]))
                       for cid, row in choices.items() if cid in reference)
    return dict(cases=len(pairs), tp=tp, fp=fp, fn=fn, precision_at_2=ratio(tp, K * len(pairs)),
                returned_precision=ratio(tp, tp + fp), recall_at_2=ratio(tp, tp + fn), fn_rate=ratio(fn, tp + fn),
                pre_cut_candidate_recall=ratio(candidate_tp, tp + fn),
                fp_rate=ratio(fp, negatives), no_relevant_cases=sum(not label for _, label in pairs),
                correct_empty=sum(not found and not label for found, label in pairs))


def evaluate(cohort, experiment, human):
    e6_path = SOURCE.parent / "e6_provisional/evaluation-results.json"
    e6 = read(e6_path)["cohorts"]["primary_ai_prereview"]
    with e6_path.open("rb") as stream:
        provisional_hash = file_digest(stream, "sha256").hexdigest()
    provisional = {cid: row["expected"] for cid, row in e6["runs"]["A"]["cases"].items()}
    truth = {row["case_id"]: row["final_ids"] for row in human["cases"]} if human["complete"] else None
    details, diagnostics, timing = {}, {}, {}
    hard = {row["case_id"] for row in cohort["cases"] if row["scenario_type"] in HARD_NEGATIVE_TYPES}
    paraphrase = {row["case_id"] for row in cohort["cases"] if row["scenario_type"] == "paraphrase"}
    ids = cohort["heuristic_ids"]
    for method in METHODS:
        rows, repeats, perturbations, elapsed = {}, 0, 0, []
        for case in cohort["cases"]:
            cid = case["case_id"]
            start = time.perf_counter()
            ranked, clues = experiment.rank(method, case)
            row = experiment.pack(ranked, case)
            elapsed.append((time.perf_counter() - start) * 1000)
            rows[cid] = row | {"ranked": ranked, "negative_evidence": clues,
                               "provisional_missing": sorted(set(provisional[cid]) - set(row["selected"]))
                               if cid in provisional else None,
                               "provisional_extra": sorted(set(row["selected"]) - set(provisional[cid]))
                               if cid in provisional else None}
            repeat, _ = experiment.rank(method, case)
            repeats += row["selected"] == experiment.pack(repeat, case)["selected"]
            perturbed = case | {"clauses": [p | {"text": unicodedata.normalize("NFD", p["text"])}
                                            for p in case["clauses"]],
                                "assumed_risk_codes": list(reversed(case["assumed_risk_codes"]))}
            other, _ = experiment.rank(method, perturbed)
            perturbations += row["selected"] == experiment.pack(other, perturbed)["selected"]
        details[method] = rows
        timing[method] = dict(cases=len(elapsed), median_ms=round(statistics.median(elapsed), 3),
                              p95_ms=round(sorted(elapsed)[math.ceil(0.95 * len(elapsed)) - 1], 3),
                              total_ms=round(sum(elapsed), 3))
        diagnostics[method] = dict(
            provisional=dict(overall=metrics(rows, provisional, ids),
                             hard_negatives=metrics({c: rows[c] for c in sorted(hard)}, provisional, ids),
                             paraphrases=metrics({c: rows[c] for c in sorted(paraphrase)}, provisional, ids)),
            independent=None if truth is None else dict(overall=metrics(rows, truth, ids),
                hard_negatives=metrics({c: rows[c] for c in sorted(hard)}, truth, ids),
                paraphrases=metrics({c: rows[c] for c in sorted(paraphrase)}, truth, ids)),
            stable_repeats=repeats, stable_nfd_and_code_order=perturbations, cohort_cases=len(rows),
            total_selected=sum(len(row["selected"]) for row in rows.values()),
            budget_skips=sum(len(row["budget_skipped"]) for row in rows.values()),
            max_guidance_bytes=max(row["guidance_bytes"] for row in rows.values()),
            median_guidance_bytes=statistics.median(row["guidance_bytes"] for row in rows.values()),
            max_prompt_bytes=max(row["prompt_bytes"] for row in rows.values()),
        )
    return dict(cohort_sha256=digest(cohort), encoder=experiment.encoder.metadata,
                configuration=dict(top_k=K, anchor_minimum=experiment.encoder.minimum, guidance_bytes=GUIDANCE_BYTES,
                                   prompt_bytes=PROMPT_BYTES, taxonomy_codes="assumed; not live Detection",
                                   evidence="single clauses and adjacent pairs, no reviewer hints or legal passages"),
                labels=dict(independent_complete=human["complete"], reviewers=human["reviewers"],
                            status_counts=dict(Counter(row["status"] for row in human["cases"])),
                            provisional_origin="Frozen E6 AI pre-review; diagnostic only", provisional_cases=len(provisional),
                            provisional_source_sha256=provisional_hash),
                metrics=diagnostics, cases=details), timing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path.home() / ".cache/huggingface/hub/models--intfloat--multilingual-e5-base/snapshots" / REVISION
    parser.add_argument("--snapshot", type=Path, default=default)
    parser.add_argument("--encoder", choices=("auto", "e5", "lexical"), default="auto")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--review", type=Path, action="append", default=[])
    parser.add_argument("--adjudications", type=Path)
    parser.add_argument("--out", type=Path, default=HERE / "results-v1.json")
    parser.add_argument("--timing", type=Path, default=HERE / "timing-v1.json")
    args = parser.parse_args()
    cohort = read(COHORT)
    if cohort != freeze():
        raise SystemExit("Cohort provenance changed. Use a new evaluation version.")
    start = time.perf_counter()
    if args.encoder == "lexical":
        encoder = LexicalFallback()
    else:
        try:
            encoder = LocalE5(args.snapshot)
        except (ImportError, OSError) as exc:
            if args.encoder == "e5":
                raise
            encoder = LexicalFallback()
            encoder.metadata = {**encoder.metadata, "fallback_reason": type(exc).__name__}
    tax = taxonomy.load()
    experiment = Experiment(load(tax=tax), tax, encoder)
    setup_ms = round((time.perf_counter() - start) * 1000, 3)
    human = reconcile(cohort, [read(path) for path in args.review],
                      read(args.adjudications) if args.adjudications else None)
    result, timing = evaluate(cohort, experiment, human)
    if args.check:
        if args.out.read_bytes() != encode(result):
            raise SystemExit("Deterministic result differs.")
    else:
        args.out.write_bytes(encode(result))
        args.timing.write_bytes(encode(dict(setup_and_index_ms=setup_ms, python=platform.python_version(),
                                            platform=platform.platform(), methods=timing)))
    print(f"{encoder.kind}: {len(cohort['cases'])} cases, independent labels complete={human['complete']}")


if __name__ == "__main__":
    main()
