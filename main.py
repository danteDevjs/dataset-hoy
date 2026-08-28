import pandas as pd
import json


df = pd.read_csv('trabajadores_mineria_chile.csv')

for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].astype(str).str.strip()

df['inicio_contrato_dt'] = pd.to_datetime(df['inicio_contrato'], errors='coerce')
df['fin_contrato_dt'] = pd.to_datetime(df['fin_contrato'], errors='coerce')

def calc_riesgo(row):
    reprobados = 0
    if row['examen_preocupacional'] in ['Rechazado', 'Pendiente']: reprobados += 1
    if row['test_drogas_alcohol'] == 'Positivo': reprobados += 2
    if row['es_conductor'] == 'SI':
        if row['examen_psicotecnico'] in ['Rechazado', 'Vencido']: reprobados += 1
        if row['licencia_interna_conduccion'] in ['Vencida', 'No Posee']: reprobados += 1
    return "Alto Riesgo" if reprobados >= 2 else ("Riesgo Medio" if reprobados == 1 else "Apto / Sin Riesgo")

df['nivel_riesgo_operativo'] = df.apply(calc_riesgo, axis=1)


resumen_empresa = df.groupby('empresa').agg(
    total_trabajadores=('id_trabajador', 'count'),
    permitidos=('acceso_mina', lambda x: (x == 'Permitido').sum()),
    bloqueados=('acceso_mina', lambda x: (x == 'Bloqueado').sum()),
    tasa_habilitacion_pct=('acceso_mina', lambda x: round((x == 'Permitido').sum() / len(x) * 100, 1))
).reset_index()


reporte = {
    "metadata": {
        "total_registros": len(df),
        "promedio_edad": round(df['edad'].mean(), 1)
    },
    "metricas_generales": {
        "acceso_permitido": int((df['acceso_mina'] == 'Permitido').sum()),
        "acceso_bloqueado": int((df['acceso_mina'] == 'Bloqueado').sum()),
        "distribucion_riesgo": df['nivel_riesgo_operativo'].value_counts().to_dict()
    },
    "analisis_por_empresa": resumen_empresa.to_dict(orient='records')
}

with open('reporte_analisis_minero.json', 'w', encoding='utf-8') as f:
    json.dump(reporte, f, ensure_ascii=False, indent=4)
