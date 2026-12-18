# AppXRay

**O raio-X do seu aplicativo.**

Com o AppXRay, o Codex avalia sites, aplicativos, PWAs e APIs, implementa as correções que você autorizar e verifica se elas funcionaram. Tudo em português do Brasil.

**320 critérios** · **20 áreas** · **40 itens na amostra rápida** · **6 modos** · **Relatório HTML local**

Comece com uma tarefa que importa para seu produto. Por exemplo, uma loja precisa permitir que o cliente retome uma compra interrompida sem gerar uma segunda cobrança. A skill ajuda o Codex a encontrar a regra, examinar as evidências, testar os estados em ambiente isolado e propor ou implementar ajustes. A avaliação mostra o que funcionou, o que falhou e o que ainda precisa de verificação.

## Instalação

Cole este pedido em uma conversa no Codex com o instalador de skills.

> Use $skill-installer para instalar a skill de https://github.com/fhillipemerick/appxray/tree/main/skills/appxray

Ou baixe o repositório e copie somente a pasta [skills/appxray](skills/appxray) para a pasta de skills pessoais. Para uma instalação padrão, o arquivo principal deve ficar em `~/.codex/skills/appxray/SKILL.md`. Se usar `CODEX_HOME`, coloque a pasta em `$CODEX_HOME/skills`. Preserve cópias anteriores se estiver atualizando. Abra uma nova sessão e, se necessário, reinicie o Codex.

O inventário, o registro de resultados e o relatório usam **Python 3.10+**, apenas com a biblioteca padrão. As verificações do projeto podem precisar de navegador, ferramentas da aplicação, contas de teste e acesso autorizado às configurações. Sem esses recursos a skill identifica as limitações e permite registrar a avaliação manualmente.

## Primeira auditoria

Abra o projeto no Codex e use um dos pedidos abaixo.

| Modo | Exemplo |
|---|---|
| Rápida | `$appxray Faça uma auditoria rápida desta versão. Mostre os riscos prioritários e gere o painel HTML sem alterar o projeto.` |
| Completa | `$appxray Audite as 20 áreas, incluindo regras próprias do negócio. Registre as evidências disponíveis e o que ficou pendente.` |
| Correção | `$appxray Corrija localmente o achado 05.09 do relatório anexado. Preserve os dados e crie testes de regressão. Não publique.` |
| Reteste | `$appxray Reteste as correções da versão atual e valide também os fluxos relacionados.` |
| Pré-publicação | `$appxray Avalie a versão candidata e indique o que impede a publicação.` |
| Comparação | `$appxray Compare as duas avaliações anexadas. Separe correções comprovadas, regressões e mudanças de escopo.` |

## O que está incluído

| Catálogo | Áreas |
|---|---|
| [Acesso e dados](skills/appxray/references/base.tsv) | 01 Segurança · 02 Banco de dados · 03 Credenciais |
| [Serviços](skills/appxray/references/servicos.tsv) | 04 Pagamentos · 05 Integrações · 18 SEO · 19 Escalabilidade e custos · 20 IA |
| [Experiência](skills/appxray/references/produto.tsv) | 06 Desempenho · 07 Responsividade · 08 Design · 09 Experiência do usuário · 10 Acessibilidade · 11 Funcionamento |
| [Operação](skills/appxray/references/operacao.tsv) | 12 Código · 13 Dependências · 14 Infraestrutura · 15 Backup e recuperação · 16 Monitoramento · 17 Privacidade |

Cada verificação tem um identificador, uma condição a avaliar, uma evidência esperada e uma prioridade inicial. É possível acrescentar regras próprias por produto, comparar revisões e manter o histórico de correções. Consulte os [35 fundamentos](skills/appxray/references/fundamentos.md), os [roteiros de avaliação](skills/appxray/references/roteiros.md) e o [guia de registros e notas](skills/appxray/references/registros.md).

## Uso dos utilitários

Na raiz deste repositório, liste os critérios de pagamentos e integrações e execute os testes internos com exemplos fictícios.

```sh
python -B skills/appxray/scripts/auditar.py catalogo --areas 4,5 --modo rapida
python -B -m unittest discover -s tests -v
```

O comando `inventario` identifica indícios locais de tecnologia sem iniciar o aplicativo. O comando `iniciar` cria um plano inteiramente pendente. O Codex conduz a análise e os testes com os recursos disponíveis. Os demais utilitários validam os registros, comparam medições e geram um painel autônomo que abre no navegador sem acessar serviços externos.

## Como interpretar

A cobertura mostra a proporção de critérios aplicáveis com uma conclusão. A nota fica em aberto enquanto houver verificações parciais ou pendentes. Um risco crítico ou alto em aberto bloqueia a recomendação de publicação. Uma nota de amostra vale somente para o recorte avaliado.

Use apenas em projetos autorizados. Mantenha relatórios, capturas e evidências privadas fora do repositório. Use dados sintéticos e provedores simulados nos testes. A skill não garante ausência de falhas, não concede certificação e não substitui validação humana de acessibilidade ou análise jurídica.
