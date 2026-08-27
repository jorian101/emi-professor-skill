#!/usr/bin/env python3
"""
Genera cuestionario.md ordenado por clase desde quiz_bank.json
Uso: python scripts/render_cuestionario_md.py --workspace workspaces/<slug> [--output workspaces/<slug>/cuestionario.md] [--mode dual|con_analogias|formal]
Modo dual (default si no hay exámenes pasados): genera cuestionario.md (con analogías) + cuestionario-formal.md (teoría pura)
"""
import argparse, json, pathlib, collections, datetime, sys

# Mapeo chapter -> clase (cronológico)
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

def load_bank(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))

def check_has_past_exams(workspace: pathlib.Path) -> bool:
    """Verifica si hay exámenes pasados en template o bank (provenance 🟢 + source_type exam|practice_exam)"""
    for path in [workspace / "quiz_bank.json", pathlib.Path("references/quiz_bank_template.json")]:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            for q in data:
                if q.get("provenance") == "🟢" and q.get("source_type") in ("exam", "practice_exam"):
                    return True
    return False

def render(workspace: pathlib.Path, output: pathlib.Path, mode: str = "dual"):
    bank_path = workspace / "quiz_bank.json"
    if not bank_path.exists():
        bank_path = pathlib.Path("references/quiz_bank_template.json")
    data = json.loads(bank_path.read_text(encoding="utf-8"))

    # Verificar exámenes pasados
    has_past_exams = check_has_past_exams(workspace)
    
    # Determinar modo efectivo
    if mode == "dual":
        if has_past_exams:
            effective_mode = "single"
            print(f"[render_md] Exámenes pasados detectados → modo single")
        else:
            effective_mode = "dual"
            print(f"[render_md] Sin exámenes pasados → modo dual")
    else:
        effective_mode = mode
        print(f"[render_md] Modo forzado: {effective_mode}")

    # Orden por clase (cronológico) luego id
    grouped = collections.OrderedDict()
    for q in sorted(data, key=lambda x: (ORDER_MAP.get(x.get("chapter",""), 99), x.get("clase", 99), x.get("id",""))):
        cap = q.get("capitulo") or q.get("chapter") or "Sin capítulo"
        grouped.setdefault(cap, []).append(q)

    now = datetime.datetime.now().strftime("%Y-%m-%d")

    def render_variant(data, variant: str, output_path: pathlib.Path):
        """variant: 'con_analogias' o 'formal'"""
        grouped = collections.OrderedDict()
        for q in sorted(data, key=lambda x: (ORDER_MAP.get(x.get("chapter",""), 99), x.get("clase", 99), x.get("id",""))):
            cap = q.get("capitulo") or q.get("chapter") or "Sin capítulo"
            grouped.setdefault(cap, []).append(q)

        now = datetime.datetime.now().strftime("%Y-%m-%d")
        out = []
        suffix = " (Teoría Pura)" if variant == "formal" else ""
        out.append(f"# Cuestionario — {workspace.name}{suffix}")
        out.append("")
        out.append(f"> Generado: {now} | Workspace: `{workspace.name}` | Total: {len(data)} preguntas | Variante: {variant}")
        out.append("")
        out.append("Leyenda: 🟢 verificado (de tus materiales) · 🟡 inferido por IA · ⚠️ sin fuente oficial")
        out.append("")
        out.append("---")
        out.append("")

        # Resumen por clase
        clase_grouped = collections.OrderedDict()
        for cap, qs in grouped.items():
            for q in qs:
                cl = q.get("clase", 1)
                clase_grouped.setdefault(cl, []).append(q)

        out.append("## Resumen por clase")
        out.append("")
        out.append("| Clase | Capítulo | # | Tipos |")
        out.append("|---|---|---:|---|")
        for cl in sorted(clase_grouped.keys()):
            qs = clase_grouped[cl]
            cap = qs[0].get("capitulo") or qs[0].get("chapter") or "Sin capítulo"
            tipos = ", ".join(sorted(set(q.get("tipo_pregunta","") for q in qs)))
            out.append(f"| {cl} | {cap} | {len(qs)} | {tipos} |")
        out.append("")

        for cl in sorted(clase_grouped.keys()):
            qs = clase_grouped[cl]
            cap = qs[0].get("capitulo") or qs[0].get("chapter") or "Sin capítulo"
            out.append(f"## Clase {cl} — {cap}")
            out.append("")

            for q in qs:
                qid = q.get("id","")
                tipo = q.get("tipo_pregunta","")
                prov = q.get("provenance","")
                estilo = q.get("estilo","")
                fuente = q.get("fuente","")
                diff = q.get("difficulty","")
                fmt = q.get("formato","")
                tiempo = q.get("tiempo_estimado","")
                kw = ", ".join(q.get("keywords",[]))
                mistake = q.get("common_mistake","")
                rubric = q.get("grading_rubric","")

                # Usar enunciado_formal en modo formal
                if variant == "formal":
                    enunciado = q.get("enunciado_formal", q.get("enunciado",""))
                    estilo_display = "teoría pura"
                else:
                    enunciado = q.get("enunciado","")
                    estilo_display = estilo or ""

                out.append(f"### {qid} — {tipo} {prov}")
                out.append("")
                if estilo_display or q.get("difficulty") or q.get("formato"):
                    meta = []
                    if estilo_display: meta.append(f"**Estilo:** {estilo_display}")
                    if fmt: meta.append(f"**Formato:** {fmt}")
                    if tiempo: meta.append(f"**Tiempo:** {tiempo}")
                    if diff: meta.append(f"**Dificultad:** {diff} — {q.get('difficulty_reason','')}")
                    out.append(" | ".join(meta))
                    out.append("")
                out.append(f"**Enunciado:** {enunciado}")
                out.append("")
                opts = q.get("opciones")
                if opts:
                    for o in opts:
                        out.append(f"- {o}")
                    out.append("")
                out.append(f"**Respuesta modelo:** {q.get('respuesta','')}")
                out.append("")
                details = []
                if q.get("fuente"): details.append(f"**Fuente:** {q['fuente']}")
                if q.get("keywords"): details.append(f"**Keywords:** {', '.join(q['keywords'])}")
                if q.get("common_mistake"): details.append(f"**Trampa:** {q['common_mistake']}")
                if q.get("grading_rubric"): details.append(f"**Rúbrica:** {q['grading_rubric']}")
                if details:
                    out.append(" | ".join(details))
                    out.append("")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text("\n".join(out), encoding="utf-8")
        print(f"[render_md] Variante {variant}: {len(data)} preguntas → {output_path}")

    if effective_mode == "dual":
        # Generar ambas variantes
        render_variant(data, "con_analogias", workspace / "cuestionario.md")
        render_variant(data, "formal", workspace / "cuestionario-formal.md")
    elif effective_mode == "formal":
        render_variant(data, "formal", output)
    else:
        render_variant(data, "con_analogias", output)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workspace", required=True)
    p.add_argument("--output", default=None)
    p.add_argument("--mode", choices=["dual", "con_analogias", "formal"], default="dual",
                   help="dual (auto si no hay exámenes), con_analogias, formal")
    args = p.parse_args()
    ws = pathlib.Path(args.workspace)
    out = pathlib.Path(args.output) if args.output else ws / "cuestionario.md"
    render(ws, out, args.mode)