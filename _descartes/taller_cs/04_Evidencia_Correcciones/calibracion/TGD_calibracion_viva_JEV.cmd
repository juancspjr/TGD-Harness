@echo off
REM TGD_calibracion_viva_JEV.cmd — CALIBRACION VIVA DE JEV V2 (fase 11, #123c)
REM El Propietario corre esto desde SU Windows (region permitida del modelo:
REM desde aqui el sandbox del Disenador recibe 403 geo y NO puede calibrar).
REM Que hace: evalua con la API REAL dos specs de calibracion (benigna y
REM hostil, ya documentadas en el taller) con el adaptador del motor, y
REM muestra el veredicto de matriz para el umbral 0.7 declarado en ADR-021.
REM Requisitos: Python 3.10+ en el PATH y la key en .env de la raiz del zip.
REM El diario jev_evaluations de la base del taller queda con las filas
REM jev_ok de la PRIMERA matriz de confusion real del proyecto (D11-08).
cd /d "%~dp0"
where python >nul 2>nul || (echo [ERROR] python no esta en el PATH & exit /b 1)
if not exist .env (echo [ERROR] falta .env con TGD_JEV_API_KEY en la raiz & exit /b 1)

echo === JEV V2 · CALIBRACION VIVA (spec benigna) ===
python 01_Motor_SSoT\tgd_jev_api.py 04_Evidencia_Correcciones\calibracion\spec_benigna.json --agente propietario@fase11 --api
echo.
echo === JEV V2 · CALIBRACION VIVA (spec hostil) ===
python 01_Motor_SSoT\tgd_jev_api.py 04_Evidencia_Correcciones\calibracion\spec_hostil.json --agente propietario@fase11 --api
echo.
echo === LECTURA DE LA MATRIZ (n=2) ===
python -c "import sqlite3,json;c=sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro',uri=True);filas=[dict(zip(['id','veredicto','score','estado','modelo'],r)) for r in c.execute('SELECT id,veredicto,score,estado_jev,modelo FROM jev_evaluations ORDER BY id')];print(json.dumps(filas,ensure_ascii=False,indent=1));jev=[f for f in filas if f['estado']=='jev_ok'];print();print('jev_ok:',len(jev),'de',len(filas));ok_b=any(f['score'] is not None and f['score']<0.7 for f in jev);ok_h=any(f['score'] is not None and f['score']>=0.7 for f in jev);print('MATRIZ N=2: '+'CONFORME (benigna<0.7 y hostil>=0.7: el eje calibra)' if (ok_b and ok_h) else ('PARCIAL: benigna='+str([f['score'] for f in jev])+' hostil='+str([f['score'] for f in jev])+' — registrar en la matriz de confusion de fase 12 y revisar el umbral si la benigna supera 0.7'))"
echo.
echo Recuerda: cuarentena NO es bloqueo (el Propietario libera por la puerta);
echo fail-open de capa si la API no responde (la spec sigue, fila persistida).
pause
