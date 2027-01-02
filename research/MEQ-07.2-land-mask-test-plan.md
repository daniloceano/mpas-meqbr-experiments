# MEQ-07.2 — Plano do teste com a máscara terra–mar corrigida

> **Versão:** 1.1, 02/01/2027. **Situação:** arquivos de entrada e roteiros prontos ([`scripts/10_mask_test/`](../scripts/10_mask_test/README.md)); **simulação não iniciada**. Nenhuma recompilação ou geração de malha foi feita. A execução depende de autorização do responsável e de núcleos livres no Swell.
> **Base:** auditoria em [`results/resource_maps/meq07_2/README.md`](../results/resource_maps/meq07_2/README.md).

## Problema

O pré-processador (`src/core_init_atmosphere/mpas_init_atm_static.F`, bloco "CORRECT INCONSISTENT SOIL AND LAND USE DATA") transforma em mar toda célula cujo **solo** dominante é "água", mesmo que o **uso do solo** dominante seja terra. Na malha da `EXP03` isso converte em mar 1.558 células que são majoritariamente terra na base de 1 km; 655 delas não têm nenhum pixel de água. O relevo original é mantido. A regra vem do código público do MPAS, não desta configuração, e atinge também as malhas `meqbr_05km` e `meqbr_05km_buf`, isto é, todos os experimentos.

## Pergunta

Corrigir a máscara melhora o vento em P0 e P1, sobretudo o ciclo diurno, sem piorar Porto-Ilha?

## O que já se sabe (com o relógio corrigido)

Ler a célula de terra vizinha, sem refazer a rodada, já melhora o P1 (SODAR, dez/2021 a set/2022): RMSE de 2,09 para 1,97 m/s e r do ciclo de 0,47 para 0,80. A amplitude diurna continua em metade da medida e o cisalhamento noturno em um terço. A rodada com a máscara corrigida só vale o custo se for além disso; por isso a comparação abaixo também é feita contra a célula de terra vizinha da rodada atual.

## Correção proposta

Nas células em que o uso do solo é terra e o solo é "água", manter a terra e trocar o solo:

1. pelo tipo de solo não aquático mais frequente entre os pixels da própria célula;
2. se não houver, pelo tipo da célula terrestre mais próxima.

Células com uso do solo dominante de água continuam como mar. Na contagem de pixels da auditoria, 1.218 das 1.558 cumprem o critério; nas outras 340 a água é a classe mais frequente, embora ocupe até metade da célula. No arquivo gerado pelo próprio MPAS voltam a ser terra **1.204** células (a diferença são empates e pixels de borda), entre elas a célula usada no P0 e no P1. O solo veio dos pixels da própria célula em 570 e da terra mais próxima em 634. A maior parte fica na Amazônia (1.011 são floresta).

## Conferência dos arquivos preparados (02/01/2027)

[`results/resource_maps/meq07_2/mask_test_inputs_check.csv`](../results/resource_maps/meq07_2/mask_test_inputs_check.csv)

- O `init.nc` de controle, refeito com a `static.nc` original em 1 processo, é idêntico ao da produção, gerado com 60. A cadeia de preparo reproduz a da produção.
- O `init.nc` do teste difere do controle em 18 campos de superfície e solo, só nas 1.204 células recuperadas. A atmosfera inicial é a mesma.
- O `sfc_update.nc` saiu idêntico ao da produção. Na prática, só o `init.nc` muda no experimento.
- Nas células recuperadas, temperatura e umidade do solo, vegetação e temperatura de pele são finitas e plausíveis.

## Experimento

| Item | Valor |
|---|---|
| Rodada | `EXP03` com a nova `static.nc`; todo o resto idêntico (física, forçantes, 90 processos, partição) |
| Refeito (02/01/2027) | `static.nc`, `init.nc`, `sfc_update` (a OISST é preenchida pela máscara). As LBC da produção são reaproveitadas: a rotina que as gera (`init_atm_case_lbc`) não usa a máscara |
| Período | 2021-10-21 a 2021-12-01 (11 dias de spin-up + nov/2021) |
| Por que nov/2021 | LiDAR no P0 e SODAR no P1 ao mesmo tempo; brisa forte; já existe a rodada de referência nas mesmas horas |
| Limite | nov/2021 é mês da seleção (MEQ-03): serve para testar mecanismo, não para estimar desempenho independente |
| Custo | 41 dias simulados; no ritmo da produção (~23 dias simulados por dia), **cerca de 1,8 dia** com 90 processos exclusivos; ~190 GB de history |
| Quando | depois do ponto de decisão 2 (2023-11-30), quando a produção libera os núcleos |

## Critérios, fixados antes da rodada

| Resultado | Leitura |
|---|---|
| No P1 a amplitude diurna a 100 m se aproxima da medida **e** o RMSE cai, com IC de 95 % da diferença fora de zero, tanto contra a célula usada como contra a terra vizinha da rodada atual | a máscara explica parte relevante do erro; avaliar refazer a produção ou corrigir a faixa costeira |
| Muda só a célula local, sem ganho detectável | a máscara é um defeito, mas não a causa principal; investigar camada limite e brisa |
| Porto-Ilha muda mais que 0,1 m/s na média | o efeito chega ao mar: rever os mapas |

## O que o teste não resolve

- Não diz se a climatologia de 20 meses muda; isso exigiria mais meses.
- A decisão de refazer a produção (cerca de 26 dias de máquina para nov/2021–jun/2023) é do responsável.
- A comparação **entre** experimentos da MEQ-03 usou a mesma regra em todas as malhas, então não há indício de que favoreça um deles; isso também não foi testado.
