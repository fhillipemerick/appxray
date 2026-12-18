"""Testes offline do inventário em árvores temporárias e fictícias."""
import importlib.util
import json
import os
from pathlib import Path
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "app-audit-pro" / "scripts" / "inventario.py"
SPEC = importlib.util.spec_from_file_location("inventario", SCRIPT)
inv = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inv)


class InventarioTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.projeto = self.base / "nome-interno-ficticio"
        self.projeto.mkdir()

    def arquivo(self, nome, conteudo=""):
        caminho = self.projeto / nome
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(conteudo, encoding="utf-8")
        return caminho

    def test_web_privacidade_e_uso_offline(self):
        pacote = self.arquivo("package.json", json.dumps({
            "name": "interno-ficticio",
            "packageManager": "pnpm@8.7.654",
            "scripts": {"test": "interno-ficticio"},
            "dependencies": {"react": "*", "@supabase/supabase-js": "*", "interno-ficticio": "*"},
            "devDependencies": {"vitest": "*", "vite": "*", "typescript": "*"},
        }))
        for nome in ("src/interno-ficticio.tsx", "src/pagina.spec.ts", "pnpm-lock.yaml",
                     ".github/workflows/interno-ficticio.yml", "public/site.webmanifest",
                     "public/sw.js", ".env", ".env.local", "id_rsa", "api/credenciais.json"):
            self.arquivo(nome, "valor-privado-ficticio")
        with (patch("builtins.open", wraps=open) as abrir,
              patch("socket.socket", side_effect=AssertionError("Acesso à rede")),
              patch("subprocess.Popen", side_effect=AssertionError("Execução externa"))):
            resultado = inv.inventario(str(self.projeto))
        self.assertEqual([chamada.args[0] for chamada in abrir.call_args_list], [pacote])
        self.assertEqual(resultado, inv.inventario(self.projeto))
        self.assertEqual(resultado["manifestos"], ["package.json"])
        self.assertEqual(resultado["gerenciadores"], ["pnpm"])
        self.assertEqual(resultado["lockfiles"], ["pnpm-lock.yaml"])
        self.assertEqual(resultado["ci"], ["GitHub Actions"])
        self.assertEqual(resultado["testes"], ["Arquivos de teste em TypeScript"])
        self.assertEqual(len(resultado["pwa"]), 2)
        self.assertTrue({"React", "Supabase", "Vitest", "Vite"} <= set(resultado["tecnologias"]))
        self.assertFalse(resultado["parcial"])
        saida = json.dumps(resultado, ensure_ascii=False)
        for texto in (self.base.name, "interno-ficticio", "valor-privado-ficticio", "8.7.654", "id_rsa"):
            self.assertNotIn(texto, saida)
        self.assertTrue({"nota", "status", "aprovado", "controle"}.isdisjoint(resultado))

    def test_varios_ecossistemas(self):
        for nome in ("python/pyproject.toml", "python/uv.lock", "python/test_tela.py",
                     "java/pom.xml", "java/ExemploTest.java", "api/composer.json", "api/composer.lock",
                     "go/go.mod", "go/go.sum", "go/handler_test.go", "web/index.html",
                     "web/next.config.mjs", "supabase/config.toml", ".gitlab-ci.yml",
                     "android/app/src/main/AndroidManifest.xml", "android/build.gradle.kts",
                     "ios/Exemplo.xcodeproj/project.pbxproj", "ios/Flutter/AppFrameworkInfo.plist",
                     "outro/Exemplo.csproj"):
            self.arquivo(nome)
        dados = inv.inventario(self.projeto)
        self.assertTrue({"Python", "Java", "PHP", "Go", "HTML", "Supabase", "Next.js", ".NET"}
                        <= set(dados["tecnologias"]))
        self.assertTrue({"uv", "Maven", "Composer", "Go Modules", "Gradle"} <= set(dados["gerenciadores"]))
        self.assertEqual(dados["nativo"], ["Android", "Flutter", "iOS"])
        self.assertEqual(dados["ci"], ["GitLab CI"])
        self.assertEqual(len(dados["testes"]), 3)
        self.assertEqual(dados["lockfiles"], ["composer.lock", "uv.lock"])
        self.assertIn("*.csproj", dados["manifestos"])
        self.assertNotIn("Exemplo", json.dumps(dados))

    def test_ausencia_de_sinais_e_pastas_ignoradas(self):
        for pasta in ("node_modules", "dist", "build", ".git", ".venv", "vendor", ".next", "secrets"):
            self.arquivo(f"{pasta}/package.json", '{"dependencies":{"react":"*"}}')
        self.arquivo("package.json", '{"devDependencies":{"jest":"*"}}')
        dados = inv.inventario(self.projeto)
        self.assertEqual(dados["contagens"]["pastas_ignoradas"], 8)
        self.assertNotIn("React", dados["tecnologias"])
        self.assertIn("Jest", dados["tecnologias"])
        for campo in ("gerenciadores", "testes", "lockfiles", "nativo", "ci", "pwa"):
            self.assertEqual(dados[campo], [])

    def test_pacotes_invalidos_ou_grandes(self):
        self.arquivo("a/package.json", "{")
        self.arquivo("b/package.json", "[]")
        self.arquivo("c/package.json", " " * 501)
        self.arquivo("d/package.json", '{"packageManager":"privado@1","dependencies":[]}')
        with patch.object(inv, "MAX_BYTES", 500):
            dados = inv.inventario(self.projeto)
        self.assertTrue(dados["parcial"])
        self.assertEqual(dados["contagens"]["pacotes_nao_lidos"], 3)
        self.assertEqual(dados["contagens"]["pacotes_lidos"], 1)
        self.assertEqual(dados["gerenciadores"], [])
        self.assertNotIn("privado", json.dumps(dados))

    def test_limites_da_varredura(self):
        for nome in ("a/package.json", "b/package.json", "c/d/e/package.json"):
            self.arquivo(nome, "{}")
        for limite, campo in (("MAX_ENTRADAS", "entradas"), ("MAX_PASTAS", "pastas"),
                              ("MAX_PACOTES", "pacotes_lidos")):
            with self.subTest(limite=limite), patch.object(inv, limite, 1):
                dados = inv.inventario(self.projeto)
                self.assertTrue(dados["parcial"])
                self.assertEqual(dados["contagens"][campo], 1)
        with patch.object(inv, "MAX_PROFUNDIDADE", 1):
            dados = inv.inventario(self.projeto)
        self.assertTrue(dados["parcial"])
        self.assertEqual(dados["contagens"]["arquivos"], 2)

    def test_raiz_invalida_sem_caminhos_no_erro(self):
        for raiz in ("", "//servidor-ficticio/recurso", self.projeto / "inexistente",
                     self.arquivo("arquivo.txt")):
            with self.subTest(raiz=raiz), self.assertRaises(ValueError) as erro:
                inv.inventario(raiz)
            self.assertNotIn("ficticio", str(erro.exception))

    def test_links_e_juncoes_simulados_em_todas_as_plataformas(self):
        vinculos = (SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=0x400 | 0x10),
                    SimpleNamespace(st_mode=stat.S_IFLNK, st_file_attributes=0))
        itens = []
        for info in vinculos:
            item = MagicMock()
            item.stat.return_value = info
            itens.append(item)
        with patch("os.scandir") as listar:
            listar.return_value.__enter__.return_value = itens
            dados = inv.inventario(self.projeto)
            listar.assert_called_once_with(self.projeto)
        self.assertEqual(dados["contagens"]["vinculos"], 2)
        self.assertEqual(dados["contagens"]["arquivos"], 0)
        for item in itens:
            item.stat.assert_called_once_with(follow_symlinks=False)

        lstat = Path.lstat
        for info in vinculos:
            def simulado(pasta):
                if pasta == self.projeto:
                    return info
                if self.projeto in pasta.parents:
                    self.fail("Tentativa de seguir vínculo intermediário")
                return lstat(pasta)

            with patch.object(Path, "lstat", simulado):
                for alvo in (self.projeto, self.projeto / "sub"):
                    with self.assertRaises(ValueError):
                        inv.inventario(alvo)

    def test_sem_seguir_links(self):
        fora = self.base / "fora"
        (fora / "sub").mkdir(parents=True)
        (fora / "sub" / "go.mod").touch()
        (fora / "alvo").write_text('{"dependencies":{"react":"*"}}', encoding="utf-8")
        try:
            (self.projeto / "ligacao").symlink_to(fora, target_is_directory=True)
            (self.projeto / "package.json").symlink_to(fora / "alvo")
        except (NotImplementedError, OSError):
            self.skipTest("Criação de links simbólicos indisponível neste ambiente.")
        dados = inv.inventario(self.projeto)
        self.assertEqual(dados["contagens"]["vinculos"], 2)
        self.assertEqual(dados["tecnologias"], [])
        for p in (self.projeto / "ligacao", self.projeto / "ligacao" / "sub"):
            with self.assertRaises(ValueError):
                inv.inventario(p)

    def test_nao_le_manifesto_com_ligacao_fisica(self):
        fora = self.base / "fora"
        fora.write_text('{"dependencies":{"react":"*"}}', encoding="utf-8")
        try:
            os.link(fora, self.projeto / "package.json")
        except (NotImplementedError, OSError):
            self.skipTest("Criação de ligações físicas indisponível neste ambiente.")
        with patch("builtins.open", side_effect=AssertionError("Leitura do alvo")):
            dados = inv.inventario(self.projeto)
        self.assertNotIn("React", dados["tecnologias"])
        self.assertEqual(dados["contagens"]["pacotes_nao_lidos"], 1)


if __name__ == "__main__":
    unittest.main()
