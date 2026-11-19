# T-re do amanhecer de 26/08/2026 sobre a fonte do Tsangbu Ri (Himawari-9)

Scripts:
- `scripts/tre_nepal/tre_amanhecer_himawari.py`: a série de quadros e o perfil T-re;
- `scripts/tre_nepal/tre_controle_geometria.py`: a geometria e um dia de controle;
- `scripts/tre_nepal/ahi_hsd.py`: o leitor do formato HSD do Himawari.

Os dados são as bandas 7 (3,9 µm) e 13 (10,4 µm) do Himawari-9, a cada 10 minutos, de `data/raw/himawari_10min`, que não está no repositório. O quadro das 02:40 UTC não está entre os arquivos.

## Limites (leia antes dos números)

- **A técnica só vale de dia.** O sol nasce na fonte por volta de 00:00 UTC. Com zenital solar abaixo de 78° há pixels válidos a partir de 00:50 UTC; abaixo de 70°, a partir de 01:30 UTC. As células da noite, de 17:30 a 23:30 UTC, ficam de fora.
- **A geometria é ruim.** O Himawari está a 140,7° E, e a fonte é vista com zenital de 68°. De manhã, o sol e o satélite ficam ambos a leste, e o ângulo de espalhamento fica entre 162° e 165°, perto do retroespalhamento. Os valores absolutos de reflectância não se comparam com os do GOES na Ilha.
- **O proxy de r_e não serve aqui.** Ele satura no piso de 5 µm quando a reflectância passa de ~0,05, e aqui ela fica acima disso em todas as temperaturas. Por isso a análise usa a própria reflectância de 3,9 µm: quanto mais alta, menores as partículas.
- **A banda 13 substitui a 14 do GOES** como janela térmica, o que causa uma diferença pequena.
- **As nuvens do amanhecer são os restos do sistema da noite**, em dissipação: os topos sobre a fonte desceram entre 00:40 e 01:30 UTC. Não são torres em crescimento, para as quais o T-re foi feito.

## Resultado

Reflectância mediana de 3,9 µm por faixa de temperatura do topo, nas nuvens até 80 km da fonte, de 01:30 a 02:50 UTC:

| T topo (°C) | 25/08, dia de controle | 26/08, dia do evento |
| ---: | ---: | ---: |
| −5 | 0,150 | 0,187 |
| −10 | 0,147 | 0,156 |
| −20 | 0,136 | 0,115 |
| −30 | 0,106 | 0,076 |
| −35 | 0,088 | 0,067 |
| −40 | 0,082 | 0,062 |
| −45 | 0,078 (6 pixels) | 0,057 |
| −50 | não há | 0,059 |
| −60 | não há | 0,056 |

Até 25 km da fonte, no dia do evento, o perfil é parecido: 0,146 a −5 °C, 0,120 a −20 °C, 0,084 a −30 °C, 0,068 a −40 °C e 0,062 a −50 °C.

**Leitura:**
1. **No dia do evento, a reflectância cai de forma contínua de −5 até cerca de −40 °C, e só se estabiliza abaixo de −40 °C.** Não há queda brusca numa temperatura intermediária. Esse é o perfil esperado quando ainda resta água líquida em gotas pequenas até −30/−35 °C e a glaciação só se completa perto de −40 °C, a temperatura do congelamento homogêneo. É o mesmo padrão do T-re da Ilha, onde as gotas pequenas iam até −25/−30 °C e a glaciação só ocorria perto de −35/−45 °C.
2. **Na parte quente, de −5 a −10 °C, o dia do evento reflete mais que o controle**, o que indica gotas menores. Entre −20 e −45 °C, reflete menos, o que indica mais gelo ou partículas maiores. Com a mesma visada e quase o mesmo sol, a diferença é da nuvem, não da geometria. Mas o controle de 25/08 tem poucas nuvens frias, então essa comparação é fraca.
3. **O "gelo" abaixo de −40 °C mantém a reflectância em ~0,056.** Isso é alto para gelo, mesmo descontando a geometria. Pode indicar gelo de cristais pequenos, típico de congelamento homogêneo de gotas pequenas. Também pode ser só o efeito do retroespalhamento. Com um único satélite e uma única geometria, não dá para separar as duas coisas.

**Conclusão.** O amanhecer é compatível com glaciação tardia, perto de −40 °C, nos restos da nuvem perto da fonte. Isso reforça o paralelo com a Ilha, mas não prova o reservatório super-resfriado durante a noite. A técnica não enxerga a noite, e a geometria do Himawari limita os valores absolutos. O FY-4A/4B (AGRI), com visada de ~20°, ou o Meteosat do Índico dariam um teste mais limpo da mesma manhã.
