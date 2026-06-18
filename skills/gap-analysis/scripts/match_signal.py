#!/usr/bin/env python3
"""
match_signal.py - deterministically map the day's signal items onto gap rows, so
the agent's CLOSE / REVISE / ADD / FLAG judgment starts from candidates instead of
a blank page. This is retrieval only; the classification is the agent's job.

Inputs
------
--snapshot  gap_snapshot.json   (from snapshot_gap.py build)
--signal    signal.json         a list of the day's signal items the agent gathered:
    [
      {"id": "ECHO-9703",                # optional handle/ticket id
       "text": "Data migration shifting to Cirrius-owned via change order ...",
       "date": "2026-06-17",             # optional
       "source": "COP 6/17",             # citation handle shown in the worksheet
       "ids": ["ECHO-9703", "RFI-K-004"] # optional explicit ids to boost matching
      }, ...
    ]

Output (to --out dir)
---------------------
gap_worksheet.json  : per-row candidate signal items + unmatched-signal (ADD) list
gap_worksheet.md    : human-readable version the agent reads to make the call

Nothing is written to the sheet. The agent reads the worksheet, judges each
candidate, and writes the dated draft brief.
"""
import argparse, json, os, re, sys

STOP = set("the a an and or of to for in on at by with from is are be as it this that "
           "need needs needed will would should must can may per via not no yes new "
           "salesforce sf require required requires customer customers sow phase items "
           "item field fields record records data into onto only also each both same "
           "current state want using used use set setup configure configuration".split())
ID_RE = re.compile(r"\b(?:RFI-[A-Z]?-?\d+|ECHO-\d+|DEV-\d+)\b", re.I)


def norm(s):
    return re.sub(r"\s+", " ", str(s or "").strip().lower())


def toks(s):
    return {w for w in re.findall(r"[a-z0-9]{3,}", norm(s)) if w not in STOP}


def ids_in(text, extra=None):
    found = {m.upper() for m in ID_RE.findall(text or "")}
    for e in (extra or []):
        found.add(str(e).upper())
    return found


def row_blob(r):
    parts = [r.get("line_item", "")] + (r.get("gap_items") or []) + [r.get("requirement", "")]
    return " ".join(parts)


def score(sig_tokens, sig_ids, row_tokens, row_ids):
    if not sig_tokens and not sig_ids:
        return 0.0
    overlap = len(sig_tokens & row_tokens)
    denom = len(sig_tokens) or 1
    base = overlap / denom                       # coverage of the signal by the row
    jacc = overlap / (len(sig_tokens | row_tokens) or 1)
    s = 0.65 * base + 0.35 * jacc
    if sig_ids & row_ids:                        # explicit id appears in the row text
        s = max(s, 0.9)
    return round(s, 3)


def run(args):
    snap = json.load(open(args.snapshot))
    signal = json.load(open(args.signal))
    if isinstance(signal, dict) and "items" in signal:
        signal = signal["items"]

    rows = snap.get("rows", [])
    for r in rows:
        r["_tok"] = toks(row_blob(r))
        r["_ids"] = ids_in(row_blob(r))

    threshold = args.threshold
    per_row = {r["row_key"]: [] for r in rows}
    sig_best = []  # (signal_index, best_score)

    for si, s in enumerate(signal):
        stoks = toks((s.get("text", "") + " " + s.get("id", "")))
        sids = ids_in(s.get("text", ""), (s.get("ids") or []) + ([s["id"]] if s.get("id") else []))
        best = 0.0
        for r in rows:
            sc = score(stoks, sids, r["_tok"], r["_ids"])
            if sc >= threshold:
                per_row[r["row_key"]].append({
                    "signal_index": si, "id": s.get("id", ""), "score": sc,
                    "date": s.get("date", ""), "source": s.get("source", ""),
                    "text": s.get("text", ""),
                })
            best = max(best, sc)
        sig_best.append((si, best))

    for k in per_row:
        per_row[k].sort(key=lambda c: c["score"], reverse=True)

    unmatched = [{"signal_index": si, "id": signal[si].get("id", ""),
                  "date": signal[si].get("date", ""), "source": signal[si].get("source", ""),
                  "best_score": round(b, 3), "text": signal[si].get("text", "")}
                 for si, b in sig_best if b < threshold]

    os.makedirs(args.out, exist_ok=True)
    wj = {"threshold": threshold,
          "matched_rows": {k: v for k, v in per_row.items() if v},
          "unmatched_signal_add_candidates": unmatched}
    json.dump(wj, open(os.path.join(args.out, "gap_worksheet.json"), "w"), indent=2, ensure_ascii=False)

    # markdown
    L = ["# Gap worksheet (candidates only - agent classifies)",
         f"_snapshot tab: {snap.get('source',{}).get('tab','?')} | signal items: {len(signal)} | match threshold: {threshold}_",
         "", "Each row below has signal that *might* touch it. You decide CLOSE / REVISE /",
         "ADD / FLAG / no-action, quote the matched span, and set confidence.", ""]
    name_by_key = {r["row_key"]: r["line_item"] for r in rows}
    matched_any = False
    for r in rows:
        cands = per_row[r["row_key"]]
        if not cands:
            continue
        matched_any = True
        L.append(f"## {r['line_item']}  ({r['row_key']})")
        if r.get("gap_items"):
            L.append(f"_current gap bullets: {len(r['gap_items'])}_")
        for c in cands[:6]:
            tag = f"[{c['id']}] " if c["id"] else ""
            snippet = re.sub(r"\s+", " ", c["text"])[:240]
            L.append(f"- ({c['score']}) {tag}{c['source']} {c['date']}: {snippet}")
        L.append("")
    if not matched_any:
        L.append("_No signal item crossed the threshold against any existing gap row._\n")

    L.append("## Unmatched signal -> ADD candidates (no existing row)")
    if unmatched:
        for u in unmatched:
            tag = f"[{u['id']}] " if u["id"] else ""
            snippet = re.sub(r"\s+", " ", u["text"])[:240]
            L.append(f"- (best {u['best_score']}) {tag}{u['source']} {u['date']}: {snippet}")
    else:
        L.append("_none - every signal item matched an existing row._")
    L.append("")
    open(os.path.join(args.out, "gap_worksheet.md"), "w").write("\n".join(L))

    print(f"Worksheet written to {args.out}")
    print(f"  rows with candidates: {sum(1 for v in per_row.values() if v)}")
    print(f"  ADD candidates (unmatched signal): {len(unmatched)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Map signal items onto gap rows (retrieval only).")
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--signal", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--threshold", type=float, default=0.12)
    args = ap.parse_args()
    sys.exit(run(args))


if __name__ == "__main__":
    main()
