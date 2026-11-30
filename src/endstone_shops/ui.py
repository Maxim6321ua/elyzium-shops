import json

from endstone import Player
from endstone.form import ActionForm, ModalForm, TextInput

from . import trade
from .catalog import Offer
from .i18n import T, lang_of, tr

ICON_BACK = "textures/items/arrow"
ICON_CANCEL = "textures/ui/cancel"
PRESETS = (1, 16, 64)


# Шляхи з ванільного атласу клієнта, а не сучасні id предметів.
# Наприклад дерев'яний меч лежить у textures/items/wood_sword, а не wooden_sword.
_TOOL_PREFIX = {"wooden": "wood", "golden": "gold"}
_ARMOR_PREFIX = {"golden": "gold"}
_SILVER = {"light_gray": "silver"}

_ICONS = {
    "baked_potato": "textures/items/potato_baked",
    "cooked_beef": "textures/items/beef_cooked",
    "cooked_porkchop": "textures/items/porkchop_cooked",
    "cooked_chicken": "textures/items/chicken_cooked",
    "cooked_mutton": "textures/items/mutton_cooked",
    "cooked_cod": "textures/items/fish_cooked",
    "cooked_salmon": "textures/items/fish_salmon_cooked",
    "golden_carrot": "textures/items/carrot_golden",
    "golden_apple": "textures/items/apple_golden",
    "beef": "textures/items/beef_raw",
    "porkchop": "textures/items/porkchop_raw",
    "chicken": "textures/items/chicken_raw",
    "mutton": "textures/items/mutton_raw",
    "rabbit": "textures/items/rabbit_raw",
    "cod": "textures/items/fish_raw",
    "salmon": "textures/items/fish_salmon_raw",
    "wheat_seeds": "textures/items/seeds_wheat",
    "beetroot_seeds": "textures/items/seeds_beetroot",
    "poisonous_potato": "textures/items/potato_poisonous",
    "sugar_cane": "textures/items/reeds",
    "cocoa_beans": "textures/items/dye_powder_brown",
    "melon_slice": "textures/items/melon",
    "melon": "textures/blocks/melon_side",
    "pumpkin": "textures/blocks/pumpkin_side",
    "cactus": "textures/blocks/cactus_side",
    "brown_mushroom": "textures/blocks/mushroom_brown",
    "red_mushroom": "textures/blocks/mushroom_red",
    "milk_bucket": "textures/items/bucket_milk",
    "redstone": "textures/items/redstone_dust",
    "lapis_lazuli": "textures/items/dye_powder_blue_new",
    "slime_ball": "textures/items/slimeball",
    "bow": "textures/items/bow_standby",
    "crossbow": "textures/items/crossbow_standby",
    "shield": "textures/entity/shield",
    "brick": "textures/items/brick",
    "cobblestone": "textures/blocks/cobblestone",
    "stone": "textures/blocks/stone",
    "deepslate": "textures/blocks/deepslate/deepslate",
    "cobbled_deepslate": "textures/blocks/deepslate/cobbled_deepslate",
    "sand": "textures/blocks/sand",
    "gravel": "textures/blocks/gravel",
    "dirt": "textures/blocks/dirt",
    "netherrack": "textures/blocks/netherrack",
    "stone_bricks": "textures/blocks/stonebrick",
    "glass": "textures/blocks/glass",
    "sandstone": "textures/blocks/sandstone_normal",
    "bricks": "textures/blocks/brick",
    "glass_pane": "textures/blocks/glass_pane_top",
    "obsidian": "textures/blocks/obsidian",
    "crying_obsidian": "textures/blocks/crying_obsidian",
    "torch": "textures/blocks/torch_on",
    "oak_log": "textures/blocks/log_oak",
    "spruce_log": "textures/blocks/log_spruce",
    "birch_log": "textures/blocks/log_birch",
    "jungle_log": "textures/blocks/log_jungle",
    "acacia_log": "textures/blocks/log_acacia",
    "dark_oak_log": "textures/blocks/log_big_oak",
    "mangrove_log": "textures/blocks/mangrove_log_side",
    "cherry_log": "textures/blocks/cherry_log_side",
    "oak_planks": "textures/blocks/planks_oak",
    "spruce_planks": "textures/blocks/planks_spruce",
    "birch_planks": "textures/blocks/planks_birch",
    "jungle_planks": "textures/blocks/planks_jungle",
    "acacia_planks": "textures/blocks/planks_acacia",
    "dark_oak_planks": "textures/blocks/planks_big_oak",
    "mangrove_planks": "textures/blocks/mangrove_planks",
    "cherry_planks": "textures/blocks/cherry_planks",
    "pale_oak_log": "textures/blocks/pale_oak_log_side",
    "pale_oak_planks": "textures/blocks/pale_oak_planks",
    "crimson_stem": "textures/blocks/huge_fungus/crimson_log_side",
    "crimson_planks": "textures/blocks/huge_fungus/crimson_planks",
    "bucket": "textures/items/bucket_empty",
    "water_bucket": "textures/items/bucket_water",
    "lava_bucket": "textures/items/bucket_lava",
    "oak_sapling": "textures/blocks/sapling_oak",
    "spruce_sapling": "textures/blocks/sapling_spruce",
    "birch_sapling": "textures/blocks/sapling_birch",
    "jungle_sapling": "textures/blocks/sapling_jungle",
    "acacia_sapling": "textures/blocks/sapling_acacia",
    "dark_oak_sapling": "textures/blocks/sapling_roofed_oak",
    "mangrove_propagule": "textures/blocks/mangrove_propagule",
    "cherry_sapling": "textures/blocks/cherry_sapling",
    "pale_oak_sapling": "textures/blocks/pale_oak_sapling",
    "azalea": "textures/blocks/azalea_side",
    "flowering_azalea": "textures/blocks/flowering_azalea_side",
    "crimson_fungus": "textures/blocks/crimson_fungus",
    "warped_fungus": "textures/blocks/warped_fungus",
    "cat_spawn_egg": "textures/items/spawn_eggs/spawn_egg_cat",
    "poplar_log": "textures/blocks/poplar_log_side",
    "poplar_wood": "textures/blocks/poplar_log_side",
    "stripped_poplar_log": "textures/blocks/stripped_poplar_log_side",
    "poplar_planks": "textures/blocks/poplar_planks",
    "poplar_sapling": "textures/blocks/poplar_sapling",
    "orange_poplar_leaves": "textures/blocks/orange_poplar_leaves",
    "yellow_poplar_leaves": "textures/blocks/yellow_poplar_leaves",
    "red_poplar_leaves": "textures/blocks/red_poplar_leaves",
}


def _silver(color: str) -> str:
    return _SILVER.get(color, color)


def icon_for(item_id: str) -> str:
    name = item_id.split(":", 1)[-1]
    if name in _ICONS:
        return _ICONS[name]
    for kind in ("sword", "pickaxe", "axe", "shovel", "hoe"):
        suffix = "_" + kind
        if name.endswith(suffix):
            material = _TOOL_PREFIX.get(name[: -len(suffix)], name[: -len(suffix)])
            return f"textures/items/{material}_{kind}"
    for kind in ("helmet", "chestplate", "leggings", "boots"):
        suffix = "_" + kind
        if name.endswith(suffix):
            material = _ARMOR_PREFIX.get(name[: -len(suffix)], name[: -len(suffix)])
            return f"textures/items/{material}_{kind}"
    if name.endswith("_concrete_powder"):
        return f"textures/blocks/concrete_powder_{_silver(name[: -len('_concrete_powder')])}"
    if name.endswith("_concrete"):
        return f"textures/blocks/concrete_{_silver(name[: -len('_concrete')])}"
    if name.endswith("_terracotta"):
        return f"textures/blocks/hardened_clay_stained_{_silver(name[: -len('_terracotta')])}"
    if name.endswith("_wool"):
        return f"textures/blocks/wool_colored_{_silver(name[: -len('_wool')])}"
    return f"textures/items/{name}"


def _values(data: str) -> list:
    try:
        parsed = json.loads(data)
    except (TypeError, ValueError):
        return []
    return parsed if isinstance(parsed, list) else []


def _to_int(value) -> int | None:
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None


def _balances(economy, player: Player) -> str:
    balances = economy.balances(player)
    lines = []
    for currency in ("iron", "gold", "diamond"):
        info = economy.currencies[currency]
        amount = f"{balances.get(currency, 0):,}".replace(",", " ")
        name = info["name"] if lang_of(player) == "uk" else {"iron": "Iron", "gold": "Gold", "diamond": "Diamonds"}[currency]
        lines.append(f"§f{info.get('glyph', '')} {info['color']}{name}§7: §f{amount}")
    return "\n".join(lines)


def open_menu(plugin, player: Player, on_back=None, notice: str = "") -> None:
    economy = plugin.economy()
    if economy is None:
        player.send_message(T('ely.shops.ui.open_menu.3'))
        return
    lang = lang_of(player)
    parts = [tr(player, "ely.shops.menu.intro")]
    if notice:
        parts.insert(0, notice)
    parts.extend(["", _balances(economy, player)])
    form = ActionForm(title=T('ely.shops.ui.open_menu.1'), content="\n".join(parts))
    shown = False
    for category in plugin.catalog.categories:
        if not plugin.catalog.of_category(category.id):
            continue
        shown = True
        form.add_button(
            f"§0{category.name if lang == 'uk' or not category.name_en else category.name_en}",
            icon=category.icon,
            on_click=lambda p, cid=category.id: open_category(plugin, p, cid, on_back),
        )
    if not shown:
        form.content = T('ely.shops.ui.open_menu.2')
    if on_back is not None:
        form.add_button(T('ely.shops.ui.open_category.1'), icon=ICON_BACK, on_click=on_back)
    else:
        form.add_button(T('ely.shops.ui.open_menu.4'), icon=ICON_CANCEL)
    player.send_form(form)


def open_category(plugin, player: Player, category_id: str, on_back) -> None:
    category = plugin.catalog.category(category_id)
    if category is None:
        open_menu(plugin, player, on_back)
        return
    economy = plugin.economy()
    if economy is None:
        player.send_message(T('ely.shops.ui.open_menu.3'))
        return
    offers = plugin.catalog.of_category(category_id)
    lang = lang_of(player)
    cname = category.name if lang == "uk" or not category.name_en else category.name_en
    form = ActionForm(title=f"§l§6{cname}", content=_balances(economy, player))
    for offer in offers:
        if offer.group:
            continue
        form.add_button(
            f"§0{plugin.offer_name(offer, lang)} §8· {trade.money(economy, offer.currency, offer.buy, lang)}",
            icon=offer.icon or icon_for(offer.item),
            on_click=lambda p, oid=offer.id: open_offer(plugin, p, oid, lambda q: open_category(plugin, q, category_id, on_back)),
        )
    for group in plugin.catalog.groups(category_id):
        sample = plugin.catalog.of_group(category_id, group)[0]
        form.add_button(
            f"§0{plugin.group_name(category_id, group, lang)}",
            icon=sample.icon or icon_for(sample.item),
            on_click=lambda p, name=group: open_group(plugin, p, category_id, name, on_back),
        )
    form.add_button(T('ely.shops.ui.open_category.1'), icon=ICON_BACK, on_click=lambda p: open_menu(plugin, p, on_back))
    player.send_form(form)


def open_group(plugin, player: Player, category_id: str, group: str, on_back) -> None:
    economy = plugin.economy()
    if economy is None:
        player.send_message(T('ely.shops.ui.open_menu.3'))
        return
    offers = plugin.catalog.of_group(category_id, group)
    if not offers:
        open_category(plugin, player, category_id, on_back)
        return
    lang = lang_of(player)
    form = ActionForm(title=f"§l§6{plugin.group_name(category_id, group, lang)}", content=_balances(economy, player))
    back = lambda p: open_group(plugin, p, category_id, group, on_back)  # noqa: E731
    for offer in offers:
        form.add_button(
            f"§0{plugin.offer_name(offer, lang)} §8· {trade.money(economy, offer.currency, offer.buy, lang)}",
            icon=offer.icon or icon_for(offer.item),
            on_click=lambda p, oid=offer.id, back=back: open_offer(plugin, p, oid, back),
        )
    form.add_button(T('ely.shops.ui.open_category.1'), icon=ICON_BACK, on_click=lambda p: open_category(plugin, p, category_id, on_back))
    player.send_form(form)


def _offer_text(plugin, economy, player: Player, offer: Offer, notice: str) -> str:
    lang = lang_of(player)
    sell = trade.money(economy, offer.currency, offer.sell, lang) if offer.sellable else tr(player, "ely.shops.offer.none")
    lines = [
        f"§f{plugin.offer_name(offer, lang)}",
        "",
        tr(player, "ely.shops.offer.buy", trade.money(economy, offer.currency, offer.buy, lang)),
        tr(player, "ely.shops.offer.sell", sell),
        tr(player, "ely.shops.offer.have", trade.count_plain(player, offer.item, offer.sell_damaged)),
        "",
        _balances(economy, player),
    ]
    if notice:
        lines.insert(0, notice + "\n")
    return "\n".join(lines)


def open_offer(plugin, player: Player, offer_id: str, on_back, notice: str = "") -> None:
    offer = plugin.catalog.offer(offer_id)
    economy = plugin.economy()
    if offer is None or economy is None:
        on_back(player)
        return
    lang = lang_of(player)
    form = ActionForm(title=f"§l§6{plugin.offer_name(offer, lang)}", content=_offer_text(plugin, economy, player, offer, notice))
    for amount in PRESETS:
        form.add_button(
            T('ely.shops.ui.open_offer.2', amount, trade.money(economy, offer.currency, offer.buy * amount, lang)),
            icon=offer.icon or icon_for(offer.item),
            on_click=lambda p, n=amount: open_offer(plugin, p, offer_id, on_back, trade.buy(plugin, p, offer_id, n)),
        )
    form.add_button(
        T('ely.shops.ui.open_offer.1'),
        icon="textures/items/paper",
        on_click=lambda p: open_amount(plugin, p, offer_id, "buy", on_back),
    )
    if offer.sellable:
        for amount in PRESETS:
            form.add_button(
                T('ely.shops.ui.open_offer.4', amount, trade.money(economy, offer.currency, offer.sell * amount, lang)),
                icon=offer.icon or icon_for(offer.item),
                on_click=lambda p, n=amount: open_offer(plugin, p, offer_id, on_back, trade.sell(plugin, p, offer_id, n)),
            )
        have = trade.count_plain(player, offer.item, offer.sell_damaged)
        if have > 0:
            selling = min(have, trade.MAX_AMOUNT)
            sell_all = tr(player, "ely.shops.sell_all_n", selling, trade.money(economy, offer.currency, offer.sell * selling, lang))
        else:
            sell_all = tr(player, "ely.shops.sell_all")
        form.add_button(sell_all, icon=offer.icon or icon_for(offer.item), on_click=lambda p: _sell_all(plugin, p, offer_id, on_back))
        form.add_button(
            T('ely.shops.ui.open_offer.3'),
            icon="textures/items/paper",
            on_click=lambda p: open_amount(plugin, p, offer_id, "sell", on_back),
        )
    form.add_button(T('ely.shops.ui.open_category.1'), icon=ICON_BACK, on_click=on_back)
    player.send_form(form)


def _sell_all(plugin, player: Player, offer_id: str, on_back) -> None:
    offer = plugin.catalog.offer(offer_id)
    if offer is None or not offer.sellable:
        open_offer(plugin, player, offer_id, on_back)
        return
    have = trade.count_plain(player, offer.item, offer.sell_damaged)
    if have <= 0:
        open_offer(plugin, player, offer_id, on_back, tr(player, "ely.shops.no_such_items"))
        return
    amount = min(have, trade.MAX_AMOUNT)
    notice = trade.sell(plugin, player, offer_id, amount)
    if have > trade.MAX_AMOUNT:
        notice += " " + tr(player, "ely.shops.max_once_note")
    open_offer(plugin, player, offer_id, on_back, notice)


def open_amount(plugin, player: Player, offer_id: str, mode: str, on_back) -> None:
    offer = plugin.catalog.offer(offer_id)
    economy = plugin.economy()
    if offer is None or economy is None or (mode == "sell" and not offer.sellable):
        on_back(player)
        return
    unit = offer.buy if mode == "buy" else offer.sell
    buying = mode == "buy"

    def submit(p: Player, data: str) -> None:
        values = _values(data)
        if not values:
            return
        amount = _to_int(values[0])
        if amount is None:
            open_offer(plugin, p, offer_id, on_back, tr(p, "ely.shops.positive"))
            return
        if amount > trade.MAX_AMOUNT:
            open_offer(plugin, p, offer_id, on_back, tr(p, "ely.shops.max_once"))
            return
        result = trade.buy(plugin, p, offer_id, amount) if buying else trade.sell(plugin, p, offer_id, amount)
        open_offer(plugin, p, offer_id, on_back, result)

    player.send_form(ModalForm(
        title=T("ely.shops.amount.buy_title") if buying else T("ely.shops.amount.sell_title"),
        controls=[TextInput(T('ely.shops.ui.open_amount.1', trade.money(economy, offer.currency, unit, lang_of(player))), "1", "")],
        submit_button=T("ely.shops.amount.buy") if buying else T("ely.shops.amount.sell"),
        on_submit=submit,
        on_close=lambda p: open_offer(plugin, p, offer_id, on_back),
    ))
