# Database pattern: SQLite by default, Postgres through one variable

```
DB_DRIVER=sqlite     # default when empty; DATABASE_URL defaults to file:./data/app.db
DB_DRIVER=postgres   # DATABASE_URL required
```

Any other value, or a missing required variable, stops startup and names the variable.

## Layout

```
db/
  index.ts          reads DB_DRIVER, returns the repository; the only place a driver is chosen
  repository.ts     interface the rest of the app uses
  sqlite/           schema, migrations, repository
  postgres/         schema, migrations, repository
  contract.test.ts  one test suite, run against both
```

Code outside `db/` imports no driver or schema. With a non-TypeScript backend keep the pattern and use that language's ORM and migration tool.

## Why

- ORMs such as Drizzle declare SQLite and Postgres tables differently, so each side has its own schema and migrations. The contract test keeps them from drifting.
- Types follow the mapping in `erd-format.md`; both schemas match `erd.json`.
- Postgres can be tested with PGlite, without a server.
- Changing the variable does not move data. Tell the user, and offer export/import or a script.
- Serverless platforms do not keep local files, so deploying there requires Postgres. A VPS or own machine with a persistent disk can use SQLite.
