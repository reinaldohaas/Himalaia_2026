#!/bin/bash
# Etapa A do teste da microfisica do gelo (MICROFISICA_GELO_ENSDA.md): sub-ensembles de 20 membros com a fisica do NSSL
# (mp_physics = 18) mudada pelo grupo &nssl_mp_params do namelist.input, sem recompilar e sem assimilacao.
# Cada sub-ensemble parte da MESMA analise guardada do ens_da (ens_da/analises/<INICIO>/mKK/), com as mesmas sementes do
# SKEBS (nens = k) e a mesma fronteira (real_mNN), e roda livre ate FIM gravando wrfinput a cada SAIDA min. Depois o hx
# (hx_himawari.py, so o operador; sem filter) calcula as Tb de cada membro nas imagens do Himawari desses tempos. Assim a
# unica diferenca entre os sub-ensembles e a microfisica, e a comparacao com o Himawari diz qual fisica cola melhor.
#
#   bash fisica_ens.sh lista              -> experimentos e o bloco &nssl_mp_params de cada um
#   bash fisica_ens.sh prepara <EXP>      -> ens_fis/<EXP>/mKK/ com wrfinput, wrfbdy e namelist (nao roda nada)
#   bash fisica_ens.sh roda <EXP>         -> roda os membros (PARALELO de cada vez) e o hx em cada tempo
#   bash fisica_ens.sh fila               -> em segundo plano: prepara e roda os EXPS em ordem, pulando os completos
#   bash fisica_ens.sh estado
# Variaveis: INICIO (AAAAMMDDHHMM, padrao 202608252200), FIM (padrao 202608260300), SAIDA (min, padrao 20), NP (56),
#            PARALELO (4), MEMBROS (padrao 1..20), EXPS (ordem da fila), LIVRE_MIN_GB (padrao 50), PY, FORCAR=1 (roda
#            mesmo com a fila dos ciclos ativa; so com ordem).
set -uo pipefail
AQUI=$(cd "$(dirname "$0")" && pwd); cd "$AQUI"
WRFDIR=${WRFDIR:-/home/jovyan/privado/WRF-Chem/WRF}
BIN=${BIN:-$AQUI/bin_toro}
DA="$AQUI/da"; OBS="${OBS:-$DA/obs_fisica}"   # obs_fisica_himawari.py: B08, B09, B11, B13, B15 de 22:00 a 03:00 (fora do filter)
export KIT_MPI=${KIT_MPI:-$AQUI/kit_wrf}
LD="$KIT_MPI/lib/ld-linux-x86-64.so.2 --library-path $KIT_MPI/lib"
export LDKIT="$LD" FO="$DA/bin/fo_himawari" COEF="$DA/coef/rtcoef_himawari_9_ahi_o3co2.dat" HYDRO="$DA/coef/rttov_hydrotable_himawari_9_ahi.dat"
INICIO=${INICIO:-202608252200}; FIM=${FIM:-202608260300}; SAIDA=${SAIDA:-20}
NP=${NP:-56}; PARALELO=${PARALELO:-4}; LIVRE_MIN_GB=${LIVRE_MIN_GB:-50}; GB_POR_MEMBRO=${GB_POR_MEMBRO:-15}
MEMBROS=${MEMBROS:-$(seq -s ' ' 1 20)}
EXPS=${EXPS:-"A0_controle A8_ccn_alto_gatilho A6b_ccn_alto A7_gatilho_inc_sip A3_estilhaco_gotas A1_sem_hm A5_sem_contato A2_hm_tipo1 A4a_demott_limpo A4b_demott_sujo A6a_ccn_baixo"}
PY=${PY:-/opt/conda/bin/python3}
ENS="$AQUI/ens_da"; FIS="$AQUI/ens_fis"; LOG="$AQUI/logs/fisica_ens.log"; mkdir -p "$AQUI/logs" "$FIS"
CCN_BASE=0.6e9                     # nssl_cccn dos aquecimentos e dos ciclos (ens_da/mKK/namelist.input)
msg() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$LOG"; }
falha() { msg "FALHA: $*"; exit 1; }
wrfdata() { date -u -d "${1:0:8} ${1:8:2}:${1:10:2}" +%Y-%m-%d_%H:%M:%S; }
soma() { date -u -d "${1:0:8} ${1:8:2}:${1:10:2} $2 minutes" +%Y%m%d%H%M; }
minutos() { echo $(( ( $(date -u -d "${2:0:8} ${2:8:2}:${2:10:2}" +%s) - $(date -u -d "${1:0:8} ${1:8:2}:${1:10:2}" +%s) ) / 60 )); }

# Bloco &nssl_mp_params de cada experimento (nomes conferidos no module_mp_nssl_2mom.F da v4.7.1, grupo lido nas l.1071-1185
# e 1452-1468). Padroes do codigo: itype1=0, itype2=2, icenucopt=1, naer=1.0e6, icfn=2, nsplinter=0.
# Tinsley tem duas partes (hipotese do pesquisador): (1) gotas carregadas se repelem, coalescem menos e ficam mais tempo
# super-resfriadas: aqui so ha o analogo indireto de mais CCN (gotas menores, menos chuva quente), A6b; (2) a chegada de
# INC cria campos eletricos nao homogeneos que, junto com a producao secundaria, disparam a glaciacao: A7 (INC + SIP).
# A8 junta as duas: reservatorio mantido (CCN alto) e gatilho (INC + SIP).
bloco() {      # grupo &nssl_mp_params (vazio = padroes do codigo)
  case "$1" in
    A0_controle|A6a_ccn_baixo|A6b_ccn_alto) echo "" ;;
    A1_sem_hm)          echo "itype1 = 0, itype2 = 0," ;;                  # sem Hallett-Mossop
    A2_hm_tipo1)        echo "itype1 = 1, itype2 = 2," ;;                  # H-M tipo I (350 por mg) somado ao tipo II
    A3_estilhaco_gotas) echo "nsplinter = 1001," ;;                        # estilhacamento de gotas ao congelar (Sullivan 2018)
    A4a_demott_limpo)   echo "icenucopt = 4, naer = 2.0e5," ;;             # DeMott 2010, 0,2 cm-3 de aerossol > 0,5 um
    A4b_demott_sujo)    echo "icenucopt = 4, naer = 2.0e6," ;;             # DeMott 2010, 2 cm-3
    A5_sem_contato)     echo "icfn = 0," ;;                                # sem nucleacao de contato
    A7_gatilho_inc_sip|A8_ccn_alto_gatilho) echo "icenucopt = 4, naer = 2.0e6, nsplinter = 1001, itype1 = 1, itype2 = 2," ;;
    A9_glaciacao_tardia) echo "icenucopt = 4, naer = 2.0e4, icfn = 0, itype1 = 0, itype2 = 0," ;;   # quase sem INC e sem SIP:
                                                                       # o gelo so vem de Bigg/homogeneo perto de -38 C (T-re)
    *) return 1 ;;
  esac
}
ccn() {        # nssl_cccn do experimento (vazio = o dos ciclos); muda o &physics e reescala o QNN dos wrfinput
  case "$1" in
    A6a_ccn_baixo) echo 0.25e9 ;;                                          # ar limpo de moncao
    A6b_ccn_alto|A8_ccn_alto_gatilho) echo 1.5e9 ;;                        # Tinsley parte 1, pelo analogo de mais CCN
    *) echo "" ;;
  esac
}

livre_gb() { df -P -BG "$AQUI" | awk 'NR==2{gsub("G","",$4); print $4}'; }
ciclos_ativos() { pgrep -f "ciclo_da.sh um" > /dev/null 2>&1; }

nl_prev() {   # nl_prev <membro> <exp>: namelist de INICIO a FIM, sem historico, wrfinput a cada SAIDA min, + &nssl_mp_params
  local k=$((10#$1)) t=$INICIO f=$FIM d; d=$(minutos "$INICIO" "$FIM")
  sed -E -e "s/^( start_year +=).*/\1 ${t:0:4}, ${t:0:4}, ${t:0:4},/" -e "s/^( start_month +=).*/\1 ${t:4:2}, ${t:4:2}, ${t:4:2},/" \
         -e "s/^( start_day +=).*/\1 ${t:6:2}, ${t:6:2}, ${t:6:2},/" -e "s/^( start_hour +=).*/\1 ${t:8:2}, ${t:8:2}, ${t:8:2},/" \
         -e "s/^( end_year +=).*/\1 ${f:0:4}, ${f:0:4}, ${f:0:4},/" -e "s/^( end_month +=).*/\1 ${f:4:2}, ${f:4:2}, ${f:4:2},/" \
         -e "s/^( end_day +=).*/\1 ${f:6:2}, ${f:6:2}, ${f:6:2},/" -e "s/^( end_hour +=).*/\1 ${f:8:2}, ${f:8:2}, ${f:8:2},/" \
         -e "s/^( run_hours +=).*/\1 0,/" -e "s/^( run_minutes +=).*/\1 $d,/" \
         -e "/^ *(iofields_filename|ignore_iofields_warning|auxhist2_outname|auxhist2_interval|frames_per_auxhist2|io_form_auxhist2|write_input|inputout_|input_outname|start_minute|end_minute|history_begin_h)/d" \
         "$ENS/m$1/namelist.input" > namelist.input
  sed -i -E "s/^( start_hour +=.*)$/\1\n start_minute             = ${t:10:2}, ${t:10:2}, ${t:10:2},/; s/^( end_hour +=.*)$/\1\n end_minute               = ${f:10:2}, ${f:10:2}, ${f:10:2},/" namelist.input
  sed -i -E "0,/^ \/$/s// history_begin_h          = 99,   99,   99,\n write_input              = .true.,\n inputout_interval        = $SAIDA, $SAIDA, $SAIDA,\n inputout_begin_m         = $SAIDA, $SAIDA, $SAIDA,\n inputout_end_m           = $d, $d, $d,\n input_outname            = 'wrfinput_d<domain>_<date>',\n \//" namelist.input
  grep -q "^ nens = $k," namelist.input || falha "m$1: o namelist do aquecimento nao tem nens = $k"
  grep -q -i '^ *use_theta_m *= *0,' namelist.input || falha "m$1: sem use_theta_m = 0"
  grep -q -i '^ *mp_physics *= *18,' namelist.input || falha "m$1: mp_physics nao e 18 (o grupo &nssl_mp_params so vale no NSSL)"
  [ "$(grep -c '^ write_input' namelist.input)" = 1 ] || falha "m$1: write_input nao entrou uma vez so"
  local b v; b=$(bloco "$2") || falha "experimento desconhecido: $2"; v=$(ccn "$2")
  if [ -n "$v" ]; then
    sed -i -E "s/^( *nssl_cccn *=).*/\1 $v,/" namelist.input
    grep -q -E "^ *nssl_cccn *= *$v," namelist.input || falha "m$1: nssl_cccn = $v nao entrou"
  fi
  [ -n "$b" ] && printf "\n &nssl_mp_params\n %s\n /\n" "$b" >> namelist.input
  return 0
}

# CCN: so o nssl_cccn muda. Com o padrao irenuc = 5 do NSSL na v4.7.1, o campo previsto (QNCCN no wrfinput) e o CCN JA
# ATIVADO, e o CCN disponivel vem do nssl_cccn em todo o dominio desde o 1o passo (module_mp_nssl_2mom.F l.356, 1370,
# 2121, 2879-2880); por isso o wrfinput nao e mexido.

janela() { echo "$INICIO $FIM $SAIDA | $(bloco "$1") | cccn $(ccn "$1")"; }   # identidade do experimento

prepara() {
  local e=$1 m k kk n s d b
  b=$(bloco "$e") || falha "experimento desconhecido: $e"
  # refazer o prepara apaga o que foi feito com outra configuracao (OK, saidas, rsl, hx), para a retomada nao misturar
  rm -rf "$FIS/$e"/hx_* "$FIS/$e/OK" "$FIS/$e/recortes"
  for k in $MEMBROS; do
    kk=$(printf %02d "$k"); n=$(printf %02d $(( (k - 1) % 10 ))); s="$ENS/analises/$INICIO/m$kk"; d="$FIS/$e/m$kk"
    [ -f "$s/wrfinput_d01" ] || falha "falta $s/wrfinput_d01 (a copia da analise guardou so o d02? o aninhamento precisa dos dois)"
    [ -f "$s/wrfinput_d02" ] || falha "falta $s/wrfinput_d02"
    [ -f "$ENS/real_m$n/wrfbdy_d01" ] || falha "falta $ENS/real_m$n/wrfbdy_d01"
    rm -rf "$d"; mkdir -p "$d" && cd "$d" || falha "$d"
    for x in "$WRFDIR"/run/*; do y=$(basename "$x"); case "$y" in *.exe|namelist*|wrfout*|rsl.*|wrfinput*|wrfbdy*) ;; *) ln -sf "$x" "$y";; esac; done
    cp -p "$s/wrfinput_d01" wrfinput_d01; cp -p "$s/wrfinput_d02" wrfinput_d02; ln -sf "$ENS/real_m$n/wrfbdy_d01" wrfbdy_d01
    nl_prev "$kk" "$e"
    cd "$AQUI"
  done
  janela "$e" > "$FIS/$e/JANELA"
  msg "$e: $(echo $MEMBROS | wc -w) membros preparados de $INICIO a $FIM (wrfinput a cada $SAIDA min); bloco: ${b:-nenhum}; nssl_cccn: $(ccn "$e")"
}

roda_membro() {  # roda_membro <exp> <kk> [cpus]
  local e=$1 kk=$2 d="$FIS/$1/m$2" b
  cd "$d" || return 1
  rm -f rsl.* wrf.out
  for p in 1 2 3 4 5; do
    if [ -n "${3:-}" ]; then NP=$NP OMP_NUM_THREADS=1 BIND=none taskset -c "$3" bash "$AQUI/mpi_kit.sh" "$BIN/wrf_toro.exe" > wrf.out 2>&1
    else NP=$NP OMP_NUM_THREADS=1 BIND=core bash "$AQUI/mpi_kit.sh" "$BIN/wrf_toro.exe" > wrf.out 2>&1; fi
    grep -q "Timing for main" rsl.error.0000 2>/dev/null && break
    mkdir -p falhas_partida/p$p; mv -f rsl.* wrf.out falhas_partida/p$p/ 2>/dev/null; sleep 20
  done
  grep -q "SUCCESS COMPLETE WRF" rsl.error.0000 || { msg "$e m$kk: sem SUCCESS"; return 1; }
  # o NSSL copia o grupo lido para o namelist.output (l.1466-1468): confere que a fisica pedida entrou de fato
  b=$(bloco "$e")
  if [ -n "$b" ]; then
    for par in $(echo "$b" | tr -d ' ' | tr ',' ' '); do
      nome=${par%%=*}; val=${par#*=}
      [ "$nome" = naer ] && continue          # real: a escrita do namelist.output muda o formato (2.0e5 -> 200000.0)
      cat namelist.output rsl.out.0000 rsl.error.0000 2>/dev/null | tr -d ' ' | grep -i -q -E "^${nome}=${val}(,|$)|${nome}=${val}," \
        || { msg "$e m$kk: $nome = $val NAO aparece no namelist.output/rsl (o NSSL leu o grupo?)"; return 1; }
    done
  fi
  du -s --block-size=1G . | awk '{print $1}' > TAMANHO_GB      # pico do membro (com os d01), para o teste de disco
  rm -f wrfinput_d01_2026-*                   # o hx so usa o d02; o d01 de cada tempo ocuparia ~40 % do disco a toa
  touch OK
}

recorta() {  # recorta <exp>: guarda em npz so a caixa em volta do sitio de cada wrfinput_d02 de saida e apaga os grandes
  local e=$1 k kk
  for k in $MEMBROS; do
    kk=$(printf %02d "$k")
    ls "$FIS/$e/m$kk"/wrfinput_d02_2026-* > /dev/null 2>&1 || continue      # ja recortado
    $PY -I "$AQUI/recorta_sitio.py" "$FIS/$e/recortes/m$kk" "$FIS/$e/m$kk"/wrfinput_d02_2026-* >> "$FIS/$e/recorta.log" 2>&1 \
      || { tail -5 "$FIS/$e/recorta.log"; falha "$e m$kk: recorte"; }
    rm -f "$FIS/$e/m$kk"/wrfinput_d02_2026-*
  done
  msg "$e: recortes em $FIS/$e/recortes ($(du -sh "$FIS/$e/recortes" | cut -f1)); wrfinput_d02 de saida apagados"
}

hx_tempos() {  # hx_tempos <exp>: operador do Himawari em cada tempo de saida com observacao
  local e=$1 t f lista dt n=0 sem=""
  t=$(soma "$INICIO" "$SAIDA")
  while [ "$t" -le "$FIM" ]; do
    f="$OBS/obs_fisica_himawari_$t.npz"; dt="$FIS/$e/hx_$t"
    if [ ! -f "$f" ]; then sem="$sem $t"; t=$(soma "$t" "$SAIDA"); continue; fi
    if [ ! -f "$dt/hx/inovacoes.txt" ]; then
      mkdir -p "$dt"; lista="$dt/lista_d02.txt"; : > "$lista"
      for k in $MEMBROS; do kk=$(printf %02d "$k"); echo "$FIS/$e/m$kk/wrfinput_d02_$(wrfdata "$t")" >> "$lista"; done
      while read -r w; do [ -f "$w" ] || falha "$e: falta $w"; done < "$lista"
      (cd "$dt" && $PY -I "$DA/hx_himawari.py" "$f" "$lista" "$dt/hx" obs_seq.out > hx.log 2>&1) || { tail -20 "$dt/hx.log"; falha "$e: hx $t"; }
      rm -f "$dt/obs_seq.out"
    fi
    n=$((n + 1)); t=$(soma "$t" "$SAIDA")
  done
  msg "$e: hx em $n tempos${sem:+; sem observacao em:$sem}"
}

roda() {
  local e=$1 fila i s k erro=0
  [ -f "$FIS/$e/JANELA" ] || prepara "$e"
  [ "$(cat "$FIS/$e/JANELA")" = "$(janela "$e")" ] || falha "$e foi preparado com outra configuracao ($(cat "$FIS/$e/JANELA")); refaca o prepara"
  if ciclos_ativos && [ "${FORCAR:-0}" != 1 ]; then falha "a fila dos ciclos (ciclo_da.sh) esta rodando; espere ou use FORCAR=1 com ordem"; fi
  msg "$e: rodando (NP=$NP, PARALELO=$PARALELO, livre $(livre_gb) GB)"
  fila=( $MEMBROS ); i=0
  while [ $i -lt ${#fila[@]} ]; do
    # espaco para o grupo inteiro: o maior membro ja medido (ou GB_POR_MEMBRO) vezes PARALELO, mais a margem
    por=$(cat "$FIS"/*/m*/TAMANHO_GB 2>/dev/null | sort -n | tail -1); por=${por:-$GB_POR_MEMBRO}
    [ "$(livre_gb)" -ge $((LIVRE_MIN_GB + PARALELO * por)) ] \
      || falha "$e: so $(livre_gb) GB livres; o grupo precisa de $((PARALELO * por)) GB mais a margem de $LIVRE_MIN_GB"
    for s in $(seq 0 $((PARALELO - 1))); do
      [ $i -lt ${#fila[@]} ] || break
      k=${fila[$i]}; i=$((i + 1)); kk=$(printf %02d "$k")
      [ -f "$FIS/$e/m$kk/OK" ] && continue
      ( roda_membro "$e" "$kk" "$((s * NP))-$(((s + 1) * NP - 1))" ) &
    done
    wait || erro=1
  done
  for k in $MEMBROS; do kk=$(printf %02d "$k"); [ -f "$FIS/$e/m$kk/OK" ] || erro=1; done
  [ $erro = 0 ] || falha "$e: algum membro nao terminou"
  hx_tempos "$e"
  recorta "$e"
  touch "$FIS/$e/OK"; msg "$e ok"
}

case "${1:-}" in
  lista) for e in $EXPS; do printf "%-22s nssl_cccn %-7s %s\n" "$e" "$(ccn "$e")" "$(bloco "$e")"; done ;;
  prepara) prepara "${2:?experimento}" ;;
  roda) roda "${2:?experimento}" ;;
  fila)
    for e in $EXPS; do bloco "$e" > /dev/null || falha "experimento desconhecido: $e"; done
    msg "fila dos experimentos de fisica ($EXPS; $INICIO a $FIM; NP=$NP, PARALELO=$PARALELO) em segundo plano"
    setsid nohup bash -c "
      for e in $EXPS; do
        [ -f '$FIS'/\$e/OK ] && continue
        INICIO=$INICIO FIM=$FIM SAIDA=$SAIDA NP=$NP PARALELO=$PARALELO MEMBROS='$MEMBROS' PY='$PY' LIVRE_MIN_GB=$LIVRE_MIN_GB FORCAR=${FORCAR:-0} \
          bash '$AQUI/fisica_ens.sh' roda \$e || exit 1
      done
      echo \"[\$(date -u +%FT%TZ)] fila dos experimentos de fisica terminou\" >> '$LOG'" > /dev/null 2>&1 < /dev/null & ;;
  estado)
    for e in $EXPS; do
      [ -d "$FIS/$e" ] || { printf "%-20s -\n" "$e"; continue; }
      n=$(ls "$FIS/$e"/m*/OK 2>/dev/null | wc -l); h=$(ls -d "$FIS/$e"/hx_*/hx/inovacoes.txt 2>/dev/null | wc -l)
      printf "%-20s membros ok %2d  hx %2d  %s\n" "$e" "$n" "$h" "$([ -f "$FIS/$e/OK" ] && echo COMPLETO)"
    done
    echo "livre: $(livre_gb) GB" ;;
  *) echo "uso: bash fisica_ens.sh lista|prepara EXP|roda EXP|fila|estado" >&2; exit 1 ;;
esac
