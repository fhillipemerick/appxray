# Rastreabilidade dos 35 fundamentos

Use este índice para localizar as verificações centrais. O mesmo controle pode participar de mais de um fundamento. Não some duplicatas nem trate o catálogo como certificação de um padrão.

| Nº | Fundamento | Controles principais |
|---|---|---|
| 01 | Identidade verificada no servidor | 01.01, 01.04 |
| 02 | Chaves privadas fora do cliente | 03.01, 03.03 |
| 03 | Banco protegido | 02.01, 02.07, 02.16 |
| 04 | HTTPS obrigatório | 14.01, 14.06, 14.07 |
| 05 | Verificação segura de senhas | 01.06 |
| 06 | Validação no servidor | 01.08, 11.02 |
| 07 | Tratamento de conteúdo e prevenção de XSS | 01.09, 14.02 |
| 08 | Monitoramento de atividade suspeita | 16.02, 16.10 |
| 09 | Administração protegida | 01.02, 01.03 |
| 10 | Consultas parametrizadas | 02.02 |
| 11 | Configuração de ambiente | 03.02, 14.08 |
| 12 | Limites de uso | 01.12, 19.11 |
| 13 | CORS conforme o cliente | 01.11 |
| 14 | Cabeçalhos de segurança | 14.02, 14.07 |
| 15 | Proteção da sessão | 01.04, 01.05 |
| 16 | Prevenção de CSRF | 01.10 |
| 17 | Recuperação com prazo e uso único | 01.07, 05.11 |
| 18 | Limites de envio e acesso a arquivos | 01.13, 02.08 |
| 19 | Preços, pagamentos e direitos | 04.01, 04.02, 04.03, 04.15 |
| 20 | Depuração desativada em produção | 14.03, 03.08 |
| 21 | Atualizações de segurança | 13.05, 13.06, 13.07 |
| 22 | Remoção de pacotes sem uso | 13.09 |
| 23 | Revisão de arquivos distribuídos | 14.05, 03.09 |
| 24 | Histórico do Git e segredos | 03.04 |
| 25 | Revogação e substituição de chaves | 03.05, 03.06 |
| 26 | Revisão de riscos e controles | 01.16, 14.16 e plano completo |
| 27 | Teste, relatório, correção e reteste | 11.15, 11.16, 12.02 e registro de eventos |
| A1 | Perfis, equipes e direitos derivados | 02.01, 02.04, 02.08 |
| A2 | Segundo fator, recuperação e sessões administrativas | 01.03, 01.04, 01.15 |
| A3 | Autenticidade, ordem, repetição e conciliação | 05.02, 05.05, 05.09, 04.16 |
| A4 | Unicidade de vaga e publicação sincronizada | 02.03, 02.09, 02.14 |
| A5 | Auditoria de ações administrativas | 16.01, 16.09 |
| A6 | Privacidade, retenção e divulgação | 17.01, 17.04, 17.10, 17.11 |
| A7 | Backup, recuperação e incidentes | 15.01, 15.10, 15.14, 16.13 |
| A8 | Controle da publicação | 03.14, 13.14, 14.04, 14.15 |

## Fontes por assunto

Confirme a edição aplicável, o fornecedor e a tecnologia antes de emitir uma afirmação dependente de versão. Registre as referências realmente utilizadas. Compare requisitos específicos quando o usuário solicitar alinhamento formal.

- Para requisitos de segurança web e móvel, consulte [OWASP ASVS](https://asvs.owasp.org/), [MASVS](https://mas.owasp.org/MASVS/) e [API Security](https://owasp.org/www-project-api-security/).
- Para permissões e autenticação, veja [autorização](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [sessões](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) e [gestão de segredos](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html).
- Para regras de negócio, veja as recomendações da OWASP sobre [pagamentos](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) e [agentes de IA](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html).
- Para processo e regressão, use [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) e [OWASP SAMM](https://owaspsamm.org/model/verification/requirements-driven-testing/).
- Para experiência, use [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [avaliação WAI](https://www.w3.org/WAI/test-evaluate/) e [Core Web Vitals](https://web.dev/articles/vitals).
- Para tratamento de dados no Brasil, confira o [texto da LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm) e encaminhe dúvidas jurídicas ao responsável.
