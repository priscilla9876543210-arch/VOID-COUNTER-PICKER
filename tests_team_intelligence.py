import json
from pathlib import Path
from team_intelligence import analyze_team, compare_teams
BASE=Path(__file__).resolve().parent
heroes=json.loads((BASE/'assets/heroes.json').read_text(encoding='utf-8'))
leaders=json.loads((BASE/'assets/mode_counter_leaders.json').read_text(encoding='utf-8'))
rules=json.loads((BASE/'assets/counter_rules.json').read_text(encoding='utf-8'))
team=['Mauga','Pharah','Ana','Mercy','Soldier: 76']
enemies=['Wrecking Ball','Widowmaker','Genji','Mercy','Winston']
a=analyze_team(team,enemies,'5v5',heroes,leaders,rules)
assert a['role_balance']['team_size']==5 and a['role_balance']['complete']
assert a['role_balance']['tank']==1 and a['role_balance']['support']==2
assert a['possible_pairs']==25
assert 'Counter-Index ist keine Winrate' in a['evidence_note']
assert all('published_index_sum' in x for x in a['recommendations'])
b=compare_teams(team,['Winston','Pharah','Ana','Mercy','Soldier: 76'],enemies,'5v5',heroes,leaders,rules)
assert b['evidence_comparison'] in {'A','B','gleichauf'}
assert 'keine Gewinnprognose' in b['note']
print('PASS: team size, role balance, matchup coverage, cross-role recommendations and evidence-safe team comparison.')
