"""CLI offline do App Audit Pro. Python 3.10 ou superior."""
import argparse
import json
from pathlib import Path
import sys

from modelo import (AREAS, MODOS, area, avaliar, catalogo, comparar, exigir,
                    novo, registrar)
from painel import comparativo, painel


def ler(origem):
    with Path(origem).open(encoding="utf-8-sig") as f:
        return json.load(f)


def serializar(dados):
    return json.dumps(dados, ensure_ascii=False, indent=2) + "\n"


def escrever(destino, conteudo):
    exigir(Path(destino).suffix.lower() == (".html" if isinstance(conteudo, str) else ".json"),
           "Use a extensão de saída .html ou .json correspondente")
    valor = conteudo if isinstance(conteudo, str) else serializar(conteudo)
    with Path(destino).open("x", encoding="utf-8", newline="\n") as f:
        f.write(valor)


def selecao(p):
    p.add_argument("--areas", help="Números separados por vírgula, por exemplo 1,2,4")
    p.add_argument("--modo", default="completa", choices=MODOS)


def argumentos(argv):
    cli = argparse.ArgumentParser(description=__doc__)
    acoes = cli.add_subparsers(required=True, dest="acao")
    acoes.add_parser("inventario", help="Identificar tecnologias por sinais locais").add_argument("raiz")
    lista = acoes.add_parser("catalogo", help="Listar critérios de avaliação")
    selecao(lista)
    inicio = acoes.add_parser("iniciar", help="Criar plano pendente em JSON")
    selecao(inicio)
    inicio.add_argument("--extras", help="Lista JSON de regras específicas do produto")
    for campo in ("projeto", "versao", "ambiente", "escopo", "saida"):
        inicio.add_argument("--" + campo, required=True)
    lote = acoes.add_parser("registrar", help="Incorporar evidências em um novo arquivo")
    lote.add_argument("plano")
    lote.add_argument("lote")
    lote.add_argument("--saida", required=True)
    rel = acoes.add_parser("relatorio", help="Calcular resultados e gerar painel HTML opcional")
    rel.add_argument("plano")
    rel.add_argument("--html")
    rel.add_argument("--resumo", help="Novo arquivo JSON com métricas por área")
    comp = acoes.add_parser("comparar", help="Comparar resultados da mesma aplicação")
    comp.add_argument("antes")
    comp.add_argument("depois")
    comp.add_argument("--saida")
    comp.add_argument("--html")
    return cli.parse_args(argv)


def main(argv=None):
    args = argumentos(argv)
    for nome, ext in (("saida", ".json"), ("html", ".html"), ("resumo", ".json")):
        destino = getattr(args, nome, None)
        if destino:
            caminho = Path(destino)
            exigir(caminho.suffix.lower() == ext and caminho.parent.is_dir(),
                   f"Indique uma pasta existente e um arquivo {ext}")
            if caminho.exists() or caminho.is_symlink():
                raise FileExistsError()
    if args.acao == "inventario":
        from inventario import inventario
        print(serializar(inventario(args.raiz)))
    if args.acao in ("catalogo", "iniciar"):
        areas = sorted(set(map(int, args.areas.split(",")))) if args.areas is not None else list(AREAS)
        exigir(all(a in AREAS for a in areas), "Áreas válidas de 1 a 20")
        if args.acao == "catalogo":
            for i, r in catalogo().items():
                if area(i) in areas and (args.modo != "rapida" or r["rapida"] == "1"):
                    print(f"{i}  {AREAS[area(i)]} / {r['controle']} [{r['prioridade']}]")
                    print(f"   {r['verificacao']}\n   Evidência esperada · {r['evidencia']}")
        else:
            doc = novo(args.projeto, args.versao, args.ambiente, args.escopo, args.modo,
                       areas, ler(args.extras) if args.extras else None)
            escrever(args.saida, doc)
            print(len(doc["controles"]), "controles planejados. Nenhum teste executado.")
    if args.acao == "registrar":
        doc = registrar(ler(args.plano), ler(args.lote))
        escrever(args.saida, doc)
        print(serializar(avaliar(doc)["contagem"]))
    if args.acao == "relatorio":
        doc = ler(args.plano)
        m = avaliar(doc)
        if args.html:
            escrever(args.html, painel(doc))
        if args.resumo:
            escrever(args.resumo, m)
        print(serializar({k: v for k, v in m.items() if k != "areas"}))
    if args.acao == "comparar":
        antes, depois = ler(args.antes), ler(args.depois)
        dif = comparar(antes, depois)
        if args.html:
            escrever(args.html, comparativo(antes, depois, dif))
        if args.saida:
            escrever(args.saida, dif)
        print(serializar(dif))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except FileExistsError:
        sys.exit("O destino já existe. Use outro nome para preservar o histórico.")
    except OSError:
        sys.exit("Verifique a existência dos arquivos, a pasta de destino e as permissões.")
    except (KeyError, TypeError, AttributeError, IndexError):
        sys.exit("Formato inválido. Revise o JSON e os campos no guia de registros.")
    except ValueError as exc:
        sys.exit(f"Dados inválidos. {exc}")
