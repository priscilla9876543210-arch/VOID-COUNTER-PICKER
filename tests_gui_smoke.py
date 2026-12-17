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
w.close()
print("PASS: PySide6 window init, role/mode selection, six enemy picks and results rendering.")
# Team analyzer regression: multiple enemies produce rendered recommendations.
w.set_role("Damage")
w.select_my_hero("Vendetta")
w.clear_enemies()
for enemy in ["D.Va", "Bastion", "Genji"]:
    w.toggle_enemy(enemy)
w._render_results()
assert w.results_grid.count() > 0
assert "TEAM-ANALYSE" in w.result_label.text()
