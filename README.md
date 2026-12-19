# AppXRay

**O raio-X do seu aplicativo.**

O AppXRay é uma skill de auditoria para **Codex e Claude**. Avalie sites, aplicativos, PWAs e APIs, priorize melhorias com base nas evidências e verifique se as correções funcionaram. Tudo em português do Brasil.

**320 critérios** · **20 áreas** · **40 itens na amostra rápida** · **6 modos** · **Relatório HTML local**

Comece com uma tarefa que importa para seu produto. Por exemplo, uma loja precisa permitir que o cliente retome uma compra interrompida sem gerar uma segunda cobrança. A skill orienta a revisão das regras, das evidências e dos testes em ambiente isolado. A avaliação mostra o que funcionou, o que falhou e o que ainda precisa de verificação.

## Instalação

### Codex

Cole este pedido em uma conversa no Codex com o instalador de skills.

> Use $skill-installer para instalar a skill de https://github.com/fhillipemerick/appxray/tree/main/skills/appxray

Ou baixe o repositório e copie somente a pasta [skills/appxray](skills/appxray) para a pasta de skills pessoais. Para uma instalação padrão, o arquivo principal deve ficar em `~/.codex/skills/appxray/SKILL.md`. Se usar `CODEX_HOME`, coloque a pasta em `$CODEX_HOME/skills`. Preserve cópias anteriores se estiver atualizando. Abra uma nova sessão e, se necessário, reinicie o Codex.

### Claude Code

1. [Baixe o repositório](https://github.com/fhillipemerick/appxray/archive/refs/heads/main.zip) e extraia a pasta.
2. Copie [`skills/appxray`](skills/appxray) para `~/.claude/skills/appxray` para uso pessoal ou para `.claude/skills/appxray` na raiz do projeto.
3. Abra o projeto no Claude Code e execute `/appxray` seguido do pedido.

[Instalação de skills no Claude Code](https://code.claude.com/docs/en/skills).

### Claude no navegador

1. Extraia o ZIP do repositório e compacte somente a pasta [`skills/appxray`](skills/appxray). O novo ZIP deve ter `appxray/SKILL.md` e as pastas `references` e `scripts` dentro de `appxray/`.
2. Ative a execução de código e a criação de arquivos nas configurações do Claude.
3. Importe o ZIP no menu de skills. Em seguida, envie os arquivos relevantes do seu projeto e peça ao Claude para usar o AppXRay.

[Importação de skills no Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

O AppXRay foi testado no Codex. A estrutura do pacote segue o formato de skills do Claude e os scripts foram validados localmente. O teste de uma auditoria dentro do Claude ainda está pendente.

### Requisitos para gerar o relatório

O inventário, o registro de resultados e o relatório usam **Python 3.10+**, apenas com a biblioteca padrão. As verificações do projeto podem precisar de navegador, ferramentas da aplicação, contas de teste e acesso autorizado às configurações. Sem esses recursos a skill identifica as limitações e permite registrar a avaliação manualmente.

## Primeira auditoria

Abra o projeto no Codex ou no Claude Code e use um dos pedidos abaixo. No Claude Code, use `/appxray` como comando. No navegador, comece com “Use a skill AppXRay” seguido do pedido.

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

O comando `inventario` identifica indícios locais de tecnologia sem iniciar o aplicativo. O comando `iniciar` cria um plano inteiramente pendente. A análise e os testes usam os recursos disponíveis no ambiente. Os demais utilitários validam os registros, comparam medições e geram um painel autônomo que abre no navegador sem acessar serviços externos.

## Como interpretar

A cobertura mostra a proporção de critérios aplicáveis com uma conclusão. A nota fica em aberto enquanto houver verificações parciais ou pendentes. Um risco crítico ou alto em aberto bloqueia a recomendação de publicação. Uma nota de amostra vale somente para o recorte avaliado.

Use apenas em projetos autorizados. Mantenha relatórios, capturas e evidências privadas fora do repositório. Use dados sintéticos e provedores simulados nos testes. A skill não garante ausência de falhas, não concede certificação e não substitui validação humana de acessibilidade ou análise jurídica.
