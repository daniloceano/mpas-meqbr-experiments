# MEQ-07.1 — validação independente nos sítios (EXP03 × ERA5 × observação)

Leitura da produção da EXP03 (MEQ-06.10) só nas células dos sítios, 2021-11-01 00 a 2023-06-30 23 UTC (14.568 arquivos `history`). Nenhum mapa ou composto de domínio.

> **Versão de 02/01/2027: relógio do P0 e do P1 corrigido.** Os arquivos dos dois sítios estão em UTC−3 e eram lidos como UTC (MEQ-07.2, `docs/data_sources.md`, seção 7). Todas as linhas de P0 e P1 foram recalculadas; Porto-Ilha e estações não mudam. Com o relógio antigo (`MEQ_EOSOLAR_TO_UTC_H=0`) o código devolve as tabelas da versão anterior (commit `80249a5`).

## Reprodução

```
scripts/08_site_validation/extract_exp03_sites.py --repo . --run <diretório da rodada> --out <pasta nova>
scripts/08_site_validation/download_missing_era5.sh <cópia do repositório> <pasta de trabalho>
scripts/08_site_validation/run_after_era5.sh <checkout com data/> <pasta de trabalho> <pasta nova>
scripts/08_site_validation/bootstrap_sensitivity.py --repo . --data <checkout com data/> --series <pasta da extração> --out <csv novo>
scripts/08_site_validation/readme_tables.py results/site_validation/meq07_1
```

`run_after_era5.sh` verifica os arquivos do ERA5 e roda `analyze_sites.py`, `regression_check.py`, `monthly_scores.py` e `site_diagnostics.py` (este último entra pela branch do painel, `report/meq-07-dashboard`). As tabelas deste arquivo são preenchidas pelo último comando.

Proveniência (arquivos lidos, células, MD5 das entradas e saídas): `results/provenance/MEQ-07.1/`. Os arquivos `history` foram registrados por nome, tamanho e data de modificação, sem MD5. ERA5 mensal: pedido, data, tamanho e MD5 em `era5_downloads.json`; verificação em `era5_months_check.csv`.

## Método

- Célula: oceânica mais próxima para perfiladores; terrestre mais próxima para estações (critério da MEQ-03). P0 e P1 caem na mesma célula, que a malha trata como mar mas é terra na base de 1 km (MEQ-07.2).
- QC e média horária da MEQ-04 (`obs.to_hourly`). Bootstrap em blocos de 24 h.
- Grupos: seleção = nov/2021 e out/2022; independentes = demais meses; estações do ano só com meses independentes.
- Skill = 1 − MSE(EXP03)/MSE(ERA5), nas mesmas horas. "RMSE sem viés" remove o viés médio de cada fonte.
- Ciclo diurno em hora local (UTC−3). Amplitude = máximo − mínimo da curva média horária.
- Regressão: ao incluir os 15 meses do ERA5, as linhas `exp03_todas_horas` e as do grupo de seleção ficaram idênticas às da primeira entrega (`7a9e479`).
- Verificação: nov/2021 no P0 reproduz a rodada de 90 processos (mesmo n, viés, RMSE e r em 50–200 m; `check_nov2021_vs_60x90.csv`, feita com o relógio antigo nos dois lados).

## Síntese (preliminar, sem conclusão científica aprovada)

ERA5 horário completo nos 20 meses desde 01/01/2027. Skill positivo = EXP03 com erro quadrático menor que o do ERA5.

- **Porto-Ilha, 100 m.** O viés da densidade de potência da EXP03 é menor que o do ERA5 em todas as estações do ano (−25, −9, +2 e −7 % contra −48, −48, −39 e −46 % em DJF, MAM, JJA e SON). O ganho em RMSE é detectável em DJF e SON; em MAM e JJA é pequeno (0,10 e 0,11) e não se distingue de zero quando o bootstrap usa todos os dias. Sem o viés médio, o ERA5 acompanha melhor o vento hora a hora em DJF e MAM, e não há diferença detectável em JJA e SON.
- **P1, 100 m.** A EXP03 tem ganho em RMSE só em DJF (0,14), e ele vem do viés. O ERA5 é melhor em MAM e JJA e no conjunto dos meses; em SON não há diferença detectável. Sem o viés médio, o ERA5 é melhor nas quatro.
- **P0, 100 m.** Fora da seleção só há dez/2021 (306 h), sem diferença detectável.
- **Estações, 10 m (meses independentes).** EXP03 melhor em 3, ERA5 melhor em 6 e sem diferença detectável em 2, de 11.
- **Ciclo diurno.** A EXP03 é melhor em Porto-Ilha no conjunto dos meses e em DJF, JJA e SON (em MAM o ERA5 tem forma um pouco melhor) e em São Luís (INMET). O ERA5 é melhor nas duas estações de Fortaleza, em Jaguaruana e em Apodi. São próximos em Parnaíba (INMET), São Luís (aeroporto) e Sobral. No P0 e no P1 a EXP03 tem a melhor forma, mas não reproduz bem o ciclo do P1: acerta a hora em MAM, tem menos da metade da amplitude em DJF e põe o máximo cerca de 7 h antes em JJA.

Meses em cada estação do ano: Porto-Ilha começa em jun/2022 (DJF = dez/22–fev/23; MAM = mar–mai/23; JJA = jun–ago/22 e jun/23; SON = set e nov/22). O P1 termina em out/2022 (DJF = dez/21–fev/22; MAM = mar–mai/22; JJA = jun–ago/22; SON = só set/22). Nov/2021 e out/2022 ficam no grupo de seleção. Os dois sítios não são comparáveis entre si mês a mês: cobrem anos diferentes.

## Perfiladores a 100 m, horas comuns com o ERA5

Onde há dois valores, a ordem é EXP03 / ERA5. Velocidades em m/s.

<!-- tabela:perfiladores_comum -->

| Sítio | Grupo | Meses | n | Média obs | Média EXP03 / ERA5 | Viés | RMSE | RMSE sem viés | r | σmod/σobs | Viés WPD (%) | p90 obs / EXP03 / ERA5 | Skill [IC 95 %] |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P0 LiDAR | seleção | nov/21 | 503 | 9,43 | 8,55 / 7,55 | −0,89 / −1,88 | 1,89 / 2,48 | 1,67 / 1,62 | 0,50 / 0,54 | 0,62 / 0,57 | −30 / −51 | 11,7 / 10,1 / 9,0 | 0,42 [0,32; 0,53] |
| P0 LiDAR | independentes | dez/21 | 306 | 9,98 | 8,11 / 7,97 | −1,87 / −2,01 | 2,46 / 2,61 | 1,60 / 1,66 | 0,54 / 0,48 | 0,69 / 0,60 | −48 / −51 | 12,4 / 9,7 / 9,5 | 0,11 [−0,11; 0,24] |
| P0 LiDAR | DJF | dez/21 | 306 | 9,98 | 8,11 / 7,97 | −1,87 / −2,01 | 2,46 / 2,61 | 1,60 / 1,66 | 0,54 / 0,48 | 0,69 / 0,60 | −48 / −51 | 12,4 / 9,7 / 9,5 | 0,11 [−0,11; 0,24] |
| Porto-Ilha | seleção | out/22 | 740 | 11,64 | 11,41 / 9,74 | −0,24 / −1,90 | 1,75 / 2,47 | 1,74 / 1,57 | 0,80 / 0,85 | 0,95 / 0,68 | −7 / −44 | 15,5 / 15,5 / 12,4 | 0,49 [0,42; 0,58] |
| Porto-Ilha | independentes | jun–set/22, nov–dez/22, jan–jun/23 | 7715 | 8,76 | 8,54 / 7,36 | −0,23 / −1,40 | 1,95 / 2,23 | 1,94 / 1,74 | 0,76 / 0,80 | 0,93 / 0,72 | −9 / −45 | 12,6 / 12,1 / 10,0 | 0,23 [0,17; 0,30] |
| Porto-Ilha | DJF | dez/22, jan–fev/23 | 1765 | 9,31 | 8,52 / 7,58 | −0,79 / −1,73 | 1,84 / 2,21 | 1,67 / 1,37 | 0,74 / 0,83 | 0,86 / 0,71 | −25 / −48 | 12,5 / 11,3 / 9,9 | 0,30 [0,18; 0,38] |
| Porto-Ilha | MAM | mar–mai/23 | 2159 | 7,24 | 7,13 / 5,93 | −0,12 / −1,31 | 1,94 / 2,04 | 1,94 / 1,57 | 0,71 / 0,81 | 0,90 / 0,75 | −9 / −48 | 10,7 / 10,2 / 8,5 | 0,10 [0,00; 0,24] |
| Porto-Ilha | JJA | jun–ago/22, jun/23 | 2395 | 8,75 | 8,85 / 7,76 | +0,10 / −0,99 | 2,23 / 2,36 | 2,22 / 2,15 | 0,68 / 0,65 | 0,97 / 0,61 | +2 / −39 | 12,6 / 12,7 / 10,0 | 0,11 [−0,03; 0,22] |
| Porto-Ilha | SON | set/22, nov/22 | 1396 | 10,44 | 10,20 / 8,62 | −0,24 / −1,82 | 1,57 / 2,31 | 1,56 / 1,42 | 0,82 / 0,85 | 0,96 / 0,70 | −7 / −46 | 14,2 / 14,0 / 11,3 | 0,54 [0,41; 0,62] |
| P1 SODAR | seleção | nov/21, out/22 | 679 | 9,18 | 9,45 / 7,71 | +0,27 / −1,47 | 1,82 / 2,07 | 1,80 / 1,46 | 0,50 / 0,55 | 1,09 / 0,73 | +11 / −42 | 11,2 / 11,9 / 9,5 | 0,23 [−0,04; 0,40] |
| P1 SODAR | independentes | dez/21, jan–set/22 | 6159 | 7,10 | 7,23 / 6,09 | +0,14 / −1,01 | 2,09 / 1,93 | 2,08 / 1,65 | 0,64 / 0,74 | 1,00 / 0,77 | +6 / −40 | 10,3 / 10,5 / 8,6 | −0,17 [−0,30; −0,06] |
| P1 SODAR | DJF | dez/21, jan–fev/22 | 2059 | 7,93 | 7,01 / 6,53 | −0,92 / −1,40 | 1,97 / 2,12 | 1,74 / 1,60 | 0,63 / 0,70 | 0,75 / 0,78 | −34 / −45 | 10,7 / 9,1 / 8,6 | 0,14 [0,03; 0,21] |
| P1 SODAR | MAM | mar–mai/22 | 1679 | 5,53 | 5,63 / 4,95 | +0,10 / −0,58 | 2,09 / 1,83 | 2,09 / 1,73 | 0,45 / 0,57 | 0,93 / 0,73 | 0 / −36 | 8,1 / 8,1 / 6,7 | −0,31 [−0,48; −0,11] |
| P1 SODAR | JJA | jun–ago/22 | 1701 | 6,45 | 7,46 / 5,68 | +1,01 / −0,77 | 2,22 / 1,77 | 1,98 / 1,59 | 0,55 / 0,61 | 1,13 / 0,82 | +54 / −34 | 9,0 / 10,2 / 7,9 | −0,58 [−1,07; −0,38] |
| P1 SODAR | SON | set/22 | 720 | 9,90 | 11,07 / 8,45 | +1,17 / −1,44 | 2,08 / 1,96 | 1,72 / 1,32 | 0,41 / 0,50 | 1,25 / 0,89 | +42 / −37 | 11,6 / 13,0 / 9,9 | −0,13 [−0,69; 0,31] |

<!-- fim:perfiladores_comum -->

## Sensibilidade do intervalo de confiança às lacunas

Os intervalos desta análise usam a rotina da MEQ-04, mantida sem alteração: ela sorteia só blocos de 24 h sem nenhuma falha. Horas próximas de lacunas ficam sub-representadas e, onde elas são frequentes (sobretudo no SODAR), o intervalo pode excluir a própria estimativa. `bootstrap_sensitivity.py` refaz os intervalos sorteando dias UTC inteiros, com todas as horas válidas: as estimativas são as mesmas e nenhuma fica fora do próprio intervalo. Entre os perfiladores a 100 m, a única leitura de skill que muda é a de Porto-Ilha em MAM (deixa de ser detectável). As colunas "Leitura" usam o segundo intervalo.

<!-- tabela:sensibilidade_ic -->

| Sítio | Grupo | Skill, IC da MEQ-04 | Skill, IC por dias inteiros | Leitura | Skill sem viés, IC por dias inteiros | Leitura sem viés |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| P0 LiDAR | seleção | 0,42 [0,32; 0,53] | 0,42 [0,26; 0,52] | EXP03 melhor | −0,07 [−0,30; 0,10] | sem diferença detectável |
| P0 LiDAR | independentes | 0,11 [−0,11; 0,24] | 0,11 [−0,06; 0,26] | sem diferença detectável | 0,07 [−0,28; 0,30] | sem diferença detectável |
| P0 LiDAR | DJF | 0,11 [−0,11; 0,24] | 0,11 [−0,06; 0,26] | sem diferença detectável | 0,07 [−0,28; 0,30] | sem diferença detectável |
| Porto-Ilha | seleção | 0,49 [0,42; 0,58] | 0,49 [0,42; 0,56] | EXP03 melhor | −0,23 [−0,48; −0,03] | ERA5 melhor |
| Porto-Ilha | independentes | 0,23 [0,17; 0,30] | 0,23 [0,17; 0,29] | EXP03 melhor | −0,24 [−0,36; −0,14] | ERA5 melhor |
| Porto-Ilha | DJF | 0,30 [0,18; 0,38] | 0,30 [0,20; 0,40] | EXP03 melhor | −0,48 [−0,76; −0,24] | ERA5 melhor |
| Porto-Ilha | MAM | 0,10 [0,00; 0,24] | 0,10 [−0,04; 0,23] | sem diferença detectável | −0,52 [−0,71; −0,34] | ERA5 melhor |
| Porto-Ilha | JJA | 0,11 [−0,03; 0,22] | 0,11 [−0,02; 0,23] | sem diferença detectável | −0,07 [−0,24; 0,07] | sem diferença detectável |
| Porto-Ilha | SON | 0,54 [0,41; 0,62] | 0,54 [0,43; 0,63] | EXP03 melhor | −0,20 [−0,54; 0,06] | sem diferença detectável |
| P1 SODAR | seleção | 0,23 [−0,04; 0,40] | 0,23 [−0,02; 0,42] | sem diferença detectável | −0,52 [−0,88; −0,22] | ERA5 melhor |
| P1 SODAR | independentes | −0,17 [−0,30; −0,06] | −0,17 [−0,29; −0,06] | ERA5 melhor | −0,60 [−0,75; −0,47] | ERA5 melhor |
| P1 SODAR | DJF | 0,14 [0,03; 0,21] | 0,14 [0,05; 0,22] | EXP03 melhor | −0,19 [−0,36; −0,05] | ERA5 melhor |
| P1 SODAR | MAM | −0,31 [−0,48; −0,11] | −0,31 [−0,50; −0,14] | ERA5 melhor | −0,45 [−0,65; −0,28] | ERA5 melhor |
| P1 SODAR | JJA | −0,58 [−1,07; −0,38] | −0,58 [−0,95; −0,31] | ERA5 melhor | −0,55 [−0,78; −0,36] | ERA5 melhor |
| P1 SODAR | SON | −0,13 [−0,69; 0,31] | −0,13 [−0,73; 0,31] | sem diferença detectável | −0,70 [−1,22; −0,24] | ERA5 melhor |

<!-- fim:sensibilidade_ic -->

## Porto-Ilha e P1 por mês, 100 m

Ordem EXP03 / ERA5, nas mesmas horas. Intervalos pela rotina da MEQ-04.

<!-- tabela:mensal -->

| Sítio | Mês | n | Média obs | Viés | RMSE | RMSE sem viés | r | σmod/σobs | Viés WPD (%) | p90 obs / EXP03 / ERA5 | Skill [IC 95 %] |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Porto-Ilha | 2022-06 | 192 | 6,80 | +0,46 / −0,23 | 2,65 / 2,03 | 2,61 / 2,02 | 0,38 / 0,38 | 1,21 / 0,65 | +30 / −21 | 10,0 / 10,4 / 8,0 | −0,70 [−1,48; −0,17] |
| Porto-Ilha | 2022-07 | 744 | 8,44 | −0,02 / −0,65 | 2,32 / 2,30 | 2,32 / 2,20 | 0,57 / 0,45 | 1,06 / 0,59 | +3 / −30 | 11,6 / 11,9 / 9,6 | −0,02 [−0,33; 0,19] |
| Porto-Ilha | 2022-08 | 739 | 10,07 | −0,22 / −1,60 | 2,14 / 2,69 | 2,12 / 2,16 | 0,74 / 0,70 | 0,99 / 0,61 | −5 / −46 | 14,0 / 14,1 / 11,0 | 0,37 [0,27; 0,47] |
| Porto-Ilha | 2022-09 | 708 | 11,27 | −0,36 / −2,06 | 1,80 / 2,61 | 1,76 / 1,60 | 0,79 / 0,82 | 1,02 / 0,69 | −8 / −48 | 15,0 / 14,6 / 11,8 | 0,53 [0,34; 0,64] |
| Porto-Ilha | 2022-10 | 740 | 11,64 | −0,24 / −1,90 | 1,75 / 2,47 | 1,74 / 1,57 | 0,80 / 0,85 | 0,95 / 0,68 | −7 / −44 | 15,5 / 15,5 / 12,4 | 0,49 [0,42; 0,58] |
| Porto-Ilha | 2022-11 | 688 | 9,58 | −0,12 / −1,57 | 1,31 / 1,95 | 1,30 / 1,15 | 0,82 / 0,87 | 0,89 / 0,73 | −6 / −44 | 12,5 / 11,9 / 10,1 | 0,55 [0,41; 0,66] |
| Porto-Ilha | 2022-12 | 552 | 9,57 | −0,07 / −1,51 | 1,30 / 1,86 | 1,30 / 1,09 | 0,81 / 0,86 | 1,00 / 0,75 | −2 / −42 | 12,2 / 12,2 / 10,1 | 0,51 [0,29; 0,65] |
| Porto-Ilha | 2023-01 | 541 | 9,23 | −1,20 / −2,06 | 1,92 / 2,47 | 1,49 / 1,37 | 0,73 / 0,77 | 0,89 / 0,72 | −34 / −54 | 12,2 / 10,5 / 9,2 | 0,40 [0,22; 0,50] |
| Porto-Ilha | 2023-02 | 672 | 9,17 | −1,05 / −1,65 | 2,14 / 2,25 | 1,87 / 1,52 | 0,76 / 0,87 | 0,69 / 0,67 | −37 / −49 | 13,0 / 10,5 / 10,0 | 0,09 [−0,06; 0,24] |
| Porto-Ilha | 2023-03 | 730 | 7,52 | −0,57 / −1,64 | 2,09 / 2,32 | 2,01 / 1,64 | 0,77 / 0,86 | 0,84 / 0,73 | −26 / −54 | 11,8 / 10,3 / 9,1 | 0,19 [0,06; 0,41] |
| Porto-Ilha | 2023-04 | 685 | 6,31 | +0,32 / −1,05 | 2,08 / 1,87 | 2,05 / 1,54 | 0,62 / 0,76 | 0,99 / 0,80 | +12 / −44 | 9,6 / 9,6 / 7,9 | −0,24 [−0,55; −0,01] |
| Porto-Ilha | 2023-05 | 744 | 7,83 | −0,07 / −1,22 | 1,64 / 1,91 | 1,63 / 1,47 | 0,68 / 0,71 | 0,96 / 0,70 | −4 / −43 | 10,6 / 10,3 / 8,4 | 0,27 [0,06; 0,42] |
| Porto-Ilha | 2023-06 | 720 | 8,23 | +0,46 / −0,90 | 2,09 / 2,14 | 2,04 / 1,94 | 0,66 / 0,67 | 0,88 / 0,61 | +9 / −38 | 11,8 / 11,9 / 9,4 | 0,04 [−0,27; 0,28] |
| P1 SODAR | 2021-11 | 475 | 8,94 | −0,34 / −1,55 | 1,62 / 2,18 | 1,58 / 1,54 | 0,44 / 0,45 | 0,68 / 0,61 | −15 / −46 | 11,0 / 10,1 / 8,8 | 0,45 [0,23; 0,54] |
| P1 SODAR | 2021-12 | 739 | 9,27 | −1,10 / −1,51 | 1,95 / 2,12 | 1,61 / 1,48 | 0,54 / 0,61 | 0,74 / 0,72 | −34 / −43 | 11,5 / 9,8 / 9,4 | 0,15 [0,02; 0,26] |
| P1 SODAR | 2022-01 | 728 | 6,79 | −0,62 / −1,26 | 1,98 / 2,07 | 1,88 / 1,64 | 0,50 / 0,64 | 0,76 / 0,80 | −30 / −46 | 9,3 / 8,1 / 7,5 | 0,08 [−0,11; 0,24] |
| P1 SODAR | 2022-02 | 592 | 7,67 | −1,04 / −1,43 | 1,97 / 2,19 | 1,67 / 1,67 | 0,51 / 0,52 | 0,64 / 0,66 | −39 / −49 | 9,8 / 8,2 / 7,7 | 0,20 [−0,03; 0,29] |
| P1 SODAR | 2022-03 | 502 | 5,54 | −0,31 / −0,70 | 1,94 / 1,76 | 1,92 / 1,61 | 0,51 / 0,62 | 0,87 / 0,63 | −20 / −43 | 8,1 / 7,1 / 6,4 | −0,22 [−0,62; 0,08] |
| P1 SODAR | 2022-04 | 515 | 5,77 | −0,28 / −0,72 | 1,96 / 1,90 | 1,94 / 1,75 | 0,45 / 0,47 | 0,93 / 0,72 | −15 / −39 | 8,2 / 7,9 / 6,7 | −0,07 [−0,28; 0,12] |
| P1 SODAR | 2022-05 | 662 | 5,33 | +0,70 / −0,38 | 2,28 / 1,82 | 2,17 / 1,78 | 0,46 / 0,60 | 0,94 / 0,79 | +27 / −29 | 7,9 / 8,6 / 7,0 | −0,57 [−1,14; −0,25] |
| P1 SODAR | 2022-06 | 705 | 5,97 | +0,43 / −0,90 | 1,77 / 1,70 | 1,72 / 1,44 | 0,56 / 0,62 | 1,04 / 0,78 | +22 / −41 | 8,0 / 8,5 / 6,7 | −0,08 [−0,40; 0,17] |
| P1 SODAR | 2022-07 | 617 | 6,06 | +1,44 / −0,45 | 2,55 / 1,71 | 2,10 / 1,65 | 0,36 / 0,51 | 1,05 / 0,81 | +78 / −25 | 8,6 / 10,0 / 7,6 | −1,22 [−2,32; −0,84] |
| P1 SODAR | 2022-08 | 379 | 7,98 | +1,37 / −1,03 | 2,41 / 1,98 | 1,98 / 1,69 | 0,37 / 0,35 | 1,21 / 0,87 | +62 / −34 | 9,9 / 11,7 / 8,5 | −0,48 [−1,22; 0,07] |
| P1 SODAR | 2022-09 | 720 | 9,90 | +1,17 / −1,44 | 2,08 / 1,96 | 1,72 / 1,32 | 0,41 / 0,50 | 1,25 / 0,89 | +42 / −37 | 11,6 / 13,0 / 9,9 | −0,13 [−0,69; 0,31] |
| P1 SODAR | 2022-10 | 204 | 9,74 | +1,68 / −1,28 | 2,22 / 1,79 | 1,45 / 1,25 | 0,62 / 0,66 | 1,06 / 0,86 | +59 / −34 | 12,0 / 14,2 / 10,3 | −0,54 [−1,05; 0,04] |

<!-- fim:mensal -->

## Perfiladores a 100 m, todas as horas da EXP03

<!-- tabela:perfiladores_todas -->

| Sítio | Grupo | Meses | n | Média obs | Média EXP03 | Viés | RMSE | RMSE sem viés | r | σmod/σobs | Viés WPD (%) | p90 obs / EXP03 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P0 LiDAR | seleção | nov/21 | 503 | 9,43 | 8,55 | −0,89 | 1,89 | 1,67 | 0,50 | 0,62 | −30 | 11,7 / 10,1 |
| P0 LiDAR | independentes | dez/21 | 306 | 9,98 | 8,11 | −1,87 | 2,46 | 1,60 | 0,54 | 0,69 | −48 | 12,4 / 9,7 |
| P0 LiDAR | DJF | dez/21 | 306 | 9,98 | 8,11 | −1,87 | 2,46 | 1,60 | 0,54 | 0,69 | −48 | 12,4 / 9,7 |
| Porto-Ilha | seleção | out/22 | 740 | 11,64 | 11,41 | −0,24 | 1,75 | 1,74 | 0,80 | 0,95 | −7 | 15,5 / 15,5 |
| Porto-Ilha | independentes | jun–set/22, nov–dez/22, jan–jun/23 | 7715 | 8,76 | 8,54 | −0,23 | 1,95 | 1,94 | 0,76 | 0,93 | −9 | 12,6 / 12,1 |
| Porto-Ilha | DJF | dez/22, jan–fev/23 | 1765 | 9,31 | 8,52 | −0,79 | 1,84 | 1,67 | 0,74 | 0,86 | −25 | 12,5 / 11,3 |
| Porto-Ilha | MAM | mar–mai/23 | 2159 | 7,24 | 7,13 | −0,12 | 1,94 | 1,94 | 0,71 | 0,90 | −9 | 10,7 / 10,2 |
| Porto-Ilha | JJA | jun–ago/22, jun/23 | 2395 | 8,75 | 8,85 | +0,10 | 2,23 | 2,22 | 0,68 | 0,97 | +2 | 12,6 / 12,7 |
| Porto-Ilha | SON | set/22, nov/22 | 1396 | 10,44 | 10,20 | −0,24 | 1,57 | 1,56 | 0,82 | 0,96 | −7 | 14,2 / 14,0 |
| P1 SODAR | seleção | nov/21, out/22 | 679 | 9,18 | 9,45 | +0,27 | 1,82 | 1,80 | 0,50 | 1,09 | +11 | 11,2 / 11,9 |
| P1 SODAR | independentes | dez/21, jan–set/22 | 6159 | 7,10 | 7,23 | +0,14 | 2,09 | 2,08 | 0,64 | 1,00 | +6 | 10,3 / 10,5 |
| P1 SODAR | DJF | dez/21, jan–fev/22 | 2059 | 7,93 | 7,01 | −0,92 | 1,97 | 1,74 | 0,63 | 0,75 | −34 | 10,7 / 9,1 |
| P1 SODAR | MAM | mar–mai/22 | 1679 | 5,53 | 5,63 | +0,10 | 2,09 | 2,09 | 0,45 | 0,93 | 0 | 8,1 / 8,1 |
| P1 SODAR | JJA | jun–ago/22 | 1701 | 6,45 | 7,46 | +1,01 | 2,22 | 1,98 | 0,55 | 1,13 | +54 | 9,0 / 10,2 |
| P1 SODAR | SON | set/22 | 720 | 9,90 | 11,07 | +1,17 | 2,08 | 1,72 | 0,41 | 1,25 | +42 | 11,6 / 13,0 |

<!-- fim:perfiladores_todas -->

## Estações a 10 m, horas comuns com o ERA5

Ordem EXP03 / ERA5. O viés percentual de WPD é muito grande onde o vento observado é fraco.

<!-- tabela:estacoes_comum -->

| Sítio | Grupo | n | Média obs | Média EXP03 / ERA5 | Viés | RMSE | RMSE sem viés | r | σmod/σobs | Viés WPD (%) | p90 obs / EXP03 / ERA5 | Skill [IC 95 %] |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PARNAIBA (INMET A) | independentes | 8300 | 2,08 | 3,75 / 3,27 | +1,66 / +1,19 | 2,07 / 1,55 | 1,23 / 0,99 | 0,68 / 0,69 | 1,40 / 1,10 | +342 / +170 | 3,8 / 6,1 / 5,1 | −0,79 [−0,84; −0,65] |
| PARNAIBA (INMET A) | DJF | 2119 | 2,72 | 4,25 / 3,94 | +1,53 / +1,22 | 1,97 / 1,60 | 1,23 / 1,04 | 0,74 / 0,68 | 1,40 / 1,02 | +248 / +136 | 4,5 / 6,7 / 5,6 | −0,50 [−0,47; −0,18] |
| PARNAIBA (INMET A) | MAM | 3205 | 1,65 | 3,05 / 2,63 | +1,40 / +0,98 | 1,83 / 1,32 | 1,18 / 0,88 | 0,57 / 0,61 | 1,54 / 1,14 | +410 / +188 | 3,0 / 5,0 / 4,0 | −0,94 [−1,14; −0,82] |
| PARNAIBA (INMET A) | JJA | 2293 | 1,75 | 3,82 / 3,15 | +2,07 / +1,40 | 2,41 / 1,70 | 1,24 / 0,96 | 0,53 / 0,53 | 1,67 / 1,24 | +719 / +331 | 3,0 / 5,8 / 4,6 | −1,01 [−1,26; −0,87] |
| PARNAIBA (INMET A) | SON | 683 | 3,22 | 5,18 / 4,55 | +1,95 / +1,33 | 2,21 / 1,80 | 1,03 / 1,21 | 0,77 / 0,59 | 1,14 / 0,92 | +238 / +121 | 5,2 / 7,2 / 6,0 | −0,51 [−0,76; −0,41] |
| PARNAIBA / Joao Silva Filho | seleção | 608 | 7,90 | 6,88 / 6,71 | −1,02 / −1,20 | 1,81 / 1,96 | 1,50 / 1,55 | 0,39 / 0,36 | 0,76 / 0,79 | −35 / −40 | 9,8 / 8,4 / 8,2 | 0,14 [0,04; 0,23] |
| PARNAIBA / Joao Silva Filho | independentes | 7345 | 5,07 | 4,61 / 4,78 | −0,46 / −0,29 | 1,78 / 1,65 | 1,72 / 1,62 | 0,64 / 0,69 | 0,66 / 0,67 | −38 / −32 | 8,2 / 6,5 / 6,7 | −0,16 [−0,22; −0,10] |
| PARNAIBA / Joao Silva Filho | DJF | 2744 | 5,81 | 4,70 / 5,30 | −1,11 / −0,51 | 1,98 / 1,79 | 1,63 / 1,71 | 0,72 / 0,67 | 0,57 / 0,58 | −55 / −38 | 8,8 / 6,3 / 6,9 | −0,22 [−0,32; −0,13] |
| PARNAIBA / Joao Silva Filho | MAM | 2383 | 3,95 | 3,72 / 3,88 | −0,23 / −0,07 | 1,55 / 1,47 | 1,54 / 1,47 | 0,51 / 0,57 | 0,67 / 0,71 | −33 / −24 | 6,2 / 5,0 / 5,4 | −0,11 [−0,21; −0,03] |
| PARNAIBA / Joao Silva Filho | JJA | 1436 | 4,37 | 4,92 / 4,47 | +0,55 / +0,11 | 1,70 / 1,54 | 1,61 / 1,54 | 0,42 / 0,45 | 0,77 / 0,73 | +20 / −9 | 6,2 / 6,5 / 6,0 | −0,22 [−0,38; −0,07] |
| PARNAIBA / Joao Silva Filho | SON | 782 | 7,13 | 6,42 / 6,26 | −0,71 / −0,87 | 1,81 / 1,83 | 1,66 / 1,62 | 0,41 / 0,46 | 0,68 / 0,73 | −31 / −35 | 9,3 / 7,8 / 7,8 | 0,03 [−0,13; 0,16] |
| SAO LUIS (INMET A) | seleção | 1341 | 2,47 | 5,05 / 5,62 | +2,58 / +3,15 | 2,72 / 3,30 | 0,88 / 1,00 | 0,68 / 0,58 | 1,16 / 1,16 | +565 / +792 | 3,8 / 6,5 / 7,1 | 0,32 [0,29; 0,35] |
| SAO LUIS (INMET A) | independentes | 11960 | 1,51 | 3,64 / 4,02 | +2,12 / +2,51 | 2,35 / 2,77 | 1,00 / 1,19 | 0,64 / 0,56 | 1,11 / 1,23 | +568 / +803 | 3,1 / 5,3 / 5,8 | 0,28 [0,26; 0,31] |
| SAO LUIS (INMET A) | DJF | 3989 | 1,76 | 3,98 / 4,35 | +2,22 / +2,59 | 2,39 / 2,79 | 0,90 / 1,04 | 0,69 / 0,63 | 0,98 / 1,10 | +507 / +698 | 3,4 / 5,4 / 5,9 | 0,26 [0,26; 0,35] |
| SAO LUIS (INMET A) | MAM | 4019 | 1,13 | 3,06 / 3,32 | +1,93 / +2,19 | 2,21 / 2,51 | 1,08 / 1,23 | 0,48 / 0,38 | 1,10 / 1,19 | +612 / +808 | 2,6 / 4,5 / 4,9 | 0,22 [0,12; 0,25] |
| SAO LUIS (INMET A) | JJA | 2653 | 1,38 | 3,39 / 3,92 | +2,02 / +2,55 | 2,24 / 2,83 | 0,98 / 1,22 | 0,53 / 0,33 | 1,10 / 1,19 | +648 / +1018 | 2,7 / 4,7 / 5,4 | 0,37 [0,31; 0,40] |
| SAO LUIS (INMET A) | SON | 1299 | 2,25 | 4,88 / 5,40 | +2,63 / +3,15 | 2,78 / 3,35 | 0,89 / 1,12 | 0,65 / 0,54 | 1,00 / 1,16 | +599 / +860 | 3,6 / 6,2 / 7,0 | 0,31 [0,24; 0,34] |
| SAO LUIS / Cunha Machado | seleção | 1448 | 5,27 | 4,76 / 5,24 | −0,51 / −0,02 | 1,48 / 1,29 | 1,39 / 1,29 | 0,61 / 0,68 | 0,57 / 0,64 | −37 / −15 | 7,2 / 6,0 / 6,7 | −0,32 [−0,42; −0,18] |
| SAO LUIS / Cunha Machado | independentes | 13029 | 3,38 | 3,43 / 3,70 | +0,05 / +0,32 | 1,48 / 1,45 | 1,48 / 1,42 | 0,60 / 0,64 | 0,62 / 0,71 | −30 / −8 | 6,2 / 4,9 / 5,4 | −0,03 [−0,07; 0,00] |
| SAO LUIS / Cunha Machado | DJF | 4297 | 3,87 | 3,68 / 4,01 | −0,19 / +0,14 | 1,58 / 1,46 | 1,57 / 1,45 | 0,64 / 0,69 | 0,49 / 0,61 | −43 / −23 | 6,7 / 4,9 / 5,5 | −0,17 [−0,25; −0,09] |
| SAO LUIS / Cunha Machado | MAM | 4390 | 2,66 | 2,86 / 3,05 | +0,20 / +0,39 | 1,48 / 1,50 | 1,47 / 1,45 | 0,42 / 0,47 | 0,63 / 0,70 | −23 / −4 | 5,1 / 4,1 / 4,5 | 0,02 [−0,03; 0,10] |
| SAO LUIS / Cunha Machado | JJA | 2904 | 3,08 | 3,33 / 3,57 | +0,26 / +0,49 | 1,34 / 1,42 | 1,32 / 1,33 | 0,46 / 0,46 | 0,75 / 0,76 | −1 / +19 | 5,1 / 4,6 / 5,0 | 0,10 [0,02; 0,16] |
| SAO LUIS / Cunha Machado | SON | 1438 | 4,73 | 4,61 / 5,03 | −0,12 / +0,30 | 1,42 / 1,37 | 1,42 / 1,34 | 0,57 / 0,63 | 0,57 / 0,68 | −25 / +1 | 6,7 / 5,7 / 6,5 | −0,08 [−0,18; 0,03] |
| FORTALEZA (INMET A) | seleção | 1000 | 3,39 | 5,17 / 5,99 | +1,79 / +2,60 | 2,08 / 2,77 | 1,07 / 0,96 | 0,46 / 0,61 | 0,68 / 0,82 | +184 / +342 | 4,9 / 6,3 / 7,2 | 0,44 [0,37; 0,47] |
| FORTALEZA (INMET A) | independentes | 12642 | 2,03 | 3,94 / 4,33 | +1,91 / +2,30 | 2,21 / 2,53 | 1,12 / 1,06 | 0,62 / 0,73 | 0,79 / 1,08 | +265 / +432 | 3,9 / 5,3 / 6,2 | 0,24 [0,20; 0,25] |
| FORTALEZA (INMET A) | DJF | 4244 | 2,28 | 3,94 / 4,48 | +1,67 / +2,20 | 1,97 / 2,38 | 1,05 / 0,91 | 0,68 / 0,78 | 0,60 / 0,92 | +171 / +334 | 4,2 / 5,0 / 6,1 | 0,32 [0,28; 0,36] |
| FORTALEZA (INMET A) | MAM | 4264 | 1,47 | 3,32 / 3,42 | +1,85 / +1,95 | 2,17 / 2,23 | 1,14 / 1,08 | 0,53 / 0,66 | 0,87 / 1,10 | +335 / +439 | 3,2 / 4,7 / 5,2 | 0,06 [−0,03; 0,09] |
| FORTALEZA (INMET A) | JJA | 2759 | 2,11 | 4,44 / 4,93 | +2,33 / +2,81 | 2,57 / 3,00 | 1,10 / 1,04 | 0,55 / 0,68 | 0,78 / 1,06 | +413 / +642 | 3,8 / 5,7 / 6,6 | 0,26 [0,21; 0,30] |
| FORTALEZA (INMET A) | SON | 1375 | 2,86 | 4,87 / 5,51 | +2,01 / +2,65 | 2,28 / 2,82 | 1,07 / 0,96 | 0,56 / 0,69 | 0,68 / 0,89 | +244 / +411 | 4,5 / 5,9 / 6,8 | 0,35 [0,29; 0,39] |
| FORTALEZA / Pinto Martins | seleção | 1448 | 6,10 | 4,95 / 5,90 | −1,15 / −0,20 | 1,87 / 1,34 | 1,48 / 1,33 | 0,68 / 0,76 | 0,45 / 0,54 | −55 / −24 | 8,8 / 6,1 / 7,2 | −0,95 [−1,14; −0,79] |
| FORTALEZA / Pinto Martins | independentes | 13036 | 4,38 | 3,94 / 4,46 | −0,44 / +0,08 | 1,64 / 1,34 | 1,58 / 1,33 | 0,68 / 0,78 | 0,52 / 0,71 | −48 / −19 | 7,2 / 5,3 / 6,4 | −0,50 [−0,56; −0,44] |
| FORTALEZA / Pinto Martins | DJF | 4297 | 4,61 | 3,94 / 4,60 | −0,67 / −0,01 | 1,71 / 1,28 | 1,57 / 1,28 | 0,72 / 0,80 | 0,41 / 0,63 | −56 / −25 | 7,2 / 5,0 / 6,2 | −0,78 [−0,88; −0,65] |
| FORTALEZA / Pinto Martins | MAM | 4396 | 3,49 | 3,31 / 3,53 | −0,18 / +0,04 | 1,59 / 1,39 | 1,58 / 1,39 | 0,59 / 0,70 | 0,55 / 0,71 | −46 / −26 | 6,2 / 4,7 / 5,3 | −0,31 [−0,39; −0,22] |
| FORTALEZA / Pinto Martins | JJA | 2906 | 4,77 | 4,44 / 5,07 | −0,33 / +0,30 | 1,61 / 1,37 | 1,58 / 1,34 | 0,61 / 0,74 | 0,50 / 0,67 | −39 / −5 | 7,2 / 5,7 / 6,7 | −0,38 [−0,53; −0,30] |
| FORTALEZA / Pinto Martins | SON | 1437 | 5,61 | 4,87 / 5,64 | −0,74 / +0,03 | 1,63 / 1,27 | 1,46 / 1,27 | 0,68 / 0,76 | 0,45 / 0,59 | −47 / −16 | 8,2 / 5,9 / 7,0 | −0,64 [−0,84; −0,53] |
| JAGUARUANA (INMET A) | seleção | 720 | 3,79 | 4,92 / 5,26 | +1,13 / +1,47 | 1,81 / 2,01 | 1,42 / 1,38 | 0,68 / 0,67 | 0,91 / 0,57 | +75 / +79 | 6,0 / 7,0 / 6,6 | 0,19 [0,11; 0,28] |
| JAGUARUANA (INMET A) | independentes | 4570 | 2,54 | 3,63 / 3,55 | +1,09 / +1,02 | 1,81 / 1,61 | 1,44 / 1,25 | 0,61 / 0,68 | 0,94 / 0,85 | +91 / +67 | 5,0 / 5,9 / 5,5 | −0,26 [−0,37; −0,18] |
| JAGUARUANA (INMET A) | DJF | 2132 | 3,16 | 4,28 / 4,27 | +1,12 / +1,11 | 1,92 / 1,78 | 1,55 / 1,40 | 0,62 / 0,68 | 0,84 / 0,71 | +70 / +54 | 5,6 / 6,4 / 6,0 | −0,15 [−0,32; −0,08] |
| JAGUARUANA (INMET A) | MAM | 2044 | 2,02 | 3,06 / 2,95 | +1,04 / +0,92 | 1,71 / 1,45 | 1,35 / 1,12 | 0,47 / 0,57 | 1,09 / 0,93 | +146 / +100 | 3,8 / 5,0 / 4,5 | −0,38 [−0,50; −0,22] |
| JAGUARUANA (INMET A) | JJA | 394 | 1,84 | 3,05 / 2,83 | +1,21 / +0,99 | 1,72 / 1,41 | 1,22 / 1,00 | 0,30 / 0,54 | 1,12 / 1,13 | +243 / +191 | 3,1 / 4,6 / 4,5 | −0,49 [−1,03; −0,37] |
| MOSSORO / Dix-Sept Rosado | seleção | 509 | 6,86 | 7,18 / 5,57 | +0,32 / −1,30 | 1,39 / 2,22 | 1,35 / 1,80 | 0,75 / 0,48 | 0,74 / 0,41 | +3 / −55 | 9,3 / 9,0 / 6,6 | 0,61 [0,53; 0,67] |
| MOSSORO / Dix-Sept Rosado | independentes | 5609 | 4,13 | 5,04 / 4,16 | +0,92 / +0,03 | 1,85 / 1,84 | 1,60 / 1,84 | 0,71 / 0,56 | 0,86 / 0,60 | +33 / −32 | 7,7 / 7,6 / 5,9 | −0,01 [−0,09; 0,08] |
| MOSSORO / Dix-Sept Rosado | DJF | 1838 | 5,55 | 6,05 / 4,66 | +0,51 / −0,88 | 1,74 / 1,96 | 1,66 / 1,75 | 0,65 / 0,61 | 0,74 / 0,48 | +7 / −54 | 8,2 / 8,0 / 6,0 | 0,21 [0,07; 0,34] |
| MOSSORO / Dix-Sept Rosado | MAM | 1899 | 2,92 | 3,88 / 3,33 | +0,96 / +0,41 | 1,81 / 1,44 | 1,53 / 1,38 | 0,49 / 0,49 | 1,01 / 0,77 | +81 / +6 | 4,6 / 5,9 / 4,9 | −0,57 [−0,74; −0,42] |
| MOSSORO / Dix-Sept Rosado | JJA | 1269 | 3,16 | 4,63 / 4,36 | +1,48 / +1,20 | 2,10 / 1,90 | 1,49 / 1,47 | 0,43 / 0,39 | 1,18 / 1,09 | +176 / +127 | 4,6 / 6,6 / 6,1 | −0,22 [−0,39; −0,07] |
| MOSSORO / Dix-Sept Rosado | SON | 603 | 5,64 | 6,51 / 4,79 | +0,87 / −0,84 | 1,71 / 2,38 | 1,47 / 2,22 | 0,77 / 0,33 | 0,81 / 0,49 | +27 / −53 | 8,8 / 9,0 / 6,3 | 0,48 [0,34; 0,60] |
| APODI (INMET A) | seleção | 695 | 3,46 | 4,74 / 4,65 | +1,28 / +1,19 | 2,02 / 1,79 | 1,56 / 1,34 | 0,67 / 0,52 | 1,37 / 0,71 | +163 / +78 | 5,5 / 7,7 / 6,0 | −0,27 [−0,45; −0,08] |
| APODI (INMET A) | independentes | 6460 | 2,53 | 3,65 / 3,51 | +1,12 / +0,98 | 1,82 / 1,64 | 1,43 / 1,31 | 0,65 / 0,62 | 1,17 / 0,93 | +150 / +83 | 4,5 / 6,2 / 5,4 | −0,23 [−0,42; −0,17] |
| APODI (INMET A) | DJF | 2068 | 2,90 | 3,98 / 3,64 | +1,07 / +0,74 | 1,84 / 1,44 | 1,49 / 1,23 | 0,63 / 0,64 | 1,17 / 0,77 | +129 / +35 | 4,9 / 6,8 / 5,1 | −0,64 [−0,98; −0,53] |
| APODI (INMET A) | MAM | 2033 | 1,81 | 2,73 / 2,69 | +0,93 / +0,88 | 1,64 / 1,48 | 1,36 / 1,20 | 0,51 / 0,59 | 1,07 / 1,00 | +139 / +106 | 3,5 / 4,6 / 4,6 | −0,23 [−0,51; −0,10] |
| APODI (INMET A) | JJA | 982 | 2,52 | 3,70 / 4,39 | +1,18 / +1,88 | 1,75 / 2,25 | 1,29 / 1,24 | 0,62 / 0,66 | 1,02 / 1,04 | +135 / +254 | 4,4 / 5,8 / 6,4 | 0,39 [0,36; 0,50] |
| APODI (INMET A) | SON | 1377 | 3,05 | 4,48 / 3,90 | +1,43 / +0,85 | 2,06 / 1,63 | 1,48 / 1,39 | 0,65 / 0,50 | 1,31 / 0,87 | +193 / +59 | 5,1 / 7,4 / 5,5 | −0,60 [−1,01; −0,35] |
| CALCANHAR (cape lighthouse) | seleção | 200 | 4,88 | 6,91 / 7,43 | +2,04 / +2,56 | 2,35 / 2,80 | 1,17 / 1,15 | 0,56 / 0,54 | 1,13 / 1,04 | +168 / +225 | 6,2 / 8,7 / 9,1 | 0,30 [0,24; 0,35] |
| CALCANHAR (cape lighthouse) | independentes | 1398 | 4,09 | 5,80 / 6,40 | +1,71 / +2,31 | 2,27 / 2,75 | 1,50 / 1,49 | 0,50 / 0,49 | 1,12 / 1,10 | +158 / +234 | 5,7 / 7,8 / 8,4 | 0,32 [0,28; 0,35] |
| CALCANHAR (cape lighthouse) | DJF | 605 | 4,39 | 5,75 / 6,30 | +1,36 / +1,92 | 1,88 / 2,24 | 1,30 / 1,16 | 0,39 / 0,52 | 1,06 / 1,08 | +113 / +175 | 5,7 / 7,3 / 7,8 | 0,30 [0,25; 0,34] |
| CALCANHAR (cape lighthouse) | MAM | 419 | 3,42 | 4,95 / 5,49 | +1,53 / +2,07 | 2,15 / 2,54 | 1,51 / 1,46 | 0,48 / 0,49 | 1,15 / 1,12 | +169 / +246 | 5,1 / 7,1 / 7,3 | 0,28 [0,21; 0,35] |
| CALCANHAR (cape lighthouse) | JJA | 203 | 3,89 | 6,82 / 7,77 | +2,93 / +3,88 | 3,26 / 4,11 | 1,43 / 1,36 | 0,64 / 0,60 | 1,05 / 0,80 | +314 / +459 | 6,2 / 8,9 / 9,4 | 0,37 [0,30; 0,43] |
| CALCANHAR (cape lighthouse) | SON | 171 | 4,91 | 6,83 / 7,35 | +1,91 / +2,44 | 2,41 / 2,88 | 1,46 / 1,52 | 0,33 / 0,23 | 0,93 / 0,87 | +142 / +196 | 6,7 / 8,5 / 9,0 | 0,30 [0,21; 0,38] |
| SOBRAL (INMET A) | independentes | 3764 | 0,28 | 2,44 / 2,10 | +2,15 / +1,82 | 2,55 / 2,18 | 1,37 / 1,20 | 0,38 / 0,46 | 1,92 / 1,76 | +1542 / +1081 | 1,2 / 4,5 / 4,1 | −0,37 [−0,52; −0,31] |
| SOBRAL (INMET A) | DJF | 676 | 0,27 | 2,48 / 2,01 | +2,21 / +1,74 | 2,67 / 2,07 | 1,50 / 1,13 | 0,33 / 0,37 | 2,02 / 1,50 | +1550 / +671 | 1,1 / 4,7 / 3,7 | −0,66 [−0,81; −0,46] |
| SOBRAL (INMET A) | MAM | 2151 | 0,17 | 2,26 / 1,80 | +2,09 / +1,63 | 2,49 / 1,96 | 1,37 / 1,09 | 0,30 / 0,36 | 2,33 / 1,89 | +2165 / +1089 | 0,3 / 4,2 / 3,5 | −0,62 [−0,88; −0,52] |
| SOBRAL (INMET A) | JJA | 937 | 0,55 | 2,81 / 2,86 | +2,26 / +2,31 | 2,60 / 2,68 | 1,28 / 1,36 | 0,48 / 0,52 | 1,45 / 1,61 | +1037 / +1261 | 2,1 / 4,8 / 5,2 | 0,06 [0,00; 0,11] |

<!-- fim:estacoes_comum -->

## Ciclo diurno: EXP03 × ERA5 × observação

Hora local (UTC−3), mesmas horas para as três fontes. A última coluna compara só a forma e a amplitude: a média diária de cada curva foi retirada.

### Perfiladores, 100 m

<!-- tabela:diurno_perfiladores -->

| Sítio | Grupo | n | Amplitude obs / EXP03 / ERA5 (m/s) | Hora do máximo obs / EXP03 / ERA5 | r da curva EXP03 / ERA5 | RMSE da curva sem a média EXP03 / ERA5 (m/s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| P0 LiDAR | independentes | 306 | 2,22 / 1,28 / 1,39 | 0 / 22 / 21 | 0,79 / 0,40 | 0,43 / 0,61 |
| P0 LiDAR | DJF | 306 | 2,22 / 1,28 / 1,39 | 0 / 22 / 21 | 0,79 / 0,40 | 0,43 / 0,61 |
| Porto-Ilha | independentes | 7715 | 4,44 / 4,49 / 3,05 | 22 / 20 / 21 | 0,95 / 0,93 | 0,44 / 0,67 |
| Porto-Ilha | DJF | 1765 | 5,08 / 3,80 / 3,46 | 20 / 21 / 20 | 0,96 / 0,97 | 0,53 / 0,59 |
| Porto-Ilha | MAM | 2159 | 3,35 / 3,43 / 2,29 | 23 / 21 / 21 | 0,86 / 0,90 | 0,53 / 0,47 |
| Porto-Ilha | JJA | 2395 | 4,92 / 6,38 / 3,08 | 22 / 20 / 21 | 0,92 / 0,83 | 0,80 / 0,99 |
| Porto-Ilha | SON | 1396 | 5,83 / 5,52 / 4,69 | 21 / 20 / 20 | 0,98 / 0,95 | 0,42 / 0,74 |
| P1 SODAR | independentes | 6159 | 1,88 / 0,89 / 0,85 | 14 / 15 / 21 | 0,47 / −0,24 | 0,48 / 0,65 |
| P1 SODAR | DJF | 2059 | 2,74 / 1,17 / 1,24 | 13 / 22 / 21 | 0,69 / 0,46 | 0,58 / 0,69 |
| P1 SODAR | MAM | 1679 | 2,59 / 2,14 / 0,89 | 15 / 15 / 20 | 0,91 / 0,73 | 0,32 / 0,62 |
| P1 SODAR | JJA | 1701 | 1,63 / 1,80 / 1,37 | 14 / 7 / 6 | −0,01 / −0,64 | 0,60 / 0,78 |
| P1 SODAR | SON | 720 | 2,03 / 2,52 / 2,36 | 11 / 6 / 8 | 0,14 / 0,05 | 0,87 / 0,87 |

<!-- fim:diurno_perfiladores -->

### Estações, 10 m

Mossoró, Calcanhar e Parnaíba (aeroporto) não têm cobertura horária suficiente para o ciclo diurno.

<!-- tabela:diurno_estacoes -->

| Sítio | Grupo | n | Amplitude obs / EXP03 / ERA5 (m/s) | Hora do máximo obs / EXP03 / ERA5 | r da curva EXP03 / ERA5 | RMSE da curva sem a média EXP03 / ERA5 (m/s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| PARNAIBA (INMET A) | independentes | 8300 | 1,78 / 2,42 / 1,28 | 15 / 16 / 10 | 0,97 / 0,91 | 0,30 / 0,32 |
| PARNAIBA (INMET A) | DJF | 2119 | 2,42 / 3,62 / 1,62 | 15 / 15 / 16 | 0,95 / 0,90 | 0,44 / 0,40 |
| PARNAIBA (INMET A) | MAM | 3205 | 1,67 / 2,52 / 1,39 | 15 / 15 / 14 | 0,93 / 0,94 | 0,39 / 0,22 |
| PARNAIBA (INMET A) | JJA | 2293 | 1,28 / 2,41 / 1,20 | 16 / 8 / 11 | 0,89 / 0,71 | 0,42 / 0,32 |
| PARNAIBA (INMET A) | SON | 683 | 2,93 / 3,20 / 1,57 | 14 / 16 / 17 | 0,90 / 0,47 | 0,46 / 0,90 |
| SAO LUIS (INMET A) | independentes | 11960 | 1,97 / 2,07 / 0,88 | 15 / 15 / 16 | 0,90 / 0,90 | 0,35 / 0,53 |
| SAO LUIS (INMET A) | DJF | 3989 | 2,25 / 2,56 / 1,45 | 15 / 15 / 15 | 0,90 / 0,90 | 0,36 / 0,45 |
| SAO LUIS (INMET A) | MAM | 4019 | 1,88 / 2,27 / 1,04 | 14 / 15 / 16 | 0,80 / 0,67 | 0,44 / 0,54 |
| SAO LUIS (INMET A) | JJA | 2653 | 1,86 / 1,73 / 0,82 | 15 / 10 / 9 | 0,85 / 0,31 | 0,41 / 0,70 |
| SAO LUIS (INMET A) | SON | 1299 | 2,19 / 1,85 / 1,15 | 15 / 15 / 8 | 0,89 / 0,76 | 0,45 / 0,63 |
| SAO LUIS / Cunha Machado | independentes | 13029 | 2,89 / 1,33 / 0,90 | 16 / 15 / 16 | 0,88 / 0,95 | 0,75 / 0,80 |
| SAO LUIS / Cunha Machado | DJF | 4297 | 3,79 / 1,85 / 1,50 | 16 / 15 / 16 | 0,86 / 0,96 | 0,91 / 0,87 |
| SAO LUIS / Cunha Machado | MAM | 4390 | 2,54 / 1,63 / 1,10 | 15 / 15 / 16 | 0,77 / 0,83 | 0,63 / 0,70 |
| SAO LUIS / Cunha Machado | JJA | 2904 | 2,27 / 1,37 / 0,80 | 10 / 10 / 9 | 0,64 / 0,34 | 0,67 / 0,80 |
| SAO LUIS / Cunha Machado | SON | 1438 | 3,37 / 1,04 / 1,08 | 16 / 16 / 8 | 0,76 / 0,79 | 1,02 / 0,98 |
| FORTALEZA (INMET A) | independentes | 12642 | 2,46 / 1,34 / 1,72 | 13 / 13 / 12 | 0,96 / 0,95 | 0,54 / 0,34 |
| FORTALEZA (INMET A) | DJF | 4244 | 2,79 / 1,36 / 1,87 | 13 / 13 / 13 | 0,97 / 0,96 | 0,54 / 0,33 |
| FORTALEZA (INMET A) | MAM | 4264 | 2,27 / 1,59 / 1,75 | 13 / 14 / 12 | 0,90 / 0,95 | 0,50 / 0,30 |
| FORTALEZA (INMET A) | JJA | 2759 | 2,42 / 1,24 / 2,23 | 13 / 13 / 10 | 0,79 / 0,85 | 0,66 / 0,50 |
| FORTALEZA (INMET A) | SON | 1375 | 3,09 / 1,21 / 1,52 | 14 / 12 / 10 | 0,88 / 0,91 | 0,70 / 0,51 |
| FORTALEZA / Pinto Martins | independentes | 13036 | 3,21 / 1,35 / 1,63 | 13 / 13 / 11 | 0,95 / 0,97 | 0,86 / 0,62 |
| FORTALEZA / Pinto Martins | DJF | 4297 | 3,42 / 1,37 / 1,79 | 12 / 13 / 13 | 0,92 / 0,95 | 0,88 / 0,64 |
| FORTALEZA / Pinto Martins | MAM | 4396 | 3,21 / 1,61 / 1,69 | 13 / 14 / 12 | 0,90 / 0,95 | 0,79 / 0,60 |
| FORTALEZA / Pinto Martins | JJA | 2906 | 3,37 / 1,24 / 2,12 | 12 / 12 / 10 | 0,87 / 0,91 | 0,95 / 0,70 |
| FORTALEZA / Pinto Martins | SON | 1437 | 3,85 / 1,23 / 1,38 | 12 / 12 / 10 | 0,93 / 0,94 | 0,97 / 0,78 |
| JAGUARUANA (INMET A) | independentes | 4570 | 2,31 / 3,18 / 1,96 | 15 / 16 / 11 | 0,85 / 0,95 | 0,55 / 0,27 |
| JAGUARUANA (INMET A) | DJF | 2132 | 3,11 / 3,77 / 2,50 | 15 / 16 / 16 | 0,84 / 0,89 | 0,68 / 0,50 |
| JAGUARUANA (INMET A) | MAM | 2044 | 1,92 / 2,91 / 1,90 | 10 / 16 / 11 | 0,82 / 0,96 | 0,54 / 0,20 |
| JAGUARUANA (INMET A) | JJA | 394 | 1,76 / 2,12 / 2,15 | 10 / 16 / 11 | 0,62 / 0,89 | 0,54 / 0,38 |
| APODI (INMET A) | independentes | 6460 | 2,46 / 3,57 / 1,95 | 19 / 18 / 9 | 0,85 / 0,89 | 0,52 / 0,40 |
| APODI (INMET A) | DJF | 2068 | 3,77 / 5,02 / 2,43 | 18 / 18 / 19 | 0,89 / 0,94 | 0,67 / 0,49 |
| APODI (INMET A) | MAM | 2033 | 2,25 / 2,44 / 2,07 | 10 / 19 / 10 | 0,79 / 0,93 | 0,47 / 0,28 |
| APODI (INMET A) | JJA | 982 | 2,95 / 3,60 / 3,11 | 9 / 9 / 10 | 0,91 / 0,91 | 0,43 / 0,40 |
| APODI (INMET A) | SON | 1377 | 3,65 / 5,43 / 1,81 | 19 / 18 / 20 | 0,84 / 0,66 | 0,86 / 0,73 |
| SOBRAL (INMET A) | independentes | 3764 | 0,88 / 2,91 / 2,51 | 13 / 16 / 11 | 0,83 / 0,92 | 0,68 / 0,70 |
| SOBRAL (INMET A) | DJF | 676 | 1,10 / 3,47 / 2,47 | 13 / 16 / 15 | 0,81 / 0,79 | 0,87 / 0,70 |
| SOBRAL (INMET A) | MAM | 2151 | 0,65 / 2,84 / 2,17 | 15 / 16 / 11 | 0,80 / 0,88 | 0,71 / 0,64 |
| SOBRAL (INMET A) | JJA | 937 | 1,75 / 3,34 / 3,59 | 12 / 10 / 10 | 0,85 / 0,90 | 0,64 / 0,89 |

<!-- fim:diurno_estacoes -->

## Ciclo diurno no P1 (todas as horas)

<!-- tabela:ciclo_p1 -->

| Grupo | Altura (m) | Amplitude obs / EXP03 (m/s) | Erro de amplitude [IC 95 %] | Hora do máximo obs / EXP03 (local) | Erro de fase (h) [IC 95 %] | r da curva |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| nov/2021 | 50 | 4,48 / 0,83 | −3,66 [−4,26; −2,56] | 12 / 22 | 10 [−12; 11] | 0,13 |
| nov/2021 | 100 | 3,51 / 0,87 | −2,65 [−3,27; −1,53] | 12 / 22 | 10 [−12; 11] | 0,12 |
| nov/2021 | 150 | 2,58 / 0,85 | −1,72 [−2,29; −0,82] | 12 / 22 | 10 [−12; 11] | 0,24 |
| nov/2021 | 200 | 2,15 / 1,00 | −1,14 [−1,66; −0,43] | 12 / 23 | 11 [−12; 11] | 0,36 |
| fora de nov/2021 | 50 | 2,89 / 0,83 | −2,06 [−2,32; −1,76] | 14 / 15 | 1 [0; 3] | 0,32 |
| fora de nov/2021 | 100 | 1,81 / 0,85 | −0,96 [−1,24; −0,64] | 14 / 15 | 1 [−7; 9] | 0,38 |
| fora de nov/2021 | 150 | 1,52 / 0,97 | −0,56 [−0,84; −0,17] | 22 / 22 | 0 [−7; 8] | 0,65 |
| fora de nov/2021 | 200 | 1,85 / 1,40 | −0,45 [−0,78; −0,07] | 23 / 21 | −2 [−4; 7] | 0,80 |
| independentes | 50 | 2,95 / 0,87 | −2,07 [−2,32; −1,74] | 14 / 15 | 1 [0; 2] | 0,39 |
| independentes | 100 | 1,88 / 0,89 | −0,99 [−1,26; −0,67] | 14 / 15 | 1 [−1; 8] | 0,47 |
| independentes | 150 | 1,56 / 0,94 | −0,62 [−0,87; −0,24] | 22 / 22 | 0 [−7; 8] | 0,69 |
| independentes | 200 | 1,88 / 1,32 | −0,55 [−0,87; −0,18] | 23 / 21 | −2 [−4; 7] | 0,80 |
| DJF | 50 | 3,84 / 1,12 | −2,71 [−3,24; −2,11] | 13 / 22 | 9 [−12; 11] | 0,55 |
| DJF | 100 | 2,74 / 1,17 | −1,57 [−2,12; −1,07] | 13 / 22 | 9 [−12; 11] | 0,69 |
| DJF | 150 | 2,20 / 1,25 | −0,95 [−1,42; −0,51] | 22 / 22 | 0 [−12; 10] | 0,82 |
| DJF | 200 | 1,99 / 1,34 | −0,64 [−1,17; −0,15] | 21 / 19 | −2 [−5; 3] | 0,88 |
| MAM | 50 | 3,21 / 2,11 | −1,10 [−1,62; −0,63] | 15 / 15 | 0 [−1; 3] | 0,82 |
| MAM | 100 | 2,59 / 2,14 | −0,45 [−0,93; 0,12] | 15 / 15 | 0 [−5; 2] | 0,91 |
| MAM | 150 | 2,03 / 2,14 | 0,11 [−0,50; 0,62] | 16 / 15 | −1 [−5; 1] | 0,91 |
| MAM | 200 | 1,87 / 2,14 | 0,27 [−0,43; 0,80] | 16 / 15 | −1 [−9; 2] | 0,76 |
| JJA | 50 | 2,73 / 1,67 | −1,07 [−1,79; −0,14] | 14 / 7 | −7 [−8; −6] | −0,05 |
| JJA | 100 | 1,63 / 1,80 | 0,17 [−0,70; 1,05] | 14 / 7 | −7 [−8; −6] | −0,01 |
| JJA | 150 | 1,59 / 2,05 | 0,46 [−0,25; 1,29] | 6 / 6 | 0 [0; 10] | 0,45 |
| JJA | 200 | 2,74 / 2,80 | 0,05 [−0,90; 1,08] | 23 / 6 | 7 [0; 9] | 0,64 |
| SON (set/2022) | 50 | 2,74 / 2,39 | −0,35 [−1,18; 0,66] | 11 / 6 | −5 [−7; −2] | −0,15 |
| SON (set/2022) | 100 | 2,03 / 2,52 | 0,49 [−0,39; 1,39] | 11 / 6 | −5 [−7; 7] | 0,14 |
| SON (set/2022) | 150 | 1,86 / 2,59 | 0,73 [0,17; 1,47] | 3 / 6 | 3 [−3; 8] | 0,52 |
| SON (set/2022) | 200 | 2,16 / 2,82 | 0,66 [0,11; 1,94] | 3 / 6 | 3 [0; 7] | 0,67 |

<!-- fim:ciclo_p1 -->

Quando o ciclo é fraco ou bimodal, a hora do máximo é instável: veja a curva inteira em `diurnal_curves.csv`.

## Limites

- P0: só há dados em nov–dez/2021; "independentes" é apenas dez/2021.
- P1: o SODAR termina em out/2022 e SON tem um só mês. O fuso UTC−3 foi estabelecido pelos dados, não por documento do operador, e a convenção de carimbo não foi verificada. O LiDAR do P1 entra só na MEQ-07.2 (1 a 8/11/2021).
- Porto-Ilha e P1 têm no máximo um ano em cada estação do ano: as diferenças sazonais misturam estação e ano.
- O ERA5 é a forçante da EXP03: a comparação mede o que o aninhamento acrescenta, não duas fontes independentes.
- Sobral registra média de 0,28 m/s, baixa demais para um anemômetro exposto; o resultado dessa estação não deve ser interpretado antes de conferir o sensor.
- ANM-1: altura e fuso desconhecidos (UTC assumido); por isso fica à parte (`anm_*.csv`), comparada com vários níveis do modelo.
- QC assimétrico entre instrumentos (`DEC-MEQ-004`).
- As duas estações de Fortaleza caem na mesma célula.
- Não houve correção para comparações múltiplas (sítios × estações do ano).

## Arquivos

- `scores.csv`, `diurnal_metrics.csv`, `diurnal_curves.csv`, `hours_per_month.csv`: métricas e ciclos médios.
- `scores_monthly.csv`: Porto-Ilha e P1 mês a mês. `scores_day_bootstrap.csv`: mesmas métricas com intervalos por dias inteiros.
- `exp03_site_series.csv.gz`, `exp03_level_heights.csv`: séries horárias da EXP03 nos sítios. Séries observadas não são publicadas.
