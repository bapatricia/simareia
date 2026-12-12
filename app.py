"""SimAreia — Simulador de Reaproveitamento de Areia Escura.

Interface Streamlit. Os cálculos ficam em src/calculos.py; os dados do artigo em data/.
Executar:  streamlit run app.py
"""
from decimal import Decimal

import altair as alt
import pandas as pd
import streamlit as st

from src import calculos as c

REFERENCIA = ("Baldini, B. J.; Fernandes, C. P. M.; Fernandes, L. B.; Morais, M. M.; "
              "Antonio, P. B.; Acordi, V. P. *Viabilidade técnica do uso de areia escura "
              "em fundição: avaliação comparativa da granulometria, compactabilidade e "
              "tração frente à areia nova.* UniSATC, 2026.")
AVISO_FORA = ("⚠️ **Proporção fora das condições estudadas no artigo (0 % e 50 %).** "
              "Os dados técnicos não se aplicam.")


def br(valor, casas=2):
    """Formata Decimal no padrão brasileiro (1.234,56)."""
    if valor is None:
        return "—"
    v = c.arredondar(valor, casas)
    texto = f"{v:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def sinal(valor, casas=2):
    texto = br(valor, casas)
    return ("+" + texto) if valor is not None and valor > 0 else texto


def legenda(itens):
    """Legenda curta das siglas e símbolos usados na aba."""
    st.markdown("**📖 Legenda**  \n" + "  \n".join(f"**{s}** = {d}" for s, d in itens))


def campo(rotulo, chave, padrao, ajuda=None):
    return st.text_input(rotulo, value=padrao, key=chave, help=ajuda)


def ler(texto, tipo, nome, erros):
    try:
        return c.validar_numero(texto, tipo)
    except c.EntradaInvalida as e:
        erros.append(f"**{nome}:** {e}")
        return None


st.set_page_config(page_title="SimAreia", page_icon="🏭", layout="wide")
st.title("SimAreia — Simulador de Reaproveitamento de Areia Escura")
st.write("Calcula a dosagem de aglomerantes de um lote, estima a economia e o resíduo "
         "evitado ao trocar parte da areia nova por areia escura (areia de fundição já "
         "usada) e mostra as diferenças técnicas medidas no artigo entre areia nova e "
         "mistura 50/50.")
st.caption("Fonte dos dados: " + REFERENCIA + " · 🔵 **Publicado** = valor do artigo · "
           "🟢 **Calculado** = valor calculado pelo app · 🟠 **Usuário** = valor digitado.")

aba1, aba2, aba3 = st.tabs(["1. Dosagem do lote", "2. Economia e resíduo",
                            "3. Comparativo técnico"])

# ---------------------------------------------------------------- Aba 1
with aba1:
    st.subheader("Dosagem de aglomerantes do lote")
    st.write("Receita do artigo (Tabela 1, p. 8): resina = 1,5 % da massa de areia "
             "(65 % parte I + 35 % parte II); catalisador = 1,5 % da massa de resina.")
    col1, col2, col3 = st.columns([2, 1, 2])
    with col1:
        massa_txt = campo("🟠 Massa total de areia do lote", "massa", "500",
                          "Maior que zero. Aceita vírgula decimal.")
    with col2:
        unidade = st.selectbox("Unidade", ["g", "kg", "t"], key="unid")
    with col3:
        pct1_txt = campo("🟠 Areia escura na mistura (%)", "pct1", "50",
                         "De 0 a 100. O artigo estudou 0 % e 50 %.")
    erros = []
    try:
        massa_g = c.converter_massa(massa_txt, unidade)
    except c.EntradaInvalida as e:
        erros.append(f"**Massa:** {e}")
        massa_g = None
    pct1 = ler(pct1_txt, "porcentagem", "Areia escura", erros)
    if erros:
        for e in erros:
            st.error(e)
    else:
        d = c.dosagem(massa_g, pct1)
        publicados = {l["componente"]: l["valor_publicado_500g"]
                      for l in c.carregar_csv("receita_aglomerante.csv")}
        mostra_pub = massa_g == Decimal("500") and pct1 == Decimal("50")
        linhas = [
            ("Areia nova", "(1 − f) × M", d["areia_nova"], None),
            ("Areia escura", "f × M", d["areia_escura"], None),
            ("Resina total", "0,015 × M", d["resina_total"], publicados["resina"]),
            ("Resina parte I (A)", "0,65 × resina", d["resina_parte_I"], publicados["parte_I"]),
            ("Resina parte II (B)", "0,35 × resina", d["resina_parte_II"], publicados["parte_II"]),
            ("Catalisador", "0,015 × resina", d["catalisador"], publicados["catalisador"]),
        ]
        tabela = pd.DataFrame({
            "Componente": [l[0] for l in linhas],
            "Fórmula": [l[1] for l in linhas],
            "🟢 Calculado (g)": [br(l[2]) for l in linhas],
            "🔵 Publicado, Tabela 1 p. 8 (g)": [
                (l[3].replace(".", ",") if (mostra_pub and l[3]) else "—") for l in linhas],
        })
        st.table(tabela)
        st.caption(f"M = {br(massa_g)} g · f = {br(pct1)} % ÷ 100 = "
                   f"{br(pct1 / 100, 2)}. Contas exatas; exibição arredondada a 2 casas "
                   "(meio para cima).")
        legenda([("M", "massa total de areia do lote, em gramas (g)"),
                  ("f", "fração de areia escura = porcentagem digitada ÷ 100 (ex.: 50 % → 0,50)"),
                  ("resina", "massa de resina total (parte I + parte II)"),
                  ("parte I (A) / parte II (B)", "as duas partes da resina: fenólica e poli-isocianato"),
                  ("g, kg, t", "grama, quilograma, tonelada")])
        if mostra_pub:
            st.info("O artigo registra 4,87 g de parte I para 65 % de 7,50 g = 4,875 g. "
                    "A diferença de 0,01 g é de arredondamento.")
        else:
            st.caption("A coluna 'Publicado' só é preenchida para o lote do artigo "
                       "(500 g e 50 %).")
        if c.fora_do_estudado(pct1):
            st.warning(AVISO_FORA)
        st.caption("Informação do artigo: na areia nova, a cura começou cerca de 10 min "
                   "após a adição do catalisador (p. 8); na mistura, esse tempo não foi "
                   "medido.")

# ---------------------------------------------------------------- Aba 2
with aba2:
    st.subheader("Economia e resíduo evitado")
    st.warning("Os valores econômicos são calculados com custos **informados pelo "
               "usuário**. O artigo não traz dados de custo.")
    a, b = st.columns(2)
    with a:
        q_txt = campo("🟠 Consumo mensal de areia de moldagem (t/mês)", "q", "10")
        pct2_txt = campo("🟠 Areia escura na mistura (%)", "pct2", "50")
        p_txt = campo("🟠 Preço da areia nova (R$/t)", "p", "200")
    with b:
        d_txt = campo("🟠 Custo de descarte em aterro (R$/t)", "d", "150")
        r_txt = campo("🟠 Custo para reaproveitar a areia escura (R$/t)", "r", "50",
                      "Peneiramento, regeneração, transporte interno etc. Zero é aceito.")
    erros = []
    q = ler(q_txt, "consumo", "Consumo mensal", erros)
    pct2 = ler(pct2_txt, "porcentagem", "Areia escura", erros)
    preco = ler(p_txt, "custo", "Preço da areia nova", erros)
    desc = ler(d_txt, "custo", "Custo de descarte", erros)
    reap = ler(r_txt, "custo", "Custo de reaproveitamento", erros)
    if erros:
        for e in erros:
            st.error(e)
    else:
        mensal, anual = c.economia(q, pct2, preco, desc, reap)
        nomes = [
            ("areia_poupada_t", "Areia nova poupada (t)", "f × Q"),
            ("residuo_evitado_t", "Resíduo evitado em aterro (t)", "f × Q"),
            ("economia_compra", "Economia na compra (R$)", "f × Q × P"),
            ("economia_descarte", "Economia no descarte (R$)", "f × Q × D"),
            ("custo_reaproveitamento", "Custo de reaproveitamento (R$)", "f × Q × R"),
            ("economia_liquida", "Economia líquida (R$)", "f × Q × (P + D − R)"),
        ]
        st.table(pd.DataFrame({
            "Indicador": [n[1] for n in nomes],
            "Fórmula": [n[2] for n in nomes],
            "🟢 Por mês": [br(mensal[n[0]]) for n in nomes],
            "🟢 Por ano (× 12)": [br(anual[n[0]]) for n in nomes],
        }))
        legenda([("Q", "consumo mensal de areia de moldagem (t/mês)"),
                  ("f", "fração de areia escura = porcentagem digitada ÷ 100"),
                  ("P", "preço da areia nova (R$/t)"),
                  ("D", "custo de descarte em aterro (R$/t)"),
                  ("R", "custo para reaproveitar a areia escura (R$/t)"),
                  ("t", "tonelada")])
        if mensal["economia_liquida"] < 0:
            st.error("Cenário sem economia com estes custos.")
        if pct2 > 50:
            st.error("⚠️ O artigo considera viável a substituição de **até 50 %** "
                     "(p. 16). Acima disso não há dado técnico que sustente esta economia.")
        elif c.fora_do_estudado(pct2):
            st.warning(AVISO_FORA)
        st.caption("Hipótese: a areia escura vem do próprio processo e, sem perdas, cada "
                   "tonelada reaproveitada é uma tonelada a menos comprada e uma a menos "
                   "enviada a aterro. Resina e catalisador não entram na conta porque a "
                   "dosagem é a mesma nos dois casos (Tabela 1).")

# ---------------------------------------------------------------- Aba 3
with aba3:
    st.subheader("Comparativo técnico: areia nova × mistura 50/50")
    st.caption("Somente dados publicados (0 % e 50 % de areia escura). O app não "
               "interpola outras proporções. Variação relativa = (mistura − nova) ÷ "
               "nova × 100, com a areia nova como referência.")
    pub = c.resultados_publicados()
    prop = st.selectbox("Propriedade", ["Resistência à tração",
                                        "Módulo de finura e teor de finos",
                                        "Compactabilidade", "Granulometria"])

    def linha(nome, nova, mist, unidade, delta_unid, fonte, casas):
        delta, rel = c.comparar(nova, mist)
        return {"Propriedade": nome, "🔵 Areia nova": f"{br(nova, casas)} {unidade}",
                "🔵 Mistura 50/50": f"{br(mist, casas)} {unidade}",
                "🟢 Δ (mistura − nova)": f"{sinal(delta, casas)} {delta_unid}",
                "🟢 Variação relativa": (f"{sinal(rel, 1)} %" if rel is not None
                                        else "sem variação relativa (referência = 0)"),
                "Fonte": fonte}

    if prop == "Resistência à tração":
        st.info("Valores em **N (força)**. Não é possível converter para N/cm² porque o "
                "artigo não informa a área da seção do corpo de prova (p. 15).")
        tempo = st.radio("Tempo de cura", ["1h", "2h", "24h"], horizontal=True)
        val = {}
        for am in ("nova", "mistura"):
            cp1 = pub[("tracao_cp1", tempo, am)]["valor"]
            cp2 = pub[("tracao_cp2", tempo, am)]["valor"]
            media, amp = c.media_amplitude(cp1, cp2)
            val[am] = (cp1, cp2, media, amp,
                       pub[("tracao_media_publicada", tempo, am)]["valor"])
        st.table(pd.DataFrame([linha(f"Tração média em {tempo}", val["nova"][2],
                                     val["mistura"][2], "N", "N", "Tabela 5, p. 14", 1)]))
        st.table(pd.DataFrame({
            "Amostra": ["Areia nova", "Mistura 50/50"],
            "🔵 CP1 (N)": [br(val[a][0], 0) for a in ("nova", "mistura")],
            "🔵 CP2 (N)": [br(val[a][1], 0) for a in ("nova", "mistura")],
            "🟢 Média calculada (N)": [br(val[a][2], 1) for a in ("nova", "mistura")],
            "🔵 Média publicada (N)": [br(val[a][4], 1) for a in ("nova", "mistura")],
            "🟢 Amplitude CP máx − mín (N)": [br(val[a][3], 0) for a in ("nova", "mistura")],
        }))
        st.warning("Apenas 2 corpos de prova por tempo de cura; o artigo recomenda "
                   "repetir os ensaios com mais corpos de prova (p. 14 e 16).")
        if tempo == "24h":
            st.warning("Observação do artigo: após 24 h a mistura teve resistência menor "
                       "que a areia nova; considerar o tempo de desmoldagem e a qualidade "
                       "do fundido (p. 14 e 16).")
        else:
            st.caption("Observação do artigo: em 1 h e 2 h a mistura teve resistência "
                       "maior, mas o quadro se inverte em 24 h (p. 14).")
        tempos = ["1h", "2h", "24h"]
        grafico = pd.DataFrame(
            [{"Tempo de cura": t.replace("h", " h"), "Amostra": nome,
              "Tração média (N)": float(pub[("tracao_media_publicada", t, am)]["valor"])}
             for t in tempos for am, nome in (("nova", "Areia nova"),
                                              ("mistura", "Mistura 50/50"))])
        st.altair_chart(
            alt.Chart(grafico).mark_bar().encode(
                x=alt.X("Tempo de cura:N", sort=["1 h", "2 h", "24 h"]),
                xOffset="Amostra:N",
                y=alt.Y("Tração média (N):Q"),
                color=alt.Color("Amostra:N", legend=alt.Legend(orient="bottom")),
                tooltip=["Tempo de cura", "Amostra", "Tração média (N)"]),
            width="stretch")
        st.caption("Gráfico: médias publicadas na Tabela 5 (p. 14). Só os três tempos medidos; sem valores entre eles.")

    elif prop == "Módulo de finura e teor de finos":
        mf = [pub[("modulo_finura", "-", a)]["valor"] for a in ("nova", "mistura")]
        tf = [pub[("teor_finos", "-", a)]["valor"] for a in ("nova", "mistura")]
        st.table(pd.DataFrame([
            linha("Módulo de finura", mf[0], mf[1], "AFS", "AFS", "Tabela 3, p. 13", 2),
            linha("Teor de finos", tf[0], tf[1], "%", "p.p.", "Tabela 3, p. 13", 2),
        ]))
        st.info("Referência citada no artigo: o teor de finos não deve ultrapassar "
                "**cerca de 2 %** (Seção 2.2, p. 5, SOUZA, 2015). O artigo descreve os "
                "teores medidos como “próximos ao limite” (p. 13) e como “dentro da faixa "
                "de referência” (p. 16). O app mostra os dois trechos e não emite "
                "conclusão própria.")
        st.caption("O módulo de finura aparece apenas como dado publicado: os fatores da "
                   "norma ABIFA CEMP 081 usados em MF = ΣP/ΣRP não estão no artigo.")

    elif prop == "Compactabilidade":
        cp = [pub[("compactabilidade", "-", a)]["valor"] for a in ("nova", "mistura")]
        st.table(pd.DataFrame([linha("Compactabilidade", cp[0], cp[1], "%", "p.p.",
                                     "Tabela 4, p. 13", 0)]))
        st.caption("C = (hi − hf)/hi × 100 (p. 6). Medida pela norma ABIFA CEMP 065, "
                   "escrita para areia verde.")

    else:  # Granulometria
        peneiras = ["4", "6", "12", "20", "30", "40", "50", "70", "100", "140", "200",
                    "fundo"]
        regs = []
        for pn in peneiras:
            n = pub[("granulometria", pn, "nova")]["valor"]
            m = pub[("granulometria", pn, "mistura")]["valor"]
            regs.append(linha(f"Peneira {pn}", n, m, "%", "p.p.", "Tabela 2, p. 11–12", 2))
        soma_n = c.soma_coluna([pub[("granulometria", p, "nova")]["valor"] for p in peneiras])
        soma_m = c.soma_coluna([pub[("granulometria", p, "mistura")]["valor"] for p in peneiras])
        tab = pd.DataFrame(regs)
        st.dataframe(tab, hide_index=True, width="stretch")
        st.write(f"🟢 Soma calculada: areia nova **{br(soma_n)} %**, mistura "
                 f"**{br(soma_m)} %**. O artigo publica 100,00 % para as duas "
                 "(arredondamento).")
        grafico = pd.DataFrame(
            [{"Peneira": p, "Amostra": nome,
              "% retido": float(pub[("granulometria", p, am)]["valor"])}
             for p in peneiras for am, nome in (("nova", "Areia nova"),
                                                ("mistura", "Mistura 50/50"))])
        st.altair_chart(
            alt.Chart(grafico).mark_bar().encode(
                x=alt.X("Peneira:N", sort=peneiras, title="Peneira ASTM"),
                xOffset="Amostra:N",
                y=alt.Y("% retido:Q", title="% retido"),
                color=alt.Color("Amostra:N", legend=alt.Legend(orient="bottom")),
                tooltip=["Peneira", "Amostra", "% retido"]),
            width="stretch")
        st.caption("Ordem das peneiras: da maior abertura (4) para a menor (200) e fundo.")

    st.divider()
    st.subheader("Comparar com os meus ensaios")
    st.write("Digite os resultados dos ensaios de vocês (deixe em branco o que não "
             "mediram). O app compara cada valor com a areia nova e com a mistura 50/50 "
             "do artigo. **Não há veredito:** o app só mostra as diferenças.")
    st.warning("A comparação só faz sentido se o ensaio seguiu as mesmas condições do "
               "artigo: resina fenólica-uretânica a 1,5 %, catalisador a 1,5 % da resina, "
               "mesmo tipo de corpo de prova e de equipamento (MCU-500, 30 N/s, p. 11). "
               "A tração deve estar em N, como no artigo.")
    with st.expander("📄 Tabelas originais do artigo (valores publicados)", expanded=True):
        def v_(prop_, cond, am, casas):
            return br(pub[(prop_, cond, am)]["valor"], casas)
        st.markdown("**Tabela 3: Módulo de finura (AFS) e teor de finos** (p. 13)")
        st.table(pd.DataFrame({
            "Parâmetro": ["Módulo de finura (AFS)", "Teor de finos (%)"],
            "Areia nova": [v_("modulo_finura", "-", "nova", 2), v_("teor_finos", "-", "nova", 2)],
            "Areia misturada": [v_("modulo_finura", "-", "mistura", 2),
                                v_("teor_finos", "-", "mistura", 2)]}))
        st.markdown("**Tabela 4: Índice de compactabilidade** (p. 13)")
        st.table(pd.DataFrame({
            "Amostra": ["Areia nova", "Areia misturada"],
            "Índice de compactabilidade (%)": [v_("compactabilidade", "-", "nova", 0),
                                               v_("compactabilidade", "-", "mistura", 0)]}))
        st.markdown("**Tabela 5: Resistência à tração (N) em função do tempo de cura** (p. 14)")
        tempos_ = [("1h", "1 hora"), ("2h", "2 horas"), ("24h", "24 horas")]
        st.table(pd.DataFrame({
            "Tempo de cura": [t[1] for t in tempos_],
            "Nova – CP1 (N)": [v_("tracao_cp1", t, "nova", 0) for t, _ in tempos_],
            "Nova – CP2 (N)": [v_("tracao_cp2", t, "nova", 0) for t, _ in tempos_],
            "Nova – Média (N)": [v_("tracao_media_publicada", t, "nova", 1) for t, _ in tempos_],
            "Mist. – CP1 (N)": [v_("tracao_cp1", t, "mistura", 0) for t, _ in tempos_],
            "Mist. – CP2 (N)": [v_("tracao_cp2", t, "mistura", 0) for t, _ in tempos_],
            "Mist. – Média (N)": [v_("tracao_media_publicada", t, "mistura", 1) for t, _ in tempos_]}))
        st.caption("Fonte: Baldini et al. (2026). Valores como publicados; areia "
                   "misturada = 50 % areia nova + 50 % areia escura. A Tabela 2 "
                   "(granulometria) aparece ao escolher \"Granulometria\" acima.")

    campos = [
        ("ens_mf", "Módulo de finura (AFS)", "afs", "modulo_finura", "-", "AFS", "AFS", 2, "Tabela 3, p. 13"),
        ("ens_tf", "Teor de finos (%)", "pct_ensaio", "teor_finos", "-", "%", "p.p.", 2, "Tabela 3, p. 13"),
        ("ens_cp", "Compactabilidade (%)", "pct_ensaio", "compactabilidade", "-", "%", "p.p.", 1, "Tabela 4, p. 13"),
        ("ens_t1", "Tração média em 1 h (N)", "forca", "tracao_media_publicada", "1h", "N", "N", 1, "Tabela 5, p. 14"),
        ("ens_t2", "Tração média em 2 h (N)", "forca", "tracao_media_publicada", "2h", "N", "N", 1, "Tabela 5, p. 14"),
        ("ens_t24", "Tração média em 24 h (N)", "forca", "tracao_media_publicada", "24h", "N", "N", 1, "Tabela 5, p. 14"),
    ]
    cols = st.columns(3)
    textos = {}
    for i, cpo in enumerate(campos):
        with cols[i % 3]:
            textos[cpo[0]] = st.text_input("🟠 " + cpo[1], key=cpo[0])
    erros, regs = [], []
    for chave, nome, tipo, prop_, cond, unid, dunid, casas, fonte in campos:
        try:
            v = c.ler_opcional(textos[chave], tipo)
        except c.EntradaInvalida as e:
            erros.append(f"**{nome}:** {e}")
            continue
        if v is None:
            continue
        nova = pub[(prop_, cond, "nova")]["valor"]
        mist = pub[(prop_, cond, "mistura")]["valor"]
        cmp_ = c.comparar_ensaio(v, nova, mist)
        regs.append({
            "Propriedade": nome.split(" (")[0],
            "🟠 Seu ensaio": f"{br(v, casas)} {unid}",
            "🔵 Areia nova (artigo)": f"{br(nova, casas)} {unid}",
            "🟢 Δ vs. nova": f"{sinal(cmp_['nova'][0], casas)} {dunid}",
            "🟢 Var. rel. vs. nova": f"{sinal(cmp_['nova'][1], 1)} %",
            "🔵 Mistura 50/50 (artigo)": f"{br(mist, casas)} {unid}",
            "🟢 Δ vs. mistura": f"{sinal(cmp_['mistura'][0], casas)} {dunid}",
            "🟢 Var. rel. vs. mistura": f"{sinal(cmp_['mistura'][1], 1)} %",
            "Fonte": fonte})
    for e in erros:
        st.error(e)
    if regs:
        st.dataframe(pd.DataFrame(regs), hide_index=True, width="stretch")
        st.caption("Δ = seu ensaio − valor do artigo. Variação relativa = Δ ÷ valor do "
                   "artigo × 100. Valores do usuário não são validados pelo artigo.")
    elif not erros:
        st.caption("Nenhum valor digitado ainda.")

    legenda([("Δ", "diferença = valor da mistura (ou do seu ensaio) − valor de referência"),
              ("p.p.", "pontos percentuais (diferença entre dois valores que já estão em %)"),
              ("Variação relativa (var. rel.)", "Δ ÷ valor de referência × 100"),
              ("AFS", "escala do módulo de finura (American Foundry Society); maior = areia mais fina"),
              ("MF", "módulo de finura"),
              ("CP", "corpo de prova (amostra moldada usada no ensaio de tração)"),
              ("N", "newton, unidade de força"),
              ("hi / hf", "altura da amostra antes / depois da compactação"),
              ("ASTM", "padrão americano de numeração das peneiras (número maior = abertura menor)")])
    st.divider()
    st.markdown("**Ensaios não realizados no artigo (p. 16):** permeabilidade, pH e "
                "perda ao fogo. **O app não permite concluir** que um molde ou peça terá "
                "qualidade adequada.")
