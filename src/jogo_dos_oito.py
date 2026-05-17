"""
=============================================================
  GCC 128 - Inteligência Artificial
  Trabalho Prático 04 - Jogo dos Oito (Métodos de Busca)
  Algoritmos: BFS (Busca em Amplitude) e A*
=============================================================
"""

import heapq
import os
import time
import random
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from collections import deque

_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'output')

# ──────────────────────────────────────────────────────────
#  ESTADO OBJETIVO
# ──────────────────────────────────────────────────────────
GOAL = (1, 2, 3,
        8, 0, 4,
        7, 6, 5)

# ──────────────────────────────────────────────────────────
#  FUNÇÕES DE SUPORTE
# ──────────────────────────────────────────────────────────
def state_to_grid(state):
    return [list(state[i*3:(i+1)*3]) for i in range(3)]

def find_blank(state):
    return state.index(0)

def get_neighbors(state):
    idx   = find_blank(state)
    row, col = divmod(idx, 3)
    moves = []
    if row > 0: moves.append(idx - 3)   # cima
    if row < 2: moves.append(idx + 3)   # baixo
    if col > 0: moves.append(idx - 1)   # esquerda
    if col < 2: moves.append(idx + 1)   # direita
    neighbors = []
    for nidx in moves:
        lst = list(state)
        lst[idx], lst[nidx] = lst[nidx], lst[idx]
        neighbors.append(tuple(lst))
    return neighbors

def is_solvable(state):
    """Verifica se um estado é solúvel contando inversões."""
    tiles = [x for x in state if x != 0]
    inv = sum(1 for i in range(len(tiles))
              for j in range(i+1, len(tiles))
              if tiles[i] > tiles[j])
    return inv % 2 == 0

def random_state(shuffles=30):
    """Gera estado inicial aleatório solúvel."""
    s = list(GOAL)
    for _ in range(shuffles):
        idx = s.index(0)
        nbrs = get_neighbors(tuple(s))
        s = list(random.choice(nbrs))
    return tuple(s)

# ──────────────────────────────────────────────────────────
#  HEURÍSTICAS PARA A*
# ──────────────────────────────────────────────────────────
def manhattan_distance(state):
    """Soma das distâncias de Manhattan de cada peça até a posição objetivo."""
    goal_pos = {v: (r, c) for r, row in enumerate(state_to_grid(GOAL))
                for c, v in enumerate(row)}
    total = 0
    for idx, val in enumerate(state):
        if val == 0:
            continue
        r1, c1 = divmod(idx, 3)
        r2, c2 = goal_pos[val]
        total += abs(r1 - r2) + abs(c1 - c2)
    return total

def misplaced_tiles(state):
    """Número de peças fora do lugar (excluindo espaço em branco)."""
    return sum(1 for i, v in enumerate(state) if v != 0 and v != GOAL[i])

# ──────────────────────────────────────────────────────────
#  BFS — BUSCA EM AMPLITUDE
# ──────────────────────────────────────────────────────────
def bfs(start):
    if start == GOAL:
        return [start], 0, 0
    frontier = deque([(start, [start])])
    visited  = {start}
    nodes_expanded = 0
    t0 = time.time()
    while frontier:
        state, path = frontier.popleft()
        nodes_expanded += 1
        for nb in get_neighbors(state):
            if nb == GOAL:
                return path + [nb], nodes_expanded, time.time() - t0
            if nb not in visited:
                visited.add(nb)
                frontier.append((nb, path + [nb]))
    return None, nodes_expanded, time.time() - t0

# ──────────────────────────────────────────────────────────
#  A* — BUSCA HEURÍSTICA
# ──────────────────────────────────────────────────────────
def astar(start, heuristic=manhattan_distance):
    if start == GOAL:
        return [start], 0, 0
    g = {start: 0}
    h = heuristic(start)
    # heap: (f, g, state, path)
    heap = [(h, 0, start, [start])]
    visited = set()
    nodes_expanded = 0
    t0 = time.time()
    while heap:
        f, cost, state, path = heapq.heappop(heap)
        if state in visited:
            continue
        visited.add(state)
        nodes_expanded += 1
        if state == GOAL:
            return path, nodes_expanded, time.time() - t0
        for nb in get_neighbors(state):
            if nb in visited:
                continue
            new_cost = cost + 1
            if nb not in g or new_cost < g[nb]:
                g[nb] = new_cost
                heapq.heappush(heap, (new_cost + heuristic(nb),
                                      new_cost, nb, path + [nb]))
    return None, nodes_expanded, time.time() - t0

# ──────────────────────────────────────────────────────────
#  VISUALIZAÇÃO
# ──────────────────────────────────────────────────────────
TILE_COLORS = {
    0: '#F0F0F0',   # vazio
    1: '#4A90D9', 2: '#E67E22', 3: '#27AE60',
    4: '#8E44AD', 5: '#C0392B', 6: '#16A085',
    7: '#F39C12', 8: '#2C3E50',
}
TEXT_COLORS = {0: '#CCCCCC'}

def draw_board(ax, state, title='', highlight=None, step=None):
    ax.clear()
    ax.set_xlim(0, 3); ax.set_ylim(0, 3)
    ax.set_aspect('equal')
    ax.axis('off')
    if step is not None:
        full_title = f"{title}\n(passo {step})"
    else:
        full_title = title
    ax.set_title(full_title, fontsize=10, fontweight='bold', pad=6)

    for idx, val in enumerate(state):
        r, c = divmod(idx, 3)
        row_plot = 2 - r
        color = TILE_COLORS.get(val, '#95A5A6')
        if highlight and idx in highlight:
            color = '#F1C40F'
        rect = mpatches.FancyBboxPatch(
            (c + 0.05, row_plot + 0.05), 0.90, 0.90,
            boxstyle="round,pad=0.05",
            facecolor=color, edgecolor='white', linewidth=2,
            zorder=2
        )
        ax.add_patch(rect)
        if val != 0:
            txt_color = TEXT_COLORS.get(val, 'white')
            ax.text(c + 0.5, row_plot + 0.5, str(val),
                    ha='center', va='center',
                    fontsize=20, fontweight='bold',
                    color='white', zorder=3)

def show_solution_summary(bfs_path, astar_path,
                          bfs_nodes, astar_nodes,
                          bfs_time, astar_time,
                          start_state, heuristic_name='Manhattan'):
    """Exibe painel comparativo dos dois algoritmos."""

    fig = plt.figure(figsize=(16, 9))
    fig.patch.set_facecolor('#1A1A2E')

    gs = gridspec.GridSpec(3, 6, figure=fig,
                           hspace=0.55, wspace=0.3,
                           top=0.93, bottom=0.08,
                           left=0.04, right=0.98)

    # ── Título ──────────────────────────────────────────
    fig.text(0.5, 0.97,
             'GCC 128 — Jogo dos Oito  |  BFS  vs  A*',
             ha='center', va='top',
             fontsize=16, fontweight='bold', color='white')

    # ── Estado inicial ──────────────────────────────────
    ax_ini = fig.add_subplot(gs[0, 0])
    ax_ini.set_facecolor('#1A1A2E')
    draw_board(ax_ini, start_state, 'Estado Inicial')

    # ── Estado final ────────────────────────────────────
    ax_goal = fig.add_subplot(gs[0, 5])
    ax_goal.set_facecolor('#1A1A2E')
    draw_board(ax_goal, GOAL, 'Estado Final (Objetivo)')

    # ── Tabela de métricas ──────────────────────────────
    ax_tbl = fig.add_subplot(gs[0, 1:5])
    ax_tbl.set_facecolor('#1A1A2E')
    ax_tbl.axis('off')

    b_moves = len(bfs_path)  - 1 if bfs_path  else '—'
    a_moves = len(astar_path) - 1 if astar_path else '—'

    metrics = [
        ['Métrica',          'BFS (Amplitude)',          f'A* ({heuristic_name})'],
        ['Movimentos',       str(b_moves),               str(a_moves)],
        ['Nós expandidos',   str(bfs_nodes),             str(astar_nodes)],
        ['Tempo (s)',        f'{bfs_time:.4f}',          f'{astar_time:.4f}'],
        ['Ótimo?',           '✓ Sim',                    '✓ Sim'],
        ['Completo?',        '✓ Sim',                    '✓ Sim'],
        ['Complexidade',     'O(b^d)',                   'O(b^d) c/ heurística'],
    ]

    col_colors = [['#2C3E50']*3] + \
                 [['#34495E', '#1A5276', '#1A3A4A']]*6

    tbl = ax_tbl.table(
        cellText=metrics[1:],
        colLabels=metrics[0],
        cellLoc='center',
        loc='center',
        cellColours=col_colors[1:],
        colColours=col_colors[0],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.scale(1, 1.8)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor('#4A4A6A')
        cell.set_text_props(color='white', fontweight='bold' if r == 0 else 'normal')

    # ── Caminho BFS (primeiros 4 passos) ──────────────
    bfs_steps = min(4, len(bfs_path))
    for i in range(bfs_steps):
        ax = fig.add_subplot(gs[1, i])
        ax.set_facecolor('#1A1A2E')
        draw_board(ax, bfs_path[i],
                   f'BFS — passo {i}' if i > 0 else 'BFS — início',
                   step=None)

    # ── Caminho A* (primeiros 4 passos) ───────────────
    astar_steps = min(4, len(astar_path))
    for i in range(astar_steps):
        ax = fig.add_subplot(gs[2, i])
        ax.set_facecolor('#1A1A2E')
        draw_board(ax, astar_path[i],
                   f'A* — passo {i}' if i > 0 else 'A* — início',
                   step=None)

    # Rótulos de algoritmo
    for row_idx, lbl in enumerate(['BFS', 'A*'], start=1):
        ax_lbl = fig.add_subplot(gs[row_idx, 4:6])
        ax_lbl.set_facecolor('#1A1A2E')
        ax_lbl.axis('off')
        color = '#3498DB' if lbl == 'BFS' else '#2ECC71'
        n = b_moves if lbl == 'BFS' else a_moves
        expanded = bfs_nodes if lbl == 'BFS' else astar_nodes
        ax_lbl.text(0.5, 0.6, lbl,
                    ha='center', va='center', fontsize=26,
                    fontweight='bold', color=color,
                    transform=ax_lbl.transAxes)
        ax_lbl.text(0.5, 0.35, f'{n} movimentos\n{expanded} nós expandidos',
                    ha='center', va='center', fontsize=11,
                    color='white', transform=ax_lbl.transAxes)

    os.makedirs(_OUTPUT_DIR, exist_ok=True)
    plt.savefig(os.path.join(_OUTPUT_DIR, 'resultado_comparativo.png'),
                dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close()
    print("  → Imagem salva: resultado_comparativo.png")


def plot_full_path(path, algorithm_name, color, filename):
    """Plota todos os passos do caminho numa grade."""
    n = len(path)
    cols = min(n, 8)
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols,
                             figsize=(cols * 2, rows * 2.4))
    fig.patch.set_facecolor('#1A1A2E')
    fig.suptitle(f'{algorithm_name} — Solução completa ({n-1} movimentos)',
                 color='white', fontsize=14, fontweight='bold')

    axes_flat = axes.flatten() if n > 1 else [axes]
    for i, ax in enumerate(axes_flat):
        ax.set_facecolor('#1A1A2E')
        if i < n:
            lbl = 'Início' if i == 0 else ('** GOAL **' if i == n-1 else f'Passo {i}')
            draw_board(ax, path[i], lbl)
        else:
            ax.axis('off')

    plt.tight_layout()
    plt.savefig(filename, dpi=120, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close()
    print(f"  → Caminho completo salvo: {filename}")


def plot_bar_comparison(bfs_nodes, astar_nodes, bfs_moves, astar_moves,
                        bfs_time, astar_time, filename):
    """Gráfico de barras comparando métricas dos dois algoritmos."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.patch.set_facecolor('#1A1A2E')
    fig.suptitle('Comparação de Desempenho: BFS vs A*',
                 color='white', fontsize=14, fontweight='bold', y=1.02)

    datasets = [
        ('Nós Expandidos', [bfs_nodes, astar_nodes]),
        ('Movimentos na Solução', [bfs_moves, astar_moves]),
        ('Tempo (s)', [round(bfs_time, 5), round(astar_time, 5)]),
    ]
    bar_colors = ['#3498DB', '#2ECC71']

    for ax, (title, vals) in zip(axes, datasets):
        ax.set_facecolor('#16213E')
        bars = ax.bar(['BFS', 'A*'], vals, color=bar_colors,
                      edgecolor='white', linewidth=0.8, width=0.5)
        ax.set_title(title, color='white', fontsize=11, fontweight='bold')
        ax.tick_params(colors='white')
        for spine in ax.spines.values():
            spine.set_edgecolor('#4A4A6A')
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width()/2,
                    bar.get_height() * 1.02,
                    str(val), ha='center', color='white',
                    fontsize=10, fontweight='bold')
        ax.set_facecolor('#16213E')
        ax.yaxis.label.set_color('white')
        ax.xaxis.label.set_color('white')

    plt.tight_layout()
    plt.savefig(filename, dpi=130, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close()
    print(f"  → Gráfico de barras salvo: {filename}")

# ──────────────────────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────────────────────
def run(start_state=None, heuristic='manhattan'):
    """
    Resolve o Jogo dos Oito usando BFS e A* e gera visualizações.

    Parâmetros
    ----------
    start_state : tuple(9,) ou None
        Estado inicial. Se None, gera aleatoriamente.
    heuristic : 'manhattan' | 'misplaced'
        Heurística para A*.
    """
    h_func  = manhattan_distance if heuristic == 'manhattan' else misplaced_tiles
    h_name  = 'Manhattan' if heuristic == 'manhattan' else 'Peças Fora do Lugar'

    if start_state is None:
        start_state = random_state(shuffles=20)

    print("=" * 60)
    print("  GCC 128 — Jogo dos Oito  |  BFS  vs  A*")
    print("=" * 60)
    print(f"\nEstado inicial : {start_state}")
    print(f"Estado objetivo: {GOAL}")
    print(f"Heurística A*  : {h_name}\n")

    print("Executando BFS ...")
    bfs_path, bfs_nodes, bfs_time = bfs(start_state)

    print("Executando A*  ...")
    astar_path, astar_nodes, astar_time = astar(start_state, h_func)

    # Resultados textuais
    print("\n" + "─" * 60)
    print(f"{'Métrica':<25} {'BFS':>12} {'A*':>12}")
    print("─" * 60)
    b_m = len(bfs_path)  - 1 if bfs_path  else '—'
    a_m = len(astar_path) - 1 if astar_path else '—'
    print(f"{'Movimentos':<25} {str(b_m):>12} {str(a_m):>12}")
    print(f"{'Nós Expandidos':<25} {str(bfs_nodes):>12} {str(astar_nodes):>12}")
    print(f"{'Tempo (s)':<25} {bfs_time:>12.5f} {astar_time:>12.5f}")
    print("─" * 60)

    # Gerar imagens
    print("\nGerando visualizações ...")
    show_solution_summary(bfs_path, astar_path,
                          bfs_nodes, astar_nodes,
                          bfs_time, astar_time,
                          start_state, h_name)

    os.makedirs(_OUTPUT_DIR, exist_ok=True)
    if bfs_path:
        plot_full_path(bfs_path, 'BFS (Busca em Amplitude)',
                       '#3498DB',
                       os.path.join(_OUTPUT_DIR, 'caminho_bfs.png'))
    if astar_path:
        plot_full_path(astar_path, f'A* ({h_name})',
                       '#2ECC71',
                       os.path.join(_OUTPUT_DIR, 'caminho_astar.png'))

    plot_bar_comparison(bfs_nodes, astar_nodes,
                        b_m if isinstance(b_m, int) else 0,
                        a_m if isinstance(a_m, int) else 0,
                        bfs_time, astar_time,
                        os.path.join(_OUTPUT_DIR, 'comparacao_barras.png'))

    print("\nPronto! Arquivos gerados:")
    print("  • resultado_comparativo.png")
    print("  • caminho_bfs.png")
    print("  • caminho_astar.png")
    print("  • comparacao_barras.png")
    return bfs_path, astar_path

# ──────────────────────────────────────────────────────────
#  EXECUÇÃO DIRETA
# ──────────────────────────────────────────────────────────
if __name__ == '__main__':
    # Estado de exemplo do enunciado:
    # Inicial:                  Final (objetivo):
    # | 2 |   | 3 |            | 1 | 2 | 3 |
    # | 1 | 7 | 4 |            | 8 |   | 4 |
    # | 6 | 8 | 5 |            | 7 | 6 | 5 |
    example_start = (2, 0, 3,
                     1, 7, 4,
                     6, 8, 5)

    # Para usar estado aleatório, substitua por: start_state=None
    run(start_state=example_start, heuristic='manhattan')
