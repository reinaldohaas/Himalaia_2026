!
! module_toro_wrf -- "modo super-resfriado" (Estado A da anti-varredura de Tinsley) para a microfisica NSSL
! de 2 momentos do WRF, um vortice dinamico imposto e a nucleacao secundaria iniciada no nucleo do vortice.
!
! Configuracao: grupo &toro_wrf no proprio namelist.input (o WRF ignora grupos que nao conhece) ou, na forma
! antiga, no arquivo toro_wrf.txt. Sem grupo (ou com ligado = .false.) o modulo fica INERTE: nenhum fator e
! aplicado e o WRF reproduz bit a bit a rodada original. Um so executavel faz os experimentos:
!   A = sem grupo;  B = Estado A;  C = B + vortice + nucleacao no nucleo inteiro (disparo_w = .false.,
!   nucleo_no_estado_A = .false.);  D = como C, mas o nucleo so nucleia onde w > w_crit (padroes .true.).
!   E = como D, com o vortice em niveis medios (perfil_v = 1: gaussiana em z ASL centrada em zc_v_m, meia-largura
!   zw_v_m) e o disparo restrito a faixa de temperatura t_nuc_min_c < T < t_nuc_max_c (C), p. ex. -8 a -3 (Hallett-Mossop).
!   Padroes: perfil_v = 0 (sech^2 a partir do chao) e faixa -999 a 0 C, que reproduzem A-D bit a bit.
!   v4.2: ate 4 dominios (d04 de 333 m). Antes, id > 3 saia do modulo: o d04 ficava sem Estado A e sem vortice e,
!   com feedback = 1, apagava os dois no d03 sobre o macico. Com max_dom = 3 nada muda.
!   v4.3 (E3): injecao de nucleos de glaciacao no reservatorio (inj = 1) e fim proprio da janela do nucleo
!   (t_vn_fim). Com inj = 0 e t_vn_fim < 0 (padroes) o caminho e o da v4.2.
!   v4.4 (TK): riming (frim), nucleos de condensacao (fccn), contato na reversao (fctfz_rel) e o balanco por processo
!   (ibal). Com frim = fccn = fctfz_rel = 1 e ibal = 0 (padroes) o caminho e o da v4.3.
!
! Estado A (t_ini <= t < t_rel, dentro de raio_km do centro (lat0,lon0), nos dominios marcados em dominios):
!   fcoal  autoconversao e autocoleta de goticulas (qrcnw, crcnw, cautn)          -> chuva quente
!   faccr  acrecao de goticulas pela chuva (qracw, cracw)                            -> chuva quente
!   fctfz  congelamento por contato (cwctfz, qwctfz)
!   fnuc   nucleacao primaria de gelo (ciint, qiint)
!   fhm    multiplicacao de gelo por Hallett-Mossop (csplinter, qsplinter)
!   frfrz  congelamento de gotas de chuva (qrfrz, crfrz) e por colisao com gelo (qiacrf, ciacrf)
!   fwfrz  congelamento de goticulas (Bigg) acima de t_hom_c; abaixo de t_hom_c (padrao -38 C) fica intacto
!   frim   riming: goticulas coletadas por gelo, neve, graupel e granizo, so com T < 0 C (qiacw, qsacw, qhacw, qhlacw;
!          numero, volume e Hallett-Mossop por riming saem destas taxas). A coleta de CHUVA por graupel/granizo nao muda
!   fccn   concentracao de base de CCN (qccn do nssl_cccn). No NSSL com irenuc = 5 o QNCCN do arquivo e o numero ja
!          ATIVADO, nao o disponivel: multiplicar o QNCCN do wrfinput teria o efeito contrario
! Reversao (t_rel <= t < t_rel + t_dur, em todo o disco raio_km): congelamento por contato multiplicado por fctfz_rel.
! Balanco (ibal = 1): soma, nas colunas a ate raio_bal_km de (lat_bal,lon_bal), a massa trocada por processo (kg m-2
!   somados nas colunas do bloco) e escreve no rsl.error, a cada 5 min de modelo, "toro_bal id hora ncol v(1:13)":
!   1 chuva de goticulas (autoconversao + acrecao, T < 0)  2 contato  3 Bigg + injecao  4 qiihr  5-8 riming em gelo,
!   neve, graupel e granizo  9 chuva que congela (Bigg e coleta)  10 agua solta pelo gelo (negativo)  11 deposicao
!   12 sublimacao (negativo)  13 derretimento (negativo). So le as taxas: nao muda a rodada.
! Liberacao por tempo (t_rel <= t < t_rel + t_dur): fisica normal em todo lugar e, numa coluna de raio_aer_km em
!   torno de (lat_aer,lon_aer), a nucleacao primaria multiplicada por fnuc_rel.
! Vortice dinamico (ivortex = 1; t_v_ini <= t < t_v_fim, rampa de tr_v horas; dominios_v): forca tangencial
!   ciclonica F = gamm*alpha_v*(r/rmax)*exp(1 - r/rmax)*sech^2(h/zr_v), somada a RUBLTEN/RVBLTEN (m s-2) no driver
!   da camada limite; r = distancia a (lat_v,lon_v); h = altura acima do terreno.
! Nucleacao secundaria iniciada pelo vortice (t_vn_ini <= t < t_v_fim, a ate raio_vn_km de (lat_v,lon_v)):
!   no nucleo, ONDE A ASCENDENTE CHEGA (w > w_crit, agua liquida qc+qr > q_crit e T < 0 C), o Estado A e
!   levantado (fatores = 1), o Hallett-Mossop e multiplicado por fhm_v e a nucleacao primaria por fnuc_v (o
!   aerossol trazido pelo vortice). No resto do nucleo e fora dele o Estado A continua (versao D).
!   A janela do nucleo vai de t_vn_ini a t_vn_fim (t_vn_fim < 0: ate t_v_fim, como na v4.2).
! Injecao de nucleos de glaciacao (inj = 1; t_inj_ini <= t < t_inj_fim, no nucleo): onde ha goticulas (qc + qr >
!   q_crit) com t_inj_min_c < T < t_inj_max_c, os nucleos congelam goticulas por imersao ate o gelo de nuvem chegar
!   a n_inj (L-1); cada goticula congelada vira um cristal com a massa media das goticulas. O resto (crescimento,
!   acrecao, graupel, Hallett-Mossop) e a fisica do NSSL: no E3 fhm_v = fnuc_v = 1 e nucleo_no_estado_A = .false.
! Tempo t em horas desde 25/08/2026 00 UTC: t = gmt + xtime/60 (todos os dominios comecam em 25/08).
! Tiles: supoe OMP_NUM_THREADS = 1 (as mascaras sao do modulo, recalculadas a cada chamada de tile).
!
MODULE module_toro_wrf
  IMPLICIT NONE
  PRIVATE
  PUBLIC :: toro_wrf_prepara, toro_vortice, toro_call, toro_f, toro_fnuc, toro_fwfrz, toro_inj, &
            toro_fccn, toro_bal_on, toro_bal_soma

  LOGICAL, SAVE :: lido = .false., ativo = .false.
  LOGICAL, SAVE :: toro_call = .false.
  REAL,    SAVE :: t_ini = 17.0, t_rel = 26.25, t_dur = 0.5
  REAL,    SAVE :: lat0 = 28.271, lon0 = 85.515, raio_km = 150.0
  REAL,    SAVE :: fcoal = 0.0, faccr = 0.0, fctfz = 0.0, fnuc = 0.0, fhm = 0.0, frfrz = 0.0, fwfrz = 0.0
  REAL,    SAVE :: t_hom_c = -38.0
  REAL,    SAVE :: lat_aer = 28.271, lon_aer = 85.515, raio_aer_km = 5.0, fnuc_rel = 100.0
  INTEGER, SAVE :: dominios(4) = (/ 0, 1, 1, 1 /)
  ! vortice dinamico e nucleacao no nucleo
  INTEGER, SAVE :: ivortex = 0
  REAL,    SAVE :: t_v_ini = 25.0, t_v_fim = 27.0, tr_v = 0.5
  REAL,    SAVE :: lat_v = 28.271, lon_v = 85.515, rmax_v_km = 5.0, zr_v_m = 3000.0, alpha_v = 1.0e-2
  INTEGER, SAVE :: dominios_v(4) = (/ 0, 0, 1, 1 /)
  REAL,    SAVE :: t_vn_ini = 25.5, raio_vn_km = 5.0, fhm_v = 10.0, fnuc_v = 100.0
  REAL,    SAVE :: w_crit = 2.0, q_crit = 1.0e-5       ! disparo no nucleo: m/s e kg/kg
  LOGICAL, SAVE :: avisou_disparo = .false.
  LOGICAL, SAVE :: ligado = .true.               ! .false. desliga o modulo mesmo com o grupo presente
  LOGICAL, SAVE :: disparo_w = .true.            ! D: nucleacao no nucleo so onde w > w_crit; .false. = C
  LOGICAL, SAVE :: nucleo_no_estado_A = .true.   ! D: o nucleo segue no Estado A fora do disparo; .false. = C
  INTEGER, SAVE :: perfil_v = 0                  ! 0: sech^2(h/zr_v_m) a partir do chao; 1: gaussiana em z ASL (E)
  REAL,    SAVE :: zc_v_m = 7500.0, zw_v_m = 1500.0   ! perfil_v = 1: altitude do maximo e meia-largura (m)
  REAL,    SAVE :: t_nuc_min_c = -999.0, t_nuc_max_c = 0.0   ! faixa de T (C) do disparo no nucleo
  REAL,    SAVE :: t_vn_fim = -1.0                ! fim da janela do nucleo (h); < 0: t_v_fim (v4.2)
  ! injecao de nucleos de glaciacao (v4.3, E3)
  INTEGER, SAVE :: inj = 0
  REAL,    SAVE :: t_inj_ini = 24.0, t_inj_fim = 24.5, n_inj = 10.0   ! horas; n_inj em L-1
  REAL,    SAVE :: t_inj_min_c = -20.0, t_inj_max_c = -2.0            ! faixa de T (C) da injecao
  REAL,    SAVE :: th_mod = -1.0                  ! hora do dominio na ultima chamada de toro_wrf_prepara
  LOGICAL, SAVE :: avisou_inj = .false.
  ! v4.4: riming, CCN, contato na reversao e balanco por processo
  REAL,    SAVE :: frim = 1.0, fccn = 1.0, fctfz_rel = 1.0
  INTEGER, SAVE :: ibal = 0
  REAL,    SAVE :: lat_bal = 28.28, lon_bal = 85.52, raio_bal_km = 5.0
  INTEGER, PARAMETER :: nbal = 13
  LOGICAL, SAVE :: toro_bal_on = .false.
  INTEGER, SAVE :: id_bal = 0, faixa_bal(4) = -1
  DOUBLE PRECISION, SAVE :: soma_bal(nbal,4) = 0.0d0
  LOGICAL, ALLOCATABLE, SAVE :: mbal(:,:)
  LOGICAL, ALLOCATABLE, SAVE :: msup(:,:), maer(:,:), mvn(:,:), mrev(:,:)

  NAMELIST /toro_wrf/ t_ini, t_rel, t_dur, lat0, lon0, raio_km, fcoal, faccr, fctfz, fnuc, fhm, frfrz, fwfrz, &
                      t_hom_c, lat_aer, lon_aer, raio_aer_km, fnuc_rel, dominios, &
                      ivortex, t_v_ini, t_v_fim, tr_v, lat_v, lon_v, rmax_v_km, zr_v_m, alpha_v, dominios_v, &
                      t_vn_ini, raio_vn_km, fhm_v, fnuc_v, w_crit, q_crit, &
                      ligado, disparo_w, nucleo_no_estado_A, perfil_v, zc_v_m, zw_v_m, t_nuc_min_c, t_nuc_max_c, &
                      t_vn_fim, inj, t_inj_ini, t_inj_fim, n_inj, t_inj_min_c, t_inj_max_c, &
                      frim, fccn, fctfz_rel, ibal, lat_bal, lon_bal, raio_bal_km

CONTAINS

  ! o arquivo tem uma linha que comeca com &toro_wrf (sem distinguir maiusculas)?
  LOGICAL FUNCTION tem_grupo(arq)
    CHARACTER(len=*), INTENT(IN) :: arq
    CHARACTER(len=512) :: linha
    INTEGER :: iu, ios, k, c
    LOGICAL :: existe
    tem_grupo = .false.
    INQUIRE( FILE=arq, EXIST=existe )
    IF ( .not. existe ) RETURN
    OPEN( NEWUNIT=iu, FILE=arq, STATUS='old', ACTION='read', IOSTAT=ios )
    DO WHILE ( ios == 0 .and. .not. tem_grupo )
      READ( iu, '(a)', IOSTAT=ios ) linha
      IF ( ios /= 0 ) EXIT
      linha = adjustl(linha)
      DO k = 1, 9
        c = ichar(linha(k:k)); IF ( c >= 65 .and. c <= 90 ) linha(k:k) = char(c + 32)
      ENDDO
      tem_grupo = ( linha(1:9) == '&toro_wrf' )
    ENDDO
    CLOSE( iu )
  END FUNCTION tem_grupo

  SUBROUTINE le_config()
    INTEGER :: iu, ios
    CHARACTER(len=32) :: fonte
    IF ( lido ) RETURN
    lido = .true.
    IF ( tem_grupo('namelist.input') ) THEN
      fonte = 'namelist.input'
    ELSEIF ( tem_grupo('toro_wrf.txt') ) THEN
      fonte = 'toro_wrf.txt'
    ELSE
      RETURN                                     ! experimento A: modulo inerte
    ENDIF
    OPEN( NEWUNIT=iu, FILE=trim(fonte), STATUS='old', ACTION='read', IOSTAT=ios )
    IF ( ios == 0 ) READ( iu, NML=toro_wrf, IOSTAT=ios )
    CLOSE( iu )
    IF ( ios /= 0 ) THEN
      WRITE(0,'(a)') 'toro_wrf: ERRO lendo &toro_wrf em ' // trim(fonte) // ' -- modulo INATIVO'
      RETURN
    ENDIF
    ativo = ligado
    IF ( .not. ativo ) WRITE(0,'(a)') 'toro_wrf: grupo &toro_wrf com ligado = .false. em ' // trim(fonte) // ' -- modulo INATIVO'
    IF ( ativo ) WRITE(0,'(a)') 'toro_wrf: modo super-resfriado ATIVO (' // trim(fonte) // ' lido)'
    IF ( ativo .and. ivortex == 1 ) WRITE(0,'(a)') 'toro_wrf: vortice dinamico LIGADO'
    IF ( ativo .and. ivortex == 1 ) WRITE(0,'(a,l1,a,l1)') 'toro_wrf: disparo_w = ', disparo_w, &
                                                          ', nucleo_no_estado_A = ', nucleo_no_estado_A
    IF ( ativo .and. ivortex == 1 .and. perfil_v == 1 ) WRITE(0,'(a,f7.0,a,f6.0,a)') &
      'toro_wrf: perfil do vortice em niveis medios: maximo a ', zc_v_m, ' m ASL, meia-largura ', zw_v_m, ' m'
    IF ( ativo .and. ivortex == 1 .and. t_nuc_min_c > -900.0 ) WRITE(0,'(a,f6.1,a,f6.1,a)') &
      'toro_wrf: disparo so com ', t_nuc_min_c, ' < T < ', t_nuc_max_c, ' C'
    IF ( ativo .and. ivortex == 1 .and. t_vn_fim >= 0.0 ) WRITE(0,'(a,f6.2,a,f6.2,a)') &
      'toro_wrf: janela do nucleo de ', t_vn_ini, ' a ', t_vn_fim, ' h'
    IF ( ativo .and. inj == 1 ) WRITE(0,'(a,f7.2,a,f6.2,a,f6.2,a,f6.1,a,f6.1,a)') 'toro_wrf: injecao de nucleos de glaciacao: ', &
      n_inj, ' L-1 de ', t_inj_ini, ' a ', t_inj_fim, ' h, com ', t_inj_min_c, ' < T < ', t_inj_max_c, ' C'
    IF ( ativo ) WRITE(0,'(a,f6.3,a,f6.2,a,f6.2,a,i2)') 'toro_wrf 4.4: frim = ', frim, ', fccn = ', fccn, &
      ', fctfz_rel = ', fctfz_rel, ', ibal = ', ibal
  END SUBROUTINE le_config

  ! balanco: escreve a faixa de 5 min que terminou e refaz a mascara das colunas
  SUBROUTINE bal_prepara(id, th, xlat, xlong, ims, ime, jms, jme, its, ite, jts, jte)
    INTEGER, INTENT(IN) :: id, ims, ime, jms, jme, its, ite, jts, jte
    REAL,    INTENT(IN) :: th, xlat(ims:ime, jms:jme), xlong(ims:ime, jms:jme)
    INTEGER :: i, j, n, fx
    IF ( allocated(mbal) ) DEALLOCATE( mbal )
    ALLOCATE( mbal(its:ite, jts:jte) )
    n = 0
    DO j = jts, jte
      DO i = its, ite
        mbal(i,j) = ( dist_km(xlat(i,j), xlong(i,j), lat_bal, lon_bal) <= raio_bal_km )
        IF ( mbal(i,j) ) n = n + 1
      ENDDO
    ENDDO
    id_bal = id
    toro_bal_on = ( n > 0 )
    IF ( n == 0 ) RETURN
    fx = int( th*12.0 + 1.0e-3 )
    IF ( faixa_bal(id) < 0 ) faixa_bal(id) = fx
    IF ( fx > faixa_bal(id) ) THEN
      WRITE(0,'(a,i2,f9.4,i6,13es12.4)') 'toro_bal ', id, real(fx)/12.0, n, soma_bal(:,id)
      soma_bal(:,id) = 0.0d0
      faixa_bal(id) = fx
    ENDIF
  END SUBROUTINE bal_prepara

  ! soma no balanco as taxas v (kg/kg/s) vezes fac = rho*dz*dt (kg s m-2)
  SUBROUTINE toro_bal_soma(i, j, fac, v)
    INTEGER, INTENT(IN) :: i, j
    REAL,    INTENT(IN) :: fac, v(nbal)
    IF ( mbal(i,j) ) soma_bal(:,id_bal) = soma_bal(:,id_bal) + dble(fac)*dble(v)
  END SUBROUTINE toro_bal_soma

  REAL FUNCTION dist_km(la, lo, la0, lo0)
    REAL, INTENT(IN) :: la, lo, la0, lo0
    dist_km = 111.32*sqrt( (la-la0)**2 + ((lo-lo0)*cos(la*0.0174533))**2 )
  END FUNCTION dist_km

  SUBROUTINE toro_wrf_prepara(id, xtime, gmt, xlat, xlong, ims, ime, jms, jme, its, ite, jts, jte)
    INTEGER, INTENT(IN) :: id, ims, ime, jms, jme, its, ite, jts, jte
    REAL,    INTENT(IN) :: xtime, gmt
    REAL,    INTENT(IN) :: xlat(ims:ime, jms:jme), xlong(ims:ime, jms:jme)
    INTEGER :: i, j
    REAL :: th, tvf
    LOGICAL :: em_vn
    CALL le_config()
    toro_call = .false.
    toro_bal_on = .false.
    IF ( .not. ativo ) RETURN
    IF ( id < 1 .or. id > 4 ) RETURN
    th = gmt + xtime/60.0
    IF ( ibal == 1 ) CALL bal_prepara(id, th, xlat, xlong, ims, ime, jms, jme, its, ite, jts, jte)
    IF ( dominios(id) /= 1 ) RETURN
    th_mod = th
    tvf = t_v_fim
    IF ( t_vn_fim >= 0.0 ) tvf = t_vn_fim
    em_vn = ( ivortex == 1 .and. dominios_v(id) == 1 .and. th >= t_vn_ini .and. th < tvf )
    IF ( ( th < t_ini .or. th >= t_rel + t_dur ) .and. .not. em_vn ) RETURN
    IF ( allocated(msup) ) THEN
      IF ( lbound(msup,1) /= ims .or. ubound(msup,1) /= ime .or. lbound(msup,2) /= jms .or. ubound(msup,2) /= jme ) THEN
        DEALLOCATE( msup, maer, mvn, mrev )
      ENDIF
    ENDIF
    IF ( .not. allocated(msup) ) ALLOCATE( msup(ims:ime, jms:jme), maer(ims:ime, jms:jme), mvn(ims:ime, jms:jme), &
                                               mrev(ims:ime, jms:jme) )
    msup = .false. ; maer = .false. ; mvn = .false. ; mrev = .false.
    DO j = jts, jte
      DO i = its, ite
        IF ( em_vn ) mvn(i,j) = ( dist_km(xlat(i,j), xlong(i,j), lat_v, lon_v) <= raio_vn_km )
        IF ( th >= t_ini .and. th < t_rel ) THEN
          msup(i,j) = ( dist_km(xlat(i,j), xlong(i,j), lat0, lon0) <= raio_km ) .and. &
                      ( nucleo_no_estado_A .or. .not. mvn(i,j) )
        ELSEIF ( th >= t_rel .and. th < t_rel + t_dur ) THEN
          maer(i,j) = ( dist_km(xlat(i,j), xlong(i,j), lat_aer, lon_aer) <= raio_aer_km )
          IF ( fctfz_rel /= 1.0 ) mrev(i,j) = ( dist_km(xlat(i,j), xlong(i,j), lat0, lon0) <= raio_km )
        ENDIF
      ENDDO
    ENDDO
    toro_call = any(msup) .or. any(maer) .or. any(mvn) .or. any(mrev)
  END SUBROUTINE toro_wrf_prepara

  ! vortice dinamico: forca tangencial ciclonica somada a rublten/rvblten (m s-2, pontos de massa)
  SUBROUTINE toro_vortice(id, gmt, xtime, xlat_u, xlong_u, z, ht, rublten, rvblten, &
                          ims, ime, jms, jme, kms, kme, its, ite, jts, jte, kts, kte)
    INTEGER, INTENT(IN) :: id, ims, ime, jms, jme, kms, kme, its, ite, jts, jte, kts, kte
    REAL,    INTENT(IN) :: gmt, xtime
    REAL,    INTENT(IN) :: xlat_u(ims:ime, jms:jme), xlong_u(ims:ime, jms:jme)
    REAL,    INTENT(IN) :: z(ims:ime, kms:kme, jms:jme), ht(ims:ime, jms:jme)
    REAL,    INTENT(INOUT) :: rublten(ims:ime, kms:kme, jms:jme), rvblten(ims:ime, kms:kme, jms:jme)
    INTEGER :: i, j, k
    REAL :: th, gamm, la, lo, x, y, r, s, prof, h, fv, rmax
    CALL le_config()
    IF ( .not. ativo .or. ivortex /= 1 ) RETURN
    IF ( id < 1 .or. id > 4 ) RETURN
    IF ( dominios_v(id) /= 1 ) RETURN
    th = gmt + xtime/60.0
    IF ( th < t_v_ini .or. th >= t_v_fim ) RETURN
    gamm = min( 1.0, (th - t_v_ini)/max(tr_v, 1.0e-3) )
    rmax = rmax_v_km*1000.0
    DO j = jts, jte
      DO i = its, ite
        la = 0.5*( xlat_u(i,j) + xlat_u(i+1,j) )
        lo = 0.5*( xlong_u(i,j) + xlong_u(i+1,j) )
        x = (lo - lon_v)*111320.0*cos(la*0.0174533)
        y = (la - lat_v)*111320.0
        r = sqrt( x*x + y*y )
        IF ( r < 1.0 .or. r > 10.0*rmax ) CYCLE
        s = r/rmax
        prof = gamm*alpha_v*s*exp(1.0 - s)
        ! dois lacos separados: com o IF dentro do laco o gfortran deixa de vetorizar o cosh (libmvec) e o
        ! perfil sech^2 muda no ultimo bit; assim o caminho padrao e o mesmo codigo de A-D (v4.1)
        IF ( perfil_v == 1 ) THEN
          DO k = kts, kte-1
            fv = prof*exp( -( (z(i,k,j) - zc_v_m)/zw_v_m )**2 )
            rublten(i,k,j) = rublten(i,k,j) - fv*y/r
            rvblten(i,k,j) = rvblten(i,k,j) + fv*x/r
          ENDDO
        ELSE
          DO k = kts, kte-1
            h = z(i,k,j) - ht(i,j)
            fv = prof/cosh( min(h/zr_v_m, 20.0) )**2
            rublten(i,k,j) = rublten(i,k,j) - fv*y/r
            rvblten(i,k,j) = rvblten(i,k,j) + fv*x/r
          ENDDO
        ENDIF
      ENDDO
    ENDDO
  END SUBROUTINE toro_vortice

  ! disparo no nucleo do vortice: a ascendente chegou e ha agua liquida super-resfriada no ponto
  LOGICAL FUNCTION disparo(i, j, wl, ql, tk)
    INTEGER, INTENT(IN) :: i, j
    REAL,    INTENT(IN) :: wl, ql, tk
    disparo = .false.
    IF ( .not. mvn(i,j) ) RETURN
    IF ( .not. disparo_w ) THEN                  ! experimento C: o nucleo inteiro, sem condicao de ascendente
      disparo = .true.
      RETURN
    ENDIF
    disparo = ( wl > w_crit .and. ql > q_crit .and. tk < 273.15 + t_nuc_max_c .and. tk > 273.15 + t_nuc_min_c )
    IF ( disparo .and. .not. avisou_disparo ) THEN
      avisou_disparo = .true.
      WRITE(0,'(a,f6.2,a,es9.2,a,f7.2)') 'toro_wrf: nucleacao no nucleo disparada (w = ', wl, ' m/s, ql = ', ql, ' kg/kg, T = ', tk
    ENDIF
  END FUNCTION disparo

  ! fator do processo k no ponto (i,j): disparo no nucleo > Estado A > 1
  REAL FUNCTION toro_f(k, i, j, wl, ql, tk)
    INTEGER, INTENT(IN) :: k, i, j
    REAL,    INTENT(IN) :: wl, ql, tk
    toro_f = 1.0
    IF ( .not. toro_call ) RETURN
    IF ( disparo(i, j, wl, ql, tk) ) THEN
      IF ( k == 5 ) toro_f = fhm_v
      RETURN
    ENDIF
    IF ( k == 3 .and. mrev(i,j) ) toro_f = fctfz_rel
    IF ( .not. msup(i,j) ) RETURN
    SELECT CASE (k)
      CASE (1) ; toro_f = fcoal
      CASE (2) ; toro_f = faccr
      CASE (3) ; toro_f = fctfz
      CASE (5) ; toro_f = fhm
      CASE (6) ; toro_f = frfrz
      CASE (7) ; IF ( tk < 273.15 ) toro_f = frim
    END SELECT
  END FUNCTION toro_f

  ! fator da concentracao de base de CCN na coluna (i,j): fccn no Estado A
  REAL FUNCTION toro_fccn(i, j)
    INTEGER, INTENT(IN) :: i, j
    toro_fccn = 1.0
    IF ( .not. toro_call ) RETURN
    IF ( msup(i,j) ) toro_fccn = fccn
  END FUNCTION toro_fccn

  ! nucleacao primaria: fnuc_v no disparo; fnuc no Estado A; fnuc_rel na coluna da liberacao por tempo
  REAL FUNCTION toro_fnuc(i, j, wl, ql, tk)
    INTEGER, INTENT(IN) :: i, j
    REAL,    INTENT(IN) :: wl, ql, tk
    toro_fnuc = 1.0
    IF ( .not. toro_call ) RETURN
    IF ( disparo(i, j, wl, ql, tk) ) THEN
      toro_fnuc = fnuc_v
    ELSEIF ( msup(i,j) ) THEN
      toro_fnuc = fnuc
    ELSEIF ( maer(i,j) ) THEN
      toro_fnuc = fnuc_rel
    ENDIF
  END FUNCTION toro_fnuc

  ! congelamento de goticulas (Bigg): suprimido no Estado A so acima de t_hom_c; livre no disparo
  REAL FUNCTION toro_fwfrz(i, j, wl, ql, tk)
    INTEGER, INTENT(IN) :: i, j
    REAL,    INTENT(IN) :: wl, ql, tk
    toro_fwfrz = 1.0
    IF ( .not. toro_call ) RETURN
    IF ( disparo(i, j, wl, ql, tk) ) RETURN
    IF ( msup(i,j) .and. tk > 273.15 + t_hom_c ) toro_fwfrz = fwfrz
  END FUNCTION toro_fwfrz

  ! injecao de nucleos de glaciacao (v4.3): concentracao-alvo de gelo de nuvem (m-3) no ponto; 0 fora da injecao
  REAL FUNCTION toro_inj(i, j, wl, ql, tk)
    INTEGER, INTENT(IN) :: i, j
    REAL,    INTENT(IN) :: wl, ql, tk
    toro_inj = 0.0
    IF ( .not. toro_call .or. inj /= 1 ) RETURN
    IF ( .not. mvn(i,j) ) RETURN
    IF ( th_mod < t_inj_ini .or. th_mod >= t_inj_fim ) RETURN
    IF ( ql <= q_crit .or. tk >= 273.15 + t_inj_max_c .or. tk <= 273.15 + t_inj_min_c ) RETURN
    toro_inj = n_inj*1.0e3
    IF ( .not. avisou_inj ) THEN
      avisou_inj = .true.
      WRITE(0,'(a,f6.2,a,es9.2,a,f7.2)') 'toro_wrf: injecao de nucleos iniciada (w = ', wl, ' m/s, ql = ', ql, ' kg/kg, T = ', tk
    ENDIF
  END FUNCTION toro_inj

END MODULE module_toro_wrf
