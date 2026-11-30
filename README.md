# Shops — Elyzium

Buy and sell items for iron, gold and diamonds.

> 🇺🇦 Магазини: купівля й продаж предметів за баланс заліза, золота і діамантів

Part of the **Elyzium Network** plugin set by Timoxa Craft Studio (Minecraft Bedrock, [Endstone](https://github.com/EndstoneMC/endstone)).

## Features
- Categories incl. netherite, enchanted books, potions, redstone, rare blocks
- English item names from the game for non-Ukrainian players

## Install
1. Download `endstone_shops-1.0.0-py3-none-any.whl` from the latest **Release** of this repo.
2. Put the `.whl` file into the `plugins/` folder of your Endstone server.
3. Restart the server. The config appears in `plugins/shops/config.toml` (the plugin data folder) on first start.

Requirements: Endstone 0.11+, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Works with
- **elyzium-economy** (required)

## Commands
- `/shop`
- `/shop reload`

## Permissions
| Permission | Description | Default |
|---|---|---|
| `shops.use` | Відкриття магазинів | True |
| `shops.admin` | Перезавантаження каталогу магазинів | False |

## Languages
Texts are lang keys `ely.*`: Ukrainian for players whose game is in Ukrainian, English for everyone else. Server-side texts come from the bundled `lang.json`; forms and chat texts sent as translatable keys need the **Elyzium Texts** resource pack (repo `elyzium-i18n`, or the `elyzium-leaderboards-pack` RP).
## Notes
Requires elyzium-economy.

## Build from source
```bash
pip install build
python -m build --wheel
```
The wheel is written to `dist/`.

---
Private repository of Timoxa Craft Studio. Version 1.0.0.
