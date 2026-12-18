# Registros, notas e comparação

Use uma pasta privada para cada auditoria. Mantenha planos e resultados fora do site, da raiz pública, do repositório da skill e do histórico Git compartilhado. Trabalhe com referências curtas a evidências autorizadas. Remova nomes, contas, documentos, e-mails, URLs com parâmetros, tokens e dados de clientes antes de registrar. Os comandos abaixo usam Python 3.10+ padrão. Substitua `CAMINHO` pelo diretório da skill e `PROJETO` pelo código autorizado. Execute a partir da pasta privada, em UTF-8.

## Plano inicial

```sh
python -B "CAMINHO/scripts/auditar.py" inventario "PROJETO"
python -B "CAMINHO/scripts/auditar.py" catalogo --areas 1,2,4
python -B "CAMINHO/scripts/auditar.py" iniciar --projeto Loja --versao rev01 --ambiente local --escopo "Assinatura com provedor simulado" --modo completa --saida 01-plano.json
```

O inventário informa indícios de tecnologia. O plano inicia sem conclusões. O modo `rapida` seleciona 40 itens, `completa` e `pre-publicacao` selecionam 320. Use `--areas 1,2,4` para restringir qualquer modo. A leitura prévia de um subconjunto com `catalogo` não restringe o plano.

Com `--extras regras.json`, acrescente casos próprios da aplicação. Use um código de área incluída, ponto, X e dois ou três dígitos. Mantenha IDs estáveis entre versões. Exemplo de lista independente do catálogo base.

```json
[
  {"id":"04.X01","controle":"Benefício por convite","verificacao":"No vencimento simulado, a conta convidada perde só o benefício derivado.","evidencia":"Teste com convite e plano pessoal simultâneos","prioridade":"alta"}
]
```

## Registro por lotes

Crie um arquivo com uma lista JSON de observações por área. Cada entrada representa a situação completa atual do controle. A prioridade é a do catálogo, a menos que substituída com justificativa. Use `critica` para impacto intolerável como perda irreversível, acesso privilegiado indevido ou duplicação financeira grave. Use `alta` para quebra relevante da proteção ou jornada essencial, `media` para prejuízo limitado e reversível e `baixa` para ajuste menor. Esforço P indica mudança localizada, M envolve componentes relacionados e G pede coordenação, migração ou alteração estrutural. Indique `responsavel` por função e `prazo` quando definidos. Não invente prazo.

| Status | Campos além de id e status |
|---|---|
| passa | evidencia com referência e resultado observado |
| falha | evidencia, impacto, acao, esforco |
| parcial | os quatro da falha e motivo da lacuna |
| pendente | motivo da ausência de teste ou acesso |
| na | motivo verificável da inaplicabilidade |

Exemplo fictício de `lote.json`. Substitua cada observação pela medição real.

```json
[
  {"id":"04.01","status":"passa","evidencia":"Teste contrato_preco na revisão rev01. Os dois pedidos sintéticos conservaram o preço da tabela e a moeda."},
  {"id":"04.02","status":"falha","evidencia":"Teste pedido_repetido. Duas baixas no simulador para um pedido.","impacto":"Pode contabilizar a mesma venda duas vezes.","acao":"Usar chave única por pedido e cobrir a repetição no teste.","esforco":"M","responsavel":"Equipe de pagamentos"},
  {"id":"05.16","status":"pendente","motivo":"A telemetria de entrega do fornecedor não foi disponibilizada."},
  {"id":"20.01","status":"na","motivo":"Produto sem recursos de IA conforme inventário de serviços e arquitetura."}
]
```

```sh
python -B "CAMINHO/scripts/auditar.py" registrar 01-plano.json lote.json --saida 02-avaliacao.json
python -B "CAMINHO/scripts/auditar.py" relatorio 02-avaliacao.json --html painel.html --resumo metricas.json
```

O utilitário recusa sobrescrever arquivos. Prossiga a partir do último JSON de avaliação, nunca do resumo. Registre cada ID uma vez por lote. O histórico é local, sem assinatura digital. Guarde a cadeia de versões com controle de acesso. Cada evento registra o horário UTC de entrada. Indique a data da observação se ela for diferente. Um ID com várias observações deve refletir o pior resultado aplicável ainda em aberto. Detalhe diferenças por papel, tela ou integração na evidência.

## Correções e reteste

No mesmo ciclo, acrescente novo lote ao anterior. Enquanto a correção não tiver sido validada, preserve o achado. Para indicar mudança executada, registre `correcao` e `reversao`. Exija `reteste` ao resolver um achado. Inclua o método, a revisão e o resultado obtido. A correção em outro ambiente precisa de plano próprio.

```json
[
  {"id":"04.02","status":"passa","evidencia":"pedido_repetido no simulador, um lançamento por pedido.","correcao":"Gravação única por pedido no adaptador local.","reversao":"Restaurar a versão anterior do adaptador em ambiente isolado.","reteste":"Repetição e pedido novo testados na cópia local. Uma baixa para cada pedido."}
]
```

```sh
python -B "CAMINHO/scripts/auditar.py" registrar 02-avaliacao.json reteste.json --saida 03-reteste.json
python -B "CAMINHO/scripts/auditar.py" comparar 02-avaliacao.json 03-reteste.json --saida diferencas.json --html comparacao.html
```

Para outra versão, inicie plano novo, com os mesmos IDs e regras quando couber, faça nova medição e compare os dois registros. Só classifique resolução de falha anterior se existir reteste. Alterações de prioridade, ambiente, escopo ou critério exigem leitura contextual. Itens omitidos, pendentes ou reclassificados não demonstram resolução. O comparador indica candidatos a regressão. Confirme a equivalência antes de concluir.

## Cálculo e limites

- Cobertura conclusiva = 100 × (aprovados + falhas) / (total − não aplicáveis). Parciais e pendentes continuam no denominador. Sem aplicáveis, não há nota ou cobertura.
- Só há nota quando todos os itens aplicáveis do recorte têm conclusão. A nota é 10 × soma dos pesos aprovados / soma dos pesos aplicáveis. Pesos de 8, 4, 2 e 1 correspondem às quatro prioridades em ordem decrescente. Reporte separadamente o alcance da amostra. Para uma avaliação rápida a nota é exclusiva da amostra.
- O painel separa pontos parciais de falhas e ordena ações por risco e depois esforço. Uma falha ou parcial de prioridade crítica ou alta bloqueia a recomendação. Escopo reduzido, critérios faltantes, amostra rápida ou catálogo antigo tornam a avaliação inconclusiva na ausência de bloqueio. O modo de pré-publicação exige revisar também os demais riscos.
- Verifique se o plano realmente representa a aplicação. Uma conclusão local não comprova a configuração do ambiente publicado. A ferramenta valida o formato, não a autenticidade das evidências. Não acrescente aprovações em massa para gerar uma nota.
- Para ler os resultados sem Python, use o HTML autônomo. Para integrar com outras rotinas, use o resumo JSON e leia `decisao` e `bloqueios`. Sucesso do comando significa que o relatório foi calculado.
