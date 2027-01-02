# 10 — Teste com a máscara terra–mar corrigida (MEQ-07.2)

Plano e critérios: [`research/MEQ-07.2-land-mask-test-plan.md`](../../research/MEQ-07.2-land-mask-test-plan.md). **A simulação não foi iniciada.** Ela depende de autorização do responsável e da parada da produção (ponto de decisão de 30/11/2023).

| Roteiro | O que faz | Onde |
|---|---|---|
| `corrected_static.py` | Gera a `static.nc` corrigida: só muda as células que o mapa de solos transformou em mar | Swell, 1 processo |
| `prepare.sh` | Encadeia tudo antes da rodada: `static.nc`, `init.nc`, `sfc_update.nc` e um `init.nc` de controle | Swell, 1 processo, `nice 19` |
| `check_inputs.py` | Compara os arquivos preparados com os da produção (etapa `check` do `prepare.sh`) | Swell, 1 processo |
| `run_test.sh` | Roda a EXP03 com esses arquivos, de 21/10 a 01/12/2021, com 90 processos | Swell, máquina livre |

Pasta no Swell: `/p1-swell/danilocs/meq07_2_mask_test/`. Os arquivos da produção são só lidos.

## Como rodar

```
cd /p1-swell/danilocs/meq07_2_mask_test
code/10_mask_test/run_test.sh --check     # confere as travas; não grava nem inicia nada
MEQ_MASK_TEST_AUTHORIZED="nome, data" nohup code/10_mask_test/run_test.sh --run > run_test.log 2>&1 &
```

O roteiro recusa iniciar sem a autorização, com outro `atmosphere_model` ou o controlador da produção rodando, com carga acima de 12, com menos de 500 GB livres, ou se algum arquivo de entrada faltar ou tiver mudado. Depois de uma falha, `--run --resume` continua do último restart. Nada é apagado.

## O que muda em relação à produção

Só `init.nc`, e nele só as 1.204 células que voltam a ser terra (`sfc_update.nc` foi refeito e saiu idêntico). Executável, namelist, streams, condições de contorno, partição e fixação de processos são os mesmos. As condições de contorno são reaproveitadas porque a etapa que as gera não usa a máscara. A referência é a própria produção nas mesmas horas.
