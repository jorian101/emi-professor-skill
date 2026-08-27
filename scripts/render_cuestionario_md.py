#!/usr/bin/env python3
"""
Genera cuestionario.md ordenado por capitulo desde quiz_bank.json
Uso: python scripts/render_cuestionario_md.py --workspace workspaces/<slug> [--output workspaces/<slug>/cuestionario.md]
"""
import argparse, json, pathlib, collections, datetime

def load_bank(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))

def render(workspace: pathlib.Path, output: pathlib.Path):
    bank_path = workspace / "quiz_bank.json"
    if not bank_path.exists():
        # fallback a template
        bank_path = pathlib.Path("references/quiz_bank_template.json")
    data = json.loads(bank_path.read_text(encoding="utf-8"))

    # Orden por capitulo/chapter luego id
    grouped = collections.OrderedDict()
    for q in sorted(data, key=lambda x: (x.get("capitulo","ZZ"), x.get("chapter",""), x.get("id",""))):
        cap = q.get("capitulo") or q.get("chapter") or "Sin capítulo"
        grouped.setdefault(cap, []).append(q)

    persona = workspace / "persona.md"
    now = datetime.datetime.now().strftime("%Y-%m-%d")

    out = []
    out.append(f"# Cuestionario — {workspace.name}")
    out.append("")
    out.append(f"> Generado: {now} | Workspace: `{workspace.name}` | Total: {len(data)} preguntas")
    out.append("")
    out.append("Leyenda: 🟢 verificado (de tus materiales) · 🟡 inferido por IA · ⚠️ sin fuente oficial")
    out.append("")
    out.append("---")
    out.append("")
    # Resumen por capitulo
    out.append("## Resumen por capítulo")
    out.append("")
    out.append("| Capítulo | # | Tipos |")
    out.append("|---|---:|---|")
    for cap, qs in grouped.items():
        tipos = ", ".join(sorted(set(q.get("tipo_pregunta","") for q in qs)))
        out.append(f"| {cap} | {len(qs)} | {tipos} |")
    out.append("")

    for cap, qs in grouped.items():
        out.append(f"## {cap}")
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

            out.append(f"### {qid} — {tipo} {prov}")
            out.append("")
            if estilo or diff or fmt:
                meta = []
                if estilo: meta.append(f"**Estilo:** {estilo}")
                if fmt: meta.append(f"**Formato:** {fmt}")
                if tiempo: meta.append(f"**Tiempo:** {tiempo}")
                if diff: meta.append(f"**Dificultad:** {diff} — {q.get('difficulty_reason','')}")
                out.append(" | ".join(meta))
                out.append("")
            out.append(f"**Enunciado:** {q.get('enunciado','')}")
            out.append("")
            opts = q.get("opciones")
            if opts:
                for o in opts:
                    out.append(f"- {o}")
                out.append("")
            out.append(f"**Respuesta modelo:** {q.get('respuesta','')}")
            out.append("")
            details = []
            if fuente: details.append(f"**Fuente:** {fuente}")
            if kw: details.append(f"**Keywords:** {kw}")
            if mistake: details.append(f"**Trampa:** {mistake}")
            if rubric: details.append(f"**Rúbrica:** {rubric}")
            if details:
                out.append(" | ".join(details))
                out.append("")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(out), encoding="utf-8")
    print(f"[render_md] {len(data)} preguntas → {output}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workspace", required=True)
    p.add_argument("--output", default=None)
    args = p.parse_args()
    ws = pathlib.Path(args.workspace)
    out = pathlib.Path(args.output) if args.output else ws / "cuestionario.md"
    render(ws, out)
