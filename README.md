Plugin de Edição no QGIS

- Versões >= 2.0.0 serão voltadas para o QGIS 4.0., a versão master do repositório continuará recebendo suporte até que a migração para QGIS 4.0 seja concluída.

- [Versão 1.2.70 - Última versão de uso das modelagens Topo 1.3 e Orto 2.4](https://github.com/dsgoficial/ferramentas_edicao/releases/tag/v1.2.70)

## Exportar produtos: dois modos (2.5.0)

- **Arquivos JSON (banco):** o JSON de edição em arquivo, com o bloco `banco`, e o usuário e a senha do banco digitados na janela (a senha fica só em memória). Sem interface: `standalone.py ... -l USUARIO -j <json>` com a senha na variável `FERRAMENTAS_EDICAO_DB_PASSWORD` (o `-s` ainda é aceito, mas deixa a senha na lista de processos; a CLI nunca o usa).
- **Produtos do SAP 3.0:** sem arquivo. Entre no SAP (ou use a sessão do SAP Operador), escolha projeto e lote, marque as folhas e gere as cartas. O JSON de cada folha vem do SAP e não se edita no plugin; a folha da sua atividade em execução sai do clone dela, as outras da base. O relatório do fim diz, folha a folha, se saiu e de onde foi lida. Os pedidos ao SAP rodam em segundo plano: a janela não trava enquanto o SAP responde, e a exportação mostra o progresso folha a folha com "Cancelar" (a folha em curso e as que faltam saem no relatório como canceladas). É para operador e gerente da produção. Sem interface: `standalone.py ... --sap <servidor> --lote <id>` (ou `--uuid <uuid ...>`), com o login do SAP em `FERRAMENTAS_EDICAO_SAP_USER` e `FERRAMENTAS_EDICAO_SAP_PASSWORD` ou no prompt.

JSON em arquivo com o bloco `fonte` é recusado: esse bloco só vem do SAP 3.0, pela aba "Produtos do SAP 3.0".
