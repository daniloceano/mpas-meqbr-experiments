# MEQ-03 — Decisão científica de seleção da configuração

**Status:** concluída; EXP03 selecionado para prosseguir às próximas simulações.

> **Nota (11/11/2026):** a seleção foi **reaberta** para reavaliação com o SODAR EOSOLAR P1 — ver [`DEC-MEQ-002`](#registro-de-decisão-dec-meq-002) ao final. O texto abaixo e a `DEC-MEQ-001` são preservados como histórico; até nova decisão ratificada, EXP03 permanece como a seleção registrada, sob reavaliação.

**Decisão (10 de novembro de 2026):** o pesquisador comunicou a decisão conjunta com seu supervisor de adotar **EXP03 (malha oval MEQ-02A)** como melhor candidato para a etapa seguinte. Trata-se da ratificação de uma escolha científica apoiada na evidência disponível, **não** de demonstração de superioridade universal da configuração em todas as condições climatológicas.

## Base da decisão

- **Observação offshore:** EXP03 apresentou o desempenho mais forte no agregado dos experimentos válidos. Frente a EXP01, mostrou redução do erro quadrático detectável em LPI/2022 nas alturas de 50 e 100 m; nos outros seis contrastes principais não houve diferença detectável, o que não demonstra equivalência.
- **Valor agregado:** a 100 m, a habilidade relativa ao ERA5 baseada em MSE foi de aproximadamente +0,39 em P0/2021 e +0,43 em LPI/2022 para EXP03, com intervalos documentados nas tabelas de validação.
- **Alternativas:** EXP01 manteve o mérito de menor domínio/custo e ganho consistente sobre CTL; EXP02 teve desempenho competitivo em P0. EXP04 não demonstrou ganho detectável em relação a EXP01, e o ramo cumulativo EXP05/EXP06 não demonstrou benefício consistente.
- **Geometria e custo:** EXP03 possui 102.968 células versus 76.813 em EXP01 (aproximadamente +34% de células). Esse aumento não equivale automaticamente a +34% de custo real; os históricos utilizaram diferentes números de ranks e não substituem benchmark controlado.

## Limitações preservadas

1. Validação principal baseada em P0/novembro de 2021 e LPI/outubro de 2022, não em uma série observacional multianual.
2. Comparações de erros pareadas por horas comuns, com bootstrap em blocos de 24 h, 2.000 reamostragens e IC95%; múltiplos contrastes exploratórios sem ajuste global de multiplicidade.
3. Sensibilidade relevante à célula oceânica escolhida perto de LPI; a célula mais próxima foi definida sem otimizar pelo desempenho.
4. Diferenças entre domínios, geometria e forçantes não permitem atribuição causal isolada de todo o ganho ao desenho oval.
5. A seleção representa compromisso entre qualidade observacional, coerência física e viabilidade, deliberado pelo pesquisador e supervisor.

## Encerramento e próxima frente

A **MEQ-03 está cientificamente encerrada**, com EXP03 selecionado. Não há autorização implícita para iniciar simulações multianuais, alterar o código-fonte do MPAS ou modificar os dados.

> **Nota (11/11/2026):** o encerramento acima foi revertido pela `DEC-MEQ-002`; a MEQ-03 está em andamento — reavaliação com SODAR.

A próxima frente operacional é **MEQ-05**, com benchmark reprodutível de paralelismo na malha/configuração EXP03, estimativa de custo para as integrações multianuais e verificação de recursos antes da MEQ-06. A MEQ-04 (valor agregado sobre ERA5) mantém seu escopo científico próprio.

O relatório HTML v2 contém as evidências já validadas, mas sua conclusão, escrita antes desta ratificação, ainda pode declarar que nenhuma configuração foi selecionada. Atualizar o texto de decisão no **template fonte** e regenerar o HTML via Swell é um ajuste editorial subsequente; não implica refazer os cálculos.

> **Nota (11/11/2026):** pendência atendida no PR #9 (merge `784e9bc`). O veredito da síntese do HTML v2 passou a registrar a adoção da EXP03 (DEC-MEQ-001) e as ressalvas, o validador exige esse texto, e o relatório foi regenerado no Swell sem recalcular resultados.

## Evidências versionadas

- [Métricas LiDAR](../results/tables/site_metrics.csv)
- [Testes pareados](../results/tables/pairwise_tests_current.csv)
- [Síntese comparativa](../results/tables/selection_summary_current.md)
- [Valor agregado frente ao ERA5](../results/tables/era5_added_value_current.csv)
- [Sensibilidade espacial](../results/tables/cell_sensitivity.csv)
- [Custos históricos](../results/tables/runtime_metrics.csv)
- [Relatório técnico HTML](../results/report/index.html)

**Registro:** decisão humana comunicada em conversa de 10/11/2026; os resultados e suas limitações derivam dos produtos versionados e não de simulações adicionais.

## Registro de decisão `DEC-MEQ-001`

Entrada no formato da seção 7 do [ROADMAP](ROADMAP.md). Resume e remete às seções acima; não as substitui.

- **Identificador:** `DEC-MEQ-001`
- **Data:** 10/11/2026
- **Frente:** MEQ-03 — Validação e seleção científica da configuração
- **Enunciado:** adotar EXP03 (malha oval `meqbr_05km_oval_meq02a`, OISST diária corrigida, caixa ERA5 ampliada) como configuração para as próximas simulações; escolha apoiada na evidência disponível, sem demonstração de superioridade universal.
- **Responsável pela aprovação:** o pesquisador, em decisão conjunta com seu supervisor.
- **Alternativas consideradas:** EXP01, EXP02, EXP04 e o ramo EXP05/EXP06 (ver “Base da decisão”).
- **Justificativa:** ver “Base da decisão”.
- **Fontes:** este documento e as tabelas listadas em “Evidências versionadas”; ratificação no commit `8394fbb`; encerramento da MEQ-03 no roadmap em `085f96c`; reconciliação do roadmap v1.1 no PR #7 (merge `c2e15cd`).
- **Limitações:** as cinco listadas em “Limitações preservadas”.
- **Consequências:** MEQ-03 encerrada; MEQ-05 passa a ser a próxima frente operacional, sobre a configuração EXP03; nenhuma autorização implícita para simulações multianuais, alterações no código do MPAS ou nos dados; o texto de decisão do relatório HTML v2 segue pendente de atualização editorial (atendida em 11/11/2026, PR #9, merge `784e9bc`).
- **Condição de revisão:** nova decisão do pesquisador e do supervisor, registrada em entrada `DEC-MEQ-NNN` que referencie esta, por exemplo diante de custo inviável medido na MEQ-05 ou de evidência observacional adicional contrária. Esta entrada não é apagada. Condição de revisão aprovada pelo pesquisador em 11/11/2026.

## Registro de decisão `DEC-MEQ-002`

Reabertura da seleção registrada na `DEC-MEQ-001`. Entrada no formato da seção 7 do [ROADMAP](ROADMAP.md); a `DEC-MEQ-001` acima não é apagada nem alterada.

- **Identificador:** `DEC-MEQ-002`
- **Data:** 11/11/2026
- **Frente:** MEQ-03 — Validação e seleção científica da configuração
- **Referencia:** `DEC-MEQ-001` (reabre; não substitui enquanto não houver nova seleção ratificada).
- **Enunciado:** reavaliar a seleção da MEQ-03 incluindo o SODAR MFAS/Scintec da estação EOSOLAR P1 (Maranhão; lat −2,7249, lon −42,5752; ~4,1 km do P0; 10/11/2021–09/10/2022; resolução de 10 min; 30–280 m). O SODAR entra no pipeline completo, com peso igual ao LiDAR, mesmo que isso altere a conclusão. A nova seleção final exigirá ratificação conjunta do pesquisador e do supervisor.
- **Responsável pela aprovação:** o pesquisador (responsável), em 11/11/2026. A nova seleção final dependerá de ratificação conjunta com o supervisor.
- **Alternativas consideradas:** não especificadas na comunicação da decisão.
- **Justificativa:** a condição de revisão da `DEC-MEQ-001` prevê nova decisão diante de evidência observacional adicional; o SODAR P1 é uma fonte observacional não utilizada na seleção anterior.
- **Fontes:** decisão comunicada pelo responsável em 11/11/2026; roadmap v1.2 (`research/ROADMAP.md`, MEQ-03) e entrada datada de 11/11/2026 em `SCIENTIFIC_NOTES.md`, publicados pelo PR da branch `docs/meq-03-reopening-sodar`.
- **Limitações:** nenhuma análise com SODAR existe ainda; os resultados da `DEC-MEQ-001` não foram recalculados. Pelas datas informadas, a série do SODAR (10/11/2021–09/10/2022) cobre apenas parte das janelas de análise atuais (01/11–01/12/2021 e 01/10–01/11/2022), o que deve ser verificado na implementação. As cinco limitações da `DEC-MEQ-001` continuam válidas para as evidências existentes.
- **Consequências:** MEQ-03 passa a **em andamento — reavaliação com SODAR (DEC-MEQ-002)**; MEQ-05 passa a depender da conclusão da reavaliação; MEQ-04 será atualizada para a configuração resultante. Entregas da reavaliação, **registradas e não implementadas nesta decisão:** síntese do HTML principal em três visões (LiDAR/SODAR, INMET e geral) e explicitação da resolução temporal das comparações. **Decisão pendente da reavaliação:** renomeação de sítios proposta (P0 → ML, SODAR P1 → MS, LPI inalterado), não aplicada. Nenhuma autorização implícita para simulações, alterações no código do MPAS ou nos dados.
- **Condição de revisão:** encerra-se com nova entrada `DEC-MEQ-NNN` que registre a seleção final ratificada conjuntamente pelo pesquisador e pelo supervisor e referencie esta e a `DEC-MEQ-001`. Esta entrada não é apagada.

## Registro de decisão `DEC-MEQ-003`

Exclusão do SODAR P1 da reavaliação aberta pela `DEC-MEQ-002`. Entrada no formato da seção 7 do [ROADMAP](ROADMAP.md); a `DEC-MEQ-001` e a `DEC-MEQ-002` acima não são apagadas nem alteradas.

- **Identificador:** `DEC-MEQ-003`
- **Data:** 12/11/2026
- **Frente:** MEQ-03 — Validação e seleção científica da configuração
- **Referencia:** `DEC-MEQ-002` (retira o SODAR do escopo da reavaliação); `DEC-MEQ-001` (permanece a seleção vigente).
- **Enunciado:** o SODAR MFAS/Scintec da estação EOSOLAR P1 (lat −2,724877, lon −42,575182; arquivo `P1_SODAR.mat`, MD5 `dfb33de066d7778e3397bdb0da969bb7`; apenas cópias locais, sem cópia no Swell) **não entra** na validação nem na seleção da configuração.
- **Responsável pela aprovação:** o pesquisador responsável, em 12/11/2026.
- **Alternativas consideradas:** incorporar o SODAR ao pipeline completo com peso igual ao LiDAR, como previsto na `DEC-MEQ-002`.
- **Justificativa** (diagnóstico somente leitura feito pelo Claude Code em 12/11/2026, sem alteração de código ou dados):
  - **Mesma célula MPAS que o LiDAR P0** nas malhas `meqbr_05km` (CTL; célula 11711) e `meqbr_05km_oval_meq02a` (EXP03; célula 12266). **Exceção:** na malha `meqbr_05km_buf` (EXP02) as células diferem — SODAR na célula 68064 (`ocean_only=True`; 3,40 km) e P0 na 44747.
  - **Redundância com o P0:** correlação horária da velocidade a 100 m r = 0,87 (n = 771), com pico na defasagem 0; ~4,1 km de distância; mesmo período em 2021.
  - **Amostra curta:** a 100 m, 478 de 721 h válidas na janela de 2021 (a série começa em 10/11/2021 17:20) e 201 de 745 h na de 2022 (termina em 09/10/2022 08:30).
- **Fontes:** decisão comunicada pelo responsável em 12/11/2026; relatório de diagnóstico do Claude Code de 12/11/2026 (origin/main `20c048c`; malhas e proveniência lidas no Swell, somente leitura).
- **Limitações:** o diagnóstico não verificou o fuso absoluto do SODAR (só o alinhamento com o P0), o significado dos campos `error`/`bck` nem a posição do instrumento em relação à costa. Essas questões ficam encerradas por não serem mais necessárias.
- **Consequências:** `DEC-MEQ-001` inalterada e vigente (EXP03); a renomeação de sítios proposta na `DEC-MEQ-002` (P0 → ML, SODAR P1 → MS) não é aplicada; as entregas da reavaliação ligadas ao SODAR deixam de ser necessárias. Nenhuma alteração de código, configuração, dados ou resultados.
- **Pendências independentes do SODAR** (registradas, não corrigidas):
  1. `src/mpas_meqbr/obs.py`, `to_hourly`: usa `round("h")`, que arredonda as meias-horas para a hora par. As horas pares recebem 7 amostras de 10 min e as ímpares 5, divergindo da docstring `[t − 30 min, t + 30 min)` (6 amostras). O `window_minutes` de `config/sites.yaml` não é usado (`src/mpas_meqbr/pairing.py:87`). Afeta P0 e LPI na base da `DEC-MEQ-001`; efeito nas métricas não medido.
  2. Origem da EXP03: a proveniência no Swell (`runs/meqbr_05km_oval_meq02a/provenance/MEQ-02B_execution_record.txt`: `configuration_reference=EXP01 corrected`; `run_oval_2021.sh:2`) diverge de `parent: EXP02` em `config/experiments.yaml`. O `runs/meqbr_05km/EXPERIMENTS.md` não registra a EXP03.
     > **Nota (13/11/2026):** pendência resolvida por decisão do pesquisador: a EXP03 tem **linhagem dupla** — configuração do modelo herdada da EXP01 (namelist e streams arquivados idênticos aos da EXP01, exceto os nomes de arquivos da malha) e pré-processamento herdado da EXP02 (condições iniciais e de fronteira do ERA5 na caixa larga `15/-64/-16/-24`); a OISST diária corrigida é comum às duas. Evidência: `docs/provenance/MEQ-02D-experimental-configurations.md`. Versões anteriores atribuíam a EXP03 apenas à EXP02 (README/config) ou à EXP01 (relatório HTML). O texto original desta entrada é preservado.
  3. Fusos não documentados para o P0 e para as janelas de `config/experiments.yaml` (o LPI está documentado como convertido de UTC−03 para UTC).
- **Condição de revisão:** encerramento da reabertura com nova entrada `DEC-MEQ-NNN` que mantenha (ou substitua) a `DEC-MEQ-001`, após decidir o tratamento da pendência 1. Esta entrada não é apagada.

> **Nota (13/11/2026) — verificação da sobreposição SODAR × P0 e do fuso.** Verificação somente leitura, feita depois de o operador do instrumento informar ao pesquisador que os dois instrumentos mediram em períodos distintos. O texto e a conclusão da `DEC-MEQ-003` acima ficam inalterados.
>
> - **Sobreposição:** pelos timestamps dos arquivos, SODAR e P0 se sobrepõem de 10/11/2021 17:00 a 13/12/2021 14:00 (790 h). Há **771 h simultâneas válidas a 100 m** (473 em novembro e 298 em dezembro), ou 97,6 % do intervalo, em 9 trechos contínuos, com lacuna máxima de 4 h.
> - **Correlação:** **r = 0,869** foi reproduzido de forma independente, com o mesmo n = 771. A correlação cai para 0,737 em −1 h e 0,774 em +1 h, e para 0,338 em −24 h e 0,290 em +24 h. Portanto, os dois registraram o mesmo tempo atmosférico simultaneamente, e o resultado não vem só do ciclo diurno. Com o bin centrado de `to_hourly` (`round('h')`), dá n = 770 e r = 0,870.
> - **"Períodos distintos":** a afirmação corresponde ao **LiDAR P1** (Windcube, campanha **FC1**, 16/09–08/11/2021; `P1_Lidar_export.ipynb`) e ao **SODAR** (campanhas **FC2–FC6**, "continuous from 2021-11-09"; atributo `field_campaign` em `P1_Sodar_export.ipynb`). Não corresponde ao par SODAR × P0. O P0 começa em 09/11/2021 14:00, 23,5 h após o fim do LiDAR P1. Os metadados da pasta não registram se o P0 é o mesmo Windcube deslocado; isso não foi verificado.
> - **Fuso:** o P0 é UTC, confirmado pelo operador ao pesquisador em 13/11/2026; isso resolve, para o P0, a pendência 3 acima. O SODAR é UTC **por inferência**: alinha-se com o P0 na defasagem 0, com resolução de cerca de 1 h. Não foi verificado, em nenhum dos dois, se o carimbo marca o início ou o fim do intervalo de 10 min. Ver `docs/data_sources.md`, seção 7.
> - **Limitação — controle de qualidade assimétrico:** o P0 entra com `avail ≥ 80` e velocidade entre 0 e 40 m/s; o SODAR, só com descarte de NaN e de timestamps duplicados (sem filtro por `error` nem por faixa).
> - **Script original temporário:** o r = 0,87 (n = 771) citado acima veio de um script temporário (`/tmp/meqdiag_sodar/b5.py`, 12/11/2026), apagado ao fim do diagnóstico e nunca versionado. A verificação está agora versionada em [`scripts/06_audit/verify_sodar_p0_overlap.py`](../scripts/06_audit/verify_sodar_p0_overlap.py). O script só lê os arquivos, recebe os caminhos como argumentos e imprime na saída padrão, sem gravar nada. Arquivos usados: SODAR MD5 `dfb33de066d7778e3397bdb0da969bb7`; P0 MD5 `2ae6c60b0a72ebc40ab58b34e7c68e0c`.

> **Nota (02/01/2027) — o arquivo do P0 está em UTC−3, não em UTC (MEQ-07.2).** O barômetro do próprio LiDAR só acompanha a pressão da EXP03 com +3 h (r = 0,955; 0,433 sem correção); o do LiDAR P1 dá o mesmo resultado em 52 dias. Isso contraria a informação do operador de 13/11/2026, que deve ser consultado de novo. O SODAR usa o mesmo relógio do P0. Os textos e as decisões acima ficam como foram escritos.
>
> **Efeito na seleção (P0, nov/2021; Porto-Ilha não muda).** Com a correção, EXP01, EXP02, EXP03 e EXP04 ficam com RMSE entre 1,85 e 1,91 m/s a 100 m, sem diferença detectável entre a EXP03 e as outras três nas quatro alturas. Antes a EXP03 superava o CTL nas quatro alturas; agora só em 150 e 200 m. Continua superando EXP05 e EXP06 em todas. Nenhum experimento supera a EXP03 no P0, e ela segue com o menor RMSE em Porto-Ilha. O que sustentava a `DEC-MEQ-001` em Porto-Ilha permanece; o apoio do P0 fica mais fraco. Tabelas em `results/tables/`; as originais, usadas nesta decisão, estão em `results/tables/p0_clock_original/`. Cabe ao pesquisador dizer se a decisão precisa ser revista.

## Registro de decisão `DEC-MEQ-004`

Tratamento da divergência de `to_hourly` (pendência 1 da `DEC-MEQ-003`) e encerramento da reabertura da MEQ-03. Entrada no formato da seção 7 do [ROADMAP](ROADMAP.md); a `DEC-MEQ-001`, a `DEC-MEQ-002` e a `DEC-MEQ-003` acima não são apagadas nem alteradas.

- **Identificador:** `DEC-MEQ-004`
- **Data:** 12/11/2026
- **Frente:** MEQ-03 — Validação e seleção científica da configuração
- **Referencia:** `DEC-MEQ-003` (resolve a pendência 1 e atende à condição de revisão); `DEC-MEQ-002` (encerra a reabertura); `DEC-MEQ-001` (mantida).
- **Enunciado:** a divergência de `to_hourly` é registrada como **limitação**; código e resultados não são alterados.
- **Responsável pela aprovação:** o pesquisador responsável, em 12/11/2026.
- **Alternativas consideradas:** corrigir `to_hourly` e recalcular as métricas de P0 e LPI.
- **Descrição da divergência:** `src/mpas_meqbr/obs.py::to_hourly` atribui cada amostra à hora com `round("h")`. Amostras exatamente em :30 vão para a hora par (arredondamento do pandas), de modo que as horas pares agregam 7 amostras de 10 min (t − 30 a t + 30 min) e as ímpares 5 (t − 20 a t + 20 min), em vez das 6 de `[t − 30 min, t + 30 min)` descritas na docstring. O `window_minutes` de `config/sites.yaml` não é usado (`src/mpas_meqbr/pairing.py:87`). As janelas permanecem centradas na hora; o efeito nas métricas não foi medido. Afeta P0 e LPI, base da `DEC-MEQ-001`.
- **Fontes:** decisão comunicada pelo responsável em 12/11/2026; pendência 1 da `DEC-MEQ-003`.
- **Limitações:** o efeito da divergência nas métricas e na seleção não foi quantificado. A docstring de `to_hourly` e a descrição do pareamento em `docs/validation_protocol.md` continuam descrevendo a janela de 6 amostras; esta última passa a remeter a esta entrada.
- **Consequências:** `DEC-MEQ-001` mantida (`EXP03`, malha oval `meqbr_05km_oval_meq02a`); MEQ-03 **encerrada**. Nenhuma alteração de código, configuração, dados ou resultados. Uma correção futura de `to_hourly` exige decisão própria e recálculo com trilha de proveniência. As pendências 2 e 3 da `DEC-MEQ-003` (origem da `EXP03`; fusos não documentados de P0 e `config/experiments.yaml`) seguem registradas como não bloqueantes.
- **Condição de revisão:** nova entrada `DEC-MEQ-NNN` que autorize a correção de `to_hourly` ou substitua a `DEC-MEQ-001`. Esta entrada não é apagada.

## Registro de decisão `DEC-MEQ-005`

Configuração de paralelismo da produção climatológica, a partir do benchmark da MEQ-05. Entrada no formato da seção 7 do [ROADMAP](ROADMAP.md); as entradas `DEC-MEQ-001` a `DEC-MEQ-004` acima não são apagadas nem alteradas.

- **Identificador:** `DEC-MEQ-005`
- **Data:** 17/11/2026
- **Frente:** MEQ-05 — Benchmark de paralelismo e viabilidade computacional (consequência para a MEQ-06)
- **Referencia:** `DEC-MEQ-001` (configuração `EXP03`, malha `meqbr_05km_oval_meq02a`, cujo paralelismo é dimensionado aqui).
- **Enunciado:** a MEQ-06 começa com **1 ano a 90 processos compactos** (45 núcleos físicos × 2 tarefas SMT, 11 núcleos livres no nó de 56), com **fixação explícita de processos** a núcleos.
- **Responsável pela aprovação:** o pesquisador responsável e o supervisor, em 17/11/2026.
- **Alternativas consideradas:** 90 processos espalhados (um por núcleo físico, sem SMT concentrado) e 112 processos (nó inteiro com SMT).
- **Justificativa:** vazão medida no ensaio complementar MEQ-05.5 (`results/tables/meq05_5_parallel_benchmark_complement.csv`; registro em `docs/provenance/MEQ-05.5-benchmark-complement-record.md`; relatório `results/report/meq05_parallel_benchmark.html`) e a necessidade de manter a máquina utilizável por terceiros, deixando 11 núcleos livres.
- **Fontes:** decisão comunicada pelo pesquisador em 17/11/2026; MEQ-05.5 (PR #21, merge `5e740cf`) e MEQ-05.6 (PR #22, merge `479ea2d`); registro da conclusão no ROADMAP (PR #23, merge `aee207f`).
- **Limitações:** medições em janelas de 3 h a partir de restart, não em rodada longa; **invariância numérica dos resultados com o número de processos não testada**; nó compartilhado, sujeito a interferência de outros usuários.
- **Consequências:** a mesma configuração (90 compactos, fixação explícita) é usada em toda a MEQ-06, para comparabilidade entre anos. Este registro **não autoriza abrir a MEQ-06**: a abertura depende das decisões pendentes listadas na frente MEQ-06 do ROADMAP.
- **Condição de revisão:** desempenho medido na rodada longa muito diferente do previsto pelo benchmark. Esta entrada não é apagada.

## Registro de decisão `DEC-MEQ-006`

Período da produção climatológica da `EXP03` e extensão do escopo de 1 ano da `DEC-MEQ-005`. Entrada no formato da seção 7 do [ROADMAP](ROADMAP.md); as entradas `DEC-MEQ-001` a `DEC-MEQ-005` acima não são apagadas nem alteradas. Plano de execução em [`MEQ-06-production-plan.md`](MEQ-06-production-plan.md).

- **Identificador:** `DEC-MEQ-006`
- **Data:** 19/11/2026
- **Frente:** MEQ-06 — Integrações climatológicas
- **Referencia:** `DEC-MEQ-005` (estende o escopo de 1 ano; mantém o restante); `DEC-MEQ-001` (configuração `EXP03`); `DEC-MEQ-003` (complementa quanto ao SODAR P1).
- **Enunciado:**
  1. **Início da produção:** 2021-11-01 00 UTC, com spin-up desde 2021-10-21 00 UTC (11 dias, descartados), como na perna 2021 das rodadas validadas.
  2. **Duração aberta**, avançando em trechos mensais por restart. **Pontos de decisão:** 2023-06-30, 2023-11-30 e 2025-01-31. Seguir além de cada ponto exige nova autorização do responsável.
  3. **Escopo:** esta entrada substitui apenas o escopo de 1 ano da `DEC-MEQ-005`; o restante da `DEC-MEQ-005` continua valendo: 90 processos compactos com fixação explícita e a mesma configuração do início ao fim.
  4. **Rodada existente de out–nov/2021** (60 processos, sem fixação): **não** é emendada à produção. Serve de referência: nov/2021 é refeito a 90 processos e comparado com ela (teste de invariância entre 60 e 90 processos, pendente na `DEC-MEQ-005`).
  5. **Validação final:** nov/2021 e out/2022 são meses "dentro da amostra" (usados na seleção MEQ-03); os demais são independentes. Os resultados dos dois grupos são reportados em separado.
  6. **SODAR P1:** não foi usado na seleção (`DEC-MEQ-003`), mas será usado na validação final, porque cobre períodos sem LiDAR. Complementa a `DEC-MEQ-003`.
  7. **ANM-1/PPE1A:** qualificada por avaliação independente, segundo o responsável. Altura do anemômetro e fuso ainda não informados.
- **Responsável pela aprovação:** o pesquisador responsável, com o orientador, em 19/11/2026.
- **Alternativas consideradas:** janelas fixas de 12, 24 ou 36 meses (painel MEQ-06.4), inclusive as de maior total de horas válidas (início em 2023-02/2023-03 para 12 meses), que não contêm meses da seleção nem perfiladores além do LPI.
- **Justificativa:** pelo painel MEQ-06.2/06.4 (`results/obs_availability/candidate_windows_12_24_36.csv`), as janelas com início em 2021-11 estão entre as melhores em horas de perfiladores nas três durações (1ª em 12 meses; a 0,1 % da 1ª em 24 — 19 092 h contra 19 104 h da janela iniciada em 2021-10; empatada em 36 — 27 745 h, igual à iniciada em 2021-10; `results/obs_availability/preoptions.csv`), reúnem P0, SODAR P1 e LPI e os 2 meses da MEQ-04, e alinham o spin-up com a rodada validada de 2021:

  | Janela (início 2021-11-01) | Fim | Horas válidas (total) | Horas de perfiladores | SODAR P1 | ANM-1/PPE1A | Sítios perfiladores | Dias simultâneos | Meses MEQ-04 | Maior lacuna (h) |
  |---|---|---|---|---|---|---|---|---|---|
  | 12 meses | 2022-10-31 | 70 443 | 10 944 | 6 830 | 6 768 | 3 | 121 | 2 | 200 |
  | 24 meses | 2023-10-31 | 153 445 | 19 092 | 6 830 | 14 781 | 3 | 121 | 2 | 251 |
  | 36 meses | 2024-10-31 | 232 026 | 27 745 | 6 830 | 23 213 | 3 | 121 | 2 | 251 |

  A duração aberta com pontos de decisão permite avaliar o custo real antes de comprometer anos adicionais.
- **Fontes:** decisão comunicada pelo responsável em 19/11/2026; painel MEQ-06.2 (PR #30, merge `94d14a8`) e MEQ-06.4 (PR #32, merge `d5e4c88`; ajuste `94f6b0c`); `DEC-MEQ-005`.
- **Limitações:** invariância 60 × 90 ainda não testada (será medida em nov/2021); fuso e altura da ANM-1/PPE1A não informados (horário tratado como UTC no painel); o controle de qualidade do SODAR é mais simples que o do P0 (nota de 13/11/2026 da `DEC-MEQ-003`); custo e disco além do 1º ponto de decisão são projeções do benchmark, não medições da rodada longa.
- **Consequências:** MEQ-06 em andamento com o plano `research/MEQ-06-production-plan.md`. Esta entrada **não autoriza** pré-processamento, testes nem integrações: cada missão (MEQ-06.5, 06.6, 06.7) exige autorização própria.
- **Condição de revisão:** em cada ponto de decisão (continuar, parar ou alterar), por nova entrada `DEC-MEQ-NNN`; ou se o teste 60 × 90 ou o teste de restart indicarem diferença não aceitável. Esta entrada não é apagada.

---

## Registro de decisão `DEC-MEQ-007`

Continuação da produção climatológica da `EXP03` além do ponto de decisão 1. Entrada no formato da seção 7 do [ROADMAP](ROADMAP.md); as entradas `DEC-MEQ-001` a `DEC-MEQ-006` acima não são apagadas nem alteradas.

- **Identificador:** `DEC-MEQ-007`
- **Data:** 28/12/2026
- **Frente:** MEQ-06 — Integrações climatológicas
- **Referencia:** `DEC-MEQ-006` (exerce a decisão prevista no ponto 1; mantém o restante); `DEC-MEQ-005` (90 processos compactos com fixação); `DEC-MEQ-001` (configuração `EXP03`).
- **Enunciado:**
  1. A produção **continua de 2023-06-30 até 2023-11-30** (ponto de decisão 2), a partir do restart de 2023-07-01 00 UTC, com a mesma configuração: física, malha, níveis, passo de tempo, 90 processos, partição, fixação e lista de saída.
  2. **Parada obrigatória em 2023-12-01 00 UTC.** Seguir até 2025-01-31 (ponto de decisão 3) continua exigindo nova autorização.
  3. **Restarts:** os 595 restarts fora da regra de retenção do bloco 1 são mantidos; a remoção será reavaliada ao fim de nov/2023. O restart de 2023-07-01 00 UTC (2 284 781 648 B, MD5 `f5e699504baa15bff830eda888bb86b5`) é o ponto de partida do bloco 2 e não pode ser apagado.
- **Responsável pela aprovação:** o pesquisador responsável, em 28/12/2026.
- **Alternativas consideradas:** parar em 2023-06-30 (ponto de decisão 1) ou seguir direto até 2025-01-31 (ponto de decisão 3).
- **Justificativa:** completar dois ciclos anuais (nov/2021–out/2023). O teste 60 × 90 (nov/2021, 721 h; velocidade do vento, 90 menos 60 processos) mostra **médias mensais equivalentes; sem reprodutibilidade hora a hora**:

  | Altura | Local | Máx. abs. (m/s) | RMS (m/s) | Viés (m/s) | Viés (% da média) |
  |---|---|---|---|---|---|
  | 10 m | Domínio | 14,22 | 0,622 | +0,006 | +0,13 |
  | 10 m | P0 e P1 (mesma célula) | 2,47 | 0,514 | +0,013 | +0,17 |
  | 10 m | LPI | 2,70 | 0,427 | +0,002 | +0,02 |
  | 10 m | ANM | 1,76 | 0,381 | −0,015 | −0,17 |
  | 100 m | Domínio | 16,77 | 0,866 | +0,008 | +0,13 |
  | 100 m | P0 e P1 (mesma célula) | 3,05 | 0,609 | +0,021 | +0,25 |
  | 100 m | LPI | 3,01 | 0,504 | +0,007 | +0,06 |
  | 100 m | ANM | 2,02 | 0,450 | −0,018 | −0,17 |

  O RMS por blocos de 5 dias, a 100 m no domínio, foi 0,86, 0,94, 0,79, 0,76, 0,85 e 0,97 m/s, sem crescimento ao longo do mês. **Hipótese** para a causa, não demonstrada: caos numérico, isto é, crescimento de diferenças de arredondamento que dependem da decomposição do domínio.
- **Fontes:** decisão comunicada pelo responsável em 28/12/2026; `results/provenance/MEQ-06/production/test_60x90/` (`compare_60x90_summary.txt`, commit `df1be91`; viés em `compare_60x90_bias_summary.txt`, MEQ-06.9); integridade da série do bloco 1 em `results/provenance/MEQ-06/production/history_series_check.txt` (PR #41, merge `8e1bfa2`).
- **Limitações:** as rodadas de 60 e 90 processos **não** são idênticas hora a hora: já diferem em 2021-11-01 00, após o spin-up, e a diferença máxima no domínio é grande em células e horas isoladas. O teste cobre um só mês, e o efeito nas métricas de validação contra observações de nov/2021 ainda não foi medido. P0 e P1 caem na mesma célula oceânica do modelo.
- **Consequências:** o pré-processamento do bloco 2 (2023-07-01 00 → 2023-12-01 00 UTC) é feito na MEQ-06.9. Esta entrada **não inicia** a integração: a produção do bloco 2 é a MEQ-06.10, com autorização própria.
- **Condição de revisão:** ao alcançar 2023-12-01 00 UTC, por nova entrada `DEC-MEQ-NNN`; ou antes, se houver instabilidade numérica ou falha no portão da SST. Esta entrada não é apagada.
