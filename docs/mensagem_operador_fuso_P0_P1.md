# Rascunho de mensagem ao operador: fuso horário de P0 e P1

> Rascunho de 02/01/2027, **não enviado**. O pesquisador revisa e envia. Anexos sugeridos: `results/resource_maps/meq07_2/clock_lags.csv`, `clock_tide.csv` e `clock_shear.csv`.

**Assunto:** Fuso horário e referência de norte dos dados do LiDAR P0, do LiDAR P1 e do SODAR P1

Olá,

Estou comparando os dados de P0 e P1 com simulações atmosféricas e preciso confirmar dois pontos. Em 13/11/2026 recebi a informação de que os horários do P0 estavam em UTC, mas os próprios dados indicam horário local (UTC−3).

**O que os dados mostram**

1. **Pressão medida pelos LiDARs.** Comparei o barômetro com a pressão na superfície do modelo, que está em UTC. No P1 (52 dias), a correlação é de 0,93 se eu somar 3 h ao horário do arquivo e de 0,39 se eu não somar nada. No P0 há só cerca de um dia de pressão válida, com o mesmo resultado: 0,96 e 0,43.
2. **Maré da pressão no P1.** O máximo da manhã ocorre por volta das 9 h 24 min no horário solar se o arquivo estiver em UTC−3, e das 6 h 24 min se estiver em UTC. Em cinco estações meteorológicas da região, com horário UTC conhecido, ele ocorre entre 9 h 30 min e 10 h 30 min.
3. **SODAR P1 e LiDAR P0.** As variações rápidas do vento coincidem sem nenhum atraso, então os dois usam o mesmo relógio.
4. **SODAR P1 ao longo do registro.** A diferença de vento entre os níveis, típica da noite, some entre 7 h e 8 h 20 min do arquivo nos cinco trimestres. Em UTC−3 isso é logo depois do nascer do sol. Em UTC seria antes dele.

**O que preciso confirmar**

1. Em que fuso estão os horários de cada arquivo: `P0_LIDAR_matrix.mat`, `P1_LIDAR_matrix.mat` e `P1_SODAR.mat`?
2. O fuso foi o mesmo durante toda a campanha? Houve ajuste de relógio, troca de equipamento ou reprocessamento que o tenha mudado?
3. O horário de cada registro de 10 minutos marca o início, o meio ou o fim do intervalo?
4. A direção do vento do P0 está em relação ao norte verdadeiro ou ao magnético? O modelo e a reanálise ERA5 diferem do LiDAR em cerca de −25° e −18°. A declinação magnética na região é de aproximadamente 20° para oeste, o que é compatível com norte magnético, mas não prova.

Se existir o manual da instalação, o registro de configuração dos equipamentos ou os arquivos originais do fabricante (`.rtd`, `.sta` ou equivalente), eles resolveriam a questão.

Enquanto aguardo, estou usando UTC−3 nas análises e registrando que a confirmação está pendente.

Obrigado,

---

*Para uso interno, não faz parte da mensagem.* Se o operador confirmar UTC−3, nada muda nos resultados atuais: basta registrar a confirmação em `docs/data_sources.md`, seção 7. Se ele insistir em UTC, pedir a origem da informação, porque o barômetro do P1 é incompatível com ela. Se a direção for magnética, corrigir a leitura e refazer só as comparações de direção.
