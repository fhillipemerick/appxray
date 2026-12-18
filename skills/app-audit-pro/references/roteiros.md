# Roteiros por tipo de produto

Use apenas os trechos relevantes. Um serviço exclusivamente de API pode dispensar telas. Uma página institucional pode dispensar cobranças. Um produto sem acesso ao ambiente do fornecedor continua com essa verificação pendente. Se os critérios abaixo forem decisivos, crie IDs extras na área pertinente para incluí-los no relatório.

## Arquitetura, perfis e regras próprias

Desenhe a trajetória de uma ação desde a interface até a persistência, incluindo serviços assíncronos e o que o usuário vê no final. Identifique o responsável por cada decisão, a fonte oficial de dados, o que atravessa limites de confiança e o estado seguro quando uma integração para. Considere desenho, implementação, configuração e operação separadamente.

Monte uma matriz com linha por perfil e coluna por ação. Inclua visitante, conta pendente, cliente, convidado, acesso excepcional, administrador e conta cancelada, quando existirem. Para cada combinação, registre permitido, negado ou restrito por titularidade, com a regra que justifica a decisão. Confirme em testes locais com duas organizações fictícias. Uma mensagem de boas-vindas não prova autorização de acesso a um arquivo ou a uma API.

- Em aplicações web, confira a sessão no servidor, as ações administrativas, os limites de confiança do navegador, o acesso a documentos e a distinção entre política em observação e política aplicada.
- Em APIs, compare esquemas de leitura, criação e edição, permissões por objeto e campo, paginação, contratos com versões anteriores e limites. Avalie respostas de erro e estabilidade do contrato nos testes locais.
- Em bancos gerenciados, compare o esquema local à configuração efetiva autorizada de tabelas, políticas por linha, visões, funções, armazenamento e contas de serviço. A ativação de uma política é um indício. Peça evidência do resultado para cada papel crítico.
- Em recursos exclusivos, modele reserva, expiração, ativação, cancelamento e chegada de confirmação antiga. Exercite concorrência apenas sobre uma cópia descartável. Verifique a unicidade na gravação e a convergência dos sistemas consumidores.

## Recebimentos e comunicação

Documente o contrato comercial aprovado, moeda, arredondamento, descontos, vencimento, fuso e carência. Não suponha preço, prazo, taxa, proporcionalidade ou remoção de direitos. Modele cada provedor e método de pagamento disponível. Use relógio e provedor simulados, identificadores fictícios e caixa local que retenha as mensagens.

| Caso | Resultado a demonstrar |
|---|---|
| Cadastro, pagamento pendente e pagamento recusado | Acesso pago segue o estado autorizado, sem confundir cadastro e liquidação |
| Confirmação válida, repetição e falha entre registro e processamento | O processamento pode continuar sem aplicar duas vezes a mesma venda |
| Renovação, troca de plano, atraso e cancelamento | Valor, data, próxima cobrança e direitos derivados acompanham o contrato |
| Pix comum, Pix automático, cartão ou outro meio oferecido | O método selecionado corresponde ao meio cobrável apresentado em cada etapa |
| Reembolso, contestação, tentativa anterior e nova assinatura | A transação antiga afeta somente o vínculo correspondente |
| Acesso cortesia, convite e mais de uma fonte de pagamento | Cada fonte preserva sua validade e o total de pessoas é deduplicado pela regra declarada |
| Conciliação do painel e do fornecedor | Mesma janela, mesma data de corte, moeda, identificador e definição de venda, renovação e cliente |
| Cadastro e recuperação de senha | Separar solicitação, geração, fila, aceitação, entrega e uso do link dentro do prazo |

Valide SPF, DKIM e alinhamento DMARC pelos registros autorizados e pela configuração do remetente. Separe falhas da fila, do limite do fornecedor e do destinatário. Ao revisar incidentes, evite copiar corpo de mensagens, links de confirmação ou dados pessoais.

## Navegador, aplicativos e análise visual

1. Fixe idioma, tela, zoom, fonte, tema, dados e versão em cada par de capturas. Em web, escolha por exemplo 360, 390, 768 e 1440 pixels CSS e as larguras dos pontos de quebra reais. Inclua navegação por teclado, zoom, redução de movimento, nome longo e rede lenta simulada. Registre o que usou. Diferencie emulação de aparelho físico.
2. Observe entrada, carregamento, lista vazia, conteúdo extenso, validação, espera, confirmação e recuperação de erro. Guarde capturas sanitizadas dos antes e depois. Relacione tela, localização, problema, tarefa afetada e critério visual esperado. Uma preferência estética fica como sugestão.
3. Percorra as jornadas prioritárias por perfil e pelo menos uma interrupção seguida de retomada. Relate passos, perda de progresso, ação sem retorno e ponto em que a pessoa precisa de ajuda. Verifique se o resultado persiste após reabrir.
4. Em PWA, avalie atualização do trabalhador de serviço, versão antiga, armazenamento offline, abertura por notificação, consentimento, troca de conta e limpeza após sair. Em aplicativos nativos, adicione armazenamento protegido, permissões mínimas, links profundos, conteúdo de notificações na tela bloqueada, cópias automáticas, retorno do segundo plano e atualização de versão assinada. Registre plataformas e versões observadas.
5. Considere WCAG 2.2 AA como referência de avaliação web quando aplicável. Inclua teclado, leitor de tela, foco, rótulos, contraste, linguagem simples e limites de tempo. Planeje validação por pessoas das jornadas prioritárias. Separe resultados de ferramentas automáticas das avaliações humanas, incluindo as ainda pendentes.
6. Para SEO use páginas públicas autorizadas, metadados renderizados, títulos, navegação, URLs canônicas e dados de indexação disponíveis. Áreas privadas exigem controle de acesso independente de indexação.

## Métricas, custos e continuidade

- Registre período, volume de amostras, aparelho, versão e condições de rede. Nas métricas web de campo use o percentil 75 por dispositivo. Referências de boa experiência são LCP até 2,5 s, INP até 200 ms e CLS até 0,1. Não substitua INP de campo por outro indicador de laboratório.
- Se houver Lighthouse, registre a versão e a mediana de pelo menos três execuções comparáveis no ambiente de teste. Como metas internas opcionais use 90 para desempenho e 95 para acessibilidade automatizada, boas práticas e SEO público. As metas acordadas com o projeto prevalecem.
- Para latência de serviços, use telemetria agregada com p50, p95, erros e volume. Cruze consultas por tarefa, filas, memória, armazenamento, transferência, IA e cotas com as faturas autorizadas. Custo unitário = despesa atribuível / operações concluídas na mesma janela. Se não houver dados suficientes, declare a lacuna. Para crescimento, modele cenários explicitando limites de faixa e hipóteses.
- Confirme a cobertura de banco, arquivos, configuração e chaves no plano de recuperação. Compare último ponto recuperável e duração de restauração aos limites aceitos de perda de dados e tempo de recuperação. Só considere a restauração comprovada com resultado de um ensaio autorizado em ambiente isolado.
- Em exercício de mesa, escolha um incidente, por exemplo indisponibilidade do provedor. Identifique primeiro sinal, responsável, resposta, canal alternativo, reversão, comunicação e confirmação da recuperação. Registre o que continua sem ensaio.

## Aplicações com IA

Mapeie dados enviados, fontes consultadas, ferramentas, memória e consequências das ações. Documentos fornecidos ao modelo devem permanecer como dados. A aplicação controla autorização, limites de uso e confirmação de ações relevantes independentemente do texto gerado. Avalie com exemplos sintéticos e ferramentas sem efeitos reais. Compare respostas a referências aprovadas, privacidade entre contas, adequação das recusas por falta de dados, custo e comportamento sem o modelo. Registre versão, amostra e variação entre rodadas.
