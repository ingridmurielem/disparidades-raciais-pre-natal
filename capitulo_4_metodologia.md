# 4 METODOLOGIA

> Colar no Google Docs / Word. Este capítulo descreve o **método**. Os volumes, tabelas, gráficos e métricas dos modelos entram no **Capítulo 5**. As seções 4.7 e 4.8 descrevem o plano de aprendizado de máquina; os notebooks desses experimentos ainda não existem.

O objetivo deste trabalho é aplicar técnicas de análise de dados e de aprendizado de máquina a microdados públicos de nascidos vivos, a fim de descrever padrões de pré-natal, via de parto e desigualdades raciais no município de Porto Alegre. Este capítulo descreve a metodologia proposta para entender o problema, obter os dados, prepará-los, explorar as relações entre as variáveis e, em seguida, experimentar modelos de aprendizado não supervisionado e supervisionado.

## 4.1 Visão Geral

A metodologia segue as etapas do *Data Analytics Lifecycle* (EMC, 2015): entendimento do problema, obtenção dos dados, preparação (pré-processamento e limpeza), análise exploratória e modelagem. As seções seguintes detalham cada etapa e justificam as escolhas. O que se relata aqui é o encadeamento do trabalho, não os resultados — estes ficam no Capítulo 5.

O ponto de partida é o entendimento do problema. O recorte é o nascimento vivo de mãe residente em Porto Alegre (`CODMUNRES` = 431490), no período 2018–2022. Três eixos orientam o restante da análise: a relação entre consultas de pré-natal, via de parto e baixo peso; a cobertura de pré-natal antes, durante e no ano de encerramento da emergência nacional (ESPIN); e as diferenças segundo raça/cor da mãe, com população negra definida como preta + parda. O *Manual técnico de pré-natal e puerpério* (BRASIL, 2006) orienta o pré-natal adequado pelo início no primeiro trimestre e pelo número de consultas. Este trabalho operacionaliza esses critérios com os campos equivalentes da Declaração de Nascido Vivo no SINASC (`MESPRENAT` e `CONSULTAS`); exames, imunização e qualidade da consulta, também previstos no manual, não estão no microdado.

Com o problema definido, os dados são obtidos por transparência ativa no DATASUS. Os arquivos nacionais anuais passam por dois filtros em Python — primeiro o Rio Grande do Sul, depois Porto Alegre — e o código da extração fica versionado em GitHub para que o recorte possa ser repetido.

Na preparação, o pré-processamento une os cinco anos, descarta colunas administrativas sem uso analítico e alinha os tipos. A limpeza trata códigos oficiais de ignorado (9, 99) como valor faltante só onde essa é a regra do dicionário, e cria as variáveis de análise (`CESAREA`, `BAIXO_PESO`, `PRENATAL_7MAIS`, `NEGRA`, entre outras). O SINASC já vem codificado; não há padronização de texto livre.

Sobre a base limpa faz-se a análise exploratória, em *notebook*, com Pandas, Matplotlib e Seaborn. Três painéis estáticos descrevem o recorte: pré-natal × cesárea × baixo peso; pré-natal nos períodos da pandemia/ESPIN; e os mesmos indicadores na população negra. Essa etapa forma hipóteses e delimita o que os modelos devem explorar, sem inferência causal.

Depois da exploração, entram duas estratégias de aprendizado de máquina, complementares. O aprendizado **não supervisionado** (K-Médias) agrupa perfis de gestação a partir de atributos contínuos — idade da mãe, número de consultas, semanas e peso — e só então se lê como esses grupos se distribuem em raça/cor, cesárea e baixo peso. O aprendizado **supervisionado** treina classificadores para prever a via de parto, com conjunto de teste cronológico e leitura da importância dos atributos. Os dois caminhos são avaliados à luz da análise exploratória e dos limites do SINASC, que registra quantidade de pré-natal e desfechos, não qualidade da consulta nem discriminação no atendimento.

## 4.2 Entendimento do Problema

Segundo o *Data Analytics Lifecycle* (EMC, 2015), nesta etapa os esforços se concentram em aprender e investigar o problema, desenvolver o contexto e entender as fontes de dados disponíveis para o projeto. É possível consultar bases públicas, manuais técnicos e a produção da gestão local. Também é possível definir esta etapa como “descobrimento”, e não apenas “entendimento”, do problema.

Nesta etapa também se identificam as partes interessadas (*stakeholders*). Com elas é possível obter mais informação sobre o domínio e marcar os pontos-chave do projeto.

O problema explorado neste trabalho são os nascidos vivos de mães **residentes** em Porto Alegre, com ênfase em três eixos:

1. a relação entre o número de consultas de pré-natal, a via de parto (cesárea ou vaginal) e o baixo peso ao nascer;
2. a cobertura de pré-natal ao longo do tempo, incluindo a emergência de saúde pública de importância nacional (ESPIN) e o ano de seu encerramento;
3. as diferenças segundo raça/cor da mãe, com a população negra definida como preta + parda, conforme o IBGE e o Ministério da Saúde.

A fonte é o Sistema de Informações sobre Nascidos Vivos (SINASC/DATASUS). Cada linha corresponde a uma Declaração de Nascido Vivo. O recorte de residência (`CODMUNRES`) é o critério usual das estatísticas oficiais de nascidos vivos por município: descreve a população de mães que moram em Porto Alegre, e não apenas os partos ocorridos na cidade.

Antes de fixar o recorte temporal e municipal, foi feito um **primeiro contato** com o microdado nacional de **2020**. O objetivo dessa etapa não era produzir os resultados do trabalho, e sim validar se o SINASC servia para o problema: compreender o que cada coluna registra, o volume nacional e estadual, a diferença entre residência e ocorrência do parto, os campos vazios e os códigos de ignorado. A partir desse ano-piloto definiram-se o município de análise (Porto Alegre) e a janela de **cinco anos** (2018–2022), de modo a manter uma série comparável e incluir o encerramento da ESPIN. Os números, o dicionário das 61 colunas e a tabela de vazios desse primeiro contato são relatados no Capítulo 5; aqui registra-se só o papel da etapa no ciclo de vida da análise (EMC, 2015).

As partes interessadas incluem a vigilância em saúde e a gestão municipal, que já publicam boletins de nascidos vivos e de população negra, e o próprio trabalho acadêmico, que precisa de um recorte reproduzível sobre dado público. O *Manual técnico de pré-natal e puerpério* (BRASIL, 2006) e a Rede Cegonha (Portaria GM/MS nº 1.459/2011) definem o que se entende por pré-natal adequado (início precoce e número mínimo de consultas); a literatura nacional (Leal et al., 2017; Theophilo, Rattner e Pereira, 2018; Lessa et al., 2022) aponta iniquidade racial nesse cuidado. Esses textos orientam **quais** variáveis olhar; não substituem a análise do microdado.

## 4.3 Obtenção dos Dados

Depois de definir a motivação e o problema, é necessário obter os dados que alimentam as análises. Quando o dado está em transparência ativa, o download é feito em sítio oficial. Quando está em transparência passiva, é preciso solicitar o acesso ao órgão (Lei de Acesso à Informação — BRASIL, 2011).

O SINASC é transparência ativa: o Ministério da Saúde publica os microdados anuais no DATASUS. Não foi necessário pedido pela Lei de Acesso à Informação. Junto aos arquivos há documentação dos campos da Declaração de Nascido Vivo, que funciona como dicionário de dados.

A obtenção ocorreu em duas frentes. Primeiro baixou-se o arquivo nacional de **2020**, para o primeiro contato descrito na seção 4.2: um script em Python filtrou mães residentes no Rio Grande do Sul (`CODMUNRES` com prefixo `43`) e um segundo script recortou Porto Alegre (`CODMUNRES` = `431490`). Confirmada a viabilidade, repetiu-se o mesmo pipeline para **2018–2022**, que é o corpus da análise. O intervalo de cinco anos inclui o ano do encerramento da ESPIN (Portaria GM/MS nº 913/2022, com vigência em 22 de maio de 2022). O ano de 2022 não é um “pós-pandemia” limpo: até maio ainda vigorava a emergência, e o pré-natal de quem nasceu em 2022 em geral começou em 2021. Mesmo assim, é o recorte que permite observar o ano do encerramento da emergência nacional.

Os arquivos nacionais são volumosos (da ordem de 2,5 milhões de registros por ano). Os dois filtros sucessivos — RS e depois Porto Alegre — reduzem o arquivo a um recorte tratável em *notebook*, sem alterar o conteúdo das colunas.

O geocódigo do município no IBGE é composto por sete dígitos, **sendo os dois primeiros o código da Unidade da Federação**; no Rio Grande do Sul esse prefixo é `43` (IBGE, 2024). No SINASC, `CODMUNRES` e `CODMUNNASC` usam essa tabela, em geral com seis dígitos (sem o dígito verificador): Porto Alegre é `431490`. Distingue-se residência (`CODMUNRES`) de ocorrência do parto (`CODMUNNASC`): o trabalho usa residência.

O código e os recortes ficam versionados em repositório Git/GitHub, para que a extração possa ser repetida.

## 4.4 Pré-processamento

A etapa de pré-processamento prepara os dados para as análises e para os modelos. Quando os arquivos vêm em planilhas, é preciso importá-los para *dataframes*, combiná-los e, se for o caso, derivar atributos (por exemplo, o ano a partir da data de nascimento).

Neste trabalho o pré-processamento começa pelos scripts de filtro. No recorte de Porto Alegre são removidas duas colunas sem uso analítico: `DTRECORIGA`, administrativa e vazia no extrato, e `CONTADOR`, apenas índice do registro. Cada CSV anual é então lido em um *dataframe* Pandas (separador `;`, encoding UTF-8) e unificado no período 2018–2022. Cria-se o atributo `ANO` a partir do arquivo de origem.

Os atributos do SINASC já chegam **codificados** (1, 2, 9…), não como texto livre. Não há, portanto, a etapa de colocar tudo em maiúsculo e retirar acento, típica de bases com descrição textual. O pré-processamento aqui é recorte territorial, unificação temporal e alinhamento de colunas entre os anos.

## 4.5 Limpeza

A limpeza trata valores faltantes e padroniza tipos. Se os faltantes não forem significativos, podem ser removidos. Alguns modelos lidam com missing internamente; deixá-los também pode ser uma opção. É necessário padronizar códigos e formatos.

Segundo o *Data Analytics Lifecycle*, a preparação dos dados — pré-processamento e limpeza — é uma das etapas mais custosas, e muitas vezes toma cerca de 50% do tempo do projeto (EMC, 2015). O primeiro contato com a base é crítico: é preciso familiarizar-se com os dados e prepará-los para a análise exploratória e para o aprendizado de máquina.

A limpeza foi feita em Python, em *notebook*. A biblioteca Pandas importou as tabelas para *dataframes*. Consistiu em:

1. unificar os cinco anos no recorte de Porto Alegre;
2. converter cadeias vazias em valor faltante;
3. tratar códigos oficiais de **ignorado** como faltante **somente** nas variáveis em que 9 ou 99 significam ignorado (por exemplo, `CONSULTAS` = 9, `MESPRENAT` = 99). O Apgar 9 **não** é missing: é um escore clínico;
4. converter números para inteiro nulo-compatível e datas `DDMMAAAA` para `datetime`;
5. criar variáveis de análise:
   - `CESAREA`: `PARTO` = 2;
   - `BAIXO_PESO`: `PESO` < 2500 g;
   - `PRENATAL_7MAIS`: `CONSULTAS` = 4 (sete ou mais consultas), parâmetro da Rede Cegonha e de Theophilo, Rattner e Pereira (2018);
   - `PRENATAL_INSUFICIENTE`: nenhuma consulta ou 1 a 3 (`CONSULTAS` em {1, 2});
   - `NEGRA`: `RACACORMAE` em {2, 4} (preta + parda);
   - rótulos descritivos de parto, consultas, raça/cor e sexo, para os painéis.

Não se usa `KOTELCHUCK` nem `DTULTMENST` como variável principal. `IDADEPAI` tem missing elevado e só entra em análise se o percentual de falta for declarado. A base limpa é gravada em `sinasc_poa_2018_2022_limpo.csv` e alimenta os painéis e os modelos.

O recorte de sete ou mais consultas é mais exigente do que o mínimo de seis do *Manual técnico* de 2006 (BRASIL, 2006). O SINASC oferece a faixa pronta em `CONSULTAS` = 4; é o critério que a Rede Cegonha passou a usar como adequação quantitativa. O sistema **não** registra exames, imunização, consulta de puerpério nem qualidade da consulta — dimensões que o manual exige e que este trabalho não mede.

## 4.6 Análise Exploratória

A análise exploratória verifica relações e o comportamento das variáveis, para entender o domínio e formar as primeiras hipóteses. É um trabalho de detetive (TUKEY, 1977): um passo para entender os dados e a base do restante do projeto.

Os dados já preparados são importados em *notebook* Python. O Pandas manipula os *dataframes*; Matplotlib e Seaborn geram os gráficos. Não se usa Tableau: os painéis são estáticos, versionados com o código, e reproduzíveis a partir da base limpa.

Três painéis estruturam a exploração:

1. **Pré-natal × cesárea × baixo peso** — distribuição das faixas de `CONSULTAS` e a associação com via de parto e peso ao nascer. Hipótese de trabalho, alinhada a Freitas et al. (2005) no Rio Grande do Sul: mais consultas associadas a **mais** cesárea e a **menos** baixo peso. Isso não é causalidade: quem completa o pré-natal também tende a ter mais acesso a serviços em que a cesárea é mais frequente.
2. **Pré-natal no tempo** — comparação entre pré-pandemia (2018–2019), emergência nacional (2020–2021) e 2022 (encerramento da ESPIN), com cobertura 7+, pré-natal insuficiente e início no primeiro trimestre (`MESPRENAT` ≤ 3).
3. **População negra** — os mesmos indicadores segundo raça/cor da mãe (branca, negra, outra), inclusive a cesárea **restrita** a quem fez sete ou mais consultas, para ver se o diferencial de via de parto some quando a quantidade de pré-natal se iguala.

A leitura dos painéis é descritiva. Os números, as figuras e a discussão com a literatura ficam no Capítulo 5.

## 4.7 Aprendizado Não Supervisionado

O objetivo do aprendizado não supervisionado é encontrar padrões em dados sem rótulo. Nesta etapa o agrupamento explora perfis que não aparecem com clareza nas tabelas da análise exploratória.

O algoritmo aplicado é o K-Médias. Antes da execução, selecionam-se atributos **contínuos** do perfil da gestação (idade da mãe, número de consultas, semanas e peso) e normalizam-se as escalas. Raça/cor, cesárea e baixo peso **não** entram na distância: servem para ler os grupos depois, evitando que o algoritmo apenas reproduza os painéis da seção 4.6. O valor de *k* é escolhido com o método do cotovelo. Diferentes combinações de variáveis contínuas podem ser testadas.

As visualizações dos agrupamentos são geradas com Seaborn, no mesmo ambiente dos painéis da seção 4.6. O detalhamento dos atributos usados, do *k* escolhido e da leitura dos clusters é relatado no Capítulo 5.

## 4.8 Aprendizado Supervisionado

A etapa de aprendizado supervisionado constrói um modelo que, a partir de exemplos rotulados, prevê o rótulo de novos casos (MONARD; BARANAUSKAS, 2003). Há dois tipos clássicos: classificação (classe) e regressão (valor contínuo).

Este trabalho utiliza **classificação**. O primeiro modelo prevê a via de parto (`CESAREA`). Um segundo modelo, se for o caso, prevê baixo peso ao nascer. A interpretabilidade importa: além da acurácia, interessa quais atributos o modelo usa (idade da mãe, escolaridade, consultas, raça/cor, paridade, grupo de Robson, quando disponível). Árvores e florestas são mais fáceis de ler do que redes neurais; essa leitura ajuda a dialogar com o domínio de saúde, sem tratar importância de atributo como causa.

Os algoritmos considerados são os mesmos da linha de trabalhos de classificação tabular: KNN, árvore de decisão, floresta aleatória e *gradient boosting*. Comparam-se matriz de confusão, acurácia, precisão, revocação e, em classes desbalanceadas, métricas balanceadas.

O processo de treino é o seguinte. Antes da validação, separa-se um conjunto de **teste** que não entra no ajuste de hiperparâmetros. Como os nascimentos são eventos no tempo, o teste é **cronológico**: anos mais recentes ficam fora do treino, para reduzir vazamento temporal (o pré-natal de 2022 começa em 2021; a emergência atravessa 2020–2022). No treino, a normalização usa só a estatística do conjunto de treino; o teste e a validação reutilizam esses valores. A Figura 4.1 resume essa sequência.

**Figura 4.1** — Etapas para geração dos modelos de aprendizado supervisionado.

```
Base limpa
    ↓
Separação cronológica (treino / teste)
    ↓
Validação cruzada no treino
    ↓
Normalização (estatística do treino)
    ↓
Otimização de hiperparâmetros
    ↓
Teste no conjunto reservado
    ↓
Avaliação (métricas + importância de atributos)
```

Fonte: Elaborado pela autora.

### 4.8.1 Validação Cruzada

A validação cruzada reduz o risco de superajuste e dá mais confiança às métricas. Entre as variantes de *k-fold*, o estratificado equilibra as classes entre as partições; o `TimeSeriesSplit` respeita a ordem temporal.

Neste trabalho, a divisão **externa** treino/teste é cronológica. Dentro do treino, a validação pode ser estratificada, porque a cesárea e o baixo peso são classes com prevalência distinta. A escolha final, e o número de *folds*, são registrados no Capítulo 5.

### 4.8.2 Otimização dos Hiperparâmetros

Depois da avaliação inicial, os hiperparâmetros podem ser ajustados (busca em grade, busca aleatória ou busca heurística). Define-se uma métrica a otimizar — por exemplo acurácia balanceada, se as classes forem desiguais — e um espaço de valores. Comparam-se os modelos antes e depois do ajuste.

### 4.8.3 Teste do Modelo

Com os hiperparâmetros definidos, o modelo é avaliado no conjunto de teste, separado **antes** da validação cruzada e do ajuste. É esperado que o desempenho no teste seja um pouco inferior ao da validação: são dados que o modelo não viu. Esse passo é o que aproxima o uso em anos novos da série.

### 4.8.4 Avaliação dos Resultados

Comparam-se as métricas entre algoritmos, verifica-se o que ficou dentro e fora do esperado, e se o modelo é simples o bastante para ser relatado. A importância dos atributos é lida junto com a análise exploratória: um modelo que aponta consultas, raça/cor ou escolaridade não “prova” discriminação no parto; mostra associação preditiva no recorte de Porto Alegre, 2018–2022, a ser discutida com a literatura e com os limites do SINASC.
