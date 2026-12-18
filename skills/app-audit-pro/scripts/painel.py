"""Relatório portátil sem scripts, fontes externas ou chamadas de rede."""
from html import escape as h
from modelo import AREAS, NIVEL, PESOS, STATUS, area, estado, avaliar

CSS = """
*{box-sizing:border-box} body{margin:0;color:#14283a;background:#f3f6f9;font:1rem/1.55 system-ui,sans-serif;
overflow-wrap:anywhere} main,header>div{width:min(1130px,92%);margin:auto}header{background:#102c3d;color:#fff;
padding:36px 0 28px;border-bottom:5px solid #31c3a6}h1{font-size:clamp(1.7rem,5vw,3rem);margin:10px 0;
letter-spacing:-.035em;line-height:1.15}h2{margin:32px 0 10px;font-size:1.35rem}h3,p{margin:6px 0}
.tag{color:#8debd8;font-size:.82rem;font-weight:800;letter-spacing:.13em;text-transform:uppercase}
.meta{color:#d3e4ea;font-size:.95rem}nav{display:flex;flex-wrap:wrap;gap:.8rem;font-size:.9rem;padding-top:12px}
nav a{color:#fff} a{color:#055968;text-underline-offset:3px}a:focus-visible,summary:focus-visible{outline:3px solid #ca680a;outline-offset:3px}
.block,.tiles>div,details,article{border:1px solid #d5e1e8;background:white;border-radius:14px;padding:16px;
margin:10px 0} .tiles{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(175px,100%),1fr));margin-top:16px}
.tiles>div{margin:0} .tiles strong{display:block;font-size:1.55rem;color:#123849;line-height:1.28}
small,.sub,.tiles>div{color:#455d70}.sub,small{font-size:.9rem}b{font-weight:680}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(290px,100%),1fr));gap:12px}
.grid>div{margin:0}.grid a{font-weight:700}.grid p{font-size:.92rem}
progress{width:100%;accent-color:#08755f;height:12px}summary{font-weight:700;cursor:pointer}
article{border-left:5px solid #6e8295} .falha{border-left-color:#bf3741}.parcial{border-left-color:#b97400}
.passa{border-left-color:#078166} .flag{display:inline-block;background:#eaf0f6;color:#334a60;padding:3px 9px;
font-size:.84rem;border-radius:7px;font-weight:700;margin:2px 4px 2px 0}
.falha .flag,.bad{background:#ffeded;color:#8c1728}.parcial .flag{background:#fff2cd;color:#764603}
.passa .flag{background:#daf9ee;color:#065c48}.notice{font-weight:750;font-size:1.1rem}
details article{padding:12px 14px;border-radius:8px}footer{padding:24px 0 48px}
@media(max-width:550px){.tiles{grid-template-columns:1fr 1fr}.tiles>div{font-size:.85rem;padding:10px}.tiles strong{font-size:1.2rem}
details{padding:12px}.grid{gap:8px}header{padding-top:22px}}
@media print{header,header .tag,header .meta{color:black;background:white}body{background:white;font-size:10pt}
nav{display:none}.block,article{break-inside:avoid}a{color:black;text-decoration:none}details{break-inside:auto}}
"""
ETIQUETAS = {"evidencia": "Evidência observada", "motivo": "Justificativa ou limite", "impacto": "Impacto",
             "acao": "Próxima ação", "esforco": "Esforço", "responsavel": "Responsável", "prazo": "Prazo",
             "correcao": "Mudança realizada", "reversao": "Como reverter", "reteste": "Reteste", "data": "Registro"}


def numero(valor, sufixo):
    return "—" if valor is None else str(valor).replace(".", ",") + sufixo


def painel(doc):
    m, resultados = avaliar(doc), estado(doc)
    cont = m["contagem"]
    titulo = h(doc["projeto"])
    modo = {"rapida": "Amostra rápida", "completa": "Completa", "pre-publicacao": "Pré-publicação"}[doc["modo"]]
    cards = [("Cobertura", numero(m["cobertura"], "%")), ("Nota no escopo", numero(m["nota"], " / 10")),
             ("Concluídos", f'{m["concluidos"]} de {m["aplicaveis"]}'), ("Bloqueios", len(m["bloqueios"]))]
    mudancas = doc["eventos"]
    atualizado = mudancas[-1]["data"] if mudancas else doc["criado"]
    partes = [f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{titulo} · {h(doc['versao'])} · {h(doc['ambiente'])} · App Audit Pro</title><style>{CSS}</style>
<header id="inicio"><div><div class="tag">App Audit Pro · {modo}</div><h1>{titulo}</h1>
<p class="meta">{h(doc['versao'])} · {h(doc['ambiente'])} · {h(atualizado)}</p><p>{h(doc['escopo'])}</p>
<nav><a href="#plano">Plano de ação</a><a href="#areas">Áreas</a><a href="#evidencias">Evidências</a>
<a href="#metodo">Método</a></nav></div></header><main><div class="tiles">"""]
    for label, val in cards:
        partes.append(f"<div>{label}<strong>{val}</strong></div>")
    partes.append('</div><div class="block"><p class="notice">Publicação · ' + h(m["decisao"]) + "</p>")
    partes.append("<p>" + " · ".join(f"{STATUS[k]} ({v})" for k, v in cont.items()) + "</p>")
    partes.append(f'<p class="sub">{m["total"]} controles no recorte. A decisão considera somente o ambiente e os critérios descritos.</p></div>')

    def detalhe(i, plano=False):
        b, r = doc["controles"][i], resultados[i]
        s, p = r["status"], r["prioridade"]
        linhas = [f'<article class="{s}"><span class="flag">{STATUS[s]}</span>']
        if s in ("falha", "parcial"):
            linhas.append(f'<span class="flag">Prioridade {NIVEL[p].lower()}</span>')
        linhas.append(f'<h3>{h(i)} · {h(b["controle"])}</h3>')
        if not plano:
            linhas.append(f'<p>{h(b["verificacao"])}</p><p class="sub">Evidência esperada · {h(b["evidencia"])}</p>')
        for k, nome in ETIQUETAS.items():
            if k in r and (not plano or k in ("impacto", "acao", "esforco", "responsavel", "prazo")):
                linhas.append(f"<p><b>{nome}</b> · {h(r[k])}</p>")
        return "".join(linhas) + "</article>"

    partes.append('<h2 id="plano">Plano de ação</h2>')
    abertos = [i for i, r in resultados.items() if r["status"] in ("falha", "parcial")]
    if not abertos:
        partes.append("<p>Nenhum achado em aberto nos resultados registrados. Confira as pendências de evidência.</p>")
    for i in sorted(abertos, key=lambda i: (-PESOS[resultados[i]["prioridade"]], "PMG".index(resultados[i]["esforco"]), i)):
        partes.append(detalhe(i, True))
    if cont["pendente"]:
        partes.append(f'<details><summary>Coletar evidências ({cont["pendente"]})</summary>')
        for i in sorted(resultados, key=lambda k: (-PESOS[resultados[k]["prioridade"]], k)):
            if resultados[i]["status"] == "pendente":
                b = doc["controles"][i]
                motivo = resultados[i].get("motivo", "Sem registro de verificação.")
                partes.append(f'<p><b>{h(i)} · {h(b["controle"])}</b> — {h(motivo)} '
                              f'<span class="sub">Obter · {h(b["evidencia"])}</span></p>')
        partes.append("</details>")
    partes.append('<h2 id="areas">Cobertura por área</h2><div class="grid">')
    for a, metricas in m["areas"].items():
        cob, nota = numero(metricas["cobertura"], "%"), numero(metricas["nota"], " / 10")
        partes.append(f"""<div class="block"><a href="#a{a}">{a:02d} · {AREAS[a]}</a>
<p>Cobertura {cob} · Nota {nota}</p>
<progress aria-label="Cobertura em {AREAS[a]}" max="100" value="{metricas['cobertura'] or 0}"></progress>
<small>{metricas['concluidos']} de {metricas['aplicaveis']} concluídos · {metricas['contagem']['na']} fora de aplicação</small></div>""")
    partes.append('</div><h2 id="evidencias">Evidências e pendências</h2><p>Expanda os grupos para consultar os critérios e os registros.</p>')
    for a in m["areas"]:
        partes.append(f'<h3 id="a{a}">{a:02d} · {AREAS[a]}</h3>')
        for s in ("falha", "parcial", "pendente", "passa", "na"):
            ids = [i for i, r in resultados.items() if area(i) == a and r["status"] == s]
            if ids:
                partes.append(f'<details{" open" if s in ("falha", "parcial") else ""}><summary>{STATUS[s]} ({len(ids)})</summary>')
                partes.extend(detalhe(i) for i in ids)
                partes.append("</details>")
    partes.append("""<footer id="metodo"><h2>Como ler o relatório</h2>
<p>A cobertura divide aprovações e falhas conclusivas pelos controles aplicáveis. Itens parciais e pendentes mantêm a nota em aberto. O traço também pode indicar ausência de critérios aplicáveis.</p>
<p>A nota vai de 0 a 10 e representa a fração de aprovações com pesos de 8, 4, 2 e 1 para riscos críticos, altos, médios e baixos. Achados críticos ou altos em aberto bloqueiam a recomendação. Uma amostra rápida ou área isolada não atesta a prontidão do produto.</p>
<p>Esforço P indica ajuste localizado, M envolve mais de um componente e G requer coordenação, migração ou mudança estrutural. O relatório reflete as evidências registradas e não certifica segurança ou conformidade.</p>
<a href="#inicio">Voltar ao início</a></footer></main></html>""")
    return "".join(partes)


def comparativo(antes, depois, dif):
    rotulos = {"regressao": "Possíveis regressões", "nova_falha": "Novos achados",
               "persistente": "Achados ainda em aberto", "sem_reteste": "Sem reteste comprovado",
               "reavaliado_ok": "Aprovações após reteste", "criterio_alterado": "Critérios alterados",
               "risco_alterado": "Mudanças de prioridade", "adicionado": "Itens adicionados",
               "fora_do_escopo": "Itens fora do novo escopo", "outros": "Outras transições"}
    titulo = h(antes["projeto"]) + " · " + h(antes["versao"]) + " → " + h(depois["versao"])
    saida = [f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{titulo} · Comparação</title><style>{CSS}</style>
<header><div><div class="tag">App Audit Pro · Comparação</div><h1>{titulo}</h1>
<p>Compare evidências equivalentes antes de concluir que houve uma regressão ou uma correção.</p>
</div></header><main><div class="grid" style="margin-top:20px">"""]
    for nome, doc in (("Anterior", antes), ("Atual", depois)):
        m = avaliar(doc)
        saida.append(f'<div class="block"><h3>{nome} · {h(doc["versao"])}</h3>'
                     f'<p>{h(doc["ambiente"])} · {h(doc["escopo"])}</p>'
                     f'<p>Cobertura {numero(m["cobertura"], "%")} · Nota {numero(m["nota"], " / 10")}</p>'
                     f'<b>{h(m["decisao"])}</b></div>')
    saida.append("</div>")
    if dif["contexto_alterado"]:
        saida.append('<p class="block">Atenção às diferenças de contexto · ' +
                     h(", ".join(dif["contexto_alterado"])) + ".</p>")
    a, b = estado(antes), estado(depois)
    for categoria, label in rotulos.items():
        ids = dif[categoria]
        if not ids:
            continue
        saida.append(f"<h2>{label} ({len(ids)})</h2>")
        for i in ids:
            controle = (depois["controles"].get(i) or antes["controles"][i])["controle"]
            saida.append(f'<article><h3>{h(i)} · {h(controle)}</h3>')
            for nome, res in (("Antes", a), ("Depois", b)):
                if i not in res:
                    saida.append(f'<p>{nome} · Fora do escopo</p>')
                    continue
                r = res[i]
                saida.append(f'<p><b>{nome} · {STATUS[r["status"]]} · {NIVEL[r["prioridade"]]}</b></p>')
                for k in ("evidencia", "motivo", "reteste", "acao"):
                    if k in r:
                        saida.append(f'<p>{ETIQUETAS[k]} · {h(r[k])}</p>')
            saida.append("</article>")
    if not any(dif[k] for k in rotulos):
        saida.append("<p>Nenhuma mudança de classificação identificada.</p>")
    saida.append("<footer>Uma mudança de prioridade pode também aparecer em outra seção. "
                 "Consulte os relatórios individuais para os demais controles e pendências.</footer></main></html>")
    return "".join(saida)
