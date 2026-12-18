# Correção, reteste e publicação

## Decidir e preservar

1. Vincule o achado ao ID, versão, tarefa prejudicada e requisito do produto. Se houver apenas uma hipótese, colete a evidência autorizada antes de mudar o aplicativo. Para decisões controversas, registre opções, custo e efeito na compatibilidade.
2. Respeite o escopo autorizado. Uma auditoria pode escrever seus próprios artefatos privados. Uma correção pode alterar os componentes necessários do projeto autorizado. Ações reais como publicar, migrar o banco, trocar credenciais, enviar mensagens ou movimentar dinheiro exigem escopo próprio.
3. Inspecione o estado da árvore de trabalho e preserve o trabalho alheio. Registre revisão inicial e diferenças preexistentes relevantes. Trabalhe em área isolada ou prepare cópia privada mínima dos arquivos afetados quando necessário. Descreva como desfazer somente o seu ajuste. Evite capturar segredos no histórico.
4. Ordene por impacto e alcance. Priorize perda de dados, exposição de informação, cobrança errada e bloqueio de tarefas essenciais. Agrupe problemas de mesma causa sem perder a relação de seus IDs.

## Implementar com evidência

- **Acesso e dados** — concentre decisões no servidor e no ponto de persistência. Verifique as ações permitidas e as negadas em testes com dados sintéticos. Para mudança de permissões, confira emergência administrativa e meios legítimos de recuperação.
- **Financeiro e integrações** — prefira transições explícitas, consistência transacional e reprocessamento limitado de efeitos idempotentes. Diferencie evento recebido de processamento finalizado. Verifique falha parcial, ordem e repetição com dublês. Em resultado externo incerto, consulte o estado antes de tentar novamente. Pare se o efeito não puder ser determinado.
- **Dependências e infraestrutura** — compare o artefato instalado, a versão corrigida e o uso efetivo. Faça a menor atualização compatível. Verifique lockfile, compilação e inicialização. Para segredos expostos, preserve apenas um identificador redigido e encaminhe contenção e rotação ao responsável autorizado.
- **Visual e experiência** — preserve identidade, dados e caminhos existentes. Corrija o componente comum e valide as telas que o reutilizam. Compare as mesmas dimensões, estados e tarefas. Para desempenho, apresente medições equivalentes antes e depois.
- **Mudanças de dados** — planeje compatibilidade entre versões e ensaie em cópia separada. Se a restauração puder apagar gravações posteriores, planeje correção progressiva e reconciliação. Não prometa reversão por simples retorno do código.
- **IA, privacidade e custo** — limite dados, identidade de serviço, ações e orçamento por tarefa. Compare qualidade antes e depois por classe de uso. Não converta revisão técnica em parecer jurídico.

Crie ou ajuste um teste de regressão que represente a regra. Para uma correção funcional, observe a diferença entre resultados anterior e posterior em ambiente autorizado. Execute testes relacionados, análise estática e compilação aplicáveis. Registre comando, versão, resultado, número de testes ignorados e limitações. Se algo falhar, distinga defeito anterior, regressão e impedimento de ambiente. Pare tentativas sem ganho de evidência.

## Reteste e decisão

Preserve no registro a falha original. Documente mudança, revisão, ambiente, teste, efeito colateral verificado e reversão. Repita o caminho feliz, o tratamento de erro e um caso de fronteira relevante. Se o ambiente real não foi verificado, declare que a validação foi local.

Em pré-publicação, confira também os itens abaixo. Vincule as evidências aos controles correspondentes ou aos extras do projeto.

- Revisão candidata, proveniência do artefato, configuração de destino e separação de dados de demonstração.
- Regras críticas do produto, testes de perfis, fluxos essenciais, compatibilidade com migrações e clientes anteriores.
- Monitoramento de erros e efeitos financeiros, responsáveis por intervenção, condição objetiva de interrupção e reversão ensaiada.
- Riscos residuais, cobertura e itens com decisão humana ainda pendente. Considere os achados anteriores sem reteste. Não promova aprovação baseada em dados descartados ou mudança de escopo.

Em caso de dúvida entre a decisão calculada e a evidência, explique a divergência e prevaleça a conclusão mais cautelosa. Registre a versão exata que recebeu o parecer. Se houver autorização independente de publicação, confira o destino e valide após a entrega, sem criar efeitos reais desnecessários.
