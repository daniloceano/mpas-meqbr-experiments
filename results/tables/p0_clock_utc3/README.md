# Tabelas da MEQ-03 e MEQ-04.3 com o relógio do P0 corrigido (UTC−3)

O arquivo do LiDAR P0 está em UTC−3 e vinha sendo lido como UTC (MEQ-07.2; evidência em `docs/data_sources.md`, seção 7). Estas são as mesmas tabelas de `results/tables/`, recalculadas com as horas do P0 convertidas. Porto-Ilha (LPI) é idêntico nas duas versões.

As tabelas de `results/tables/` **não foram substituídas**: são a base da `DEC-MEQ-001` e do relatório principal.

## O que muda no P0 (nov/2021, 100 m)

| | RMSE antes | RMSE depois | r antes | r depois |
|---|---:|---:|---:|---:|
| CTL | 2,18 | 2,03 | 0,42 | 0,54 |
| EXP01 | 2,02 | 1,86 | 0,43 | 0,55 |
| EXP02 | 1,92 | 1,85 | 0,47 | 0,52 |
| EXP03 | 1,95 | 1,91 | 0,46 | 0,48 |
| EXP04 | 2,03 | 1,89 | 0,48 | 0,57 |
| EXP05 | 2,52 | 2,50 | 0,43 | 0,44 |
| EXP06 | 2,71 | 2,66 | 0,33 | 0,36 |
| ERA5 | 2,49 | 2,48 | 0,53 | 0,54 |

- Mudam 11 dos 84 testes pareados do P0 (`pairwise_before_after.csv`).
- A EXP03 não difere de forma detectável de EXP01, EXP02 e EXP04 em nenhuma altura, como antes. Contra o CTL, a vantagem passa a ser detectável só em 150 e 200 m.
- Nenhum veredito contra o ERA5 muda.
- O erro de fase do ciclo diurno do CTL a 100 m cai de 5 h para 2 h. Parte do "erro de fase de 5 h no P0" das notas científicas era o relógio.

## Reprodução

```
python scripts/02_validation/compute_site_metrics.py --experiments CTL EXP01 EXP02 EXP03 EXP04 EXP05 EXP06
python scripts/03_selection/rank_experiments.py --experiments CTL EXP01 EXP02 EXP03 EXP04 EXP05 EXP06 --tag current
python scripts/04_era5/added_value.py --experiments CTL EXP01 EXP02 EXP03 EXP04 EXP05 EXP06 --tag current
python scripts/04_era5/paired_components.py
```

Rodar em uma cópia à parte: os roteiros gravam em `results/tables/`. Com `MEQ_EOSOLAR_TO_UTC_H=0` eles devolvem as tabelas antigas com diferença máxima de 5e-6.
