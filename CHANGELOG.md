# CHANGELOG

## 2.7.9

- Copiar feições para elemento viário: barragem, dique, corte e aterro (601, 602, 701 e 702) marcados na via ou na ferrovia não vão mais para a camada de elemento viário, que não os aceita. Um só deles fazia o banco recusar a gravação inteira, e nem as pontes boas se salvavam. O registro da ferramenta diz quantos trechos ficaram de fora, quais e por quê. A obra de material terra (23), que o elemento viário também não aceita, vai com o material a ser preenchido (9999), com aviso.
- Copiar feições para elemento viário: rodar de novo não duplica mais as linhas. A linha que já existe nunca é mudada nem apagada, para não perder a edição do operador. O trecho com linha de geometria igual está pronto. O trecho que tem uma linha a até 10 m, porque a via ou a linha mudou de geometria, não é copiado, e o registro diz qual é, para o operador decidir. Também saem no registro a linha com tipo diferente do trecho e a linha sem trecho marcado embaixo.

## 2.7.8

- A cota mais baixa da folha volta a sair no diagrama de elevação, em todas as escalas, por decisão do chefe da DGEO em 2026-12-22. Desde setembro de 2022 ela nunca saía: a distância até a mais alta era medida em grau e comparada com um limite em outra unidade. Agora as duas estão em metro, e a mais baixa só fica de fora quando está a até 0,5 mm da carta da mais alta.

## 2.7.7

- O GeoTIFF sem grid sai no mesmo pixel do GeoTIFF da folha. Saía cerca de 3% mais fino, porque o gdalwarp tirava a resolução do recorte. O canto noroeste não muda, e o sudeste fica a menos de meio pixel do canto da folha, porque o lado dela não é múltiplo do pixel.
- O GeoTIFF sem grid sai sem o filete preto na borda: o traço da moldura, que caía metade para dentro do recorte, não entra mais nele. A máscara dos rótulos segue impedindo que eles saiam da moldura, mas não pinta o pixel da borda de branco.
- A declinação magnética sai arredondada ao minuto. Era truncada: -14,1655° dava -14° 9', e passa a -14° 10'. O arredondamento sobe ao grau (59,6' vira o grau seguinte), e a convergência meridiana não sai mais com 60".
- Ortoimagem 1:250.000 (civil e militar): o orthoMap_250.qpt trazia no diagrama de elevação os rótulos de uma carta antiga (Mais Alto, Alto, Médio, Baixo, 800, 690 e 590) e duas grades, que saíam por cima das que o plugin monta. Saíram da folha modelo. As outras escalas não tinham o defeito.

## 2.7.6

Correção na Carta Topográfica, por decisão do chefe da DGEO em 2026-12-22:
- O nome de escarpa, falésia, talude e falha (elemnat_elemento_fisiografico_l) passa a sair, seguindo a linha, na letra da ET-RDG 1.6.10 (condensed, preto, 7 pt, itálico). O estilo procurava os tipos 1, 2 e 12, que não existem na Topo 2.0, e estava com os rótulos desligados. A linha segue sem símbolo, como manda a ET-RDG.
- O nome da vala (infra_vala_l) passa a sair na carta, como já aparecia na edição.

## 2.7.5

- O GeoTIFF sem grid sai sem a quadrícula e recortado na moldura. Antes saía igual ao GeoTIFF da folha: a grade era desmarcada na árvore do projeto, e o mapa da folha tem lista de camadas própria. Na SARP, que é girada, o recorte é o quadro do mapa, e o que sobra da imagem sai branco.

## 2.7.4

Correção de bug (folhas modelo 1:250.000, topográfica e ortoimagem, civil e militar):
- O texto sob o QR dizia "BDGEx Mobile". Passa a "BDGEx", como nas outras escalas. O endereço do QR não muda.

## 2.7.3

Mudança de comportamento, por decisão do chefe da DGEO em 2026-12-22:
- A Carta Ortoimagem de SARP imprime "CARTA ORTOIMAGEM DE SARP", o nome certo do produto. O "tipo_produto" do JSON segue "Carta Ortoimagem SARP".
- O QR do BDGEx abria sempre no zoom 11: a escala chega em número e a tabela de zoom tinha a chave em texto, então ela nunca valia. A tabela passa a valer, com valores novos, em que a folha inteira cabe na tela do celular: 15 na 1:2.000, 13 na 1:10.000, 12 na 1:25.000, 11 na 1:50.000, 10 na 1:100.000 e 8 na 1:250.000. Não foi conferido abrindo o BDGEx, que estava fora do ar em 2026-12-22.

## 2.7.2

Correção de bug (folhas modelo da Carta Ortoimagem, civil e militar):
- 1:25.000, 1:50.000 e 1:100.000: a legenda cobria "ESCALA 1:25.000". Com o padrão único de classes da 2.7.0 ela termina em y = 185,5 mm, e o título da escala começava em 181,5. O bloco da escala (título, barra e números) desce 5 mm, e a legenda começa 1 mm acima.
- 1:250.000: a folha modelo trazia embutida a legenda antiga (19 itens, imagens com as classes de antes da 2.7.0), que saía por baixo da que o plugin monta. Os itens saíram do orthoMap_250.qpt.
- 1:250.000 militar: "Produto exclusivo para uso militar" caía sobre "ORIENTAÇÕES PARA DOBRA". O quadro passa para y = 552, o mesmo da carta civil.

Correção de bug (créditos da carta do Rio Grande do Sul):
- "DIRETORIA DE SERVIÇO GEORÁFICO" passa a "DIRETORIA DE SERVIÇO GEOGRÁFICO" no creditsRS.qpt.

Limpeza (Carta Ortoimagem SARP), por decisão do chefe da DGEO em 2026-12-22:
- A carta sai sempre na folha grande (1190 x 900 mm), como já saía desde agosto de 2022. A segunda folha modelo (omMap2.qpt, 844 x 602 mm), que nenhum caminho do código escolhia, foi apagada com a configuração dela e a regra desligada em getOmScale.

Prova: ortoimagem 1:25.000 e 1:250.000, militar 1:250.000 e SARP exportadas antes e depois, e as folhas olhadas lado a lado.

## 2.7.1

A regra de saída da 2.3.23 da branch qgis4 passa a valer aqui: factories/exporterSingleton.py, o CLI e a prova são iguais nas duas.

Mudança de comportamento, por decisão do chefe da DGEO em 2026-12-16 (exportação do PDF e do GeoTIFF da carta):
- A regra de saída passa a ser do produto. Topográfica e Topográfica Militar: o PDF sai a 600 dpi com a imagem da folha sem perda (Flate, `LosslessImageRendering`), e o GeoTIFF a 600 dpi em DEFLATE, PREDICTOR 1, ZLEVEL 9 e blocos de 512. Ortoimagem, Ortoimagem Militar e SARP: o PDF segue a 300 dpi em JPEG, e o GeoTIFF a 300 dpi em JPEG/YCbCr. O "dpi" do json não vale mais para a exportação.
- O GeoTIFF sai da conversão do PDF exportado por GDAL (rasteriza o PDF no DPI dele, reprojeta para o EPSG:4674 e comprime), e não de uma segunda renderização do layout pelo `exportToImage`, que na topográfica arrastava horas e passava de 10 GB de RAM. O GeoTIFF sem grid sai de um PDF temporário sem grid, convertido do mesmo jeito e apagado depois. A reprojeção lê o CRS de origem da georreferência do PDF.
- Por quê, medido em exportação real (2833-1-NE do Iguaçu e militar de Porto Alegre 1:10.000): o JPEG da topográfica a 300 dpi erra mais de 8 níveis em 3,6% dos pixels e deixa halo na curva, e a 300 dpi a diagonal sai em degraus no plotter; a 600 dpi sem perda o PDF tem 43 MB (era 37 em JPEG a 300) e o pico de memória fica em 3,2 GB. Na ortoimagem, sem perda triplica o tamanho sem ganho visível. No GeoTIFF de traço, o PREDICTOR 2 gasta de 15 a 20% a mais que o 1, e o LZW de 30 a 70% a mais que o DEFLATE.
- O .aux.xml que o GDAL do QGIS deixava ao lado do PDF (só com o INTERLEAVE) é apagado.
- No modo de depuração (.env na raiz) o GeoTIFF também é pulado, como o aviso do controlador já dizia.
- CLI: sai o aviso de que o `--tiff` na topográfica arrasta horas; `notas-carta.md` com a tabela da regra.

Prova (sobre a saída real de uma exportação):
- tests/prova_exportacao_raster.py: confere a imagem do PDF (filtro e pixels contra a página no DPI do produto), o GeoTIFF (compressão, a tag 317 do preditor, bloco, três bandas, EPSG:4674 e tamanho no DPI) e a pasta sem temporário nem .aux.xml. Reprova a saída da 2.3.22 (PDF da topográfica em JPEG a 300 dpi e sem o GeoTIFF na regra).

## 2.7.0

A Carta Ortoimagem (produto 3.0, pasta orthoMap/3_0) passa a ter padrão único de classes, amarrado à EDGV Topo 2.0: acabam as classes complementares (decisão do chefe da DGEO de 2026-12-07, levada ao plugin em 2026-12-12). Vale também para a Carta Ortoimagem Militar, que usa o mesmo construtor e a mesma legenda. O SAP 3.0 3.61.0 deixa de mandar classes_complementares e exige esta versão.

Mudança de comportamento (Carta Ortoimagem e Carta Ortoimagem Militar):
- Toda folha desenha e legenda o mesmo conjunto de classes (ConfigDefaults.orthoClasses), que junta as antigas obrigatórias e opcionais. Antes, as opcionais (curva de nível, pista de pouso, energia, extração mineral, elemento de infraestrutura, elemento hidrográfico, topônimo fisiográfico, ilha, limite especial e limite legal) só entravam quando o JSON as listava em classes_complementares, e a folha sem a lista saía sem elas.
- O limite legal é a linha llp_limite_legal_l, que entra sempre. Ela só entrava quando o JSON pedia llp_unidade_federacao_a, classe que não existe na Topo 2.0 e servia só de gatilho; a legenda "limite_legal" passa a ser indexada por llp_limite_legal_l no mapClassToLegend.json, nas quatro escalas.
- As camadas auxiliares do mapa (símbolo da torre de energia, rótulo da cota mestra e linha das áreas especiais) entram sempre, na ordem do camadas.json (ConfigDefaults.orthoAuxiliaryLayers).
- A chave classes_complementares do JSON é aceita e ignorada, com aviso no log da exportação. Ela saiu do schema (config/jsonStructure.py) e da tradução dos nomes da EDGV Orto 3.0 (orthoLegacyClassAliases, apagado). O validate da ferramentas_edicao_cli acusa a chave como aviso.
- Formulário "Criar Arquivo JSON": sai o campo "Classes Complementares". A ajuda do campo de versão deixa de chamar a versão do produto de "orto 3.0": as duas cartas leem a EDGV Topo 2.0.

## 2.6.1

Junta numa versão os consertos da 2.3.21 e a mudança da 2.3.22 da branch qgis4: o verifySymbolOverlap.py, o defineBuildingRotation.py, o borderLabelLine.py, o modules/utmEpsg.py, a ajuda dos dois algoritmos e as três provas são iguais nas duas.

Correção de bug ("Verifica Sobreposição de Símbolos", verifysymboloverlap), banco em coordenadas geográficas:
- A lista de exceções (via com massa d'água, via com drenagem, drenagem com drenagem e as demais) comparava as camadas de entrada, mas os pares a verificar saem das cópias reprojetadas para o EPSG:3857: no banco geográfico nenhuma exceção valia, e a via com a drenagem a menos de uma faixa de símbolo dava flag. As exceções passam a comparar as camadas processadas.
- A cópia reprojetada saía com o nome "output" (o da saída do processing) e com o estilo padrão: as flags vinham com "output" em camada_1 e camada_2, as regras por nome de camada (caixa d'água, torre de energia, ponto cotado suprimido) não valiam, e o tamanho do símbolo medido era o do marcador padrão de 2 mm, não o do estilo da carta. A cópia passa a levar o nome e o estilo da camada de entrada.
- O aviso de reprojeção saía duas vezes; sai uma.

Correção de bug ("Verifica Sobreposição de Símbolos"), id inteiro:
- Com o atributo id inteiro, montar o id da flag (id1 + "_" + id2) dava TypeError, o par de camadas inteiro caía no except com só uma linha de log, e nenhuma flag daquele par saía. O id da flag passa a ser montado em texto.
- O descarte da feição consigo mesma e do par já visto comparava o atributo id também entre camadas diferentes: com id inteiro, a feição 1 de uma camada e a 1 da outra eram tomadas pela mesma, e o par (1, 2) escondia o (2, 1). O par passa a se identificar pelo id interno de cada camada preparada, e o descarte do simétrico só vale dentro da mesma camada. Com id uuid nada muda.
- No cancelamento, o cálculo das faixas de símbolo devolvia nada e o passo seguinte quebrava (AttributeError) em vez de encerrar; passa a encerrar a camada e seguir para o cancelamento.

Correção de bug ("Rótulo Fronteira" e "Insere Rótulo de Fronteira"), banco em coordenadas geográficas:
- O lado do rótulo saía do segmento mais próximo pelo closestSegmentWithContext com o épsilon padrão, que zera a distância de todo segmento a menos de 1e-4 grau (cerca de 11 m): perto de uma dobra do limite, o clique a menos de 11 m dos dois segmentos ficava com o primeiro, e o rótulo saía do lado trocado. A sonda do processing também cai nesse alcance quando o afastamento em metros passa abaixo de 11 m (o padrão de 4,5 mm na escala 1:2.000 dá 9 m). O épsilon passa a 0.

Correção de bug ("Definir rotação de edificações", definebuildingrotation), banco em coordenadas geográficas:
- A tolerância em metros virava grau pelo fator fixo do EPSG:3857 (111.319 m por grau) e era medida em grau: a leste e a oeste ela encolhia com o cosseno da latitude, e a tolerância padrão de 50 m valia 48,1 m a -15,8 e 42,0 m a -33. A distância passa a ser medida em metros no elipsoide da camada, e a via mais próxima também se escolhe em metros (a -33, a via a 30 m a oeste perdia para a de 34 m ao sul). O ângulo gravado não muda.

Mudança de convenção, por decisão do chefe da DGEO em 2026-12-08 ("Definir rotação de edificações", definebuildingrotation), banco em coordenadas geográficas:
- O simb_rot era o azimute no plano lat/long, onde o leste-oeste encolhe pelo cosseno da latitude, e a carta é desenhada no UTM SIRGAS 2000 do fuso da folha: o símbolo da edificação saía torto na carta em até 0,3 grau a -2, 1,7 grau a -15,8 e 6,4 grau a -33 (na borda do fuso), zero só nas vias norte-sul e leste-oeste no meridiano central. O ângulo passa a ser medido nesse UTM, com o fuso e o hemisfério da longitude e da latitude da edificação, pela mesma tabela do getEpsg que a exportação aplica ao INOM (a folha de 1:1.000.000 tem os 6 graus do fuso e começa no equador, então a edificação cai no fuso do INOM da sua folha). Rodar o algoritmo de novo regrava o simb_rot das edificações do banco geográfico; no banco projetado nada muda.
- modules/utmEpsg.py: a tabela fuso e hemisfério para EPSG, igual à do getEpsg (a prova confere as duas, fuso a fuso).
- Ajuda HTML do algoritmo com a convenção e a tolerância em metros (dizia graus no banco geográfico e dava 0,0001 de exemplo).

Mudança de comportamento, por decisão do chefe da DGEO em 2026-12-08 ("Verifica Sobreposição de Símbolos", verifysymboloverlap), banco em coordenadas geográficas:
- As camadas eram reprojetadas para o EPSG:3857, cuja unidade vale sec(latitude) metros de projeção por metro de terreno (1,19 a -33): dois símbolos que se sobrepõem na carta ficavam separados, e a área mínima era medida inflada. Passam a ser reprojetadas para o UTM SIRGAS 2000 da carta (o fuso do centro da moldura, pela mesma tabela), e as flags saem nesse UTM. O workflow do DSGTools carrega a camada de flag pelo nome, decide "com flags" pela contagem de feições e a guarda em GeoJSON com o CRS dela, então aceita a flag em qualquer CRS; o SAP Operador instalado no perfil do QGIS 4 não lê camada de flag.
- Ajuda HTML do algoritmo com a medida no plano da carta e o CRS das flags.

Provas (QGIS 4 sem interface, plugin pelo provedor), contra a 2.6.0:
- tests/prova_sobreposicao_simbolos.py: 20 casos; reprova a 2.6.0 em 11 (os seis geográficos, os quatro de id inteiro e o cancelamento).
- tests/prova_lado_rotulo_fronteira.py (nova): 12 casos; reprova a 2.6.0 em 4 (as dobras a -15,8 e a -33).
- tests/prova_rotacao_edificacoes.py: 235 conferências no ângulo da carta e a tabela de EPSG contra o getEpsg; reprova a 2.6.0 em 192 e na tabela.

## 2.6.0

Novas funcionalidades:
- Entrada do SAP Operador (decisão do chefe da DGEO de 2026-12-07, "Botão na atividade"): na atividade de Edição em execução, o painel do SAP Operador 4.6.0 ganha "Gerar carta" e "Ferramentas de edição", que chamam este plugin instalado, com a sessão do Operador. A Ferramentas continua plugin separado, e o Operador nunca a importa: lê o contrato pelo objeto do plugin no QGIS (`INTEGRACAO_SAP_OPERADOR = 1`, `abrirCartaDaAtividade(sessao, lote, folhas, parent=None)` e `mostrarFerramentasDeEdicao(parent=None)`, que devolvem `{ok, mensagem, avisado}`; contrato em `modules/sap/integracao.py`).
- "Gerar carta" abre o diálogo "Exportar produtos" na aba "Produtos do SAP 3.0" com a sessão do Operador (o token é lido dele a cada pedido, e o 401 refaz o login dele), relê projetos e lotes, escolhe o projeto e o lote da atividade e marca as folhas da unidade de trabalho (as do `metadado_edicao` do pacote, pelo `uuid_versao`), desmarcando as outras. Nada se exporta sem o operador escolher a pasta de saída e confirmar em "Gerar cartas". A aba diz quantas folhas marcou e lista a folha da atividade que não está na lista do lote; lote fora da lista de lotes do usuário deixa a escolha à mão, com o motivo. A folha que a UT cobre sai do clone da atividade; a outra, da base, como na 2.5.0.
- "Ferramentas de edição" mostra a barra do plugin, expandida, sem ativar ferramenta nem rodar rotina, e diz na barra de mensagens quantas camadas `edicao_` o projeto tem (sem nenhuma, pede "Carregar Camadas" antes).

Mudança de comportamento (modo SAP 3.0):
- A sessão do SAP Operador sem conexão no provedor `dsgversioning` (o Operador ainda não abriu camada da atividade), ou com a conexão de um login anterior deste plugin, passa a registrar a conexão com o token e o novo login do Operador. Antes a carta caía em "Sem conexão com o versionamento do SAP". A conexão que o próprio Operador registrou continua intocada.

Correção de bug (modo banco):
- A Carta Ortoimagem sobre um banco EDGV Topo 2.0 era recusada ("O tipo de produto em exportação não corresponde ao produto com a modelagem de banco de dados adequada"): a 2.5.1 trocou a conferência só no modo SAP, e o modo banco seguia exigindo "orto" no `edgvversion` do banco. Agora os dois modos aceitam a carta ortoimagem só sobre a Topo 2.0 (`validateProductTypeAgainstDatabaseMetadata`, com o teste `ferramentas_edicao_cli/tests/test_modo_banco_orto.py`).

## 2.5.3

O mesmo conserto da 2.3.20 da branch qgis4 (o defineBuildingRotation.py é igual nas duas).

Correção de bug ("Definir rotação de edificações", definebuildingrotation):
- No banco em EPSG:4674, a edificação a menos de cerca de 11 m da via gravava simb_rot 180, qualquer que fosse a direção da via. O ponto da via mais próximo vinha do QgsGeometryUtils.closestPoint, que trata como ponto sobre o segmento toda distância ao quadrado até 1e-8 (o épsilon padrão do QGIS) e devolve a própria edificação; em graus isso é 1e-4 grau, cerca de 11 m, e o azimute da edificação até ela mesma dava 0. O ponto mais próximo passa a sair do closestSegmentWithContext sem épsilon, e a rotação volta a ser a normal da via apontando para a edificação em qualquer distância dentro da tolerância.
- A edificação sobre a via (a menos de 1 mm) também gravava 180: passa a receber a normal do segmento mais próximo.
- A edificação a 12 m ou mais da via, e a fora da tolerância, saem como antes.
- tests/prova_rotacao_edificacoes.py: o algoritmo de verdade, pelo provedor, no QGIS 4 sem interface, com camadas de memória em EPSG:4674 como o banco, vias a 0, 45, 90 e 135 graus a -15,8, -33 e -2 de latitude e edificações de 0 a 60 m; reprova o código da 2.5.2 em 59 das 132 conferências.

## 2.5.2

O mesmo conserto da 2.3.19 da branch qgis4 (o verifySymbolOverlap.py é igual nas duas).

Correção de bug ("Verifica Sobreposição de Símbolos", verifysymboloverlap):
- A carta sem nenhuma sobreposição de símbolo, a rodada limpa, terminava em erro (TypeError) em vez de sair com zero flags: o filtro final devolvia nada quando não havia flag, e o algoritmo iterava esse nada. O mesmo no cancelamento.
- Com a moldura (o modelo sempre a passa), qualquer sobreposição que não tocasse a moldura derrubava o algoritmo (RuntimeError "Set changed size during iteration"), porque o filtro removia a flag do conjunto que percorria. A flag fora da moldura passa a ser descartada, e a que toca a moldura fica, como a regra já pretendia.
- A camada de moldura sem feição descartaria todas as flags (o dissolve dela devolve uma geometria nula, que nada intersecta): passa a não filtrar, como a moldura ausente.
- Sem nenhuma camada de entrada, o algoritmo devolvia None, e o processing recusava o resultado; passa a devolver a saída vazia.
- tests/prova_sobreposicao_simbolos.py: o algoritmo de verdade, pelo provedor, no QGIS 4 sem interface, com as 26 camadas do banco de edição em memória, moldura e escala 1:25.000; reprova o código da 2.5.1 em cinco dos seis casos.

## 2.5.1

A Carta Ortoimagem (produto 3.0, pasta orthoMap/3_0) passa a ser editada num banco EDGV Topo 2.0, o mesmo modelo da topográfica: a EDGV Orto 3.0 deixou de existir (decisão do chefe da DGEO de 2026-12-07). O banco da carta é a Topo 2.0 cortada pelo SAP 3.0 com o mapa conversao_pg-edgv-topo20_pg-edgv-topo20-carta-orto.json do repositório de modelagens. A pasta orthoMap/3_0 segue: "3.0" é a versão do produto que o SAP 3.0 manda em versao_produto, não a do modelo.

Mudança de comportamento (Carta Ortoimagem):
- Classes da Orto 3.0 trocadas pelas da Topo 2.0, com o tipo escolhendo o símbolo: llp_terra_indigena_a, llp_unidade_conservacao_a e llp_area_pub_militar_a viram llp_limite_especial_a (terra indígena 2, unidade de conservação 5 e 24 a 35, área militar 36, e entram o território quilombola 3 e o assentamento rural 4); edicao_terra_indigena_l, edicao_unidade_conservacao_l e edicao_area_pub_militar_l viram edicao_limite_especial_l, com um símbolo por tipo; llp_aglomerado_rural_p (tipos 5 a 7) e llp_nome_local_p (tipo 8) viram tipos de llp_localidade_p, que rotula também a aldeia indígena (9) e a comunidade quilombola (10). O bairro (11) segue fora.
- Saem do produto o terreno sujeito a inundação e o obstáculo vertical, com os estilos, a legenda e as máscaras deles.
- classes_complementares com os nomes da Orto 3.0 (o catálogo "Padrão DSG" do SAP 3.0 ainda os manda) são traduzidas para a classe da Topo 2.0 (orthoLegacyClassAliases em config/configDefaults.py).
- Legenda: llp_limite_especial_a imprime área militar, terra indígena, unidade de conservação, território quilombola e assentamento rural; llp_localidade_p imprime também aglomerado rural e nome local.
- "Configura Sobreposição de Linhas Carta Orto": um par só, llp_limite_especial_a para edicao_limite_especial_l, dissolvido por tipo e nome, com o tipo copiado para a linha.
- "Altera Atributos Carta Orto": a drenagem sem nome e a via que não é federal nem estadual, que o corte do produto traz só por carregarem limite, ficam com visivel = 2 e não se desenham nem contam na sobreposição; antes a rotina forçava visivel = 1. A estação de energia nuclear (410) e de biomassa (411) ganham texto.
- Ferramenta de rótulo aproximado: a Carta Ortoimagem usa as mesmas camadas da topográfica (llp_limite_legal_l e edicao_limite_especial_l).
- Modo SAP: a conferência do modelo aceita a Carta Ortoimagem sobre a EDGV Topo 2.0 e recusa a que vem de base com outra modelagem; antes recusava a Topo 2.0 e exigia "orto" no nome do modelo.

Correção de bug (Carta Ortoimagem, achados conferindo cada estilo contra o master file da Topo 2.0):
- llp_limite_legal_l filtrava por visivel, que a Topo 2.0 não tem nessa classe: nenhum limite internacional (tipo 1) ou estadual (tipo 2) se desenhava.
- cobter_massa_dagua_a filtrava por apresentar_simbologia, que a Topo 2.0 não tem: nenhuma massa d'água se desenhava. Passa a ter um símbolo só, o que a rotina de preparo já escolhia.
- elemnat_ponto_cotado_p e edicao_texto_generico_l liam justificativa_txt para a âncora do rótulo: passam a ler ancora_horizontal, como a topográfica, e o texto genérico fica à esquerda.
- Diagrama de elevação: os rótulos e o renderizador liam rotular_carta_mini e simbolizar_carta_mini, que não existem; a drenagem oculta (visivel = 2) deixa de entrar no diagrama.
- A estação de energia filtrava só os tipos 405 a 409 e 498; entram 410 e 411.

## 2.5.0

Absorve a 2.4.0, que não foi publicada: a leitura pelo SAP 3.0 passa a ser um dos dois modos, e o modo banco da 2.3.x volta (decisão do chefe da DGEO de 2026-12-05).

Mudança de comportamento (exportação; todos os produtos com camadas vetoriais):
- Dois modos, em duas abas do diálogo "Exportar produtos". A pasta de saída, as opções de exportação e "Gerar cartas" valem para a aba aberta.
- Modo banco (aba "Arquivos JSON (banco)"), o mesmo da 2.3.x: o JSON de edição em arquivo com o bloco banco, e o usuário e a senha do banco digitados na janela (só em memória). Voltam o ConnectionSingleton, a conferência da credencial e da versão do banco pelo DbFactory do DsgTools, a leitura do PostGIS com o filtro st_relate da moldura e a conferência do grid numérico na classe inteira. JSON em arquivo com o bloco fonte é recusado com o motivo: esse bloco só vem do SAP 3.0.
- Modo SAP 3.0 (aba "Produtos do SAP 3.0"), sem arquivo de JSON: entrar no SAP (login próprio, cliente ferramentas_edicao, ou a sessão do SAP Operador conectado ao mesmo servidor; só SAP 3.x), escolher projeto e lote e marcar as folhas numa lista com busca por MI, INOM ou nome, "Marcar todas", a escala, a fase, a subfase e a situação da produção de cada folha, e um aviso com o que falta quando o JSON da folha não sai. O JSON de cada folha vem do SAP em memória e não se edita no plugin: o ajuste se faz nos metadados do SAP 3.0. O modo é para operador e gerente da produção, e o 403 do SAP diz isso.
- No modo SAP as camadas vêm da base versionada pelo provedor dsgversioning (cópia do módulo de versionamento do SAP Operador em modules/versionamento/, conferida por manifesto SHA-256), sempre só leitura: do clone da atividade em execução quando o dado de produção é o da folha e a UT da atividade cobre a folha, senão da base. O modelo da base (GET /repos/:id/model) é conferido contra fonte.modelo e contra o produto antes de montar a carta, o recorte é a moldura densificada (passo de 1e-4 grau) levada ao CRS da camada, e o grid numérico é conferido na folha.
- No modo SAP a folha que falha (sem metadado, sem grid numérico na folha, erro de leitura ou de exportação) fica no relatório do fim, com o motivo, e as outras seguem. O relatório diz de onde cada folha foi lida (o clone da atividade X ou a base).
- No QGIS o modo SAP não congela mais a janela (pendência do lançamento decidida pelo chefe da DGEO em 2026-12-05): o login, as listas de projetos, lotes e folhas da aba e, na exportação, o JSON de cada folha, a atividade em execução, o modelo da base e o grid numérico na folha são pedidos ao SAP em segundo plano, em QgsTask. A aba mostra "Lendo ..." com "Cancelar"; a janela de login, "Entrando no SAP..." com "Cancelar"; a exportação, uma janela de progresso com a folha e o passo ("Folha 2 de 5: MI ... / Lendo o JSON de edição da folha no SAP") e "Cancelar", que para no próximo passo e deixa no relatório a folha em curso e as que faltam como canceladas. Cancelar devolve a janela na hora, e a resposta que o SAP mandar depois é ignorada. A montagem e o PDF de cada carta seguem na linha principal, uma folha por vez, porque o layout do QGIS exige: a janela responde entre um passo e outro, não durante a montagem de uma carta. Um segundo "Gerar cartas" com o lote correndo avisa e não abre outro.
- No modo SAP o erro inesperado de uma folha (fora os previstos, como uma moldura que não se monta) também fica na linha dela no relatório, e as outras seguem; antes derrubava o lote.
- standalone.py: modo banco com -t, -j e -l/-s (usuário e senha do BANCO; sem eles, FERRAMENTAS_EDICAO_DB_USER e FERRAMENTAS_EDICAO_DB_PASSWORD); modo SAP com --sap [servidor] (sem valor, FERRAMENTAS_EDICAO_SAP_URL) e --uuid <uuid_versao ...> ou --lote <id>, com o login do SAP em FERRAMENTAS_EDICAO_SAP_USER e FERRAMENTAS_EDICAO_SAP_PASSWORD (ou FERRAMENTAS_EDICAO_SAP_TOKEN) ou no prompt, nunca em argumento. Sai com código 1 quando alguma folha do modo SAP não saiu.
- ferramentas_edicao_cli: export no modo banco como na 2.3.x, exceto que a senha do banco vai ao standalone pela variável FERRAMENTAS_EDICAO_DB_PASSWORD e não mais por -s na linha de comando, e export --sap --uuid/--lote no modo SAP, sem json e sem o login na linha de comando; validate recusa o json com o bloco fonte.
- Sai o algoritmo de exportação remota pelo serviço de edição (runRemoteProductExportAlgorithm), com a ajuda dele.
- O nome da tabela das rotinas de preparo vem do endereço da camada (PostGIS ou dsgversioning) e, sem ele, do nome da camada.

Mudança de comportamento (todos os produtos, exportação do PDF):
- O PDF da carta passa a sair rasterizado, a folha inteira a 300 dpi fixos (rasterizeWholeImage), com a georreferência mantida. No PDF vetorial cada leitor desenhava o traço fino do seu jeito: o PDFium (Chrome e Edge) não desenha traço mais fino que 1 pixel de tela, e na Pacaraima (0013-2-NO) a curva de nível normal de 0,1 mm saía com 0,32 mm a 96 dpi e 0,42 mm a 72 dpi, igual à mestra, enquanto o MuPDF e a impressão a mantinham em 0,1 mm. Em imagem, a carta é a mesma em qualquer leitor. O "dpi" do JSON segue valendo para o GeoTIFF exportado pelo plugin.

Correção de bug (exportação, todos os produtos, nos dois modos):
- licenca_produto não era conferida: a comparação com as licenças aceitas lia o schema em vez do JSON e só rodava para chave obrigatória, e a licença é opcional. Qualquer texto passava e a folha saía com o quadro de direitos padrão (CC-BY-SA 4.0), inclusive a que pedia CC-BY-NC-SA 4.0 com um espaço a mais. Passa a recusar a folha quando a licença vem e não é exatamente "CC-BY-SA 4.0" ou "CC-BY-NC-SA 4.0", com o valor recebido e os aceitos na mensagem, no JSON de arquivo e no que vem do SAP 3.0; ausente continua aceita. O validate da ferramentas_edicao_cli passa a tratar a licença inválida como erro, não mais como aviso.
- Formulário "Criar Arquivo JSON": a licença era texto livre e passa a lista fechada com o vazio, "CC-BY-SA 4.0" (o padrão) e "CC-BY-NC-SA 4.0"; o vazio grava o JSON sem a chave licenca_produto. A ajuda do JSON (config_json.html) dava a chave licenciamento_produto, que a exportação ignora, e licenças CC que a carta não imprime: passa a dar licenca_produto, opcional, com os dois valores aceitos.

Manutenção:
- O quadro de direitos de reprodução do "CC-BY-NC-SA 4.0" se chamava reproductionRights_CC-BY-SA_4_0.qpt, o nome da outra licença; passa a reproductionRights_CC-BY-NC-SA_4_0.qpt, com o mesmo conteúdo e a mesma escolha pela licenca_produto.

## 2.3.15

Correção de bug:
- "Definir tamanho do texto de drenagem" (sizetextriverline): o rio fundido herdava os atributos do MENOR trecho do mesmo nome, e o tamanho saía da tabela errada para o rio inteiro. A linha simples que encostava num trecho dentro de polígono levava o tamanho dele (até 16 pt), e o rio largo cujo menor trecho era linha simples caía para 9 pt. Passa a fundir e medir separado o que está dentro de polígono (situacao_em_poligono 2, 3 e 4) e o que está fora (1, nulo e 9999), e cada trecho recebe o tamanho do rio da própria regra.
- Dentro de polígono o tamanho saía só pelo comprimento, e rio fino e comprido recebia 16 pt maior que o próprio rio. Com a camada de massa d'água (parâmetro novo e opcional; sem ele, usa a cobter_massa_dagua_a do projeto), o rio acima de 9 pt cuja largura no papel não comporta mais que 9 pt desce ao maior entre a tabela de fora de polígono e o tamanho cuja altura cabe na largura (pt x 0,3528 mm). Rio largo que comporta o tamanho do comprimento não muda. Sem camada de água, fica o comportamento antigo dentro de polígono. Banco já preparado guarda o tamanho antigo em tamanho_txt: rode o algoritmo de novo.

Correção de bug (Carta Topográfica 2.0 e Topográfica Militar 2.0, estilos de impressão e de edição):
- edicao_identificador_trecho_rod_p: o número do escudo de rodovia tinha prioridade 5 e não era obrigatório, e o QGIS o descartava em silêncio quando outro rótulo encostava, deixando o escudo vazio na carta. Passa a prioridade 10 e "mostrar todos os rótulos" (como já era na Carta Ortoimagem 3.0): o símbolo do escudo é desenhado pelo renderizador, e o número tem de sair sempre com ele.

## 2.3.14

Correção de bug:
- Tamanho do texto de massa d'água e de ilha em área (rotinas "Prepara Carta Topográfica" e "Prepara Carta Ortoimagem" e a ferramenta de rótulo de lago): a função getWaterPolyLabelFontSize só convertia a área e o diâmetro para mm de carta quando o CRS era geográfico. Em banco UTM comparava m² e metros com os limiares em mm² e mm, e todo lago saía com o tamanho máximo (16 pt). Passa a converter também em CRS projetado. Banco já preparado guarda o tamanho antigo em tamanho_txt: rode a rotina de novo ou corrija o atributo.
- "Insere símbolo de edificação" com "Executar somente nas feições selecionadas": o filtro de seleção substituía o filtro de tipo, e toda edificação selecionada recebia o símbolo de saúde. Passa a filtrar o tipo e depois a seleção.

## 2.3.13

Correção de bug (Carta Topográfica 2.0 e Topográfica Militar 2.0, estilo de impressão):
- infra_obstaculo_vertical_p e infra_trecho_hidroviario_l estão no camadas.json e não tinham QML de impressão: saíam na carta com o marcador padrão do QGIS, um círculo laranja de 2 mm e uma linha laranja. Passam a ter estilo de renderizador nulo e deixam de ser desenhadas, até a definição do símbolo de cada classe na carta topográfica. O estilo de edição não muda.

## 2.3.12

Correção de bug (Carta Topográfica 2.0 e Topográfica Militar 2.0, estilos de impressão e de edição, conforme a ET-RDG rev. E e os SVG oficiais dela, embutidos no QML):
- llp_ponto_controle_p saía com o símbolo vermelho de erro; passa a ter um símbolo por tipo: P10504A no ponto de controle (9), P10502A no marco de limite (14, 15, 16), P10505A na referência SAT e RN (2, 8) e P10505B nas demais (1, 3 a 7). O rótulo de `texto_edicao` fica à direita do símbolo, em 6 pt no controle e no marco e em 8 pt na referência. Ganha estilo de edição, que não existia;
- elemnat_sumidouro_vertedouro_p: o tipo 3 (canalização, gruta ou fenda) saía em vermelho e passa ao P10317A; o tipo 4 troca o símbolo pelo P10317B oficial; o vertedouro (5) deixa de ser desenhado, como na norma. Os dois símbolos giram por simb_rot;
- elemnat_elemento_fisiografico_a: a duna (16) saía em vermelho e passa ao padrão PAD-21, sem borda, com rótulo itálico de 8 pt e halo branco de 0,2 mm; o ponto de duna (elemnat_elemento_fisiografico_p) não é desenhado;
- constr_ocupacao_solo_p: os obstáculos de navegação artificial (1202) e natural (1201) saíam em vermelho e passam ao P11205A e ao P11205B, sem rótulo;
- constr_ocupacao_solo_a (e variantes de 1:10.000 e 1:2.000): o largo (1402) e o jardim público (1403) saíam em vermelho; o jardim passa ao padrão PAD-20, e a praça (1401) e o largo ficam só com o texto, sem preenchimento. O parque urbano (1404) não muda.

## 2.3.11

Melhorias:
- Halo do rótulo de constr_edificacao_a, constr_edificacao_p e constr_area_uso_especifico_a a 1:10.000 e 1:2.000 passa de 0,1 para 0,15 mm, nos estilos de impressão e de edição.

## 2.3.10

Correção de bug:
- Seis estilos de impressão da Carta Ortoimagem 3.0 tinham escala de referência fixa (edicao_texto_generico_l em 1:25.000; elemnat_elemento_hidrografico_a, elemnat_ilha_a, infra_elemento_energia_a, infra_elemento_infraestrutura_a e infra_pista_pouso_a em 1:50.000), e o símbolo mudava de tamanho com a escala da carta; passam a -1, como os demais. Nenhum QML do plugin fica com escala de referência fixa.

Melhorias:
- Rótulo de constr_area_uso_especifico_a a 1:10.000 e 1:2.000 passa de 6 para 7 pt, com halo de 0,1 mm no lugar de 0,2 mm, nos estilos de impressão e de edição, como o de edificação.

## 2.3.9

Correção de bug:
- A caixa d'água (constr_deposito_p, tipo 202) do estilo de impressão da Carta Topográfica 2.0 tinha escala de referência 1:25.000, a única entre os estilos do mapa, e saía 2,5 vezes maior a 1:10.000 (e 12,5 vezes a 1:2.000); a escala de referência passa a -1, como nos demais;
- O símbolo da caixa d'água abre as hastes no topo de 0,4 para 0,5 mm, como na especificação, nos estilos de impressão e de edição;
- O diagrama de elevação deixa de usar ponto cotado suprimido (visivel = 2): antes ele entrava no cálculo da cota máxima e mínima e era forçado a visível no diagrama.

Melhorias:
- A grade de edição a 1:2.000 volta a numerar o km cheio, como nas outras escalas abaixo de 1:25.000: com a linha a 80 m isso acontece a cada 2 km, e a folha pode não ter nenhum número;
- Rótulo de edificação (constr_edificacao_a e constr_edificacao_p) a 1:10.000 e 1:2.000 passa de 6 para 7 pt, com halo de 0,1 mm no lugar de 0,2 mm, nos estilos de impressão e de edição.

## 2.3.8

Melhorias:
- A Carta Topográfica Militar e a Carta Ortoimagem Militar deixam de declarar PEC: a tabela de informações técnicas sai sem as linhas de PEC Planimétrico e Altimétrico, e pec_planimetrico e pec_altimetrico passam a opcionais no json das duas militares (no esquema e no construtor de json). As cartas civis não mudam.

## 2.3.7

Melhorias:
- O quadro vermelho da Carta Topográfica Militar (usoMilitarExpedito.qpt) passa a se chamar "LIMITAÇÕES DA INFORMAÇÃO" no lugar de "USO MILITAR PROVISÓRIO", que repetia o quadro "SOMENTE PARA USO MILITAR" e não nomeava o que o texto declara; as quatro declarações não mudam.

## 2.3.6

Melhorias:
- A Carta Topográfica Militar passa a ser exportada nas escalas 1:10.000 e 1:2.000 com os mesmos QPTs da civil (topoMap_10 e topoMap_2); antes faltavam essas escalas em militaryTopoMap e a exportação parava com KeyError;

## 2.3.5

Correção de bug:
- O MDE do diagrama de elevação em UTM deixa de reprovar a folha com "A imagem do diagrama de elevação não intersecta a região de moldura": a extensão do MDE passa a ser reprojetada para o CRS da moldura antes da comparação, como já se fazia com as imagens, e o epsg do json vale quando o raster não traz CRS;
- Na validação das imagens, o CRS ausente passa a ser detectado por isValid(), porque crs() nunca é None e o epsg do json nunca era aplicado.

## 2.3.4

Correção de bug:
- A exportação passa a usar os estilos 1:10.000 e 1:2.000 de infra_via_deslocamento_l e constr_ocupacao_solo_a, que existiam mas ficavam fora da lista de estilos por escala (scaleBasedStyleTopo): a via saía com o estilo genérico e sem o nome da rua;
- llp_localidadE_p_10.qml renomeado para llp_localidade_p_10.qml, que só era achado em sistema de arquivos sem distinção de caixa.

Melhorias:
- Buffer de rótulo de 0,2 mm nos estilos de edificação 1:10.000 e 1:2.000 (era 0,3 mm);
- Estilos 1:10.000 e 1:2.000 para elemnat_curva_nivel_l e elemnat_ponto_cotado_p, com buffer branco de 0,2 mm no rótulo; na curva, o rótulo da mestra segue a mesma regra do traço (cota e @equidistancia); no ponto cotado, a cota decimal sai com vírgula.

## 2.3.3

Melhorias:
- Redução da faixa de preenchimento nos estilos de constr_area_uso_especifico para as escalas 1:10.000 e 1:2.000;
- Novo botão para tornar texto_edicao com valor NULL;
- Nova correlação do menu radial para a ferramenta de tornar texto de edição nulo.

## 2.3.2

Correção de bug:
- Grade de edição: nas escalas 1:10.000 e 1:5.000 só a linha do km cheio recebe número, porque o espaçamento de 4 cm fica abaixo de 1 km e os dois dígitos se repetiam em linhas vizinhas
- Grade de edição: na escala 1:2.000 não há número de grade, e a exportação deixa de exigir a camada edicao_grid_numerico_p preenchida nessa escala

## 2.3.1

Correção de bug:
- Ajuste dos estilos 1:10.000 e 1:2.000 para respeitar a diferença entre map e mapEdition


## 2.3.0

Melhorias:
- Configurações de estilos para cartas nas escalas 1:10.000 e 1:2.000

## 2.2.1

Correção de bug:
- Corrige estilo de passarela que saiu da classe infra_elemento_viario_l para infra_elemento_infraestrutura_l

## 2.2.0

Melhorias:
- Exportação da Carta Topográfica 2.0 nas escalas 1:2.000 e 1:10.000, com QPT próprio (topoMap_2.qpt e topoMap_10.qpt), legenda nova com a seção Estruturas e enquadramento especial da 1:10.000 quadrado
- Estilos _2 e _10 para constr_edificacao_a, constr_edificacao_p, constr_area_uso_especifico_a e cobter_area_edificada_a
- Escala 1:2.000 incluída nos processings, como primeira opção da lista (ordem crescente); 1:10.000 incluída nos de seis escalas
- Valores de grade, rótulos, equidistância e diagrama de elevação para 1:2.000 e 1:10.000
- Estilo da articulação com fonte menor em 1:2.000 e 1:10.000
- Escalas 1:2.000 e 1:10.000 no seletor de escala da barra de ferramentas
- Correção da largura dos rótulos de grade em escalas pequenas, que sobrepunha o "m" aos dígitos

Atenção:
- Os índices da lista de escalas dos processings mudaram (1:2.000 é o primeiro): revisar modelos e valores salvos

## 2.1.5

Melhorias:
- Novo botão genérico "Mostrar Fontes" (toolbar e menu radial, disponível em todas as classes): exibe o conteúdo do atributo "fontes" das feições selecionadas em um diálogo formatado.

## 2.1.4

Melhorias:
- Correção de estilo para llp_limite_especial_a
- Novo processing para simplificação de nomes nas camadas: llp_limite_especial_a e constr_area_uso_especifico_a
- Novo método para quebra de linhas em texto quando número de caracteres é superior ao teto

## 2.1.3

Melhorias:
- Correção do estilo de grid para Carta Ortoimagem Militar
- Ajuste de estilo de cobter_vegetacao_a
- Versão do Plugin agora vem de metadata.txt, sem necessidade de edição manual da tela inicial

## 2.1.2

Melhorias:
- Remoção do llp_limite_legal_a da simbologia da exportação da carta.

## 2.1.0

Melhorias:
- Caixa por letra pela tinta real (tightBoundingRect nos dois eixos) nos processings de rótulo: linha do grid entre duas letras deixa de ser acusada; afeta identifyLabelOverlap, identifyLabelGridIntersection e identifyLabelsOutsideGeographicBoundary.
- Modo CLI headless (ferramentas_edicao_cli) sobre o qgis_process, com list/describe/run/doctor e redirecionamento automático para o perfil do QGIS 4; hasProcessingProvider=yes e initProcessing() para carga headless.
- Símbolos de extração mineral, elemento de energia e edificação: posição no ponto mais interior (polylabel), verificação de caber na escala, idempotência (reexecutar não duplica), transform de CRS e contagens no resultado; símbolo de edificação corrigido para multipolígonos (arestas fantasmas entre partes).
- Torre de energia: só linhas de transmissão (tipo 303) visíveis, distribuição centrada, espaçamento e separação mínima como parâmetros, evita massa d'água e resolve conflito entre linhas próximas deslocando a torre ao longo da linha; idempotente.
- Identificador de trecho rodoviário: montagem correta dos trechos contínuos por sigla (mergelines), descarte de arcos de rotatória/alças de trevo, separação mínima entre escudos com deslocamento ao longo da via, siglas múltiplas centradas e jurisdição pelo atributo da via; idempotente.
- Rotação de corredeira/queda d'água e de sumidouro pela tangente local do trecho de drenagem (extremidade correta no sumidouro), tolerância em metros e escolha determinística em confluências; rotação de edificações sem threads inseguras e com prioridade documentada de referências.
- Configura Atributos de Edição (Topo/Orto): correção de crashes (cota negativa, guards de texto), abreviações case-insensitive sem amputar nomes, texto de energia por tipo (aerogerador, usinas, casa de força), oceano 8-18 pt, laguna e represa com fluxo nomeadas, revestimento de pista abreviado (Rev nat/Rev prim/Rev desc), tamanhos de topônimo fisiográfico por tipo, silos com agrupamento correto em CRS geográfico e rótulo no silo central, travessia hidroviária ligada ao dispatcher.
- Tamanho do texto de drenagem propagado a todos os trechos do rio (antes só o trecho mais comprido recebia o tamanho calculado); parâmetro morto removido.
- Sobreposição de limites (legal/especial topo/orto): substituição segura das feições (falha não deixa a camada pela metade), bordas internas entre folhas preservadas, orto sem duplicação em reexecução, contagens no resultado.

Remoções:
- Processing "Definir tamanho da fonte pela largura" (inoperante; função coberta pelo Configura Atributos de Edição).

## 2.0.12

Melhorias:
- Atualização da inferface helper ao instalar fontes via QgsFontManager usando o Helper do Ferramenta de Edição.

## 2.0.11

Melhorias:
- Instalação das fontes Noto Sans via QgsFontManager (diretório de fontes do perfil do QGIS), sem exigir privilégios de administrador nem reinício do QGIS; corrige o não reconhecimento das fontes no QGIS 4.x.

## 2.0.10

Melhorias:
- Inserção de processing para ajuste de curva mestra
- Inserção da opção de Quebra Linha no elemnat_elemento_hidrografico_p para o Menu Radial

## 2.0.9

Melhorias:
- Inserção de duas ferramentas para geração de JSON para Ortoimagem de OM, ambas aparecem no painel de Processings, na aba Ortoimagem de OM, permite a exportação do JSON de uma OM individual ou em lote.

## 2.0.8

Melhorias:
- Padronização dos helpers para cada processing do Ferramentas de Edição;
- Correção da regra de rótulo de Silos para constr_edificacao_a;
- Organização do sizeTextRiverLine.

## 2.0.7

Melhorias:
- Corrigido o estilo Noto Sans Condensed Light Italic para constr_edificacao_p e constr_edificacao_a;
- Refinado o Menu Radial contextual;

## 2.0.6

Melhorias:
- Adicionado novos estilos em conformidade com a EDGV Topo >= 2.0

## 2.0.5

Melhorias:
- Definido apenas suporte para EDGV Topo >= 2.0 e EDGV Orto >= 3.0

## 2.0.4

Melhorias:
- Adição do Menu Radial com contexto para edição dos produtos.

## 2.0.3

Correção de bug:
- Correção de mesnsagem de Warning em página do Help do Plugin.

## 2.0.2

Melhorias:
- Finalizado a conversão dos QPTs de exportação para não dependência de HTML e usando as ferramentas de tabelas nativas do QGIS.

## 2.0.1

Melhorias:
- Mudança do suporte dos QPT de HTML para tabelas nativas do QGIS, afetando a exportação dos seguintes produtos: Carta Topográfica, Carta Ortoimagem, Produtos Especiais.

Correção de bug:
- Quando total de municípios for maior que 27, apenas estes serão rótulados e os demais serão otimidos para melhor enquadramento na folha modelo.

## 2.0

Update de Versão:
- Versões >= 2.X.X. serão voltadas para o QGIS 4.0.

Melhorias:
- Implementação do suporte ao QGIS 4.0
- Adição da opção de desabilitar máscaras adicionais

## 1.3.32

Melhorias:
- Atualiza os limites municipais do IBGE para versão 2024

## 1.3.31

Correção de bug:

- Correção do estilo de constr_ocupacao_solo_a.qml que usava o estilo de edição na impressão em algumas situações.

## 1.3.30

Correção de bug:

- Adição de estilo para tipo = Corte em infra_alteracao_fisiografica_antropica_l para Carta Topográfica 1.4.

## 1.3.29

Correção de bug:

- Corrige bug no estilo de constr_ocupacao_solo_a (problema com carregamento de máscara);

## 1.3.28

Correção de bug:

- Corrige bug no cria vetor de grade;

## 1.3.27

Correção de bug:

- Inserção do estilo para Poço d'água e Poço artesiano em regime permanente para elemnat_elemento_hidrografico_p.

## 1.3.26

Correção de bug:

- Corrige estilo de sítio arqueológico (constr_ocupacao_solo_a tipo=601);
- Corrige bug na rotina de inserção de símbolo de ocupação do solo (caso estacionamento);

## 1.3.25

Correção de bug:

- Corrige bug de import

## 1.3.24

Novas Funcionalidades:

- Exportação sem grid

Melhorias:

- Refactor no código de geração do grid e adaptação com espaçamento do grid Lat Lon previsto na RDG e MTM;

## 1.3.23

Correção de bug:

- Corrigido o bug de exportação de carta ortoimagem OM sem grid numérico (camada não prevista nesse tipo de produto);

## 1.3.22

Correções:

- Ajustado o nome para a camada de llp_area_sem_dados_a no Diagrama de Elevação.

## 1.3.21

Correções:

- Correção dos estilos de infra_pista_pouso em ponto, linha e área em conformidade com a ET-RDG para Carta Topográfica.

## 1.3.20

Correções:

- Correção dos estilos de infra_pista_pouso em ponto, linha e área em conformidade com a ET-RDG para Carta Ortoimagem.

## 1.3.19

Melhorias:

- Adiciona verificação de evitar exportação se o grid numérico não estiver gerado.

## 1.3.18

Correção de bug:

- Altera o nome do estilo da camada de área sem dados no diagrama de elevação para a Topo 1.4.

## 1.3.17

Melhorias:

- Atualiza a norma de representação nas folhas modelo: alterado de MD33-C-01 para Norma da Especificação Técnica para Representação de Dados Geoespaciais versão 1.0 (EB80-N-72.006);

## 1.3.16

Correção de bug:

- Corrige bug de visibilidade dos comboboxes ao esconder/colapsar a barra; 


## 1.3.15

Melhorias:

- Alterado a âncora de posicionamento de texto nas camadas llp_localidade_p e llp_localidade_p_250;

## 1.3.14

Correção de bug:

- Corrigido a cor do estilo do grid de edição linha e ponto para Carta Topográfica 1.4;
- Corrigido a exibição do label de edição em constr_edificacao_p e constr_edificacao_a

## 1.3.13

Melhorias:

- A barra de ferramentas agora é colapsável;

## 1.3.12

Melhorias:

- Inserção de Edificação Índigena Isolada na legenda de Carta Topográfica 1.4;
- Mudança de Ref para Reflo na indicação de Reflorestamento na legenda de Carta Topográfica 1.4;
- Correções nos textos de (EM CONSTRUÇÃO), (ABANDONADA), (DESTRUÍDA) na legenda de Carta Topográfica 1.4;

## 1.3.11

Melhorias:

- Definido o valor de "tamanho_txt" para elemnat_toponimo_fisiografico_natural_p e _l para tipo in (4, 6, 7, 12) na ferramenta Configura os Atributos de Edição de Carta Topográfica.

## 1.3.10

Melhorias:

- Adicionado os estilos de edificação indígena isolada e edificação indígena coletiva para Carta Topográfica 1.4;

## 1.3.9

Melhorias:

- Adicionada a tag observacoes nas informações técnicas para adicionar info com asterisco;

## 1.3.8

Correção de bug:

- Altera classes default para Carta Ortoimagem (insere ponto cotado na lista);

## 1.3.7

Correção de bug:

- Corrige bug na rotina Configura os Atributos de Edição de Carta Ortoimagem do atributo "visivel" em cobter_massa_dagua_a para Carta Ortoimagem;

## 1.3.6

Correção de bug:

- Corrige bug de exportação do tipo Carta Ortoimagem de OM (validação errada do json);

## 1.3.5

Correção de bug:

- Corrige bug de uso de ferramentas com feições selecionadas fora do canvas quando o sistema de referência da camada é distinto ao do projeto;

## 1.3.4

Novas Funcionalidades:

- Adiciona o grid no padrão americano;

## 1.3.3

Melhorias:
- Atualiza os limites municipais do IBGE para versão 2023 e GADM para versão 4.1
- Melhoria no critério para inserir o S de campo quadra.
- Melhoria no critério para inserir identificador trecho rodoviário
- Melhoria no critério para mergear rios

## 1.3.2

Novas Funcionalidades:

- Remove modelagens Topo 1.3 e Orto 2.4;

Melhorias:

- Agora a exportação tem que ser feita usando a tag versao_produto no json;

Correção de bug:

- Adicionado o estilo para tipo = 802 (Moinho) para constr_ocupacao_solo_p em Carta Topográfica 1.4
- Adicionado o estilo para tipo in (4, 3) (Olho d'água permanente e temporário) para elemnat_elemento_hidrografico_p em Carta Topográfica 1.4

## 1.2.70

Melhorias:

Correção de bug:

- Inserido o estilo para tipo = 802 (Moinho) em constr_ocupacao_solo_p;
- Corrigido o bug de rótulo em constr_edificacao_p

## 1.2.68

Novas Funcionalidades

- Modo de exportação via linha de comando funcionando;
- Novo processo de execução remota por meio do serviço de edição;
- Novo processo de fixar o rótulo de curvas mestras;
- Adiciona licença nos produtos;
- Criar molduras não-SCN com base na escala e em um polígono de entrada;

Melhorias:

- Adicionado o conceito de versionamento de linha de produção;
- Melhora as entradas do processo de execução remota;
- Adicionado feedback para define o tamanho do texto de acordo com o comprimento;
- DPI padrão alterado para 300 dpi;
- Corrigido o estilo de infra_trecho_duto_l (caso duto nao agua subterraneo);
- Adicionado os limites municipais e estaduais da Guiana;
- Adicionada verificação de conexão com o banco de dados antes da exportação;
- Adicionada verificação de tipo de produto versus tipo de modelagem de banco de dados (para corrigir bug de exportar carta ortoimagem com modelagem de carta topográfica, o que implica falta da tabela edicao_articulacao_imagem_a);
- O quadrado verde representando a área mapeada no diagrama de estados agora tem um tamanho mínimo a ser exibido (para melhorar situação em que a escala muito pequena dificultava a visualização do quadrado);
- A ferramenta de pular linhas agora retorna ao estado original caso não tenha como inserir mais quebras;
- Melhoria no cálculo de posicionamento de rótulo no diagrama de localização do produto;
- Adicionada generalização automática de drenagens no diagrama de elevação;
- Melhoria na documentação dos seguintes processings: bridgeAndManholeRotation, bridgeAndManholeWidth, createCustomPolygons, damWidth, loadMasks, placePointOfChange;
- Melhoria no changeAttributeTopo: há previsão da abreviação dos textos de edição nas classes constr_edificacao_p, constr_edificacao_a e elemnat_trecho_drenagem_l.
- Melhoria na documentação dos seguintes processings: fixLabelPostionsCRS, placeBorderOfHydrographicElement, placeBuildingSymbol, placeMineralExtractionSymbol, placepowerPlantSymbol, placeVegetationSymbol, rapidsAndWaterfallRotation, reprojectAttributes, setCurveOrientation
- Melhoria no changeAttributeTopo: há previsão da abreviação dos textos de edição nas classes constr_ocupacao_solo_p e constr_ocupacao_solo_a. Além disso, a mudança automática para visivel e justificativa_txt nas mesmas classes.
- Melhoria no fixLabelsPositionOnLayers: Adição de uma checkbox para sobrescrever ou não os rótulos já fixados.
- Refatoração do Insere Ponto de Mudança para compatibilidade com Workflow e organização;
- Melhora o nome do arquivo de carta especial;
- Parâmetros de distancias conforme sistema da camada de referência
- Inserido o constr_ocupacao_solo_l na lista de camadas que tem seu atributo alterado conforme o changeAttributeTopo.py
- Adicionada verificação de bounding box do produto versus imagens antes da exportação;
- Corrigido bug na carta orto de quando não tem ponto cotado nas classes opcionais;

Correção de bug:

- Corrige diagrama de elevação na exportação via linha de comando (para serviço de edição);
- Corrige bug no processo de orientação de curvas;
- Corrigido rótulo de Sede Operacional de fazenda ponto;
- Corrigido bug na exportação de Carta Ortoimagem de OM;
- Corrigido bug no estilo de camada da Carta Ortoimagem de OM;
- Corrige rotas no processo de exportação remota por meio do serviço de edição;
- Corrige bug no diagrama de localização da OM no município na exportação do produto Carta Ortoimagem OM 1.0 quando o polígono intersecta mais de um município;
- Corrige bug no define o tamanho do texto de acordo com o comprimento;
- Corrigido a fonte para Condensed Italic em "cobter_massa_dagua_a";
- Corrigido o atributo "visivel" no botão de Símbolo Idt.Tr.Rod.;
- Corrigido o Configura os atributos de edição de Carta Topográfica;
- Corrigido o Configura os atributos de edição de Carta Ortoimagem;
- Corrigido Moldura obrigatória em processings que usavam moldura e estava opcional (fixar rótulos e rótulos fora da moldura);
- Corrigido input nos processings setSobrepositionOrtho e setSobrepositionTopo
- Corrige símbolo de pista de pouso ponto e heliponto.
- Corrigido bug na identifLabelOverlap;
- Corrige bug na rotina de calcular o tamanho da fonte de rio para o caso dos dados em lat long;
- Corrige bug na ferramenta de alternar justificativa quando o campo está nulo;
- Corrige bug na geração dos diagramas de localização e de divisão político-administrativa;
- Corrige bug na rotina para verificar sobreposição de símbolos (casos de ponto cotado com suprimir_simbologia e torre de energia, que não tem simbologia, em elemento de energia)
- Corrige o ordenamento das camadas para a classe "constr_extracao_mineral_a" nas Cartas Topográficas e Cartas Ortoimagem
- Corrigido os símbolos de constr_eficacao_a, infra_trecho_duto_l, infra_travessia_hidroviaria_l e infra_elemento_infraestrutura_l para contemplar mais classes em Carta Topográfica
- Corrigido bug na definição da região da carta
- Corrigido bug na Configura atributos de edição de carta topo e orto
- Corrige o ordenamento das camadas para a classe "constr_extracao_mineral_a" nas Cartas Topográficas e Cartas Ortoimagem;
- Corrige bug no diagrama de elevação de não aparecerem as valas;
- Corrige bug de múltiplos projetos aparecerem sobrepostos na exportação em lote;
- Corrige gap com a moldura na escala 1:250.000;
- Corrige de bug ao calcular extensão do mapa de localização;
- Corrigido o tamanho maximo da fonte de massa d'água e ilha;
- Corrigido o posicionamento dos seguintes elementos no QPT da Carta Ortoimagem 2.4 e 2.5: tabela_articulacao_imagens, imagemArticulation, label_tabela_info_ortoimagem, label_tabela_info_carta;
- Removida a entrada duplicada de PROXY_HOST do Sv Edição;
- Correção do símbolo de palafitas em constr_edificacao_p e _a;
- Correção de bug na ferramenta Gera Vetor de Grade: Grade gerada a partir de cada feição da moldura, ao invés de utilizar a extensão total da camada;
- Corrige bug no diagrama de elevação quando não há drenagens;
- Correção do bug na ferramenta "Copiar texto sugerido" do "ferramentas de edição": agora, para Cartas Ortoimagem, os atributos 'cor_do_buffer' e 'tamanho_buffer' também são copiados;
- Adicionado o estilo para constr_edificacao_p com tipo = 606 e edicao_simb_area_p com tipo = 13;
- Correção de bug em "Configura Sobreposição de Linhas Carta Topo" - correção de KeyError:length_otf;
- Correção ao calcular a extensão do mapa de localização para posicionamento dos rótulos;
- Adicionado o estilo para infra_elemento_energia_l, tipo = 408 e infra_elemento_infraestrutura_l, tipo = 1001;
- Corrigido cor do grid orto e topo
- Corrigido posição da escala na carta orto
- Corrigido o bug de rotação de elemnat_elemento_hidrografico_p
- Inserido os estilos de Estação Meteorológica e Cemitério Israelita nas respectivas classes.
- Inserido o estilo de Caverna em elemnat_elemento_fisiografico_p.
- Inserido o estilo para Cemitério Mulçumano em edicao_simb_area_p e em constr_ocupacao_solo_p.
- Corrigido o bug em changeAttributeTopo.py na configuração de atributos default em Ocupação do Solo.
- Inserido o estilo para infra_barragem_a e infra_elemento_infraestrutura_l para o caso Comporta.
- Corrigido o bug no placeBorderOfHydrographicElement do funcionamento apenas em feições selecionadas.
- Corrige projeto em produto militar;
- Inserido o estilo de Moinho em constr_ocupacao_solo_p; e
- Corrigido o bug de rótulo em constr_edificacao_p

## 1.1.90

Novas Funcionalidades

- Novo processo de inserir ponto de mudança (Point of change AP030);
- Novo processo de fixar a posição dos labels horizontais com a posição calculada pelo QGIS;
- Novo processo de verificação de overlap de labels horizontais;
- Novo processo de corrigir CRS dos campos label_x e label_y quando editados em sistema de coordenadas incorreto;
- Novo processo de calcular o tamanho do texto de acordo com a área e a largura do polígono;
- Novo botão para ciclar entre o lado da simbologia;
- Novo botão para ciclar entre a ponto da simbologia;
- Novo processo de identificar rótulos fora da moldura;
- O projeto agora é limpo antes de uma exportação para evitar camadas estranhas que estragam a exportação;
- Novo botão para desligar/ligar o estilo "Não visível";

Melhorias:

- Corrigido o estilo de infra_elemento_viario_l (caso ponte/passarela)
- Adicionado o estilo para infra_elemento_energia_p (tipo = 405)
- Corrigido texto de Insere Símbolo de Vegetação.
- Corrigido o estilo de limite legal em Carta Topográfica.
- Melhoria no carrega estilos;
- Melhoria nas rotinas de Prepara Orto e Prepara Topo;
- Alterado o quadro de informações do produto da Carta Ortoimagem OM;
- O plugin agora guarda no projeto o estado dos combo boxes de tipo de produto e escala quando o projeto é salvo;
- Adicionado camada de aux_grid_revisao_a no configura estilos para edição;
- Adicionado mais camadas para verificação no Verifica Sobreposição de Simbologia
- Adicionado a análise das feições selecionadas se há alguma fora do canvas e informando o usuário caso esteja, para os botões;
- Simplificação da extração do atributo "tamanho_txt" para o rótulo de rio;
- Verificação se a feição selecionada está interseccionando o canvas, ao invés de analisar se está dentro;
- Adicionada a opção de selecionar a distância mínima de uma torre de energia com relação à moldura no processo de inserir torres de energia;
- As flags do processo de identificação de sobreposição de rótulos agora são agregadas por localização;
- O pdf exportado agora guarda metadados;
- Adicionado o estilo para Restinga (tipo = 401) em cobter_vegetacao_a
- Adicionado o estilo para Atracadouro - Cais (tipo = 1938) em infra_elemento_infraestrutura_l
- Adicionado os estilos para tipo in (605, 698) em constr_edificacao_p
- Criado o estilo de Bueiro/Galeria para elem_viario_l
- Adicionado regra para Passarela (tipo = 608)
- Adicionado estilo para Piscina (tipo = 501) em constr_ocupacao_solo_a
- Adicionado os estilos para tipo in (301, 304, 398, 1213, 1214) para constr_edificacao_a
- Quando existentes, alterados os estilos tanto de Edição quanto de Impressão.
- Adicionado texto_edicao para duto baseado no tipo em Configura os Atributos de Edição de Carta Topográfica;
- Agora "Esc" desativa a ferramenta ativa;

Correção de bug:

- Corrigido bug no Inserir identificador trecho rodoviário (casos complexos como rodovias com rotatórias);
- Correção de bug no diagrama de elevação (colocado um filtro de mediana para retirar ruídos do MDS e corrigido um erro de lógica na regra de mais de 50% da MTM);
- Correção de bug no diagrama de elevação (a geração agora é feita de metro em metro no caso de 2 classes, ao invés de degraus de 10 metros. Também foi alterada a lógica de quando as classes tem menos de 10 metros de intervalo);
- Correção de bug na Divisão Político-Administrativa quando o nome do município possui aspa simples, como Sant'Ana do Livramento;
- Correção de bug do grid (sobreposição nas coordenadas utm da parte superior esquerda do grid);
- Correção de bug em Verifica sobreposição de simbologia (estava sendo passado 2 parâmetros no append);
- Correção de bug na ferramenta de inserir número de faixas quando utilizado em camada com sistema de referência em metros (Ex: SIRGAS 2000 UTM 21S - EPSG 31981);
- Correção de bug na ferramenta de inserir rótulo de fronteira quando utilizado em camada com sistema de referência em metros (Ex: SIRGAS 2000 UTM 21S - EPSG 31981);
- Correção de bug em Verifica sobreposição de simbologia (ignora símbolos que são texto e linhas com marcadores)
- Correção do cálculo do tamanho do rótulo em massa d'água
- Correção do erro pelo fato da camada não ter o atributo "suprimir_bandeira" e procurá-lo mesmo assim;
- Corrigido bug na geração do Articulação das Imagens quando o CRS não é 4674;
- Corrigido bug nos processos de preparo que não permitiam undo (uso incorreto do dataProvider);
- Corrige bug no processo de corrigir borda de elemento hidrográfico quando não há feições na camada de entrada;
- Corrige bug no processo de identificação de sobreposição de rótulos;
- Correção de bug em Verifica sobreposição de simbologia (exclui do calculo feições cujos símbolos que são apenas texto)
- Remover raise NameError quando passava por Caminho Carroçável, Arruamento e Trilha ou Picada em createRoadLabel para colocar PointOfChange
- Corrige bug no processo de fixar posição do label;
- Corrige geração da localização do pronto quando o estado não estava sendo enquadrado (caso de Tocantins);
- Corrige bug no cria vetor de grade quando a camada de entrada não é UTM;
- Corrige bug no Definir cota mais alta por moldura com várias molduras;
- Adiciona representação para infra_trecho_duto_l subterrâneo quando tipo não for água;
- Adiciona representação para gruta em elemnat_emento_fisiografico_p;
- Adiciona representação para viveiro para aquicultura em constr_edificacao_a;
- Adiciona representação para infra_trecho_duto_l submerso quando tipo não for água;
- Adiciona representação para infra_trecho_duto_l submerso quando tipo for água;
- Corrige bug de loop infinito quando há valor nulo no MDT para a geração do diagrama de elevação;
- Corrige saídas dos processings que modificam os dados (modificação feita para evitar problemas ao utilizar em um model);
