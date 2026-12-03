"""E34 input collection: run the fixed prompt set through the local model and save per-token statistics.

Resumable: prompts already in the file are skipped. Usage: python experiments/e34_collect_llm.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.inputs import collect_llm, load_llm, prompt_set  # noqa
from lab.record import RESULTS  # noqa

path = RESULTS / "E34_llm_stats.jsonl"
collect_llm(path)
rows = load_llm(path)
known = [r for r in rows if r["correct"] is not None]
print(f"{len(rows)} prompts of {len(prompt_set())}; known-answer correct {sum(r['correct'] for r in known)}/{len(known)};"
      f" tokens {sum(len(r['tokens']) for r in rows)}")
for kind in ("product", "sum", "fact", "nth_prime"):
    k = [r for r in known if r["kind"] == kind]
    print(f"  {kind:10s} {sum(r['correct'] for r in k)}/{len(k)}")
