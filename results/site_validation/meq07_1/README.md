# MEQ-07.1 — validação independente nos sítios (EXP03 × ERA5 × observação)

Leitura da produção da EXP03 (MEQ-06.10) só nas células dos sítios, 2021-11-01 00 a 2023-06-30 23 UTC (14.568 arquivos `history`). Nenhum mapa ou composto de domínio.

## Reprodução

```
scripts/08_site_validation/extract_exp03_sites.py --repo . --run <diretório da rodada> --out <pasta nova>
scripts/08_site_validation/analyze_sites.py --repo . --data <checkout com data/> --series <pasta da extração> --out <pasta nova>
```

Proveniência (arquivos lidos, células, MD5 das entradas e saídas): `results/provenance/MEQ-07.1/`. Os arquivos `history` foram registrados por nome, tamanho e data de modificação, sem MD5.

## Método

- Célula: oceânica mais próxima para perfiladores; terrestre mais próxima para estações (critério da MEQ-03). P0 e P1 caem na mesma célula.
- QC e média horária da MEQ-04 (`obs.to_hourly`). Bootstrap em blocos de 24 h.
- Grupos: seleção = nov/2021 e out/2022; independentes = demais meses; estações do ano só com meses independentes.
- Skill = 1 − MSE(EXP03)/MSE(ERA5), nas mesmas horas. "RMSE sem viés" remove o viés médio de cada fonte.
- Ciclo diurno em hora local (UTC−3). Amplitude = máximo − mínimo da curva média horária.
- Verificação: nov/2021 no P0 reproduz a rodada de 90 processos (mesmo n, viés, RMSE e r em 50–200 m; `check_nov2021_vs_60x90.csv`).

## Perfiladores a 100 m, horas comuns com o ERA5

| Sítio | Grupo | n | Fonte | Média obs / modelo (m/s) | Viés | RMSE | RMSE sem viés | r | σmod/σobs | Viés WPD (%) | p90 obs / modelo | Skill vs ERA5 [IC 95 %] |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| P0 LiDAR | seleção | 506 | EXP03 | 9,45 / 8,54 | -0,91 | 1,93 | 1,70 | 0,47 | 0,62 | -30 | 11,7 / 10,1 | 0,40 [0,32; 0,51] |
| P0 LiDAR | seleção | 506 | ERA5 | 9,45 / 7,55 | -1,89 | 2,49 | 1,62 | 0,53 | 0,57 | -51 | 11,7 / 9,0 | – |
| P0 LiDAR | independentes | 302 | EXP03 | 9,97 / 8,11 | -1,86 | 2,51 | 1,69 | 0,49 | 0,69 | -48 | 12,4 / 9,7 | 0,04 [-0,14; 0,19] |
| P0 LiDAR | independentes | 302 | ERA5 | 9,97 / 7,98 | -1,99 | 2,57 | 1,63 | 0,52 | 0,60 | -51 | 12,4 / 9,6 | – |
| P0 LiDAR | DJF | 302 | EXP03 | 9,97 / 8,11 | -1,86 | 2,51 | 1,69 | 0,49 | 0,69 | -48 | 12,4 / 9,7 | 0,04 [-0,14; 0,19] |
| P0 LiDAR | DJF | 302 | ERA5 | 9,97 / 7,98 | -1,99 | 2,57 | 1,63 | 0,52 | 0,60 | -51 | 12,4 / 9,6 | – |
| Porto-Ilha | seleção | 740 | EXP03 | 11,64 / 11,41 | -0,24 | 1,75 | 1,74 | 0,80 | 0,95 | -7 | 15,5 / 15,5 | 0,49 [0,42; 0,58] |
| Porto-Ilha | seleção | 740 | ERA5 | 11,64 / 9,74 | -1,90 | 2,47 | 1,57 | 0,85 | 0,68 | -44 | 15,5 / 12,4 | – |
| Porto-Ilha | independentes | 1396 | EXP03 | 10,44 / 10,20 | -0,24 | 1,57 | 1,56 | 0,82 | 0,96 | -7 | 14,2 / 14,0 | 0,54 [0,41; 0,62] |
| Porto-Ilha | independentes | 1396 | ERA5 | 10,44 / 8,62 | -1,82 | 2,31 | 1,42 | 0,85 | 0,70 | -46 | 14,2 / 11,3 | – |
| Porto-Ilha | SON | 1396 | EXP03 | 10,44 / 10,20 | -0,24 | 1,57 | 1,56 | 0,82 | 0,96 | -7 | 14,2 / 14,0 | 0,54 [0,41; 0,62] |
| Porto-Ilha | SON | 1396 | ERA5 | 10,44 / 8,62 | -1,82 | 2,31 | 1,42 | 0,85 | 0,70 | -46 | 14,2 / 11,3 | – |
| P1 SODAR | seleção | 678 | EXP03 | 9,17 / 9,43 | 0,26 | 1,83 | 1,81 | 0,49 | 1,08 | 11 | 11,2 / 11,9 | 0,18 [-0,09; 0,32] |
| P1 SODAR | seleção | 678 | ERA5 | 9,17 / 7,69 | -1,48 | 2,02 | 1,38 | 0,61 | 0,73 | -42 | 11,2 / 9,4 | – |
| P1 SODAR | independentes | 1458 | EXP03 | 9,57 / 9,60 | 0,02 | 2,10 | 2,10 | 0,41 | 1,27 | 6 | 11,6 / 12,3 | -0,09 [-0,33; 0,15] |
| P1 SODAR | independentes | 1458 | ERA5 | 9,57 / 8,10 | -1,48 | 2,02 | 1,37 | 0,61 | 0,79 | -40 | 11,6 / 9,7 | – |
| P1 SODAR | DJF | 738 | EXP03 | 9,26 / 8,16 | -1,09 | 2,02 | 1,70 | 0,49 | 0,73 | -34 | 11,5 / 9,8 | 0,05 [-0,07; 0,16] |
| P1 SODAR | DJF | 738 | ERA5 | 9,26 / 7,75 | -1,51 | 2,08 | 1,43 | 0,65 | 0,71 | -43 | 11,5 / 9,4 | – |
| P1 SODAR | SON | 720 | EXP03 | 9,90 / 11,07 | 1,17 | 2,18 | 1,84 | 0,31 | 1,27 | 42 | 11,6 / 13,0 | -0,25 [-0,79; 0,24] |
| P1 SODAR | SON | 720 | ERA5 | 9,90 / 8,45 | -1,45 | 1,95 | 1,31 | 0,50 | 0,90 | -37 | 11,6 / 9,9 | – |

## Perfiladores a 100 m, todas as horas da EXP03

| Sítio | Grupo | n | Fonte | Média obs / modelo (m/s) | Viés | RMSE | RMSE sem viés | r | σmod/σobs | Viés WPD (%) | p90 obs / modelo | Skill vs ERA5 [IC 95 %] |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| P0 LiDAR | seleção | 506 | EXP03 | 9,45 / 8,54 | -0,91 | 1,93 | 1,70 | 0,47 | 0,62 | -30 | 11,7 / 10,1 | – |
| P0 LiDAR | independentes | 302 | EXP03 | 9,97 / 8,11 | -1,86 | 2,51 | 1,69 | 0,49 | 0,69 | -48 | 12,4 / 9,7 | – |
| P0 LiDAR | DJF | 302 | EXP03 | 9,97 / 8,11 | -1,86 | 2,51 | 1,69 | 0,49 | 0,69 | -48 | 12,4 / 9,7 | – |
| Porto-Ilha | seleção | 740 | EXP03 | 11,64 / 11,41 | -0,24 | 1,75 | 1,74 | 0,80 | 0,95 | -7 | 15,5 / 15,5 | – |
| Porto-Ilha | independentes | 7715 | EXP03 | 8,76 / 8,54 | -0,23 | 1,95 | 1,94 | 0,76 | 0,93 | -9 | 12,6 / 12,1 | – |
| Porto-Ilha | DJF | 1765 | EXP03 | 9,31 / 8,52 | -0,79 | 1,84 | 1,67 | 0,74 | 0,86 | -25 | 12,5 / 11,3 | – |
| Porto-Ilha | MAM | 2159 | EXP03 | 7,24 / 7,13 | -0,12 | 1,94 | 1,94 | 0,71 | 0,90 | -9 | 10,7 / 10,2 | – |
| Porto-Ilha | JJA | 2395 | EXP03 | 8,75 / 8,85 | 0,10 | 2,23 | 2,22 | 0,68 | 0,97 | 2 | 12,6 / 12,7 | – |
| Porto-Ilha | SON | 1396 | EXP03 | 10,44 / 10,20 | -0,24 | 1,57 | 1,56 | 0,82 | 0,96 | -7 | 14,2 / 14,0 | – |
| P1 SODAR | seleção | 678 | EXP03 | 9,17 / 9,43 | 0,26 | 1,83 | 1,81 | 0,49 | 1,08 | 11 | 11,2 / 11,9 | – |
| P1 SODAR | independentes | 6152 | EXP03 | 7,10 / 7,22 | 0,12 | 2,20 | 2,20 | 0,60 | 1,01 | 6 | 10,3 / 10,5 | – |
| P1 SODAR | DJF | 2059 | EXP03 | 7,93 / 7,00 | -0,93 | 2,09 | 1,87 | 0,57 | 0,75 | -35 | 10,7 / 9,1 | – |
| P1 SODAR | MAM | 1677 | EXP03 | 5,52 / 5,61 | 0,09 | 2,20 | 2,20 | 0,38 | 0,94 | 1 | 8,0 / 8,1 | – |
| P1 SODAR | JJA | 1696 | EXP03 | 6,46 / 7,46 | 0,99 | 2,33 | 2,11 | 0,49 | 1,14 | 53 | 9,1 / 10,2 | – |
| P1 SODAR | SON | 720 | EXP03 | 9,90 / 11,07 | 1,17 | 2,18 | 1,84 | 0,31 | 1,27 | 42 | 11,6 / 13,0 | – |

## Estações a 10 m, horas comuns com o ERA5

| Sítio | Grupo | n | Fonte | Média obs / modelo (m/s) | Viés | RMSE | RMSE sem viés | r | σmod/σobs | Viés WPD (%) | p90 obs / modelo | Skill vs ERA5 [IC 95 %] |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| PARNAIBA (INMET A) | independentes | 683 | EXP03 | 3,22 / 5,18 | 1,95 | 2,21 | 1,03 | 0,77 | 1,14 | 238 | 5,2 / 7,2 | -0,51 [-0,76; -0,41] |
| PARNAIBA (INMET A) | independentes | 683 | ERA5 | 3,22 / 4,55 | 1,33 | 1,80 | 1,21 | 0,59 | 0,92 | 121 | 5,2 / 6,0 | – |
| PARNAIBA (INMET A) | SON | 683 | EXP03 | 3,22 / 5,18 | 1,95 | 2,21 | 1,03 | 0,77 | 1,14 | 238 | 5,2 / 7,2 | -0,51 [-0,76; -0,41] |
| PARNAIBA (INMET A) | SON | 683 | ERA5 | 3,22 / 4,55 | 1,33 | 1,80 | 1,21 | 0,59 | 0,92 | 121 | 5,2 / 6,0 | – |
| PARNAIBA / Joao Silva Filho | seleção | 608 | EXP03 | 7,90 / 6,88 | -1,02 | 1,81 | 1,50 | 0,39 | 0,76 | -35 | 9,8 / 8,4 | 0,14 [0,04; 0,23] |
| PARNAIBA / Joao Silva Filho | seleção | 608 | ERA5 | 7,90 / 6,71 | -1,20 | 1,96 | 1,55 | 0,36 | 0,79 | -40 | 9,8 / 8,2 | – |
| PARNAIBA / Joao Silva Filho | independentes | 1235 | EXP03 | 7,25 / 6,10 | -1,15 | 2,01 | 1,65 | 0,44 | 0,66 | -44 | 9,3 / 7,5 | -0,22 [-0,37; -0,07] |
| PARNAIBA / Joao Silva Filho | independentes | 1235 | ERA5 | 7,25 / 6,32 | -0,93 | 1,82 | 1,57 | 0,51 | 0,67 | -38 | 9,3 / 7,8 | – |
| PARNAIBA / Joao Silva Filho | DJF | 453 | EXP03 | 7,44 / 5,54 | -1,90 | 2,33 | 1,34 | 0,72 | 0,50 | -62 | 9,3 / 6,7 | -0,66 [-0,96; -0,40] |
| PARNAIBA / Joao Silva Filho | DJF | 453 | ERA5 | 7,44 / 6,42 | -1,03 | 1,81 | 1,49 | 0,59 | 0,58 | -41 | 9,3 / 7,7 | – |
| PARNAIBA / Joao Silva Filho | SON | 782 | EXP03 | 7,13 / 6,42 | -0,71 | 1,81 | 1,66 | 0,41 | 0,68 | -31 | 9,3 / 7,8 | 0,03 [-0,13; 0,16] |
| PARNAIBA / Joao Silva Filho | SON | 782 | ERA5 | 7,13 / 6,26 | -0,87 | 1,83 | 1,62 | 0,46 | 0,73 | -35 | 9,3 / 7,8 | – |
| SAO LUIS (INMET A) | seleção | 1341 | EXP03 | 2,47 / 5,05 | 2,58 | 2,72 | 0,88 | 0,68 | 1,16 | 565 | 3,8 / 6,5 | 0,32 [0,29; 0,35] |
| SAO LUIS (INMET A) | seleção | 1341 | ERA5 | 2,47 / 5,62 | 3,15 | 3,30 | 1,00 | 0,58 | 1,16 | 792 | 3,8 / 7,1 | – |
| SAO LUIS (INMET A) | independentes | 1984 | EXP03 | 2,26 / 4,74 | 2,48 | 2,63 | 0,87 | 0,65 | 0,99 | 545 | 3,6 / 6,0 | 0,34 [0,29; 0,37] |
| SAO LUIS (INMET A) | independentes | 1984 | ERA5 | 2,26 / 5,33 | 3,07 | 3,24 | 1,04 | 0,56 | 1,11 | 817 | 3,6 / 6,8 | – |
| SAO LUIS (INMET A) | DJF | 685 | EXP03 | 2,27 / 4,46 | 2,20 | 2,32 | 0,74 | 0,70 | 0,91 | 440 | 3,6 / 5,7 | 0,42 [0,34; 0,48] |
| SAO LUIS (INMET A) | DJF | 685 | ERA5 | 2,27 / 5,19 | 2,92 | 3,04 | 0,84 | 0,64 | 0,97 | 733 | 3,6 / 6,4 | – |
| SAO LUIS (INMET A) | SON | 1299 | EXP03 | 2,25 / 4,88 | 2,63 | 2,78 | 0,89 | 0,65 | 1,00 | 599 | 3,6 / 6,2 | 0,31 [0,24; 0,34] |
| SAO LUIS (INMET A) | SON | 1299 | ERA5 | 2,25 / 5,40 | 3,15 | 3,35 | 1,12 | 0,54 | 1,16 | 860 | 3,6 / 7,0 | – |
| SAO LUIS / Cunha Machado | seleção | 1448 | EXP03 | 5,27 / 4,76 | -0,51 | 1,48 | 1,39 | 0,61 | 0,57 | -37 | 7,2 / 6,0 | -0,32 [-0,42; -0,18] |
| SAO LUIS / Cunha Machado | seleção | 1448 | ERA5 | 5,27 / 5,24 | -0,02 | 1,29 | 1,29 | 0,68 | 0,64 | -15 | 7,2 / 6,7 | – |
| SAO LUIS / Cunha Machado | independentes | 2182 | EXP03 | 4,81 / 4,45 | -0,36 | 1,51 | 1,47 | 0,55 | 0,53 | -36 | 7,2 / 5,6 | -0,23 [-0,35; -0,13] |
| SAO LUIS / Cunha Machado | independentes | 2182 | ERA5 | 4,81 / 4,97 | 0,16 | 1,36 | 1,36 | 0,64 | 0,63 | -9 | 7,2 / 6,3 | – |
| SAO LUIS / Cunha Machado | DJF | 744 | EXP03 | 4,97 / 4,15 | -0,82 | 1,67 | 1,46 | 0,62 | 0,43 | -54 | 7,2 / 5,1 | -0,53 [-0,83; -0,33] |
| SAO LUIS / Cunha Machado | DJF | 744 | ERA5 | 4,97 / 4,84 | -0,13 | 1,35 | 1,34 | 0,69 | 0,53 | -26 | 7,2 / 6,0 | – |
| SAO LUIS / Cunha Machado | SON | 1438 | EXP03 | 4,73 / 4,61 | -0,12 | 1,42 | 1,42 | 0,57 | 0,57 | -25 | 6,7 / 5,7 | -0,08 [-0,18; 0,03] |
| SAO LUIS / Cunha Machado | SON | 1438 | ERA5 | 4,73 / 5,03 | 0,30 | 1,37 | 1,34 | 0,63 | 0,68 | 1 | 6,7 / 6,5 | – |
| FORTALEZA (INMET A) | seleção | 1000 | EXP03 | 3,39 / 5,17 | 1,79 | 2,08 | 1,07 | 0,46 | 0,68 | 184 | 4,9 / 6,3 | 0,44 [0,37; 0,47] |
| FORTALEZA (INMET A) | seleção | 1000 | ERA5 | 3,39 / 5,99 | 2,60 | 2,77 | 0,96 | 0,61 | 0,82 | 342 | 4,9 / 7,2 | – |
| FORTALEZA (INMET A) | independentes | 2116 | EXP03 | 2,93 / 4,70 | 1,77 | 2,08 | 1,09 | 0,53 | 0,67 | 193 | 4,6 / 5,8 | 0,39 [0,36; 0,44] |
| FORTALEZA (INMET A) | independentes | 2116 | ERA5 | 2,93 / 5,42 | 2,49 | 2,66 | 0,95 | 0,69 | 0,90 | 361 | 4,6 / 6,8 | – |
| FORTALEZA (INMET A) | DJF | 741 | EXP03 | 3,07 / 4,39 | 1,32 | 1,64 | 0,98 | 0,62 | 0,57 | 111 | 4,7 / 5,2 | 0,51 [0,43; 0,59] |
| FORTALEZA (INMET A) | DJF | 741 | ERA5 | 3,07 / 5,25 | 2,19 | 2,35 | 0,86 | 0,74 | 0,90 | 282 | 4,7 / 6,7 | – |
| FORTALEZA (INMET A) | SON | 1375 | EXP03 | 2,86 / 4,87 | 2,01 | 2,28 | 1,07 | 0,56 | 0,68 | 244 | 4,5 / 5,9 | 0,35 [0,29; 0,39] |
| FORTALEZA (INMET A) | SON | 1375 | ERA5 | 2,86 / 5,51 | 2,65 | 2,82 | 0,96 | 0,69 | 0,89 | 411 | 4,5 / 6,8 | – |
| FORTALEZA / Pinto Martins | seleção | 1448 | EXP03 | 6,10 / 4,95 | -1,15 | 1,87 | 1,48 | 0,68 | 0,45 | -55 | 8,8 / 6,1 | -0,95 [-1,14; -0,79] |
| FORTALEZA / Pinto Martins | seleção | 1448 | ERA5 | 6,10 / 5,90 | -0,20 | 1,34 | 1,33 | 0,76 | 0,54 | -24 | 8,8 / 7,2 | – |
| FORTALEZA / Pinto Martins | independentes | 2180 | EXP03 | 5,69 / 4,70 | -0,98 | 1,80 | 1,51 | 0,65 | 0,44 | -54 | 8,2 / 5,8 | -0,96 [-1,18; -0,83] |
| FORTALEZA / Pinto Martins | independentes | 2180 | ERA5 | 5,69 / 5,55 | -0,14 | 1,29 | 1,28 | 0,76 | 0,59 | -23 | 8,2 / 6,9 | – |
| FORTALEZA / Pinto Martins | DJF | 743 | EXP03 | 5,84 / 4,39 | -1,45 | 2,09 | 1,51 | 0,74 | 0,36 | -66 | 8,8 / 5,2 | -1,53 [-1,93; -1,31] |
| FORTALEZA / Pinto Martins | DJF | 743 | ERA5 | 5,84 / 5,38 | -0,46 | 1,32 | 1,23 | 0,81 | 0,57 | -35 | 8,8 / 6,8 | – |
| FORTALEZA / Pinto Martins | SON | 1437 | EXP03 | 5,61 / 4,87 | -0,74 | 1,63 | 1,46 | 0,68 | 0,45 | -47 | 8,2 / 5,9 | -0,64 [-0,84; -0,53] |
| FORTALEZA / Pinto Martins | SON | 1437 | ERA5 | 5,61 / 5,64 | 0,03 | 1,27 | 1,27 | 0,76 | 0,59 | -16 | 8,2 / 7,0 | – |
| JAGUARUANA (INMET A) | seleção | 720 | EXP03 | 3,79 / 4,92 | 1,13 | 1,81 | 1,42 | 0,68 | 0,91 | 75 | 6,0 / 7,0 | 0,19 [0,11; 0,28] |
| JAGUARUANA (INMET A) | seleção | 720 | ERA5 | 3,79 / 5,26 | 1,47 | 2,01 | 1,38 | 0,67 | 0,57 | 79 | 6,0 / 6,6 | – |
| JAGUARUANA (INMET A) | independentes | 742 | EXP03 | 4,20 / 4,91 | 0,70 | 1,37 | 1,18 | 0,72 | 1,04 | 51 | 6,1 / 7,0 | -0,01 [-0,23; 0,15] |
| JAGUARUANA (INMET A) | independentes | 742 | ERA5 | 4,20 / 5,10 | 0,90 | 1,37 | 1,03 | 0,74 | 0,79 | 49 | 6,1 / 6,6 | – |
| JAGUARUANA (INMET A) | DJF | 742 | EXP03 | 4,20 / 4,91 | 0,70 | 1,37 | 1,18 | 0,72 | 1,04 | 51 | 6,1 / 7,0 | -0,01 [-0,23; 0,15] |
| JAGUARUANA (INMET A) | DJF | 742 | ERA5 | 4,20 / 5,10 | 0,90 | 1,37 | 1,03 | 0,74 | 0,79 | 49 | 6,1 / 6,6 | – |
| MOSSORO / Dix-Sept Rosado | seleção | 509 | EXP03 | 6,86 / 7,18 | 0,32 | 1,39 | 1,35 | 0,75 | 0,74 | 3 | 9,3 / 9,0 | 0,61 [0,53; 0,67] |
| MOSSORO / Dix-Sept Rosado | seleção | 509 | ERA5 | 6,86 / 5,57 | -1,30 | 2,22 | 1,80 | 0,48 | 0,41 | -55 | 9,3 / 6,6 | – |
| MOSSORO / Dix-Sept Rosado | independentes | 913 | EXP03 | 6,06 / 6,64 | 0,58 | 1,65 | 1,54 | 0,73 | 0,76 | 11 | 8,8 / 8,7 | 0,49 [0,40; 0,58] |
| MOSSORO / Dix-Sept Rosado | independentes | 913 | ERA5 | 6,06 / 5,02 | -1,05 | 2,32 | 2,07 | 0,42 | 0,50 | -54 | 8,8 / 6,5 | – |
| MOSSORO / Dix-Sept Rosado | DJF | 310 | EXP03 | 6,90 / 6,91 | 0,01 | 1,52 | 1,52 | 0,60 | 0,70 | -9 | 9,3 / 8,4 | 0,52 [0,41; 0,61] |
| MOSSORO / Dix-Sept Rosado | DJF | 310 | ERA5 | 6,90 / 5,46 | -1,44 | 2,19 | 1,65 | 0,48 | 0,49 | -56 | 9,3 / 6,7 | – |
| MOSSORO / Dix-Sept Rosado | SON | 603 | EXP03 | 5,64 / 6,51 | 0,87 | 1,71 | 1,47 | 0,77 | 0,81 | 27 | 8,8 / 9,0 | 0,48 [0,34; 0,60] |
| MOSSORO / Dix-Sept Rosado | SON | 603 | ERA5 | 5,64 / 4,79 | -0,84 | 2,38 | 2,22 | 0,33 | 0,49 | -53 | 8,8 / 6,3 | – |
| APODI (INMET A) | seleção | 695 | EXP03 | 3,46 / 4,74 | 1,28 | 2,02 | 1,56 | 0,67 | 1,37 | 163 | 5,5 / 7,7 | -0,27 [-0,45; -0,08] |
| APODI (INMET A) | seleção | 695 | ERA5 | 3,46 / 4,65 | 1,19 | 1,79 | 1,34 | 0,52 | 0,71 | 78 | 5,5 / 6,0 | – |
| APODI (INMET A) | independentes | 1377 | EXP03 | 3,05 / 4,48 | 1,43 | 2,06 | 1,48 | 0,65 | 1,31 | 193 | 5,1 / 7,4 | -0,60 [-1,01; -0,35] |
| APODI (INMET A) | independentes | 1377 | ERA5 | 3,05 / 3,90 | 0,85 | 1,63 | 1,39 | 0,50 | 0,87 | 59 | 5,1 / 5,5 | – |
| APODI (INMET A) | SON | 1377 | EXP03 | 3,05 / 4,48 | 1,43 | 2,06 | 1,48 | 0,65 | 1,31 | 193 | 5,1 / 7,4 | -0,60 [-1,01; -0,35] |
| APODI (INMET A) | SON | 1377 | ERA5 | 3,05 / 3,90 | 0,85 | 1,63 | 1,39 | 0,50 | 0,87 | 59 | 5,1 / 5,5 | – |
| CALCANHAR (cape lighthouse) | seleção | 200 | EXP03 | 4,88 / 6,91 | 2,04 | 2,35 | 1,17 | 0,56 | 1,13 | 168 | 6,2 / 8,7 | 0,30 [0,24; 0,35] |
| CALCANHAR (cape lighthouse) | seleção | 200 | ERA5 | 4,88 / 7,43 | 2,56 | 2,80 | 1,15 | 0,54 | 1,04 | 225 | 6,2 / 9,1 | – |
| CALCANHAR (cape lighthouse) | independentes | 292 | EXP03 | 4,74 / 6,53 | 1,79 | 2,27 | 1,40 | 0,35 | 1,04 | 142 | 6,2 / 8,2 | 0,30 [0,24; 0,36] |
| CALCANHAR (cape lighthouse) | independentes | 292 | ERA5 | 4,74 / 7,08 | 2,34 | 2,71 | 1,37 | 0,35 | 0,99 | 201 | 6,2 / 8,6 | – |
| CALCANHAR (cape lighthouse) | DJF | 121 | EXP03 | 4,50 / 6,11 | 1,61 | 2,06 | 1,29 | 0,29 | 1,18 | 142 | 5,7 / 7,6 | 0,30 [0,22; 0,38] |
| CALCANHAR (cape lighthouse) | DJF | 121 | ERA5 | 4,50 / 6,70 | 2,20 | 2,46 | 1,10 | 0,48 | 1,17 | 213 | 5,7 / 8,0 | – |
| CALCANHAR (cape lighthouse) | SON | 171 | EXP03 | 4,91 / 6,83 | 1,91 | 2,41 | 1,46 | 0,33 | 0,93 | 142 | 6,7 / 8,5 | 0,30 [0,21; 0,38] |
| CALCANHAR (cape lighthouse) | SON | 171 | ERA5 | 4,91 / 7,35 | 2,44 | 2,88 | 1,52 | 0,23 | 0,87 | 196 | 6,7 / 9,0 | – |

## Ciclo diurno no P1 (todas as horas)

| Grupo | Altura (m) | Amplitude obs / EXP03 (m/s) | Erro de amplitude [IC 95 %] | Hora do máximo obs / EXP03 (local) | Erro de fase (h) [IC 95 %] | r da curva |
|---|---:|---|---|---|---|---:|
| nov/2021 | 50 | 4,55 / 0,80 | -3,74 [-4,34; -2,45] | 9 / 22 | -11 [-11; 7] | -0,42 |
| nov/2021 | 100 | 3,62 / 0,87 | -2,75 [-3,42; -1,38] | 9 / 22 | -11 [-11; 7] | -0,30 |
| nov/2021 | 150 | 2,67 / 0,89 | -1,78 [-2,42; -0,71] | 9 / 22 | -11 [-11; 6] | -0,10 |
| nov/2021 | 200 | 2,02 / 1,08 | -0,94 [-1,82; -0,31] | 9 / 22 | -11 [-12; 6] | -0,07 |
| fora de nov/2021 | 50 | 2,91 / 0,85 | -2,06 [-2,33; -1,75] | 11 / 15 | 4 [3; 6] | -0,19 |
| fora de nov/2021 | 100 | 1,78 / 0,85 | -0,93 [-1,19; -0,57] | 11 / 15 | 4 [-3; 10] | -0,15 |
| fora de nov/2021 | 150 | 1,50 / 0,98 | -0,52 [-0,79; -0,20] | 19 / 16 | -3 [-4; 5] | 0,17 |
| fora de nov/2021 | 200 | 1,95 / 1,33 | -0,62 [-0,99; -0,19] | 19 / 16 | -3 [-4; -1] | 0,54 |
| independentes | 50 | 2,96 / 0,91 | -2,06 [-2,33; -1,71] | 11 / 15 | 4 [3; 6] | -0,13 |
| independentes | 100 | 1,84 / 0,90 | -0,94 [-1,19; -0,59] | 11 / 15 | 4 [3; 7] | -0,07 |
| independentes | 150 | 1,54 / 1,03 | -0,51 [-0,79; -0,19] | 19 / 16 | -3 [-4; 5] | 0,23 |
| independentes | 200 | 2,02 / 1,32 | -0,71 [-1,08; -0,26] | 19 / 16 | -3 [-4; -1] | 0,54 |
| DJF | 50 | 3,84 / 1,10 | -2,74 [-3,27; -2,12] | 10 / 15 | 5 [-12; 10] | -0,12 |
| DJF | 100 | 2,69 / 1,13 | -1,56 [-2,11; -1,03] | 10 / 22 | -12 [-12; 10] | 0,11 |
| DJF | 150 | 2,18 / 1,19 | -0,99 [-1,41; -0,56] | 19 / 22 | 3 [-11; 9] | 0,38 |
| DJF | 200 | 1,99 / 1,48 | -0,51 [-1,07; -0,09] | 18 / 17 | -1 [-2; 6] | 0,55 |
| MAM | 50 | 3,22 / 2,14 | -1,08 [-1,58; -0,62] | 12 / 17 | 5 [3; 7] | 0,13 |
| MAM | 100 | 2,54 / 2,21 | -0,33 [-0,84; 0,21] | 12 / 16 | 4 [-2; 6] | 0,38 |
| MAM | 150 | 2,04 / 2,39 | 0,35 [-0,41; 0,90] | 13 / 16 | 3 [-2; 5] | 0,61 |
| MAM | 200 | 1,89 / 2,29 | 0,40 [-0,32; 1,06] | 13 / 16 | 3 [-5; 5] | 0,75 |
| JJA | 50 | 2,75 / 1,72 | -1,03 [-1,79; -0,13] | 11 / 8 | -3 [-5; -3] | 0,13 |
| JJA | 100 | 1,65 / 1,85 | 0,20 [-0,65; 1,12] | 11 / 7 | -4 [-5; -3] | -0,28 |
| JJA | 150 | 1,45 / 1,96 | 0,50 [-0,22; 1,26] | 3 / 8 | 5 [-12; 11] | -0,55 |
| JJA | 200 | 2,70 / 2,43 | -0,27 [-1,15; 0,39] | 19 / 7 | -12 [-12; 11] | -0,00 |
| SON (set/2022) | 50 | 2,64 / 2,39 | -0,25 [-1,10; 0,69] | 8 / 6 | -2 [-4; 0] | 0,54 |
| SON (set/2022) | 100 | 1,94 / 2,52 | 0,58 [-0,30; 1,39] | 8 / 6 | -2 [-4; 10] | 0,53 |
| SON (set/2022) | 150 | 1,83 / 2,78 | 0,95 [0,34; 1,55] | 0 / 6 | 6 [0; 11] | 0,37 |
| SON (set/2022) | 200 | 2,02 / 2,93 | 0,91 [0,22; 1,67] | 0 / 6 | 6 [4; 10] | 0,13 |

Quando o ciclo é fraco ou bimodal, a hora do máximo é instável: veja a curva inteira em `diurnal_curves.csv`.

## Limites

- ERA5 horário só existe no Swell para 2021-11, 2021-12 e 2022-09 a 2022-11. **Faltam 15 meses**: 2022-01 a 2022-08 e 2022-12 a 2023-06. A comparação com o ERA5 fora da seleção cobre no máximo dez/2021, set/2022 e nov/2022.
- P0: só há dados em nov–dez/2021; "independentes" é apenas dez/2021.
- P1: o SODAR termina em out/2022. O fuso UTC é inferido (alinhamento com o P0, resolução de cerca de 1 h) e a convenção de carimbo não foi verificada. O LiDAR do P1 não foi usado.
- ANM-1: altura e fuso desconhecidos (UTC assumido); por isso fica à parte (`anm_*.csv`), comparada com vários níveis do modelo.
- QC assimétrico entre instrumentos (`DEC-MEQ-004`).
- As duas estações de Fortaleza caem na mesma célula.

## Arquivos

- `scores.csv`, `diurnal_metrics.csv`, `diurnal_curves.csv`, `hours_per_month.csv`: métricas e ciclos médios.
- `exp03_site_series.csv.gz`, `exp03_level_heights.csv`: séries horárias da EXP03 nos sítios. Séries observadas não são publicadas.
