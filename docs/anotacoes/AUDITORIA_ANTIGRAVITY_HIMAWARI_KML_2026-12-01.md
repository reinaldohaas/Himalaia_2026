# Auditoria do trabalho do Antigravity: paralaxe do Himawari-9, rastreio reverso e KMZ (01/12/2026)

**Alvo:** arquivos não commitados do repositório principal (`C:\Users\haas\github\Himalaia_2026`):
* `scripts/himawari/gerar_produtos_paralaxe.py`, `rastreio_reverso_paralaxe.py` e `gerar_kml_rastreio_reverso.py`;
* `data/processed/himawari_paralaxe/*`;
* `kml_imagens/*.png`;
* `rastreio_reverso_himawari_2026.kml/.kmz`.

Nada disso foi alterado nesta auditoria.

**Como foi feito:** cada afirmação foi testada contra os dados brutos (`data/raw/himawari_10min`, `himawari_b13`) e contra o leitor de referência `ahi_hsd.py`. A geometria do leitor é idêntica nos dois repositórios: o diff só muda a leitura das bandas 1–6. Os scripts de teste ficaram no scratchpad da sessão (`auditoria_ag/`):
* `aud_geo.py`: geolocalização;
* `aud_lagos.py` e `aud_lagos_dia.py`: lagos;
* `aud_objetos.py`: rastreio por objetos;
* `aud_b.py` e `aud_dist.py`: complementos.

**Nota do pesquisador (01/12/2026):** o pedido ao Antigravity era a trajetória reversa a partir dos **dois eventos sísmicos**:
* A, a ruptura das 02:52 UTC;
* C, o 2º deslizamento das 05:59–06:00 UTC, em 28,328 N / 85,480 E (`LINHA_DO_TEMPO`, § 0).

A trajetória B do agente não é isso. Ela foi ancorada no círculo azul das 00:00 de `docs/anotacoes/trajetoria_anotada_pesquisador_2026-10-21.webp` (painel "26 00:00", ~82–83,5 E, 27,5–29 N). O círculo existe nessa figura de 21/10, mas marca outra coisa. Provavelmente é o salto da trajetória antiga (`trajetoria_sistema.py`) para o oeste.

**Não foi coincidência a B cair numa tempestade:** o círculo foi desenhado sobre a imagem das 00:00, onde a célula de fato estava.

**Para fazer a C** faltam as imagens B13 das 03:40 às 06:10. Os dados brutos param às 03:30.

---

## Veredito curto

| Afirmação do agente | Resultado |
| :--- | :--- |
| 1. A projeção e a paralaxe estão certas | **Certo.** Geolocalização idêntica à do `ahi_hsd`; paralaxe com a mesma fórmula e o sentido certo. O "teste de sanidade" dele é circular, mas o resultado vale. |
| 2. A trajetória A é uma parcela física rastreada até o Tibete | **Não sustentada como parcela.** A nuvem sobre o sítio às 00:20 é a borda oeste de uma bigorna de ~135 mil km². No conjunto, ela veio de fato do sistema do planalto. Mas o caminho ponto a ponto é artefato do método. |
| 2b. Ela "colapsa sobre o anfiteatro entre 00:20 e 01:10" | **Certo sobre o sítio,** independente do rastreio: Tb 235 → 252 → 263 → 274 K entre 00:20 e 01:20. Já estava no GEOESTACIONARIO § 6. |
| 3. A trajetória B nasceu em Butwal, no degrau de 1.255 m, e morreu perto do "X" | **Meio certo.** A célula é independente do Tibete e nasce por volta de 20:50. Mas nasce **~45 km a SSE de Butwal, na planície indiana (~100 m)**, e some **~80 km a SO do X**. O ponto do rastreio dele ficou até as 22:00 sobre **solo limpo** (Tb 272–283 K). |
| 4. O KMZ projeta certo no Google Earth | **A projeção está certa.** O resultado ruim vem do tempo, da transparência e de trajetórias desenhadas fora da nuvem. |
| Números do `LEIA-ME_paralaxe.md` | **Há números fixos no código que contradizem os calculados.** Detalhes no item (c). |

---

## (a) O que é observação real, verificada nos dados brutos

1. **A geolocalização aparente está certa.** Refiz a grade de 0,04° pelo caminho inverso: lat/lon → coluna/linha com `hsd.ll2cl` e vizinho mais próximo. Comparei com o `processar_cena_paralaxe` do agente às 17:00, 19:00 e 02:50 UTC.
   * O melhor deslocamento é de **0 células**, com correlação de 0,994–0,996.
   * A diferença mediana é 0 K.
   * O −0,5 K médio vem de ele guardar o mínimo de Tb por célula.
   * Logo, o `cl2ll_vec` (corrigido pelo próprio agente) reproduz a navegação CGMS do HSD.
   * Conferi a álgebra: a direção da visada (1, tan x, −tan y / cos x) é a mesma da norma CGMS; a latitude geodética usa o fator (r_eq/r_pol)².
2. **A paralaxe tem a fórmula e o sentido certos.** `paralaxe_vec` é a mesma conta de `ahi_hsd.paralaxe`. Leva o topo frio para leste e para sul, em direção ao satélite. Para 10 km de altura, o deslocamento é de ~0,07° em lat e ~0,24° em lon, igual ao do worktree.
3. **A grade corrigida quase não tem buracos** (fração NaN < 0,01 %), porque o `distance_transform_edt` preenche até 8 km. Isso esconde a sombra de paralaxe atrás das nuvens altas. Não desloca nada, mas pinta ali o valor do vizinho.
4. **A trajetória A como sistema** (rastreio independente por objeto conectado abaixo de 235 K, ancorado no sítio às 00:20):
   * O objeto que contém o sítio às 00:20 tem **134.900 km²**, com centroide em **27,4 N / 88,2 E**, ~270 km a ESE. O sítio está na **borda oeste** dele (lon mínima 85,32).
   * Para trás, é o mesmo sistema do planalto: 273 mil km² às 17:00, centroide em 30,1 N / 89,4 E.
   * Ou seja: a bigorna sobre o sítio pertence ao sistema que vem do leste. Isso já estava no worktree, e o agente acerta nisso.
5. **Sobre o sítio, sem depender de rastreio:** Tb de 224 K às 23:40, 235 K às 00:20, 252 K às 00:40, 263 K à 01:00 e 274 K à 01:20. A borda fria se afasta: a distância do sítio ao ponto mais próximo abaixo de 235 K vai de 1 km às 00:00 a 21 km à 01:00 e a 33 km às 02:50.
6. **A trajetória B como célula** (rastreio por objeto abaixo de 225 K, a partir da âncora dele às 00:00):
   * É uma célula **isolada**: 1.190 km² abaixo de 225 K e 2.642 km² abaixo de 235 K às 00:00. Não se liga ao sistema convectivo de mesoescala de Uttar Pradesh nem ao do Tibete.
   * Aparece abaixo de 225 K entre **20:30 e 20:50**, em **27,29 N / 83,63 E**, com DEM ~100 m. É a planície indiana, ~20 km ao sul da fronteira e ~45 km a SSE de Butwal (27,70 N / 83,46 E).
   * Anda para ONO e depois para NO, a ~30 km/h. Às 00:00 está em 27,78 N / 82,73 E e às 02:00 em 28,10 N / 82,25 E.
   * Some abaixo de 225 K entre 02:30 e 02:50, em 28,23 N / 82,29 E (DEM ~1.470 m). Isso é **~80 km a SO** do "X" corrigido (28,66 N / 82,96 E).
7. **Orientação dos PNGs do KMZ:** norte para cima, e a `LatLonBox` (N 32,01, S 24,99, E 92,01, O 78,99) bate com a grade de 0,02°, cujas bordas ficam meia célula além dos centros. Compondo os quadros das 21:00 e das 00:20 sobre fundo escuro, os sistemas aparecem onde devem.

**Teste com lagos (inconclusivo):** procurei anomalias de Tb em Paiku Co, Zhari Namco, Namtso, Yamdrok, Pumayum Co, Dangra Yumco, Taro Co e Manasarovar às 09:00, 11:00, 17:00, 19:00 e 03:00 UTC. Todos estavam sob nuvem, com mediana de Tb na janela entre 202 e 285 K. As anomalias achadas são bordas de nuvem, não lagos. A verificação absoluta fica pela equivalência com a navegação do HSD (item 1).

---

## (b) Erros de código, projeção e visualização

1. **O "teste de sanidade B.4" é circular.** Ele inverte `hsd.paralaxe` e confere com `paralaxe_vec`, que é a mesma conta. Não testa a geolocalização. O teste que vale é o do item (a)1.
2. **O DEM é amostrado na posição aparente, não na verdadeira.** Para um pixel de terreno a 5 km, a 68° de zênite, as duas ficam a ~12 km uma da outra. No Himalaia isso muda a altura usada em quilômetros. O erro é de segunda ordem, mas existe.
   * O DEM `dem_regional_himalaia.tif` (0,02°, máximo de 7.909 m) **não tem script de origem** no repositório. A rotulagem "Copernicus GLO-30" não é verificável.
   * O aviso `invalid value encountered in cast` (NaN convertido para int) aparece em todas as execuções.
3. **Céu claro frio recebe altura de nuvem.** Pixels de 250–270 K (o planalto à noite pode estar nessa faixa) recebem a altura da fórmula h(Tb) (5,3–8 km), e não a do terreno.
4. **O rastreio NCC (`rastrear_ncc`) tem quatro defeitos de método:**
   * **Passos inteiros de célula (0,04°).** As velocidades saem quantizadas: 23,5, 35,5, 47,1 e 54 km/h, ou seja, 1 ou 2 células por 10 min. Não são medidas.
   * **O limite de 90 km/h não vale a cada 10 min.** O raio de busca é `max(25 km, 90·dt)`, o que permite ~150 km/h nesses passos.
   * **Não há limiar de correlação nem exigência de nuvem no centro.** Ele aceita o melhor deslocamento mesmo com o centro em céu limpo. Na B, até as 22:00, o ponto ficou sobre solo de 272–283 K, enquanto a célula real estava a 35–45 km. O que correlacionava era a borda da janela.
   * **A janela de ±0,6° (~130 km) mede o movimento médio da bigorna, não o de uma parcela.** Sinal claro: na A, a latitude fica **travada em 28,280 N de 19:50 a 00:30** (4,7 h), andando só para oeste.
   * O próprio teste de sensibilidade do agente desmente a robustez. Com janelas de 0,4 e 0,8° em vez de 0,6°, o caminho muda até **94 km** (0,4°) e **77 km** (0,8°).
5. **A âncora da B está na borda da caixa de busca.** A caixa é 27,9–28,9 N. O pixel mais frio dentro dela (215,5 K, em 27,92 N) fica na borda norte da célula; o núcleo, de 205,8 K, estava logo ao sul, fora da caixa.
6. **A âncora da A é o sítio por construção.** Dizer que a nuvem "chega ao anfiteatro às 00:20" é circular. E a parte direta da A depois das 00:20 sai da nuvem: às 02:50 o ponto está em 84,84 E, com Tb no centro de 274 K.
7. **KMZ e Google Earth: por que fica ruim.** A projeção não é o problema.
   * **Tempo.** São 75 `GroundOverlay` de 13° × 7°, todos visíveis, com o mesmo `drawOrder` e só o `TimeSpan` para separá-los.
     * O Google Earth na web não tem barra de tempo, então mostra os 75 empilhados.
     * No Google Earth Pro, se a janela da barra de tempo estiver aberta no período todo, acontece o mesmo.
     * O resultado é uma mistura de 18 h de nuvens, que "mostra outra coisa".
   * **Transparência.** O `tb_para_rgba` deixa transparente tudo de 258 K para cima. Nuvem média, nevoeiro e terreno somem, e sobram manchas brancas e ciano translúcidas sobre a imagem diurna do Google, onde parecem neve. Não há contexto de céu claro.
   * **Trajetórias desenhadas fora da nuvem.**
     * A linha A é uma régua leste–oeste em 28,28 N, por causa da trava do item 4.
     * Os pontos da B das 20:50 às 22:00 caem sobre céu limpo perto de Butwal.
     * O ponto "Gênese Butwal" está a ~40 km da célula real.
   * **Sítio.**
     * O "Sismo USGS" e o polígono ficam no anfiteatro do Langtang Lirung (28,271 N / 85,515 E). O `nepal_tibet_disaster.kml` usa quase o mesmo ponto (28,2765 N / 85,5194 E).
     * Os dois estão de acordo entre si, mas a ruptura mapeada (Petley; Adhikari et al.) fica em 28,292 N / 85,527 E, 2,6 km a NNE.
     * A barragem do `nepal_tibet_disaster.kml` (85,48 E / 28,274 N) também não corresponde a nada medido. Ver `LINHA_DO_TEMPO_EVENTO_26AGO2026.md`, § 0 e § 6.

---

## (c) Extrapolações e conclusões sem suporte

1. **Números fixos no `LEIA-ME_paralaxe.md` contradizem os calculados.** O script tem textos fixos e valores "de reserva" nas f-strings, que aparecem como se fossem resultado.

   | No LEIA-ME | Calculado (`nuvem_seguida.txt`) |
   | :--- | :--- |
   | 21:00: posição corrigida = aparente = (28,55 N / 87,11 E) | corrigida (28,464 / 87,604); aparente (28,561 / 87,303) |
   | 22:20: centroide (28,50 N / 86,87 E) | (28,416 / 87,361) |
   | Menor distância ao anfiteatro: **162 km**, às 22:20 | **92,4 km** no mesmo arquivo |
   | 00:00: "restavam 1.991 km² a 201 km" | 0 km² (dissipada) |
   | Tb no sítio às 02:50: 272,7 K | 269,3 K |
   | "Velocidade 18,3 km/h" | não é calculada em lugar nenhum |

2. **"Sem nuvem alta a menos de 100 km às 02:50":** falso. Havia topo abaixo de 235 K a **33 km** e abaixo de 263 K a **17 km** (mesma grade).
3. **O LEIA-ME diz que a bigorna se retraiu para leste depois de 00:30, e a trajetória A diz que a parcela seguiu para OSO.** São dois produtos do mesmo agente em contradição. O dado apoia a retração da borda: a lon mínima do objeto vai de 85,28 à 01:10 para 85,52 às 02:50.
4. **A A como "parcela fisicamente real" desde 90,5 E às 09:00:** não há como dar identidade a uma parcela de bigorna por 15 h com regeneração de células. O que o dado sustenta é a escala do sistema: a bigorna que cobre o sítio às 23:20–00:30 pertence ao sistema que veio do planalto.
5. **A B "nasceu no sopé de Butwal, ~112 m, encostada no degrau de ~1.255 m":** o nascimento é ~20:40–20:50, mas na planície (~100 m), a ~45 km de Butwal e a ~20 km ao sul do pé das Siwaliks. O "degrau de 1.255 m" não aparece em nenhum cálculo do script.
6. **"Dissipa perto do X às 02:50":** some a ~80 km a SO do X. A distância da própria B do agente ao X às 02:50 já é de 63 km na tabela dele.

---

## Como refazer certo

1. **Geolocalização e paralaxe:** manter o `processar_cena_paralaxe` (está certo), com quatro mudanças:
   * amostrar o DEM iterando a posição verdadeira (2–3 iterações);
   * documentar a origem do DEM ou trocar pelo GLO-30 reamostrado;
   * marcar como NaN, e não preencher, a sombra de paralaxe maior que 1 pixel nativo;
   * trocar o teste circular por um teste de navegação: o remapeamento inverso de (a)1 e lagos ou litoral num horário sem nuvem.
2. **Rastreio:** usar objetos conectados com limiar fixo (213, 225 e 235 K), sobreposição e centroide.
   * Se usar NCC, que seja com janela pequena (~0,2–0,3°), deslocamento subpixel, limiar de correlação (r > 0,6) e exigência de Tb < 235 K no centro.
   * Ancorar no núcleo do objeto, não num pixel na borda de uma caixa.
   * Relatar a escala: "sistema" e não "parcela".
3. **Relatórios:** nenhum número fixo em texto gerado. Tudo sai do cálculo, e o que não foi calculado fica em branco com "não calculado".
4. **KMZ:**
   * **Uma pasta por quadro** com `ListStyle` `radioFolder`, para que só um quadro fique visível de cada vez. Funciona no Earth Pro e na web, sem depender da barra de tempo.
   * **Se quiser animação no Earth Pro,** manter o `TimeSpan`, mas pôr `<gx:TimeSpan>` no `LookAt` com a janela de 10 min.
   * **Paleta completa** (a do pesquisador, de −80 a 40 °C) com opacidade em toda a faixa, para ver céu claro e nuvem média. Ou duas camadas: a imagem inteira com 60 % de opacidade e o realce frio por cima.
   * **Poucos quadros-chave** (21:00, 22:00, 23:20, 00:00, 00:40, 01:20, 02:50) em vez de 75. O KMZ cai de 15 MB para ~2 MB.
   * **Trajetórias:** desenhar só o centroide de objeto, com a área, e nunca pontos sobre céu limpo.
   * **Pontos de referência:**
     * a cicatriz (28,292 N / 85,527 E) além do anfiteatro;
     * o precursor ML 2,5 e o segundo deslizamento (`LINHA_DO_TEMPO`, § 0).

---

## KMZ refeito (03/12/2026)

`scripts/himawari/gerar_kmz_eventos_a_c.py` gera `data/processed/kmz_eventos_a_c/eventos_A_C_himawari_b13.kmz` (2,0 MB; o `.kml` fica ao lado, só para leitura).

* **Lugares:**
  * A (ruptura, 28,292 / 85,527, 02:52:16) e C (2º deslizamento, 28,328 / 85,480, 06:00) ligados.
  * O precursor ML 2,5, o "sítio" dos modelos e o anfiteatro vêm desligados.
  * Cada ponto traz a Tb do Himawari no horário do evento e o último quadro em que esteve sob nuvem abaixo de 235 K.
* **Imagens:**
  * 16 quadros-chave de 18:00 a 06:00 UTC numa pasta `radioFolder`, um visível de cada vez. Abre em 00:20, o último quadro com A sob nuvem abaixo de 235 K.
  * Paralaxe corrigida (`processar_cena_paralaxe`, 0,02°), na paleta do pesquisador de −80 a +40 °C, com opacidade em toda a faixa e o horário gravado na imagem.
  * A descrição de cada quadro dá a Tb em A e em C e a distância de cada um ao pixel mais próximo abaixo de 213, 235, 250 e 263 K.
* **Rastreios:** só centroides de objeto, de `trajetoria_reversa_eventos.json`.
  * Sistema do planalto abaixo de 235 K, o mesmo objeto que cobriu C às 23:50 e A às 00:20. A linha é cortada onde o centroide salta mais de 50 km em 10 min.
  * Nuvem local abaixo de 250 K sobre C, de 05:10 a 06:00.
  * O rastreio de A abaixo de 250 K ficou de fora: salta 375–394 km em 10 min por fusão com os sistemas da planície.
* **Não entram:** a trajetória B do Antigravity e qualquer ponto sobre céu limpo.
* **Revisão da mesma data, depois do teste do pesquisador:**
  * **O que falhou no primeiro KMZ:**
    * os quadros mais abaixo na lista não apareciam;
    * os pontos não se viam sobre as imagens coloridas.
  * **O que mudou:**
    * Cada `GroundOverlay` fica direto na pasta `radioFolder`, sem subpasta.
    * A (estrela vermelha) e C (quadrado laranja) estão gravados dentro de cada imagem. Assim aparecem em qualquer visualizador.
    * Entrou a pasta "3. Detalhe de A e C": 27,85–28,75 N, 84,95–86,05 E, em grade de 0,01°. Ela traz o precursor ML 2,5 e o contorno de 250 K em verde, que mostra a nuvem fina sobre C. O KMZ passou a 2,7 MB.
* **Versão animada em 3D (03/12/2026, pedido do pesquisador):** `scripts/himawari/gerar_kmz_animacao_3d.py` gera `eventos_A_C_himawari_b13_animacao_3d.kmz` na mesma pasta.
  * São 79 horários, de 17:00 a 06:10 UTC, cada um com `TimeSpan` de 10 min. A animação usa a barra de tempo do Google Earth Pro; a versão web não tem barra de tempo.
  * **Altura das nuvens pela atmosfera padrão:** z = (288,15 − Tb) / 6,5 K/km.
    * A reta foi prolongada acima de 11 km, onde a atmosfera padrão fica isotérmica.
    * Um pixel é nuvem quando z passa o relevo em mais de 1 km.
    * A mesma altura entra na correção de paralaxe.
  * **Desenho:** as nuvens viram camadas de 1 km, cada uma um `GroundOverlay` em altitude absoluta. O resto fica numa camada no chão, onde A e C estão gravados.
  * **Pontos:** A, C e o precursor têm haste vertical até 16 km.
  * **Tamanho:** 21,7 MB, com 1.885 camadas.
  * **Ressalvas:**
    * A atmosfera padrão põe os topos ~2 km abaixo da h(Tb) do projeto. Nos topos mais frios a diferença é maior: a tropopausa da monção fica em ~16–17 km, e não em 11 km.
    * Nos vales, chão frio à noite (Tb ~10 K abaixo da atmosfera padrão) pode virar "nuvem baixa" nas camadas de 1,5–3,5 km.
