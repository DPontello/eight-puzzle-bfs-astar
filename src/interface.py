"""
=============================================================
  GCC 128 - Inteligência Artificial
  Trabalho Prático 04 - Jogo dos Oito
  Interface Interativa com Tkinter
  Algoritmos: BFS (Busca em Amplitude) e A*
=============================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading

from jogo_dos_oito import (
    GOAL, bfs, astar, random_state,
    manhattan_distance, misplaced_tiles, find_blank,
)

# ── Paleta de cores ──────────────────────────────────────────
BG_DARK  = '#1A1A2E'
BG_MID   = '#16213E'
BG_CARD  = '#0F3460'
C_BFS    = '#3498DB'
C_ASTAR  = '#2ECC71'
C_WHITE  = '#FFFFFF'
C_GRAY   = '#9090A8'
C_RED    = '#E74C3C'
C_PURPLE = '#9B59B6'
C_GOLD   = '#F1C40F'

TILE_COLORS = {
    0: '#0D2137',
    1: '#2980B9', 2: '#E67E22', 3: '#27AE60',
    4: '#8E44AD', 5: '#C0392B', 6: '#16A085',
    7: '#F39C12', 8: '#D35400',
}

TILE_SIZE = 68


def _rounded_rect(canvas, x0, y0, x1, y1, r, **kw):
    points = [
        x0+r, y0,   x1-r, y0,
        x1,   y0,   x1,   y0+r,
        x1,   y1-r, x1,   y1,
        x1-r, y1,   x0+r, y1,
        x0,   y1,   x0,   y1-r,
        x0,   y0+r, x0,   y0,
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


class BoardCanvas(tk.Canvas):
    """Canvas 3x3 que renderiza o tabuleiro e responde a cliques."""

    def __init__(self, parent, size=TILE_SIZE, on_move=None, **kw):
        self.ts  = size
        self.gap = max(4, size // 17)
        self.pad = max(6, size // 13)
        csz = size * 3 + self.gap * 2 + self.pad * 2
        super().__init__(parent, width=csz, height=csz,
                         bg=BG_MID, highlightthickness=2,
                         highlightbackground=BG_CARD, **kw)
        self.state   = GOAL
        self.on_move = on_move
        self._draw()
        if on_move:
            self.bind('<Button-1>', self._click)

    def set_state(self, state):
        self.state = state
        self._draw()

    def _tile_bbox(self, idx):
        r, c = divmod(idx, 3)
        x = self.pad + c * (self.ts + self.gap)
        y = self.pad + r * (self.ts + self.gap)
        return x, y, x + self.ts, y + self.ts

    def _draw(self):
        self.delete('all')
        blank = find_blank(self.state)
        br, bc = divmod(blank, 3)

        for idx, val in enumerate(self.state):
            x0, y0, x1, y1 = self._tile_bbox(idx)
            if val == 0:
                _rounded_rect(self, x0+2, y0+2, x1-2, y1-2, 8,
                               fill='#0D2137', outline=BG_CARD, width=1)
            else:
                # Highlight tiles adjacent to blank
                r, c = divmod(idx, 3)
                can_move = (abs(r - br) + abs(c - bc) == 1)
                color = TILE_COLORS.get(val, '#555')
                outline = C_GOLD if (self.on_move and can_move) else 'white'
                lw = 3 if (self.on_move and can_move) else 2
                _rounded_rect(self, x0+1, y0+1, x1-1, y1-1, 10,
                               fill=color, outline=outline, width=lw)
                fs = max(14, self.ts // 3)
                self.create_text((x0+x1)//2, (y0+y1)//2, text=str(val),
                                 font=('Arial', fs, 'bold'), fill=C_WHITE)

    def _click(self, event):
        blank = find_blank(self.state)
        br, bc = divmod(blank, 3)
        for idx in range(9):
            x0, y0, x1, y1 = self._tile_bbox(idx)
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                r, c = divmod(idx, 3)
                if abs(r - br) + abs(c - bc) == 1:
                    self.on_move(idx)
                break


class SolverPanel(tk.Frame):
    """Painel de animação da solução de um algoritmo."""

    def __init__(self, parent, title, accent, **kw):
        super().__init__(parent, bg=BG_MID, bd=1, relief='solid', **kw)
        self.accent = accent
        self.path   = []
        self.step   = 0
        self._job   = None
        self._build(title)

    def _build(self, title):
        tk.Label(self, text=title, font=('Arial', 10, 'bold'),
                 bg=BG_MID, fg=self.accent).pack(pady=(5, 2))

        self.board = BoardCanvas(self, size=58)
        self.board.pack(padx=8, pady=1)

        self.lbl_step = tk.Label(self, text='Passo: — / —',
                                  font=('Arial', 8), bg=BG_MID, fg=C_GRAY)
        self.lbl_step.pack(pady=1)

        # Controles de navegação
        nav = tk.Frame(self, bg=BG_MID)
        nav.pack(pady=1)
        for txt, cmd in [('|<', self._first), ('<', self._prev),
                         ('>', self._next),   ('>|', self._last)]:
            tk.Button(nav, text=txt, command=cmd, font=('Arial', 9),
                      bg=BG_CARD, fg=C_WHITE, relief='flat', padx=5,
                      cursor='hand2').pack(side='left', padx=1)
        self.btn_auto = tk.Button(nav, text='Auto >',
                                   command=self._toggle_auto,
                                   font=('Arial', 9, 'bold'),
                                   bg=self.accent, fg=C_WHITE,
                                   relief='flat', padx=6, cursor='hand2')
        self.btn_auto.pack(side='left', padx=(4, 1))

        # Controle de velocidade
        spd = tk.Frame(self, bg=BG_MID)
        spd.pack(pady=1)
        tk.Label(spd, text='Vel:', font=('Arial', 8),
                 bg=BG_MID, fg=C_GRAY).pack(side='left')
        self.spd_var = tk.IntVar(value=500)
        tk.Scale(spd, from_=100, to=1500, orient='horizontal',
                 variable=self.spd_var, length=80, bg=BG_MID, fg=C_GRAY,
                 troughcolor=BG_CARD, highlightthickness=0,
                 showvalue=False).pack(side='left')

        # Métricas
        mf = tk.Frame(self, bg=BG_CARD)
        mf.pack(fill='x', padx=8, pady=(4, 6))
        self.m_moves = self._metric_row(mf, 'Movimentos:')
        self.m_nodes = self._metric_row(mf, 'Nos expandidos:')
        self.m_time  = self._metric_row(mf, 'Tempo:')
        self.m_stat  = self._metric_row(mf, 'Status:', fg=C_GRAY)

    def _metric_row(self, parent, label, fg=C_WHITE):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill='x', padx=8, pady=2)
        tk.Label(row, text=label, font=('Arial', 8), bg=BG_CARD,
                 fg=C_GRAY, width=17, anchor='w').pack(side='left')
        lbl = tk.Label(row, text='—', font=('Arial', 8, 'bold'),
                       bg=BG_CARD, fg=fg, anchor='w')
        lbl.pack(side='left')
        return lbl

    # ── API pública ──────────────────────────────────────────
    def set_result(self, path, nodes, elapsed):
        self.path = path or []
        self.step = 0
        self._stop_auto()
        if path:
            self.m_moves.config(text=str(len(path) - 1), fg=self.accent)
            self.m_nodes.config(text=str(nodes),          fg=C_WHITE)
            self.m_time .config(text=f'{elapsed:.4f}s',   fg=C_WHITE)
            self.m_stat .config(text='Solucao encontrada!', fg=self.accent)
            self._refresh()
        else:
            self.m_stat.config(text='Sem solucao', fg=C_RED)

    def reset(self):
        self.path = []
        self.step = 0
        self._stop_auto()
        for lbl in [self.m_moves, self.m_nodes, self.m_time]:
            lbl.config(text='—', fg=C_WHITE)
        self.m_stat.config(text='Aguardando...', fg=C_GRAY)
        self.lbl_step.config(text='Passo: — / —')

    # ── Navegação ────────────────────────────────────────────
    def _refresh(self):
        if not self.path:
            return
        self.board.set_state(self.path[self.step])
        self.lbl_step.config(text=f'Passo: {self.step} / {len(self.path) - 1}')

    def _first(self):  self._stop_auto(); self.step = 0; self._refresh()
    def _last(self):   self._stop_auto(); self.step = max(0, len(self.path)-1); self._refresh()

    def _prev(self):
        self._stop_auto()
        if self.step > 0:
            self.step -= 1; self._refresh()

    def _next(self):
        if self.step < len(self.path) - 1:
            self.step += 1; self._refresh()

    def _toggle_auto(self):
        if self._job:
            self._stop_auto()
        else:
            self.btn_auto.config(text='|| Pausar')
            self._auto_tick()

    def _auto_tick(self):
        if self.step < len(self.path) - 1:
            self.step += 1
            self._refresh()
            self._job = self.after(self.spd_var.get(), self._auto_tick)
        else:
            self._stop_auto()

    def _stop_auto(self):
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        self.btn_auto.config(text='Auto >')


class App(tk.Tk):
    """Janela principal — Jogo dos Oito interativo."""

    def __init__(self):
        super().__init__()
        self.title('GCC 128 — Jogo dos Oito  |  BFS vs A*')
        self.configure(bg=BG_DARK)
        self.resizable(False, False)
        self._state   = random_state(20)
        self._initial = self._state
        self._history = []
        self._solving = False
        self._build()
        self._refresh()

    # ── Construção da UI ─────────────────────────────────────
    def _build(self):
        # Cabeçalho
        hdr = tk.Frame(self, bg=BG_DARK)
        hdr.pack(fill='x', padx=14, pady=(6, 2))
        tk.Label(hdr, text='GCC 128 — Inteligência Artificial',
                 font=('Arial', 8), bg=BG_DARK, fg=C_GRAY).pack()
        tk.Label(hdr, text='Jogo dos Oito  —  BFS  vs  A*',
                 font=('Arial', 14, 'bold'), bg=BG_DARK, fg=C_WHITE).pack()

        # Área principal: tabuleiro + controles + objetivo
        top = tk.Frame(self, bg=BG_DARK)
        top.pack(padx=14, pady=3)

        # Coluna esquerda: tabuleiro interativo
        lc = tk.Frame(top, bg=BG_DARK)
        lc.grid(row=0, column=0, padx=8)
        tk.Label(lc, text='Estado Atual  (clique para jogar)',
                 font=('Arial', 9, 'bold'), bg=BG_DARK, fg=C_WHITE).pack(pady=(0, 3))
        self.main_board = BoardCanvas(lc, on_move=self._move)
        self.main_board.pack()
        self.lbl_move_count = tk.Label(lc, text='Movimentos: 0',
                                        font=('Arial', 8), bg=BG_DARK, fg=C_GRAY)
        self.lbl_move_count.pack(pady=2)
        tk.Button(lc, text='Desfazer', command=self._undo,
                  font=('Arial', 8), bg=BG_CARD, fg=C_WHITE,
                  relief='flat', padx=8, pady=2, cursor='hand2').pack()

        # Coluna central: controles
        cc = tk.Frame(top, bg=BG_DARK)
        cc.grid(row=0, column=1, padx=14)
        self._build_controls(cc)

        # Coluna direita: estado objetivo
        rc = tk.Frame(top, bg=BG_DARK)
        rc.grid(row=0, column=2, padx=8)
        tk.Label(rc, text='Estado Objetivo',
                 font=('Arial', 9, 'bold'), bg=BG_DARK, fg=C_WHITE).pack(pady=(0, 3))
        goal_canvas = BoardCanvas(rc)
        goal_canvas.set_state(GOAL)
        goal_canvas.pack()
        tk.Label(rc, text='1  2  3\n8  _  4\n7  6  5',
                 font=('Arial', 8), bg=BG_DARK, fg=C_GRAY,
                 justify='center').pack(pady=3)

        # Divisor
        ttk.Separator(self, orient='horizontal').pack(fill='x', padx=12, pady=4)

        # Painéis dos algoritmos
        sp = tk.Frame(self, bg=BG_DARK)
        sp.pack(padx=14, pady=2)
        self.bfs_panel   = SolverPanel(sp, 'BFS — Busca em Amplitude', C_BFS)
        self.astar_panel = SolverPanel(sp, 'A* — Busca Heuristica',    C_ASTAR)
        self.bfs_panel  .grid(row=0, column=0, padx=8, pady=2, sticky='n')
        self.astar_panel.grid(row=0, column=1, padx=8, pady=2, sticky='n')

        # Barra de status
        self.status_var = tk.StringVar(
            value='Pronto. Clique nas pecas para jogar ou use os botoes para resolver.')
        tk.Label(self, textvariable=self.status_var, font=('Arial', 8),
                 bg='#0D0D1A', fg=C_GRAY, anchor='w', padx=10).pack(
                     fill='x', side='bottom', ipady=4)

    def _build_controls(self, parent):
        tk.Label(parent, text='Controles', font=('Arial', 10, 'bold'),
                 bg=BG_DARK, fg=C_WHITE).pack(pady=(0, 5))

        def btn(text, cmd, bg, w=16):
            b = tk.Button(parent, text=text, command=cmd, width=w,
                           font=('Arial', 9, 'bold'), bg=bg, fg=C_WHITE,
                           relief='flat', padx=4, pady=3, cursor='hand2',
                           activebackground=bg, activeforeground=C_WHITE)
            b.pack(pady=2, fill='x')
            return b

        btn('Novo Aleatorio',  self._new_random, '#607080')
        btn('Resetar Estado',  self._reset,      '#607080')

        tk.Frame(parent, bg='#2A2A4A', height=1).pack(fill='x', pady=5)

        # Seleção de heurística
        tk.Label(parent, text='Heuristica para A*:',
                 font=('Arial', 8), bg=BG_DARK, fg=C_GRAY).pack()
        self.h_var = tk.StringVar(value='manhattan')
        rf = tk.Frame(parent, bg=BG_DARK)
        rf.pack(pady=2)
        for label, val in [('Manhattan', 'manhattan'), ('Pecas Fora', 'misplaced')]:
            tk.Radiobutton(rf, text=label, variable=self.h_var, value=val,
                           bg=BG_DARK, fg=C_WHITE, selectcolor=BG_CARD,
                           activebackground=BG_DARK, font=('Arial', 8),
                           command=self._refresh).pack(side='left', padx=4)
        self.lbl_hval = tk.Label(parent, text='',
                                  font=('Arial', 8), bg=BG_DARK, fg=C_GRAY)
        self.lbl_hval.pack(pady=1)

        tk.Frame(parent, bg='#2A2A4A', height=1).pack(fill='x', pady=5)

        self.btn_bfs   = btn('Resolver com BFS',  self._solve_bfs,   C_BFS)
        self.btn_astar = btn('Resolver com A*',   self._solve_astar, '#27AE60')
        self.btn_both  = btn('Resolver Ambos',    self._solve_both,  C_PURPLE)

        tk.Frame(parent, bg='#2A2A4A', height=1).pack(fill='x', pady=5)

        # Dificuldade
        tk.Label(parent, text='Gerar por dificuldade:',
                 font=('Arial', 8), bg=BG_DARK, fg=C_GRAY).pack()
        df = tk.Frame(parent, bg=BG_DARK)
        df.pack(pady=2)
        for label, n in [('Facil', 8), ('Medio', 18), ('Dificil', 35)]:
            tk.Button(df, text=label,
                       command=lambda x=n: self._new_difficulty(x),
                       font=('Arial', 8), bg=BG_CARD, fg=C_WHITE,
                       relief='flat', padx=6, pady=2, cursor='hand2').pack(
                           side='left', padx=2)

    # ── Gerenciamento de estado ──────────────────────────────
    def _refresh(self):
        self.main_board.set_state(self._state)
        self.lbl_move_count.config(text=f'Movimentos: {len(self._history)}')
        h    = self._heuristic()
        hval = h(self._state)
        hname = 'Manhattan' if self.h_var.get() == 'manhattan' else 'Pecas Fora'
        self.lbl_hval.config(text=f'h({hname}) = {hval}')

    def _heuristic(self):
        return manhattan_distance if self.h_var.get() == 'manhattan' else misplaced_tiles

    def _move(self, idx):
        blank = find_blank(self._state)
        lst = list(self._state)
        lst[blank], lst[idx] = lst[idx], lst[blank]
        self._history.append(self._state)
        self._state = tuple(lst)
        self._refresh()
        if self._state == GOAL:
            self.after(150, lambda: messagebox.showinfo(
                'Parabens!',
                f'Voce resolveu o puzzle em {len(self._history)} movimentos!'
            ))

    def _undo(self):
        if self._history:
            self._state = self._history.pop()
            self._refresh()

    def _new_random(self):
        self._state = self._initial = random_state(20)
        self._history.clear()
        self._refresh()
        self.bfs_panel.reset()
        self.astar_panel.reset()
        self._set_status('Novo estado aleatorio gerado.')

    def _new_difficulty(self, shuffles):
        self._state = self._initial = random_state(shuffles)
        self._history.clear()
        self._refresh()
        self.bfs_panel.reset()
        self.astar_panel.reset()
        lvl = {8: 'Facil', 18: 'Medio', 35: 'Dificil'}.get(shuffles, '')
        self._set_status(f'Estado [{lvl}] gerado com {shuffles} embaralhamentos.')

    def _reset(self):
        self._state = self._initial
        self._history.clear()
        self._refresh()
        self.bfs_panel.reset()
        self.astar_panel.reset()
        self._set_status('Estado resetado para o inicial.')

    # ── Resolução com algoritmos ─────────────────────────────
    def _set_btns(self, state):
        for b in [self.btn_bfs, self.btn_astar, self.btn_both]:
            b.config(state=state)

    def _solve_bfs(self):
        if self._solving:
            return
        self._solving = True
        self._set_btns('disabled')
        self._set_status('Executando BFS...')
        start = self._state

        def work():
            result = bfs(start)
            self.after(0, lambda: self._finish_bfs(*result))

        threading.Thread(target=work, daemon=True).start()

    def _solve_astar(self):
        if self._solving:
            return
        self._solving = True
        self._set_btns('disabled')
        self._set_status('Executando A*...')
        start = self._state
        h = self._heuristic()

        def work():
            result = astar(start, h)
            self.after(0, lambda: self._finish_astar(*result))

        threading.Thread(target=work, daemon=True).start()

    def _solve_both(self):
        if self._solving:
            return
        self._solving = True
        self._set_btns('disabled')
        self._set_status('Executando BFS e A*...')
        start = self._state
        h = self._heuristic()

        def work():
            rb = bfs(start)
            ra = astar(start, h)
            self.after(0, lambda: self._finish_both(rb, ra))

        threading.Thread(target=work, daemon=True).start()

    def _finish_bfs(self, path, nodes, elapsed):
        self.bfs_panel.set_result(path, nodes, elapsed)
        self._solving = False
        self._set_btns('normal')
        if path:
            self._set_status(
                f'BFS: {len(path)-1} movimentos, {nodes} nos expandidos, {elapsed:.4f}s')
        else:
            self._set_status('BFS: nenhuma solucao encontrada.')

    def _finish_astar(self, path, nodes, elapsed):
        self.astar_panel.set_result(path, nodes, elapsed)
        self._solving = False
        self._set_btns('normal')
        if path:
            hname = 'Manhattan' if self.h_var.get() == 'manhattan' else 'Pecas Fora'
            self._set_status(
                f'A* ({hname}): {len(path)-1} movimentos, {nodes} nos, {elapsed:.4f}s')
        else:
            self._set_status('A*: nenhuma solucao encontrada.')

    def _finish_both(self, rb, ra):
        pb, nb, tb = rb
        pa, na, ta = ra
        self.bfs_panel.set_result(pb, nb, tb)
        self.astar_panel.set_result(pa, na, ta)
        self._solving = False
        self._set_btns('normal')
        if pb and pa:
            hname = 'Manhattan' if self.h_var.get() == 'manhattan' else 'Pecas Fora'
            reducao = f'{100*(nb-na)//nb}%' if nb > 0 else '0%'
            self._set_status(
                f'BFS: {len(pb)-1} mov, {nb} nos  |  '
                f'A* ({hname}): {len(pa)-1} mov, {na} nos  |  '
                f'A* expandiu {nb - na} nos a menos ({reducao} reducao).')

    def _set_status(self, msg):
        self.status_var.set(msg)


if __name__ == '__main__':
    app = App()
    app.mainloop()
