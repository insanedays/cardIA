# CardioIA – Fase 1: Batimentos de Dados

### Contexto no projeto

Nesta primeira fase do projeto (Fase 1 – Batimentos de Dados), o objetivo é construir a base multimodal de informações que sustentará o CardioIA como uma plataforma digital inteligente de cardiologia.  

- **Dados numéricos (IoT/Clínicos)**: registros estruturados de pacientes, como idade, sexo, pressão arterial, colesterol e frequência cardíaca. Esses dados são fundamentais para alimentar modelos de predição de risco e apoiar classificações clínicas.  

- **Dados textuais (NLP/LLM)**: documentos científicos, guias clínicos e políticas públicas que servirão como base de conhecimento para módulos de processamento de linguagem natural, permitindo extração de recomendações, resposta a perguntas e análise comparativa entre diretrizes.  

- **Dados visuais (Visão Computacional)**: imagens médicas (radiografias de tórax) que possibilitam treinar algoritmos de detecção e segmentação de anomalias como cardiomegalia, ampliando o alcance do diagnóstico automatizado e da explicabilidade dos modelos.  

Ao integrar essas três frentes, o CardioIA poderá oferecer:
- **Assistente digital cardiológico** com base textual e numérica.  
- **Sistemas de apoio à decisão clínica**, unindo diretrizes médicas e análises de risco.  
- **Monitoramento multimodal** que combina sinais vitais, linguagem clínica e imagens médicas.  
- **Capacidade de generalização** ao comparar recomendações nacionais e internacionais, conectando dados locais e globais.  

## Parte 1 – Dados Numéricos (IoT)

### Fonte
Utilizamos o **Heart Disease Dataset** disponibilizado no [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/45/heart+disease).  
Este conjunto é amplamente empregado em pesquisas médicas e de aprendizado de máquina para classificação de risco de doenças cardíacas.

- **ID no UCI**: 45  
- **Área**: Ciências da Vida (Cardiologia)  
- **Tarefa associada**: Classificação (presença ou ausência de doença cardíaca)  
- **Características**: Multivariado, dados tabulares  
- **Número de instâncias**: 303 pacientes  
- **Número de variáveis**: 14 atributos clínicos + coluna alvo  
- **Tipo de variáveis**: Numéricas (inteiras e contínuas) e categóricas  
- **Coluna alvo**: `target` (0 = ausência, 1 = presença de doença cardíaca)  
- **Valores ausentes**: Sim (algumas variáveis contêm registros faltantes)  

### Variáveis Relevantes (com nomes originais do dataset)
- `age` – **Idade** do paciente (em anos).  
- `sex` – **Sexo** (1 = masculino, 0 = feminino).  
- `trestbps` – **Pressão arterial em repouso** (mmHg).  
- `chol` – **Colesterol sérico** (mg/dL).  
- `thalach` – **Frequência cardíaca máxima atingida**.  
- `fbs` – **Glicemia em jejum** (>120 mg/dL = 1; caso contrário = 0).  
- `cp` – **Tipo de dor no peito** (categórica: 0–3).  
- `exang` – **Angina induzida por exercício** (1 = sim, 0 = não).  
- `oldpeak` – **Depressão do segmento ST induzida por exercício**.  
- `slope` – **Inclinação do segmento ST no pico do exercício**.  
- `ca` – **Número de vasos principais coloridos por fluoroscopia**.  
- `thal` – **Status da talassemia**.  

Essas variáveis foram destacadas por sua relevância clínica na predição de risco cardiovascular.

### Origem dos dados
- **Reais ou simulados**: os dados são **reais**, coletados em quatro centros clínicos (Cleveland, Hungria, Suíça e Long Beach).  
- **Repositório oficial**: [Página do dataset no UCI](https://archive.ics.uci.edu/dataset/45/heart+disease)  
- **Publicação introdutória**:  
  - Detrano, R. et al. *International application of a new probability algorithm for the diagnosis of coronary artery disease.* American Journal of Cardiology, 64(5), 1989.  

### Acesso ao dataset
- O dataset preparado está presente em `data/uci_hearth_disease/uci_hearth_disease.csv` neste repositório.  
- O script `downloard_uci_hearth_disease.py` permite reproduzir o processo e baixar via biblioteca `ucimlrepo` em Python.  
- Este dataset possui 303 registros, portanto cumpre o requisito mínimo de 100 linhas.  

### Nota de governança
Os dados foram coletados em diferentes países, o que pode introduzir **viés populacional** ao treinar modelos generalizáveis. Esse aspecto deve ser considerado no desenvolvimento de aplicações clínicas.

---

## Parte 2 – Dados Textuais (NLP)

### Fontes
Foram selecionados documentos de acesso público relacionados à saúde cardiovascular, diretrizes médicas e políticas de saúde:

1. **Diretrizes Brasileiras de Hipertensão Arterial – 2020 (SBC)**
   - Descrição: Documento científico que orienta diagnóstico, prevenção e tratamento da hipertensão no Brasil, incluindo recomendações clínicas atualizadas.
   - Fonte: Sociedade Brasileira de Cardiologia  
   - URL: [Diretriz SBC 2020 (PDF)](https://departamentos.cardiol.br/sbc-dha/profissional/pdf/Diretriz-HAS-2020.pdf)  
   - Idioma: Português  
   - Possibilidades:  
     - Extração de entidades clínicas (valores de pressão, fatores de risco, classes de medicamentos).  
     - Construção de base estruturada de recomendações (“se... então...”).  
     - Pergunta-resposta automatizada em linguagem natural.  
     - Mapeamento de seções temáticas (diagnóstico, tratamento, adesão, crises).  
     - Comparação temporal com outras diretrizes internacionais.

2. **Linha de Cuidado do Adulto com Hipertensão Arterial Sistêmica – Ministério da Saúde**
   - Descrição: Guia prático do SUS para organizar a atenção integral a pacientes hipertensos, definindo fluxos, níveis de cuidado e protocolos de acompanhamento.
   - Fonte: Ministério da Saúde – Brasil  
   - URL: [Linha de Cuidado HAS (PDF)](https://bvsms.saude.gov.br/bvs/publicacoes/linha_cuidado_adulto_hipertens%C3%A3o_arterial.pdf)  
   - Idioma: Português  
   - Possibilidades:  
     - Extração de fluxos clínico-assistenciais e transformação em workflows digitais.  
     - Classificação de papéis e níveis de cuidado (atenção primária, especializada, emergência).  
     - Identificação de políticas públicas e protocolos oficiais.  
     - Análise de linguagem de políticas para alinhamento com terminologia internacional.  
     - Geração de sumários personalizados para gestores, profissionais e pacientes.
<!-- 
3. **WHO Fact Sheet: Cardiovascular diseases (CVDs)**
   - Descrição: Resumo global da OMS sobre doenças cardiovasculares, abordando prevalência, fatores de risco, prevenção e impacto na mortalidade mundial.
   - Fonte: World Health Organization  
   - URL: [WHO CVD Fact Sheet](https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds))  
   - Idioma: Inglês  
   - Possibilidades:  
     - Extração de dados epidemiológicos globais para dashboards e relatórios.  
     - Tradução automática contextualizada para harmonização com fontes nacionais.  
     - Análise comparativa multilíngue entre políticas da OMS e diretrizes brasileiras.  
     - Detecção de framing narrativo (ênfase em prevenção global vs. protocolos locais).  
     - Treinamento de modelos para classificação binária (risco alto/baixo, prevenção/diagnóstico). -->

---

### Estrutura e armazenamento
- Todos os arquivos foram baixados e organizados em `data/docs`.  
- Para cada PDF é mantido:  
  - O arquivo original.  
  - Registro em `manifest_downloads.json` (título, URL, idioma, licença, caminho local e status).  
  - Reprodução em `.txt`.

### Justificativa e relevância
Esses textos representam **conteúdo clínico, técnico e de políticas públicas** diretamente relacionados à saúde cardiovascular. Podem ser explorados por algoritmos de NLP para:  
- **Extração de entidades médicas** (sintomas, fatores de risco, tratamentos).  
- **Classificação de tópicos** (prevenção, diagnóstico, tratamento, políticas públicas).  
- **Resumo automático** de diretrizes extensas.  
<!-- - **Análise comparativa multilíngue** entre publicações nacionais (pt-BR) e internacionais (en).   -->

### Origem dos dados
- **Reais ou simulados**: documentos **reais**, de instituições oficiais (SBC, Ministério da Saúde, OMS).  
- **Repositórios oficiais**:  
  - SBC: [departamentos.cardiol.br](https://departamentos.cardiol.br/)  
  - Ministério da Saúde: [BVS](https://bvsms.saude.gov.br/)  
  <!-- - WHO: [who.int](https://www.who.int/)   -->

### Acesso aos dados
- Os textos estão organizados neste repositório em `data/docs/`.  
- O script `donwload_cardiology_infos.py` automatiza a coleta a partir de `DEFAULT_SOURCES`.  

---

## Parte 3 – Dados Visuais (VC)

### Fonte
Utilizamos o **CheXlocalize**, um subconjunto anotado do [CheXpert](https://stanfordmlgroup.github.io/competitions/chexpert/), desenvolvido pela Stanford Medicine.  
O CheXlocalize contém **radiografias de tórax** com **anotações em nível de pixel e pontos representativos** realizadas por radiologistas certificados, cobrindo 10 patologias, incluindo **Cardiomegalia**.

- **Número de imagens**: 234 (validação) + 668 (teste) = 902 radiografias  
- **Tipo de exame**: Radiografia de tórax  
- **Patologias anotadas**: Atelectasia, Cardiomegalia, Consolidação, Edema, Cardiomediastino alargado, Lesão pulmonar, Opacidade pulmonar, Derrame pleural, Pneumotórax e Dispositivos de suporte  
- **Formato dos dados**: Imagens (`.jpg/.png`) + máscaras segmentadas (`.png`)  
- **Anotadores**: Dois radiologistas certificados (verdade básica) e três radiologistas adicionais (referência)  
- **Licença**: Acordo de Uso de Pesquisa da Stanford – apenas para fins de pesquisa pessoal e não comercial  
- **Referência oficial**:  
  - Rajpurkar et al., *Benchmarking saliency methods for chest X-ray interpretation*. Nature Machine Intelligence, 2022. [DOI:10.1038/s42256-022-00536-x](https://doi.org/10.1038/s42256-022-00536-x)  
  - Projeto no GitHub: [CheXlocalize](https://github.com/rajpurkarlab/cheXlocalize)  

### Relevância clínica
As imagens permitem treinar e validar algoritmos de **Visão Computacional** capazes de:  
- Detectar automaticamente **cardiomegalia** em radiografias.  
- Segmentar a área afetada, permitindo explicar visualmente o diagnóstico.  
- Comparar diferentes técnicas de explicabilidade (saliency maps, segmentação supervisionada).  

### Origem dos dados
- **Reais ou simulados**: os dados são **reais**, obtidos no CheXpert e anotados por radiologistas.  
- **Repositório oficial**: [GitHub – CheXlocalize](https://github.com/rajpurkarlab/cheXlocalize)  
- **Disponibilidade**: o download exige **registro individual** e aceite do contrato da Stanford.  
- **Restrição importante**: não é permitido compartilhar os arquivos nem os links SAS. Por isso, **nenhuma imagem real foi incluída neste repositório**.  

### Como reproduzir
1. Registrar-se na página oficial do [CheXlocalize](https://github.com/rajpurkarlab/cheXlocalize) e aceitar os termos.  
2. Realizar o download via link SAS fornecido pela Stanford.  
3. Executar o script `download_chexlocalize_azure.py` deste repositório para baixar localmente.  
4. Gerar um subset de 100 imagens com o script `prepare_chexlocalize_cardiomegaly_subset.py`.  
5. Todos os arquivos relacionados a imagens estão organizados em `data/visuais/chexlocalize/`.  

### Observação de governança
Este projeto demonstra apenas o **processo técnico de preparação dos dados**, incluindo código e manifestos.  
A redistribuição de imagens reais é proibida pela licença.  
Como os dados vêm de hospitais dos EUA, há risco de **viés populacional** e limitação de generalização para outras populações.

---

## Observação Final
Todos os dados preparados, manifestos e scripts estão neste **repositório GitHub**, que serve como o link público exigido pela atividade.  
As exceções são os dados visuais (CheXlocalize), cujo download completo depende de registro individual junto à Stanford, em conformidade com a licença de uso.
