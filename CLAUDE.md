# CLAUDE.md - Ferramentas de Edição

## Overview

Plugin QGIS para edição e geração de cartas topográficas e ortoimagens seguindo normas cartográficas brasileiras. Desenvolvido pelo 1º CGEO (Exército Brasileiro).

- **Versão atual:** 2.7.9 (dois modos de exportação, banco e SAP 3.0; a entrada do SAP Operador; a Carta Ortoimagem lê a EDGV Topo 2.0 desde a 2.5.1 e tem padrão único de classes, sem classe complementar, desde a 2.7.0: `ConfigDefaults.orthoClasses`)
- **QGIS mínimo:** 4.0 (Qt6)
- **Repositório:** https://github.com/dsgoficial/ferramentas_edicao
- **Branches vivas:** `sap3` (esta, o plugin do SAP 3.0, 2.5.x) e `qgis4` (a produção do SAP 2.3.5, 2.3.x). A `master` é legada: não recebe trabalho. A `sap3` substitui a `qgis4` no lançamento do SAP 3.0; até lá as duas convivem. Confira por `git ls-remote --heads origin`.

## Estrutura do Projeto

```
ferramentas_edicao/
├── __init__.py              # Entry point (classFactory)
├── editionPlugin.py         # Classe principal do plugin
├── standalone.py            # Modo CLI
├── config/                  # Configurações e defaults
├── controllers/             # Orquestração (mapBuilderController)
├── factories/               # Singletons e builders de mapas
├── interfaces/              # Interfaces (IComponent, IMapBuilder)
├── modules/
│   ├── expressionFunctions/ # Extensões de expressões QGIS
│   ├── gridGenerator/       # Grades UTM e Lat/Lon
│   ├── labelTools/          # Posicionamento de rótulos
│   ├── mapBuilder/          # Componentes de composição (20+)
│   ├── processings/         # 52 algoritmos Processing
│   ├── tools/               # Ferramentas de toolbar (25+)
│   └── qrcode/              # Geração QR code
├── resources/               # Diálogos e UI
└── Help/                    # Sistema de ajuda HTML
```

## Convenções de Código

- **Classes:** PascalCase (`MapBuilderController`)
- **Funções/métodos:** camelCase (`buildElevationDiagram()`)
- **Métodos privados:** prefixo underscore (`_setupUI()`)
- **Constantes:** UPPER_CASE
- **Formatação:** Black (v22.6.0)
- **Idioma do código:** inglês para nomes de classes/funções, português para strings de UI

## Padrões Arquiteturais

- **Singleton:** CompositionSingleton, ConnectionSingleton, ExporterSingleton
- **Dois modos de exportação (2.5.0, decisão do chefe da DGEO de 2026-12-05):** o diálogo "Exportar produtos" tem duas abas, e a pasta de saída, as opções e "Gerar cartas" valem para a aberta.
  - **Modo banco** (aba "Arquivos JSON (banco)", o modo da branch qgis4): JSON de edição em ARQUIVO com o bloco `banco`, usuário e senha do banco nos campos do diálogo (só em memória) ou em `-l/-s` e `FERRAMENTAS_EDICAO_DB_USER`/`FERRAMENTAS_EDICAO_DB_PASSWORD`. O `ConnectionSingleton` monta a `QgsDataSourceUri`, o `DbFactory` do DsgTools testa a credencial e confere a versão do banco (import tardio em `getAbstractDb`), e o `getLayersFromDB` despacha a URI para o `getLayersFromPostgres` (filtro SQL `st_relate`). Arquivo com o bloco `fonte` é recusado (`jsonStructure.validate_arquivo`).
  - **Modo SAP 3.0** (aba "Produtos do SAP 3.0", `modules/sap/abaProdutos.py`; `--sap --uuid/--lote` no standalone): sem arquivo e sem editar o JSON no plugin. Login no SAP (`sessao.py`, cliente `ferramentas_edicao`, ou a sessão do SAP Operador), projeto, lote e folhas por `modules/sap/produtos.py` (`/acompanhamento/projetos`, `/acompanhamento/lotes`, `/metadados/json_edicao/lote/:id/folhas`, `/metadados/json_edicao/produto/:uuid`), o JSON de cada folha em memória e validado com `origem=ORIGEM_SAP` (bloco `fonte`, `banco` recusado). As camadas vêm do provedor `dsgversioning` (`provedor.py` registra a conexão no módulo DONO), do clone da atividade em execução quando o dado de produção é o da fonte e a UT cobre a folha, senão da base só leitura (`fonte.escolherRepositorio`), recortadas pela moldura densificada (`folha.py`). Folha que falha fica no relatório do fim (`MapBuildController.relatorioSap`) e não derruba as outras. O modo é para operador e gerente da produção (403 vira essa frase).
  - **Segundo plano** (`modules/sap/tarefa.py`): o login, as listas da aba e cada pedido do lote (o JSON da folha, a atividade em execução, o modelo da base, o grid numérico na folha) rodam numa `QgsTask`; só o `finished`, na linha principal, mexe em widget. O run do modo SAP é um gerador de `Pedido` (`_passosDaExportacao` e `_exportarFolha`): no QGIS a `ConducaoEmSegundoPlano` o conduz com janela de progresso e "Cancelar" e o run volta na hora; sem interface, `executarNaLinha` roda os mesmos passos e o run devolve o relatório. A montagem da carta e o PDF ficam na linha principal (o layout do QGIS exige), entre um pedido e outro. Cancelar descarta o pedido em voo e marca a folha em curso e as que faltam como canceladas no relatório.
  - Os algoritmos casam camada com tabela por `camadas.tabelaDaCamada`, que serve à camada do PostGIS e à do `dsgversioning`.
- **Entrada do SAP Operador (2.6.0, decisão do chefe da DGEO de 2026-12-07):** "Gerar carta" e "Ferramentas de edição" no painel da atividade de Edição do Operador chamam `EditionPlugin.abrirCartaDaAtividade(sessao, lote, folhas)` e `mostrarFerramentasDeEdicao()`, com a versão do contrato em `INTEGRACAO_SAP_OPERADOR` (contrato e conferências em `modules/sap/integracao.py`). O Operador nunca importa este pacote: acha o plugin em `qgis.utils.plugins`. "Gerar carta" reaproveita a aba (`AbaProdutosSap.preselecionar`) e não exporta sem a confirmação do operador. Mudança incompatível no contrato sobe `VERSAO_CONTRATO` e a versão mínima que o Operador cobra.
- `modules/versionamento/` é CÓPIA do módulo do SAP Operador: não edite aqui; recopie por `python .dev/copiar_versionamento.py` e confira por `python tests/versionamento/conferir_copia_versionamento.py`.
- **Factory:** MapBuilder factories para cada tipo de produto
- **Strategy:** Builders diferentes (TopoMapBuilder, OrthoMapBuilder, OmMapBuilder)
- **Composition:** Componentes implementam IComponent (build(), updateComposition())
- **Configuração via JSON:** Definições de produto em `modules/mapBuilder/resources/products/`

## Dependências

- **QGIS API** (qgis.core, qgis.gui, qgis.PyQt)
- **DsgTools** (plugin obrigatório - AlgRunner, LayerHandler; `DbFactory` no modo banco)
- **SAP 3.0** (modo SAP: servidor com o repasse `/api/versionamento/servico` e as rotas de produtos) e `requests`
- **Python stdlib** (json, os, pathlib, dataclasses, abc)

## Comandos Úteis

```bash
# Pre-commit hooks
pre-commit run --all-files

# Formatar código
black .
```

## Produtos Suportados

| Produto | Versão | Diretório |
|---------|--------|-----------|
| Carta Topográfica | 2.0 (EDGV Topo 2.0) | `modules/mapBuilder/resources/products/topoMap/2_0/` |
| Carta Ortoimagem | 3.0 (EDGV Topo 2.0 com o corte carta-orto do SAP 3.0) | `modules/mapBuilder/resources/products/orthoMap/3_0/` |
| Carta OM | 1.0 | `modules/mapBuilder/resources/products/omMap/1_0/` |

## Notas Importantes

- Testes: `ferramentas_edicao_cli/tests` (unittest, sem QGIS) e as provas em `tests/sap/` (`prova_fonte_sap.py`, `prova_dois_modos.py`, `prova_integracao_operador.py`), scripts que rodam no `python-qgis.bat` do QGIS 4 offscreen contra o servidor falso do SAP Operador e saem com código 1 na falha; `tests/prova_sobreposicao_simbolos.py` roda o "Verifica Sobreposição de Símbolos" pelo provedor, com as camadas do banco de edição em memória; `tests/prova_elemento_viario.py` roda o "Copiar feições para elemento viário" pelo provedor, sobre um GeoPackage com o CHECK do banco; `tests/prova_rotacao_edificacoes.py` roda o "Definir rotação de edificações" pelo provedor, com camadas de memória em EPSG:4674
- Sem CI/CD configurado
- Recursos incluem limites municipais IBGE 2025, estilos QML, templates QPT
- O plugin é instalado diretamente no diretório de plugins do QGIS
