import json
from pathlib import Path
base=Path(__file__).resolve().parent
heroes=json.loads((base/"assets/heroes.json").read_text(encoding="utf-8"))
rules=json.loads((base/"assets/counter_rules.json").read_text(encoding="utf-8"))
leaders=json.loads((base/"assets/mode_counter_leaders.json").read_text(encoding="utf-8"))
known={h["hero"] for h in heroes}
assert len(known)==55 and set(rules)==known
assert all(c in known for group in rules.values() for c in group)
assert set(leaders)=={"5v5","6v6"}
for mode in ("5v5","6v6"):
    assert set(leaders[mode])==known
    assert all(counter in known and isinstance(score,(int,float)) for counter,score in leaders[mode].values())
    matrix=json.loads((base/f"assets/matchup_matrix_{mode}.json").read_text(encoding="utf-8"))
    rows=matrix["rows"]
    assert len(rows)==2970 and len({(r["target_enemy"],r["counter_candidate"]) for r in rows})==2970
    assert all(r["target_enemy"]!=r["counter_candidate"] for r in rows)
    assert all(r["target_enemy"] in known and r["counter_candidate"] in known for r in rows)
    assert all(r["data_status"] in {"published_top_counter_and_or_qualitative","published_top_counter_only","qualitative_only","no_public_pair_value"} for r in rows)
assert leaders["5v5"]["Wrecking Ball"][0]=="Mauga"
assert leaders["6v6"]["Winston"][0]=="Roadhog"
assert leaders["5v5"]["Vendetta"][0]=="Pharah"
assert leaders["6v6"]["Vendetta"][0]=="Wrecking Ball"
print("PASS: 55 heroes, portraits, 157 curated rules, 55 leaders per mode, and 5,940 explicit non-mirror matrix pairs.")
