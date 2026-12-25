# grocery-aisle-mcp

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-ricco020-grocery-aisle-mcp-0960e8eb/badge.svg)](https://www.tensorblock.co/mcp/servers/github-ricco020-grocery-aisle-mcp-0960e8eb)

A small [Model Context Protocol](https://modelcontextprotocol.io) server that sorts a grocery list by supermarket section, in the order you walk the store, and tells you where hard-to-find items usually are.

- One Python file, standard library only (Python 3.8+), runs over stdio.
- Read-only: no network calls, no storage, no API key.
- Data: 64 hard-to-find items (tahini, capers, nutritional yeast, ghee, cream of tartar...) from the [What aisle is it in? finder](https://z-ax.com/grocerylist/what-aisle-is-it-in/), plus a keyword dictionary of common grocery items in 16 sections.

## Tools

| Tool | What it does |
| --- | --- |
| `grocery_sort_by_aisle` | Groups a list (array or comma or newline separated string) into sections in a typical walking order (produce, bakery, deli, meat and seafood, dairy and eggs, pantry, baking, condiments, international, natural foods, snacks, drinks, frozen, household, personal care, baby and pet). Returns the sections, a printable checklist, unmatched items and where-to-look tips. Optional `store_layout` reorders sections to follow your store. |
| `where_is_item` | Returns the usual section of one item, with a where-to-look tip for hard-to-find items. |

Aisle numbers differ between stores: the sections follow a typical supermarket layout, not a specific chain.

## Install

```bash
git clone https://github.com/ricco020/grocery-aisle-mcp
```

Claude Desktop (`claude_desktop_config.json`) or any stdio MCP client:

```json
{
  "mcpServers": {
    "grocery-aisle": { "command": "python3", "args": ["/path/to/grocery-aisle-mcp/server.py"] }
  }
}
```

Claude Code: `claude mcp add grocery-aisle -- python3 /path/to/grocery-aisle-mcp/server.py`

## Try it

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"grocery_sort_by_aisle","arguments":{"items":"milk, bananas, tahini, frozen peas, dish soap"}}}' | python3 server.py
```

## Related

The same sorting powers the Android app [Grocery List: By Aisle, Simple](https://play.google.com/store/apps/details?id=com.play3rs.grocerylist&referrer=utm_source%3Dgithub%26utm_medium%3Dmcp%26utm_campaign%3Dgrocerylist_mcp) (free with ads, optional Pro by weekly subscription or one-time unlock).

## License

MIT
