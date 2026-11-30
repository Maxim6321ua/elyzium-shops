from endstone import Player
from endstone.command import Command, CommandSender
from endstone.plugin import Plugin

from . import ui
from .catalog import load
from .i18n import T

__all__ = ["ShopsPlugin"]


class ShopsPlugin(Plugin):
    prefix = "Shops"
    api_version = "0.11"
    depend = ["economy"]

    commands = {
        "shop": {
            "description": "ely.cmd.shop",
            "usages": ["/shop", "/shop reload"],
            "permissions": ["shops.use"],
        }
    }

    permissions = {
        "shops.use": {
            "description": "Відкриття магазинів",
            "default": True,
        },
        "shops.admin": {
            "description": "Перезавантаження каталогу магазинів",
            "default": False,
            "children": {"shops.use": True},
        },
    }

    def on_enable(self) -> None:
        self.save_default_config()
        self.catalog = load(self.logger, self.config or {})
        self.get_command("shop").executor = self
        self.logger.info(f"Магазин: {len(self.catalog.offers)} товарів")
        self.server.scheduler.run_task(self, self.self_test, delay=40)

    def economy(self):
        try:
            plugin = self.server.plugin_manager.get_plugin("economy")
        except Exception:
            return None
        if plugin is None or not plugin.is_enabled:
            return None
        return plugin

    def self_test(self) -> None:
        """Builds every potion / enchanted offer once, so a wrong id or level shows up in the log at start."""
        from .trade import make_stack

        bad = []
        special = [offer for offer in self.catalog.offers if offer.special]
        for offer in special:
            try:
                stack = make_stack(offer.item, 1, offer.data, offer.enchants)
                if offer.enchants and not stack.item_meta.has_enchants:
                    bad.append(f"{offer.id} (без зачарувань)")
            except Exception as error:
                bad.append(f"{offer.id} ({error})")
        if bad:
            self.logger.error("Магазин: не створюються товари: " + ", ".join(bad))
        else:
            self.logger.info(f"Магазин: самоперевірка зілля й зачарувань пройдена ({len(special)})")

    # ---- names in the player's language ----

    ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V"}

    def _vanilla(self, key: str, locale: str = "en_US") -> str:
        try:
            text = self.server.language.translate(key, None, locale)
            return text if text and text != key else ""
        except Exception:
            return ""

    def offer_name(self, offer, lang: str) -> str:
        """Ukrainian: the name from config.toml. Any other language: the game's own English item name
        (with the enchantment for books), cached per offer."""
        if lang == "uk":
            return offer.name
        cache = self.__dict__.setdefault("_en_names", {})
        if offer.id in cache:
            return cache[offer.id]
        name = ""
        try:
            from .trade import make_stack
            stack = make_stack(offer.item, 1, offer.data, offer.enchants)
            for key in (getattr(stack, "translation_key", ""), getattr(stack.type, "translation_key", "")):
                if key:
                    name = self._vanilla(key)
                    if name:
                        break
            if offer.enchants:
                parts = []
                for enchant, level in stack.item_meta.enchants.items():
                    ename = self._vanilla(enchant.translation_key) or str(enchant.id).split(":")[-1].replace("_", " ").title()
                    parts.append(f"{ename} {self.ROMAN.get(level, level)}")
                name = (name + ": " if name else "") + ", ".join(parts)
        except Exception:
            pass
        name = name or offer.item.split(":")[-1].replace("_", " ").title()
        cache[offer.id] = name
        return name

    def group_name(self, category_id: str, group: str, lang: str) -> str:
        """Groups are enchantment names (books): in English the enchantment of the group's first book."""
        if lang == "uk":
            return group
        offers = self.catalog.of_group(category_id, group)
        if not offers or not offers[0].enchants:
            return group
        name = self.offer_name(offers[0], lang)
        name = name.split(": ", 1)[-1]
        return name.rsplit(" ", 1)[0] if name.endswith((" I", " II", " III", " IV", " V")) else name

    def reload_catalog(self) -> int:
        self.catalog = load(self.logger, self.reload_config() or {})
        return len(self.catalog.offers)

    def on_command(self, sender: CommandSender, command: Command, args: list[str]) -> bool:
        if args and args[0].lower() == "reload":
            if isinstance(sender, Player) and not sender.has_permission("shops.admin"):
                sender.send_message(T('ely.shops.__init__.on_command.3'))
                return True
            count = self.reload_catalog()
            sender.send_message(T('ely.shops.__init__.on_command.1', count))
            return True
        if not isinstance(sender, Player):
            sender.send_message(T('ely.shops.__init__.on_command.2'))
            return True
        ui.open_menu(self, sender)
        return True
