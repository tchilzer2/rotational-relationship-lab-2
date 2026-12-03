"""Run the self-checks, E30 and the Phase 5 exploration. Usage: python run_all.py"""
import subprocess
import sys

steps = [["tests/test_core.py"], ["tests/test_nodes.py"],
         ["experiments/e30_inner_without_7_full.py", "6", "2000"],
         ["experiments/p5_write_law_explore.py"]]
failed = []
for s in steps:
    print("\n==>", " ".join(s), flush=True)
    if subprocess.call([sys.executable, *s]) != 0:
        failed.append(s[0])
print("\nfailed:", failed if failed else "none")
sys.exit(1 if failed else 0)
