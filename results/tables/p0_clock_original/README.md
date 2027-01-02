# Tabelas originais, com o relógio antigo do P0 (base da `DEC-MEQ-001`)

Guardadas em 02/01/2027, sem nenhuma alteração. São as tabelas em que a seleção da EXP03 (`DEC-MEQ-001`) se apoiou. Não use para análises novas: a versão válida está em `results/tables/`.

## Por que foram substituídas

1. **Relógio do P0.** O arquivo do LiDAR está em UTC−3 e era lido como UTC (evidência em `docs/data_sources.md`, seção 7). As linhas do P0 foram recalculadas. As de Porto-Ilha (LPI) não mudaram.
2. **Intervalos de confiança do INMET.** Um teste de lacuna comparava tempos em nanossegundos. Com o pandas 3, que lê datas em microssegundos, toda hora parecia uma lacuna e o bloco de 24 h virava um bloco de 1 h. Os intervalos publicados eram cerca de 2 vezes estreitos demais (1,5 a 2,6). As estimativas não mudam. As tabelas do LiDAR não tinham o problema.
   Corrigido o teste, os blocos contínuos ainda davam intervalos que não continham a própria estimativa, porque as estações têm muitas lacunas curtas. O INMET passou a sortear dias UTC inteiros.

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
- Nenhum veredito do LiDAR contra o ERA5 muda.
- O erro de fase do ciclo diurno do CTL a 100 m cai de 5 h para 2 h.

## O que muda no INMET

De 42 comparações com o ERA5, muda um veredito: EXP02 na estação 81715099999 em 2021 deixa de ter ganho detectável (skill 0,06; IC95% −0,02 a 0,15).

## Série horária do P0 no relatório

A série foi recalculada no relógio certo. Horas sem valor observado na versão já publicada foram deixadas em branco (2 a 50–250 m e mais 3 a 200 e 250 m), para não publicar observações novas.

## Reprodução

Os comandos estão em `docs/validation_protocol.md`. Com `MEQ_EOSOLAR_TO_UTC_H=0`, os roteiros devolvem as tabelas do P0 desta pasta com diferença máxima de 5e-6.
