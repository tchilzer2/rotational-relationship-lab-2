"""Run the self-checks, E30, Phase 5 (E31-E36) and Phase 6 (E37-E41). Usage: python run_all.py [--llm]

The LLM statistics (results/E34_llm_stats.jsonl) are read from the saved file; --llm collects them again from the
local Ollama model first (needs Ollama with qwen3-vl:8b-instruct-q4_K_M; about 6 minutes). E35 takes the longest
(statevector simulation of up to 23 qubits)."""
import subprocess
import sys

steps = [["tests/test_core.py"], ["tests/test_nodes.py"],
         ["experiments/e30_inner_without_7_full.py", "6", "2000"],
         ["experiments/p5_write_law_explore.py"], ["tests/test_engine.py"],
         ["experiments/e31_parts.py"], ["experiments/e32_e33_engine_laws.py"], ["experiments/e32f_direct_addressing.py"],
         ["experiments/e33c_profiles.py"], ["experiments/e34_streams.py"], ["experiments/e35_quantum.py"],
         ["experiments/e36_before_after.py"], ["experiments/make_charts_phase5.py"],
         ["tests/test_qfields.py"], ["experiments/e37_e39_fields.py"], ["experiments/e40_accuracy.py"],
         ["experiments/e41_cse.py"], ["experiments/e41c_three_bit_orders.py"], ["experiments/e42_hardware.py", "score"], ["experiments/e43_hardware.py", "score"],
         ["experiments/e44_hardware_analysis.py"],
         ["experiments/make_charts_phase6.py"]]
if "--llm" in sys.argv:
    steps.insert(4, ["experiments/e34_collect_llm.py"])
failed = []
for s in steps:
    print("\n==>", " ".join(s), flush=True)
    if subprocess.call([sys.executable, *s]) != 0:
        failed.append(s[0])
print("\nfailed:", failed if failed else "none")
sys.exit(1 if failed else 0)
