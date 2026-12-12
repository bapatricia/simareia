# SimAreia — Simulador de Reaproveitamento de Areia Escura

App local que, a partir do artigo de Baldini et al. (UniSATC, 2026) sobre o uso de areia escura em fundição:
1. calcula a dosagem de resina e catalisador de um lote (Tabela 1);
2. estima a economia e o resíduo evitado com custos informados pelo usuário;
3. compara areia nova × mistura 50/50 com os dados publicados (Tabelas 2 a 5) e permite comparar os resultados dos ensaios do usuário com esses dados.

Grupo: Patrícia Bento Antonio, Bruno Baldini e Maurício Manenti · Tópicos Especiais em IA Aplicada e Engenharia Metalúrgica · Mestrado em Engenharia Metalúrgica, turma 06.

## Requisitos

- Python 3.10 ou superior ([python.org](https://www.python.org/downloads/)). No Windows, marque "Add Python to PATH" na instalação.
- Bibliotecas: `streamlit`, `pandas` e `pytest` (em `requirements.txt`).
- Internet só para instalar as bibliotecas. Não há chaves de API, senhas nem banco de dados.

## Como executar

No terminal, dentro da pasta `03_aplicativo`:

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

O navegador abre sozinho em http://localhost:8501. Se não abrir, copie esse endereço no navegador. Para fechar o app, use Ctrl+C no terminal.

Para rodar os testes dos cálculos: `pytest` (resultado esperado: 23 passed).

## Exemplo de uso

1. Na aba **1. Dosagem do lote**, digite 500 g e 50 %. O app mostra 7,50 g de resina, 4,88 g de parte I, 2,63 g de parte II e 0,11 g de catalisador, ao lado dos valores publicados na Tabela 1.
2. Na aba **2. Economia e resíduo**, use 10 t/mês, 50 % e custos de R$ 200, 150 e 50/t. A economia líquida é de R$ 1.500,00/mês.
3. Na aba **3. Comparativo técnico**, escolha "Resistência à tração" e 24 h. A mistura teve 544,5 N contra 682,5 N da areia nova (−20,2 %).

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `app.py` | Interface (Streamlit, 3 abas) |
| `src/calculos.py` | Fórmulas e validação de entradas |
| `data/receita_aglomerante.csv` | Tabela 1 do artigo, com página |
| `data/resultados_publicados.csv` | Tabelas 2 a 5 do artigo, com página |
| `tests/test_calculos.py` | Testes automáticos dos cálculos |
| `verificacoes.md` / `verificacoes.xlsx` | Registro das 3 verificações e planilha de conferência |

## Limites

Os dados técnicos valem só para areia nova e mistura 50/50. A tração está em N, porque a área do corpo de prova não foi informada. O artigo não traz custos. O app não permite concluir que um molde ou uma peça terá qualidade adequada. Detalhes em `../02_especificacoes/specs/001-simulador-areia-escura/spec.md`.

## Situação das funções

Todas as três funções estão concluídas. Ficaram fora desta versão, por decisão registrada: exportação de relatório e fator de emissão de CO₂.
