# plan.json

The data model is separate, see `erd-format.md`. A complete working example: `examples/expense-tracker/` in the repository.

```json
{
  "title": "Product name", "version": 1, "approved": false,
  "lang": "en", "labels": {},
  "summary": "2-3 sentences: what it does, for whom",
  "request": "the user's request, verbatim",
  "analysis": {
    "pain": {"who": "", "where": "", "happens": "", "cost": "", "source": "observed | told by user | assumed", "ask": []},
    "analogies": [{"like": "", "borrow": "", "differs": ""}],
    "chain": [{"need": "", "so": ""}],
    "gap": [{"existing": "", "misses": ""}],
    "non_software": [{"item": "", "why": "", "demo": "how it is simulated at first"}],
    "ideas": [{"idea": "", "origin": "stated | implied | context", "quote": "required when stated, copied from request",
      "questions": [""], "reasoning": "", "options": [{"option": "", "gain": "", "cost": ""}],
      "conclusion": "", "sections": [1]}],
    "conflicts": [{"between": "", "resolution": ""}]
  },
  "problem": {"pain": "", "goal": "", "success": ["measurable"]},
  "users": [{"role": "", "jobs": [""], "device": ""}],
  "scope": {"in": [{"item": "", "priority": "Must | Should | Could"}], "out": [""]},
  "stack": [{"id": "web", "name": "Web app", "why": "", "enabled": true, "required": false,
    "options": [{"label": "recommended, with language", "why": ""}, {"label": "", "why": ""}]}],
  "reference": {"product": "X", "difference": "",
    "items": [{"feature": "", "verdict": "keep | change | drop | add", "becomes": "", "why": "", "phase": ""}],
    "domain": [{"topic": "", "answer": ""}]},
  "flows": [{"name": "", "steps": [{"text": "", "screen": "home"}]}],
  "ui": {
    "device": "phone",
    "layout": [{"device": "Phone", "top": "", "bottom": "", "left": "unused", "right": "unused", "overlay": ""}],
    "inventory": [{"id": "profile", "page": "Profile", "include": false, "why": ""},
                  {"id": "settings", "page": "Settings", "include": true, "why": ""}],
    "motion": [{"where": "", "effect": "", "why": ""}],
    "brand": {"names": [{"name": "", "slogan": ""}], "colors": [{"name": "Teal", "value": "#0b7a5f"}]},
    "design": {"user_moment": "", "signature": "", "palette": "", "type": "", "rejected_default": "", "main_screen": "home"},
    "fonts": "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;800&display=swap",
    "styles": [{"id": "A", "name": "recommended", "idea": "", "why": "good for; gives up", "css": ""},
               {"id": "B", "name": "", "idea": "", "why": "", "css": "", "screens": {"home": "<main>different markup</main>"}},
               {"id": "C", "name": "", "idea": "", "why": "", "css": "", "screens": {"home": "<main>different markup</main>"}}],
    "base_css": "layout shared by all styles",
    "screens": [{"id": "home", "name": "", "note": "", "zones": {"top": "", "body": "", "bottom": "", "left": "", "right": "", "actions": "", "states": ""},
      "html": "<button data-go=\"home\">OK</button>"}]
  },
  "architecture": {"layers": [{"name": "", "items": [""]}]},
  "nfr": [{"topic": "Security | Performance | Backup", "requirement": "", "check": ""}],
  "decisions": [{"id": "D1", "section": "scope | arch | nfr | release", "topic": "", "question": "",
    "options": [{"label": "recommended first", "why": ""}, {"label": "", "why": "when to pick it"}]}],
  "modules": [{"id": "M1", "name": "", "goal": "", "features": [{"id": "F1", "name": "", "flow": [], "data": [], "errors": [],
    "tasks": [{"id": "T1", "title": "", "output": "", "check": "", "depends": [], "status": "todo", "evidence": ""}]}]}],
  "phases": [{"name": "", "result": "", "tasks": ["T1"]}],
  "testing": {"auto": [""], "acceptance": [""]},
  "release": [{"topic": "", "how": ""}],
  "costs": [{"item": "", "free": "", "paid": "", "source": "https://..."}],
  "risks": [{"risk": "", "mitigation": ""}],
  "assumptions": [""],
  "research": [{"question": "", "finding": "", "kind": "fix | suggest | skip", "change": "", "sources": ["https://..."]}],
  "risky_actions": [{"id": "R1", "action": "", "impact": ""}],
  "log": []
}
```

`status`: `todo`, `doing`, `done`, `blocked`. `done` requires `evidence`. Raise `version` whenever scope or decisions change after the user has seen the page.

## Translating the page

The page's own text is English. For another language set `lang` and map each English string to its translation in `labels`, for example `{"Copy decisions": "...", "Interface": "..."}`. The strings are the arguments of `tr('...')` in `assets/plan-template.html`; missing ones stay in English. The approval block keeps English keys so it is always readable by the agent.

## Screens that follow decisions

`data-if="D1:0"` on an element, or `"if": "D1:0,1"` on a screen, shows it only while that decision has one of those option indexes (from 0). Tag every part of the interface a decision changes, or the user approves a wrong screen.

## After approval

Set `"chosen": <index>` on each decision, `ui.chosen: {name, slogan, color, style}`, `enabled` and `chosen` (or `other`) on each `stack` entry, and `"allowed": true` on ticked risky actions.

## Icons

Write `{{icon:name}}` in screen HTML; the page draws it (22px, inherits colour, class `ic`). Names: `home`, `bell`, `user`, `team`, `plus`, `check`, `x`, `search`, `settings`, `chat`, `camera`, `flag`, `lock`, `calendar`, `clock`, `chart`, `map`, `file`, `wallet`, `back`, `alert`.
