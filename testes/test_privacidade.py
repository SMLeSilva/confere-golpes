import pytest

from privacidade import ocultar_dados


@pytest.mark.parametrize(
    "texto, segredo",
    [
        ("meu CPF é 123.456.789-09", "123.456.789-09"),
        ("meu CPF é 12345678909", "12345678909"),
        ("cartão 4111 1111 1111 1111", "1111"),
        ("me liga em (19) 99999-1234", "99999"),
        ("me liga em +55 19 99999-1234", "99999"),
        ("minha senha é 483920", "483920"),
        ("o código: 551203", "551203"),
        ("escreve para ana.silva@exemplo.com.br", "ana.silva"),
        ("boleto 34191.79001 01043.510047 91020.150008 5 91070026000", "91020"),
    ],
)
def test_oculta_dado_pessoal(texto, segredo):
    assert segredo not in ocultar_dados(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "Pediram um Pix de R$ 2.500,00 em 24/12/2026",
        "Pediram minha senha de 6 dígitos",
        "Ligaram do 0800 123 4567",
    ],
)
def test_mantem_o_que_ajuda_na_analise(texto):
    assert ocultar_dados(texto) == texto
