"""Peças da ferramenta de conflito do versionamento (obra F1 a F4, dezembro de 2026).

- `nucleo`: regras sem widget (tipo de conflito, rótulos dos lados, data em
  Brasília, o descarte da edição do outro, o sentido de linha, a diferença de
  vértices e a validação do resultado antes de gravar).
- `mapa`: o que se desenha nos mapas (sobrepor com transparência, cortina,
  vértices, setas de sentido), a edição do resultado numa camada temporária
  ("Editar no mapa") e a camada "Presença no bloco".
- `dialogo`: a tela de resolução (`ConflictDialog`, reexportada por `painel`).
- `atividade`: a prévia antes de finalizar e o aviso de divergência com o bloco.

Sem import do pacote do plugin (só relativo): o diretório `versionamento`
inteiro é copiado igual para o SAP Gerente (`.dev/copiar_versionamento.py`).
"""
