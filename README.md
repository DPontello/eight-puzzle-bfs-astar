# Jogo dos Oito — BFS vs A*

> GCC 128 — Inteligência Artificial | Universidade Federal de Lavras — UFLA | 2026

Trabalho Prático 04: implementação e comparação de dois métodos de busca aplicados ao **Jogo dos Oito** — um quebra-cabeça 3×3 com oito peças numeradas e um espaço vazio.

---

## Alunos

- Hugo Dias Pontello
- Gabriel Fagundes

---

## Algoritmos Implementados

| Algoritmo | Tipo | Heurística | Ótimo | Completo |
|-----------|------|------------|-------|---------|
| BFS (Busca em Amplitude) | Cego | Nenhuma | Sim | Sim |
| A* (Manhattan) | Informado | Distância de Manhattan | Sim | Sim |
| A* (Peças Fora) | Informado | Peças fora do lugar | Sim | Sim |

---

## Estrutura do Projeto

```
TIA/
├── src/
│   ├── jogo_dos_oito.py       # Algoritmos BFS e A*, heurísticas
│   ├── interface.py            # Interface interativa (Tkinter)
│   ├── gerar_relatorio.py      # Gera relatório HTML com benchmarks
│   └── gerar_pdfs.py           # Gera relatório e apresentação em PDF
├── docs/
│   ├── relatorio.pdf           # Relatório acadêmico
│   ├── apresentacao.pdf        # Apresentação em slides (PDF)
│   └── apresentacao.html       # Apresentação interativa (HTML)
├── notebooks/
│   └── jogo_dos_oito.ipynb     # Jupyter Notebook com análise detalhada
├── output/                     # Arquivos gerados localmente (gitignored)
└── README.md
```

---

## Como Executar

### Pré-requisitos

```bash
pip install matplotlib reportlab
```

### Interface interativa

```bash
python src/interface.py
```

Funcionalidades:
- Tabuleiro clicável para jogar manualmente
- Botões **Resolver com BFS**, **Resolver com A\*** e **Resolver Ambos**
- Animação passo a passo das soluções com controle de velocidade
- Seleção de heurística (Manhattan ou Peças Fora do Lugar)
- Níveis de dificuldade: Fácil, Médio e Difícil

### Gerar relatório HTML

```bash
python src/gerar_relatorio.py
# Saída: output/relatorio.html
```

### Gerar PDFs

```bash
python src/gerar_pdfs.py
# Saída: docs/relatorio.pdf, docs/apresentacao.pdf
```

### Apresentação HTML

Abra `docs/apresentacao.html` no navegador. Navegue com as **setas do teclado**.

---

## Estado Objetivo

```
1  2  3
8  _  4
7  6  5
```

---

## Personalizando os Casos de Teste

Os relatórios (HTML e PDF) são gerados a partir da função `run_benchmarks()`, definida em `src/gerar_relatorio.py` e `src/gerar_pdfs.py`. Por padrão ela usa três estados fixos. Para adicionar ou trocar casos de teste, edite o dicionário `states` dentro dessa função:

```python
def run_benchmarks():
    states = {}

    # Estado fixo (tuple com os valores 0–8, onde 0 é o espaço vazio):
    states['Enunciado'] = (2, 0, 3, 1, 7, 4, 6, 8, 5)

    # Estado aleatório reproduzível — seed garante o mesmo estado sempre:
    random.seed(7);  states['Medio (18)']        = random_state(18)
    random.seed(99); states['Dificil (30)']       = random_state(30)

    # --- Exemplos de customização ---

    # Adicionar um estado personalizado fixo:
    states['Meu Estado'] = (1, 2, 3, 4, 0, 5, 7, 8, 6)

    # Adicionar um estado aleatório com nova dificuldade:
    random.seed(42); states['Muito Dificil (50)'] = random_state(50)
```

> **Dica:** o primeiro argumento de `random_state(n)` é o número de movimentos aleatórios a partir do estado objetivo — quanto maior, mais difícil tende a ser o puzzle. Use `random.seed()` antes de cada chamada para garantir reprodutibilidade nos relatórios.

Após editar, rode novamente os geradores para atualizar os arquivos:

```bash
python src/gerar_relatorio.py   # atualiza output/relatorio.html
python src/gerar_pdfs.py        # atualiza docs/relatorio.pdf e docs/apresentacao.pdf
```

---

## Resultados

O A* com distância de Manhattan expande consistentemente muito menos nós que o BFS, mantendo a mesma qualidade de solução (número ótimo de movimentos). O ganho aumenta com a dificuldade do estado inicial.

---

*GCC 128 — Inteligência Artificial | UFLA | 2026*
