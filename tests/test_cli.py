"""Testes do programa com exemplos fictícios e saídas temporárias."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "app-audit-pro"
CLI = SKILL / "scripts" / "auditar.py"


class FluxoCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name).resolve()

    def executar(self, *args, erro=False):
        p = subprocess.run([sys.executable, "-B", str(CLI), *args], cwd=self.raiz,
                           capture_output=True, timeout=20)
        self.assertEqual(p.returncode == 0, not erro, p.stderr)
        return p.stdout.decode("utf-8")

    def iniciar(self, *args):
        return self.executar("iniciar", "--projeto", "Loja & cursos", "--versao", "v1",
                             "--ambiente", "local", "--escopo", "Teste de relatório",
                             "--saida", "plano.json", *args)

    def ler(self, nome):
        return (self.raiz / nome).read_text(encoding="utf-8")

    def salvar(self, nome, obj):
        (self.raiz / nome).write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8-sig")

    def test_documentacao_funciona_de_ponta_a_ponta(self):
        guia = (SKILL / "references" / "registros.md").read_text(encoding="utf-8")
        extras, lote, reteste = [json.loads(s) for s in re.findall(r'```json\n(.*?)\n```', guia, re.S)]
        for nome, obj in [("extras", extras), ("lote", lote), ("reteste", reteste)]:
            self.salvar(nome + ".json", obj)
        self.iniciar("--extras", "extras.json")
        self.executar("registrar", "plano.json", "lote.json", "--saida", "v1.json")
        self.executar("registrar", "v1.json", "reteste.json", "--saida", "v2.json")
        self.executar("comparar", "v1.json", "v2.json", "--saida", "dif.json", "--html", "dif.html")
        self.assertIn("04.02", self.ler("dif.html"))
        self.assertIn("Loja &amp; cursos", self.ler("dif.html"))
        self.assertEqual(json.loads(self.ler("dif.json"))["antes"]["versao"], "v1")
        self.assertEqual(json.loads(self.ler("dif.json"))["reavaliado_ok"], ["04.02"])
        for doc, qt in [("v1.json", 1), ("v2.json", 0)]:
            res = json.loads(self.executar("relatorio", doc, "--html", doc + ".html",
                                           "--resumo", doc + ".json"))
            self.assertEqual(res["total"], 321)
            self.assertEqual(len(res["bloqueios"]), qt)
            self.assertIsNone(res["nota"])
            self.assertEqual(res["decisao"], json.loads(self.ler(doc + ".json"))["decisao"])
            self.assertIn("Benefício por convite", self.ler(doc + ".html"))

    def test_html_trata_evidencia_como_texto(self):
        self.iniciar("--areas", "1")
        self.salvar("lote.json", [dict(id="01.01", status="passa", evidencia="Teste <item> & dados")])
        self.executar("registrar", "plano.json", "lote.json", "--saida", "v1.json")
        self.executar("relatorio", "v1.json", "--html", "saida.html")
        html = self.ler("saida.html")
        self.assertIn("Loja &amp; cursos", html)
        self.assertIn("Teste &lt;item&gt; &amp; dados", html)
        self.assertNotIn("<item>", html)
        self.assertNotIn("<script", html.lower())
        self.assertNotIn("https://", html)

    def test_saida_existente_preservada(self):
        self.iniciar("--modo", "rapida")
        antes = self.ler("plano.json")
        self.executar("relatorio", "plano.json", "--resumo", "plano.json", "--html", "novo.html", erro=True)
        self.assertFalse((self.raiz / "novo.html").exists())
        self.assertEqual(self.ler("plano.json"), antes)

    def test_lote_rejeitado_sem_saida_parcial(self):
        self.iniciar("--modo", "rapida")
        self.salvar("lote.json", [dict(id="01.01", status="passa", evidencia="Teste fictício"),
                                 dict(id="01.02", status="passa")])
        self.executar("registrar", "plano.json", "lote.json", "--saida", "erro.json", erro=True)
        self.assertFalse((self.raiz / "erro.json").exists())

    def test_inventario_e_catalogo(self):
        self.salvar("package.json", {"dependencies": {"react": "*"}})
        self.assertIn("React", json.loads(self.executar("inventario", "."))["tecnologias"])
        saida = self.executar("catalogo", "--areas", "4,5", "--modo", "rapida")
        self.assertEqual(len(re.findall(r"^\d\d\.\d\d ", saida, re.M)), 4)


if __name__ == "__main__":
    unittest.main()
