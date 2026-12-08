# -*- coding: utf-8 -*-
"""O ferramentas_edicao no SAP 3.0 (decisão do chefe da DGEO de 2026-12-03).

O plugin entra no SAP como o SAP Operador (login próprio, token, novo login no
401) e lê as camadas da carta SÓ pelo provedor `dsgversioning`, pelo repasse
`/api/versionamento/servico` do SAP: sem banco e sem GeoPackage.

- `sessao.py`: login, token e novo login (`SessaoSap`), e a sessão do SAP
  Operador reaproveitada quando ele já está conectado ao mesmo servidor.
- `provedor.py`: o módulo que REGISTROU o provedor no QGIS (o do SAP Operador,
  quando ele carregou primeiro) e a conexão registrada nele.
- `fonte.py`: o bloco `fonte` do JSON de edição, o repositório lido (o clone da
  atividade em execução ou a base só leitura), o modelo, as camadas e o grid.
- `folha.py`: a moldura da folha densificada e o filtro de camada por expressão.
- `camadas.py`: `tabelaDaCamada`, o nome da tabela de qualquer camada.
- `loginDialog.py`: a janela de login no SAP.
- `integracao.py`: a entrada do SAP Operador (2.6.0), "Gerar carta" e
  "Ferramentas de edição" na atividade de Edição, com o contrato versionado.

O código do provedor é a cópia em `modules/versionamento/` (manifesto SHA-256,
`.dev/copiar_versionamento.py`).
"""
