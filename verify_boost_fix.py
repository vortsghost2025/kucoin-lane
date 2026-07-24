"""Verify creator_intel boost fix — bypass __init__.py to avoid import errors."""
import importlib.util
import json
from pathlib import Path

# Load creator_intel directly
spec = importlib.util.spec_from_file_location(
    "creator_intel",
    Path(__file__).parent / "src" / "intelligence" / "creator_intel.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
get_creator_boost = mod.get_creator_boost

# Load registry
reg_path = Path(__file__).parent / "data" / "creator_registry.json"
with open(reg_path) as f:
    reg = json.load(f)

passed = True

# Test 1: direct creator_id lookup for alpha creators
alpha = [(cid, p) for cid, p in reg.items() if p.get('score', 0) >= 0.3][:5]
print(f"Alpha creators in registry: {len(alpha)}")
for cid, p in alpha:
    boost = get_creator_boost(cid)
    expected = p.get('score', 0)
    ok = abs(boost - expected) < 0.001
    print(f"  {cid[:20]}... score={expected:.3f} boost={boost:.3f} {'OK' if ok else 'FAIL'}")
    if not ok:
        passed = False

# Test 2: unknown creator returns 0
boost_unknown = get_creator_boost('unknown')
print(f"  unknown boost={boost_unknown:.3f} {'OK' if boost_unknown == 0 else 'FAIL'}")
if boost_unknown != 0:
    passed = False

# Test 3: bogus address returns 0
boost_bogus = get_creator_boost('boguswalletaddress')
print(f"  bogus boost={boost_bogus:.3f} {'OK' if boost_bogus == 0 else 'FAIL'}")
if boost_bogus != 0:
    passed = False

print(f"\n{'ALL PASSED' if passed else 'SOME FAILED'}")
import sys
sys.exit(0 if passed else 1)
