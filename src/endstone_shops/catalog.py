from dataclasses import dataclass

CURRENCIES = ("iron", "gold", "diamond")

# Валюта банку. Якщо їх продавати в магазині, курс обміну можна обійти.
BLOCKED = frozenset({
    "minecraft:iron_ingot",
    "minecraft:gold_ingot",
    "minecraft:diamond",
    "minecraft:iron_block",
    "minecraft:gold_block",
    "minecraft:diamond_block",
    "minecraft:iron_nugget",
    "minecraft:gold_nugget",
    "minecraft:raw_iron",
    "minecraft:raw_gold",
    "minecraft:raw_iron_block",
    "minecraft:raw_gold_block",
    "minecraft:iron_ore",
    "minecraft:deepslate_iron_ore",
    "minecraft:gold_ore",
    "minecraft:deepslate_gold_ore",
    "minecraft:nether_gold_ore",
    "minecraft:diamond_ore",
    "minecraft:deepslate_diamond_ore",
})


@dataclass(frozen=True)
class Offer:
    id: str
    category: str
    group: str
    item: str
    name: str
    currency: str
    buy: int
    sell: int
    sell_damaged: bool = False  # also buy back worn items (bows dropped by skeletons are always worn)
    data: int = 0  # aux value: potion type for minecraft:potion / splash_potion
    enchants: tuple = ()  # ((enchant_id, level), ...) e.g. an enchanted book
    icon: str = ""  # form icon override (blocks need textures/blocks/...)

    @property
    def special(self) -> bool:
        """Not a plain stack: the shop only sells it (it cannot tell such stacks apart when buying back)."""
        return bool(self.data or self.enchants)

    @property
    def sellable(self) -> bool:
        return self.sell > 0


@dataclass(frozen=True)
class Category:
    id: str
    name: str
    icon: str
    order: int
    name_en: str = ""


@dataclass(frozen=True)
class Catalog:
    categories: tuple[Category, ...]
    offers: tuple[Offer, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "_offers", {offer.id: offer for offer in self.offers})

    def category(self, category_id: str) -> Category | None:
        for category in self.categories:
            if category.id == category_id:
                return category
        return None

    def offer(self, offer_id: str) -> Offer | None:
        return self._offers.get(offer_id)

    def of_category(self, category_id: str) -> list[Offer]:
        return [offer for offer in self.offers if offer.category == category_id]

    def groups(self, category_id: str) -> list[str]:
        seen: list[str] = []
        for offer in self.of_category(category_id):
            if offer.group and offer.group not in seen:
                seen.append(offer.group)
        return seen

    def of_group(self, category_id: str, group: str) -> list[Offer]:
        return [offer for offer in self.of_category(category_id) if offer.group == group]


def _positive_int(value) -> int | None:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None


def _item_id(value) -> str:
    text = str(value or "").strip().lower()
    if text and ":" not in text:
        text = "minecraft:" + text
    return text


def load(logger, config: dict) -> Catalog:
    """Reads categories and items. Invalid rows are skipped and logged."""
    categories: list[Category] = []
    raw_categories = config.get("categories") or {}
    if isinstance(raw_categories, dict):
        for category_id, raw in raw_categories.items():
            data = dict(raw or {})
            name = str(data.get("name") or "").strip()
            if not name:
                logger.warning(f"Магазин: категорія {category_id} без назви, пропущено")
                continue
            try:
                order = int(data.get("order", 0))
            except (TypeError, ValueError):
                order = 0
            categories.append(Category(
                str(category_id),
                name,
                str(data.get("icon") or "textures/items/emerald"),
                order,
                str(data.get("name_en") or "").strip(),
            ))
    categories.sort(key=lambda category: (category.order, category.name))
    known = {category.id for category in categories}

    offers: list[Offer] = []
    seen_ids: set[str] = set()
    seen_items: set[str] = set()
    rows = config.get("items") or []
    if not isinstance(rows, list):
        logger.warning("Магазин: items має бути списком [[items]]")
        rows = []
    for index, raw in enumerate(rows, 1):
        if not isinstance(raw, dict):
            logger.warning(f"Магазин: рядок {index} не є записом, пропущено")
            continue
        offer_id = str(raw.get("id") or "").strip()
        item_id = _item_id(raw.get("item"))
        name = str(raw.get("name") or "").strip()
        category_id = str(raw.get("category") or "").strip()
        currency = str(raw.get("currency") or "").strip().lower()
        label = offer_id or item_id or f"#{index}"
        if not offer_id or not name or not item_id:
            logger.warning(f"Магазин: {label} без id, назви або предмета, пропущено")
            continue
        if offer_id in seen_ids:
            logger.warning(f"Магазин: повторний id {offer_id}, пропущено")
            continue
        if category_id not in known:
            logger.warning(f"Магазин: {offer_id} має невідому категорію {category_id}, пропущено")
            continue
        if item_id in BLOCKED:
            logger.warning(f"Магазин: {offer_id} є валютою банку, пропущено")
            continue
        try:
            data = int(raw.get("data", 0) or 0)
        except (TypeError, ValueError):
            data = 0
        enchants = []
        for key, level in dict(raw.get("enchants") or {}).items():
            try:
                level = int(level)
            except (TypeError, ValueError):
                continue
            if level > 0:
                enchants.append((_item_id(key), level))
        enchants = tuple(sorted(enchants))
        stock_key = (item_id, data, enchants)
        if stock_key in seen_items:
            logger.warning(f"Магазин: предмет {item_id} уже є в каталозі ({offer_id} пропущено)")
            continue
        if currency not in CURRENCIES:
            logger.warning(f"Магазин: {offer_id} має невідому валюту, пропущено")
            continue
        buy = _positive_int(raw.get("buy"))
        if buy is None:
            logger.warning(f"Магазин: {offer_id} має некоректну ціну покупки, пропущено")
            continue
        try:
            sell = int(raw.get("sell", 0) or 0)
        except (TypeError, ValueError):
            logger.warning(f"Магазин: {offer_id} має некоректну ціну продажу, пропущено")
            continue
        if (data or enchants) and sell:
            logger.warning(f"Магазин: {offer_id} (зілля/зачарування) лише продається гравцям, sell скинуто в 0")
            sell = 0
        if sell < 0 or (sell > 0 and sell >= buy):
            logger.warning(f"Магазин: {offer_id} продаж не дешевший за покупку, пропущено")
            continue
        seen_ids.add(offer_id)
        seen_items.add(stock_key)
        offers.append(Offer(
            offer_id,
            category_id,
            str(raw.get("group") or "").strip(),
            item_id,
            name,
            currency,
            buy,
            sell,
            bool(raw.get("sell_damaged", False)),
            data,
            enchants,
            str(raw.get("icon") or "").strip(),
        ))
    return Catalog(tuple(categories), tuple(offers))
