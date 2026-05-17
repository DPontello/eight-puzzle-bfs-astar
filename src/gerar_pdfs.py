"""
GCC 128 - Inteligencia Artificial
Gerador de PDFs: Relatorio e Apresentacao
Execute: python src/gerar_pdfs.py
"""
import os, random
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, HRFlowable, Flowable,
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.pdfgen import canvas as pdfcanvas

from jogo_dos_oito import (
    GOAL, bfs, astar, random_state,
    manhattan_distance, misplaced_tiles,
)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs')
os.makedirs(OUTPUT_DIR, exist_ok=True)

STUDENT_1   = 'Hugo Dias Pontello'
STUDENT_2   = 'Gabriel Fagundes'
COURSE      = 'GCC 128 - Inteligencia Artificial'
INSTITUTION = 'Universidade Federal de Lavras - UFLA'
YEAR        = '2026'

C_DARK  = HexColor('#1A1A2E')
C_BFS   = HexColor('#2980B9')
C_ASTAR = HexColor('#27AE60')
C_LIGHT = HexColor('#F5F7FA')
C_LGRAY = HexColor('#E8ECF0')
C_DGRAY = HexColor('#7F8C8D')
C_BODY  = HexColor('#2C3E50')

TILE_C = {
    0: HexColor('#BDC3C7'),
    1: HexColor('#2980B9'), 2: HexColor('#E67E22'), 3: HexColor('#27AE60'),
    4: HexColor('#8E44AD'), 5: HexColor('#C0392B'), 6: HexColor('#16A085'),
    7: HexColor('#F39C12'), 8: HexColor('#D35400'),
}

def pct(a, b):
    return f'{100*(b-a)//b}%' if b > 0 else '0%'

def run_benchmarks():
    states = {'Enunciado': (2, 0, 3, 1, 7, 4, 6, 8, 5)}
    random.seed(7);  states['Medio (18)']   = random_state(18)
    random.seed(99); states['Dificil (30)'] = random_state(30)
    out = {}
    for name, state in states.items():
        print(f'    {name}...')
        pb, nb, tb = bfs(state)
        pm, nm, tm = astar(state, manhattan_distance)
        pp, np_, tp = astar(state, misplaced_tiles)
        out[name] = {'state': state,
                     'bfs':       (pb, nb, tb),
                     'astar_man': (pm, nm, tm),
                     'astar_mis': (pp, np_, tp)}
    return out


# ── Custom flowable: tabuleiro ────────────────────────────────────────────
class PuzzleBoard(Flowable):
    def __init__(self, state, title='', sz=1.25*cm, gap=0.07*cm):
        self.state = state
        self.title = title
        self.sz    = sz
        self.gap   = gap
        total = sz * 3 + gap * 2
        self.width  = total
        self.height = total + (0.45*cm if title else 0)
        super().__init__()

    def wrap(self, *_):
        return self.width, self.height

    def draw(self):
        cv  = self.canv
        sz  = self.sz
        gap = self.gap
        if self.title:
            cv.setFont('Helvetica', 8)
            cv.setFillColor(C_DGRAY)
            cv.drawCentredString(self.width / 2, self.height - 0.35*cm, self.title)
        for idx, val in enumerate(self.state):
            row, col = divmod(idx, 3)
            x = col * (sz + gap)
            y = (2 - row) * (sz + gap)
            cv.setFillColor(TILE_C.get(val, HexColor('#95A5A6')))
            cv.roundRect(x, y, sz, sz, 0.08*cm, fill=1, stroke=0)
            if val != 0:
                cv.setFillColor(white)
                cv.setFont('Helvetica-Bold', int(sz * 0.44))
                cv.drawCentredString(x + sz / 2, y + sz * 0.28, str(val))


# ── helpers ───────────────────────────────────────────────────────────────
def S(name, **kw):
    d = dict(fontName='Helvetica', fontSize=10, textColor=C_BODY,
             leading=16, spaceAfter=8)
    d.update(kw)
    return ParagraphStyle(name, **d)

def prop_table(data, accent):
    t = Table(data, colWidths=[5*cm, 9.4*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), accent),
        ('TEXTCOLOR',     (0,0), (-1,0), white),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 9),
        ('LEFTPADDING',   (0,0), (-1,-1), 8),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [C_LIGHT, white]),
        ('GRID',          (0,0), (-1,-1), 0.5, C_LGRAY),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
    ]))
    return t

def results_table(results):
    rows = [['Estado', 'BFS Mov.', 'BFS Nos', 'BFS Tempo',
             'A* Man Mov.', 'A* Man Nos', 'A* Man Tempo', 'Reducao']]
    for name, r in results.items():
        pb, nb, tb = r['bfs']
        pm, nm, tm = r['astar_man']
        rows.append([name,
                     str(len(pb)-1 if pb else 0), f'{nb:,}', f'{tb:.4f}s',
                     str(len(pm)-1 if pm else 0), f'{nm:,}', f'{tm:.4f}s',
                     pct(nm, nb)])
    cw = [3.2*cm, 1.5*cm, 2*cm, 1.9*cm, 1.5*cm, 2*cm, 1.9*cm, 1.5*cm]
    t  = Table(rows, colWidths=cw)
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), C_DARK),
        ('BACKGROUND',    (1,0), (3,0), C_BFS),
        ('BACKGROUND',    (4,0), (6,0), C_ASTAR),
        ('BACKGROUND',    (7,0), (7,0), HexColor('#F39C12')),
        ('TEXTCOLOR',     (0,0), (-1,0), white),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ALIGN',         (0,0), (-1,-1), 'CENTER'),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [C_LIGHT, white]),
        ('GRID',          (0,0), (-1,-1), 0.5, C_LGRAY),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TEXTCOLOR',     (7,1), (7,-1), HexColor('#C0392B')),
        ('FONTNAME',      (7,1), (7,-1), 'Helvetica-Bold'),
    ]))
    return t


# ═══════════════════════════════════════════════════════════════
#  RELATORIO PDF
# ═══════════════════════════════════════════════════════════════
def make_report(results, filepath):
    doc = SimpleDocTemplate(
        filepath, pagesize=A4,
        rightMargin=2.2*cm, leftMargin=2.2*cm,
        topMargin=2.8*cm,   bottomMargin=2.5*cm,
        title='Relatorio - Jogo dos Oito - GCC 128',
        author=f'{STUDENT_1}, {STUDENT_2}',
    )

    T   = S('T',   fontName='Helvetica-Bold', fontSize=26, textColor=C_DARK,
                   alignment=TA_CENTER, spaceAfter=10, leading=32)
    Sub = S('Sub', fontSize=13, textColor=C_DGRAY, alignment=TA_CENTER, spaceAfter=6)
    M   = S('M',   fontSize=10, textColor=C_DGRAY, alignment=TA_CENTER, spaceAfter=4)
    Nm  = S('Nm',  fontName='Helvetica-Bold', fontSize=13, textColor=C_DARK,
                   alignment=TA_CENTER, spaceAfter=4)
    H1  = S('H1',  fontName='Helvetica-Bold', fontSize=14, textColor=C_BFS,
                   spaceBefore=18, spaceAfter=6)
    H2  = S('H2',  fontName='Helvetica-Bold', fontSize=11, textColor=C_DARK,
                   spaceBefore=12, spaceAfter=5)
    B   = S('B',   alignment=TA_JUSTIFY)
    Cd  = S('Cd',  fontName='Courier', fontSize=9, textColor=C_BFS,
                   backColor=C_LIGHT, leftIndent=12, rightIndent=12,
                   borderPadding=6, spaceBefore=4, spaceAfter=8)
    Sm  = S('Sm',  fontSize=8, textColor=C_DGRAY, spaceAfter=3)
    Gn  = S('Gn',  fontSize=9, textColor=C_ASTAR, spaceBefore=3, spaceAfter=10)
    Ft  = S('Ft',  fontSize=8, textColor=C_DGRAY, alignment=TA_CENTER)
    Bu  = S('Bu',  leftIndent=16, spaceAfter=5, textColor=C_BODY)

    story = []

    # ── Capa ────────────────────────────────────────────────
    story += [
        Spacer(1, 3.5*cm),
        Paragraph(INSTITUTION, M),
        Paragraph(COURSE, M),
        Paragraph('Trabalho Pratico 04', M),
        Spacer(1, 0.8*cm),
        HRFlowable(width='100%', thickness=3, color=C_BFS, spaceAfter=18),
        Paragraph('Jogo dos Oito', T),
        Paragraph('Metodos de Busca: BFS vs A*', Sub),
        HRFlowable(width='100%', thickness=3, color=C_BFS, spaceBefore=18, spaceAfter=30),
        Spacer(1, 1.5*cm),
        Paragraph('Alunos:', M),
        Paragraph(STUDENT_1, Nm),
        Paragraph(STUDENT_2, Nm),
        Spacer(1, 0.5*cm),
        Paragraph(YEAR, M),
        PageBreak(),
    ]

    # ── 1. Introducao ───────────────────────────────────────
    story += [
        Paragraph('1. Introducao', H1),
        HRFlowable(width='100%', thickness=1, color=C_LGRAY, spaceAfter=10),
        Paragraph(
            'O <b>Jogo dos Oito</b> e um quebra-cabeca classico da Inteligencia Artificial '
            'composto por uma grade 3x3 com oito pecas numeradas e um espaco vazio. '
            'O objetivo e deslizar as pecas ate atingir uma configuracao objetivo.', B),
        Paragraph(
            'Este trabalho implementa e compara <b>BFS (Busca em Amplitude)</b>, metodo '
            'cego, com <b>A*</b>, metodo informado guiado por heuristicas. Ambos sao '
            'completos e otimos, mas diferem drasticamente em eficiencia.', B),
        Paragraph(
            'O espaco de estados possui 9! = 362.880 configuracoes, das quais 181.440 '
            'sao soluveis. A solucionabilidade e verificada pela paridade do numero de inversoes.', B),
    ]

    b1 = PuzzleBoard((2, 0, 3, 1, 7, 4, 6, 8, 5), 'Inicial')
    b2 = PuzzleBoard(GOAL, 'Objetivo')
    arrow = Paragraph('<b>-&gt;</b>',
                      S('ar', fontName='Helvetica-Bold', fontSize=20,
                        textColor=C_BFS, alignment=TA_CENTER))
    bt = Table([[b1, arrow, b2]], colWidths=[5*cm, 2*cm, 5*cm], rowHeights=[4.8*cm])
    bt.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'CENTER'),
                             ('VALIGN', (0,0), (-1,-1), 'MIDDLE')]))
    outer = Table([[bt]], colWidths=[16*cm])
    outer.setStyle(TableStyle([('ALIGN', (0,0), (0,0), 'CENTER')]))
    story += [Spacer(1, 0.3*cm), outer, Spacer(1, 0.5*cm)]

    # ── 2. Algoritmos ───────────────────────────────────────
    story += [
        Paragraph('2. Algoritmos de Busca', H1),
        HRFlowable(width='100%', thickness=1, color=C_LGRAY, spaceAfter=10),
        Paragraph('2.1 BFS - Busca em Amplitude', H2),
        Paragraph(
            'Explora todos os nos de profundidade d antes de avancar para d+1. '
            'Gerencia a fronteira com uma <b>fila FIFO</b>. Garante o caminho com '
            'menor numero de movimentos, mas o custo exponencial limita seu uso '
            'em estados mais profundos.', B),
        prop_table([['Propriedade','BFS'], ['Completo','Sim'],
                    ['Otimo','Sim - menor numero de movimentos'],
                    ['Complexidade','O(b^d) tempo e espaco'],
                    ['Heuristica','Nao utiliza']], C_BFS),
        Spacer(1, 0.4*cm),
        Paragraph('2.2 A* - Busca Heuristica', H2),
        Paragraph(
            'Ordena os estados por <b>f(n) = g(n) + h(n)</b> usando um <b>min-heap</b>. '
            'Com heuristica admissivel garante otimalidade e expande drasticamente '
            'menos nos que BFS.', B),
        Paragraph('f(n) = g(n) + h(n)   |   g(n) = custo real   |   h(n) = estimativa heuristica', Cd),
        prop_table([['Propriedade','A*'], ['Completo','Sim'],
                    ['Otimo','Sim, se h(n) for admissivel'],
                    ['Complexidade','Exponencial, drasticamente reduzida por h(n)'],
                    ['Heuristica','Obrigatoria']], C_ASTAR),
    ]

    # ── 3. Heuristicas ──────────────────────────────────────
    story += [
        Spacer(1, 0.3*cm),
        Paragraph('3. Heuristicas', H1),
        HRFlowable(width='100%', thickness=1, color=C_LGRAY, spaceAfter=10),
        Paragraph('3.1 Distancia de Manhattan', H2),
        Paragraph(
            'Soma das distancias horizontais e verticais de cada peca ate sua posicao '
            'objetivo, sem considerar obstaculos. Nunca superestima o custo real.', B),
        Paragraph('h(n) = sum( |row_i - row_goal| + |col_i - col_goal| )  para todo i != 0', Cd),
        Paragraph('3.2 Pecas Fora do Lugar', H2),
        Paragraph(
            'Conta as pecas fora da posicao objetivo. Tambem admissivel, mas menos '
            'informativa — subestima mais o custo real que Manhattan.', B),
        Paragraph('h(n) = count( estado[i] != objetivo[i]  e  estado[i] != 0 )', Cd),
        Paragraph(
            'Manhattan <b>domina</b> Pecas Fora: h_man(n) >= h_mis(n) para todo n, '
            'garantindo que A* com Manhattan sempre expanda igual ou menos nos.', B),
        PageBreak(),
    ]

    # ── 4. Resultados ───────────────────────────────────────
    story += [
        Paragraph('4. Resultados Experimentais', H1),
        HRFlowable(width='100%', thickness=1, color=C_LGRAY, spaceAfter=10),
        Paragraph(
            'Tres estados foram testados: o estado do enunciado, um estado medio '
            '(18 embaralhamentos) e um estado dificil (30 embaralhamentos).', B),
        results_table(results),
        Spacer(1, 0.5*cm),
        Paragraph('4.1 Analise por Estado', H2),
    ]

    for name, r in results.items():
        pb, nb, tb = r['bfs']
        pm, nm, tm = r['astar_man']
        pp, np_, tp = r['astar_mis']
        mb = len(pb)-1 if pb else 0
        mm = len(pm)-1 if pm else 0
        mp = len(pp)-1 if pp else 0
        h_man = manhattan_distance(r['state'])
        h_mis = misplaced_tiles(r['state'])

        inner = [
            Paragraph(f'<b>Estado: {name}</b>', H2),
            Paragraph(f'h(Manhattan) = {h_man}    |    h(Pecas Fora) = {h_mis}', Sm),
        ]
        data = [['Algoritmo', 'Movimentos', 'Nos Expandidos', 'Tempo (s)'],
                ['BFS',            str(mb), f'{nb:,}', f'{tb:.5f}'],
                ['A* (Manhattan)', str(mm), f'{nm:,}', f'{tm:.5f}'],
                ['A* (Pecas Fora)', str(mp), f'{np_:,}', f'{tp:.5f}']]
        t = Table(data, colWidths=[4*cm, 2.8*cm, 4*cm, 2.8*cm])
        t.setStyle(TableStyle([
            ('BACKGROUND',    (0,0), (-1,0), C_DARK),
            ('TEXTCOLOR',     (0,0), (-1,0), white),
            ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE',      (0,0), (-1,-1), 9),
            ('ALIGN',         (0,0), (-1,-1), 'CENTER'),
            ('ROWBACKGROUNDS',(0,1), (-1,-1), [C_LIGHT, white]),
            ('GRID',          (0,0), (-1,-1), 0.5, C_LGRAY),
            ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
            ('TOPPADDING',    (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ]))
        inner.append(t)
        inner.append(Paragraph(
            f'A* Manhattan: {nb-nm:,} nos a menos ({pct(nm, nb)} de reducao em relacao ao BFS).', Gn))
        story.append(KeepTogether(inner))

    # ── 5. Conclusao ────────────────────────────────────────
    story += [
        PageBreak(),
        Paragraph('5. Conclusao', H1),
        HRFlowable(width='100%', thickness=1, color=C_LGRAY, spaceAfter=10),
        Paragraph(
            'Os experimentos confirmam que ambos os algoritmos encontram solucoes '
            'otimas (mesmo numero de movimentos). O A* com Manhattan demonstrou '
            'superioridade expressiva em eficiencia em todos os cenarios testados:', B),
    ]
    for b in ['BFS expande exponencialmente mais nos em estados dificeis, tornando-se inviavel para profundidades altas.',
              'A* com Manhattan reduz os nos expandidos, com ganhos superiores a 95% em estados dificeis.',
              'Manhattan domina Pecas Fora do Lugar, expandindo menos nos.',
              'Ambas as heuristicas sao admissiveis, garantindo otimalidade do A*.']:
        story.append(Paragraph(f'•  {b}', Bu))

    story += [
        Spacer(1, 1.5*cm),
        HRFlowable(width='100%', thickness=2, color=C_BFS, spaceAfter=8),
        Paragraph(f'{COURSE}  |  {INSTITUTION}  |  {YEAR}', Ft),
    ]

    def header_footer(canvas_obj, doc_obj):
        W, H = A4
        canvas_obj.saveState()
        if doc_obj.page > 1:
            canvas_obj.setFont('Helvetica', 7)
            canvas_obj.setFillColor(C_DGRAY)
            canvas_obj.drawString(2.2*cm, H - 2*cm,
                                  f'{COURSE}  |  Jogo dos Oito - BFS vs A*')
            canvas_obj.drawRightString(W - 2.2*cm, H - 2*cm,
                                       f'Pagina {doc_obj.page}')
            canvas_obj.setStrokeColor(C_LGRAY)
            canvas_obj.setLineWidth(0.5)
            canvas_obj.line(2.2*cm, H - 2.15*cm, W - 2.2*cm, H - 2.15*cm)
        canvas_obj.restoreState()

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f'  Relatorio salvo: {filepath}')


# ═══════════════════════════════════════════════════════════════
#  APRESENTACAO PDF
# ═══════════════════════════════════════════════════════════════
def make_presentation(results, filepath):
    W, H = landscape(A4)
    M    = 52

    c = pdfcanvas.Canvas(filepath, pagesize=(W, H))

    slides = [_s_cover, _s_problem, _s_bfs, _s_astar,
              _s_heuristics, _s_results, _s_interface,
              _s_comparison, _s_conclusion]

    for i, fn in enumerate(slides):
        fn(c, W, H, M, i + 1, len(slides), results)
        c.showPage()

    c.save()
    print(f'  Apresentacao salva: {filepath}')


# ── slide helpers ─────────────────────────────────────────────
def _base(c, W, H, M, num, total):
    c.setFillColor(HexColor('#0D1117')); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(HexColor('#21262D')); c.rect(0, 0, W, 2, fill=1, stroke=0)
    c.setFont('Helvetica', 9); c.setFillColor(HexColor('#484F58'))
    c.drawRightString(W - M, 16, f'{num} / {total}')

def _tag(c, x, y, text, bg='#21262D', fg='#8B949E'):
    tw = len(text) * 6.2 + 18
    c.setFillColor(HexColor(bg)); c.roundRect(x, y - 5, tw, 20, 4, fill=1, stroke=0)
    c.setFont('Helvetica-Bold', 9); c.setFillColor(HexColor(fg))
    c.drawString(x + 9, y + 2, text)

def _txt(c, x, y, text, font='Helvetica', size=12, color='#E6EDF3'):
    c.setFont(font, size); c.setFillColor(HexColor(color)); c.drawString(x, y, text)

def _board(c, state, x, y, sz=46, gap=5):
    for idx, val in enumerate(state):
        r, col = divmod(idx, 3)
        bx, by = x + col*(sz+gap), y - r*(sz+gap)
        c.setFillColor(TILE_C.get(val, HexColor('#555')))
        if val == 0: c.setFillColor(HexColor('#0D2137'))
        c.roundRect(bx, by, sz, sz, 5, fill=1, stroke=0)
        if val:
            c.setFillColor(white); c.setFont('Helvetica-Bold', 19)
            c.drawCentredString(bx+sz/2, by+sz*0.27, str(val))

def _bullet(c, x, y, text, ok=True, size=11):
    color = '#2ECC71' if ok else '#E74C3C'
    c.setFont('Helvetica-Bold', size); c.setFillColor(HexColor(color))
    c.drawString(x, y, '+' if ok else '-')
    c.setFont('Helvetica', size); c.setFillColor(HexColor('#8B949E'))
    c.drawString(x + 16, y, text)

def _code_box(c, x, y, w, h, lines):
    c.setFillColor(HexColor('#161B22')); c.roundRect(x, y, w, h, 8, fill=1, stroke=0)
    cy = y + h - 22
    for line in lines:
        col = '#58A6FF' if any(line.startswith(k) for k in ('enquanto','se ','para')) else '#8B949E'
        c.setFont('Courier', 10); c.setFillColor(HexColor(col))
        c.drawString(x + 14, cy, line); cy -= 19


# ── slides ────────────────────────────────────────────────────
def _s_cover(c, W, H, M, n, total, _r):
    _base(c, W, H, M, n, total)
    c.setFillColor(HexColor('#0D1830')); c.circle(W*.28, H*.5, 210, fill=1, stroke=0)
    c.setFillColor(HexColor('#0D1117')); c.circle(W*.28, H*.5, 170, fill=1, stroke=0)
    _tag(c, M, H-68, f'{COURSE}  |  UFLA  |  {YEAR}')
    c.setFont('Helvetica-Bold', 48); c.setFillColor(HexColor('#58A6FF'))
    c.drawString(M, H-148, 'Jogo dos Oito')
    c.setFillColor(HexColor('#21262D')); c.rect(M, H-162, 52, 4, fill=1, stroke=0)
    c.setFont('Helvetica', 17); c.setFillColor(HexColor('#8B949E'))
    c.drawString(M, H-193, 'Metodos de Busca: BFS (Amplitude) vs A* (Heuristica)')
    c.setFont('Helvetica-Bold', 13); c.setFillColor(HexColor('#E6EDF3'))
    c.drawString(M, H-248, STUDENT_1); c.drawString(M, H-270, STUDENT_2)
    c.setFont('Helvetica', 10); c.setFillColor(HexColor('#484F58'))
    c.drawString(M, H-308, 'Trabalho Pratico 04')

def _s_problem(c, W, H, M, n, total, _r):
    _base(c, W, H, M, n, total)
    _tag(c, M, H-55, 'O PROBLEMA', '#1F3A6A', '#58A6FF')
    _txt(c, M, H-103, 'Jogo dos Oito', 'Helvetica-Bold', 30)
    _board(c, (2,0,3,1,7,4,6,8,5), M,      H-178)
    _txt(c, M+160, H-233, '->', 'Helvetica-Bold', 14, '#3498DB')
    _board(c, GOAL,                 M+210,  H-178)
    c.setFont('Helvetica', 9); c.setFillColor(HexColor('#8B949E'))
    c.drawString(M, H-250, 'Estado inicial'); c.drawString(M+210, H-250, 'Objetivo')
    fy = H-155
    for fact in ['9! = 362.880 configuracoes totais',
                 '181.440 estados soluveis (inversoes pares)',
                 'Fator de ramificacao: b ~= 3',
                 'Profundidade maxima da solucao otima: 31 movimentos']:
        c.setFillColor(HexColor('#2980B9')); c.circle(M+440, fy+5, 3, fill=1, stroke=0)
        _txt(c, M+455, fy, fact, size=12, color='#8B949E'); fy -= 30

def _s_bfs(c, W, H, M, n, total, _r):
    _base(c, W, H, M, n, total)
    _tag(c, M, H-55, 'METODO CEGO', '#1F3A6A', '#58A6FF')
    c.setFont('Helvetica-Bold', 28); c.setFillColor(HexColor('#3498DB'))
    c.drawString(M, H-100, 'BFS')
    _txt(c, M+72, H-100, '- Busca em Amplitude', 'Helvetica-Bold', 28)
    y = H-155
    for ok, label, desc in [(True,'Completo','Sempre encontra solucao'),
                             (True,'Otimo','Minimo de movimentos'),
                             (False,'O(b^d)','Exponencial em tempo e espaco'),
                             (False,'Sem h(n)','Nao usa conhecimento do dominio')]:
        _tag(c, M, y-2, label, '#21262D', '#2ECC71' if ok else '#E74C3C')
        _txt(c, M+len(label)*6+32, y, desc, size=11, color='#8B949E'); y -= 36
    _code_box(c, int(W*.55), H-330, int(W*.4-M), 220,
              ['fronteira = fila([inicio])','visitados = {inicio}','',
               'enquanto fronteira nao vazia:','    estado = fronteira.popleft()',
               '    se estado == objetivo:','        retorne caminho',
               '    para cada vizinho:','        se nao visitado:',
               '            fronteira.append(vizinho)'])

def _s_astar(c, W, H, M, n, total, _r):
    _base(c, W, H, M, n, total)
    _tag(c, M, H-55, 'METODO INFORMADO', '#1A4D2E', '#2ECC71')
    c.setFont('Helvetica-Bold', 28); c.setFillColor(HexColor('#2ECC71'))
    c.drawString(M, H-100, 'A*')
    _txt(c, M+52, H-100, '- Busca Heuristica', 'Helvetica-Bold', 28)
    c.setFillColor(HexColor('#161B22')); c.roundRect(M, H-150, 330, 36, 6, fill=1, stroke=0)
    c.setStrokeColor(HexColor('#2ECC71')); c.setLineWidth(1.5)
    c.roundRect(M, H-150, 330, 36, 6, fill=0, stroke=1); c.setLineWidth(1)
    c.setFont('Courier', 14); c.setFillColor(HexColor('#79C0FF'))
    c.drawString(M+12, H-131, 'f(n) = g(n) + h(n)')
    y = H-198
    for ok, label, desc in [(True,'g(n)','Custo real: inicio ate n'),
                             (True,'h(n)','Estimativa heuristica: n ate objetivo'),
                             (True,'Otimo','Se h(n) for admissivel'),
                             (True,'Eficiente','Expande muito menos nos que BFS')]:
        _tag(c, M, y-2, label, '#21262D', '#58A6FF' if label in ('g(n)','h(n)') else '#2ECC71')
        _txt(c, M+len(label)*6+32, y, desc, size=11, color='#8B949E'); y -= 36
    _code_box(c, int(W*.55), H-330, int(W*.4-M), 220,
              ['heap = [(h(inicio), 0, inicio)]','g = {inicio: 0}','',
               'enquanto heap nao vazio:','    f, custo, estado = heappop(heap)',
               '    se estado == objetivo:','        retorne caminho',
               '    para cada vizinho:','        novo_g = custo + 1',
               '        heappush(novo_g + h(vizinho))'])

def _s_heuristics(c, W, H, M, n, total, _r):
    _base(c, W, H, M, n, total)
    _tag(c, M, H-55, 'HEURISTICAS', '#3D2B6A', '#F1C40F')
    _txt(c, M, H-100, 'Estimando o Custo Restante', 'Helvetica-Bold', 28)
    bw = int((W/2 - M - 20))
    for bx, color, title, formula, desc in [
        (M, '#9B59B6', 'Distancia de Manhattan',
         'h(n) = sum(|r_i-r_g| + |c_i-c_g|)',
         ['Dist. horizontal + vertical', 'ate a posicao objetivo.', 'Mais informativa.', 'Admissivel.']),
        (W/2+10, '#E67E22', 'Pecas Fora do Lugar',
         'h(n) = count(estado[i]!=goal[i])',
         ['Conta pecas erradas.', 'Mais simples.', 'Subestima mais.', 'Admissivel.']),
    ]:
        c.setFillColor(HexColor('#161B22'))
        c.roundRect(bx, H-340, bw, 215, 8, fill=1, stroke=0)
        c.setFont('Helvetica-Bold', 13); c.setFillColor(HexColor(color))
        c.drawString(bx+14, H-135, title)
        c.setFont('Courier', 10); c.setFillColor(HexColor('#79C0FF'))
        c.drawString(bx+14, H-168, formula)
        cy = H-210
        for line in desc:
            _txt(c, bx+14, cy, line, size=10, color='#8B949E'); cy -= 18
    _txt(c, M, H-370, 'Manhattan domina Pecas Fora:  h_man(n) >= h_mis(n)  para todo n',
         size=11, color='#8B949E')

def _s_results(c, W, H, M, n, total, results):
    _base(c, W, H, M, n, total)
    _tag(c, M, H-55, 'EXPERIMENTOS', '#1F3A6A', '#58A6FF')
    _txt(c, M, H-100, 'Resultados Comparativos', 'Helvetica-Bold', 28)
    cols   = [M, M+155, M+265, M+350, M+460, M+550, M+640]
    hdrs   = ['Estado', 'BFS Nos', 'BFS Tempo', 'A* Man Nos', 'A* Man Tempo', 'Reducao']
    row_h  = 30; y0 = H-142
    c.setFillColor(HexColor('#161B22')); c.rect(M, y0-row_h, W-2*M, row_h, fill=1, stroke=0)
    hdr_colors = ['#8B949E','#3498DB','#3498DB','#2ECC71','#2ECC71','#F1C40F']
    for i, (h, col) in enumerate(zip(hdrs, hdr_colors)):
        c.setFont('Helvetica-Bold', 9); c.setFillColor(HexColor(col))
        c.drawString(cols[i]+4, y0-row_h+10, h)
    y = y0-row_h
    for idx, (name, r) in enumerate(results.items()):
        pb, nb, tb = r['bfs']; pm, nm, tm = r['astar_man']
        y -= row_h
        c.setFillColor(HexColor('#0D1117' if idx%2==0 else '#0F141A'))
        c.rect(M, y, W-2*M, row_h, fill=1, stroke=0)
        vals   = [name, f'{nb:,}', f'{tb:.4f}s', f'{nm:,}', f'{tm:.4f}s', pct(nm,nb)]
        vcolors= ['#E6EDF3','#3498DB','#3498DB','#2ECC71','#2ECC71','#E74C3C']
        for i, (v, vc) in enumerate(zip(vals, vcolors)):
            fn = 'Helvetica-Bold' if i in (0,5) else 'Helvetica'
            c.setFont(fn, 9); c.setFillColor(HexColor(vc)); c.drawString(cols[i]+4, y+10, v)
    _txt(c, M, H-375, 'Ambos otimos (mesmo numero de movimentos). A* expande drasticamente menos nos.',
         size=10, color='#8B949E')

def _s_interface(c, W, H, M, n, total, _r):
    _base(c, W, H, M, n, total)
    _tag(c, M, H-55, 'INTERFACE', '#1A4D2E', '#2ECC71')
    _txt(c, M, H-100, 'Interface Interativa - Tkinter', 'Helvetica-Bold', 28)
    bw = int((W - 2*M - 40) / 3)
    for bx, color, title, items in [
        (M,         '#3498DB', 'Tabuleiro Interativo',
         ['Clique para mover pecas','Bordas douradas = mov. validos','Desfazer, vitoria detectada']),
        (M+bw+20,   '#2ECC71', 'Controles',
         ['Novo aleatorio (3 niveis)','Resolver BFS / A* / Ambos','Selecao de heuristica']),
        (M+2*(bw+20),'#F1C40F','Animacao da Solucao',
         ['BFS e A* lado a lado','Passo a passo ou Auto-play','Metricas em tempo real']),
    ]:
        c.setFillColor(HexColor('#161B22')); c.roundRect(bx, H-360, bw, 230, 8, fill=1, stroke=0)
        c.setFont('Helvetica-Bold', 12); c.setFillColor(HexColor(color))
        c.drawString(bx+12, H-145, title)
        cy = H-178
        for item in items:
            _txt(c, bx+12, cy, '> '+item, size=10, color='#8B949E'); cy -= 24
    c.setFillColor(HexColor('#161B22')); c.roundRect(M, H-420, W-2*M, 40, 6, fill=1, stroke=0)
    c.setFont('Courier', 13); c.setFillColor(HexColor('#79C0FF'))
    c.drawCentredString(W/2, H-397, 'python src/interface.py')

def _s_comparison(c, W, H, M, n, total, _r):
    _base(c, W, H, M, n, total)
    _tag(c, M, H-55, 'COMPARACAO FINAL', '#21262D', '#8B949E')
    _txt(c, M, H-100, 'BFS vs A* - Visao Geral', 'Helvetica-Bold', 28)
    mid = W/2-10; bw = mid-M-10
    c.setFillColor(HexColor('#0D1830')); c.roundRect(M, H-380, bw, 250, 8, fill=1, stroke=0)
    c.setFont('Helvetica-Bold', 14); c.setFillColor(HexColor('#3498DB'))
    c.drawString(M+14, H-135, 'BFS - Busca em Amplitude')
    y = H-172
    for ok, t in [(True,'Completo e otimo'),(True,'Sem parametros extras'),
                  (True,'Simples de implementar'),(False,'Exponencial em tempo/espaco'),
                  (False,'Inviavel em estados dificeis'),(False,'Busca sem direcao')]:
        _bullet(c, M+14, y, t, ok); y -= 28
    ax = mid+10
    c.setFillColor(HexColor('#0D1E15')); c.roundRect(ax, H-380, bw, 250, 8, fill=1, stroke=0)
    c.setFont('Helvetica-Bold', 14); c.setFillColor(HexColor('#2ECC71'))
    c.drawString(ax+14, H-135, 'A* - Busca Heuristica')
    y = H-172
    for ok, t in [(True,'Completo e otimo (h admissivel)'),(True,'Drasticamente mais eficiente'),
                  (True,'Escalavel para estados dificeis'),(True,'Manhattan > Pecas Fora'),
                  (False,'Requer heuristica adequada'),(False,'Implementacao mais complexa')]:
        _bullet(c, ax+14, y, t, ok); y -= 28

def _s_conclusion(c, W, H, M, n, total, _r):
    _base(c, W, H, M, n, total)
    _tag(c, M, H-55, 'CONCLUSAO', '#1A4D2E', '#2ECC71')
    _txt(c, M, H-100, 'Conclusoes', 'Helvetica-Bold', 28)
    y = H-150
    for label, color, desc in [
        ('Ambos otimos',       '#2ECC71', 'BFS e A* encontram solucoes com o mesmo numero de movimentos.'),
        ('A* muito eficiente', '#2ECC71', 'Expande drasticamente menos nos; ganho cresce com a dificuldade.'),
        ('Manhattan > Pecas',  '#2ECC71', 'Heuristica Manhattan domina e resulta em busca mais rapida.'),
        ('Admissibilidade',    '#2ECC71', 'Ambas garantem otimalidade por nunca superestimar h(n).'),
        ('Benchmark classico', '#58A6FF', 'Jogo dos Oito demonstra claramente a vantagem da busca informada.'),
    ]:
        c.setFillColor(HexColor(color)); c.circle(M+7, y+5, 5, fill=1, stroke=0)
        c.setFont('Helvetica-Bold', 12); c.setFillColor(HexColor(color))
        c.drawString(M+20, y, label+':')
        c.setFont('Helvetica', 12); c.setFillColor(HexColor('#8B949E'))
        c.drawString(M+20+len(label)*7+14, y, desc); y -= 38
    c.setFillColor(HexColor('#161B22')); c.roundRect(M, H-430, W-2*M, 55, 6, fill=1, stroke=0)
    c.setFont('Courier', 10); c.setFillColor(HexColor('#8B949E'))
    c.drawCentredString(W/2, H-398,
                        'src/interface.py  |  src/gerar_relatorio.py  |  docs/apresentacao.html')
    c.setFont('Helvetica', 9); c.setFillColor(HexColor('#484F58'))
    c.drawCentredString(W/2, H-416, f'{COURSE}   |   {INSTITUTION}   |   {YEAR}')


# ═══════════════════════════════════════════════════════════════
if __name__ == '__main__':
    print('Executando benchmarks...')
    results = run_benchmarks()
    print('Gerando relatorio.pdf...')
    make_report(results, os.path.join(OUTPUT_DIR, 'relatorio.pdf'))
    print('Gerando apresentacao.pdf...')
    make_presentation(results, os.path.join(OUTPUT_DIR, 'apresentacao.pdf'))
    print('Concluido! Arquivos em docs/')
