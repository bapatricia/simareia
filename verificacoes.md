# Registro das três verificações obrigatórias

- **App**: SimAreia, versão 1.0 (12/12/2026)
- **Planilha de conferência**: [verificacoes.xlsx](./verificacoes.xlsx) (abas Dosagem, Economia e Tração)
- **Como foi executado**: Claude rodou o app pelo testador do Streamlit (`streamlit.testing`), com as mesmas entradas que o grupo digita na tela. Também rodou os 23 testes de `tests/test_calculos.py` (`pytest`): todos passaram.
- **Capturas de tela** (app rodando no Chrome, 12/12/2026): pasta [capturas/](./capturas/) — `01` caso correto, `02` e `02b` entrada inválida, `03` e `03b` limite, `04` economia, `05` tração 24 h, `06` comparação com os ensaios do grupo, `07` tabelas originais do artigo.
- **Falta o grupo**: repetir cada caso no navegador, conferir o resultado observado, preencher a última coluna e, se quiser, anexar capturas de tela.

| # | Situação | Entrada | Ação executada | Resultado esperado | Resultado observado | Conclusão | Conferido pelo grupo |
|---|---|---|---|---|---|---|---|
| 1 | Caso correto (dados do artigo) | Aba 1: massa 500 g, areia escura 50 % | Digitar os valores e ler a tabela | Resina 7,50 g; parte I 4,88 g (artigo 4,87); parte II 2,63 g; catalisador 0,11 g. Tolerância ± 0,01 g (Tabela 1, p. 8). Planilha: 7,5 / 4,875 / 2,625 / 0,1125 | Calculado 7,50 / 4,88 / 2,63 / 0,11; publicado 7,50 / 4,87 / 2,63 / 0,11; nota de arredondamento exibida | Passou (diferença máxima de 0,01 g, dentro da tolerância) | ☐ |
| 1b | Caso correto (complementar) | Aba 3: tração, 24 h | Escolher a propriedade e o tempo | Nova 682,5 N; mistura 544,5 N; Δ −138,0 N; −20,2 % (Tabela 5, p. 14; planilha, aba Tração) | 682,5 N; 544,5 N; −138,0 N; −20,2 %; médias calculadas iguais às publicadas | Passou | ☐ |
| 2 | Entrada inválida | Aba 1: massa "abc"; depois "−10" | Digitar no campo massa | Mensagem clara; nenhum resultado de dosagem | "Massa: Use apenas números (ex.: 7,5)." e "Massa: Informe uma massa maior que zero (máximo 1 000 t)."; tabela de dosagem não aparece | Passou | ☐ |
| 3 | Limite ou falta de dados | Aba 3: granulometria (peneira 12, areia nova = 0,00 %) | Escolher "Granulometria" | Δ = +2,45 p.p.; "sem variação relativa (referência = 0)"; somas de 99,99 % e 100,01 % com nota | Peneira 12: +2,45 p.p., "sem variação relativa (referência = 0)"; "Soma calculada: areia nova 99,99 %, mistura 100,01 %. O artigo publica 100,00 %…" | Passou: o app não divide por zero e explica a diferença | ☐ |
| 3b | Limite (complementar) | Aba 1: areia escura 70 % | Digitar 70 | Cálculo feito, com aviso de fora das condições estudadas | Aviso "Proporção fora das condições estudadas no artigo (0 % e 50 %)…" exibido | Passou | ☐ |

| 4 | Extra: ensaios do usuário (FR-014) | Aba 3, "Comparar com os meus ensaios": teor de finos 2,3; tração 24 h 600; compactabilidade "abc" | Digitar os três campos | Finos: +0,05 p.p. vs. nova, +0,15 p.p. vs. mistura. Tração: −82,5 N (−12,1 %) vs. nova, +55,5 N (+10,2 %) vs. mistura. Erro em compactabilidade | Valores iguais aos esperados; "Compactabilidade (%): Use apenas números (ex.: 7,5)." (captura `06`) | Passou | ☐ |

Observação: o caso de economia (10 t/mês, 50 %, R$ 200/150/50 por t) deu R$ 1.500,00/mês e R$ 18.000,00/ano no app e na planilha. São números ilustrativos, não vêm do artigo.
