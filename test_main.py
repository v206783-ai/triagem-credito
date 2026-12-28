import unittest

from main import analisar


def caso(**mudancas):
    return {"nome": "Teste", "renda": 1000, "dividas": 0, "parcela": 0, "atrasos": 0, **mudancas}


class TestAnalisar(unittest.TestCase):
    def test_limite_de_30_por_cento_passa(self):
        self.assertEqual(analisar(caso(parcela=300)), [])

    def test_acima_de_30_por_cento(self):
        self.assertEqual(analisar(caso(parcela=304)), ["comprometimento de 30.4% da renda"])

    def test_renda_zero(self):
        self.assertEqual(analisar(caso(renda=0)), ["renda ausente ou inválida"])

    def test_atrasos(self):
        self.assertEqual(analisar(caso(atrasos=1)), [])
        self.assertEqual(analisar(caso(atrasos=2)), ["2 atrasos"])

    def test_valores_negativos(self):
        for campo in ("dividas", "parcela", "atrasos"):
            with self.subTest(campo=campo):
                self.assertIn("valor negativo nos dados", analisar(caso(**{campo: -1})))


if __name__ == "__main__":
    unittest.main()
