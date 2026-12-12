"""Cálculos do SimAreia, separados da interface para poderem ser testados.

Todas as contas usam decimal.Decimal criado a partir de texto (nunca de float),
para que o arredondamento "meio para cima" funcione como na conta à mão
(ex.: 0,225 -> 0,23). Fórmulas e origem: specs/001-simulador-areia-escura/spec.md.
"""
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

PASTA_DADOS = Path(__file__).resolve().parent.parent / "data"

# Receita do artigo (Tabela 1, p. 8). Fixa por decisão FR-003.
TEOR_RESINA = Decimal("0.015")       # 1,5 % da massa de areia
FRACAO_PARTE_I = Decimal("0.65")     # 65 % da resina
FRACAO_PARTE_II = Decimal("0.35")    # 35 % da resina
TEOR_CATALISADOR = Decimal("0.015")  # 1,5 % da massa de resina

FATOR_MASSA = {"g": Decimal("1"), "kg": Decimal("1000"), "t": Decimal("1000000")}

# Limites de validação (FR-009)
LIMITES = {
    "massa_g": (Decimal("0"), Decimal("1000000000"), False,
                "Informe uma massa maior que zero (máximo 1 000 t)."),
    "porcentagem": (Decimal("0"), Decimal("100"), True,
                    "Informe uma porcentagem entre 0 e 100."),
    "consumo": (Decimal("0"), Decimal("100000"), False,
                "Informe o consumo mensal em t, maior que zero (máximo 100 000)."),
    "custo": (Decimal("0"), Decimal("100000"), True,
              "Informe um valor em R$/t, zero ou maior (máximo 100 000)."),
    "afs": (Decimal("0"), Decimal("200"), False,
            "Informe o módulo de finura em AFS, maior que zero (máximo 200)."),
    "pct_ensaio": (Decimal("0"), Decimal("100"), True,
                   "Informe um valor entre 0 e 100 %."),
    "forca": (Decimal("0"), Decimal("100000"), False,
              "Informe a força em N, maior que zero (máximo 100 000)."),
}
MSG_NAO_NUMERO = "Use apenas números (ex.: 7,5)."


class EntradaInvalida(ValueError):
    """Erro com mensagem pronta para mostrar ao usuário."""


def para_decimal(texto):
    """Converte texto digitado (aceita vírgula ou ponto decimal) em Decimal."""
    if texto is None:
        raise EntradaInvalida(MSG_NAO_NUMERO)
    t = str(texto).strip().replace(" ", "")
    if not t:
        raise EntradaInvalida(MSG_NAO_NUMERO)
    if "," in t:
        t = t.replace(".", "").replace(",", ".")  # "1.234,5" -> "1234.5"
    try:
        valor = Decimal(t)
    except InvalidOperation:
        raise EntradaInvalida(MSG_NAO_NUMERO)
    if not valor.is_finite():
        raise EntradaInvalida(MSG_NAO_NUMERO)
    return valor


def validar_numero(texto, tipo):
    """Valida um campo conforme a tabela FR-009. Retorna Decimal ou levanta EntradaInvalida."""
    minimo, maximo, permite_zero, mensagem = LIMITES[tipo]
    valor = para_decimal(texto)
    if valor < minimo or valor > maximo or (valor == 0 and not permite_zero):
        raise EntradaInvalida(mensagem)
    return valor


def converter_massa(texto, unidade):
    """Converte a massa digitada para gramas e valida (> 0, até 1 000 t)."""
    if unidade not in FATOR_MASSA:
        raise EntradaInvalida("Unidade de massa deve ser g, kg ou t.")
    valor = para_decimal(texto) * FATOR_MASSA[unidade]
    return validar_numero(str(valor), "massa_g")


def arredondar(valor, casas=2):
    """Arredonda só para exibição, meio para cima."""
    if valor is None:
        return None
    return valor.quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)


def fora_do_estudado(porcentagem):
    """True quando a % de areia escura não é 0 % nem 50 % (condições do artigo)."""
    return porcentagem not in (Decimal("0"), Decimal("50"))


def dosagem(massa_g, porcentagem):
    """FR-002: massas (g) de um lote com M = massa_g e p = % de areia escura."""
    f = porcentagem / Decimal("100")
    m_resina = TEOR_RESINA * massa_g
    return {
        "areia_nova": (1 - f) * massa_g,
        "areia_escura": f * massa_g,
        "resina_total": m_resina,
        "resina_parte_I": FRACAO_PARTE_I * m_resina,
        "resina_parte_II": FRACAO_PARTE_II * m_resina,
        "catalisador": TEOR_CATALISADOR * m_resina,
    }


def economia(consumo_t_mes, porcentagem, preco, descarte, reaproveitamento):
    """FR-004: valores mensais e anuais (t e R$)."""
    f = porcentagem / Decimal("100")
    areia = f * consumo_t_mes
    mensal = {
        "areia_poupada_t": areia,
        "residuo_evitado_t": areia,
        "economia_compra": areia * preco,
        "economia_descarte": areia * descarte,
        "custo_reaproveitamento": areia * reaproveitamento,
        "economia_liquida": areia * (preco + descarte - reaproveitamento),
    }
    anual = {k: v * 12 for k, v in mensal.items()}
    return mensal, anual


def comparar(nova, mistura):
    """FR-006: diferença (mistura - nova) e variação relativa em % (None se nova = 0)."""
    delta = mistura - nova
    relativa = None if nova == 0 else delta / nova * 100
    return delta, relativa


def ler_opcional(texto, tipo):
    """Campo opcional: vazio -> None (não comparado); senão valida como validar_numero."""
    if texto is None or not str(texto).strip():
        return None
    return validar_numero(texto, tipo)


def comparar_ensaio(valor_usuario, nova, mistura):
    """FR-014: compara o resultado do usuário com a areia nova e com a mistura do artigo.

    Retorna {"nova": (Δ, Δrel), "mistura": (Δ, Δrel)}, com Δ = usuário − artigo.
    """
    return {"nova": comparar(nova, valor_usuario),
            "mistura": comparar(mistura, valor_usuario)}


def media_amplitude(cp1, cp2):
    """FR-007: média e amplitude de dois corpos de prova."""
    return (cp1 + cp2) / 2, abs(cp1 - cp2)


def soma_coluna(valores):
    """US3.5: soma dos % retidos."""
    return sum(valores, Decimal("0"))


def carregar_csv(nome):
    """Lê um CSV de data/ e converte a coluna 'valor' em Decimal (a partir do texto)."""
    with open(PASTA_DADOS / nome, encoding="utf-8") as arq:
        linhas = list(csv.DictReader(arq))
    for linha in linhas:
        linha["valor"] = Decimal(linha["valor"])
    return linhas


def resultados_publicados():
    """Dicionário {(propriedade, condicao, amostra): linha} da Tabela 2 a 5."""
    return {(l["propriedade"], l["condicao"], l["amostra"]): l
            for l in carregar_csv("resultados_publicados.csv")}
