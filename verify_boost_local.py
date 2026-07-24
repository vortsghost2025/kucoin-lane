# Local verification: confirm creator_registry.json schema
import json, sys

reg_path = 'data/creator_registry.json'
with open(reg_path) as f:
    reg = json.load(f)

print('type:', type(reg).__name__)
print('entries:', len(reg))

# Show first key/value summary
for i, (cid, p) in enumerate(reg.items()):
    if i >= 5:
        break
    print('key:', cid[:24], '...')
    print('  score:', p.get('score'))
    print('  reputation_score:', p.get('reputation_score'))
    hist = p.get('token_history', []) or []
    print('  token_history len:', len(hist))
    if hist:
        print('  last token entry keys:', list(hist[-1].keys())[:8] if isinstance(hist[-1], dict) else type(hist[-1]).__name__)
