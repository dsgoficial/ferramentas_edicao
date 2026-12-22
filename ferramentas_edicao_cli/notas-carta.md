# Notas da exportação de carta (o que o código não diz)

Aqui fica só o **porquê**: regra de domínio, invariante e consequência. O **quê**
(produtos aceitos, argumentos do `standalone.py`, chaves do json por produto, nome do
arquivo de saída) sai do próprio código em tempo de execução, pelo comando `contract`, e
por isso não se repete aqui:

```
python ferramentas_edicao_cli.py contract
python ferramentas_edicao_cli.py contract --produto "Carta Topográfica"
```

## Por que validar antes

Uma exportação sobe o QGIS, conecta no banco de edição e renderiza uma folha A1 a 300
dpi: minutos por folha, horas num lote. Quase todo motivo de a folha ser pulada
(chave obrigatória faltando, MDE inexistente, `-t` que não casa com o json) é decidível
em milissegundos, lendo só o json. É isso que `validate` faz, e o que `export` faz antes
de gastar a operação cara.

## Armadilhas verificadas no código

- **`.env` na raiz do plugin liga o `debugMode`** (`controllers/mapBuilderController.py`):
  o run pula a validação do json e **não escreve PDF nem GeoTIFF**, só gera QPT. O lote
  roda inteiro e não entrega nada. O `export` bloqueia quando acha o arquivo.
- **A mensagem final do plugin vale só pelo último json do lote.** Quem diz o que saiu é
  o disco, folha a folha: o `export` confere cada arquivo previsto depois do run.
- **Faltar uma lista obrigatória inteira** (um json sem `fases`, por exemplo) levanta
  `KeyError` dentro do próprio relator de erro do plugin, no lugar da mensagem. Por isso
  a validação local usa `.get` e diz qual chave falta.
- **`licenca_produto` fora das aceitas recusa a folha.** É opcional, mas quando vem tem
  de ser um dos valores de `jsonStructure.LICENCAS_ACEITAS`, comparado exatamente (um
  espaço a mais recusa): o plugin recusa nos dois modos (`validate_licenca`), porque
  qualquer outro valor cairia no quadro de direitos padrão e sairia com a licença errada
  na folha. Por isso é **erro** aqui também.
- **`caminho_mde` é resolvido como está ESCRITO** (`os.path.exists` na string literal).
  UNC com UMA barra (`\servidor\...` em vez de `\\servidor\...`) não resolve, e o plugin
  espera 5 s antes de desistir. Espaço no caminho também reprova.
- **Duas folhas podem escrever o mesmo arquivo.** O nome de saída vem do MI (ou do INOM,
  ou do `nome`), não do nome do json: dois json da mesma folha se sobrescrevem em
  silêncio. O `export` bloqueia antes.

## PDF e GeoTIFF: a regra é do produto, e o GeoTIFF sai do PDF

Desde a 2.3.23 o `-et`/`--tiff` não renderiza o layout de novo: converte o PDF exportado
por GDAL (`gdal_translate` no DPI do PDF, `gdalwarp` para EPSG:4674, compressão). Antes,
o `exportToImage` re-renderizava a folha A1 inteira, e na topográfica já se viu 2 h de CPU
e ~10 GB de RAM sem o `.tif` materializar. O `-etwg` exporta um PDF temporário sem grid e
converte do mesmo jeito.

| Produto | PDF (folha inteira em imagem) | GeoTIFF |
|---|---|---|
| Topográfica e Topográfica Militar | 600 dpi, sem perda (Flate) | 600 dpi, DEFLATE, PREDICTOR 1, tiles de 512 |
| Ortoimagem, Ortoimagem Militar e SARP | 300 dpi, JPEG | 300 dpi, JPEG/YCbCr |

O `dpi` do json não vale mais para a exportação (decisão do chefe da DGEO de 2026-12-16).

## Credenciais

O `standalone.py` recebe usuário e senha do banco por argumento (`-l`/`-s`), e argumento
fica visível na lista de processos e no histórico do shell. Prefira as variáveis
`FERRAMENTAS_EDICAO_DB_USER` e `FERRAMENTAS_EDICAO_DB_PASSWORD`: o `export` as usa quando
`--login`/`--senha` não vêm, e a senha nunca é impressa (o comando do `--dry-run` sai
mascarado).

No modo SAP 3.0 (`export --sap`, plugin 2.5.0) o login do SAP não vai na linha de comando:
o standalone lê `FERRAMENTAS_EDICAO_SAP_USER` e `FERRAMENTAS_EDICAO_SAP_PASSWORD` (ou
`FERRAMENTAS_EDICAO_SAP_TOKEN`), herdadas pelo processo, ou pede no prompt com a senha sem
eco. Sem interface, o modo SAP lê a base versionada só leitura, e o repasse do SAP só deixa
o gerente ler a base.

## Pré-condições que só o run descobre

Não dá para checar sem banco nem QGIS, mas custam a folha inteira quando falham:

- **grid numérico gerado** (a camada `edicao_grid_numerico_p` não pode estar vazia, salvo na
  1:2.000, em que só o km cheio leva número e a folha pode não ter nenhum);
- **geometrias válidas** (`ST_IsValid`) nas classes do diagrama de elevação
  (`cobter_massa_dagua_a`, `elemnat_*`): uma inválida aborta a folha;
- **MDE e imagens intersectando a moldura** (o plugin só compara os extents depois de
  carregar as camadas);
- **modelagem do banco compatível com o produto** (banco de orto para carta ortoimagem).
