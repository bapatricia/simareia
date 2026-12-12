"""Testes dos cálculos, com os cenários do spec.md e os casos extras do plan.md."""
import sys
from decimal import Decimal as D
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import calculos as c  # noqa: E402


def r(x):
    return c.arredondar(x)


# US1 — dosagem
def test_dosagem_500g_confere_tabela1():
    d = c.dosagem(D("500"), D("50"))
    assert r(d["areia_nova"]) == D("250.00")
    assert r(d["areia_escura"]) == D("250.00")
    assert r(d["resina_total"]) == D("7.50")
    assert r(d["resina_parte_I"]) == D("4.88")   # artigo: 4,87 (tolerância 0,01 g)
    assert r(d["resina_parte_II"]) == D("2.63")
    assert r(d["catalisador"]) == D("0.11")
    publicados = {l["componente"]: D(l["valor_publicado_500g"])
                  for l in c.carregar_csv("receita_aglomerante.csv")}
    calculado = {"resina": d["resina_total"], "parte_I": d["resina_parte_I"],
                 "parte_II": d["resina_parte_II"], "catalisador": d["catalisador"]}
    for k, v in calculado.items():
        assert abs(r(v) - publicados[k]) <= D("0.01")


def test_dosagem_1000g_arredonda_para_cima():
    d = c.dosagem(D("1000"), D("50"))
    assert r(d["resina_parte_I"]) == D("9.75")
    assert r(d["resina_parte_II"]) == D("5.25")
    assert r(d["catalisador"]) == D("0.23")


def test_virgula_decimal_e_unidade():
    assert c.converter_massa("7,5", "kg") == D("7500")


@pytest.mark.parametrize("texto", ["", "abc", "0", "-10"])
def test_massa_invalida(texto):
    with pytest.raises(c.EntradaInvalida):
        c.converter_massa(texto, "g")


def test_fora_do_estudado():
    assert c.fora_do_estudado(D("70"))
    assert not c.fora_do_estudado(D("50"))
    assert not c.fora_do_estudado(D("0"))


@pytest.mark.parametrize("texto", ["-1", "101"])
def test_porcentagem_invalida(texto):
    with pytest.raises(c.EntradaInvalida):
        c.validar_numero(texto, "porcentagem")


# US2 — economia
def test_economia_exemplo():
    m, a = c.economia(D("10"), D("50"), D("200"), D("150"), D("50"))
    assert m["areia_poupada_t"] == D("5")
    assert a["residuo_evitado_t"] == D("60")
    assert m["economia_compra"] == D("1000")
    assert m["economia_descarte"] == D("750")
    assert m["custo_reaproveitamento"] == D("250")
    assert m["economia_liquida"] == D("1500")
    assert a["economia_liquida"] == D("18000")


def test_economia_negativa():
    m, _ = c.economia(D("10"), D("50"), D("100"), D("50"), D("300"))
    assert m["economia_liquida"] < 0


def test_economia_zero_porcento():
    m, a = c.economia(D("10"), D("0"), D("200"), D("150"), D("50"))
    assert all(v == 0 for v in list(m.values()) + list(a.values()))


def test_custo_zero_aceito_negativo_nao():
    assert c.validar_numero("0", "custo") == 0
    with pytest.raises(c.EntradaInvalida):
        c.validar_numero("-5", "custo")


# US3 — comparativo
def test_tracao_24h():
    pub = c.resultados_publicados()
    nova, _ = c.media_amplitude(pub[("tracao_cp1", "24h", "nova")]["valor"],
                                pub[("tracao_cp2", "24h", "nova")]["valor"])
    mist, amp = c.media_amplitude(pub[("tracao_cp1", "24h", "mistura")]["valor"],
                                  pub[("tracao_cp2", "24h", "mistura")]["valor"])
    assert nova == pub[("tracao_media_publicada", "24h", "nova")]["valor"]
    assert mist == pub[("tracao_media_publicada", "24h", "mistura")]["valor"]
    delta, rel = c.comparar(nova, mist)
    assert delta == D("-138.0")
    assert c.arredondar(rel, 1) == D("-20.2")
    assert amp == D("89")


@pytest.mark.parametrize("tempo", ["1h", "2h", "24h"])
def test_medias_tracao_batem_com_publicadas(tempo):
    pub = c.resultados_publicados()
    for am in ("nova", "mistura"):
        media, _ = c.media_amplitude(pub[("tracao_cp1", tempo, am)]["valor"],
                                     pub[("tracao_cp2", tempo, am)]["valor"])
        assert media == pub[("tracao_media_publicada", tempo, am)]["valor"]


def test_variacoes_relativas_spec():
    assert c.arredondar(c.comparar(D("100.0"), D("155.0"))[1], 1) == D("55.0")
    assert c.arredondar(c.comparar(D("193.5"), D("224.5"))[1], 1) == D("16.0")
    assert c.arredondar(c.comparar(D("51.83"), D("48.88"))[1], 1) == D("-5.7")
    assert c.arredondar(c.comparar(D("2.25"), D("2.15"))[1], 1) == D("-4.4")
    assert c.arredondar(c.comparar(D("23"), D("22"))[1], 1) == D("-4.3")


def test_referencia_zero_sem_divisao():
    delta, rel = c.comparar(D("0.00"), D("2.45"))
    assert delta == D("2.45") and rel is None


def test_soma_granulometria():
    pub = c.resultados_publicados()
    for am, esperado in (("nova", D("99.99")), ("mistura", D("100.01"))):
        vals = [v["valor"] for k, v in pub.items()
                if k[0] == "granulometria" and k[2] == am]
        assert len(vals) == 12
        assert c.soma_coluna(vals) == esperado


# FR-014 — ensaios do usuário
def test_comparar_ensaio_tracao():
    r_ = c.comparar_ensaio(D("600"), D("682.5"), D("544.5"))
    assert r_["nova"][0] == D("-82.5")
    assert c.arredondar(r_["nova"][1], 1) == D("-12.1")
    assert r_["mistura"][0] == D("55.5")
    assert c.arredondar(r_["mistura"][1], 1) == D("10.2")


def test_ler_opcional():
    assert c.ler_opcional("", "forca") is None
    assert c.ler_opcional("2,3", "pct_ensaio") == D("2.3")
    for texto, tipo in (("abc", "forca"), ("0", "forca"), ("120", "pct_ensaio"), ("-1", "afs")):
        with pytest.raises(c.EntradaInvalida):
            c.ler_opcional(texto, tipo)
