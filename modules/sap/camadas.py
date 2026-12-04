# -*- coding: utf-8 -*-
"""O nome da tabela de uma camada, ponto único para os algoritmos do plugin.

O código casava camada com tabela por `layer.dataProvider().uri().table()`,
que só responde no PostGIS. A camada `dsgversioning` responde pelo endereço
(`provider.make_uri` grava `table`), e a de memória, a de arquivo e a camada
com o endereço antigo do versionamento (service=...&repo=...&dataset=...) não
têm `table`: o `uri().table()` devolvia '' e a camada sumia do casamento sem
erro. Aqui, sem tabela no endereço, vale o nome da camada (o construtor da
carta nomeia cada camada pela tabela).
"""

PROVEDOR_VERSIONAMENTO = "dsgversioning"


def tabelaDaCamada(layer):
    """Nome da tabela de `layer`: o do endereço quando há, senão `layer.name()`."""
    if layer is None:
        return ""
    tabela = ""
    try:
        tipo = layer.providerType()
    except (AttributeError, RuntimeError):
        tipo = ""
    if tipo == PROVEDOR_VERSIONAMENTO:
        from ..versionamento.provider import parse_uri

        try:
            tabela = parse_uri(layer.source()).get("table") or ""
        except ValueError:
            tabela = ""
        # O endereço antigo nomeia a tabela pelo dataset (`schema.tabela`).
        tabela = tabela.rsplit(".", 1)[-1]
    if not tabela:
        try:
            provedor = layer.dataProvider()
            tabela = provedor.uri().table() if provedor is not None else ""
        except (AttributeError, RuntimeError):
            tabela = ""
    if not tabela:
        try:
            tabela = layer.name()
        except (AttributeError, RuntimeError):
            tabela = ""
    return tabela or ""
