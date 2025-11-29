import unittest
from main import parser, lexer

class TestAnalizador(unittest.TestCase):
    def test_expresion_valida(self):
        resultado = parser.parse("5 + 3 * 2")
        esperado = ('binop', '+', ('num', 5), ('binop', '*', ('num', 3), ('num', 2)))
        self.assertEqual(resultado, esperado)

    def test_expresion_invalida(self):
        resultado = parser.parse("5 + * 3")
        self.assertIsNone(resultado)

    def test_tokens(self):
        lexer.input("x + 3")
        tokens = [(tok.type, tok.value) for tok in lexer]
        esperado = [('IDENTIFIER', 'x'), ('PLUS', '+'), ('NUMBER', 3)]
        self.assertEqual(tokens, esperado)

if __name__ == "__main__":
    unittest.main()
