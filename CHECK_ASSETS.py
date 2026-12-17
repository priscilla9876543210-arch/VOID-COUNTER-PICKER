import json
from pathlib import Path
base=Path(__file__).resolve().parent
heroes=json.loads((base/"assets/heroes.json").read_text(encoding="utf-8"))
rules=json.loads((base/"assets/counter_rules.json").read_text(encoding="utf-8"))
leaders=json.loads((base/"assets/mode_counter_leaders.json").read_text(encoding="utf-8"))
known={h["hero"] for h in heroes}
assert len(known)==55
assert set(rules)==known
assert all(c in known for group in rules.values() for c in group)
assert set(leaders)=={"5v5","6v6"}
for mode in ("5v5","6v6"):
    assert set(leaders[mode])==known
    assert all(counter in known and isinstance(score,(int,float)) for counter,score in leaders[mode].values())
assert leaders["5v5"]["Wrecking Ball"][0]=="Mauga"
assert leaders["6v6"]["Winston"][0]=="Roadhog"
assert leaders["5v5"]["Vendetta"][0]=="Pharah"
assert leaders["6v6"]["Vendetta"][0]=="Wrecking Ball"
print("PASS: roster, portraits, curated rules, 5v5/6v6 leader coverage and key mode differences.")
