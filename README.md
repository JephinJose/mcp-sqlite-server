# MCP SQLite Server

A small MCP (Model Context Protocol) server that lets an AI assistant query a sample SQLite database. It exposes three tools and one resource over stdio.

## Tools

- `list_tables()`: shows all tables in the database
- `describe_table(name)`: returns the schema for a table
- `query(sql)`: runs a read-only query (only `SELECT` and `WITH` are allowed, everything else is rejected)

And one resource: `sqlite://schema` for the full database schema.

## Setup

```bash
pip install -r requirements.txt
python seed.py     # builds sample.db with toy e-commerce data
python server.py   # starts the MCP server over stdio
```

## Verified working

```
tables: ['customers', 'orders', 'products']

describe_table('customers'):
  id           INTEGER  primary key
  name         TEXT     not null
  email        TEXT
  country      TEXT
  signup_date  TEXT

query("SELECT category, COUNT(*) as n, ROUND(AVG(price),2) as avg_price FROM products GROUP BY category"):
  Electronics   3   64.66
  Grocery       2   15.25
  Furniture     2   284.0
  Stationery    1   7.25

query("DROP TABLE customers"):
  {"error": "only SELECT / WITH queries are allowed"}
```

## Hooking it into an MCP client

Point your client's MCP config at this server, for example with Claude Desktop's `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "sqlite-sample": {
      "command": "python",
      "args": ["/abs/path/to/server.py"]
    }
  }
}
```

Restart the client, then ask something like "what tables are in the sqlite-sample db?"

## Notes

MCP over stdio means the server's stdout is reserved for protocol messages. Any logging in `server.py` goes to stderr instead of `print`, otherwise it corrupts the protocol stream.
