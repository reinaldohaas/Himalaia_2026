# Mecanismos de gelo nos membros do `ens_da` e como testá-los com o EnKF

Verificação feita em 20/11/2026 no código do WRF v4.7.1, `phys/module_mp_nssl_2mom.F` da tag v4.7.1. Os números de linha abaixo se referem a esse arquivo.

Os membros usam `mp_physics = 18`, a microfísica NSSL de 2 momentos com CCN previsto (`nssl_ipconc = 5` em `module_physics_init.F`), com `nssl_cccn = 0.6e9`. Não há o grupo `&nssl_mp_params` no namelist, então valem os padrões do código.

## Mecanismos presentes

| Mecanismo | Existe no código? | Ligado nos membros? | Onde |
|---|---|---|---|
| Hallett-Mossop tipo II (Ziegler 1986): 1 estilhaço por 250 gotas > 12 µm, só entre −8 e −2 °C e só em graupel seco | sim | **sim** (`itype2 = 2`) | l.378, 21295–21340 |
| Hallett-Mossop tipo I (350 estilhaços por mg) | sim | não (`itype1 = 0`) | l.378 |
| Estilhaçamento de gotas ao congelar (Lawson 2015, Sullivan 2018) | sim | não (`nsplinter = 0`) | l.514 |
| Fragmentação de neve | sim | não (`isnwfrac = 0`) | l.516 |
| Hobbs-Rangno | sim | não, e não pode ser ligado pelo namelist | l.383 |
| Quebra por colisão gelo-gelo (Phillips 2017) | **não** | | |
| Nucleação primária de Meyers, abaixo de −5 °C, com teto de 1000 cristais por litro | sim | **sim** (`icenucopt = 1`) | l.380, 367 |
| Nucleação de contato de Cotton/Meyers, abaixo de −2 °C | sim | **sim** (`icfn = 2`) | l.382, 18545–18574 |
| Congelamento de gotas de nuvem (Bigg), que congela todas por volta de −35 a −40 °C | sim | **sim** (`ibfc = 1`) | l.384, 18444–18466 |
| Congelamento homogêneo "puro" a −38 °C | só num bloco que não roda com 2 momentos e `ibfc = 1` | não | l.12884, 24081 |
| Congelamento homogêneo de haze (Koop) | **não** | | |
| Congelamento de chuva (Bigg) e captura de gotas por cristais | sim | **sim** | l.18045–18122, 388 |
| Eletrificação | só no WRF-ELEC (`elec_physics > 0`) | não | `registry.elec` |
| Mecanismo de Tinsley (Jz e carga na nucleação) | **não** | | Nenhuma ocorrência de tinsley, electroscav ou Jz |

**Resumo.**
- Os membros têm Hallett-Mossop, nucleação de contato, congelamento de Bigg e congelamento homogêneo pela curva de Bigg.
- Os membros não têm o estilhaçamento de gotas ao congelar (existe no código, mas está desligado), a quebra gelo-gelo, o congelamento de haze nem nada do mecanismo de Tinsley.
- **Os 20 membros rodam a mesma física.** O espalhamento do ensemble vem só das condições iniciais e do SKEBS, então não amostra a incerteza da microfísica.

## Tinsley: as duas partes

O mecanismo tem duas partes, com efeitos opostos sobre o gelo. A versão anterior desta nota tratava só da segunda, como se fosse o efeito inteiro.

1. **Gotas carregadas: o reservatório.** A carga deixada por Jz nas gotas aumenta a repulsão entre elas. Elas coalescem menos e ficam mais tempo super-resfriadas.
   - O caminho dos CCN vai no mesmo sentido: a eletroanticaptura mantém CCN pequenos, o que dá gotas menores e menos chuva quente, e "more liquid water is carried above the freezing level" (Tinsley & Zhou, preprint ICAE 2014).
   - No NSSL, o análogo mais próximo é aumentar o CCN (`nssl_cccn`). Não há no código um interruptor de eficiência de colisão entre gotas com carga.
2. **INC e produção secundária: o gatilho.** Quando chegam INC, a carga aumenta a captura deles pelas gotas, para qualquer sinal de carga (ICAE 2014; Tinsley & Frederick, AMS 2018).
   - O congelamento começa por volta de −5 °C, em vez de −15 °C.
   - Pela hipótese do pesquisador, os campos elétricos não homogêneos que se formam, junto com a produção secundária de gelo, disparam a glaciação.
   - No NSSL, o análogo é mais nucleação (DeMott 2010 com aerossol alto) somada à produção secundária ligada (estilhaçamento de gotas e Hallett-Mossop tipos I e II).

Experimentos que cobrem as duas partes: A6b (só o reservatório), A7 (só o gatilho) e A8 (reservatório e gatilho juntos).

**O regime é o de nuvem pouco eletrificada, não o de tempestade.**
- O WWLLN não registra raios a menos de 145 km da fonte durante a noite, e nenhuma testemunha viu clarões.
- Nesse regime, a carga nas gotas vem do Jz, e não da separação de cargas da convecção. Tinsley diz que, em tempestades, a carga da convecção é ordens de grandeza maior que a do Jz, mas essa ressalva não se aplica aqui: aqui não houve tempestade elétrica.
- O que a hipótese propõe é um reservatório grande de água super-resfriada, mantido pelo mecanismo da parte 1. Quando o reservatório é "desligado", pelo gatilho da parte 2, a glaciação é rápida e solta um **pistão de gelo** que desce pela encosta: graupel e gelo caindo juntos, com descendente reforçada pelo peso e pelo resfriamento.

Ressalvas:
- Não existe parametrização pronta para WRF ou CM1.
- Não temos série de Jz para 25–26/08/2026.

## Desenho com o EnKF

1. **Custo zero.** Conferir o `namelist.output` de um membro para confirmar que `&nssl_mp_params` está com os padrões. O código lê esse grupo em tempo de execução (l.1452–1468), então dá para mudar a física por membro **sem recompilar**.
2. **Etapa A: sub-ensembles de física fixa.** Cada sub-ensemble tem 20 membros, com as mesmas perturbações e sementes do SKEBS do controle:
   - A1, `itype2 = 0`: sem Hallett-Mossop;
   - A2, `itype1 = 1`: Hallett-Mossop tipo I ligado;
   - A3, `nsplinter = 1001`: estilhaçamento de gotas ao congelar (Sullivan 2018);
   - A4, `icenucopt = 4`: DeMott 2010, com dois valores de `naer`;
   - A5, `icfn = 0`: sem nucleação de contato. É o oposto de Tinsley no caminho do contato;
   - A6, `nssl_cccn` baixo (0,25e9) e alto (1,5e9). O alto é o análogo da parte 1 de Tinsley;
   - A7, gatilho: DeMott com `naer = 2.0e6`, estilhaçamento de gotas e Hallett-Mossop tipos I e II. É a parte 2 de Tinsley;
   - A8: A6 alto e A7 juntos, ou seja, as duas partes de Tinsley.

   Ao todo, 11 sub-ensembles, contando o controle A0. Os scripts estão em `scripts/fisica_ens/`.
   - **Janela:** previsões livres, sem assimilação, de 22:00 a 03:00 UTC, a partir da análise guardada das 22:00. Todos os membros partem do mesmo estado, então a única diferença é a física.
   - **Avaliação:** o hx compara cada sub-ensemble com o Himawari a cada 20 min, em três frentes:
     - **bandas do filter** (8, 9 e 13);
     - **fase no topo à noite**, pelas bandas 11 (8,6 µm) e 15 (12,4 µm) nas superobservações com nuvem. As diferenças B11−B13 e B13−B15 separam gelo de água e indicam o tamanho das partículas (Strabala et al. 1994; Inoue 1987). As observações saem de `obs_fisica_himawari.py`, em arquivos separados que o filter não lê. Ressalva: o RTTOV usa o próprio tamanho de partícula, então o que vem do modelo é a divisão entre água e gelo;
     - **temperatura de glaciação dos topos** sobre a fonte, de 01:30 a 02:50, comparada com os ~−40 °C do T-re do amanhecer;
     - **pistão de gelo** sobre a encosta, a cada 20 min:
       - a massa de gelo nos 2 km acima do terreno;
       - a descendente mais forte nos 3 km de baixo;
       - o fluxo de gelo carregado pelas descendentes entre 1 e 2 km acima do terreno. É só a parte advectiva, porque o recorte não guarda a velocidade de queda das partículas.

       Para cada experimento sai a hora em que o reservatório mais se esvazia e a hora em que o gelo chega embaixo, além de quantos membros têm esse máximo entre 02:00 e 03:00, para comparar com o sinal precursor (~02:35) e o colapso (02:52:16).
3. **Diagnóstico.** Comparar as inovações a priori nas bandas 8, 9 e 13 de cada sub-ensemble: viés por classe de temperatura de brilho, razão do RMS para a raiz de (espalhamento² + R), histograma de posto e log-verossimilhança com bootstrap nos ciclos. Comparar também a água super-resfriada e o graupel sobre a fonte, de 22 a 03 UTC.
4. **Etapa B, só se a etapa A mostrar sensibilidade.** Estimar um parâmetro, como o multiplicador da nucleação de contato, pelo próprio filtro, como estado aumentado com inflação própria. Exige recompilar. Custo de cerca de 3 ensembles.
5. **Etapa C, especulativa.** Aplicar um fator k(Jz) na nucleação de contato só nas bordas das nuvens (`ccia`, l.18550), com F = 1, 3, 10 e 100. Exige código novo e uma série de Jz. Custo de 2 a 3 ensembles.

Total: cerca de 13 a 14 ensembles, ou 260 a 280 rodadas de membro na janela.

Limite: o infravermelho noturno vê o topo, não o líquido embaixo, então a capacidade de distinguir as hipóteses será fraca, o que também é resultado. O LMI e o AGRI do FY-4, se chegarem, ajudam a separá-las.

## Fontes

- https://raw.githubusercontent.com/wrf-model/WRF/v4.7.1/phys/module_mp_nssl_2mom.F, e também o Registry, o `registry.elec`, o `registry.stoch`, o `module_physics_init.F` e o README.NSSLmp da mesma tag.
- Tinsley & Zhou, preprint ICAE 2014: https://www.nssl.noaa.gov/users/mansell/icae2014/preprints/Tinsley_282.pdf
- Tinsley & Frederick, resumo estendido AMS 2018: https://studio.m-anage.com/ams/15CLOUD15ATRAD/webprogram/Manuscript/Paper347026/AMS%20Ext%20Abstr%202018.pdf
- Tinsley, EGU2010-6045: https://meetingorganizer.copernicus.org/EGU2010/EGU2010-6045.pdf
- Vučković et al., EGU26-8175: https://meetingorganizer.copernicus.org/EGU26/EGU26-8175.html
- Tong & Xue 2008, MWR: https://twister.caps.ou.edu/papers/Tong_XueMWR2008b.pdf
