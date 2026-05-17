"""
GCC 128 - Inteligencia Artificial
Gerador de relatorio HTML comparativo: BFS vs A*
Execute: python src/gerar_relatorio.py
"""

import os
import random
import time as _time

from jogo_dos_oito import (
    GOAL, bfs, astar, random_state,
    manhattan_distance, misplaced_tiles, state_to_grid,
)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

TILE_COLORS = {
    0: '#1A3A5C',
    1: '#2980B9', 2: '#E67E22', 3: '#27AE60',
    4: '#8E44AD', 5: '#C0392B', 6: '#16A085',
    7: '#F39C12', 8: '#D35400',
}


def board_html(state, label=''):
    grid = state_to_grid(state)
    rows = ''
    for row in grid:
        cells = ''
        for val in row:
            bg = TILE_COLORS.get(val, '#555')
            txt = str(val) if val != 0 else ''
            cells += f'<td style="background:{bg};color:#fff;font-weight:bold;font-size:1.3em;width:52px;height:52px;text-align:center;vertical-align:middle;border-radius:7px;">{txt}</td>'
        rows += f'<tr>{cells}</tr>'
    lbl = f'<div style="text-align:center;font-size:0.8em;color:#555;margin-top:5px;">{label}</div>' if label else ''
    return (f'<table style="border-collapse:separate;border-spacing:4px;margin:0 auto;">'
            f'{rows}</table>{lbl}')


def pct(a, b):
    if b == 0:
        return '0%'
    return f'{100*(b-a)//b}%'


def run_benchmarks():
    states = {
        'Enunciado': (2, 0, 3, 1, 7, 4, 6, 8, 5),
    }
    random.seed(7)
    states['Medio (18)']  = random_state(18)
    random.seed(99)
    states['Dificil (30)'] = random_state(30)

    results = {}
    for name, state in states.items():
        print(f'  Rodando BFS em "{name}"...')
        pb, nb, tb = bfs(state)
        print(f'  Rodando A*(Manhattan) em "{name}"...')
        pm, nm, tm = astar(state, manhattan_distance)
        print(f'  Rodando A*(Pecas Fora) em "{name}"...')
        pp, np_, tp = astar(state, misplaced_tiles)
        results[name] = {
            'state': state,
            'bfs':      (pb, nb, tb),
            'astar_man': (pm, nm, tm),
            'astar_mis': (pp, np_, tp),
        }
    return results


def generate_html(results):
    rows_table = ''
    for name, r in results.items():
        pb, nb, tb = r['bfs']
        pm, nm, tm = r['astar_man']
        pp, np_, tp = r['astar_mis']
        mb = len(pb) - 1 if pb else 0
        mm = len(pm) - 1 if pm else 0

        rows_table += f"""
        <tr>
          <td><strong>{name}</strong></td>
          <td class="bfs">{mb}</td>
          <td class="bfs">{nb}</td>
          <td class="bfs">{tb:.4f}s</td>
          <td class="astar">{mm}</td>
          <td class="astar">{nm}</td>
          <td class="astar">{tm:.4f}s</td>
          <td class="astar">{len(pp)-1 if pp else 0}</td>
          <td class="astar">{np_}</td>
          <td class="astar">{tp:.4f}s</td>
          <td class="gain">{pct(nm, nb)}</td>
        </tr>"""

    boards_section = ''
    for name, r in results.items():
        state = r['state']
        h_man = manhattan_distance(state)
        h_mis = misplaced_tiles(state)
        pb, nb, tb = r['bfs']
        pm, nm, tm = r['astar_man']
        mb = len(pb) - 1 if pb else 0
        mm = len(pm) - 1 if pm else 0

        boards_section += f"""
        <div class="case-block">
          <h3>Estado: {name}</h3>
          <div class="boards-row">
            <div>{board_html(state, 'Inicial')}</div>
            <div class="arrow">&#8594;</div>
            <div>{board_html(GOAL, 'Objetivo')}</div>
            <div class="case-stats">
              <p><span class="tag bfs-tag">BFS</span> {mb} movimentos &bull; {nb} nos &bull; {tb:.4f}s</p>
              <p><span class="tag astar-tag">A* Manhattan</span> {mm} movimentos &bull; {nm} nos &bull; {tm:.4f}s</p>
              <p><span class="tag">h(Manhattan)</span> = {h_man} &nbsp;&nbsp; <span class="tag">h(Pecas Fora)</span> = {h_mis}</p>
              <p class="gain-text">A* expandiu <strong>{pct(nm, nb)}</strong> menos nos que BFS</p>
            </div>
          </div>
        </div>"""

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Relatorio - Jogo dos Oito - GCC 128</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: #f5f7fa;
    color: #1a1a2e;
    line-height: 1.7;
  }}
  .container {{ max-width: 900px; margin: 0 auto; padding: 40px 24px; }}

  /* Capa */
  .cover {{
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    color: white;
    text-align: center;
    padding: 70px 40px;
    border-radius: 12px;
    margin-bottom: 50px;
  }}
  .cover .institution {{ font-size: 1em; opacity: 0.75; letter-spacing: 1px; }}
  .cover h1 {{ font-size: 2.4em; margin: 20px 0 10px; }}
  .cover .subtitle {{ font-size: 1.1em; opacity: 0.85; margin-bottom: 30px; }}
  .cover .meta {{ font-size: 0.9em; opacity: 0.6; }}
  .cover .divider {{ width: 60px; height: 3px; background: #3498DB; margin: 20px auto; }}

  /* Secoes */
  h2 {{
    font-size: 1.5em;
    color: #16213e;
    margin: 2.5em 0 0.8em;
    padding-bottom: 8px;
    border-bottom: 3px solid #3498DB;
  }}
  h3 {{ font-size: 1.15em; color: #2C3E50; margin: 1.5em 0 0.5em; }}
  p {{ margin-bottom: 0.8em; }}

  /* Cards */
  .card {{
    background: white;
    border-radius: 10px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
  }}
  .card-row {{
    display: flex;
    gap: 20px;
    margin-bottom: 20px;
  }}
  .card-row .card {{ flex: 1; }}

  /* Algoritmos */
  .algo-bfs {{ border-top: 4px solid #3498DB; }}
  .algo-astar {{ border-top: 4px solid #2ECC71; }}
  .algo-title {{ font-size: 1.1em; font-weight: bold; margin-bottom: 8px; }}
  .algo-title.bfs {{ color: #3498DB; }}
  .algo-title.astar {{ color: #2ECC71; }}

  /* Formula */
  .formula {{
    background: #f0f4f8;
    border-left: 4px solid #3498DB;
    padding: 12px 16px;
    border-radius: 0 6px 6px 0;
    font-family: monospace;
    font-size: 1.05em;
    margin: 10px 0;
  }}

  /* Boards */
  .boards-row {{
    display: flex;
    align-items: center;
    gap: 20px;
    flex-wrap: wrap;
    margin: 15px 0;
  }}
  .arrow {{
    font-size: 2em;
    color: #3498DB;
  }}
  .case-stats p {{ margin: 6px 0; font-size: 0.9em; }}
  .case-block {{
    background: white;
    border-radius: 10px;
    padding: 20px 24px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
  }}
  .case-block h3 {{ margin-top: 0; margin-bottom: 12px; color: #16213e; }}

  /* Tags */
  .tag {{
    display: inline-block;
    background: #e8ecf0;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 0.8em;
    font-weight: bold;
    margin-right: 4px;
  }}
  .bfs-tag {{ background: #d6eaf8; color: #1a6aa8; }}
  .astar-tag {{ background: #d5f5e3; color: #1a7a40; }}
  .gain-text {{ color: #27AE60; font-size: 0.9em; margin-top: 8px !important; }}

  /* Tabela */
  .result-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88em;
    margin: 16px 0;
  }}
  .result-table th {{
    background: #16213e;
    color: white;
    padding: 10px 8px;
    text-align: center;
  }}
  .result-table td {{
    padding: 9px 8px;
    text-align: center;
    border-bottom: 1px solid #e8ecf0;
  }}
  .result-table tr:nth-child(even) td {{ background: #f8fafc; }}
  .result-table .bfs {{ color: #1a6aa8; }}
  .result-table .astar {{ color: #1a7a40; }}
  .result-table .gain {{ color: #c0392b; font-weight: bold; }}
  .thead-group th {{ font-size: 0.8em; padding: 5px 8px; }}

  /* Heuristicas */
  .heuristic-box {{
    background: white;
    border-radius: 10px;
    padding: 20px;
    margin-bottom: 16px;
    border-left: 5px solid #8E44AD;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
  }}
  .heuristic-box.h2 {{ border-left-color: #E67E22; }}

  /* Conclusao */
  .conclusion-box {{
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    color: white;
    border-radius: 10px;
    padding: 24px;
    margin-top: 30px;
  }}
  .conclusion-box h2 {{ color: #3498DB; border-bottom-color: #3498DB; }}
  .conclusion-box p {{ opacity: 0.9; }}

  /* Propriedades */
  .prop-table {{ width: 100%; border-collapse: collapse; font-size: 0.9em; }}
  .prop-table th {{
    background: #ecf0f1; color: #2C3E50;
    padding: 8px 12px; text-align: left;
  }}
  .prop-table td {{ padding: 8px 12px; border-bottom: 1px solid #ecf0f1; }}
  .yes {{ color: #27AE60; font-weight: bold; }}
  .dep {{ color: #F39C12; font-weight: bold; }}

  @media print {{
    body {{ background: white; }}
    .card, .case-block, .heuristic-box {{ box-shadow: none; border: 1px solid #ddd; }}
  }}
</style>
</head>
<body>
<div class="container">

  <!-- CAPA -->
  <div class="cover">
    <div class="institution">UNIVERSIDADE FEDERAL DE LAVRAS &nbsp;&bull;&nbsp; GCC 128 &mdash; INTELIGENCIA ARTIFICIAL</div>
    <div class="divider"></div>
    <h1>Jogo dos Oito</h1>
    <div class="subtitle">Metodos de Busca: BFS (Busca em Amplitude) vs A*</div>
    <div class="divider"></div>
    <div class="meta">Trabalho Pratico 04 &nbsp;&bull;&nbsp; 2026</div>
  </div>

  <!-- INTRODUCAO -->
  <h2>1. Introducao</h2>
  <div class="card">
    <p>
      O <strong>Jogo dos Oito</strong> e um quebra-cabeca classico da Inteligencia Artificial
      composto por uma grade 3&times;3 com oito pecas numeradas (1&ndash;8) e um espaco vazio.
      O objetivo e mover as pecas — deslizando-as para o espaco vazio — ate atingir uma
      configuracao objetivo predefinida.
    </p>
    <p>
      Este trabalho implementa e compara dois algoritmos de busca aplicados ao problema:
      <strong>BFS (Busca em Amplitude)</strong>, um metodo <em>cego</em> (nao informado), e
      <strong>A*</strong>, um metodo <em>informado</em> que usa heuristicas para guiar a busca
      de forma mais eficiente.
    </p>
    <div class="boards-row" style="justify-content:center;gap:40px;margin-top:16px;">
      <div>
        {board_html((2,0,3,1,7,4,6,8,5), 'Estado inicial (enunciado)')}
      </div>
      <div class="arrow">&#8594;</div>
      <div>
        {board_html(GOAL, 'Estado objetivo')}
      </div>
    </div>
    <p style="margin-top:14px;">
      O espaco de estados do Jogo dos Oito possui <strong>9! = 362.880</strong> configuracoes,
      das quais exatamente metade (181.440) sao alcancaveis a partir de qualquer estado inicial
      soluvel. A solucionabilidade e verificada contando o numero de inversoes: um estado e
      soluvel se e somente se o numero de inversoes e par.
    </p>
  </div>

  <!-- ALGORITMOS -->
  <h2>2. Algoritmos de Busca</h2>
  <div class="card-row">
    <div class="card algo-bfs">
      <div class="algo-title bfs">BFS &mdash; Busca em Amplitude</div>
      <p>
        Algoritmo de busca cega que explora todos os nos de uma profundidade antes de avancar
        para a proxima. Utiliza uma fila FIFO (deque) para gerenciar a fronteira.
      </p>
      <ul style="padding-left:18px;margin:8px 0;">
        <li><strong>Completo:</strong> sim &mdash; sempre encontra solucao se ela existir</li>
        <li><strong>Otimo:</strong> sim &mdash; garante o menor numero de movimentos</li>
        <li><strong>Complexidade de tempo:</strong> O(b<sup>d</sup>)</li>
        <li><strong>Complexidade de espaco:</strong> O(b<sup>d</sup>)</li>
      </ul>
      <p style="font-size:0.85em;color:#666;margin-top:8px;">
        onde <em>b</em> = fator de ramificacao (&asymp;3) e <em>d</em> = profundidade da solucao.
      </p>
    </div>
    <div class="card algo-astar">
      <div class="algo-title astar">A* &mdash; Busca Heuristica</div>
      <p>
        Algoritmo informado que ordena os nos por f(n) = g(n) + h(n), usando uma fila de
        prioridade (min-heap). Expande sistematicamente os estados mais promissores primeiro.
      </p>
      <div class="formula">f(n) = g(n) + h(n)</div>
      <ul style="padding-left:18px;margin:8px 0;font-size:0.95em;">
        <li><strong>g(n)</strong>: custo real do estado inicial ate n</li>
        <li><strong>h(n)</strong>: estimativa heuristica de n ate o objetivo</li>
      </ul>
      <ul style="padding-left:18px;margin:8px 0;">
        <li><strong>Completo:</strong> sim</li>
        <li><strong>Otimo:</strong> sim, se h(n) for admissivel</li>
        <li><strong>Complexidade:</strong> exponencial no pior caso, mas drasticamente reduzida por boas heuristicas</li>
      </ul>
    </div>
  </div>

  <div class="card">
    <h3>Comparacao de Propriedades</h3>
    <table class="prop-table">
      <tr>
        <th>Criterio</th>
        <th>BFS</th>
        <th>A* (Manhattan)</th>
        <th>A* (Pecas Fora)</th>
      </tr>
      <tr><td>Tipo</td><td>Cego</td><td>Informado</td><td>Informado</td></tr>
      <tr><td>Completo</td><td class="yes">Sim</td><td class="yes">Sim</td><td class="yes">Sim</td></tr>
      <tr><td>Otimo</td><td class="yes">Sim</td><td class="yes">Sim</td><td class="yes">Sim</td></tr>
      <tr><td>Heuristica admissivel</td><td>&mdash;</td><td class="yes">Sim</td><td class="yes">Sim</td></tr>
      <tr><td>Eficiencia em estados dificeis</td><td style="color:#c0392b">Baixa</td><td class="yes">Alta</td><td class="dep">Media</td></tr>
      <tr><td>Estrutura de fronteira</td><td>Fila FIFO</td><td>Min-heap</td><td>Min-heap</td></tr>
    </table>
  </div>

  <!-- HEURISTICAS -->
  <h2>3. Heuristicas</h2>

  <div class="heuristic-box">
    <h3>Distancia de Manhattan</h3>
    <p>
      Soma das distancias horizontais e verticais de cada peca ate sua posicao objetivo,
      ignorando as demais pecas (sem obstaculos). E a heuristica mais informativa das duas.
    </p>
    <div class="formula">
      h(n) = &sum; |linha(i) &minus; linha_goal(i)| + |col(i) &minus; col_goal(i)|
    </div>
    <p style="margin-top:8px;font-size:0.9em;color:#555;">
      <strong>Admissibilidade:</strong> nunca superestima o custo real, pois cada peca precisa
      de pelo menos essa quantidade de movimentos para chegar ao objetivo (sem considerar bloqueios).
    </p>
  </div>

  <div class="heuristic-box h2">
    <h3>Pecas Fora do Lugar</h3>
    <p>
      Conta o numero de pecas que nao estao em sua posicao objetivo (excluindo o espaco vazio).
      E mais simples e menos informativa que Manhattan.
    </p>
    <div class="formula">
      h(n) = |{{ i : estado[i] &ne; 0 e estado[i] &ne; objetivo[i] }}|
    </div>
    <p style="margin-top:8px;font-size:0.9em;color:#555;">
      <strong>Admissibilidade:</strong> cada peca fora do lugar precisa de pelo menos 1 movimento,
      portanto nunca superestima. Porem, e dominada pela distancia de Manhattan (h<sub>man</sub> &ge; h<sub>mis</sub>).
    </p>
  </div>

  <!-- RESULTADOS -->
  <h2>4. Resultados Experimentais</h2>

  <h3>4.1 Analise por Estado</h3>
  {boards_section}

  <h3>4.2 Tabela Comparativa Geral</h3>
  <div class="card" style="overflow-x:auto;">
    <table class="result-table">
      <thead>
        <tr>
          <th rowspan="2">Estado</th>
          <th colspan="3" style="background:#1a5276">BFS</th>
          <th colspan="3" style="background:#1a6b3c">A* Manhattan</th>
          <th colspan="3" style="background:#7d3c00">A* Pecas Fora</th>
          <th rowspan="2" style="background:#6c0000">Reducao<br>nos (BFS&rarr;A*)</th>
        </tr>
        <tr class="thead-group">
          <th style="background:#1a5276">Mov.</th>
          <th style="background:#1a5276">Nos</th>
          <th style="background:#1a5276">Tempo</th>
          <th style="background:#1a6b3c">Mov.</th>
          <th style="background:#1a6b3c">Nos</th>
          <th style="background:#1a6b3c">Tempo</th>
          <th style="background:#7d3c00">Mov.</th>
          <th style="background:#7d3c00">Nos</th>
          <th style="background:#7d3c00">Tempo</th>
        </tr>
      </thead>
      <tbody>
        {rows_table}
      </tbody>
    </table>
  </div>

  <h3>4.3 Analise dos Resultados</h3>
  <div class="card">
    <p>
      Os experimentos confirmam que ambos os algoritmos encontram solucoes otimas (mesmo numero
      de movimentos), porem com eficiencias drasticamente diferentes:
    </p>
    <ul style="padding-left:18px;margin:10px 0;">
      <li>
        <strong>BFS</strong> explora os nos sistematicamente por nivel, sem qualquer orientacao.
        Em estados mais dificeis, o numero de nos expandidos cresce exponencialmente com a
        profundidade da solucao &mdash; tornando-o impraticavel para problemas complexos.
      </li>
      <li>
        <strong>A* com Manhattan</strong> reduz drasticamente o numero de nos expandidos ao
        priorizar estados mais proximos do objetivo. A heuristica Manhattan e mais informativa
        que Pecas Fora, resultando em expansao menor e tempo de execucao inferior.
      </li>
      <li>
        <strong>A* com Pecas Fora</strong> tambem supera BFS, mas de forma menos expressiva
        que Manhattan, pois subestima mais o custo real.
      </li>
    </ul>
    <p>
      Ambas as heuristicas sao <strong>admissiveis</strong> (nunca superestimam o custo real)
      e garantem otimalidade. A heuristica Manhattan <em>domina</em> Pecas Fora
      (h<sub>man</sub> &ge; h<sub>mis</sub> para todo estado), o que explica sua superioridade pratica.
    </p>
  </div>

  <!-- CONCLUSAO -->
  <div class="conclusion-box">
    <h2 style="color:#3498DB;border-bottom-color:#3498DB;">5. Conclusao</h2>
    <p>
      O Jogo dos Oito demonstra de forma clara as diferencas fundamentais entre busca cega e
      busca informada. O A* com distancia de Manhattan mostrou-se significativamente superior ao
      BFS em todos os cenarios testados, expandindo menos nos e executando mais rapidamente,
      enquanto garantindo a mesma qualidade de solucao.
    </p>
    <p style="margin-top:10px;">
      A escolha da heuristica impacta diretamente o desempenho: heuristicas mais informativas
      (mais proximas do custo real, sem superestima-lo) guiam melhor a busca. Em dominios como
      o Jogo dos Oito, a distancia de Manhattan representa um excelente balanco entre qualidade
      da estimativa e custo de calculo.
    </p>
    <p style="margin-top:10px;font-size:0.85em;opacity:0.7;">
      Relatorio gerado automaticamente por gerar_relatorio.py &nbsp;&bull;&nbsp; GCC 128 / 2026
    </p>
  </div>

</div>
</body>
</html>"""
    return html


if __name__ == '__main__':
    print('Executando benchmarks...')
    results = run_benchmarks()
    print('Gerando HTML...')
    html = generate_html(results)
    out_path = os.path.join(OUTPUT_DIR, 'relatorio.html')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'Relatorio salvo em: {out_path}')
