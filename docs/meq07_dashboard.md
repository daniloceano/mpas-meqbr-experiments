# Página de avaliação da MEQ-07

`results/report/meq07_avaliacao.html`: acompanhamento da rodada, exploração, validação nos sítios, ganho sobre o ERA5 e recurso eólico da EXP03. Resultados preliminares; não muda a situação da MEQ-07 nem ratifica configuração.

Abra dentro de `results/report/` (usa `assets/vendor/` e os mapas de `assets/interactive/layers/`). Funciona sem rede; com rede, relê o `status.json` da branch `monitor`.

## Refazer

```bash
# 1. estatísticas por sítio, no Swell (1 processo, cerca de 2,5 min; não relê history)
python scripts/08_site_validation/site_diagnostics.py --repo <cópia> --data <checkout com data/> --series <séries da EXP03> --out <pasta>
# 2. página, em qualquer máquina
git fetch origin monitor
python scripts/06_report/build_meq07_dashboard.py
```

## Entradas

| Conteúdo | Arquivo |
|---|---|
| Métricas com IC e ciclo diurno | `results/site_validation/meq07_1/` |
| IC das comparações com o ERA5 (dias inteiros) | `results/site_validation/meq07_1/scores_day_bootstrap.csv` |
| Distribuição, rosa, perfil, escala, espectro, rival corrigido | `results/site_validation/meq07_dashboard/site_diagnostics.json` |
| Andamento da rodada | branch `monitor` |
| Cobertura das observações | `results/obs_availability/` |
| Climatologia do ERA5 1990–2020 | `results/tables/era5_climatology_sites.csv` |
| Mapas de nov/2021 e out/2022 | camadas do relatório principal (MEQ-03) |

Os números do texto são calculados pelo gerador a partir dessas tabelas. As frases de interpretação não são: **releia os capítulos 3, 4, 5 e 7 sempre que entrarem meses novos.** Última releitura: 01/01/2027, com o ERA5 nos 20 meses. Os avisos “ERA5 parcial” só voltam se faltar algum mês.

## Estrutura pronta, à espera de dados ou decisão

| Painel | Falta |
|---|---|
| Mapas climatológicos da produção | autorização para compostos do domínio |
| Incerteza de longo prazo (MCP) | 12 meses balanceados ou mais e decisão sobre estender a rodada |

Só estatísticas entram na página e no repositório; as séries observadas não são publicadas.
