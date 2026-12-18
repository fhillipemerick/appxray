"""Modelo local de evidências e critérios de publicação. Não acessa o app."""
from collections import Counter
from copy import deepcopy
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

REF = Path(__file__).resolve().parents[1] / "references"
AREAS = dict(enumerate((
    "Segurança", "Banco de dados", "Credenciais", "Pagamentos", "Integrações",
    "Desempenho", "Responsividade", "Design", "Experiência do usuário", "Acessibilidade",
    "Funcionamento", "Qualidade do código", "Dependências", "Infraestrutura",
    "Backup e recuperação", "Monitoramento", "Privacidade", "SEO",
    "Escalabilidade e custos", "Inteligência artificial"
), 1))
STATUS = {"passa": "Aprovado", "falha": "Falha", "parcial": "Parcial",
          "pendente": "Não verificado", "na": "Não se aplica"}
PESOS = {"critica": 8, "alta": 4, "media": 2, "baixa": 1}
NIVEL = dict(zip(PESOS, ("Crítica", "Alta", "Média", "Baixa")))
MODOS = ("rapida", "completa", "pre-publicacao")
CAMPOS = {"id", "status", "evidencia", "motivo", "impacto", "acao", "esforco",
          "prioridade", "correcao", "reteste", "responsavel", "prazo", "reversao"}
FONTES = ("base", "servicos", "produto", "operacao")


def exigir(ok, msg):
    if not ok:
        raise ValueError(msg)


def agora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def texto(s):
    return isinstance(s, str) and bool(s.strip())


def catalogo():
    itens = {}
    titulos = set()
    for nome in FONTES:
        with (REF / (nome + ".tsv")).open(encoding="utf-8-sig", newline="") as arq:
            for r in csv.DictReader(arq, delimiter="\t", quoting=csv.QUOTE_NONE):
                i = r["id"]
                exigir(set(r) == {"id", "controle", "verificacao", "evidencia", "prioridade", "rapida"}
                       and all(texto(v) for v in r.values()), f"Campos inválidos em {i}")
                exigir(i not in itens and r["controle"].casefold() not in titulos, f"Repetido em {i}")
                exigir(r["prioridade"] in PESOS and r["rapida"] in ("0", "1"), f"Parâmetros em {i}")
                itens[i] = r
                titulos.add(r["controle"].casefold())
    esperado = {f"{a:02d}.{n:02d}" for a in AREAS for n in range(1, 17)}
    exigir(set(itens) == esperado, "Catálogo incompleto ou com IDs inesperados")
    for a in AREAS:
        exigir(sum(int(r["rapida"]) for i, r in itens.items() if area(i) == a) == 2,
               f"Revise a amostra rápida da área {a}")
    return dict(sorted(itens.items()))


def area(i):
    return int(i[:2])


def resumo_hash(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def novo(projeto, versao, ambiente, escopo, modo="completa", areas=None, extras=None):
    base = catalogo()
    exigir(modo in MODOS and all(map(texto, (projeto, versao, ambiente, escopo))),
           "Informe modo, projeto, versão, ambiente e escopo")
    areas = sorted(set(AREAS if areas is None else areas))
    exigir(areas and all(type(a) is int and a in AREAS for a in areas), "Áreas válidas de 1 a 20")
    itens = {i: r for i, r in base.items()
             if area(i) in areas and (modo != "rapida" or r["rapida"] == "1")}
    exigir(extras is None or isinstance(extras, list), "Extras devem ser uma lista")
    for r in extras or []:
        exigir(isinstance(r, dict) and set(r) == {"id", "controle", "verificacao", "evidencia", "prioridade"}
               and all(texto(v) for v in r.values()) and r["prioridade"] in PESOS,
               "Regra de negócio incompleta")
        i = r["id"]
        exigir(re.fullmatch(r"[0-9]{2}\.X[0-9]{2,3}", i) and area(i) in areas and i not in itens,
               "ID adicional inválido ou repetido. Use AA.X01 em uma área selecionada")
        itens[i] = dict(r, rapida="1")
    return dict(formato=1, projeto=projeto, versao=versao, ambiente=ambiente, escopo=escopo,
                modo=modo, areas=areas, criado=agora(), catalogo=resumo_hash(base),
                controles=dict(sorted(itens.items())), eventos=[])


def validar_resultado(r, anterior, base):
    exigir(isinstance(r, dict) and not set(r) - CAMPOS and all(texto(v) for v in r.values()),
           "Resultados devem ter apenas campos conhecidos e textos não vazios")
    i, s = r["id"], r["status"]
    exigir(i == base["id"] and s in STATUS, f"ID ou status inválido em {i}")
    obrig = {"evidencia"} if s in ("passa", "falha", "parcial") else {"motivo"}
    if s in ("falha", "parcial"):
        obrig.update(("impacto", "acao", "esforco"))
    if s == "parcial":
        obrig.add("motivo")
    if "correcao" in r:
        obrig.add("reversao")
    if s == "passa" and ("correcao" in r or anterior.get("status") in ("falha", "parcial")):
        obrig.add("reteste")
    if "prioridade" in r and r["prioridade"] != base["prioridade"]:
        obrig.add("motivo")
    exigir(r.get("prioridade", base["prioridade"]) in PESOS, f"Prioridade inválida em {i}")
    exigir(r.get("esforco", "P") in ("P", "M", "G"), f"Esforço inválido em {i}")
    exigir(obrig <= set(r), f"{i} exige {', '.join(sorted(obrig - set(r)))}")
    if anterior.get("status") in ("falha", "parcial"):
        exigir(s not in ("na", "pendente"), f"{i} exige reavaliação do achado ou novo escopo")


def estado(doc):
    exigir(isinstance(doc, dict) and doc["formato"] == 1 and isinstance(doc["eventos"], list),
           "Formato de auditoria inválido")
    controles = doc["controles"]
    exigir(isinstance(controles, dict) and controles, "Faltam controles")
    # Verifica também a integridade da seleção em relatórios de versões anteriores.
    for k in ("projeto", "versao", "ambiente", "escopo", "criado", "catalogo"):
        exigir(texto(doc[k]), "Metadados incompletos")
    exigir(doc["modo"] in MODOS and doc["areas"] and all(a in AREAS for a in doc["areas"]),
           "Escopo inválido")
    esperados = {f"{a:02d}.{n:02d}" for a in doc["areas"] for n in range(1, 17)}
    oficiais = {i for i in controles if ".X" not in i}
    if doc["modo"] == "rapida":
        exigir(oficiais <= esperados and all(sum(area(i) == a for i in oficiais) == 2
               for a in doc["areas"]), "Amostra rápida incompleta")
    else:
        exigir(esperados == oficiais, "Faltam controles do escopo")
    local = catalogo()
    if doc["catalogo"] == resumo_hash(local):
        exigir(all(controles[i] == local[i] and (doc["modo"] != "rapida" or local[i]["rapida"] == "1")
                   for i in oficiais), "Critério divergente do catálogo")
    for i, b in controles.items():
        exigir(re.fullmatch(r"[0-9]{2}\.(?:[0-9]{2}|X[0-9]{2,3})", i) and b["id"] == i
               and area(i) in doc["areas"] and b["prioridade"] in PESOS
               and all(texto(b[k]) for k in ("controle", "verificacao", "evidencia")),
               "Controle inválido")
    atuais = {i: {"status": "pendente", "prioridade": b["prioridade"]} for i, b in controles.items()}
    for evento in doc["eventos"]:
        exigir(texto(evento["data"]), "Falta data")
        r = evento["resultado"]
        i = r["id"]
        exigir(i in atuais, "Resultado fora do escopo")
        validar_resultado(r, atuais[i], controles[i])
        atuais[i] = {"prioridade": controles[i]["prioridade"], **r, "data": evento["data"]}
    return atuais


def registrar(doc, lote):
    exigir(isinstance(lote, list) and lote, "Forneça uma lista não vazia de resultados")
    exigir(len({r["id"] for r in lote}) == len(lote), "ID repetido no lote")
    saida = deepcopy(dict(doc, eventos=doc["eventos"] + [dict(data=agora(), resultado=r) for r in lote]))
    estado(saida)
    return saida


def medir(linhas):
    linhas = list(linhas)
    cont = Counter(r["status"] for r in linhas)
    aplicam = len(linhas) - cont["na"]
    concluidos = [r for r in linhas if r["status"] in ("passa", "falha")]
    total = sum(PESOS[r["prioridade"]] for r in concluidos)
    ok = sum(PESOS[r["prioridade"]] for r in concluidos if r["status"] == "passa")
    return dict(total=len(linhas), aplicaveis=aplicam, concluidos=len(concluidos),
                contagem={s: cont[s] for s in STATUS},
                cobertura=round(100 * len(concluidos) / aplicam, 2) if aplicam else None,
                nota=round(10 * ok / total, 2) if total and len(concluidos) == aplicam else None)


def avaliar(doc):
    res = estado(doc)
    m = medir(res.values())
    blocos = [i for i, r in res.items() if r["status"] in ("falha", "parcial")
              and r["prioridade"] in ("critica", "alta")]
    if blocos:
        decisao = "Bloqueada por riscos críticos ou altos"
    elif (doc["modo"] == "rapida" or set(doc["areas"]) != set(AREAS) or m["nota"] is None
          or doc["catalogo"] != resumo_hash(catalogo())):
        decisao = "Inconclusiva"
    elif doc["modo"] != "pre-publicacao":
        decisao = "Exige revisão pré-publicação"
    elif m["contagem"]["falha"]:
        decisao = "Revisar riscos restantes antes de publicar"
    else:
        decisao = "Sem bloqueios nos controles avaliados"
    return dict(**m, decisao=decisao, bloqueios=blocos,
                areas={a: medir(v for i, v in res.items() if area(i) == a) for a in doc["areas"]})


def comparar(antes, depois):
    a, b = estado(antes), estado(depois)
    exigir(antes["projeto"] == depois["projeto"], "Projetos diferentes")
    dif = {k: [] for k in ("regressao", "reavaliado_ok", "nova_falha", "persistente",
                           "sem_reteste", "criterio_alterado", "fora_do_escopo", "adicionado",
                           "outros", "risco_alterado")}
    for i in sorted(a.keys() | b.keys()):
        if i not in a:
            dif["adicionado"].append(i)
            continue
        if i not in b:
            dif["fora_do_escopo"].append(i)
            continue
        if antes["controles"][i] != depois["controles"][i]:
            dif["criterio_alterado"].append(i)
            continue
        s, t = a[i]["status"], b[i]["status"]
        if a[i]["prioridade"] != b[i]["prioridade"]:
            dif["risco_alterado"].append(i)
        if t in ("falha", "parcial"):
            key = "regressao" if s == "passa" else "persistente" if s in ("falha", "parcial") else "nova_falha"
        elif s in ("falha", "parcial") and t == "passa":
            key = "reavaliado_ok" if b[i].get("reteste") else "sem_reteste"
        elif t in ("pendente", "na") and s not in ("pendente", "na"):
            key = "sem_reteste"
        elif s != t:
            key = "outros"
        else:
            continue
        dif[key].append(i)
    dif["contexto_alterado"] = [k for k in ("ambiente", "escopo", "catalogo", "modo", "areas")
                               if antes[k] != depois[k]]
    for chave, doc in (("antes", antes), ("depois", depois)):
        dif[chave] = {k: doc[k] for k in ("projeto", "versao", "ambiente", "escopo", "modo", "criado")}
    return dif
