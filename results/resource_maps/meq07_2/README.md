# MEQ-07.2 — relógio, máscara terra–mar, teste de células no P1 e mapas da produção

Usa a produção da EXP03 (MEQ-06.10) só para leitura: 13.104 arquivos `history`, 2021-11-01 00 a 2023-04-30 23 UTC (18 meses).
A leitura parou antes de mai–jun/2023 por regra de segurança: ver "Parada da leitura". Resultados preliminares, sem conclusão científica aprovada. A situação da MEQ-07 não muda.

## O que foi encontrado

1. **P0 e P1 estavam 3 horas fora.** Os arquivos estão em UTC−3 e eram lidos como UTC. Corrigido na leitura (`obs.EOSOLAR_TO_UTC_H`). Contraria a informação do operador de 13/11/2026, a reconfirmar com ele.
2. **P0 e P1 estão em terra**, a 1,5 km e a cerca de 5,5 km da praia (doi:10.3390/en16145555, doi:10.3390/en15072319). O projeto descrevia o P0 como LiDAR flutuante. Era só texto: não entrava em cálculo.
3. **A célula usada nos dois é mar fictício.** O pré-processador do MPAS troca terra por mar onde o mapa de solos diz "água".
4. **No P1, ler a célula de terra vizinha melhora a EXP03**, mas não resolve a amplitude diurna nem o cisalhamento noturno.
5. **Mapas de 18 meses** (todos os meses do calendário) para o recurso na margem, com o ERA5 nas mesmas horas.

## 1. Relógio (`clock_tide.csv`, `clock_lags.csv`, `clock_shear.csv`)

| Teste | Resultado | O que indica |
|---|---|---|
| Barômetro do LiDAR P1 × pressão da EXP03 (52 dias) | r máximo em +3,0 h (0,928; 0,385 em 0 h) | UTC−3 |
| Barômetro do LiDAR P0 × pressão da EXP03 (1 dia válido) | r máximo em +3,0 h (0,955; 0,433 em 0 h) | UTC−3 |
| Maré semidiurna da pressão no LiDAR P1 | máximo às 9,4 h solares se UTC−3; às 6,4 h se UTC. Cinco estações com UTC conhecido: 9,5 a 10,5 h | UTC−3 |
| SODAR P1 × LiDAR P0, passo de 10 min, quatro subperíodos | r máximo em 0 min | mesmo relógio |
| Hora em que some o cisalhamento noturno no SODAR, cinco trimestres | 7,0 a 8,3 h do arquivo | UTC−3 em todo o registro (em UTC seria antes do nascer do sol) |

A defasagem do vento contra o ERA5 e a EXP03 não decide a questão: a curva é larga e o máximo vai de +1 a +5 h.

Alcance: tabelas da MEQ-07.1 refeitas em `results/site_validation/meq07_1/`; MEQ-03 e MEQ-04.3 recalculadas à parte em `results/tables/p0_clock_utc3/`. O relatório principal (`results/report/index.html`) **ainda usa o relógio antigo no P0**: refazê-lo exige os arquivos do Swell.

## 2. Máscara terra–mar (`mask_summary.csv`, `cells_turned_into_sea.csv`, `site_surface.csv`)

`mpas_init_atm_static.F`, bloco "CORRECT INCONSISTENT SOIL AND LAND USE DATA" (código público do MPAS): se o solo dominante é "água", a célula vira mar, mesmo com uso do solo de terra.

| Malha da EXP03 | |
|---|---:|
| Células de mar que são majoritariamente terra na base de 1 km | 1.558 |
| Dessas, sem nenhum pixel de água | 655 |
| Dessas, com classe de terra dominante | 1.218 |
| Área | 63.118 km² |
| Erro contrário (terra no modelo, água na base) | 3 |
| Na caixa dos mapas | 420 |

A regra atinge também `meqbr_05km` (1.534) e `meqbr_05km_buf` (1.599), ou seja, todos os experimentos. Porto-Ilha, ANM-1 e estações não são afetados. Não é um deslocamento da malha: o melhor ajuste é o de deslocamento nulo.

## 3. Teste de células (`cell_scores.csv`, `cell_cycles.csv`, `cell_shear.csv`, `cells.csv`)

A 100 m, meses fora da seleção. Skill sobre a célula usada, com sorteio de dias inteiros. A comparação principal é a da terra **mais próxima**, definida antes; as outras ficam como sensibilidade.

| P1, SODAR, 6.159 h | RMSE | r | Amplitude (medida: 1,88) | r do ciclo | Skill sobre a usada | Skill sobre o ERA5 |
|---|---:|---:|---:|---:|---:|---:|
| Usada (mar fictício, 2,2 km) | 2,09 | 0,64 | 0,89 | 0,47 | — | −0,17 [−0,29; −0,06] |
| Terra, 1ª (3,0 km) | 1,97 | 0,66 | 1,04 | 0,80 | 0,11 [0,08; 0,13] | −0,04 [−0,14; 0,04] |
| Terra, 2ª (5,1 km) | 2,04 | 0,65 | 0,82 | 0,56 | 0,04 [0,03; 0,05] | −0,12 [−0,24; −0,02] |
| Terra, 3ª (7,4 km) | 1,93 | 0,67 | 1,17 | 0,81 | 0,15 [0,11; 0,18] | 0,00 [−0,09; 0,08] |
| Mar real (6,8 km) | 2,16 | 0,62 | 0,86 | 0,04 | −0,08 [−0,09; −0,06] | −0,26 [−0,39; −0,14] |
| ERA5 | 1,93 | 0,74 | 0,85 | −0,24 | 0,14 [0,06; 0,23] | — |

- Por estação do ano, a terra mais próxima ganha em MAM (0,04), JJA (0,17) e SON (0,33); em DJF não há diferença detectável.
- O LiDAR do P1 (1 a 8/11/2021, 184 h, mês da seleção) aponta o mesmo: 0,12 [0,01; 0,26].
- No P0 (dez/2021, 306 h) a terra mais próxima fica a 5,7 km e piora: −0,07 [−0,09; −0,04].
- Cisalhamento noturno no P1 (20–5 h, 50–150 m): 0,30 medido; 0,04 na célula usada; 0,09 na terra mais próxima. A falta de estabilidade noturna não é só da máscara.
- Com o relógio antigo este mesmo teste dava "trocar de célula não muda nada": o erro de 3 h escondia o efeito.

O teste troca a célula lida. Não mostra o que aconteceria se a máscara fosse corrigida antes da rodada; para isso há o plano em [`research/MEQ-07.2-land-mask-test-plan.md`](../../../research/MEQ-07.2-land-mask-test-plan.md).

## 4. Mapas

| Distância da terra | WPD EXP03 (W/m²) | WPD ERA5 | Diferença | Velocidade EXP03 / ERA5 (m/s) |
|---|---:|---:|---:|---:|
| 0–20 km | 407 | 276 | +47 % | 7,8 / 6,9 |
| 20–50 km | 444 | 370 | +20 % | 8,1 / 7,8 |
| 50–100 km | 417 | 388 | +7 % | 7,9 / 7,9 |
| 100–200 km | 357 | 361 | −1 % | 7,5 / 7,7 |

Todos os setores e estações em `sea_band_statistics.csv`.

- **Setores (20–50 km):** de 247 W/m² em PA–MA a 658 W/m² no norte do RN.
- **Perto da costa a medição apoia a EXP03.** Porto-Ilha fica a 4,9 km da terra; ali o viés de WPD é −9 % na EXP03 e −45 % no ERA5 (MEQ-07.1). Além de 20 km não há medição validada a 100 m.
- **A concordância em mar aberto é uma compensação entre estações:** a 100–200 km a diferença é −25 % em DJF, −21 % em MAM, +8 % em JJA e +9 % em SON.
- **Costa com mar fictício (`mask_effect_coast.csv`):** até 8 km do mar real, a terra que virou mar tem 7,1 m/s a 100 m, contra 6,6 na terra mantida (6,1 contra 4,2 a 10 m). É uma associação espacial, não o efeito de corrigir a máscara. Essas células não entram nas médias no mar.
- **Conferência:** velocidade e WPD em Porto-Ilha, P0 e ANM-1 são iguais às calculadas a partir das séries dos sítios, extraídas por outro programa.

Método: somas por hora do dia em cada célula (`accumulate_domain_wind.py`), vento interpolado linearmente a 100 m acima do solo. Cada mês do calendário pesa igual; novembro a abril são a média de dois anos e maio a outubro vêm só de 2022. WPD com ρ = 1,225 kg/m³. Fator de capacidade com curva idealizada de 15 MW, sem perdas nem esteiras. Distância da costa: até o centro da célula de terra mais próxima, contando o mar fictício como terra.

## Parada da leitura

A passada pelos arquivos parava se a produção caísse mais de 5 % em relação às 3 h anteriores ao início. Em 02/01/2027 a produção foi de 70 para 66 arquivos por 3 h, também depois de 10 min de pausa, e a leitura parou com 13.680 dos 14.568 arquivos lidos.

| Produção | Arquivos por 3 h | Mediana por arquivo |
|---|---:|---:|
| 24 h antes | 66,2 | 166 s |
| 3 h antes (a referência) | 70,0 | 152 s |
| Durante a leitura | 63,1 | 170 s |

A referência coincidiu com as 3 h mais rápidas dos dias anteriores, e nos 12 arquivos seguintes à parada o ritmo continuou o mesmo (mediana de 171 s). Não há indício de que a leitura tenha causado a queda, mas a regra foi mantida e maio e junho de 2023 não foram relidos. O teste do P1 não depende deles: o SODAR termina em out/2022.

## Limites

- Os mapas não têm correção de viés. A EXP03 só foi validada no mar em Porto-Ilha.
- Dezoito meses não são climatologia, e maio a outubro têm um ano só.
- O fuso vem dos dados, não de um documento do operador.
- Maio e junho de 2023 não entram nos mapas; entram nas séries dos sítios (MEQ-07.1).
- No P0 o barômetro só funcionou por um dia; o resto do registro se apoia na sincronia com o SODAR.
- Sem correção para comparações múltiplas.

## Reprodução

```
scripts/09_resource_maps/accumulate_domain_wind.py   # Swell, 1 processo; para se a produção cair mais de 5 %
scripts/09_resource_maps/mask_audit.py               # Swell
scripts/09_resource_maps/clock_audit.py
scripts/09_resource_maps/p1_representativity.py
scripts/09_resource_maps/build_resource_maps.py --last 2023-04
scripts/09_resource_maps/export_local_geometry.py
scripts/09_resource_maps/fetch_results.sh <host> <maps> <p1> <mask> <clock>
scripts/06_report/build_meq07_dashboard.py
```

Camadas dos mapas: `results/report/assets/interactive/meq07_2/`. Proveniência: `results/provenance/MEQ-07.2/`. Séries observadas não são publicadas.
