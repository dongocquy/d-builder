# erd.json: the data model

Lives beside `plan.json` and is the source of truth for schema and migrations.

```json
{
  "tables": [
    {
      "name": "transactions",
      "meaning": "what one row is in real life",
      "columns": [
        {"name": "id", "type": "uuid", "pk": true, "meaning": "..."},
        {"name": "amount", "type": "bigint", "meaning": "unit and allowed range"},
        {"name": "note", "type": "text", "nullable": true, "meaning": "..."},
        {"name": "kind", "type": "enum", "values": ["income", "expense"], "meaning": "..."}
      ],
      "indexes": [{"columns": ["spent_on"], "unique": false, "why": "which query needs it"}]
    }
  ],
  "relations": [
    {"from": "transactions.category_id", "to": "categories.id", "cardinality": "n-1",
     "onDelete": "restrict | cascade | set null", "meaning": "read it as a sentence"}
  ]
}
```

Columns are `NOT NULL` unless `"nullable": true`; add `"unique"` or `"default"` as needed. For a composite key put `pk` on each column. Names are `snake_case`.

## Types

Only types that mean the same on SQLite and Postgres:

| type | SQLite | Postgres | use for |
|---|---|---|---|
| uuid | text | uuid | keys |
| text | text | text | strings |
| integer | integer | integer | counts, up to about 2.1 billion |
| bigint | integer | bigint | money, large numbers |
| boolean | integer | boolean | true/false |
| date | text `YYYY-MM-DD` | date | calendar days |
| datetime | integer (epoch ms) | timestamptz | instants, UTC |
| enum | text + check | text + check | fixed sets |

Everything stored needs a table here, including sessions, failed-login counters and logs. Walk every flow and task to find missing tables or columns.
