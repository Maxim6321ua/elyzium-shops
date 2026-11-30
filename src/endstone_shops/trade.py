from endstone import Player
from endstone.inventory import ItemStack

from .i18n import lang_of, tr

MAX_AMOUNT = 36 * 64
STORAGE_SLOTS = 36

_ONE = {"iron": "залізо", "gold": "золото", "diamond": "діамант"}
_MANY = {"iron": "заліза", "gold": "золота", "diamond": "діамантів"}
_EN = {"iron": "iron", "gold": "gold", "diamond": "diamonds"}
_EN_ONE = {"iron": "iron", "gold": "gold", "diamond": "diamond"}
# Іконки валют у тексті: гліфи з паку меню (font/glyph_E3.png). §f перед гліфом — щоб колір тексту його не фарбував.
GLYPH = {"iron": "§f\ue300", "gold": "§f\ue301", "diamond": "§f\ue302"}


def money(economy, currency: str, amount: int, lang: str = "uk") -> str:
    info = economy.currencies.get(currency) or {}
    color = info.get("color", "§f")
    if lang == "uk":
        word = _ONE.get(currency, currency) if amount == 1 else _MANY.get(currency, currency)
    else:
        word = _EN_ONE.get(currency, currency) if amount == 1 else _EN.get(currency, currency)
    icon = GLYPH.get(currency, "")
    return f"{icon} {color}{amount:,} {word}§r".replace(",", " ") if icon else f"{color}{amount:,} {word}§r".replace(",", " ")


def _amount(item: ItemStack | None) -> int:
    if item is None:
        return 0
    try:
        amount = int(item.amount)
    except Exception:
        return 0
    return amount if amount > 0 else 0


def is_plain(item: ItemStack | None, item_id: str, allow_damaged: bool = False) -> bool:
    """True for an unmodified stack of this item. Named, enchanted and (unless allowed) damaged stacks stay with the player."""
    if _amount(item) < 1:
        return False
    try:
        if item.type.id != item_id:
            return False
    except Exception:
        return False
    meta = item.item_meta
    if meta is None:
        return True
    if meta.has_display_name or meta.has_lore or meta.has_enchants:
        return False
    if allow_damaged:
        return True
    return not (meta.has_damage and meta.damage > 0)


def _slots(player: Player):
    inventory = player.inventory
    return range(min(inventory.size, STORAGE_SLOTS)), inventory


def _equipped(inventory):
    return (
        inventory.helmet,
        inventory.chestplate,
        inventory.leggings,
        inventory.boots,
        inventory.item_in_off_hand,
    )


def _protected_slots(inventory, slots) -> set[int]:
    """Slots that are the worn armor or the off-hand, when the inventory exposes them by identity."""
    equipped = [item for item in _equipped(inventory) if item is not None]
    if not equipped:
        return set()
    protected = set()
    for slot in slots:
        current = inventory.get_item(slot)
        if current is not None and any(current is piece for piece in equipped):
            protected.add(slot)
    return protected


def _copy_stack(item: ItemStack | None) -> ItemStack | None:
    amount = _amount(item)
    if item is None or amount < 1:
        return None
    try:
        type_id = item.type.id
        if not type_id or type_id == "minecraft:air":
            return None
        copy = ItemStack(type_id, amount, item.data)
    except Exception:
        return None
    meta = item.item_meta
    if meta is not None:
        try:
            copy.set_item_meta(meta)
        except Exception:
            return None
    return copy


def _equipped_plain(inventory, item_id: str) -> int:
    return sum(item.amount for item in _equipped(inventory) if is_plain(item, item_id))


def _restore_equipped(inventory, snap: tuple) -> None:
    inventory.helmet = snap[0]
    inventory.chestplate = snap[1]
    inventory.leggings = snap[2]
    inventory.boots = snap[3]
    inventory.item_in_off_hand = snap[4]


def count_plain(player: Player, item_id: str, allow_damaged: bool = False) -> int:
    slots, inventory = _slots(player)
    protected = _protected_slots(inventory, slots)
    total = 0
    for slot in slots:
        if slot in protected:
            continue
        item = inventory.get_item(slot)
        if is_plain(item, item_id, allow_damaged):
            total += item.amount
    return total


def take_plain(player: Player, item_id: str, amount: int, allow_damaged: bool = False) -> int:
    slots, inventory = _slots(player)
    protected = _protected_slots(inventory, slots)
    before = _equipped_plain(inventory, item_id)
    snap = tuple(_copy_stack(item) for item in _equipped(inventory))
    taken = 0
    for slot in slots:
        if slot in protected or taken >= amount:
            continue
        item = inventory.get_item(slot)
        if not is_plain(item, item_id, allow_damaged):
            continue
        need = amount - taken
        if item.amount <= need:
            taken += item.amount
            inventory.set_item(slot, None)
        else:
            item.amount -= need
            inventory.set_item(slot, item)
            taken += need
    removed = before - _equipped_plain(inventory, item_id)
    if removed > 0:
        _restore_equipped(inventory, snap)
        taken -= removed
    return max(0, taken)


def _stack_limit(item_id: str) -> int:
    try:
        limit = ItemStack(item_id, 1).max_stack_size
    except Exception:
        return 64
    return limit if isinstance(limit, int) and limit > 0 else 64


def make_stack(item_id: str, amount: int, data: int = 0, enchants: tuple = ()) -> ItemStack:
    """A shop stack: plain item, potion (data) or enchanted item/book (enchants)."""
    stack = ItemStack(item_id, amount, data) if data else ItemStack(item_id, amount)
    if enchants:
        meta = stack.item_meta
        for enchant_id, level in enchants:
            meta.add_enchant(enchant_id, int(level), True)
        stack.set_item_meta(meta)
    return stack


def give_items(player: Player, item_id: str, amount: int, data: int = 0, enchants: tuple = ()) -> int:
    """Puts as many items as fit into the inventory. Nothing is dropped on the ground."""
    remaining = amount
    given = 0
    limit = 1 if enchants else _stack_limit(item_id)
    while remaining > 0:
        chunk = min(limit, remaining)
        leftover = player.inventory.add_item(make_stack(item_id, chunk, data, enchants))
        not_stored = sum(stack.amount for stack in leftover.values())
        given += chunk - not_stored
        remaining -= chunk
        if not_stored:
            break
    return given


def buy(plugin, player: Player, offer_id: str, amount: int) -> str:
    offer = plugin.catalog.offer(offer_id)
    economy = plugin.economy()
    lang = lang_of(player)
    if offer is None or economy is None:
        return tr(player, "ely.shops.unavailable")
    if amount <= 0:
        return tr(player, "ely.shops.positive")
    if amount > MAX_AMOUNT:
        return tr(player, "ely.shops.max_once")
    cost = offer.buy * amount
    balance = economy.balances(player).get(offer.currency, 0)
    if balance < cost or not economy.debit(player, offer.currency, cost):
        balance = economy.balances(player).get(offer.currency, 0)
        return tr(player, "ely.shops.no_money", money(economy, offer.currency, cost, lang), money(economy, offer.currency, balance, lang))
    try:
        given = give_items(player, offer.item, amount, offer.data, offer.enchants)
    except Exception:
        economy.credit(player, offer.currency, cost)
        return tr(player, "ely.shops.give_failed")
    given = max(0, min(amount, given))
    if given < amount:
        economy.credit(player, offer.currency, offer.buy * (amount - given))
    if given <= 0:
        return tr(player, "ely.shops.no_space")
    text = tr(player, "ely.shops.bought", given, plugin.offer_name(offer, lang), money(economy, offer.currency, offer.buy * given, lang))
    if given < amount:
        text += " " + tr(player, "ely.shops.inv_full_rest")
    return text


def sell(plugin, player: Player, offer_id: str, amount: int) -> str:
    offer = plugin.catalog.offer(offer_id)
    economy = plugin.economy()
    lang = lang_of(player)
    if offer is None or economy is None:
        return tr(player, "ely.shops.unavailable")
    if not offer.sellable or offer.special:
        return tr(player, "ely.shops.not_sellable")
    if amount <= 0:
        return tr(player, "ely.shops.positive")
    if amount > MAX_AMOUNT:
        return tr(player, "ely.shops.max_once")
    have = count_plain(player, offer.item, offer.sell_damaged)
    if have < amount:
        return tr(player, "ely.shops.not_enough_items", amount, have)
    taken = take_plain(player, offer.item, amount, offer.sell_damaged)
    if taken <= 0:
        return tr(player, "ely.shops.no_such_items")
    payout = offer.sell * taken
    if not economy.credit(player, offer.currency, payout):
        give_items(player, offer.item, taken)
        return tr(player, "ely.shops.credit_failed")
    return tr(player, "ely.shops.sold", taken, plugin.offer_name(offer, lang), money(economy, offer.currency, payout, lang))
