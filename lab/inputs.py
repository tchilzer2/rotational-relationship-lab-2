"""Phase 5 input adapters: LLM output statistics (local Ollama model), quantum measurement samples (exact simulation),
baselines, and the Gray-code quantizer that turns a stream of values into a construct's write bits.

LLM statistics per generated token, from the top-k log-probabilities the server returns:
  entropy  = -sum q log q over the top-k probabilities renormalized to sum 1 (a top-k estimate of the entropy),
  top1     = probability of the chosen (greedy) token,
  gap      = log p(top-1) - log p(top-2), the logit gap (softmax normalization cancels in the difference).
"""
from __future__ import annotations

import json
import math
import random
import re
import urllib.request
from pathlib import Path

import numpy as np

OLLAMA = "http://localhost:11434/api/generate"
MODEL = "qwen3-vl:8b-instruct-q4_K_M"


# ---------------------------------------------------------------- prompt set (fixed, seeded)

def _primes(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


FACTS = [  # (question, accepted answers) - checked by hand
    ("What is the capital of Australia?", ["canberra"]), ("What is the capital of Canada?", ["ottawa"]),
    ("What is the capital of Brazil?", ["brasilia", "brasília"]), ("What is the capital of Turkey?", ["ankara"]),
    ("What is the capital of Switzerland?", ["bern", "berne"]), ("What is the capital of Nigeria?", ["abuja"]),
    ("What is the capital of Myanmar?", ["naypyidaw", "nay pyi taw", "naypyitaw"]),
    ("What is the capital of Kazakhstan?", ["astana"]), ("What is the capital of New Zealand?", ["wellington"]),
    ("What is the capital of Morocco?", ["rabat"]), ("What is the capital of Vietnam?", ["hanoi"]),
    ("What is the capital of Bolivia's government (seat of government)?", ["la paz"]),
    ("What is the capital of Sri Lanka's parliament (legislative capital)?", ["sri jayawardenepura kotte", "kotte"]),
    ("What is the capital of Tanzania?", ["dodoma"]), ("What is the capital of Mongolia?", ["ulaanbaatar", "ulan bator"]),
    ("What is the chemical symbol for tungsten?", ["w"]), ("What is the chemical symbol for potassium?", ["k"]),
    ("What is the chemical symbol for antimony?", ["sb"]), ("What is the chemical symbol for mercury?", ["hg"]),
    ("What is the chemical symbol for lead?", ["pb"]), ("What is the chemical symbol for tin?", ["sn"]),
    ("What is the chemical symbol for silver?", ["ag"]), ("What is the chemical symbol for sodium?", ["na"]),
    ("What is the chemical symbol for iron?", ["fe"]), ("What is the chemical symbol for gold?", ["au"]),
    ("What is the atomic number of carbon?", ["6"]), ("What is the atomic number of oxygen?", ["8"]),
    ("What is the atomic number of iron?", ["26"]), ("What is the atomic number of gold?", ["79"]),
    ("What is the atomic number of uranium?", ["92"]),
]

OPEN = ["Describe the ocean in one sentence.", "Write a short line about the night sky.",
        "Give one idea for a children's story.", "What makes a good friend? Answer briefly.",
        "Describe the smell of rain in one sentence.", "Suggest a name for a small bakery.",
        "Write a one-line poem about time.", "Describe a forest in autumn in one sentence.",
        "What is one way to relax after work?", "Invent a word and define it.",
        "Describe the color blue to someone who cannot see.", "Write a short motto for a library.",
        "Give one reason people enjoy music.", "Describe a city at dawn in one sentence.",
        "What would you plant in a small garden?", "Write a one-sentence story about a key.",
        "Describe the sound of a train in one sentence.", "Suggest a hobby for a rainy day.",
        "Write a short greeting for a new neighbor.", "Describe a mountain in one sentence."]


def prompt_set(seed: int = 5) -> list[dict]:
    """120 known-answer prompts (50 products, 20 sums, 30 facts, 20 n-th primes) and 20 open prompts."""
    rng = random.Random(seed)
    out, P = [], _primes(2000)
    for i in range(50):
        a = rng.randint(12, 99) if i < 20 else rng.randint(101, 999)
        b = rng.randint(12, 99)
        out.append(dict(kind="product", prompt=f"What is {a} times {b}? Reply with the number only.", answer=[str(a * b)]))
    for _ in range(20):
        a, b = rng.randint(1000, 9999), rng.randint(1000, 9999)
        out.append(dict(kind="sum", prompt=f"What is {a} plus {b}? Reply with the number only.", answer=[str(a + b)]))
    for q, ans in FACTS:
        out.append(dict(kind="fact", prompt=q + " Reply with the answer only.", answer=ans))
    for k in rng.sample(range(10, 120), 20):
        out.append(dict(kind="nth_prime", prompt=f"What is the {k}th prime number? Reply with the number only.",
                        answer=[str(P[k - 1])]))
    for q in OPEN:
        out.append(dict(kind="open", prompt=q, answer=None))
    for i, d in enumerate(out):
        d["id"] = i
    return out


def is_correct(response: str, answer: list[str] | None):
    if answer is None:
        return None
    r = response.strip().lower().replace(",", "")
    if answer[0].isdigit():
        m = re.search(r"-?\d+", r)
        return bool(m) and m.group(0) == answer[0]
    words = re.sub(r"[^a-zÀ-ɏ ]", " ", r)
    return any(re.search(rf"\b{re.escape(a)}\b", words) for a in answer)


# ---------------------------------------------------------------- LLM statistics

def token_stats(top: list[dict]) -> dict:
    lp = np.array(sorted((x["logprob"] for x in top), reverse=True))
    q = np.exp(lp - lp.max())
    q /= q.sum()
    ent = float(-(q * np.log(q)).sum())
    return dict(entropy=ent, top1=float(math.exp(lp[0])), gap=float(lp[0] - lp[1]) if len(lp) > 1 else float("inf"))


def ollama_generate(prompt: str, k: int = 20, num_predict: int = 48) -> dict:
    body = json.dumps(dict(model=MODEL, prompt=prompt, stream=False, logprobs=True, top_logprobs=k,
                           options=dict(temperature=0, seed=0, num_predict=num_predict))).encode()
    req = urllib.request.Request(OLLAMA, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def collect_llm(path: Path, k: int = 20) -> None:
    """One JSON line per prompt: response, correctness, and per-token (token, entropy, top1, gap)."""
    done = set()
    if path.exists():
        done = {json.loads(l)["id"] for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}
    with path.open("a", encoding="utf-8") as f:
        for d in prompt_set():
            if d["id"] in done:
                continue
            g = ollama_generate(d["prompt"], k)
            toks = [dict(token=t["token"], **token_stats(t["top_logprobs"])) for t in g.get("logprobs") or []]
            f.write(json.dumps(dict(**d, model=MODEL, top_k=k, response=g.get("response", ""),
                                    correct=is_correct(g.get("response", ""), d["answer"]), tokens=toks)) + "\n")
            f.flush()


def load_llm(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


# ---------------------------------------------------------------- Gray-code quantizer

def gray(n: int) -> int:
    return n ^ (n >> 1)


def ungray(g: int) -> int:
    n = 0
    while g:
        n ^= g
        g >>= 1
    return n


class Quantizer:
    """Quantile bins fitted on calibration values; value -> bin index -> Gray code -> `bits` write bits."""

    def __init__(self, calibration, bits: int):
        self.bits = bits
        levels = 2 ** bits
        qs = np.quantile(np.asarray(calibration, float), np.linspace(0, 1, levels + 1)[1:-1])
        self.edges = np.asarray(qs)

    def level(self, x) -> int:
        return int(np.searchsorted(self.edges, x, side="right"))

    def write_bits(self, x) -> tuple[int, ...]:
        g = gray(self.level(x))
        return tuple((g >> i) & 1 for i in range(self.bits))

    @staticmethod
    def decode(bits) -> int:
        return ungray(sum(b << i for i, b in enumerate(bits)))
