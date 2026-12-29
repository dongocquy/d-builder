# d-builder

An agent skill that turns a short request, or a described pain point, into software with a single approval in the middle.

You say what you need. The agent breaks the request down, analyses it, and produces one HTML review page with every decision already proposed and a clickable preview of the interface. You adjust what you want and press **Confirm and send**; the agent receives your choices and builds it. (A local server on 127.0.0.1 carries them back. **Copy decisions** and paste still works.)

## Interface quality

Before any HTML the agent writes a design direction (the user's moment, one signature element from their world, palette, typeface), draws three directions that differ in layout, then screenshots and criticises them. The validator rejects recoloured copies and screens without icons. It cannot judge beauty; that is what your choice on the page is for.

## How it works

1. **Break down** the request: pain, analogies from other fields, a "what does that require?" chain, gaps in existing solutions, things beyond software (devices, operating rules).
2. **Analyse** from overview to atomic tasks.
3. **Compare** with a reference product when you ask for "something like X but for Y".
4. **Check** the draft against documentation and other sources.
5. **Review:** one page, you approve once.
6. **Build:** task by task, each with a pass/fail check and recorded evidence.

The review page has 11 sections: problem and users, scope and priority, user flows, interface, architecture and data, security/performance/backup, build plan, testing and acceptance, release and operations, risks and assumptions, sign-off.

On it you can choose which parts to build (backend, web, mobile, desktop, database) and with what technology, the app name, slogan, colour and visual style, and which risky actions (spending money, deleting data, deploying) are allowed. Nothing risky is allowed unless ticked.

## Install

Requires Python 3 and an agent that supports [Agent Skills](https://agentskills.io), such as Claude Code.

```sh
git clone https://github.com/dongocquy/d-builder.git
mkdir -p ~/.claude/skills
cp -R d-builder/skills/d-builder ~/.claude/skills/
```

For one project only, copy it to `.claude/skills/` inside that project.

## Use

```
/d-builder build me a personal expense tracker app
/d-builder players on our golf course keep getting stuck waiting for each other
/d-builder an internal social network for a 300-person company, with departments
```

The agent writes `docs/d-builder/plan.json`, `erd.json` and `plan.html` in your project. You can write in any language; the page is translated by the agent.

## Try the page without an agent

```sh
python3 skills/d-builder/scripts/build.py examples/expense-tracker/plan.json
```

Open `examples/expense-tracker/plan.html`.

## Layout

```
skills/d-builder/
  SKILL.md              the workflow the agent follows
  references/           plan and data model formats, UI guide, database pattern
  scripts/build.py      validates the plan and renders the page
  scripts/review.py     serves the page locally and receives the confirmation
  assets/               page template
examples/expense-tracker/   a complete small plan
tests/                      validator tests
```

```sh
python3 -m unittest discover tests
```

## Limitations

- The validator checks structure, not quality. It can reject a task with no check; it cannot tell whether the reasoning is good.
- The planning and review stages are what has been exercised. Running a whole approved plan to a finished product has not yet been verified.
- The page has been checked in headless Chrome on macOS only.

## License

[MIT](LICENSE)
