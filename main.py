import json, os, sys
from pathlib import Path
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QIcon, QFont
from team_intelligence import analyze_team, compare_teams
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QGridLayout, QFrame, QScrollArea, QButtonGroup, QComboBox,
    QMessageBox, QSplitter, QStackedWidget, QToolButton
)

BASE = Path(__file__).resolve().parent
ASSET = BASE / "assets"
HERO_DIR = ASSET / "hero_portraits"
HEROES = json.loads((ASSET / "heroes.json").read_text(encoding="utf-8"))
RULES = json.loads((ASSET / "counter_rules.json").read_text(encoding="utf-8"))
MODE_LEADERS = json.loads((ASSET / "mode_counter_leaders.json").read_text(encoding="utf-8"))
ROLES = ["Tank", "Damage", "Support"]
MODE_SIZES = {"5v5": 5, "6v6": 6}

def hero_image(hero, size=64):
    info = next((h for h in HEROES if h["hero"] == hero), None)
    if not info:
        return QIcon()
    path = HERO_DIR / info["file"]
    if not path.exists():
        return QIcon()
    pix = QPixmap(str(path))
    return QIcon(pix.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))

def matchup_score(candidate, enemy):
    entry = RULES.get(enemy, {}).get(candidate)
    return entry or {"score": 0, "why": ""}

class HeroTile(QToolButton):
    def __init__(self, hero, selected=False, parent=None):
        super().__init__(parent)
        self.hero = hero
        self.setCheckable(True)
        self.setChecked(selected)
        self.setIcon(hero_image(hero, 76))
        self.setIconSize(QSize(76, 76))
        self.setText(hero)
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setMinimumSize(112, 122)
        self.setCursor(Qt.PointingHandCursor)
        self.setProperty("heroTile", True)
        self.setAccessibleName(hero)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VØID COUNTER PICKER")
        icon_path = ASSET / "void_icon.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.resize(1440, 920)
        self.setMinimumSize(1120, 760)
        self.mode = "5v5"
        self.role = "Damage"
        self.my_hero = "Vendetta"
        self.enemies = []
        self.own_team = []
        self._build()
        self._refresh_all()

    def _build(self):
        central = QWidget()
        central.setObjectName("root")
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(24, 18, 24, 20)
        outer.setSpacing(16)

        header = QHBoxLayout()
        brand = QHBoxLayout()
        logo_path = ASSET / "void_access_logo_transparent.png"
        if logo_path.exists():
            logo = QLabel()
            pix = QPixmap(str(logo_path))
            logo.setPixmap(pix.scaledToHeight(46, Qt.SmoothTransformation))
            logo.setFixedHeight(50)
            brand.addWidget(logo)
        brand_text = QVBoxLayout()
        title = QLabel("<span style='color:#A879FF'>COUNTER PICKER</span>")
        title.setObjectName("brand")
        subtitle = QLabel("OVERWATCH 2  /  TEAM MATCHUP INTELLIGENCE")
        subtitle.setObjectName("subtle")
        brand_text.addWidget(title); brand_text.addWidget(subtitle)
        brand.addLayout(brand_text)
        header.addLayout(brand); header.addStretch()
        self.mode_buttons = {}
        for mode in ("5v5", "6v6"):
            b = QPushButton(mode); b.setCheckable(True); b.setProperty("modeButton", True)
            b.clicked.connect(lambda checked, m=mode: self.set_mode(m))
            self.mode_buttons[mode] = b; header.addWidget(b)
        outer.addLayout(header)

        line = QFrame(); line.setFrameShape(QFrame.HLine); line.setObjectName("line")
        outer.addWidget(line)

        top = QHBoxLayout()
        self.role_buttons = {}
        for role in ROLES:
            b = QPushButton(role.upper()); b.setCheckable(True); b.setProperty("roleButton", True)
            b.clicked.connect(lambda checked, r=role: self.set_role(r))
            self.role_buttons[role] = b; top.addWidget(b)
        top.addStretch()
        self.status = QLabel("WÄHLE DEINEN HELDEN UND DAS GEGNERTEAM")
        self.status.setObjectName("subtle")
        top.addWidget(self.status)
        outer.addLayout(top)

        team_row = QHBoxLayout()
        team_title = QLabel("EIGENES TEAM")
        team_title.setStyleSheet("color:#c5a5ff;font-weight:900;letter-spacing:1px")
        team_row.addWidget(team_title)
        self.team_combo = QComboBox()
        self.team_combo.setMinimumWidth(210)
        self.team_combo.addItems([h["hero"] for h in HEROES])
        team_row.addWidget(self.team_combo)
        add_team = QPushButton("HELD HINZUFÜGEN")
        add_team.clicked.connect(self.add_team_hero)
        team_row.addWidget(add_team)
        remove_team = QPushButton("LETZTEN ENTFERNEN")
        remove_team.setProperty("secondary", True)
        remove_team.clicked.connect(self.remove_team_hero)
        team_row.addWidget(remove_team)
        clear_team = QPushButton("TEAM LEEREN")
        clear_team.setProperty("secondary", True)
        clear_team.clicked.connect(self.clear_team)
        team_row.addWidget(clear_team)
        team_row.addStretch()
        outer.addLayout(team_row)
        self.own_team_label = QLabel("Noch kein eigenes Team zusammengestellt.")
        self.own_team_label.setObjectName("subtle")
        outer.addWidget(self.own_team_label)

        split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)
        left = self._panel("DEIN HELD", "Wähle deine Rolle und einen Helden")
        lv = left.layout()
        self.hero_scroll = QScrollArea(); self.hero_scroll.setWidgetResizable(True); self.hero_scroll.setFrameShape(QFrame.NoFrame)
        self.hero_container = QWidget(); self.hero_grid = QGridLayout(self.hero_container)
        self.hero_grid.setSpacing(10); self.hero_scroll.setWidget(self.hero_container)
        lv.addWidget(self.hero_scroll)
        split.addWidget(left)

        right = self._panel("GEGNERTEAM", "Wähle alle gegnerischen Helden")
        rv = right.layout()
        self.enemy_count = QLabel("0 / 5 AUSGEWÄHLT"); self.enemy_count.setObjectName("counter")
        rv.addWidget(self.enemy_count)
        self.enemy_scroll = QScrollArea(); self.enemy_scroll.setWidgetResizable(True); self.enemy_scroll.setFrameShape(QFrame.NoFrame)
        self.enemy_container = QWidget(); self.enemy_grid = QGridLayout(self.enemy_container); self.enemy_grid.setSpacing(8)
        self.enemy_scroll.setWidget(self.enemy_container); rv.addWidget(self.enemy_scroll)
        clear = QPushButton("GEGNERAUSWAHL ZURÜCKSETZEN"); clear.clicked.connect(self.clear_enemies)
        clear.setProperty("secondary", True); rv.addWidget(clear)
        split.addWidget(right)
        split.setSizes([650, 650])
        outer.addWidget(split, 1)

        result_panel = self._panel("COUNTER-EMPFEHLUNGEN", "Berechnet aus den vorhandenen Matchup-Regeln")
        res = result_panel.layout()
        self.result_label = QLabel("Wähle zuerst deinen Helden und das Gegnerteam.")
        self.result_label.setObjectName("subtle")
        res.addWidget(self.result_label)
        self.results_grid = QGridLayout(); self.results_grid.setSpacing(10); res.addLayout(self.results_grid)
        outer.addWidget(result_panel)

        footer = QHBoxLayout()
        self.data_note = QLabel("LOKALE HELDENPORTRÄTS  •  MATCHUP-DATENBANK WIRD ERWEITERT")
        self.data_note.setObjectName("footnote")
        footer.addWidget(self.data_note); footer.addStretch()
        reset = QPushButton("AUSWAHL ZURÜCKSETZEN"); reset.setProperty("secondary", True)
        reset.clicked.connect(self.reset_all); footer.addWidget(reset)
        outer.addLayout(footer)

        self.setStyleSheet("""
        QWidget#root { background:#0b0a12; color:#f5f2fb; font-family:'Segoe UI'; }
        QLabel#brand { font-size:26px; font-weight:900; letter-spacing:1px; }
        QLabel#subtle { color:#a49db4; font-size:12px; }
        QLabel#footnote { color:#777187; font-size:10px; letter-spacing:1px; }
        QLabel#counter { color:#b991ff; font-weight:800; padding:7px 0; }
        QFrame[panel="true"] { background:#151320; border:1px solid #342b49; border-radius:14px; }
        QFrame#line { color:#30263f; background:#30263f; max-height:1px; }
        QPushButton { background:#282039; color:#eee9f8; border:1px solid #49365f; border-radius:9px; padding:10px 16px; font-weight:700; }
        QPushButton:hover { border:1px solid #a879ff; background:#34264c; }
        QPushButton:checked { background:#56358a; border:1px solid #b58aff; color:white; }
        QPushButton[modeButton="true"] { min-width:90px; }
        QPushButton[roleButton="true"] { min-width:145px; }
        QToolButton[heroTile="true"] { background:#1b1827; border:1px solid #383047; padding:8px; min-width:104px; max-width:120px; }
        QToolButton[heroTile="true"]:checked { background:#392653; border:2px solid #a879ff; }
        QPushButton[secondary="true"] { background:#1a1723; color:#bdb5cc; }
        QScrollArea { background:transparent; }
        QScrollBar:vertical { background:#11101a; width:10px; margin:2px; }
        QScrollBar::handle:vertical { background:#514064; border-radius:5px; min-height:24px; }
        QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical { height:0; }
        """)

    def _panel(self, heading, hint):
        frame = QFrame(); frame.setProperty("panel", True)
        layout = QVBoxLayout(frame); layout.setContentsMargins(16,14,16,14); layout.setSpacing(7)
        h = QLabel(heading); h.setStyleSheet("font-size:14px;font-weight:900;letter-spacing:1px;color:#c5a5ff")
        s = QLabel(hint); s.setObjectName("subtle")
        layout.addWidget(h); layout.addWidget(s)
        return frame

    def _clear_grid(self, grid):
        while grid.count():
            item = grid.takeAt(0)
            w = item.widget()
            if w: w.deleteLater()

    def set_mode(self, mode):
        self.mode = mode
        self.enemies = self.enemies[:MODE_SIZES[mode]]
        self._refresh_all()

    def set_role(self, role):
        self.role = role
        valid = [h["hero"] for h in HEROES if h["role"] == role]
        if self.my_hero not in valid:
            self.my_hero = valid[0] if valid else None
        self._refresh_all()

    def select_my_hero(self, hero):
        self.my_hero = hero
        self._refresh_all()

    def toggle_enemy(self, hero):
        if hero in self.enemies:
            self.enemies.remove(hero)
        elif len(self.enemies) < MODE_SIZES[self.mode]:
            self.enemies.append(hero)
        else:
            QMessageBox.information(self, "Team vollständig", f"Im Modus {self.mode} kannst du maximal {MODE_SIZES[self.mode]} Gegner auswählen.")
        self._refresh_all()

    def clear_enemies(self):
        self.enemies = []; self._refresh_all()

    def add_team_hero(self):
        hero = self.team_combo.currentText()
        if hero in self.own_team:
            return
        if len(self.own_team) >= MODE_SIZES[self.mode]:
            QMessageBox.information(self, "Team vollständig", f"Im Modus {self.mode} sind maximal {MODE_SIZES[self.mode]} Teamplätze verfügbar.")
            return
        self.own_team.append(hero)
        self._refresh_all()

    def remove_team_hero(self):
        if self.own_team:
            self.own_team.pop()
        self._refresh_all()

    def clear_team(self):
        self.own_team = []
        self._refresh_all()

    def reset_all(self):
        self.mode="5v5"; self.role="Damage"; self.my_hero="Vendetta"; self.enemies=[]; self.own_team=[]
        self._refresh_all()

    def _refresh_all(self):
        for m,b in self.mode_buttons.items(): b.setChecked(m==self.mode)
        for r,b in self.role_buttons.items(): b.setChecked(r==self.role)
        self._clear_grid(self.hero_grid)
        candidates=[h for h in HEROES if h["role"]==self.role]
        for i,info in enumerate(candidates):
            tile=HeroTile(info["hero"], info["hero"]==self.my_hero)
            tile.clicked.connect(lambda checked, name=info["hero"]: self.select_my_hero(name))
            self.hero_grid.addWidget(tile,i//4,i%4)
        self._clear_grid(self.enemy_grid)
        all_sorted=sorted(HEROES,key=lambda x:(x["role"]=="Unassigned",x["hero"].casefold()))
        for i,info in enumerate(all_sorted):
            name=info["hero"]
            tile=HeroTile(name,name in self.enemies)
            tile.setMinimumSize(95,108); tile.setMaximumWidth(105)
            tile.setIconSize(QSize(58,58))
            tile.clicked.connect(lambda checked, n=name: self.toggle_enemy(n))
            self.enemy_grid.addWidget(tile,i//4,i%4)
        limit=MODE_SIZES[self.mode]
        self.enemy_count.setText(f"{len(self.enemies)} / {limit} AUSGEWÄHLT")
        self.status.setText(f"{self.mode}  •  {self.role.upper()}  •  {self.my_hero or 'KEIN HELD'}")
        self.own_team = self.own_team[:MODE_SIZES[self.mode]]
        self.own_team_label.setText("EIGENES TEAM: " + ("  •  ".join(self.own_team) if self.own_team else "Noch kein Team zusammengestellt."))
        self._render_results()

    def _render_results(self):
        self._clear_grid(self.results_grid)
        if not self.my_hero or not self.enemies:
            self.result_label.setText("Wähle deinen Helden und mindestens einen Gegner. Die Team-Counter-Analyse aktualisiert sich anschließend live.")
            return

        analysis = analyze_team(self.own_team or ([self.my_hero] if self.my_hero else []), self.enemies,
                                self.mode, HEROES, MODE_LEADERS, RULES)
        balance = analysis["role_balance"]
        team_summary = (f"EIGENES TEAM {balance['team_size']}/{balance['expected_size']}  •  "
                        f"TANK {balance['tank']} / DAMAGE {balance['damage']} / SUPPORT {balance['support']}  •  "
                        f"BELEGTE MATCHUPS {analysis['statistical_pairs']} STATISTISCH + "
                        f"{analysis['qualitative_pairs']} QUALITATIV")
        self.result_label.setText(team_summary + "\n" + " | ".join(analysis["composition_notes"]))
        pool=[h["hero"] for h in HEROES if h["role"]==self.role]
        leaders=MODE_LEADERS.get(self.mode,{})
        scored=[]
        for candidate in pool:
            index_total=0.0
            statistical_hits=[]
            qualitative_hits=[]
            covered=0
            for enemy in self.enemies:
                leader=leaders.get(enemy)
                if leader and leader[0]==candidate:
                    value=float(leader[1])
                    index_total += value
                    statistical_hits.append((enemy,value))
                    covered += 1
                else:
                    guide=matchup_score(candidate,enemy)
                    if guide.get("score",0)>0:
                        qualitative_hits.append((enemy,guide))
                        covered += 1
            # Ranking prioritizes published mode-specific indices. Qualitative rules
            # are a separate tie-breaker and are never converted into statistical values.
            if statistical_hits or qualitative_hits:
                mean_index = index_total / len(self.enemies)
                coverage = covered / len(self.enemies)
                scored.append({
                    "hero": candidate, "index_total": index_total,
                    "mean_index": mean_index, "coverage": coverage,
                    "stat_hits": statistical_hits, "guide_hits": qualitative_hits,
                    "rank_score": (mean_index, len(statistical_hits), len(qualitative_hits))
                })
        scored.sort(key=lambda x:x["rank_score"],reverse=True)

        statistical_enemy_count=sum(1 for e in self.enemies if e in leaders)
        self.result_label.setText(
            f"{self.mode} TEAM-ANALYSE  •  {len(self.enemies)} GEGNER  •  "
            f"ÖFFENTLICHE TOP-COUNTER-DATEN FÜR {statistical_enemy_count}/{len(self.enemies)} GEGNER  •  "
            "QUALITATIVE HINWEISE SEPARAT"
        )
        if not scored:
            self.result_label.setText("Für diese Auswahl liegen keine passenden veröffentlichten Top-Counter oder kuratierten Matchup-Regeln vor.")
            return

        # Cross-role recommendations from the v1 team intelligence engine.
        intelligence_top = analysis["recommendations"][:3]
        top=scored[:3]
        own=next((x for x in scored if x["hero"]==self.my_hero),None)
        if intelligence_top:
            self.result_label.setText(self.result_label.text() + "\nTOP TEAM-COUNTER: " + "  •  ".join(x["hero"] for x in intelligence_top))
        if self.own_team:
            alternative = [x["hero"] for x in analysis["recommendations"] if x["hero"] not in self.own_team][:MODE_SIZES[self.mode]]
            if len(alternative) == MODE_SIZES[self.mode]:
                comparison = compare_teams(self.own_team, alternative, self.enemies, self.mode,
                                           HEROES, MODE_LEADERS, RULES)
                self.result_label.setText(self.result_label.text() +
                    f"\nEVIDENZVERGLEICH: DEIN TEAM VS. COUNTER-KANDIDATEN-TEAM = {comparison['evidence_comparison'].upper()}")
        if own and all(x["hero"]!=self.my_hero for x in top):
            top=top[:2]+[own]

        for idx,item in enumerate(top):
            name=item["hero"]
            card=QFrame()
            card.setStyleSheet("QFrame{background:#1b1727;border:1px solid #4b3865;border-radius:11px;}")
            lay=QVBoxLayout(card); lay.setContentsMargins(12,10,12,10)
            row=QHBoxLayout()
            info=next((h for h in HEROES if h["hero"]==name),None)
            if info:
                pic=QLabel()
                pic.setPixmap(QPixmap(str(HERO_DIR / info["file"])).scaled(52,52,Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation))
                row.addWidget(pic)
            title=QLabel(f"{idx+1}.  {name.upper()}")
            title.setStyleSheet("font-size:16px;font-weight:900;border:0")
            row.addWidget(title); row.addStretch()
            tag=QLabel(f"INDEX-SUMME {item['index_total']:.1f}  •  {len(item['stat_hits'])} STAT. TREFFER")
            tag.setStyleSheet("color:#b991ff;font-size:10px;font-weight:800;border:0")
            row.addWidget(tag); lay.addLayout(row)

            coverage=QLabel(f"Matchup-Abdeckung: {item['coverage']*100:.0f}% der ausgewählten Gegner")
            coverage.setStyleSheet("color:#d5c6f3;font-size:11px;border:0")
            lay.addWidget(coverage)
            if item["stat_hits"]:
                for enemy,score in item["stat_hits"]:
                    desc=QLabel(f"● {enemy}: veröffentlichter {self.mode}-Top-Counter (Index +{score:.1f})")
                    desc.setWordWrap(True)
                    desc.setStyleSheet("color:#d5c6f3;font-size:11px;border:0;padding-top:4px")
                    lay.addWidget(desc)
            if item["guide_hits"]:
                for enemy,rule in item["guide_hits"][:3]:
                    desc=QLabel(f"○ {enemy}: taktischer Hinweis – {rule.get('why','')}")
                    desc.setWordWrap(True)
                    desc.setStyleSheet("color:#a9a1b7;font-size:11px;border:0;padding-top:4px")
                    lay.addWidget(desc)
            if not item["stat_hits"]:
                note=QLabel("Nur qualitative Matchup-Hinweise – kein statistischer Counter-Index für diese Auswahl.")
                note.setWordWrap(True)
                note.setStyleSheet("color:#e8b66d;font-size:10px;border:0")
                lay.addWidget(note)
            self.results_grid.addWidget(card,0,idx)

        self.data_note.setText(
            f"{self.mode}-TEAM-ANALYSE  •  INDEXWERTE SIND KEINE WINRATE  •  "
            "ROLLENBALANCE/SYNERGIE SIND TAKTISCHE HEURISTIKEN, KEINE GEMESSENEN WERTE"
        )

def main():
    app=QApplication(sys.argv)
    app.setApplicationName("VØID COUNTER PICKER")
    win=MainWindow(); win.show()
    sys.exit(app.exec())

if __name__=="__main__":
    main()
