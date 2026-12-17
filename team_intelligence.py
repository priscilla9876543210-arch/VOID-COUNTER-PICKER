"""VØID Counter Picker team analysis engine.

Published top-counter indices and qualitative rules are intentionally kept separate.
Role balance and coverage are descriptive heuristics, not win-probability estimates.
"""
from collections import Counter


def analyze_team(team, enemies, mode, heroes, leaders, rules):
    hero_roles = {h["hero"]: h["role"] for h in heroes}
    team = list(dict.fromkeys(team))
    enemies = list(dict.fromkeys(enemies))
    role_counts = Counter(hero_roles.get(h, "Unassigned") for h in team)
    expected = 5 if mode == "5v5" else 6
    role_balance = {
        "team_size": len(team), "expected_size": expected,
        "complete": len(team) == expected,
        "tank": role_counts.get("Tank", 0),
        "damage": role_counts.get("Damage", 0),
        "support": role_counts.get("Support", 0),
        "unassigned": role_counts.get("Unassigned", 0),
    }
    # Transparent composition heuristic: reports role coverage only; does not claim synergy stats.
    present = sum(role_counts.get(r, 0) > 0 for r in ("Tank", "Damage", "Support"))
    composition_notes = []
    if role_balance["tank"] == 0: composition_notes.append("Kein Tank ausgewählt – Frontline/Space-Kontrolle könnte fehlen.")
    if role_balance["support"] == 0: composition_notes.append("Kein Support ausgewählt – Heilung und Utility könnten fehlen.")
    if role_balance["damage"] == 0: composition_notes.append("Kein Damage-Held ausgewählt – direkter Eliminierungsdruck könnte fehlen.")
    if len(team) < expected: composition_notes.append(f"Team unvollständig: {len(team)}/{expected} Plätze belegt.")
    if role_balance["unassigned"]: composition_notes.append("Mindestens ein Held hat keine bestätigte Rollen-Zuordnung.")
    if not composition_notes: composition_notes.append("Alle drei Rollen sind vertreten. Das ist Rollenabdeckung, kein gemessener Synergiewert.")

    scored = []
    mode_data = leaders.get(mode, {})
    for candidate in heroes:
        name = candidate["hero"]
        stat_hits, qualitative_hits = [], []
        for enemy in enemies:
            top = mode_data.get(enemy)
            if top and top[0] == name:
                stat_hits.append({"enemy": enemy, "index": float(top[1])})
            rule = rules.get(enemy, {}).get(name)
            if rule and float(rule.get("score", 0)) > 0:
                qualitative_hits.append({"enemy": enemy, "why": rule.get("why", "")})
        if stat_hits or qualitative_hits:
            # Ranking prioritizes measured published indices; qualitative coverage is a tie-break only.
            total = sum(x["index"] for x in stat_hits)
            scored.append({"hero": name, "role": candidate["role"], "published_index_sum": round(total, 2),
                           "statistical_hits": stat_hits, "qualitative_hits": qualitative_hits,
                           "statistical_coverage": len(stat_hits),
                           "qualitative_coverage": len(qualitative_hits),
                           "rank_key": (total, len(stat_hits), len(qualitative_hits))})
    scored.sort(key=lambda x: x["rank_key"], reverse=True)
    for item in scored: item.pop("rank_key", None)

    team_hits = []
    for hero in team:
        found = next((x for x in scored if x["hero"] == hero), None)
        if found: team_hits.append(found)
    stat_pairs = sum(len(x["statistical_hits"]) for x in team_hits)
    qualitative_pairs = sum(len(x["qualitative_hits"]) for x in team_hits)
    possible_pairs = len(team) * len(enemies)
    return {
        "mode": mode, "team": team, "enemies": enemies,
        "role_balance": role_balance, "role_coverage": present,
        "composition_notes": composition_notes,
        "recommendations": scored, "team_matchups": team_hits,
        "statistical_pairs": stat_pairs, "qualitative_pairs": qualitative_pairs,
        "possible_pairs": possible_pairs,
        "evidence_note": "Counter-Index ist keine Winrate. Rollenhinweise sind heuristisch; fehlende Paarwerte werden nicht erfunden.",
    }


def compare_teams(team_a, team_b, enemies, mode, heroes, leaders, rules):
    a = analyze_team(team_a, enemies, mode, heroes, leaders, rules)
    b = analyze_team(team_b, enemies, mode, heroes, leaders, rules)
    def key(x):
        # Compare only published top-counter evidence, with coverage as secondary signal.
        return (x["statistical_pairs"], x["qualitative_pairs"])
    winner = "A" if key(a) > key(b) else "B" if key(b) > key(a) else "gleichauf"
    return {"team_a": a, "team_b": b, "evidence_comparison": winner,
            "note": "Vergleich basiert nur auf verfügbaren Top-Counter-Treffern und qualitativen Regeln; keine Gewinnprognose."}
