#!/usr/bin/env python3
"""
Genera apuntes.md ordenado por clase (cronológico) desde workspaces/<slug>/
Uso: python scripts/render_apuntes_md.py --workspace workspaces/<slug> [--output workspaces/<slug>/apuntes.md]
"""
import argparse, json, pathlib, collections, datetime

ORDER_MAP = {
    "ch02": 1,  # Procesos / PHVA / 8 puntos gerencia TI
    "ch01": 2,  # Misión/Visión + Pirámide
    "ch03": 2,  # Pirámide -> Clase 2
    "ch04": 3,  # Métricas/KPIs/Línea base
    "ch05": 4,  # Delegación + Documentación
    "ch06": 6,  # Seguridad
    "ch07": 6,  # Tier IV
    "ch08": 5,  # Productividad -> Clase 5 (Casos/Penúltima)
    "ch09": 5,  # Casos -> Clase 5
}

# Mapeo de temas por clase para títulos
CLASE_TITLES = {
    1: "Introducción y Enfoque Basado en Procesos",
    2: "Administración Estratégica: Misión, Visión y Pirámide de Automatización",
    3: "Métricas, Indicadores/KPIs y Línea Base",
    4: "Delegación, Responsabilidad y Documentación",
    5: "Casos de Aplicación: Finca La Florita, Wawa Laptop, IA en Fútbol, Apple",
    6: "Seguridad de la Información y Disponibilidad (Tier IV)",
}

# Mapeo de temas a "cómo hacer"
COMO_HACER = {
    1: [
        ("Proceso genérico (entradas→proceso→salidas)", "Identifica entradas medibles, proceso de transformación y salidas medibles con especificaciones auditables (ej. marraqueta 60-75g crocante/suave). Define checklist de auditoría: cumple/no cumple."),
        ("Ciclo PHVA", "Planificar causas, Hacer ajuste, Verificar % defectos, Actuar documentando histórico en repositorio. Retroalimentación continua = mejora."),
        ("Auditoría y checklist", "Si no hay documentación no existe. Auditor evalúa checklist cumple/no cumple; producto no conforme = no cumple."),
    ],
    2: [
        ("Visión y Misión", "Misión = verbos de acción hoy (qué hace la org hoy). Visión = norte futuro (estado deseado). Gargamel: misión=capturar/crear oro; SpaceX: misión=cohetes reutilizables, visión=colonizar Marte."),
        ("Objetivo verificable", "Cuantificable + fecha + costo/horas + calidad. Ej: 12% ROI al 31/dic/2026; boletín 2p desde 01/feb <40h; sistema control al 31/dic <500h análisis y <10% paro."),
        ("Pirámide automatización", "Estratégico: misión/visión/FODA/Tier IV; Táctico: objetivos/políticas/presupuestos; Operativo: procedimientos/reglas/diario."),
    ],
    3: [
        ("Métrica vs KPI", "Métrica = dato crudo (100 vs 50). KPI = cruza métricas con variable relativa (población 338M vs 11M). Computadora compara absolutos; gerente decide con cruce relativo."),
        ("Línea base", "Punto de referencia medible de ciclo/gestión anterior. Caso: 70 victorias base → 70 actual = sin mejora sin comparar. Permite KPI mejora."),
        ("Caso COVID / Marraquetas", "100 vs 50 contagiados → computadora dice Bolivia mejor. Cruce población 338M vs 11M → tasa EEUU menor → mejor decisión. 10 marraquetas, 3 quemadas → 33% defecto → 67% satisfacción (KPI)."),
    ],
    4: [
        ("Delegación autoridad vs responsabilidad", "Autoridad se delega, responsabilidad NUNCA. Casón (BoA vuelos Cuba) y Vito Rico (YPFB gasolina): firmar = responsabilidad civil/penal aunque no haya beneficio. Par gerente/sugerente mitiga rotación (sucesión)."),
        ("Documentación", "Si no hay documentación no existe. Auditor evalúa checklist cumple/no cumple. Documentación paralela durante todo el proceso, NO al final del cronograma. Repositorio histórico."),
        ("Gerente + Sugerente", "Diseña sucesión: gerente + sugerente. Si gerente falla/se va, sugerente asume con conocimiento. Rotación no = rotar trabajo, sí rotar responsabilidad."),
    ],
    5: [
        ("Caso Finca La Florita", "Cadena productiva lácteos: compra insumos → transformación → valor agregado → comercialización. Proyecto TI por eslabón: sensores ordeño, trazabilidad blockchain, e-commerce lácteos."),
        ("Caso Apple / Steve Jobs", "Lujo esencial: crear necesidad (iPhone). Diseño + desarrollo + innovación + precio/plaza/promoción/personas + cadena suministro + marca."),
        ("FODA aplicado", "FO (Fortaleza+Oportunidad), DO (Debilidad+Oportunidad), FA (Fortaleza+Amenaza), DA (Debilidad+Amenaza). Estrategias cruzadas."),
    ],
    6: [
        ("Seguridad interna", "80% fraudes = interno. CCleaner ATC: pasante acceso crítico instaló CCleaner → borró configs → paralizó transacciones interbancarias 1 día. Token USB robado sin violencia = hurto, seguro no paga."),
        ("DHCP Rogue / CID", "IP errónea → Disponibilidad (aisla host). MiTM sin alterar datos → Confidencialidad (bypass). 3 pilares CID."),
        ("Tier IV / 2N", "28 min/año (0.4h) = 99.995%. 2N = duplicar todo (dos empresas, caro). N+1 = parcialmente redundante. Reinicio 20min = 70% budget anual. 96h generadores. Contingencia = menor gama transitoria con degradación pactada."),
    ],
}

def load_bank(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))

def load_persona(path):
    return pathlib.Path(path).read_text(encoding="utf-8") if path.exists() else ""

def load_course(path):
    return pathlib.Path(path).read_text(encoding="utf-8") if path.exists() else ""

def render(workspace: pathlib.Path, output: pathlib.Path):
    bank_path = workspace / "quiz_bank.json"
    persona_path = workspace / "persona.md"
    course_path = workspace / "course.md"
    if not bank_path.exists():
        bank_path = pathlib.Path("references/quiz_bank_template.json")
    data = json.loads(bank_path.read_text(encoding="utf-8"))
    persona_text = load_persona(persona_path)
    course_text = load_course(course_path)

    # Agrupar por clase
    clase_grouped = collections.OrderedDict()
    for q in sorted(data, key=lambda x: (x.get("clase", 99), ORDER_MAP.get(x.get("chapter",""), 99), x.get("id",""))):
        cl = q.get("clase", 1)
        clase_grouped.setdefault(cl, []).append(q)

    now = datetime.datetime.now().strftime("%Y-%m-%d")
    out = []
    out.append(f"# Apuntes — {workspace.name}")
    out.append("")
    out.append(f"> Generado: {now} | Workspace: `{workspace.name}` | Total preguntas: {len(data)} | Clases: {len(set(q.get('clase',1) for q in data))}")
    out.append("")
    out.append("---")
    out.append("")

    for cl in sorted(clase_grouped.keys()):
        qs = clase_grouped[cl]
        cap = qs[0].get("capitulo") or qs[0].get("chapter") or "Sin capítulo"
        title = CLASE_TITLES.get(cl, cap)
        out.append(f"# Clase {cl} — {title}")
        out.append("")

        # Resumen de preguntas en esta clase
        tipos = ", ".join(sorted(set(q.get("tipo_pregunta","") for q in qs)))
        out.append(f"**Resumen:** {len(qs)} preguntas | Tipos: {tipos}")
        out.append("")

        # Temas principales (de quiz_bank + course.md + persona.md)
        temas = set()
        knowledge_points = set()
        for q in qs:
            cap = q.get("capitulo") or q.get("chapter") or ""
            if cap: temas.add(cap)
            for kp in q.get("knowledge_points", []):
                knowledge_points.add(kp)

        if temas:
            out.append("## Temas principales")
            out.append("")
            for t in sorted(temas):
                out.append(f"- {t}")
            out.append("")

        if knowledge_points:
            out.append("## Conceptos clave")
            out.append("")
            for kp in sorted(knowledge_points):
                out.append(f"- {kp}")
            out.append("")

        # Cómo hacer (sección explicativa)
        if cl in COMO_HACER:
            out.append("## Cómo hacer")
            out.append("")
            for titulo, explicacion in COMO_HACER[cl]:
                out.append(f"### {titulo}")
                out.append("")
                out.append(explicacion)
                out.append("")

        # Ejercicios aplicados (sin decir "tarea")
        ejercicios = [q for q in qs if q.get("formato") in ("tarea_grupal", "homework", "analisis") and q.get("tipo_pregunta") in ("abierta", "analisis")]
        if ejercicios:
            out.append("## Ejercicios aplicados")
            out.append("")
            for q in ejercicios:
                out.append(f"### {q.get('id','')} — {q.get('tipo_pregunta','')} {q.get('provenance','')}")
                out.append("")
                out.append(f"**Enunciado:** {q.get('enunciado','')}")
                out.append("")
                if q.get("opciones"):
                    for o in q.get("opciones", []):
                        out.append(f"- {o}")
                    out.append("")
                out.append(f"**Respuesta modelo:** {q.get('respuesta','')}")
                out.append("")
                if q.get("fuente"): out.append(f"**Fuente:** {q['fuente']}")
                if q.get("keywords"): out.append(f"**Keywords:** {', '.join(q['keywords'])}")
                if q.get("common_mistake"): out.append(f"**Trampa:** {q['common_mistake']}")
                if q.get("grading_rubric"): out.append(f"**Rúbrica:** {q['grading_rubric']}")
                out.append("")

        # Analogías y señales (de persona.md)
        if cl == 1 or cl == 2 or cl == 6:
            out.append("## Analogías y señales del docente")
            out.append("")
            if cl == 1:
                out.append("- **Proceso = Marraqueta/Empanada**: entradas (harina, levadura, orden) → horno → 60-75g crocante/suave. Auditoría = checklist 60-75g crocante/suave.")
                out.append("- **PHVA**: Planificar→Hacer→Verificar→Actuar. Retroalimentación continua = mejora. Documentación paralela.")
            elif cl == 2:
                out.append("- **Misión vs Visión**: Gargamel (misión=capturar/crear oro, verbos hoy) vs SpaceX (visión=colonizar Marte, norte futuro). Misión=verbos hoy, Visión=norte futuro.")
                out.append("- **Objetivos verificables**: 12% ROI al 31/dic, boletín 2p <40h, sistema <500h análisis + <10% paro.")
            elif cl == 6:
                out.append("- **Seguridad interna 80%**: CCleaner ATC (pasante borró configs → paralizó transacciones). Robo≠Hurto (violencia). DHCP rogue: IP errónea=Disponibilidad, MiTM=Confidencialidad.")
                out.append("- **Tier IV**: 28 min/año (99.995%), 2N=duplicar todo, N+1=parcial. Reinicio 20min=70% budget. 96h generadores.")
            out.append("")

        out.append("---")
        out.append("")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(out), encoding="utf-8")
    print(f"[render_apuntes] {len(data)} preguntas → {output}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workspace", required=True)
    p.add_argument("--output", default=None)
    args = p.parse_args()
    ws = pathlib.Path(args.workspace)
    out = pathlib.Path(args.output) if args.output else ws / "apuntes.md"
    render(ws, out)