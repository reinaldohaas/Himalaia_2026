# Linha do tempo do evento de 25–26/08/2026 (Lhende Khola / Kyirong–Rasuwa), com fonte e fuso de cada horário

**Data:** 21 de outubro de 2026
**Fusos:** NPT = UTC+5:45 (Nepal). BJT = UTC+8 (hora de Pequim, oficial em toda a China, inclusive no Tibete). BJT − NPT = 2h15. Todos os horários da tabela estão em **UTC**. A coluna "como escrito" mantém o horário e o fuso da fonte.
**Confiança:**
* **A:** registro instrumental ou fonte oficial primária.
* **M:** fonte secundária confiável.
* **B:** fonte única, vaga ou contraditada.

**Como foi feito:**
* duas buscas na web (notícias e boletins oficiais em inglês, chinês e nepali; catálogos sísmicos consultados direto nas APIs);
* as análises do Himawari deste repositório.

Os textos `levantamento_relatos_som_descargas_eletricas.md` e `relatorio_avalanche_inundacao_nepal_tibete.md` **não foram usados como fonte**: os horários deles não têm origem verificável.

---

## 0. Resumo por lugar (revisão de 01/12/2026)

**Por que esta seção:** a tabela da § 1 mistura, em ordem de tempo, coisas que aconteceram em lugares diferentes. Houve **três movimentos de massa em três lugares** (A, B e C abaixo). O ponto que os modelos chamam de "sítio" é um quarto ponto, que nenhum deles ocupa.

Figura: `data/processed/linha_do_tempo/linha_do_tempo_por_lugar.png` (`scripts/himawari/linha_do_tempo_por_lugar.py`): à esquerda o mapa, à direita uma faixa de tempo por lugar.

**Os lugares** (distâncias a partir de A, calculadas no script):

| | Lugar | Lat / lon | Distância e rumo a partir de A |
| :--- | :--- | :--- | :--- |
| **A** | **Ruptura principal**: flanco norte do Tsangbu Ri, cicatriz em rocha de ~4.000 a ~5.140 m (Petley; linha de campo de Adhikari et al.) | 28,292 / 85,527 | — |
| **A0** | **Acúmulo** (hipótese do pesquisador, 06/12): platô da geleira suspensa que alimenta a borda da ruptura, ~5.300 m, quase plano (5°). É onde o granizo e a água teriam se acumulado; não é o lugar da ruptura | 28,2861 / 85,5419 | 1,6 km a ESE |
| **B** | **Precursor ML 2,5**: do outro lado da crista, no vale ao sul, a ~9 km de profundidade (mal resolvida) | ~28,21 / 85,58 (lido na Fig. 2) | 10,5 km a SSE |
| **C** | **2º deslizamento**: na ponta do depósito de A, onde ele encontra o Lhende Khola (posto por imagem pelo USGS) | 28,328 / 85,480 | 6,1 km a NO |
| sítio | Ponto do USGS posto à mão, dentro do anfiteatro do Langtang Lirung. É o centro das caixas dos modelos (WRF, CM1, assimilação) | 28,271 / 85,515 | 2,6 km a SSO |
| rio | Timure / porto de Kyirong | 28,253 / 85,366 | 16,4 km a OSO |

**O que aconteceu em cada lugar:**

1. **Na região (30–75 km a O, SO e S; e o planalto a leste):**
   * Das 17:30 às 21:40 UTC, células nas encostas do sul, com núcleos abaixo de 213 K. Uma delas, quase parada, ficou a 50–75 km a O.
   * A partir de 21:30, o sistema do planalto chega pelo leste. Às 23:20 a fonte já está sob a bigorna dele.
   * **Raios (WWLLN, recebidos em 18/11):** 17 na noite, até o colapso, todos a mais de 145 km da fonte. O mais próximo caiu às 20:49 UTC, a NE. **Nenhum caiu nas células a 30–70 km.** A rede detecta só 10–30 % dos raios, os mais fortes; a ausência é indício, não prova.
   * **Chuva (DHM, Thamachit, 25 km a OSO, 1.770 m):** cerca de 7 mm de 16 a 23 UTC, com máximo de 3,2 mm às 21 UTC. Seco a partir de 00 UTC; umidade perto de 100 % até 02 UTC. Dhunche: 29,8 mm nas 24 h até 03 UTC.
   * O DHM confirmou que o radar e a rede de raios dele **não estavam operando**.
2. **Sobre a fonte (A e o sítio, que estão a 2,6 km um do outro):**
   * Das 18:00 às 00:30, topo de 215–235 K, nunca abaixo de 213 K. Das 00:30 às 01:30 o topo desce ao terreno.
   * **No ensemble assimilado** (`ens_da`, 27 ciclos), a água super-resfriada sobre o sítio tem picos de 4–5 × 10⁷ kg às 17:40–18:00, 21:00, 22:00–22:20 e 23:40. O graupel cai a quase zero às 00:40.
   * De 01:30 até o colapso há nevoeiro e névoa no maciço, segundo as testemunhas do lado tibetano. No Nepal não chovia.
   * **O colapso da bigorna sobre a fonte, com os dois satélites juntos (05/12/2026).**
     * Fontes: `scripts/fengyun/colapso_fy_him.py`, com saídas em `data/processed/colapso_fy_him/` (`.json`, `.txt`, série `.png` e `_mapas.png`).
     * **Por que juntar os dois.** A hipótese do pesquisador é que a nucleação secundária congela a água super-resfriada, libera calor latente e produz aquecimento e turbulência. Seria um colapso rápido, de menos de 5 min, talvez menor que um pixel.
       * O Himawari-9 varre a fonte às :02:33, :12:33 etc. (2 km, zênite de 58°). O FY-2H varre às :06:3x e :36:4x, pela tabela de tempo do próprio arquivo (5 km, zênite de 33°).
       * Juntos dão **39 olhares de 21:32 a 02:07**, um a cada 4–10 min. Um evento de menos de 5 min pode cair entre dois olhares e só aparecer pelos efeitos.
     * **Método.**
       * A posição verdadeira de cada célula (grade de 0,01°) vem da altura de Tb do perfil ERA5 EDA, iterada. A sensibilidade com o topo 1,5 km mais alto, como na bigorna fina medida pela estereoscopia, está no JSON.
       * A navegação do FY-2H vem da estereoscopia, imagem a imagem.
       * "Fonte" é o raio de 5 km em torno de 28,28 N 85,52 E, que cobre A, a bacia do drone, o anfiteatro e o cume do Langtang Lirung (~1 pixel do FY-2H). "Entorno" é o anel de 15–40 km.
     * **Sequência sobre a fonte:**

       | Hora (UTC) | O que acontece |
       | :--- | :--- |
       | 21:40–22:20 | O núcleo mais forte da noite, em cima da fonte: Tb de 220–223 K, topo a ~13 km, fonte 14–16 K mais fria que o entorno. |
       | **22:22–22:42** | **Primeiro episódio de afinamento.** O topo esquenta 13 K em 40 min (220 → 234 K). A textura (desvio padrão em 10 km) sobe para 4,6–4,8 K no Himawari e 5,5 K no FY-2H às 22:36, o maior do FY-2H na noite. O FY-2H vê a fonte 3,7 K mais fina que o entorno, além da diferença geral entre os satélites. |
       | 23:12–23:52 | Novo pulso frio sobre a fonte: média de 228 K e mínimo de 224 K às 23:42. A textura sobe de 2 para 5 K. |
       | **00:32–00:52** | **Fase mais rápida do colapso.** A fonte esquenta 19 K em 20 min (243 → 262 K), sendo 11 K entre 00:42:33 e 00:52:33. A textura chega ao máximo da noite, 7,0 K às 00:42. A fonte passa de 6 K mais fria que o entorno para 8 K mais quente. Nos mapas, a abertura avança de NO sobre a fonte. O FY-2H às 00:36:40 concorda com o Himawari interpolado. |
       | 01:10 em diante | Fonte perto da temperatura do terreno, com o topo descendo ao chão (2b). |

     * **Os dois satélites discordam durante toda a bigorna.** O FY-2H mede a fonte 8–16 K mais quente que o Himawari interpolado no mesmo instante, e o entorno 7–11 K mais quente.
       * Isso é assinatura de **nuvem semitransparente desde pelo menos 21:30**: o Himawari vê de lado, por um caminho 1,6 vez mais longo dentro da nuvem.
       * Sobre a fonte a diferença é 3–6 K maior que no entorno de 22:36 a 00:06, com o máximo às 23:36. **A bigorna estava mais fina sobre o maciço que em volta.**
       * A diferença 3,9 − 10,8 µm noturna cresce de 6 para 22 K no Himawari entre 23:00 e 00:32, e chega a 25 K no FY-2H às 00:06. É o afinamento da nuvem. Cristais de gelo pequenos, como os de uma nucleação secundária, empurram no mesmo sentido, e os dois efeitos não se separam.
     * **Nenhum topo fura a camada seca.** O vapor menos a janela (6,7 ou 6,9 µm − 10,8 µm) fica sempre em −3 K ou menos nos dois satélites. Não há sinal de subida forte, como daria um pulso grande de calor latente. O que se vê é o topo descendo e afinando, isto é, colapso.
     * **Leitura:** os sinais compatíveis com aquecimento e turbulência da hipótese são a textura máxima com o aquecimento mais rápido (00:32–00:52) e o episódio parecido às 22:22–22:42. O satélite vê só o topo: calor liberado dentro da nuvem não aparece diretamente.
     * **Limites:**
       * O pixel do FY-2H tem 5 km.
       * Depois de 01:00, a diferença entre os satélites é dominada pela iluminação do relevo: o FY-2H vê as encostas voltadas para O, e o Himawari as voltadas para L.
       * O intervalo mínimo é de 4 min, e o máximo de 10 min.
     * **Terceiro satélite e passagens polares (05/12/2026, à tarde).**
       * **GK-2A (KMA, 128,2 °E, zênite de ~57°, 2 km).**
         * O disco completo de 10 em 10 min está aberto na AWS (`noaa-gk2a-pds`). Só o recorte do Nepal é lido (`scripts/gk2a/gk2a_recorte.py`), com as 10 bandas infravermelhas de 21:00 a 03:00. O GK-2A não tem o disco das 23:50.
         * O GK-2A entrou como terceira série no `colapso_fy_him.py`. A taxa de variação agora é calculada dentro de cada satélite.
         * Ele varre a fonte ~13 s depois do Himawari (hora interpolada na linha, ±10 s). Por isso não acrescenta horários novos; dá uma segunda visada quase simultânea.
         * Sobre o planalto, o GK-2A mede cerca de 3 K a mais que o Himawari, e 5–9 K a mais na bigorna. É a mesma assinatura de nuvem semitransparente vista pelo FY-2H.
       * **Os três satélites concordam na sequência.**
         * O núcleo frio fica sobre a fonte às 22:10–22:20, com a fonte 16–18 K mais fria que o entorno no GK-2A.
         * O primeiro episódio (22:22–22:52) dá +14 K no GK-2A, contra +12 K no Himawari.
         * Há um novo pulso frio às 23:40.
         * Às 00:12–01:12 a fonte esquenta 31 K no GK-2A e 40 K no Himawari. A taxa máxima é de ~0,7 K/min no GK-2A (00:22–00:32 e 00:42–00:52) e de 1,1 K/min no Himawari (00:42–00:52).
         * **A fonte passa a ser mais quente que o entorno em ~00:45 nos três satélites**, e fica assim até pelo menos 02:00: +6 a +8 K no GK-2A, +4 a +12 K no Himawari (máximo às 01:22) e +1,5 a +4 K no FY-2H.
         * Com três visadas diferentes, isso deixa de ser efeito de ângulo: **a bigorna abriu primeiro sobre o maciço.**
       * **Onde os satélites discordam só sobre a fonte.** A diferença GK-2A − Himawari na fonte cai abaixo da do entorno em dois momentos:
         * às 22:22–22:42: +1,9 a +3,3 K na fonte, contra +5,0 a +5,9 K no entorno;
         * às 00:52–01:32: −0,9 a +0,8 K na fonte, contra +3,5 a +5,6 K no entorno.
         * O FY-2H faz o mesmo às 01:06: −4,0 K na fonte, contra +5,9 K no entorno.
         * São os dois episódios de aquecimento. Nesses momentos, o que se vê sobre a fonte depende do ângulo de visada: há estrutura menor que o pixel, ou de paredes verticais (bordas de abertura, nuvem nas encostas). **É o único indício de estrutura abaixo do pixel na noite.** Com 2 km e 10 min, ele não diz se o evento durou menos de 5 min.
       * **O que os dados não mostram.**
         * Nenhuma amostra tem salto maior que ~1 K/min.
         * Nenhum topo sobe: vapor − janela fica sempre ≤ −3 K nos três satélites e cai a −35 K depois de 01:00, com ar seco em cima.
         * A Tb mais quente aqui significa nuvem mais fina ou mais baixa, não ar mais quente. Um pulso de calor latente que levantasse o topo deixaria uma Tb mais fria por alguns minutos. Isso não aparece, mas caberia entre duas amostras de 10 min.
       * **Passagens polares sobre a fonte** (catálogo CMR da NASA, imagens abertas do NASA GIBS com a cor convertida em Tb). Fontes: `scripts/polares/gibs_tb_noite.py`, com saídas em `data/processed/polares_gibs/`. As posições são aparentes, sem paralaxe.
         * VIIRS I5 (375 m), três passagens antes da janela:
           * NOAA-21 às 20:12: fonte de 232 K;
           * Suomi NPP às 20:48: 232 K;
           * NOAA-20 às 21:06: 230 K, com mínimo de 219 K e textura de 10 K em 10 km. A borda norte da bigorna, nítida, passa em cima do maciço.
         * **Aqua MODIS (1 km), granulo de 22:30–22:35; a fonte é varrida às 22:34:17, no meio do 1º episódio.** É a única imagem de 1 km dentro da janela do colapso.
           * Pela imagem do GIBS (posição aparente): núcleo frio de ~20 km sobre a fonte, média de 225 K, mínimo de 222 K, contra 245 K no entorno.
           * **Arquivos completos (06/12/2026):** `MYD021KM`, `MYD03`, `MYD06_L2` e `MYD35_L2` de 2026-237 22:30, baixados do LAADS com o token do Earthdata (146 MB, em `data/raw/modis_2230/`). Análise em `scripts/polares/modis_2230_colapso.py`, saídas em `data/processed/modis_2230/`.
           * **Geometria:** zênite de 39,4° na fonte, satélite a oeste (azimute 282°). Com o topo a ~12,5 km, a paralaxe desloca a imagem 5,9 km para leste. Corrigi célula a célula, com a altura tirada da Tb de 11 µm no perfil do ERA5 (mesma rotina das outras séries). Sem a correção, a fonte dá 225,0 K, como no GIBS.
           * **Na posição verdadeira:**
             * a fonte tem 230,1 K de média (mínimo de 222,8 K), contra 246,1 K no anel de 15–40 km: 16 K mais fria;
             * a textura é de 6,9 K em 10 km;
             * degradado a 2 km e a 4 km, o MODIS dá 229,4 e 229,6 K: a resolução não muda o quadro;
             * o mínimo num raio de 25 km, 220,9 K, fica 7 km a noroeste da fonte (28,32 N 85,46 E).
           * **Fase e topo (MYD06 e MYD35, 1 km):**
             * a fonte está 100% nublada e 100% em fase de gelo; no anel, 62% gelo e 34% indeterminada;
             * na fonte, o topo fica em 12,9 km, 223 K e 190 hPa, com emissividade de 0,92; no anel, em 12,6 km, com emissividade de 0,72;
             * o teste de nuvem na estratosfera (banda 35 − banda 33 > 0,5 K) não dispara em nenhum pixel.
           * **Diferenças entre bandas na fonte (entre parênteses, o anel):**
             * 8,5 − 11 µm = +1,9 K (+1,0 K): gelo;
             * 11 − 12 µm = +0,2 K (+0,7 K): nuvem espessa, quase opaca;
             * 6,7 − 11 µm = −4,9 K (−15 K): o topo mais alto da caixa fica sobre a fonte, numa faixa de vapor menos janela perto de zero que corta o maciço de oés-sudoeste para lés-nordeste;
             * 13,3 − 11 µm = −3,0 K (−6,6 K).
           * **Os geoestacionários, interpolados para 22:34:17** (fonte / anel):
             * MODIS: 230,1 / 246,1 K;
             * GK-2A: 230,3 / 243,2 K;
             * GHI, com a navegação nova (abaixo): 231,7 / 247,2 K;
             * Himawari: 227,8 / 237,7 K;
             * FY-2H: 239,9 / 246,2 K.
             * O MODIS concorda com o GK-2A e com o GHI em 1–2 K. O Himawari, que olha a ~55°, fica 3 K mais frio na fonte e 8 K mais frio no anel.
           * **Leitura:** no meio do 1º episódio, a 1 km, o topo sobre a fonte é gelo espesso, o mais alto da caixa, e 16 K mais frio que o entorno. Não há abertura nem buraco. O aquecimento do 1º episódio começa numa coluna coberta por gelo espesso a ~13 km.
           * `scripts/polares/modis_2230_baixar.py` baixa outros horários (`python modis_2230_baixar.py HHMM`), e `earthdata_chave.py` lê o token de `EARTHDATA_TOKEN` a cada execução, sem exibi-lo. O mesmo token já abre o NSIDC (ICESat-2).
         * O GPM (DPR e GMI) não passou sobre a fonte de 21:00 a 03:00. O MHS do MetOp-B tem uma órbita de 01:40–03:21 que passa pela região.
       * **O que mais existe e depende de login do pesquisador:**
         * no NSMC: FY-4C LMI e AGRI, FY-2H de :15/:45 e FY-3E (Carta 06). O GHI do FY-4B (L1 e GEO, 2 km, 105 °E, imagens a cada 1–4 min de 21:01 a 02:57) foi pedido e baixado em 05/12 (pedido C202612052135115357, 480 arquivos, 4,6 GB, em `data/raw/fy4b_ghi/`) e já entrou como quarta série (abaixo);
         * no Earthdata: VIIRS completo e outros horários do MODIS. O MODIS das 22:30 foi baixado em 06/12 (acima).
         * A varredura rápida de 2,5 min do Himawari estava sobre o Mar da China Oriental (23–33 N, 120–132 E). O setor rápido do GK-2A fica sobre a Coreia.
     * **Quarto satélite: FY-4B GHI, uma imagem a cada 1–4 min (05/12/2026, à noite).**
       * Dados: pedido NSMC C202612052135115357, com 240 imagens L1 e 240 arquivos de geolocalização (4,6 GB), de 21:01 a 02:57, em `data/raw/fy4b_ghi/`.
       * Geometria: FY-4B a 105 °E, zênite de 39,4° na fonte, visada de sudeste. Região REGX de 2 km.
       * Canal: no infravermelho, só o de 11,4 µm. Não há 3,9 µm, 12 µm nem vapor.
       * Entra como quarta série no `scripts/fengyun/colapso_fy_him.py`: 180 imagens de 21:31 a 01:57, 126 delas com 1 min de intervalo, 36 com 2 min e 17 com 4 min.
       * **Hora:** a hora de cada linha vem no próprio arquivo. A fonte é varrida às hh:m1:29, hh:m2:29 etc. Às hh:m2:29, o GHI coincide com o Himawari, que varre às hh:m2:33.
       * **Navegação:**
         * a grade nominal confere com a geolocalização do arquivo;
         * **o desvio usado agora é (−2,25 linhas; −3,75 colunas)**, ~4,5 km a oeste e a norte, medido em 06/12 contra o MODIS de 22:34:
           * sobre chão limpo (MODIS > 262 K e > 270 K, 12–18 mil células), o encaixe fica em (−2,0; −3,5) e (−2,5; −4,0), com desvio padrão de 3,0–3,5 K, contra 4,7–5,4 K na navegação nominal;
           * no campo de nuvem da caixa do colapso, o encaixe fica em (−2; −2), com correlação de 0,96;
           * pelo mesmo método, o Himawari encaixa no MODIS sem deslocamento;
           * a incerteza é de ~±2 km;
         * o arquivo traz a anotação "CMA/NSMC post-launch test".
       * **Correção (06/12/2026): o "aquecimento próprio da fonte" de 21:57–22:16 era erro de navegação.**
         * Na versão de 05/12, eu usava o desvio de (−0,25; +6 colunas), medido contra o Himawari sobre "chão limpo". Esse chão tinha muito cirro fino visto a 55° de zênite, e a busca não testava colunas negativas.
         * Contra o MODIS, esse desvio dá desvio padrão de 8–9 K no chão e correlação de 0,59 na nuvem. Ele punha na fonte a borda quente ~12 km a leste.
         * Com a navegação nova, desaparecem a subida de 238 para 251 K, a taxa de 1,2–1,4 K/min, a fonte mais quente que o entorno às 22:11, a textura de 8,6 K e a diferença GHI − Himawari de +28–31 K.
         * A leitura de "abertura do lado sudeste" fica retirada.
       * **Calibração relativa:** contra o MODIS de 22:34, sobre a caixa, o GHI fica 1,2–1,4 K acima e o Himawari 8,7 K abaixo. A diferença GHI − Himawari de ~10 K em Tb fria vem, portanto, quase toda do Himawari, que atravessa mais nuvem semitransparente a 55° de zênite.
       * **O que o GHI mostra com a navegação nova:**
         * **Antes do 1º episódio:** a fonte esfria e fica estável. De 21:51 a 22:27, ela vai de 235 para 230,7 K e fica 4 a 15 K abaixo do entorno. A maior taxa é de 0,17 K/min.
         * **O 1º episódio:** a fonte tem o mínimo às 22:27:29 (230,7 K) e começa a esquentar às 22:33. Sobe de forma contínua até 240,2 K às 22:54, com 0,25–0,54 K/min, e a diferença para o entorno passa de −15,8 para −10,7 K. O Himawari mostra o mesmo, de 222 para 234 K entre 22:22 e 22:52.
         * **Entre os episódios** (22:57–00:02): no GHI, a fonte e o anel esquentam juntos, e a diferença fica entre −10 e −7 K. O GHI não mostra o pulso frio de 23:05–23:55 do Himawari e do GK-2A, em que a diferença vai de −6 para −14 K. O FY-2H, quase a pino, mostra um aprofundamento menor, de −3 para −9 K. O pulso aparece mais forte quanto mais oblíqua a visada, como espera de uma bigorna semitransparente mais espessa sobre a fonte.
         * **O 2º episódio:** aquecimento contínuo de 00:02 (250,6 K) a 01:02 (271,7 K). A maior taxa é de 0,86–0,87 K/min (00:34–00:37). A fonte passa a ser mais quente que o entorno às **~00:35**, entre as imagens de 00:34:29 (−0,1 K) e 00:36:29 (+1,5 K). No Himawari e no GK-2A, isso acontece às ~00:44–00:45. Depois, a fonte fica ~5 K acima do entorno.
         * **Mesmo com 1 min entre as imagens, não há salto em nenhum dos dois episódios.** Se houve um evento de menos de 5 min, ele é menor que os 2 km do pixel ou não muda a Tb do topo.
       * Fontes:
         * `scripts/polares/modis_ghi_deslocamento.py` → `data/processed/modis_2230/modis_ghi_deslocamento.json`;
         * a série inteira refeita em `data/processed/colapso_fy_him/`.
     * **O colapso no ensemble assimilado do vlab (ens_da, d02 de 3 km, 20 membros; 05/12/2026, à noite).**
       * Fonte: `wrf_lhende/colapso_bigorna_ens_da.py` no vlab, que só lê arquivos. Tabelas em `saida/toro_cm1_lhende/relatorios/colapso_bigorna_ens_da_20261205.txt/.csv` no Drive.
       * Regiões: a fonte é o círculo de 5 km de raio em 28,28 N 85,52 E (~79 km²); o anel vai de 15 a 40 km (~4.300 km²). As comparações abaixo são **por km²**.
       * Horários disponíveis:
         * média do ensemble a cada 20 min de 21:00 a 00:40 (antes e depois do filtro);
         * análise de cada membro a cada 40 min;
         * previsão livre de cada membro a cada 10 min de 00:40 a 02:00.
       * **O maciço concentra água super-resfriada.** Antes do colapso, a fonte tem 20 a 25 vezes mais água super-resfriada por km² que o anel, e cerca de 3 vezes mais gelo.
       * **1º episódio: pulso sobre a fonte às 22:20.** Da média do ensemble das 22:00 para a das 22:20:
         * graupel: 2,2 → 7,7 × 10⁶ kg (3,5 vezes; no anel, 1,6 vez);
         * água super-resfriada entre −20 e −38 °C: 0,34 → 2,4 × 10⁶ kg (7 vezes);
         * número de cristais: 2 vezes mais entre 0 e −10 °C e 4 vezes mais entre −10 e −20 °C.
         * Às 22:40 tudo cai de novo.
         * Água super-resfriada, graupel e cristais crescendo em temperatura relativamente quente, juntos, são o ambiente da nucleação secundária. A microfísica NSSL inclui o Hallett–Mossop.
       * **23:40: novo pulso de graupel sobre a fonte (6,3 × 10⁶ kg).** Coincide com o pulso frio visto pelos satélites às 23:40.
       * **2º episódio: a fonte se esvazia antes do anel.**

         | | 22:20 | 00:40 | 01:20 (previsão livre) |
         | :--- | ---: | ---: | ---: |
         | água super-resfriada por km², fonte ÷ anel | 25× | 8× | **1,3×** |
         | gelo por km², fonte ÷ anel | 3,2× | 1,4× | **0,4×** |

         * Na previsão livre de 00:40 a 01:20, a fonte perde 85% da água super-resfriada e 78% do gelo. No anel, a água fica quase constante e o gelo cai 30%.
         * Às 01:20 a fonte tem menos gelo que o entorno. É o equivalente, no modelo, de os três satélites verem a fonte mais quente que o entorno a partir de ~00:45.
       * **Ressalvas:**
         * As análises assimilaram o Himawari. Mas a estimativa do modelo antes de assimilar é quase igual à análise em todos os horários: os pulsos vêm da dinâmica do modelo, não do ajuste.
         * A previsão de 00:40 a 02:00 é livre, mas parte de um estado que já tinha visto o início do 2º episódio.
         * O espalhamento entre os membros é grande: a água super-resfriada às 22:40 vai de 1,7 a 37 × 10⁶ kg.
         * A corrente vertical na fonte é fraca: W máximo de 0,5 a 1,6 m/s.
         * O 1º episódio só tem amostras a cada 20 min.
         * Os arquivos do ens_da não têm H_DIABATIC (calor latente da microfísica) nem TKE. A previsão não tem QNICE.
       * **Rodada nova pedida em 05/12** (`ordem_20261205_2020_colapso_hdiabatic_tke.txt`, entregue às 23:21 UTC):
         * os 20 membros, a partir das análises de 22:00 (até 23:00) e de 00:00 (até 01:30);
         * saída a cada 5 min, com H_DIABATIC, a TKE da física em uso e QNICE;
         * resultado em `relatorios/colapso_bigorna_prev_colapso_20261205.txt/.csv`. A física em uso (YSU) não produz TKE.
       * **Calor latente da microfísica na coluna (média dos 20 membros):** nas janelas do colapso, a fonte recebe mais que o anel: +1.776 W/m² no 1º episódio e +318 W/m² no 2º. O máximo na fonte é de ~2.900 W/m² às 22:15, a maior parte entre 0 e −20 °C. Inclui condensação, e não só congelamento.
       * **Quanto gelo havia na nuvem, e quanto chegou ao chão (07/12/2026).** `scripts/wrf/gelo_ens_da.py` → `data/processed/gelo_ens_da/` (json, txt e figura); campos 2D do vlab em `saida/wrf_lhende/ens_da/gelo2d/`.
         * **Escolha do membro:** topo da nuvem (OLR convertido em Tb) contra a média de Himawari-9 e GK-2A, na fonte e na diferença fonte − anel. O **membro 19** é o melhor nas três previsões. No 1º episódio, os membros mais próximos dos satélites têm mais gelo (r = −0,65 entre o erro e o gelo máximo).

           | Gelo na nuvem, raio de 5 km (gelo + neve + graupel) | membro 19 | média dos 20 |
           | :--- | ---: | ---: |
           | máximo do 1º episódio | **73 mil t** (22:25; 0,9 kg/m²) | 47 mil t (22:35) |
           | 00:00 | 18 mil t | 34 mil t |
           | 01:30 | 3 mil t | 5 mil t |

         * Nos cinco membros mais próximos dos satélites, o máximo do 1º episódio vai de 65 a 110 mil t. Quase tudo é neve; o granizo, ligado no NSSL, é praticamente zero.
         * **No chão, de 22:00 a 23:00, média da fonte:** membro 19, 0,6 mm, dos quais ~0,1 mm congelado; média dos 20, 0,7 e 0,1 mm. O maior valor congelado numa célula e num membro é 1,3 mm. De 00:00 a 03:00 quase nada cai congelado.
         * **Para onde foi:** a isoterma de 0 °C está a ~5.700 m, acima de A0. A maior parte do que cai chega como chuva.
         * **Limites:** A0 e A caem na mesma célula de 3 km, com relevo de 4.855 m (A0 real: ~5.300 m). A fração congelada é estimada pelo nível mais baixo, pois não há SNOWNC nem GRAUPELNC. Não há precipitação gravada antes de 22:00 nem entre 23:00 e 00:00. O modelo não resolve uma célula de ~1 km.
       * **Para onde foi a água super-resfriada, sem a anti-varredura (07/12/2026).** `scripts/wrf/agua_sr_ens_da.py` → `data/processed/gelo_ens_da/agua_sr_ens_da.json`. O `ens_da` e as previsões do colapso rodaram com o NSSL normal, **sem o módulo toro (Estado A, Tinsley)**.
         * Membro 19, raio de 5 km: a água super-resfriada cai de 65 mil t (22:00) para 6 mil t (22:50), enquanto o gelo sobe de 15 para 73 mil t (22:25), quase todo neve. Média dos 20: 37 → 11 mil t.
         * Balanço de 22:00 a 23:00: ~210–240 mil t de condensado novo (calor latente ÷ L); ~50 mil t caem no disco, quase tudo chuva; **~220–250 mil t saem pelos lados** (média dos 20: ~180–210). É um resíduo, e o espalhamento entre os membros é grande (4 a 500 mil t). O gelo na coluna cresce a SW e W, de 5 a 20 km, e some a N e NE.
         * Limite: a queda começa logo depois da partida das 22:00, e a previsão parte a frio da análise. Parte do horário pode ser ajuste do modelo.
       * **Chuva do modelo contra a medida (07/12/2026).** `scripts/wrf/imerg_noite.py` e `chuva_modelo_x_obs.py` → `data/processed/chuva_noite/`. IMERG V07 Late, 0,1°, 30 min.
         * **24 h até 03 UTC de 26/08, pluviômetro / IMERG na mesma célula:** Kyanjin ~1 / 4,0 mm; Dhunche 29,8 / 8,7 mm. Thamachit, 16–23 UTC: ~7 / 3,9 mm. O IMERG erra de 2 a 4 vezes, para os dois lados. Não há pluviômetro na fonte.
         * **Célula da fonte no IMERG:** 4,0 mm em 24 h, dos quais 1,6 mm das 22:00 às 22:30. Nada das 23:00 às 03:00, inclusive no colapso da bigorna (00:12–01:12).
         * **Célula da fonte, IMERG / média dos 20 membros / membro 19:** 22:00–23:00, 1,7 / 0,4 / 0,4 mm; 00:00–01:30, 0 / 0,24 / 0,04 mm; 01:00–03:00, 0 / 0,03 / 0,03 mm. Os avanços de 17:00 a 22:00 não gravaram chuva.
         * 10 mil t na bacia de 1,2 km² (8,4 mm) são 0,09 mm na célula do IMERG: um toró desse tamanho não apareceria nele.
     * **Superfície antes e depois no PlanetScope (3 m; 05/12/2026).**
       * Fontes: `scripts/planet/planet_previas.py` (prévias, sem gasto de cota), `planet_pedido.py` (pedido de 6 cenas recortadas, refletância de superfície e máscara UDM2) e `planet_antes_depois.py`. Saídas em `data/processed/planet/`.
       * O Planet passa por volta das 05:00 UTC, então não vê a noite do colapso. Ele mostra o que mudou na superfície.
       * **Antes (12/08 e 25/08):** a parte alta está limpa. A e o anfiteatro são gelo coberto de detrito, com refletância de 0,07 a 0,13 no azul. O cume tem neve limpa, de 0,80 a 0,93. O vale de A até C está verde, com canal estreito.
       * **Logo depois (26/08 05:44, 2h52 depois da ruptura, e 28/08 04:57):**
         * o recorte das duas cenas não chega ao anfiteatro nem ao cume;
         * A, em 26/08, está 65% sob nuvem ou neblina;
         * só a metade norte do vale aparece.
       * **Depois (29 e 30/09):**
         * o depósito de A até C aparece como uma faixa cinza larga no lugar da vegetação;
         * em volta de A há uma área marrom nova;
         * a neve nova cobre o anfiteatro e o cume, com refletância de 0,33 a 0,38 no azul no anfiteatro, contra 0,07 antes.
       * A comparação limpa da parte alta, de 25/08 contra 26–28/08, não existe no PlanetScope.
       * O SkySat, de ~0,7 m, tem cenas só a partir de 29/08, e nenhuma com permissão de download nesta conta.
       * A UDM2 classifica o gelo com detrito de A como "neve". A cicatriz tem de ser medida por cor e textura, não pela classe de neve.
   * **Altura geométrica dos topos, por estereoscopia FY-2H × Himawari-9 (04/12/2026).**
     * Fontes: `scripts/fengyun/estereo_fy2h_himawari.py` e `estereo_figura.py`, com saídas em `data/processed/estereo_fy2h_himawari/`. Não usa a temperatura de brilho para a altura.
     * **Método.** As duas visadas diferem ~2,45 km no chão por km de altura, quase todo leste–oeste. Para cada altura de 0 a 18 km, as duas imagens de 10,8 µm são projetadas naquela altura. Fica a altura em que elas coincidem, pela correlação local. O Himawari entra pelos dois quadros que cercam a varredura do FY-2H, com interpolação no tempo para cancelar a advecção.
     * **Navegação do FY-2H.** Medida imagem a imagem sobre o planalto limpo, projetado no DEM: +1,5 a +2,0 linhas e +1,0 a +2,5 colunas, quase sempre +1,6 a +2,2.
       * De dia, conferida no visível pelos contornos dos lagos do planalto (FY-2H 1 km × Himawari B03 0,5 km). O Paiku Tso, a 60 km de A, dá +1,5 a +1,75 coluna.
       * Incerteza de ~±0,4 coluna, o que dá ~±1 km na altura.
       * As distâncias do `fy2h_a_c.py` (§ 0, item 3) usaram a grade nominal. A correção, ~10 km para leste, não muda nenhuma conclusão dali, porque o frio mais próximo de A estava a 55 km.
     * **Validação no chão do planalto limpo:** altura estereo − DEM com mediana de −0,1 a +0,7 km e p16–p84 de cerca de ±1 km nas imagens de 00:00 a 06:00. À noite, sob nuvem, sobra pouco chão para conferir.
     * **Nuvem opaca:** a altura estereo e a altura de Tb (perfil ERA5 EDA) coincidem dentro de ±0,5 km na maior parte dos horários. São duas medidas independentes.
     * **Topos sobre o maciço** (caixa 27,9–28,8 N, 84,8–86,2 E, pixels com Tb < 253 K e altura determinada). Níveis do ERA5: 0 °C a 5,8 km, −38 °C a 11,7 km, ponto frio a 16,9 km.
       * 16:00–17:00: mediana de 9,4–11,1 km.
       * 20:00–21:00, sob a bigorna que chega: mediana de 10,1–11,5 km e p90 de 11,1–12,7 km.
       * **21:30–22:00 é o máximo:** mediana de 12,5–12,9 km, p90 de 13,8–14,1 km e máximo de 15,5 km. Nesses dois horários, 81 % dos topos medidos estão acima do nível de −38 °C. Sobre A (raio de 30 km): mediana de 12,6–12,7 km e p90 de 14,0 km.
       * 22:30–01:30: mediana de 10,9–12,0 km e p90 de 12,7–13,2 km.
       * 00:00–02:00: a estereo fica 1,3–1,6 km acima da altura de Tb. É o sinal de bigorna que afina e fica semitransparente: o topo continua alto e a Tb esquenta. Sobre A às 00:00: estereo de 11,7 km contra 10,4 km pela Tb.
       * 02:30–03:00: o que resta na caixa, longe de A, tem 9,5–9,6 km. Depois disso não há nuvem abaixo de 253 K no maciço.
       * Às 20:00 a estereo dá 1–2 km **abaixo** da altura de Tb, com Tb mínima de 213 K. Ou o perfil exagera a altura dos núcleos mais frios, ou a correlação pegou camadas mais baixas. Esse horário fica com a ressalva.
     * **O que isso diz sobre o gelo:** a nuvem que cobriu A das 20:00 às 00:30 tinha topo entre 10 e 14 km, até ~8 km acima do nível de 0 °C. O topo passou do nível de −38 °C, onde a água vira gelo sem precisar de núcleo, sobretudo às 21:30–22:00. Os topos nunca chegaram à tropopausa (16,9 km).
       * A estereoscopia mede o topo. **Não diz quanta água super-resfriada havia entre 5,8 e 11,7 km.** Para isso continuam valendo o ensemble assimilado e a r39.
     * **A nuvem fina sobre C (05:10–05:40)** não passa do limiar de 253 K no FY-2H, por isso a estatística acima não a pega.
       * Sem esse filtro, a 12 km de C às 05:37 há 21 pontos com altura de 8,4–9,0 km, ~5 km acima do relevo. Às 05:07, antes dela, a camada de cúmulos sobre A e C fica em 6,4–7,7 km.
       * Uma nuvem de gelo a ~9 km fica perto de −20 °C, o que é coerente com a r39. A amostra é pequena; vale como indício.
   * **Água super-resfriada e gelo nos topos, pela técnica T–re de Rosenfeld & Lensky (1998) (05/12/2026).**
     * Fontes: `scripts/himawari/rosenfeld_t_re.py`, com saídas em `data/processed/rosenfeld_t_re/` (JSON e figura por dia).
     * **Método.** Em cada quadro do Himawari-9, junta os topos de nuvem num raio de 30 km em torno de A e de C. Para cada faixa de 3 K de Tb (10,4 µm), toma a mediana da r39 (refletância em 3,9 µm). Gotas pequenas dão r39 ≥ 0,10, e gelo dá menos de 0,05.
       * Nuvem é o pixel ao menos 8 K mais frio que a Tb máxima dele na manhã. A curva "opaca" usa só pixels com refletância visível ≥ 0,45, porque a nuvem semitransparente deixa o chão somar sinal em 3,9 µm e finge gota.
       * As faixas de r39 são aproximadas. Não foi feita a conversão para raio efetivo com tabela de transferência radiativa.
       * **Limites.** Só funciona de dia, e o Sol nasce no maciço por volta de 00:00 UTC. A primeira leitura útil é às 01:20, com o Sol ainda baixo (zênite de 72°). A bigorna da noite, das 20:00 às 00:30, que é a fase que a hipótese mais precisa, fica fora do alcance da técnica.
       * Os círculos de A e de C se sobrepõem quase todo, porque os centros estão a 6 km. Na prática, é uma amostra só.
       * Das 03:10 às 03:30 falta o visível, e por isso não há curva opaca.
     * **26/08, de 01:20 a 02:30, antes de A:**
       * Nas nuvens opacas há gotas de água até 257–270 K (−16 a −4 °C). Contando toda a nuvem, até 245–260 K (−28 a −13 °C).
       * Nenhum quadro mostra glaciação, nem nos topos mais frios, de 237–246 K (−37 a −28 °C). Os quadros de Sol mais baixo, até 02:00, são os menos confiáveis.
     * **26/08, de 02:50 a 03:10, logo depois de A:** aparecem os primeiros sinais de gelo, com glaciação em 246 K (−28 °C) às 02:50 e em 252 K (−22 °C) às 03:10. São poucos pixels: 35 opacos às 02:50.
     * **26/08, de 05:00 a 06:00, antes de C:**
       * Os cúmulos opacos têm gotas de água até 249–264 K (−25 a −10 °C), sem glaciação.
       * Contando toda a nuvem, a r39 cai para gelo em 237–246 K (−37 a −28 °C) às 05:20, 05:30, 05:40 e 06:00. É a nuvem fina de gelo sobre C (item 5), que não é opaca.
     * **Controle: 25/08, mesma região e mesmos horários.**
       * Das 01:20 às 02:10, as nuvens opacas têm gotas até 257–261 K (−16 a −13 °C), e toda a nuvem até 243–261 K (−31 a −13 °C).
       * Não há glaciação, embora os topos cheguem a 231–237 K (−43 a −37 °C).
       * Depois das 02:20 sobram poucos pixels opacos, e não há leitura.
     * **O que isso diz:**
       * De manhã há água super-resfriada até −15/−20 °C nos topos dos cúmulos sobre A e C. Mas a manhã anterior mostra o mesmo, ou até mais. **Isso é o comportamento normal da região, não uma marca do dia do evento.**
       * A técnica não alcança a noite, quando a hipótese põe o reservatório de água super-resfriada. Para essa fase continuam valendo o ensemble assimilado e a estereoscopia.
   * **T–re à noite e com outros satélites (07/12/2026).** `scripts/himawari/rosenfeld_noite.py` → `data/processed/rosenfeld_noite/`. Corrige o limite "só funciona de dia": há uma versão noturna (Lensky & Rosenfeld 2003), que usa a emissão em 3,9 µm. Gota pequena emite menos que corpo negro (emissividade aparente < 0,90).
     * **25/08, 17:00–23:20, 60 km em torno da fonte, topos de 240–268 K:** nenhum topo de gotas pequenas em 39 imagens do Himawari-9 (14.369 pixels-imagem) nem no MODIS das 22:34 (4.854 pixels); 1 pixel em 11.046 no GK-2A (21:02–23:22).
     * **Controle:** nos mesmos quadros do Himawari, o planalto do Tibete tem grupos de topos com gotas em 243–258 K (3–12 % dos pixels). O método vê gotas super-resfriadas quando elas estão no topo.
     * **O que isso diz:** o topo visível era gelo, ou nuvem semitransparente, em todo o desenvolvimento. A emissividade aparente fica acima de 1, sinal de que radiação de baixo atravessa a bigorna. **Não mostra nem exclui água super-resfriada embaixo da bigorna**, onde a hipótese a coloca.
     * **Colapso, FY-4B GHI, a cada 1–4 min:** a refletância do gelo alto sobre a fonte (1,38 µm) tem o máximo em ~00:32, cai a ~60 % às 00:45–00:50, a ~1/3 às 01:02 e some em ~01:50. Confirma, num canal independente do térmico, a fase rápida de 00:32–00:52. Na nuvem fria em volta, a mesma refletância não cai.
     * A razão 1,61/0,645 µm sobre a fonte sobe de 0,6 para 1,3 entre 00:16 e 01:12. Gelo dá ~0,55 e chão nu mais de 1: é o chão aparecendo através da bigorna, e por isso não separa gotas.
     * **Limites:** das 23:30 às 01:20 o Sol rasante inutiliza o 3,9 µm. O 3,75 µm do FY-2H não serve nos topos frios. O GHI zera sinais fracos antes de ~00:20.
     * **VIIRS de 375 m (08/12/2026).** `scripts/polares/viirs_noite_rosenfeld.py` → `viirs_noite.{json,png}`. Baixadas cinco passagens; três cobrem a fonte (19:29, 20:14 e 20:51 UTC), e as de 19:10 e 21:10 só passam ao lado, na borda da varredura.
       * Nenhum topo com gotas pequenas em 69.774 pixels de 240–268 K, a até 60 km da fonte. No Tibete, nas mesmas passagens, 3 a 10 % dos topos de 243–258 K têm gotas.
       * Nessa faixa de temperatura a nuvem era toda semitransparente (emissividade aparente 1,2 ou mais). Os 375 m não acharam torre nem falha na bigorna que deixasse ver água super-resfriada.
       * Às 20:51 a emissividade aparente sobre a fonte (1,6) ficou abaixo da mediana em volta (2,4), o que poderia indicar nuvem mais espessa embaixo. Não é raro: 17 % dos discos de 10 km com a mesma temperatura dão ainda menos. No Himawari e no GK-2A a diferença é de ~10 % e some até 21:12. Não é evidência.
   * **Parte alta do maciço antes da ruptura, contra outros dias (05/12/2026).** Pergunta do pesquisador: aconteceu algo antes das 02:52 no alto da área onde o drone viu o movimento (§ 9)?
     * Fontes: `scripts/himawari/rosenfeld_comparacao.py` e `scripts/himawari/rosenfeld_encosta_alta.py`, com saídas em `data/processed/rosenfeld_t_re/` (`rosenfeld_comparacao.*`, `rosenfeld_encosta_alta*.{json,txt,png}`).
     * Dados: Himawari-9 B07, B13 e B15 de 24 e 25/08, de 00:40 a 11:40 a cada 20 min. Também B07 e B13 de 20–23 e 27–30/08, de 00:40 a 03:20. Tudo baixado em 05/12 do arquivo público da NOAA para `data/raw/himawari_rosenfeld/`.
     * **Diagramas T–re em 24, 25 e 26/08, nos mesmos horários.**
       * A máscara de nuvem passou a ser a mesma nos três dias: Tb ao menos 8 K abaixo da maior Tb dos três dias naquele horário.
       * Nuvem opaca passou a ser Tb(10,4) − Tb(12,4) < 2,5 K, porque o visível não existe para o dia todo. O limiar foi calibrado contra o visível de 26/08: nuvem fria clara dá 1,9–2,1 K, e nuvem fria escura e fina dá 4,9–5,5 K.
       * **Sobre a parte alta (12 km em torno do anfiteatro) quase não houve nuvem fria de dia em nenhum dos três dias.** Em 26/08, o último resto é o fim da bigorna às 00:40, com 60 pixels abaixo de 255 K. Às 01:00 sobram 3. Das 01:20 às 02:30, a parte alta não tem topo frio (mínimo de 264–275 K). Em 25/08, das 01:20 às 02:20, havia mais nuvem fria sobre ela que em 26/08, com topos de 234–249 K.
       * O fim da bigorna, das 00:10 às 00:40, tem r39 igual à da bigorna da região no mesmo instante (razão de 0,97–1,11). Isso sugere gelo, como o resto. Mas o Sol está a 80–87° do zênite e a r39 nessa geometria não é confiável: o chão limpo de 25/08 dá 0,17–1,4.
       * Nos três dias há poucas nuvens opacas frias de dia. Os cúmulos opacos têm gotas até −10/−13 °C em 24 e 25/08, inclusive à tarde, como em 26/08. Nenhum dia mostra glaciação em nuvem opaca, porque não houve topo opaco abaixo de −20 °C de dia.
     * **Mesmos pixels do maciço, mesmo horário, em 11 manhãs** (`rosenfeld_encosta_alta.py`).
       * Os pixels são projetados na cota do chão, com o GLO-30, na grade do `b03_orto.npz`. As regiões são as do `b05_neve_nuvem.py`:
         * "mancha", nas encostas do Langtang Lirung acima de 5 km;
         * neve antiga acima de 6 km;
         * a bacia do ponto do drone.
       * Comparar o mesmo pixel no mesmo horário cancela relevo, sombra e geometria.
       * **Contra só 24 e 25/08, 26/08 parecia anômalo.** Das 01:00 às 03:30, a r39 ficava em 0,15–0,20 contra 0,08–0,14, sobretudo acima de 6 km, com Tb até 10–15 K mais alta. No planalto e no vale do Langtang não havia diferença.
       * **Com dez manhãs (20–25 e 27–30/08), a anomalia some.** Na média das 01:00–02:30:

         | | r39 de 26/08 | r39 das outras 10 manhãs | posição de 26/08 | Tb de 26/08 | Tb das outras (média; máx.) |
         | :--- | :--- | :--- | :--- | :--- | :--- |
         | encostas acima de 5 km | 0,175 | 0,191 ± 0,065 (0,105–0,278) | 7ª de 11 | **275,3 K** | 267,1; 274,6 K |
         | neve antiga acima de 6 km | 0,164 | 0,184 ± 0,070 (0,100–0,293) | 7ª de 11 | **273,1 K** | 265,8; 270,2 K |
         | bacia do ponto do drone | 0,161 | 0,199 ± 0,060 (0,121–0,297) | 8ª de 11 | **277,6 K** | 267,0; 272,4 K |

       * **24 e 25/08 foram as duas manhãs mais escuras em 3,9 µm de todo o período.** Foi isso que fez 26/08 parecer diferente. Pela r39, a manhã de 26/08 é comum: não há sinal de gotas nem de gelo novo fora do normal no alto do maciço antes das 02:52.
       * **A Tb de 26/08 é a mais alta das 11 manhãs nas três regiões.** Na bacia do drone, ela fica 5 K acima da segunda maior.
         * A explicação mais simples é a noite nublada: sob a bigorna até ~00:40, o chão do maciço não perdeu calor para o céu como nas noites limpas.
         * Também cabem chão mais exposto ou úmido, e névoa misturada no pixel. O satélite não separa essas possibilidades.
       * Dentro de 26/08 não há salto antes da ruptura. A r39 e a Tb ficam estáveis das 01:30 às 02:50.
       * Às 05:20–05:50 a nuvem fina de gelo de C (item 5) cobre a região e a r39 cai para nível de gelo.
       * **O B03 e o B05 refeitos com as onze manhãs** (`TESTES_PONTO_DRONE_COLAPSO_NUVEM.md`, § 3d; `scripts/himawari/b03_b05_dez_manhas.py`). A leitura antiga (B03 mais claro e B05 mais alto nas encostas altas = nuvem de gotas sobre a neve) usou só 25/08 como referência.
         * **O B05 de 26/08 é normal.** 25/08 teve o B05 mais baixo das 11 manhãs. **A "nuvem de gotas super-resfriadas sobre o maciço" fica sem apoio.**
         * No B03 sobra uma faixa estreita mais clara na crista do Langtang Lirung, acima de ~6 km: +0,2–0,3, ou 1–2 desvios, sem subir no B05. Se for real, é mais parecida com neve, granizo miúdo ou geada nova que com nuvem. Fica dentro do que outras manhãs mostram (21/08 é mais clara).
         * Nas encostas de 5–6,5 km definidas só pelo relevo, 26/08 é comum: 3º de 11 no B03 e 6º no B05.
         * **A bacia do ponto do drone teve o NDSI mais baixo (−0,06) e a Tb mais alta (278 K, +5 K) das 11 manhãs.** Não há depósito de gelo visível; o sinal é de superfície menos parecida com neve e mais quente. Isso é compatível com a noite nublada, que impede a geada das noites limpas. Um depósito pequeno numa ravina continua abaixo da resolução.
       * Limites:
         * O pixel tem 2 km, e a "mancha" é menor que um pixel.
         * A r39 de um pixel com chão quente e frio misturados sai inflada.
         * Os dias depois do evento (27–30/08) podem ter nuvem baixa de gotas sobre o maciço. Por isso têm as r39 mais altas, e 30/08 tem nuvem fria na caixa.
3. **Em A:**
   * Antes do evento, a geleira suspensa vinha acelerando havia meses (7 → 55 m/ano), e houve mais de 60 microssismos em duas semanas.
   * Ruptura às **02:52:16 UTC**. O vídeo do drone de 黑沐 é das 10:53 BJT (02:53 UTC), já com a ruptura em curso.
   * Os estrondos que 黑沐 ouviu "por volta de 10:30 BJT" (~02:30 UTC) têm horário duvidoso, porque 10:30 foi também o primeiro horário oficial.
   * **Não verificados:** sinais anômalos do estudo da CAS/ITP (*Science Bulletin*, via Onlinekhabar) às 00:19, 01:05 e 02:30–02:34 UTC. Não se sabe em que estação nem em que lugar.
   * **Céu sobre A nos 20 min antes da ruptura: três olhares de dois satélites, todos limpos.**
     * Himawari-9 às **02:32:33** e **02:52:34**, hora real de varredura da linha de A (bloco 9 do HSD), Tb 274,9 K na segunda. A segunda varredura vem 18 s depois da ruptura. Não há imagem das 02:40.
     * FY-2H às **02:36:49**, varredura da linha de A no arquivo das 02:30, baixado do NSMC em 04/12 (`scripts/fengyun/fy2h_a_c.py`, saídas em `data/processed/fy2h_a_c/`).
       * O FY-2H vê de 79 E, com zênite de 33° em A, contra 58° do Himawari. Isso dá paralaxe muito menor.
       * Tb 10,8 µm de 278,7 K em A. De 01:36:43 a 03:36:54 fica entre 275,0 e 278,7 K nas cinco varreduras.
       * Pixel abaixo de 250 K mais próximo: a 55–58 km.
     * O maior intervalo sem olhar ficou em 15 min 45 s, de 02:36:49 a 02:52:34. Um cumulonimbo não nasce e some nesse tempo.
     * As células de 241–246 K que o Himawari vê a 22–27 km a leste, com 2 km de pixel, não aparecem abaixo de 250 K no FY-2H, que tem 5 km de pixel.
     * Uma imagem sem correção de paralaxe do Himawari as põe ~22 km a oeste, quase em cima de A.
     * Navegação do FY-2H: grade nominal, conferida contra o Himawari só na escala de 10–20 km. A órbita está inclinada: o satélite estava em ~0,4 N 79,2 E, posição tirada do zênite do próprio arquivo.
4. **Em B:**
   * O ML 2,5 às **02:35:12 UTC**, 17 min 4 s antes de A.
   * Adhikari et al. acham origem tectônica "menos provável" do que um tremor raso de deslizamento, mas avisam que a coincidência não prova causa.
   * Foi a 10 km de A e do outro lado da crista. Por isso não é "o começo de A" no mesmo lugar.
5. **Em C:**
   * Deslizamento às **05:59–06:00:35 UTC**, 3 h depois de A, com Ms 4,2 e ~10⁷ m³.
   * Nenhuma testemunha. O Sentinel-1 e o Sentinel-2 não mostram lago acima de ~1 ha.
   * **Himawari de 03:30 a 06:10** (baixado em 01/12; `scripts/himawari/trajetoria_reversa_eventos.py`, saídas em `data/processed/trajetoria_eventos/`):
     * Das 01:10 às 04:30, o céu sobre A e C fica limpo (Tb 270–281 K) e a bigorna mais próxima, abaixo de 235 K, se afasta de 30 para 70 km.
     * **Às 05:10–05:40 (10:55–11:25 NPT) uma nuvem local se forma bem em cima de C e de A**, com topo de 237–240 K e 87–174 km² abaixo de 250 K. Ela não existia às 05:00 e não chegou de fora: nasceu ali.
     * Às 05:50 ela se desfaz (Tb 267–268 K). Às 06:00 há outra, menor, ~10 km a SO.
     * É **20 a 50 min antes do 2º deslizamento**.
     * **Que nuvem é** (visível 0,64 µm e vapor 6,2/6,9/7,3 µm baixados em 01/12, 3,9 µm em 02/12; `scripts/himawari/nuvem_antes_c_multibanda.py`, saídas em `data/processed/nuvem_antes_c/`):
       * **Não é um cumulonimbo.** A diferença 6,2 − 10,4 µm dentro dela é de −13 a −20 K. No céu claro em volta é de −38 a −42 K, e num topo opaco a ~10 km seria perto de 0.
       * **No visível ela não é mais clara que o entorno:** refletância de 0,37–0,44 contra 0,34–0,40. Uma nuvem espessa estaria em 0,6–0,9.
       * **No 3,9 µm o topo é de gelo.** A refletância em 3,9 µm (r39, Rosenfeld & Lensky 1998) dentro dela é de 0,048–0,056 (máximo 0,083). No chão limpo em volta é de 0,082–0,098, e nos mesmos pixels às 05:00, antes da nuvem, de 0,087–0,101.
         * A nuvem baixa a r39 em relação ao chão. Gotas de água a subiriam, para 0,1–0,3.
         * A semitransparência puxa a r39 para cima, não para baixo. Por isso a queda é um sinal robusto de gelo.
       * O mais provável é **nuvem fina de gelo, semitransparente**. Ela surge no meio de um campo de cúmulos de fim de manhã (10:45–11:45 NPT) que cobre toda a região.
         * Há outras células frias de gelo a 45–55 km ao sul (posição corrigida da paralaxe), com r39 de 0,04–0,06.
         * Entre 05:40 e 06:00, cúmulos com topo de água crescem a ~45 km a leste (28,1 N 85,9 E): r39 de 0,11–0,13 e área de 35 para 397 px. Às 06:00 há um elemento desse tipo também a ~21 km a SE de A.
       * **O FY-2H confirma que é fina.** Visto quase de cima (zênite de 33°), o ponto C está a 275,6 K às 05:37:03 e a 269,3 K às 06:07:04. Nos quadros vizinhos o Himawari, com zênite de 58° e caminho 1,6 vez mais longo dentro da nuvem, dá 240–245 K.
         * Uma nuvem opaca teria a mesma Tb nas duas visadas. Uma semitransparente parece bem mais fria na visada oblíqua.
         * A diferença 10,8 − 12 µm do FY-2H em C sobe de 3,1 K às 05:07 (antes da nuvem) para 3,6 K às 05:37 e 5,2 K às 06:07. Em A, sob céu limpo, fica em 2,1–2,7 K. É a assinatura de cirro fino que se adensa.
         * O FY-2H não tem nada abaixo de 250 K a menos de 85 km de C.
       * Não é uma nuvem capaz de entregar massa ao chão em C. O centro dela, com a paralaxe corrigida, deriva para SO: fica a 5–7 km de A e C às 05:40 e a 12–13 km às 06:00.
       * **O diagrama T–re (item 2, 05/12) confirma a fase.** Às 05:20–06:00 a r39 de toda a nuvem cai para gelo em 237–246 K. Os cúmulos opacos em volta continuam com gotas até −10/−25 °C, como na manhã de 25/08.
   * A trajetória reversa da nuvem que esteve sobre C antes, abaixo de 235 K e pela última vez às 23:50, é a mesma bigorna do planalto que cobriu A.
6. **Rio abaixo:**
   * Syabrubesi: última leitura às 02:55.
   * Porto de Kyirong: o fluxo aparece na câmera às 02:59:52.
   * Timure: tremor e cheia por volta de 03:00.
   * Syabrubesi: o limnímetro para às 03:05.
   * SMS de alerta às 03:30.
   * A cheia chega a Galchhi às 04:43 e a Devghat às 10:15.

**Consequências para a leitura:**
* **"Dois terremotos" são dois deslizamentos (A e C), em lugares a 6 km um do outro e com 3 h de intervalo.** O único sinal que poderia ser tectônico é B, que foi num terceiro lugar.
* **A hipótese atmosférica toca A e o sítio, e agora também C.** Antes de C há uma nuvem local, das 05:10 às 05:40, sobre o mesmo maciço. B está do outro lado da crista.
* **Modelos e satélite falam do sítio, não de A.** Os 2,6 km entre os dois cabem num pixel de 3 km do d02, mas a cicatriz fica do outro lado da saída do anfiteatro. A bacia de 1,2 km² acima dela, apontada pelo vídeo do drone, é a que importa para a hipótese.
* **O desprendimento "perto de Deding" em 25/08 à tarde (IRDR, § 1)** não tem lugar nem registro sísmico. Fica fora da figura.

---

## 1. Linha do tempo

| UTC | Como escrito (fuso) | Onde | O quê | Fonte | Conf. |
| :--- | :--- | :--- | :--- | :--- | :---: |
| fim de 2025 → ago/2026 | — | geleira suspensa acima da zona de ruptura | Velocidade sobe de ~7,4 para ~55 m/ano (aceleração precursora) | Wang et al., *Landslides*, via Petley, [Landslide Blog](https://eos.org/thelandslideblog/nepal-landslide-precursory-behaviour) | M |
| 2 semanas antes | — | região da fonte | "Mais de 60 eventos sísmicos menores" nas duas semanas anteriores | [GEO3BCN-CSIC](https://www.geo3bcn.csic.es/news-and-media/news/reconstruyen-con-datos-sismologicos-como-se-produjo-la-riada-mortal-en-el-himalaya/) (Adhikari et al. 2026) | M |
| 25/08 07:15–08:15 | "25 Aug 13:00–14:00" (NPT) | "perto de Deding", ~5.000 m | Massa se desprende e barra o Bhote Koshi; água represada "~18–19 h" | IRDR, via [ADRC](https://www.adrc.asia/publications/disaster_report/pdf/2026/ADRC_FL_NPL_Rasuwa_20260826_EN.pdf) | B: contradito pelo sismo de 26/08 e pela falta de evento em 25/08 |
| 25/08 09:00–13:00 | — | planalto, perto de Lhasa | Sistema convectivo de mesoescala, 100–146 mil km² abaixo de 213 K | Himawari-9 (este repositório, `trajetoria.txt`) | A |
| 25/08 15:25 | "9:10pm" (NPT) | Phalakhu Khola, Betrawati | Afluente passa do nível de alerta (chuva local, fora da fonte) | [Nepali Times, 31/08](https://nepalitimes.com/nepal-disaster-was-a-warning-to-fix-its-early-warning-system) | M |
| 25/08 17:30 → 26/08 00:30 | — | **sobre o sítio** (paralaxe invertida) | Nuvem com topo de 218–235 K (10–13 km), fase de gelo, ~7 h | Himawari-9, `GEOESTACIONARIO_NOITE_25_26AGO2026.md` § 6 | A |
| 26/08 00:30 → 01:30 | — | **sobre o sítio** | **Topo da nuvem desce de ~10 km ao terreno** (234 → 261 → 273 K) | idem | A |
| 02:15 | "8:00am" (NPT) | DHM | Boletim rotineiro de previsão de cheia (não é precursor) | Nepali Times, 31/08 | M |
| 02:30 | "8月26日10时30分许", sem fuso (Reuters: "10:30 AM (0230 GMT)") | Porto de Kyirong | Primeiro horário oficial chinês do fluxo | [Xinhua](https://www.news.cn/20260826/ae1b8e34e4c94c2cbe342f62367644ee/c.html), [MEM](https://www.mem.gov.cn/xw/yjglbgzdt/202608/t20260826_708718.shtml) | A como declaração; B como horário físico (22 min antes do sismo) |
| horas antes | — | perto da fonte | "Vários eventos nas horas anteriores com formas de onda semelhantes às do ML 2,5" (detecção por modelo de forma de onda; horários a publicar em outro estudo) | Adhikari et al. 2026 | M |
| **02:35:12** | "17 min 4 s before the mass movement" (origem 02:52:16 UTC); "8:20 am" (NPT, The Week) | **~28,21 N / 85,58 E** (lido na Fig. 2 do artigo), **~9,7 km a SSE da cicatriz**; profundidade ~9 km (mal resolvida) | **Evento sísmico precursor ML 2,5**, localizado com P e S pela rede NEMRC. Os autores julgam origem tectônica "menos provável" do que um "slide-quake" raso ligado ao movimento gravitacional. | [Adhikari et al. 2026, *Seismica* 5(2)](https://doi.org/10.26443/seismica.v5i2.3433), § 3.1; [The Week, 27/08](https://www.theweek.in/news/world/2026/08/27/tragic-10-hours-inside-the-timeline-of-the-cross-border-flood-that-hit-nepal.html) ("M2,6") | A |
| 02:50 | "8:35 am" (NPT) | Porto de Kyirong | Última travessia no sistema de imigração do Nepal | BBC, 01/09 (via en.wikipedia) | M |
| 02:50 | — | sítio | Nenhum topo de nuvem que se distinga da montanha a até 30 km | Himawari-9, § 6 | A |
| **02:52:10–02:52:23** | USGS 02:52:10Z; "北京时间10时52分12秒" (BJT); CENC 10:52:20 (BJT); GFZ 02:52:23Z | flanco norte entre o Langtang Lirung e o Tsangbu Ri | **Ruptura principal**, sinal de "deslizamento" (Ms 5,2 USGS; M 5,1 CENC; Mw 5,7 GFZ). O sinal dura ~18,5 min; fase da avalanche ~88 s. | [USGS us7000tbwb](https://earthquake.usgs.gov/earthquakes/eventpage/us7000tbwb); CENC; [GFZ](https://geofon.gfz.de/eqinfo/event.php?id=gfz2026qrfy); SKLGP/CDUT via [The Paper](https://www.thepaper.cn/newsDetail_forward_33972765); Chen Ningsheng via [QQ](https://news.qq.com/rain/a/20260914A0BW4500) | A |
| 02:52:16 | — | chegada P de alta frequência | Melhor início da onda P (resíduos USGS mediana +6,45 s; retroprojeção de período longo) | USGS QuakeML; Adhikari et al. | A |
| 02:55 | "8:40am" (NPT) | Syabrubesi | Última leitura do limnímetro: 1,62 m | [Kathmandu Post, 27/08](https://kathmandupost.com/national/2026/08/27/how-the-bhotekoshi-flood-unfolded-over-10-hours); NDRRMA | A |
| 02:59 | "10时59分" (BJT) | Porto de Kyirong | Fluxo de detritos atinge o porto, gravado por câmera | Shigatse via [CDSB](https://static.cdsb.com/micropub/Articles/202608/a35cc0dbc8b20fe086b45db6a81449d9.html); [CGTN](https://english.cctv.cn/2026/08/29/ARTIMtLTn5VunoUue932YjVW260829.shtml) | A |
| 03:00 → | — | 30–45 km a NE e SE do sítio | Primeiras nuvens com topo de água super-resfriada (248–256 K, ~450 km²) | Himawari-9, § 6 | A |
| 03:05 | "8:50am" (NPT) | Syabrubesi | Limnímetro para de transmitir | KP; NDRRMA | A |
| 03:15 | "around 9:00 am" (NPT) | Bhote Koshi | O FFD é avisado por telefone; o nível começa a subir rápido | [Himalayan Times](https://thehimalayantimes.com/ampArticle/1040002); ICIMOD | A |
| 03:30–03:31 | "9:15–9:16am" (NPT) | Rasuwa, Nuwakot, Dhading, Chitwan | 679.295 alertas por SMS | KP; NDRRMA | A |
| 04:43 | "10:28 hrs" (NPT) | Galchhi | Cheia chega a Galchhi | NDRRMA | A |
| **05:59–06:00:35** | 06:00:35Z (USGS); "~05:59 UTC" (Adhikari); ADRC "11:45" (NPT) | **28,3281 N, 85,4798 E (7,2 km a NNW)**, posto por imagem | **Segundo deslizamento**, Ms 4,2, ~10⁷ m³ (uma ordem abaixo do principal); "criou uma barragem e um lago temporários" | [USGS us7000tc90](https://earthquake.usgs.gov/earthquakes/eventpage/us7000tc90); Adhikari et al. 2026 | A |
| 10:15 | "4pm" (NPT) | Devghat | Pico de 6,57 m, ~5.850 m³/s | KP; NDRRMA | A |

---

## 2. "Algo uma hora antes, talvez em outro lugar"

Não há registro verificável de um evento **uma hora** antes. Há cinco candidatos:

1. **O evento sísmico precursor das 02:35:12 UTC (08:20 NPT), 17 min 4 s antes.** É o único instrumental e foi **em outro lugar**.
   * Adhikari et al. (rede NEMRC) dão ML 2,5, localizado com fases P e S, a menos de 10 km a sudeste da fonte. Na Fig. 2 do artigo ele está em ~28,21 N / 85,58 E, ~9,7 km a sul-sudeste da cicatriz, do outro lado da crista do Tsangbu Ri, no vale ao sul. A profundidade é de ~9 km sob o Langtang Lirung, mas mal resolvida.
   * Os autores acham origem tectônica "menos provável" do que um tremor raso de deslizamento ("slide-quake"). Ele seria ligado ao movimento gravitacional, porque se repetiu nos dias anteriores perto da fonte. Avisam que coincidência no tempo e no espaço não prova causa.
   * The Week o descreve como "M2,6 perto da fronteira de Rasuwagadhi".
   * O mesmo artigo diz que a detecção por modelo de forma de onda achou **mais de 60 eventos menores nas duas semanas anteriores**, "incluindo vários nas horas anteriores", com formas de onda parecidas com a do ML 2,5. Os horários desses eventos ficaram para um estudo separado. É o que mais se aproxima de "algo uma hora antes".
2. **O "10:30" da Xinhua.** Lido em BJT, é 02:30 UTC, 22 min antes do sismo; não é confusão de fuso inteiro. Convertido para o Nepal dá 08:15, e é daí que veio o boato de que "a China sabia às 8:15". Os horários chineses posteriores (10:52 e 10:59 BJT) batem com o sismo e com a câmera do porto.
3. **O desprendimento em 25/08 à tarde, "perto de Deding" (IRDR).** São 19 h antes, e nenhum catálogo sísmico registra nada em 25/08. O ICIMOD diz que a questão está "em aberto".
4. **Santosh Nepal (Onlinekhabar, 28/08).** Escreve que a massa atingiu o chão "por volta das 9:38", exatamente 1 h depois de 8:37–8:38. Provavelmente é um erro de digitação, mas foi publicado assim.
5. **O segundo deslizamento, às 06:00:35 UTC.** Foi **em outro lugar** (7,2 km a NNW) e **3 h depois**, não antes.

A Universidade de Wuhan fala em "vários sinais anômalos na fonte horas antes do evento principal", sem estação nem horário. É a única menção a algo horas antes, e não foi verificada.

---

## 3. Onde foi a fonte (o sismo não está "no" anfiteatro)

| Localização | Lat / lon | Distância ao ponto USGS | Dentro do anfiteatro (3,41 km²)? | O que é |
| :--- | :--- | ---: | :---: | :--- |
| USGS us7000tbwb (final) | 28,271 / 85,515 | 0 | sim | **Posta à mão a partir de imagens de satélite** (0 fases usadas; "estimated from satellite images") |
| USGS inicial (substituída) | 28,5495 / 85,5378 | 31 km N | não | Solução sísmica com fases tardias do sinal longo |
| GFZ | 28,30 / 85,50 | 3,5 km | não | Epicentro fixado; só o tempo foi resolvido |
| CENC | 28,20 / 85,58 | 10 km SE | não | Relocada com estações do Nepal |
| IDC (CTBTO) | 28,1706 / 85,3895 | 17 km SW | não | Elipse de 27 × 12 km que contém o sítio |
| **Retroprojeção de período longo** (Adhikari et al.) | 28,2604 / 85,5057 | 1,5 km SW | sim | Coerência de forma de onda de período longo; grade de ~1 km, incerteza maior que a grade |
| **Primeiras chegadas de alta frequência, NonLinLoc** (Adhikari et al.) | 28,298 / 85,566 | 5,8 km ENE | não | Origem 02:52:16 UTC; incerteza realista de ~5 km; 19 estações, lacuna azimutal de 133°, estação mais próxima a 63 km. Fica 3,9 km a E da zona de ruptura de Petley. |
| **Zona de ruptura mapeada** (Petley, 07/09) | 28,2921 / 85,5271 | 2,6 km NNE | **não (1,6 km fora)** | Coroa a ~5.140 m, base a ~3.990 m, ~2 km de comprimento, superfície de ruptura **em rocha**, ~10⁸ m³ |
| Segundo deslizamento (us7000tc90) | 28,3281 / 85,4798 | 7,2 km NNW | não | Também posto por imagem de satélite |

**A zona de ruptura coincide com a mancha de queda do radar de 28,3 ha** (`data/processed/neve_anfiteatro/manchas_s1_exutorio.geojson`):
* a mancha tem centro em 28,2878 N / 85,5278 E e vai de 28,283 a 28,294 N e de 85,523 a 85,531 E;
* o ponto de Petley cai dentro dela, a ~0,5 km do centro;
* ela fica logo a leste do exutório do anfiteatro (4.024 m), onde começa o sinal do Sentinel-1 ao longo do talvegue.

A **cicatriz verificada em campo** na Fig. 2 de Adhikari et al. (linha vermelha, de ~28,283 N / 85,522 E a ~28,295 N / 85,530 E) cai sobre a mesma mancha. O relatório de neve e gelo a tinha como candidata ambígua. Com o mapeamento de Petley, ela passa a ser a **localização mais provável da ruptura**.

Adhikari et al. dão nome à fonte: **flanco norte do Tsangbu Ri (6.781 m)**, perto do Langtang Lirung. Segundo eles, o volume é da ordem de 10⁸ m³, "principalmente rocha, com uma parte menor de gelo". Pelas imagens de satélite, não havia lago glacial na origem.

**A0, A e o vídeo do drone (06/12/2026).**
* **Método:** a câmera do vídeo de 黑沐 foi ajustada até o horizonte do GLO-30 coincidir com o do quadro (erro típico de ~3 pixels). Ela sai a ~13 km a NO da ruptura, a ~4.540 m, olhando para SE. O mirante dos relatos fica a ~4.500 m, dado não usado no ajuste.
* **A faixa de gelo sai da borda do gelo,** em ~28,294 N / 85,530 E, ~5.050 m: 0,2–0,4 km do ponto de Petley (A) e ~1,5 km de A0.
* **A0 cai no platô branco acima da borda.** O drone vê o platô quase de perfil, com erro de centenas de metros ao longo da visada.
* **Limite:** o vídeo começa com a ruptura em curso e não exclui um início antes, no platô.
* Figura dos pontos no Planet: `data/processed/planet/pontos_a_c_pesquisador.png` (`scripts/planet/pontos_a_c_pesquisador.py`). Os quadros do vídeo e o ajuste ficam fora do git (material de terceiros).
* **C continua o do USGS.** O ponto alternativo 28,3051 / 85,5026 era o lugar do suposto lago ("Arena de Erosão") e foi descartado pelo pesquisador.

**Quanto gelo havia, e quanto derreteu (leitura de 06/12/2026).** Nenhum dos artigos lidos estima o gelo **derretido**.

| Trabalho | Volume da ruptura | Gelo | Gelo derretido |
| :--- | :--- | :--- | :--- |
| Adhikari et al., *Seismica* ([doi](https://doi.org/10.26443/seismica.v5i2.3433)) | ~100 Mm³ (calibração sísmica, "highly uncertain") | "smaller portion", sem número | não estima |
| **Li et al., *J. Mt. Sci.* 23(10), 4663** ([doi](https://doi.org/10.1007/s11629-026-1482-y)) | 103 Mm³ em 0,76 km² | **12,6 Mm³ (≈12 %)**: 0,21 km² × 60 m. O máximo de ~120 m foi estimado na coroa, e a média é metade, supondo seção triangular | não estima; as contribuições de cada fonte de água não podem ser separadas. Não inclui o gelo arrastado da língua de 0,92 km² no vale |
| Zhao et al., *J. Mt. Sci.* 23(10), 4682 ([doi](https://doi.org/10.1007/s11629-026-1475-x)) | não estima (0,75 km²; coroa a 5.120 m) | não quantificado | não estima |
| Wang et al., *Landslides* 23, 3489 ([doi](https://doi.org/10.1007/s10346-026-02842-6); lido inteiro) | não estima | não estima | só qualitativo |
| Roy et al., *J. Indian Soc. Remote Sens.* 54, 4901 ([doi](https://doi.org/10.1007/s12524-026-02611-x); lido inteiro) | 99 ± 10 Mm³: 0,99 km² × ~100 m (cunha com ~200 m na coroa); "mostly a planar rock failure" | sem volume nem fração; espessura modelada de até 150–155 m no centro e no alto da geleira | só qualitativo: fusão pelo calor do impacto |

* **Limites pela energia (conta nossa, não dos artigos).** Com as massas de Li et al. e a queda de 1.180 m até a língua (5.190 → 4.010 m), a energia é de ~3 × 10¹⁵ J. Supõe gelo a 0 °C e toda a energia virando calor.
  * Se todo o calor fosse para o gelo: ~9 Mm³ de água (teto).
  * Se o calor se repartisse por igual na massa, sem a rocha ceder o dela: ~0,4 Mm³.
* **O que muda aqui:** `MEDICAO_SENTINEL2_2026_CICATRIZ_E_LAGO.md` § 5 fechou a rota da fusão por atrito supondo ~1 % de gelo. Com 12 %, essa rota **volta a ficar aberta**.
* **Comparação com o gatilho (corrigida em 07/12):** o valor anterior, 10⁶–10⁷ kg, não contava a neve. No membro do WRF mais próximo dos satélites, a nuvem tinha até 7,3 × 10⁷ kg de gelo num raio de 5 km, ~150 vezes menos que o gelo de Li et al. (~1,1 × 10¹⁰ kg). Se tudo caísse só sobre 1 km², seriam ~70 mm de água. O gelo da nuvem só cabe como gatilho.
* **"Sem chuva extrema" em Li et al.** vem do IMERG e do ERA5-Land, que não resolvem uma célula de ~1 km² a 5 km de altitude.
* **Outros dados de Roy et al.:**
  * **Posição:** fonte em 28,29 N / 85,53 E, ~5.130 m (confirma A); queda até ~3.800 m.
  * **Movimento antes da ruptura (NISAR):** cresce em quatro intervalos, de 20/06 a 19/08. No último (26/07–19/08), muitos pixels passam de 5 m em 24 dias.
  * **Segundo deslizamento:** erosão do pé da encosta pelo fluxo no Lhende Khola, ~3 h depois, com lago represado (compatível com C).
  * **Chuva:** o artigo não analisa precipitação.
  * **Temperatura:** dá 2026 como um dos verões mais quentes em 26 anos (ERA5-Land). Li et al., também com ERA5-Land, dão os três meses anteriores um pouco abaixo da média (8,11 contra 8,44 °C, 1951–2025).
  * **Conta refeita com o ERA5-Land (06/12):** os dois estão certos, porque olham períodos diferentes. `scripts/era5/era5land_verao_fonte.py`, `data/processed/era5land_verao/`. Média de 4 células de 0,1° em volta da fonte; desvios em relação a 2001–2025; postos em 76 anos (1951–2026).

    | Período de 2026 | T média | Desvio | Posto (1 = mais quente) |
    | :--- | ---: | ---: | :--- |
    | Junho | 3,5 °C | −0,6 | 63º |
    | 1/07–25/08 | 6,9 °C | +0,9 | 2º |
    | 19–25/08 | 6,9 °C | +1,4 | **1º** |
    | 26/05–25/08 (janela de três meses) | 5,3 °C | +0,3 | 16º |

    * Na janela de três meses, junho frio esconde julho e agosto quentes. O sinal depende da célula: na de A (28,3/85,5) o desvio é −0,1 °C (41º).
    * 19–25/08 é recorde **para a época do ano**, por pouco (2023: 6,79 °C contra 6,87). Em 34 dos 75 anos anteriores houve semana mais quente em algum momento do verão.
    * O ERA5 de 0,25° concorda: julho–agosto em 2º e 19–25/08 em 1º de 36 anos (1991–2026). Não é prova independente, porque o ERA5 é a atmosfera que força o ERA5-Land.
    * Chuva no ERA5 (a do ERA5-Land não estava disponível): julho–25/08 em 5º de 36 (978 contra 829 mm); 19–25/08 normal (81 contra 87 mm). Nenhum dos dois resolve uma célula sobre a geleira.
* **Wang et al., *Landslides* 23, 3489 ([doi](https://doi.org/10.1007/s10346-026-02842-6); lido inteiro em 06/12).**
  * **Posição: confirma A.** O polígono da ruptura na Fig. 1a tem centro em ~28,289 N / 85,527 E (lido na figura). A coordenada do texto (28°16′48″ N, 85°32′59″ E) está escrita junto do nome do pico e fica a ~0,7 km do ponto do pico na figura, e a ~2,5 km do polígono. A revisão 10.1007/s13753-026-00786-y a cita como se fosse a do destacamento. Os 5.308 m são o começo do perfil da Fig. 1d, cuja área de colapso está a ~5.100 m; a semelhança com a cota de A0 (5.302 m) não quer dizer que a ruptura foi em A0.
  * **A0 e A se moviam de modo diferente** (Sentinel-2, 2017 a 24/08/2026). A geleira principal, onde fica A0 (posição lida na Fig. 2), manteve 42,2 m/ano e não acelerou. A geleira suspensa na borda (A) passou de 7,4 para 55,0 m/ano a partir de janeiro de 2026. A incerteza no fim da série é grande: ~80 a ~165 m acumulados, pela faixa da Fig. 2c.
  * **O que o material suplementar acrescenta (lido em 06/12):**
    * **Quase não há imagem no verão.** A série densa tem 159 entradas (Tabela S2), mas depois de 24/04/2026 só cinco: 11/05, 19/05, 15/06, 12/08 e 24/08. Não há nenhuma em julho. A primeira e a última saíram do gráfico, por incerteza de borda; o último ponto mostrado é, portanto, o de 12/08, e entre ele e o anterior há 58 dias.
    * **Não há verão normal para comparar.** Em 2024 não há imagem de maio a setembro, e em 2025 só 08 e 10/06. A série não separa a aceleração de 2026 de uma variação sazonal de verão; o começo, em janeiro, não tem esse problema.
    * **A janela é maior que a faixa medida.** A correlação final usa 32 × 32 pixels de 10 m, isto é, 320 m. A faixa em A tem ~0,25 km de largura (lida na Fig. 1b). A velocidade em A pode, então, misturar a da geleira vizinha e a da rocha parada (inferência nossa).
    * **Contagem:** o suplemento fala em 145 imagens, e as tabelas somam 62 + 159. Das 159, nove são datas repetidas, oito delas entre 01 e 21/01/2026; são 150 datas distintas.
    * **Leitura:** a aceleração tem apoio independente no NISAR de Roy et al. (20/06 a 19/08), mas o valor de 55 m/ano é pouco seguro. Nada aqui cobre a noite de 25 para 26/08, e o suplemento não trata de gelo derretido, chuva ou nuvem: não apoia nem contraria o gatilho pelo colapso da bigorna.
  * **Gelo e água:** não dão volume da ruptura, do gelo nem do derretido; dizem só que o calor "likely melts a portion". A água viria do rio, do lençol raso e dos reservatórios, empurrados pela massa ("piston-effect"), sem balanço de volume.
  * **Tempo:** "no reported earthquake or precipitation", por citação, sem análise própria de chuva. ERA5-Land: junho no percentil 0 e julho–agosto no 96,8, de acordo com a nossa conta.

**Consequência:** a ruptura foi no flanco logo a nordeste do exutório, entre ~4.000 e ~5.140 m, e não dentro da bacia de 3,41 km² que caracterizamos (4.000–7.200 m). O anfiteatro fica a montante e a sudoeste dela. O ponto do USGS e a retroprojeção caem no anfiteatro, mas o primeiro foi posto a olho e a segunda não resolve 2–3 km.

---

## 4. Fusos horários

* **Nenhum horário de catálogo tem desvio igual a um fuso.**
  * 10:52:20 BJT (CENC) = 02:52:20 UTC = 08:37 NPT.
  * O próprio USGS escreve "8:37 AM local (10:52 AM China Standard Time)".
* **Há dois grupos de horário de origem que não são de fuso:**
  * 02:52:10–02:52:23, do início do sinal (USGS final, CENC, GFZ, Adhikari);
  * 02:52:44–02:52:47, das chegadas mais fortes e tardias (USGS inicial, EMSC, IDC, MOS).
* **Os dois deslizamentos em cada fuso** (NPT = UTC+5:45; BJT = UTC+8; BRT = UTC−3):

  | | UTC | Nepal (NPT) | China (BJT) | Brasília (BRT) |
  | :--- | :--- | :--- | :--- | :--- |
  | **A**, ruptura principal | 02:52 de 26/08 | 08:37 de 26/08 | 10:52 de 26/08 | 23:52 de **25/08** |
  | **C**, 2º deslizamento | 06:00 de 26/08 | 11:45 de 26/08 | 14:00 de 26/08 | 03:00 de 26/08 |

  * Um resumo de busca que cita a BBC (c70l4jen7qro) e a CNN Brasil dá "4h37", que não bate com nenhum fuso, nem para A nem para C. O mesmo resumo fala só de A. As matérias em si não foram lidas aqui.
* **As confusões reais são três:**
  * o "10:30" da Xinhua (22 min antes do sismo);
  * o "10:30 a.m. local" de um fotógrafo na CNN, que é 02:30 UTC se for BJT e 04:45 UTC se for NPT;
  * o "9:38" de Santosh Nepal (+1 h).
* **Divergências menores entre fontes nepalesas:**
  * a mesma leitura de 1,62 m aparece às 8:23 em "Rasuwagadhi" (The Week) e às 8:40 em Syabrubesi (KP, NDRRMA);
  * a chegada a Malekhu varia em 30 min.

---

## 5. O que isso muda para a hipótese do pesquisador

**O que fica de pé:**
* Houve nuvem espessa sobre o sítio por ~7 h.
* O topo dela desceu até o terreno entre 00:30 e 01:30 UTC.
* Isso aconteceu ~1,5 h antes de um precursor sísmico (02:35) e ~1,5–2,5 h antes da ruptura (02:52).
* A sequência "colapso da nuvem, depois colapso da montanha" é compatível com os horários.

**O que pesa contra um gatilho só atmosférico:**
* A ruptura foi **em rocha**, com ~10⁸ m³ (Petley, ICIMOD: 100–200 M m³), numa encosta cuja geleira suspensa vinha **acelerando havia meses** (7,4 → 55 m/ano).
* Houve dezenas de pequenos sismos nas duas semanas anteriores e um precursor 17 min antes.
* Qualquer massa entregue pela nuvem seria uma fração pequena desse volume. No máximo, um carregamento final sobre uma encosta que já estava em ruptura progressiva.

**O que falta para fechar:**
1. **Os horários e locais dos "vários eventos nas horas anteriores"** que Adhikari et al. detectaram por modelo de forma de onda. Eles prometem publicá-los em outro estudo; pode-se pedir aos autores (NEMRC). Interessa saber se algum caiu entre 00:30 e 01:30 UTC, durante a descida da nuvem. O artigo (lido em 21/10/2026) dá a hora do ML 2,5 (02:35:12 UTC) e a localização NonLinLoc do principal (28,298 / 85,566 ± 5 km). A posição do ML 2,5 só aparece na Fig. 2, de onde foi lida: ~28,21 N / 85,58 E.
2. **A inversão da história de força do sinal de período longo** (Ekström), que daria massa, direção e tempo.
3. **O INSAT-3D**, que vê o sítio quase no nadir, para o colapso da nuvem sem paralaxe.
4. **Relatos com horário de quem estava perto da fonte entre 00:30 e 02:35 UTC.** As notícias até agora não trazem nenhum.

---

## 6. Cicatriz, depósito e o "lago temporário", no Sentinel-2 (21/10/2026)

**Por que:** o pesquisador desconfia dos 10⁸ m³ de Adhikari et al. Duas razões: "não há tanta diferença na geleira" e "o cálculo da água não continha tanta rocha". Também acha estranho o "lago temporário" atribuído ao segundo deslizamento.

**Método** (`scripts/neve_anfiteatro/cicatriz_e_lago.py`, saídas em `data/processed/cicatriz_lago/`):
* Sentinel-2 L2A, na mesma órbita (passagem das ~04:47 UTC) e na mesma época do ano: 13 e 18/10/2025 (antes) contra 13 e 18/10/2026 (depois). Iluminação e neve sazonal são as mesmas.
* O par de 2025 entre si dá o ruído de cada teste.
* A cicatriz de referência é a linha de campo da Fig. 2 de Adhikari et al.

**Resultados:**

1. **A geleira acima da cicatriz quase não mudou.**
   * A até 2 km da cicatriz, a área que era neve/gelo nas duas cenas de antes e não é nas duas de depois soma **14 ha**. O ruído do par de 2025 é de 27 ha, então a perda não se distingue dele.
   * A maior mancha contínua de perda tem 2,4 ha, em 28,293 N / 85,529 E, sobre a cicatriz.
   * A observação do pesquisador se confirma. A massa que rompeu era sobretudo rocha (é também o que o artigo diz), e a geleira por cima ficou.
   * Na cena de antes (out/2025) já havia, abaixo da cicatriz, um corredor de rocha exposta de ~2 km, uma trilha antiga de avalanche ou detritos.
2. **O depósito é grande e está no vale, não no rio.**
   * Solo exposto ou detrito novo sobre o que era vegetação nas duas cenas de antes: **511 ha (5,1 km²)** em manchas de 5 ha ou mais. A maior mancha contínua tem 218 ha. O mesmo teste no par de 2025 dá **0 ha**.
   * O depósito sai do pé da cicatriz para noroeste, ~6 km até o Lhende Khola, e segue o vale para oeste além da borda do recorte (85,45 E).
   * Os 5,1 km² não contam a parte alta do corredor, que já era rocha antes. A área real é maior.
3. **O volume depende da espessura, que o Sentinel-2 não mede:**

   | Espessura média do depósito | Volume sobre 5,1 km² |
   | ---: | ---: |
   | 2 m | ~10 M m³ |
   | 5 m | ~26 M m³ |
   | 10 m | ~51 M m³ |
   | 20 m | ~100 M m³ |

   * **Escalas empíricas da área do depósito** (Griswold & Iverson 2008, área planimétrica B = c·V^(2/3)): 5,1 km² correspondem a **~4 M m³ se o fluxo foi um fluxo de detritos molhado** (c = 200) e a ~130 M m³ só se foi uma avalanche de rocha seca (c = 20). O que desceu foi uma enxurrada com muita água, o que favorece o primeiro caso.
   * **Escala área–volume da fonte** (Larsen et al. 2010, rocha):
     * 0,28 km² (mancha do radar) dá ~4 M m³; para chegar a 10⁸ m³ seriam ~350 m de profundidade média;
     * ~1,2 km² (o maior que as descrições permitem: ~2 km por ~600 m) dá ~30 M m³.
   * **Correção (21/10/2026):** numa versão anterior deste item escrevi que os 10⁸ m³ "ficam possíveis" com ~20 m de depósito. Isso é só aritmética, não evidência. A espessura é exatamente o que não foi medido.
   * **Peso das evidências:**
     * a geleira sem perda acima do ruído, a área da fonte, o cálculo de água com pouca rocha e a escala do depósito para fluxo molhado apontam todos para **~10⁷ m³ (~5–30 M m³)**;
     * os 10⁸ m³ se apoiam só na calibração de amplitude sísmica, que os próprios autores chamam de muito incerta, e só seriam compatíveis com o depósito se o fluxo tivesse sido seco;
     * para decidir é preciso um modelo de elevação pós-evento por estereoscopia (item 6).
4. **Rocha e água não andaram juntas.**
   * A rocha ficou, em grande parte, no depósito de ~6 km entre a cicatriz e o Lhende Khola.
   * O que desceu o Bhote Koshi e o Trishuli foi sobretudo água com sedimento.
   * Isso é compatível com o cálculo de água do repositório, que não continha tanta rocha. Os dois números (10⁷–10⁸ m³ de rocha parada e ~10⁷ m³ de água que passou por Rasuwagadhi) não se contradizem.
5. **Não há lago visível no ponto do segundo deslizamento.**
   * Teste de água estrito: NDWI > 0,15, NIR baixo, SWIR1 < 0,04 e SWIR2 < 0,03, para não confundir com sombra de relevo.
   * Ele dá **0 ha de água** a até 1,5 km do ponto do us7000tc90 em todas as cenas utilizáveis depois do evento: 08/09 (34% de nuvem no local), 28/09, 03/10, 13/10 e 18/10.
   * No vale do Lhende Khola inteiro (28,30–28,36 N, 85,45–85,52 E), o máximo é ≤ 0,24 ha, igual ao de antes.
   * As cenas de 14 e 24/08 são anteriores ao evento, e a de 03/09 é 100% nuvem. Entre 26/08 e 08/09 não há cena óptica utilizável.
   * O ponto do us7000tc90 fica junto à ponta inferior do depósito, onde ele encontra o Lhende Khola. Se houve barragem e lago, eles se esvaziaram antes de 08/09.
   * O Sentinel-1, que vê através de nuvem, pode testar a janela de 26/08 a 08/09. Feito no item 7.

6. **ASTER: o modelo de elevação pós-evento existe, mas está sobre nuvem** (`scripts/neve_anfiteatro/aster_dh.py`, `data/processed/cicatriz_lago/aster_dh.json`).
   * O LP DAAC tem modelos AST14DEM (30 m) de 27/05, 16/06 e 11/07/2026 (antes) e de **30/08/2026** (quatro dias depois). Não há aquisição ASTER posterior até 21/10.
   * O de 30/08 cobre todo o depósito, mas fica em média **4.458 m acima do terreno** do GLO-30. Em nenhum pixel do depósito a diferença é menor que 50 m. É o topo das nuvens da monção (~7,6 km), não o chão. As cenas tinham 41–53% de nuvem, e sobre o sítio ela era total.
   * O de 16/06, de controle, alinhado ao GLO-30 (deslocamento de −60/+30 m), dá no depósito **mediana de −1,5 m** e dispersão de 12–20 m. Esse é o ruído do método: sem evento, nada muda. O de 11/07 não cobre a área.
   * **Resultado:** o ASTER não mede a profundidade da cicatriz nem a espessura do depósito.
   * **ICESat-2 (06/12/2026): nenhuma passagem depois do evento cruza a cicatriz ou o depósito** (`scripts/polares/icesat2_baixar.py`, `scripts/polares/icesat2_trilhas.py`, `data/processed/icesat2/icesat2_trilhas.{json,txt,png}`).
     * **Dados:** foram baixados do NSIDC ATL06, ATL08 (jun/2025 a set/2026, 21 + 21 grânulos) e dois ATL03, com 6,0 GB em `data/raw/icesat2/`. A busca espacial do CMR perdeu os grânulos de 13/08 e 29/08/2026, que só aparecem na busca pelo nome da trilha. O script faz as duas buscas.
     * **Passagens depois do evento:**
       * **29/08/2026, 04:27 UTC, trilha 1163:** com o apontamento lateral, o feixe mais próximo passa **28,5 km a oeste de A**.
       * **11/09/2026, 15:47 UTC, trilha 1369:** passa **15,7 km a leste de A**.
       * Nenhuma tem segmento na caixa de 28,15–28,40 N / 85,40–85,65 E.
     * **A última passagem antes do evento que cruza o vale** é a de 13/08/2026 (trilha 0927), cujo trilho de referência passa a ~1 km de C. Ela estava sob nuvem: o ATL06 não tem segmento na caixa, e o ATL03 tem só 5 fótons de sinal alto a ~5 km de A.
     * **Linha de base sobre o depósito, antes do evento:**
       * Trilha 0927 em 14/05/2026, feixes gt3l/gt3r, a ~0,9 km de C: 22 e 13 segmentos de 40 m no depósito, com ATL06 − GLO-30 de −5,1 e −11,7 m (NMAD ~1 m). No terreno estável do mesmo feixe, o valor é de −5,3 m (NMAD 14–16 m).
       * Trilha 1163 em 29/11/2025, gt1l: 4 segmentos no depósito, com +0,2 m.
       * O mapa do Sentinel-2 marca como depósito trechos que já eram vale antes. Por isso esses números são a superfície de antes, a comparar com uma passagem posterior no mesmo trilho.
     * **Próximas oportunidades:**
       * A trilha 0927 cruza o vale de C na mesma posição em fev, mai e ago/2026 (~85,49 E). A passagem do ciclo 33 (~12/11/2026) deve repetir essa posição, mas ainda não está no CMR.
       * Pelo ciclo de 91 dias, a 0218 (~27/09) e a 1163 (~27/11) também passam, mas nenhuma das duas está publicada. A 1163 do ciclo 32 já foi apontada para fora.
     * GEDI: continua valendo a verificação anterior, sem passagem cruzando a área entre julho e outubro de 2026. Não foi refeita aqui.
   * Para medir o volume falta um par estéreo pós-evento sem nuvem. As opções são todas por solicitação: Pléiades, WorldView ou SkySat (comerciais), ou um modelo TanDEM-X (DLR).
7. **Sentinel-1: nenhum lago acima de ~1 ha no ponto do segundo deslizamento a partir de 28/08** (`scripts/neve_anfiteatro/s1_lago.py`, `data/processed/cicatriz_lago/s1_lago.json`).
   * Teste: VV antes > −15 dB, para descartar sombra de relevo e água antiga; VV depois < −18 dB; queda > 5 dB na mesma órbita. Três órbitas, com o par de antes do evento como ruído.

   | Órbita | Par | "Água nova" a até 2 km do tc90 | Maior mancha contínua |
   | :--- | :--- | ---: | ---: |
   | 121 | 07/08 → 19/08 (ruído) | 0,20 ha | 0,04 ha |
   | 121 | 19/08 → 31/08 | 0,36 ha | 0,08 ha |
   | 121 | 19/08 → 12/09 | 0,48 ha | 0,24 ha |
   | 19 | 12/08 → 24/08 (ruído) | 0,08 ha | 0,04 ha |
   | 19 | 24/08 → 05/09 | 0,88 ha | 0,48 ha |
   | 19 | 24/08 → 17/09 | 1,16 ha | 0,72 ha |
   | 85 | 04/08 → 16/08 (ruído) | 0,20 ha | 0,04 ha |
   | 85 | 16/08 → **28/08** | 2,00 ha | 0,60 ha |
   | 85 | 16/08 → 09/09 | 1,52 ha | 0,28 ha |

   * Há um pouco mais de "água nova" que no ruído, mas espalhada em pixels soltos, com a maior mancha abaixo de 1 ha. O mesmo padrão aparece na neve alta ao sul, onde é neve molhada, não lago.
   * A primeira passagem é de 28/08 às 12:21 UTC, ~2,3 dias depois do segundo deslizamento. **Se houve barragem e lago no Lhende Khola, eles tinham menos de ~1 ha ou já se tinham esvaziado** nesse prazo. Um lago de 1 ha com 5–10 m de profundidade guardaria só ~0,05–0,1 M m³.
   * Limite: num vale estreito e íngreme, a geometria do radar (sombra e inversão de relevo) pode esconder uma faixa de água estreita.
   * O "lago temporário" do texto do USGS continua sem nenhuma confirmação independente.

---

## 7. Leitura integrada: a hipótese, os dois colapsos de nuvem e os dois deslizamentos

Figura: `data/processed/linha_do_tempo/linha_do_tempo.png` (`scripts/himawari/linha_do_tempo_fig.py`).

**Dois colapsos de nuvem, que não são a mesma coisa:**

| | O quê | Quando (UTC) | Medida |
| :--- | :--- | :--- | :--- |
| **2a** | Colapso da **convecção profunda perto do sítio** | **22:00 → 01:00**; antes dele há um mínimo às 20:00–20:30 | Área de topos < 213 K a até 150 km: ~5.900 km² (22:00) → 2.900 (23:00) → 900 (00:00) → 330 (01:00) → 0 (01:30) |
| **2b** | Descida do **topo da nuvem que estava sobre o anfiteatro** | **00:00 → 01:20** | Tb com paralaxe invertida: ~222 K (00:00, ~12 km) → 235 K (00:30) → 262 K (01:00) → 273 K (01:20, terreno) |

O 2a é o que se vê nas imagens regionais, como a que o pesquisador anotou. O 2b é o que acontece exatamente sobre a fonte e vem logo depois do 2a.

**Com o FY-2H e o Himawari juntos** (§ 0, item 2, 05/12), a fase mais rápida do 2b sobre a fonte é **00:32–00:52**: +19 K em 20 min, com a textura do topo no máximo da noite às 00:42.
* Houve um episódio menor e parecido às 22:22–22:42.
* A bigorna já era semitransparente desde 21:30 e mais fina sobre o maciço que em volta.
* Nenhum topo furou a camada seca.

**Fases da hipótese contra a observação:**

| Fase da hipótese | O que se observa | Encaixe |
| :--- | :--- | :--- |
| 1. Reservatório sem chuva (anti-varredura) | Nuvem espessa sobre o sítio de ~17:30 a 00:00 (218–240 K), com ~5 mm de chuva na célula do IMERG até o colapso | **Compatível.** O satélite não mede a água líquida embaixo do topo de gelo. |
| 2. Nucleação secundária, calor latente e colapso da nuvem | 2a (22–01 UTC) e 2b (00:00–01:20) | **Compatível no tempo e no lugar.** O 2b é sobre o próprio anfiteatro. Nenhuma observação mede nucleação ou calor latente; é isso que os modelos C e D testam. |
| 3. Massa densa entregue ao anfiteatro durante o colapso | Depois de 01:20, nada mais frio que o terreno sobre o sítio | **Não excluída.** Uma massa perto de 0 °C dentro do anfiteatro é invisível no infravermelho. **Não confirmada:** a geleira não mostra perda nem ganho acima do ruído (Sentinel-2, out/2025 × out/2026). |
| 4. Ruptura | Precursor ML 2,5 às 02:35:12 (~10 km SSE); ruptura às 02:52:16 | **Exige uma espera:** ~1,5 h depois do 2b e 3–5 h depois do 2a. A hipótese precisa explicar o que acontece nesse intervalo. Os pequenos eventos sísmicos "nas horas anteriores" (Adhikari et al.) são a única pista instrumental dele, mas os horários não foram publicados. |
| 5. Segundo deslizamento | 05:59–06:00 UTC, 7 km NNW, ~10 vezes menor, na ponta do depósito junto ao Lhende Khola; nenhum lago acima de ~1 ha | **Uma nuvem fina de gelo, não um reservatório.** O Himawari e o FY-2H, analisados até 06:10 (§ 0, item 5), mostram uma nuvem local que nasce sobre A e C às 05:10, com topo aparente de 237–240 K, e se desfaz às 05:50. É semitransparente: o FY-2H, quase de cima, vê 269–276 K. A r39 e o diagrama T–re dão gelo, e a estereoscopia dá ~9 km. Não é cumulonimbo e não tem massa para entregar ao chão. Os cúmulos em volta têm água super-resfriada até −10/−25 °C, mas a manhã de 25/08 mostra o mesmo. O mais simples continua sendo um rearranjo do depósito e das margens já desestabilizadas. |

**O que o quadro diz:**
1. A ordem dos fatos é a que a hipótese pede: reservatório, colapso da nuvem sobre a fonte e, depois, a ruptura.
2. O ponto fraco é o intervalo: 1,5 h entre o fim do colapso sobre o sítio e a ruptura, e 3–5 h se a referência for o colapso regional. A hipótese precisa dizer o que segura a massa ou a encosta nesse tempo e o que a solta às 02:52.
3. O segundo deslizamento vem 10–50 min depois de uma nuvem fina de gelo que nasceu e se desfez sobre o maciço. A coincidência no tempo e no lugar existe, mas a nuvem não tem massa nem água líquida para pesar no chão. Por enquanto não há vínculo físico entre ela e C.

**Testes que faltam:**
* Os horários e locais dos pequenos eventos sísmicos das horas anteriores (pedir ao NEMRC). Interessa sobretudo se algum caiu entre 22:00 e 01:20.
* ~~O Himawari de 03:30 a 06:30: houve nuvem ou convecção sobre a fonte antes do segundo deslizamento?~~ Feito em 01–05/12: houve uma nuvem fina de gelo, sem convecção profunda (§ 0, item 5).
* ~~O diagrama T–re da tarde de 25/08 (06:00–12:30 UTC)~~ Feito em 05/12, junto com 24/08 e com dez manhãs de referência (§ 0, item 2). De dia houve pouca nuvem fria sobre o maciço, e nada fora do comum. A convecção da véspera é noturna (17:30–21:40) e fica fora do alcance da técnica.
* ~~Refazer o B03 e o B05 das encostas altas com as dez manhãs~~ Feito em 05/12 (`TESTES_PONTO_DRONE_COLAPSO_NUVEM.md`, § 3d): o B05 é normal; sobra só uma faixa fraca mais clara no B03 da crista.
* As rodadas WRF C e D: o modelo produz o colapso 2b, e com que massa e fase?
* Amostragem mais fina do colapso (00:00–01:20), para um evento de menos de 5 min:
  * **FY-2H a cada 15 min.** Na época de chuvas os FY-2 costumam fazer varreduras extras. O pedido ao NSMC só listou :00 e :30. Se existirem `FY2H_FDI_ALL_NOM_20260826_0015`, `_0045` etc., o intervalo cai para no máximo ~6 min. Quem confere é o pesquisador, no portal.
  * **FY-4B e FY-4C** (situação levantada em 05/12):
    * **O AGRI do FY-4B parou em 30/07/2026, às 02:15 UTC**, segundo o WMO OSCAR (informação também trazida pelo pesquisador). O satélite segue operacional.
    * **O GHI do FY-4B** é um imageador rápido de 7 canais. Varre regiões de 2.000 × 2.000 km a cada 1 min, com 250 m no visível e infravermelho em 10,3–12,5 µm. À noite só o infravermelho serve.
      * Depois do desastre, o NSMC fez "observação intensificada" do FY-4B sobre Gyirong e enviou ao Nepal produtos de varredura rápida de 250 m e 1 min.
      * As matérias (Xinhua, Global Times e outras, 5–9/09) dizem que isso começou "logo após o desastre", sem hora.
      * Falta saber se o GHI cobria o Tibete na noite de 25–26/08 antes do evento. Isso só se vê no portal do NSMC, com o login do pesquisador.
    * **O FY-4C foi lançado em 26/12/2025 e fica a 133° E**, em comissionamento segundo o OSCAR de 12/10/2026.
      * Carrega um novo detector de raios (LMI; a imprensa fala em 500 quadros por segundo) e um AGRI de 19 canais, com imagem a cada 10 min, reduzível a 5.
      * O LMI do FY-4C foi usado nos boletins ao Nepal depois do desastre, a pedido do lado nepalês. Isso sugere que a área do evento está no campo dele.
      * A 133° E, o FY-4C vê a fonte com zênite de ~60°, parecido com o Himawari, mas em outros instantes de varredura.
    * **Dados a pedir ao NSMC, de 25/08 18:00 a 26/08 03:00 UTC, sobre 27–30 N e 84–87 E:**
      * os raios do LMI do FY-4C (eventos, grupos e flashes). Para a hipótese Jz, a ausência de raios sobre a fonte durante o colapso é tão informativa quanto a presença;
      * as imagens do AGRI do FY-4C;
      * as do GHI do FY-4B, se a região cobria o Tibete.
    * **A Carta 06 foi refeita em 05/12** (`docs/solicitacoes_institucionais/CARTA_06_NSMC_CMA_FY4C_LMI.md`; antes pedia o LMI do FY-4A). Pede o LMI e o AGRI do FY-4C, o GHI do FY-4B, as imagens de :15/:45 do FY-2H e o MERSI-LL do FY-3E, com a lista do que procurar no portal do NSMC.

---

## 8. "Dois terremotos", barulhos e relâmpagos

**Não foram dois terremotos.**
* Os dois sinais do USGS (02:52:10 e 06:00:35 UTC) estão classificados como **deslizamento** (`landslide`). O "M4,4 earthquake" foi a classificação preliminar, depois corrigida.
* O CENC chama o principal de "崩塌型地震", sismo do tipo colapso. O GFZ também o classifica como deslizamento.
* O único evento que poderia ser tectônico é o **precursor ML 2,5 das 02:35:12** (~9 km de profundidade, mal resolvida). Mesmo para ele, Adhikari et al. acham mais provável um tremor raso de deslizamento, porque se repetiu nos dias anteriores perto da fonte.

**Barulhos: compatíveis com o que se sabe, mas quase sem fonte verificável.**
* **Estrondo às 08:37 NPT (02:52 UTC):** é o próprio deslizamento. Na fonte verificável, um fotógrafo (CNN, "10:30 local", fuso ambíguo) ouviu a geleira cair e pensou que fosse exercício militar.
* **"Rugido maciço" no rompimento:** aparece no IRDR (via ADRC), atribuído a moradores, às 08:30–08:37 NPT.
* **Rugido contínuo por dezenas de minutos:** é o que se espera da cheia de detritos. O sinal sísmico da cheia durou mais de 2 h (Adhikari et al.).
* **Os depoimentos citados em `levantamento_relatos_som_descargas_eletricas.md`** (aspas de guardas, operadores e moradores, com horários) **não têm fonte localizável.** A busca nas notícias e nos boletins oficiais não achou nenhum deles. Não devem ser usados como observação.
* **Os relatos reais, com fonte, estão em `CATALOGO_RELATOS_EVENTO_26AGO2026.md`.** Mais de 25 testemunhas em Timure, Syabrubesi, no porto de Kyirong e em mirantes do lado tibetano. O que dizem:
  * tremor seguido da cheia em Timure;
  * nenhuma chuva no Nepal, mas **nevoeiro e névoa sobre o maciço** no lado tibetano;
  * sons "como trovão" na hora do colapso;
  * **nenhum relato de relâmpago ou de luz azul**.

**Relâmpagos: o satélite os torna improváveis justamente na hora que o relatório indica.**
* O relatório do repositório põe "trovões contínuos e relâmpagos frequentes nas cristas" entre 07:15 e 08:15 NPT (01:30–02:30 UTC).
* Nessa hora, porém, não há topo de nuvem mais frio que ~263 K (−10 °C) a até 30 km do sítio, nem nenhum abaixo de 213 K a até 150 km (§ 7 e GEOESTACIONARIO § 6).
* Relâmpago exige separação de carga em nuvem de fase mista, com graupel e ascendentes que passam bem de −10 °C, ou seja, topos muito mais frios. Com topos a −10 °C ou mais quentes, relâmpagos frequentes são muito improváveis.
* Relâmpagos são plausíveis **antes, entre ~18:00 e 00:00 UTC** (23:45–05:45 NPT), quando o sítio estava sob topos de 218–235 K e havia convecção profunda a até 150 km. Mas nenhuma fonte verificável os relata.
* Os "clarões azuis" às 09:24–09:35 NPT na UHE Rasuwagadhi seriam **arcos elétricos** das linhas de 132/220 kV arrancadas pela cheia, não relâmpagos. É plausível, mas não achamos fonte primária.

**Como verificar:**
* Rede de detecção de descargas: WWLLN (acadêmica, por solicitação), Blitzortung (comunitária) e o imageador de relâmpagos do FY-4C (LMI; carta em `docs/solicitacoes_institucionais/CARTA_06_NSMC_CMA_FY4C_LMI.md`).
* Fica a pergunta: houve descargas a até 50 km da fonte entre 17:00 e 03:00 UTC?

---

## 9. Hipótese revisada: a massa se forma no alto, escorrega e então tudo colapsa (22/10/2026)

**O que motivou a revisão:** o pesquisador assistiu ao vídeo do drone de 黑沐, que mostra o maciço no instante do colapso (catálogo de relatos, § 1). Ele viu duas coisas:
* neve escorrendo do ponto mais alto;
* algo colapsando naquele momento.

**A hipótese revisada:** o evento de granizo/gelo concentrado aconteceu **mais alto**, nas encostas superiores do anfiteatro e do maciço (6–7 km). A massa escorregou até a zona da ruptura (~4.000–5.140 m, a cicatriz do Tsangbu Ri) e só então tudo colapsou.

**O que ela resolve:**
1. **A posição.** O anfiteatro sobe até ~7.200 m, e a cicatriz fica abaixo, a nordeste da saída dele. Uma massa descendo do alto liga as duas coisas.
2. **A espera de ~1,5 h** entre a descida do topo da nuvem sobre o sítio (00:30–01:30 UTC) e a ruptura (02:52:16). Escorregar e carregar a encosta leva tempo. Isso combina com:
   * os "vários eventos nas horas anteriores" (Adhikari et al.);
   * o precursor ML 2,5 às 02:35:12;
   * os estrondos graves que Ziha ouviu antes do estalo.
3. **A geleira pouco mudada.** Uma massa que chega por cima e sai com a ruptura deixa pouca mudança líquida.

**Que questões ela abre:**
1. **A ordem no vídeo.** O vídeo tem hora gravada de 10:53 BJT (02:53 UTC), ~40 s depois do início sísmico. A neve que escorre do alto pode ser a frente da própria ruptura e a sua nuvem de pó. A hipótese pede que ela tenha escorrido antes. O arquivo original, com a hora de cada quadro, decide (pedido em andamento).
2. **O satélite não mostra rastro claro no alto:**

   | Comparação | Faixa | Resultado |
   | :--- | :--- | :--- |
   | out/2025 × out/2026 | acima de 5.500 m | nenhuma mudança de neve/gelo acima do ruído (0–1 ha) |
   | 24/08 × 28/09/2026 | abaixo de 6 km | 200–500 ha de "rocha → neve": **nevou muito em setembro** e qualquer rastro ficou coberto |
   | 24/08 × 08/09/2026 (13 dias depois; quase toda nublada) | 6.500–7.300 m (63% visível) | **5,6 ha de neve/gelo → rocha**, contra 0 no ruído (19/08 × 03/09/2025) |
   | Himawari 3,9 µm (r39), 26/08 01:00–02:30 × dez manhãs (20–25 e 27–30/08), mesmos pixels e horários (05/12) | acima de 5 km e bacia do drone (pixel de 2 km) | r39 de 26/08 **dentro do normal** (7ª–8ª de 11). B03 e B05 com as mesmas manhãs (`TESTES_PONTO_DRONE`, § 3d): B05 normal; no B03, só uma faixa fraca mais clara na crista acima de ~6 km; bacia do drone com o NDSI mais baixo das 11 manhãs, sem sinal de gelo novo. Gelo novo baixaria a r39, e gotas a subiriam: nada fora do comum. Tb de 26/08 é a mais alta das 11 manhãs (+1 a +5 K sobre a 2ª), provavelmente pela noite nublada. Sem salto antes de 02:52 (§ 0, item 2) |

   Os pixels de 08/09 ficam na borda de nuvens e podem ser sombra ou borda que a máscara não pegou. **O resultado é inconclusivo.** Script `scripts/neve_anfiteatro/neve_alta_massico.py`; saídas `data/processed/cicatriz_lago/neve_alta*.json` e `.png`.
3. **A pergunta aos modelos muda.** Não é mais "quanta água ficou suspensa sobre o anfiteatro", e sim **"quanto granizo, graupel e neve se acumularam no chão das encostas altas (6–7 km) durante a noite"**.
   * O WRF guarda isso em `SNOWNC`, `GRAUPELNC` e `HAILNC`, nos `wrfout` das rodadas A–D, que ficaram no vlab.
   * O pedido vai ao vlab depois do pós-processamento de D.
4. **A chuva medida perto não ajuda a hipótese:** Kyanjin (3.850 m, no vale do Langtang) teve ~1 mm nas 24 h até 08:45 de 26/08, e o IMERG ~5 mm na célula.
   * Isso não exclui acumulação no alto da face norte, que fica do outro lado da crista.
   * Mas ela teria de vir de nuvem local sobre o maciço, e o Himawari a mostra até ~00:30.

**Testes que faltam:**
* o vídeo quadro a quadro (o que se move primeiro, de onde, e quanto antes de 02:52:16);
* o Sentinel-1, que vê através de nuvem, nas encostas altas, entre 24/08 e 05/09;
* os acumulados de neve, graupel e granizo no solo, no WRF, nas encostas altas.

**Arquivos de trabalho das buscas** (fora do repositório, no scratchpad da sessão): respostas brutas dos catálogos em `scratchpad\seis\`; textos do ADRC e do NDRRMA em `scratchpad\adrc\` e `scratchpad\ndrrma\`.
