#!/usr/bin/env python3
"""Validate plan.json (and erd.json) and render plan.html next to it."""
import json
import re
import sys
from pathlib import Path

STATUSES = {"todo", "doing", "done", "blocked"}
TYPES = {"uuid", "text", "integer", "bigint", "boolean", "date", "datetime", "enum"}
NAME = re.compile(r"[a-z][a-z0-9_]*$")
REQUIRED = ("title", "version", "summary", "request", "analysis", "problem", "users", "scope",
            "stack", "flows", "decisions", "architecture", "nfr", "modules", "phases",
            "testing", "release", "costs", "risks", "assumptions")
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "plan-template.html"


def missing(errors, label, item, keys):
    for key in keys:
        if not item.get(key):
            errors.append(f"{label}: missing '{key}'")


def validate_analysis(plan, errors):
    request = plan.get("request", "")
    a = plan.get("analysis") or {}
    missing(errors, "analysis.pain", a.get("pain") or {}, ("who", "where", "happens", "cost", "source"))
    chain = a.get("chain", [])
    if len(chain) < 2 or any(not c.get("need") or not c.get("so") for c in chain):
        errors.append("analysis.chain: at least 2 steps, each with 'need' and 'so'")
    if "non_software" not in a:
        errors.append("analysis.non_software missing (use [] when there is nothing)")
    for x in a.get("non_software", []):
        missing(errors, f"non_software '{x.get('item')}'", x, ("item", "why", "demo"))
    ideas = a.get("ideas", [])
    if not any(i.get("origin") == "stated" for i in ideas):
        errors.append("analysis.ideas: no idea is taken from the request itself")
    for i in ideas:
        label = f"analysis '{i.get('idea')}'"
        missing(errors, label, i, ("idea", "questions", "reasoning", "conclusion"))
        if i.get("origin") not in ("stated", "implied", "context"):
            errors.append(f"{label}: origin must be stated, implied or context")
        if i.get("origin") == "stated" and (not i.get("quote") or i["quote"] not in request):
            errors.append(f"{label}: quote is not verbatim in the request")
        sections = i.get("sections") or []
        if not sections or not all(isinstance(n, int) and 1 <= n <= 11 for n in sections):
            errors.append(f"{label}: sections must be numbers 1-11")
        if len(i.get("options") or []) == 1:
            errors.append(f"{label}: a comparison needs at least 2 options")


ICONS = ('home', 'bell', 'user', 'team', 'plus', 'check', 'x', 'search', 'settings', 'chat', 'camera', 'flag', 'lock', 'calendar', 'clock', 'chart', 'map', 'file', 'wallet', 'back', 'alert')
DESIGN = ("user_moment", "signature", "palette", "type", "rejected_default", "main_screen")


def validate_design(ui, ids, errors):
    """What a machine can check about looks: a stated direction, real alternatives, icons."""
    design = ui.get("design") or {}
    missing(errors, "ui.design", design, DESIGN)
    main = design.get("main_screen")
    if main and main not in ids:
        errors.append(f"ui.design.main_screen: unknown screen '{main}'")
    for i, style in enumerate(ui.get("styles", [])):
        label = f"ui.styles {style.get('id')}"
        if not style.get("idea"):
            errors.append(f"{label}: 'idea' missing")
        overrides = style.get("screens") or {}
        for sid in overrides:
            if sid not in ids:
                errors.append(f"{label}: unknown screen '{sid}'")
        if i and main not in overrides:
            errors.append(f"{label}: needs its own markup for '{main}' (recolouring is not a direction)")
    markup = "".join(s.get("html", "") for s in ui.get("screens", []))
    if "<svg" not in markup and "{{icon:" not in markup:
        errors.append("ui.screens: no icons or drawings (use {{icon:name}} or inline SVG)")
    for name in re.findall(r"\{\{icon:([^}]*)\}\}", json.dumps(ui)):
        if name not in ICONS:
            errors.append(f"unknown icon '{name}'")
    fonts = ui.get("fonts")
    if fonts and not str(fonts).startswith("https://fonts.googleapis.com/"):
        errors.append("ui.fonts: must be a https://fonts.googleapis.com/ stylesheet URL")
    if len(ui.get("layout", [])) > 1 and "@media" not in ui.get("base_css", ""):
        errors.append("ui.base_css: several devices but no @media layout for the wider one")


def validate_ui(plan, options, errors):
    ui = plan.get("ui") or {}
    screens = ui.get("screens", [])
    ids = [s.get("id") for s in screens]
    if not plan.get("no_ui"):
        if not screens:
            errors.append("ui.screens missing (set no_ui: true if there is no interface)")
        if len(ui.get("styles", [])) < 2:
            errors.append("ui.styles: at least 2 styles")
        if len(ids) != len(set(ids)):
            errors.append("ui.screens: duplicate id")
        for key in ("layout", "inventory", "motion"):
            if not ui.get(key):
                errors.append(f"ui.{key} missing")
        for z in ui.get("layout", []):
            missing(errors, f"ui.layout {z.get('device')}", z,
                    ("device", "top", "bottom", "left", "right", "overlay"))
        pages = {x.get("id") for x in ui.get("inventory", [])}
        for need in ("profile", "settings"):
            if need not in pages:
                errors.append(f"ui.inventory: page '{need}' not decided")
        for x in ui.get("inventory", []):
            if "include" not in x or not x.get("why"):
                errors.append(f"ui.inventory '{x.get('page')}': needs 'include' and 'why'")
        validate_design(ui, ids, errors)
    rules = [s["if"] for s in screens if s.get("if")]
    variants = [(s.get("id"), s.get("html", "")) for s in screens]
    variants += [(sid, html) for style in ui.get("styles", []) for sid, html in (style.get("screens") or {}).items()]
    for sid, html in variants:
        rules += re.findall(r'data-if=["\']([^"\']+)', html)
        for target in re.findall(r'data-go=["\']([^"\']+)', html):
            if target not in ids:
                errors.append(f"screen {sid}: data-go to unknown screen '{target}'")
        for attrs, text in re.findall(r"<button([^>]*)>(.*?)</button>", html, re.S):
            if "data-go" not in attrs and "data-toast" not in attrs:
                errors.append(f"screen {sid}: button '{text}' does nothing (add data-go or data-toast)")
    for s in screens:
        zones = s.get("zones") or {}
        if not zones.get("top") or not zones.get("body"):
            errors.append(f"screen {s.get('id')}: zones.top and zones.body required")
    for rule in rules:
        did, _, idx = rule.partition(":")
        if did not in options or not all(i.isdigit() and int(i) < options[did] for i in idx.split(",")):
            errors.append(f"condition '{rule}' matches no decision option")
    for f in plan.get("flows", []):
        for step in f.get("steps", []):
            if step.get("screen") and step["screen"] not in ids:
                errors.append(f"flow '{f.get('name')}': unknown screen '{step['screen']}'")


def validate_tasks(plan, errors):
    tasks = {}
    for m in plan.get("modules", []):
        for f in m.get("features", []):
            for t in f.get("tasks", []):
                tid = t.get("id")
                if not tid or tid in tasks:
                    errors.append(f"empty or duplicate task id: {tid}")
                    continue
                tasks[tid] = t
    if not tasks:
        errors.append("no tasks")
    for tid, t in tasks.items():
        for key in ("title", "output", "check"):
            if not str(t.get(key, "")).strip():
                errors.append(f"{tid}: missing '{key}', not an atomic task")
        if t.get("status", "todo") not in STATUSES:
            errors.append(f"{tid}: invalid status")
        if t.get("status") == "done" and not str(t.get("evidence", "")).strip():
            errors.append(f"{tid}: done without evidence")
        for dep in t.get("depends", []):
            if dep not in tasks:
                errors.append(f"{tid}: depends on unknown task '{dep}'")
    seen, path = set(), set()

    def visit(tid):
        if tid in path:
            errors.append(f"dependency cycle at {tid}")
            return
        if tid in seen or tid not in tasks:
            return
        path.add(tid)
        for dep in tasks[tid].get("depends", []):
            visit(dep)
        path.discard(tid)
        seen.add(tid)

    for tid in tasks:
        visit(tid)
    planned = [t for p in plan.get("phases", []) for t in p.get("tasks", [])]
    for tid in tasks:
        if planned.count(tid) != 1:
            errors.append(f"{tid}: must be in exactly one phase")
    for tid in planned:
        if tid not in tasks:
            errors.append(f"phases mention unknown task: {tid}")


def validate(plan):
    errors = [f"missing field '{key}'" for key in REQUIRED if key not in plan]
    options = {d.get("id"): len(d.get("options", [])) for d in plan.get("decisions", [])}
    for d in plan.get("decisions", []):
        if d.get("section") not in ("scope", "arch", "nfr", "release"):
            errors.append(f"decision {d.get('id')}: section must be scope, arch, nfr or release")
        if len(d.get("options", [])) < 2:
            errors.append(f"decision {d.get('id')}: at least 2 options")
    for s in plan.get("stack", []):
        missing(errors, f"stack {s.get('id')}", s, ("id", "name", "why"))
        if len(s.get("options", [])) < 2:
            errors.append(f"stack {s.get('id')}: at least 2 technologies")
    for r in plan.get("research", []):
        missing(errors, f"research '{r.get('question')}'", r, ("sources", "change"))
        if r.get("kind") not in ("fix", "suggest", "skip"):
            errors.append(f"research '{r.get('question')}': kind must be fix, suggest or skip")
    for c in plan.get("costs", []):
        missing(errors, f"costs '{c.get('item')}'", c, ("item", "free", "paid", "source"))
    ref = plan.get("reference")
    if ref:
        missing(errors, "reference", ref, ("product", "difference", "items", "domain"))
        for x in ref.get("items", []):
            label = f"reference '{x.get('feature')}'"
            missing(errors, label, x, ("feature", "becomes", "why", "phase"))
            if x.get("verdict") not in ("keep", "change", "drop", "add"):
                errors.append(f"{label}: verdict must be keep, change, drop or add")
    validate_analysis(plan, errors)
    validate_ui(plan, options, errors)
    validate_tasks(plan, errors)
    return errors


def validate_erd(erd):
    errors, columns, tables = [], {}, set()
    for t in erd.get("tables", []):
        tn = t.get("name", "")
        if not NAME.match(tn) or tn in tables:
            errors.append(f"erd: bad or duplicate table name '{tn}'")
        tables.add(tn)
        if not t.get("meaning"):
            errors.append(f"erd {tn}: missing meaning")
        own = set()
        for c in t.get("columns", []):
            cn = c.get("name", "")
            if not NAME.match(cn) or cn in own:
                errors.append(f"erd {tn}: bad or duplicate column name '{cn}'")
            own.add(cn)
            columns[f"{tn}.{cn}"] = c
            if c.get("type") not in TYPES:
                errors.append(f"erd {tn}.{cn}: unsupported type '{c.get('type')}'")
            if c.get("type") == "enum" and not c.get("values"):
                errors.append(f"erd {tn}.{cn}: enum without values")
            if not c.get("meaning"):
                errors.append(f"erd {tn}.{cn}: missing meaning")
        if not any(c.get("pk") for c in t.get("columns", [])):
            errors.append(f"erd {tn}: no primary key")
        for i in t.get("indexes", []):
            if not set(i.get("columns", [])) <= own:
                errors.append(f"erd {tn}: index on unknown column")
    for r in erd.get("relations", []):
        a, b = columns.get(r.get("from")), columns.get(r.get("to"))
        label = f"erd relation {r.get('from')} -> {r.get('to')}"
        if not a or not b:
            errors.append(f"{label}: unknown column")
            continue
        if a.get("type") != b.get("type"):
            errors.append(f"{label}: type mismatch")
        if not (b.get("pk") or b.get("unique")):
            errors.append(f"{label}: target must be a primary key or unique")
        if r.get("onDelete") == "set null" and not a.get("nullable"):
            errors.append(f"{label}: set null on a non-nullable column")
        missing(errors, label, r, ("cardinality", "onDelete", "meaning"))
    if not erd.get("tables"):
        errors.append("erd: no tables")
    return errors


def build(src):
    """Return the path of the rendered page, or raise ValueError listing every problem."""
    src = Path(src)
    plan = json.loads(src.read_text(encoding="utf-8"))
    errors = validate(plan)
    if not plan.get("no_data"):
        erd_path = src.with_name("erd.json")
        if not erd_path.exists():
            errors.append("erd.json missing (set no_data: true if nothing is stored)")
        else:
            plan["erd"] = json.loads(erd_path.read_text(encoding="utf-8"))
            errors += validate_erd(plan["erd"])
    if errors:
        raise ValueError("plan has errors:\n- " + "\n- ".join(errors))
    data = json.dumps(plan, ensure_ascii=False).replace("<", "\\u003c")
    out = src.with_suffix(".html")
    out.write_text(TEMPLATE.read_text(encoding="utf-8").replace("__PLAN_JSON__", data), encoding="utf-8")
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: build.py <plan.json>")
    try:
        print(build(sys.argv[1]))
    except ValueError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
