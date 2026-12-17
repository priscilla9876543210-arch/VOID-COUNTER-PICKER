import os, sys
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from main import MainWindow, HEROES, MODE_LEADERS
app=QApplication.instance() or QApplication(sys.argv)
w=MainWindow()
assert w.mode=="5v5"
assert len(HEROES)==55
assert len(MODE_LEADERS["5v5"])==55 and len(MODE_LEADERS["6v6"])==55
w.set_mode("6v6")
assert w.mode=="6v6"
w.set_role("Damage")
assert w.role=="Damage"
assert any(h["hero"]=="Vendetta" for h in HEROES if h["role"]=="Damage")
assert any(h["hero"]=="Hudson" for h in HEROES if h["role"]=="Damage")
w.select_my_hero("Vendetta")
for enemy in ["D.Va","Bastion","Genji","Wuyang","Mercy","Hudson"]:
    w.toggle_enemy(enemy)
assert len(w.enemies)==6
w._render_results()
assert w.results_grid.count() > 0
assert "TEAM-ANALYSE" in w.result_label.text()
w.team_combo.setCurrentText("Mauga")
w.add_team_hero()
w.team_combo.setCurrentText("Pharah")
w.add_team_hero()
assert w.own_team == ["Mauga", "Pharah"]
assert "EIGENES TEAM" in w.own_team_label.text()
w.set_mode("5v5")
w.clear_team()
w.close()
print("PASS: Windows GUI, 5v5/6v6, role selection, six enemy picks, team builder and live counter rendering.")
