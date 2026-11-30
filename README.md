# Shops — Elyzium

**English** · [Українська](README.uk.md)

Buy and sell items for iron, gold and diamonds.

## Features
- Categories incl. netherite, enchanted books, potions, redstone, rare blocks
- English item names from the game for non-Ukrainian players

## Installation
1. Open **Releases** on the right and download **`endstone_shops-1.0.0-py3-none-any.whl`** from the latest release.
2. Copy the `.whl` file into the `plugins/` folder of your [Endstone](https://github.com/EndstoneMC/endstone) server.
3. Restart the server. In the console you should see `Enabling shops`.

**Requirements:** Endstone 0.11 or newer, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Other Elyzium plugins
- **elyzium-economy** — required

## Commands
| Command | What it does | Usage |
|---|---|---|
| `/shop` | Server shops | `/shop`<br>`/shop reload` |

## Permissions
| Permission | Gives | Default |
|---|---|---|
| `shops.use` | Open shops | everyone |
| `shops.admin` | Reload the shop catalogue | nobody (grant it) |

Grant permissions with any permission plugin (on Elyzium: [elyzium-ranks](https://github.com/Maxim6321ua/elyzium-ranks), `/rank`).

## Configuration
The default config is `src/endstone_shops/config.toml`; on first start it is copied to `plugins/shops/config.toml` in the server folder (edit it there, then restart). Comments in the file are in Ukrainian. Top-level sections/options: `categories`, `items`.

## Languages
Every text is a lang key `ely.*`: players whose game is in Ukrainian see Ukrainian, everyone else sees English. Server-side texts use the `lang.json` bundled in the wheel. Forms and translatable chat messages are translated by the client, so install the **Elyzium Texts** resource pack from [elyzium-i18n](https://github.com/Maxim6321ua/elyzium-i18n) (without it players see raw keys like `ely.arena.title`).

## Notes
Requires elyzium-economy.

## Building from source
```bash
pip install build
python -m build --wheel   # the wheel appears in dist/
```

---
Private repository of Timoxa Craft Studio (TCS). Part of the Elyzium Network plugin set.
