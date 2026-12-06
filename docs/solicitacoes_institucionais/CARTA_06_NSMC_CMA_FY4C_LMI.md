# Carta 06 — NSMC / CMA: raios do FY-4C (LMI) e imagens rápidas do FY-4C, FY-4B e FY-2H

**Para:** National Satellite Meteorological Center (NSMC), China Meteorological Administration (CMA)
**Portal:** https://satellite.nsmc.org.cn
**Contato de dados:** `nsmc_service@cma.gov.cn` · `feedback@nsmc.cma.gov.cn`
**Objeto:** dados do FY-4C (LMI e AGRI), do FY-4B (GHI) e do FY-2H para a noite de 25–26 de agosto de 2026, no maciço do Langtang / Gyirong

> **Rascunho, não enviado (05/12/2026).** Esta versão substitui a carta de 21/10/2026, que pedia o LMI do FY-4A.
>
> O FY-4A saiu de serviço em 5/03/2024 e o FY-4B não carrega LMI. O pedido de raios agora é ao FY-4C. O pedido ao Nepal está na `CARTA_07_DHM_NEPAL.md`.
>
> **Atualização da tarde de 05/12:**
> * **GHI do FY-4B.** Está no portal para a conta do pesquisador: L1 regional de 2 km (`REGX`, 18–42 °N, 76–101 °E, com a fonte dentro), com 242 imagens de 21:01 a 02:57 UTC, uma a cada 1 a 4 min. O FY-4B está a 105 °E, com zênite de ~39° na fonte. Os 480 arquivos (L1 e GEO, 4,53 GB) estão no carrinho, à espera do "Place Order".
> * **FY-4C.** Não aparece na busca do portal.
> * **Pedido por e-mail.** Está como rascunho no Gmail, em resposta ao pedido de 19/11 ao NSMC. Pede o LMI e o AGRI do FY-4C, a rede chinesa de detecção de raios, o FY-2H de :15/:45 e o FY-3E. Não foi enviado.

---

## 1. O que mudou desde a versão de outubro

**FY-4C.**
* Lançado em dezembro de 2025, está a 133 °E. Em 12/10/2026 o OSCAR/WMO ainda o listava "em comissionamento".
* Carrega um LMI melhorado (detecção total de raios: nuvem-solo e intranuvem) e um AGRI de 19 canais, com disco completo a cada 10 min e regiões a cada 5 min.
* Depois do desastre, o LMI do FY-4C entrou nos boletins da CMA para o Nepal, o que indica que a área está no campo do instrumento. Mesmo assim, a carta pede a confirmação.

**FY-4B.**
* O AGRI parou em 30/07/2026, às 02:15 UTC (OSCAR). Para a noite do evento, só resta o GHI, um imageador rápido de 1 min e 250–2.000 m que varre regiões de 2.000 × 2.000 km.
* A "observação intensificada" sobre Gyirong começou depois do desastre. Não se sabe se alguma região do GHI cobria o Tibete na noite de 25–26/08.

**FY-2H.** As imagens de :00 e :30 da noite já foram baixadas do portal e analisadas. Falta saber se o portal guarda imagens intermediárias (:15 e :45) ou setores rápidos.

**O que os dados abertos já mostraram** (`LINHA_DO_TEMPO_EVENTO_26AGO2026.md`, §0, e `data/processed/colapso_fy_him/`):
* Uma bigorna fria (Tb de 220 K, topo a ~13 km) ficou sobre a fonte de 21:30 a 00:10 UTC.
* Ela teve dois episódios de aquecimento e afinamento sobre a fonte:
  * de 22:22 a 22:52, cerca de +13 K;
  * de 00:12 a 01:20, +40 K, com a fase mais rápida entre 00:32 e 00:52.
* Às 00:52 a fonte já estava mais quente que o entorno: a bigorna se abriu primeiro sobre o maciço.
* A ruptura foi às 02:52 UTC, com céu limpo.
* A amostragem disponível é de uma imagem a cada 4 a 10 min (Himawari-9, GK-2A e FY-2H). Um colapso de menos de 5 min, menor que o pixel, pode passar entre elas.

O pedido serve a duas perguntas:
1. Houve raios sobre a fonte durante o colapso? A ausência de descargas é tão informativa quanto a presença.
2. O que acontece entre as imagens de 10 min?

---

## 2. Geometria de visada para o sítio (85,52 °E; 28,28 °N)

| Satélite | Longitude | Zênite de visada no sítio | Uso |
| :--- | ---: | ---: | :--- |
| FY-2H | 79 °E | ~33° | já usado (:00 e :30) |
| **FY-4C** | **133 °E** | **~61°** | **LMI + AGRI, pedido aqui** |
| FY-4B | a confirmar no OSCAR (foi deslocado em 2024) | — | GHI, se havia região sobre o Tibete |
| GK-2A | 128,2 °E | ~57° | já usado (aberto, AWS) |
| Himawari-9 | 140,7 °E | ~68° | já usado (aberto, AWS) |

A 61° de zênite, a eficiência de detecção do LMI cai. Um pixel do LMI sobre o sítio cobre talvez 15–20 km. Isso basta para dizer se houve raios num raio de 20 km da fonte, mas não para localizar o raio dentro do maciço.

---

## 3. O que procurar no portal (tem de ser feito por você, com o seu login)

O login, a senha e o captcha são seus. Eu não uso nem digito a senha.

1. Entre em `https://satellite.nsmc.org.cn` com a conta que já baixou o FY-2H e mude para **English**.
2. Em **Data Service → Data Order / Satellite Data**, procure:

| # | Satélite / instrumento | Produto | Janela (UTC) | Caixa |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **FY-4C LMI** | L2 eventos (LMIE), grupos (LMIG) e flashes (LMIF) | 2026-08-25 18:00 → 2026-08-26 03:00 | 84–87 °E, 27–30 °N |
| 2 | **FY-4C AGRI** | L1 disco completo e qualquer região (REGC / MESO), todos os canais | 2026-08-25 21:00 → 2026-08-26 03:00 | idem |
| 3 | **FY-4B GHI** | L1, qualquer região que contenha 85,5 °E / 28,3 °N | 2026-08-25 21:00 → 2026-08-26 03:00 | idem |
| 4 | **FY-2H VISSR** | L1 de :15 e :45, ou setores rápidos, se existirem | 2026-08-25 21:00 → 2026-08-26 03:00 | disco |
| 5 | FY-3E MERSI-LL | L1, granulos que passem sobre o sítio | 2026-08-25 23:00 → 2026-08-26 01:30 | idem |

3. Se o FY-4C não aparecer na lista, porque o satélite ainda está em comissionamento, o pedido vai por e-mail, com a carta da §4.
4. Se aparecer, uma captura da tela de busca já basta para eu dizer o que baixar e quanto ocupa.

---

## 4. Carta formal

> **To:** National Satellite Meteorological Center, China Meteorological Administration
>
> **Subject:** Request for FY-4C LMI and AGRI, FY-4B GHI and FY-2H data — night of 25–26 August 2026, Gyirong / Langtang border region
>
> Dear Colleagues,
>
> I am writing to request FengYun data for a scientific investigation of the transboundary cascading disaster of 26 August 2026 in the Lhende Khola / Bhote Koshi / Trishuli basin, on the China–Nepal border. I am grateful to NSMC for the FY-2H data already obtained through the NSMC data service, which have been essential to this work.
>
> The disaster began with a rock-and-ice detachment at approximately 5,200 m elevation on the Langtang massif. The USGS recorded it as a landslide-type seismic event of surface-wave magnitude 5.2 (`us7000tbwb`) at 02:52 UTC on 26 August. The sky over the source was clear at that moment.
>
> Using FY-2H, Himawari-9 and GK-2A images, we found that a cold convective anvil, with cloud tops near 13 km and 220 K, stayed over the source area from about 21:30 UTC on 25 August. It then warmed and thinned over the massif in two episodes: 22:20–22:50 UTC, and 00:10–01:20 UTC on 26 August. The fastest change came between 00:30 and 00:50 UTC. The anvil opened over the massif earlier than over the surrounding area. Our hypothesis is that rapid ice formation in the anvil (secondary ice production) released latent heat and produced turbulence over the source a few hours before the failure. If so, the process lasted only a few minutes and may be smaller than a geostationary pixel. Our current sampling, one image every 4 to 10 minutes, cannot resolve it.
>
> We therefore kindly request:
>
> 1. **FY-4C LMI, Level 2** — events, groups and flashes, 2026-08-25 18:00 UTC to 2026-08-26 03:00 UTC, region 84–87 °E, 27–30 °N. We would also be grateful for confirmation that 85.5 °E / 28.3 °N lies within the LMI field of view, and for the detection efficiency expected at this viewing angle. The absence of lightning over the source during the anvil collapse would be as informative to us as its presence.
> 2. **FY-4C AGRI, Level 1** — full-disk and any regional or rapid-scan images covering the region, 2026-08-25 21:00 UTC to 2026-08-26 03:00 UTC, all channels.
> 3. **FY-4B GHI, Level 1** — any regional scan that covered the region during the same period, if available.
> 4. **FY-2H** — any images at :15 and :45, or rapid sector scans, during the same period, if they exist.
> 5. **FY-3E MERSI-LL, Level 1** — any granule covering the region between 23:00 and 01:30 UTC.
>
> We understand that FY-4C may still be in its commissioning phase and that its data may not yet be publicly released. If so, we would welcome access under a research arrangement, under any conditions NSMC considers appropriate, or a collaboration with NSMC, CMA or CAS colleagues. The source area lies within Chinese territory.
>
> All data will be used exclusively for non-commercial scientific research. NSMC and CMA will be fully credited in any resulting publication, following the FengYun data citation policy.
>
> With thanks and regards,
>
> **Prof. Reinaldo Haas**
> Departamento de Física, Universidade Federal de Santa Catarina (UFSC)
> Florianópolis, Brasil — `reinaldo.haas@ufsc.br`

---

## 5. O que fazer com os dados quando chegarem

**LMI do FY-4C.**
* Taxa de flashes num raio de 20 km da fonte e no anel de 15–40 km, minuto a minuto, de 18:00 a 03:00.
* A pergunta principal: houve flashes entre 22:20 e 22:50 e entre 00:10 e 01:20?
* Para a hipótese $J_z$ (anti-electroscavenging), a ausência de descargas durante o colapso é um resultado, não uma falta de dado.
* Se o produto separar nuvem-solo de intranuvem, ver a fração de cada uma.

**AGRI do FY-4C e GHI do FY-4B.**
* Entram como quarta e quinta séries no `scripts/fengyun/colapso_fy_him.py`, com a mesma fonte (5 km), o mesmo entorno (15–40 km), a hora real de varredura e a posição verdadeira.
* Com o FY-4C a cada 5 min ou o GHI a cada 1 min, um colapso de menos de 5 min deixa de cair entre as imagens.

**FY-2H de :15/:45 e FY-3E.**
* Entram no mesmo script.
* O MERSI-LL, com pixel de ~1 km, mostraria a estrutura dentro do pixel do geoestacionário, se a passagem cair entre 00:10 e 01:20.

Nota de método: os dados de descargas hoje no repositório são paramétricos, não observacionais, e estão em `data/synthetic/`. O LMI seria a primeira medição real de raios deste projeto.

---

## 6. Alternativas, se o NSMC não liberar

| Fonte | Cobertura de 85 °E em ago/2026 | Acesso |
| :--- | :--- | :--- |
| ISS LIS | **não** — desativado em 16/11/2023 | Earthdata |
| GOES GLM | **não** — não vê esta longitude | aberto |
| MTG-I1 Lightning Imager | borda do disco (~70 °E); marginal | EUMETSAT (cadastro) |
| WWLLN | sim | acordo de pesquisa (Univ. of Washington); `CARTA_02` |
| GLD360 / Earth Networks | sim | comercial |
| Rede do DHM do Nepal | sim, se houver sensor perto | `CARTA_08_DHM_RADAR_RAIOS.md` |
