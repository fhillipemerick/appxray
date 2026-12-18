"""Contratos do modelo exercitados com auditorias sintéticas em memória."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "app-audit-pro" / "scripts"
sys.path.insert(0, str(SCRIPTS))
try:
    import modelo
finally:
    sys.path.pop(0)


def auditoria(**opcoes):
    dados = dict(projeto="Simulação", versao="v1", ambiente="local",
                 escopo="Jornada simulada", areas=[6])
    return modelo.novo(**{**dados, **opcoes})


def extra(chave="06.X01", **campos):
    regra = dict(id=chave, controle="Regra " + chave, verificacao="Conferir o total",
                 evidencia="Contagem de teste", prioridade="alta")
    return {**regra, **campos}


def resultado(chave, status="passa", **campos):
    r = dict(id=chave, status=status)
    if status in ("passa", "falha", "parcial"):
        r["evidencia"] = "Medição simulada"
    if status in ("na", "pendente", "parcial"):
        r["motivo"] = "Condição de teste"
    if status in ("falha", "parcial"):
        r.update(impacto="Atraso", acao="Revisar cálculo", esforco="M")
    return {**r, **campos}


def aprovar_todos(doc):
    return modelo.registrar(doc, [resultado(i) for i in doc["controles"]])


class Selecao(unittest.TestCase):
    def test_amostragem_por_area_e_por_modo(self):
        for modo, tamanho in (("rapida", 2), ("completa", 16), ("pre-publicacao", 16)):
            with self.subTest(modo=modo):
                doc = auditoria(modo=modo, areas=None)
                contagem = Counter(int(i[:2]) for i in doc["controles"])
                self.assertEqual(contagem, {a: tamanho for a in range(1, 21)})
                if modo == "rapida":
                    self.assertTrue(all(c["rapida"] == "1" for c in doc["controles"].values()))

    def test_recorte_e_regra_adicional(self):
        doc = auditoria(modo="rapida", areas=[8, 6, 8], extras=[extra()])
        self.assertEqual(doc["areas"], [6, 8])
        self.assertIn("06.X01", doc["controles"])
        self.assertEqual(len(doc["controles"]), 5)
        self.assertEqual(modelo.avaliar(doc)["areas"][6]["total"], 3)

    def test_parametros_invalidos(self):
        for opcoes in (dict(areas=[]), dict(areas=[0]), dict(areas=[21]),
                       dict(areas=[True]), dict(modo="desconhecido"), dict(escopo=" "),
                       dict(projeto=""), dict(versao=None), dict(ambiente="\t")):
            with self.subTest(opcoes=opcoes), self.assertRaises(ValueError):
                auditoria(**opcoes)

    def test_regra_incompleta_duplicada_ou_fora_do_escopo(self):
        for regras in ([extra(), extra()], [extra("08.X01")], [extra("06.01")],
                       [extra("06.X1")], [extra(verificacao=" ")], [extra(prioridade="zero")]):
            with self.subTest(regras=regras), self.assertRaises(ValueError):
                auditoria(extras=regras)

    def test_documento_incompleto_nao_reduz_o_denominador(self):
        doc = auditoria()
        del doc["controles"]["06.04"]
        with self.assertRaises(ValueError):
            modelo.avaliar(doc)

    def test_extra_nao_substitui_um_controle_rapido_obrigatorio(self):
        for antigo in (False, True):
            doc = auditoria(modo="rapida", extras=[extra()])
            if antigo:
                doc["catalogo"] = "0" * 64
            del doc["controles"][next(i for i in doc["controles"] if ".X" not in i)]
            with self.subTest(antigo=antigo), self.assertRaises(ValueError):
                modelo.avaliar(doc)

    def test_rebaixamento_do_criterio_original_e_recusado(self):
        doc = auditoria(modo="pre-publicacao", areas=None)
        chave = next(i for i, c in doc["controles"].items() if c["prioridade"] == "critica")
        doc["controles"][chave]["prioridade"] = "baixa"
        with self.assertRaises(ValueError):
            modelo.registrar(doc, [resultado(chave, "falha")])

    def test_amostra_rapida_nao_admite_troca_por_outro_criterio(self):
        doc = auditoria(modo="rapida")
        completa = auditoria()
        suplente = next(i for i in completa["controles"] if i not in doc["controles"])
        del doc["controles"][next(iter(doc["controles"]))]
        doc["controles"][suplente] = completa["controles"][suplente]
        with self.assertRaises(ValueError):
            modelo.estado(doc)


class Evidencias(unittest.TestCase):
    def test_requisitos_por_situacao(self):
        campos = {
            "passa": ("evidencia",),
            "falha": ("evidencia", "impacto", "acao", "esforco"),
            "parcial": ("evidencia", "impacto", "acao", "esforco", "motivo"),
            "na": ("motivo",),
            "pendente": ("motivo",),
        }
        doc = auditoria()
        for status, obrigatorios in campos.items():
            r = resultado("06.01", status)
            modelo.registrar(doc, [r])
            for campo in obrigatorios:
                incompleto = r.copy()
                del incompleto[campo]
                with self.subTest(status=status, campo=campo), self.assertRaises(ValueError):
                    modelo.registrar(doc, [incompleto])

    def test_lote_invalido_nao_registra_nem_a_parte_valida(self):
        doc = auditoria()
        original = deepcopy(doc)
        valido = resultado("06.01")
        for lote in ([], [valido, valido], [valido, resultado("07.01")],
                     [valido, resultado("06.02", evidencia="  ")],
                     [valido, resultado("06.02", "falha", esforco="X")],
                     [valido, resultado("06.02", "indefinido")],
                     [valido, resultado("06.02", desconhecido="extra")]):
            with self.subTest(lote=lote):
                with self.assertRaises(ValueError):
                    modelo.registrar(doc, lote)
                self.assertEqual(doc, original)

    def test_excecao_de_prioridade_exige_justificativa(self):
        doc = auditoria(extras=[extra()])
        r = resultado("06.X01", "falha", prioridade="media")
        with self.assertRaises(ValueError):
            modelo.registrar(doc, [r])
        r["motivo"] = "Fluxo opcional com alternativa"
        self.assertEqual(modelo.estado(modelo.registrar(doc, [r]))["06.X01"]["prioridade"], "media")
        with self.assertRaises(ValueError):
            modelo.registrar(doc, [dict(r, prioridade="incerta")])

    def test_achado_nao_pode_ser_descartado_ou_encerrado_sem_reteste(self):
        for status in ("falha", "parcial"):
            doc = modelo.registrar(auditoria(), [resultado("06.01", status)])
            for novo_status in ("na", "pendente", "passa"):
                with self.subTest(de=status, para=novo_status), self.assertRaises(ValueError):
                    modelo.registrar(doc, [resultado("06.01", novo_status)])

    def test_correcao_registrada_exige_reversao_e_aprovacao_exige_reteste(self):
        doc = auditoria()
        r = resultado("06.01", correcao="Ajuste local")
        for campos in (dict(reteste="Cenário repetido"), dict(reversao="Restaurar versão")):
            with self.subTest(campos=campos), self.assertRaises(ValueError):
                modelo.registrar(doc, [{**r, **campos}])

    def test_reteste_fecha_o_achado_e_preserva_o_historico(self):
        antes = modelo.registrar(auditoria(extras=[extra()]), [resultado("06.X01", "falha")])
        reteste = resultado("06.X01", correcao="Ajuste local", reversao="Restaurar versão",
                            reteste="Repetição dentro da meta")
        depois = modelo.registrar(antes, [reteste])
        self.assertEqual(modelo.avaliar(antes)["bloqueios"], ["06.X01"])
        self.assertEqual(modelo.avaliar(depois)["bloqueios"], [])
        self.assertEqual(depois["eventos"][:-1], antes["eventos"])
        self.assertEqual(len(depois["eventos"]), 2)
        self.assertEqual(modelo.estado(depois)["06.X01"]["status"], "passa")
        self.assertEqual(modelo.avaliar(depois)["concluidos"], 1)
        self.assertEqual(modelo.comparar(antes, depois)["reavaliado_ok"], ["06.X01"])

    def test_mudar_lote_nao_altera_evidencia_registrada(self):
        lote = [resultado("06.01")]
        doc = modelo.registrar(auditoria(), lote)
        lote[0]["evidencia"] = "Edição posterior"
        self.assertEqual(modelo.estado(doc)["06.01"]["evidencia"], "Medição simulada")


class CoberturaEDecisao(unittest.TestCase):
    def test_inicial_sem_aprovacoes_presumidas(self):
        resumo = modelo.avaliar(auditoria(areas=None))
        self.assertEqual(resumo["contagem"]["pendente"], 320)
        self.assertEqual(resumo["cobertura"], 0)
        self.assertIsNone(resumo["nota"])
        self.assertEqual(resumo["decisao"], "Inconclusiva")

    def test_sem_aplicaveis_nao_gera_nota_nem_cobertura(self):
        doc = auditoria(modo="pre-publicacao", areas=None)
        doc = modelo.registrar(doc, [resultado(i, "na") for i in doc["controles"]])
        resumo = modelo.avaliar(doc)
        self.assertEqual(resumo["aplicaveis"], 0)
        self.assertIsNone(resumo["cobertura"])
        self.assertIsNone(resumo["nota"])
        self.assertEqual(resumo["decisao"], "Inconclusiva")

    def test_parcial_e_pendente_reduzem_cobertura_sem_gerar_nota(self):
        for status in ("parcial", "pendente"):
            with self.subTest(status=status):
                doc = auditoria(areas=[6, 7], modo="rapida")
                a, b, c, d = doc["controles"]
                doc = modelo.registrar(doc, [resultado(a), resultado(b, "falha"),
                                             resultado(c, status), resultado(d, "na")])
                resumo = modelo.avaliar(doc)
                self.assertEqual(resumo["aplicaveis"], 3)
                self.assertEqual(resumo["concluidos"], 2)
                self.assertEqual(resumo["cobertura"], 66.67)
                self.assertEqual(resumo["areas"][6]["cobertura"], 100)
                self.assertEqual(resumo["areas"][7]["cobertura"], 0)
                self.assertIsNone(resumo["nota"])

    def test_nota_ponderada_por_risco_somente_nos_aplicaveis(self):
        linhas = [dict(prioridade=p, status=s) for p, s in (
            ("critica", "passa"), ("alta", "falha"), ("media", "passa"),
            ("baixa", "falha"), ("critica", "na"))]
        resumo = modelo.medir(linhas)
        self.assertEqual(resumo["cobertura"], 100)
        self.assertEqual(resumo["nota"], 6.67)  # 10 de 15 pontos ponderados

    def test_risco_grave_bloqueia_mesmo_com_cobertura_incompleta(self):
        for risco in ("critica", "alta"):
            for status in ("falha", "parcial"):
                with self.subTest(risco=risco, status=status):
                    doc = auditoria(modo="rapida", extras=[extra(prioridade=risco)])
                    resumo = modelo.avaliar(modelo.registrar(doc, [resultado("06.X01", status)]))
                    self.assertEqual(resumo["bloqueios"], ["06.X01"])
                    self.assertEqual(resumo["decisao"], "Bloqueada por riscos críticos ou altos")

    def test_cobertura_total_nao_basta_para_publicar(self):
        casos = [
            ("rapida", None, "Inconclusiva"),
            ("pre-publicacao", [6], "Inconclusiva"),
            ("completa", None, "Exige revisão pré-publicação"),
            ("pre-publicacao", None, "Sem bloqueios nos controles avaliados"),
        ]
        for modo, areas, decisao in casos:
            with self.subTest(modo=modo, areas=areas):
                resumo = modelo.avaliar(aprovar_todos(auditoria(modo=modo, areas=areas)))
                self.assertEqual(resumo["cobertura"], 100)
                self.assertEqual(resumo["nota"], 10)
                self.assertEqual(resumo["decisao"], decisao)

    def test_pre_publicacao_com_risco_residual_exige_revisao(self):
        for risco in ("media", "baixa"):
            with self.subTest(risco=risco):
                doc = auditoria(modo="pre-publicacao", areas=None, extras=[extra(prioridade=risco)])
                doc = modelo.registrar(aprovar_todos(doc), [resultado("06.X01", "falha")])
                resumo = modelo.avaliar(doc)
                self.assertEqual(resumo["bloqueios"], [])
                self.assertEqual(resumo["decisao"], "Revisar riscos restantes antes de publicar")

    def test_catalogo_antigo_permite_consulta_sem_liberar_publicacao(self):
        doc = aprovar_todos(auditoria(modo="pre-publicacao", areas=None))
        doc["catalogo"] = "0" * 64
        resumo = modelo.avaliar(doc)
        self.assertEqual(resumo["cobertura"], 100)
        self.assertEqual(resumo["decisao"], "Inconclusiva")


class Comparacao(unittest.TestCase):
    def test_projetos_distintos_nao_se_comparam(self):
        with self.assertRaises(ValueError):
            modelo.comparar(auditoria(), auditoria(projeto="Outra simulação"))

    def test_versoes_preservam_distincao_entre_achados_e_retestes(self):
        antes = modelo.registrar(auditoria(), [
            resultado("06.01"), resultado("06.02", "parcial"), resultado("06.03", "falha"),
            resultado("06.04", "falha"), resultado("06.05"), resultado("06.06", "falha"),
        ])
        depois = modelo.registrar(auditoria(versao="v2"), [
            resultado("06.01", "parcial"), resultado("06.02", "falha"),
            resultado("06.03", reteste="Repetição bem-sucedida"), resultado("06.04"),
            resultado("06.06", "na"), resultado("06.07", "falha"), resultado("06.08"),
        ])
        dif = modelo.comparar(antes, depois)
        self.assertEqual(dif["regressao"], ["06.01"])
        self.assertEqual(dif["persistente"], ["06.02"])
        self.assertEqual(dif["reavaliado_ok"], ["06.03"])
        self.assertEqual(dif["sem_reteste"], ["06.04", "06.05", "06.06"])
        self.assertEqual(dif["nova_falha"], ["06.07"])
        self.assertEqual(dif["outros"], ["06.08"])
        self.assertEqual(dif["contexto_alterado"], [])

    def test_alterar_risco_sem_mudar_resultado_fica_visivel(self):
        doc = auditoria(extras=[extra()])
        antes = modelo.registrar(doc, [resultado("06.X01", "falha")])
        depois = modelo.registrar(antes, [resultado("06.X01", "falha", prioridade="critica",
                                                    motivo="Sem alternativa de acesso")])
        dif = modelo.comparar(antes, depois)
        self.assertEqual(dif["risco_alterado"], ["06.X01"])
        self.assertEqual(dif["persistente"], ["06.X01"])

    def test_criterio_novo_ou_alterado_nao_e_correcao(self):
        antes = auditoria(extras=[extra(), extra("06.X02")])
        antes = modelo.registrar(antes, [resultado("06.X01", "falha"), resultado("06.X02", "falha")])
        depois = auditoria(extras=[extra(verificacao="Conferir outra métrica"), extra("06.X03")])
        depois = modelo.registrar(depois, [resultado("06.X01", reteste="Nova medição")])
        dif = modelo.comparar(antes, depois)
        self.assertEqual(dif["criterio_alterado"], ["06.X01"])
        self.assertEqual(dif["fora_do_escopo"], ["06.X02"])
        self.assertEqual(dif["adicionado"], ["06.X03"])
        self.assertEqual(dif["reavaliado_ok"], [])

    def test_mudancas_de_contexto_e_selecao_ficam_explicitas(self):
        antes = auditoria(modo="rapida", areas=[6, 7])
        antes["catalogo"] = "0" * 64
        depois = auditoria(ambiente="simulador", escopo="Outra jornada", areas=[6, 8])
        dif = modelo.comparar(antes, depois)
        self.assertCountEqual(dif["contexto_alterado"], ["ambiente", "escopo", "catalogo", "modo", "areas"])
        self.assertEqual(len(dif["fora_do_escopo"]), 2)
        self.assertEqual(len(dif["adicionado"]), 30)
        self.assertEqual(dif["regressao"], [])


if __name__ == "__main__":
    unittest.main()
