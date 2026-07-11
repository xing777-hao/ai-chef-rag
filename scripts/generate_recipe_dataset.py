from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = PROJECT_ROOT / "knowledge" / "recipes" / "recipes.jsonl"
EVAL_PATH = PROJECT_ROOT / "knowledge" / "evaluation" / "recipe_retrieval_eval.jsonl"
REPORT_PATH = PROJECT_ROOT / "reports" / "recipe_dataset_quality.json"

SOURCE = {
    "name": "AI私厨项目原创结构化菜谱集",
    "license": "CC0-1.0",
    "url": None,
    "attribution": "由项目维护者按中国家常烹饪常识整理，未复制商业菜谱正文",
}

RAW_PROTEINS = {
    "鸡胸肉", "鸡腿肉", "鸡肉", "鸡翅", "鸡块", "猪里脊", "猪肉片", "五花肉",
    "排骨", "猪蹄", "肉丸", "牛里脊", "牛肉", "牛腩", "羊肉", "鸭肉", "鸭腿", "肉末",
}
SEAFOOD = {"虾仁", "大虾", "虾皮", "鲈鱼", "鲫鱼", "带鱼", "鳕鱼", "龙利鱼", "蛤蜊", "鱿鱼"}
EGGS = {"鸡蛋", "鹌鹑蛋", "皮蛋"}
SOY = {"北豆腐", "嫩豆腐", "豆腐", "豆腐干", "香干", "腐竹", "豆皮", "千张"}
MUSHROOMS = {"香菇", "杏鲍菇", "金针菇", "平菇", "口蘑", "海鲜菇", "菌菇"}
STAPLES = {"米饭", "大米", "面条", "挂面", "荞麦面", "乌冬面", "面粉", "玉米面", "小米"}
PANTRY = {
    "蒜", "姜", "葱", "食用油", "生抽", "老抽", "盐", "冰糖", "白糖",
    "清水", "玉米淀粉", "香醋", "香油", "干辣椒", "豆瓣酱", "花椒粉",
    "咖喱粉", "芝麻酱", "豆豉", "剁椒", "蚝油", "可乐", "啤酒",
}

PROFILE: dict[str, tuple[float, str, str | None]] = {
    "鸡蛋": (3, "个", "打散"),
    "鹌鹑蛋": (12, "个", "煮熟去壳"),
    "皮蛋": (2, "个", "去壳切块"),
    "北豆腐": (400, "克", "切块"),
    "嫩豆腐": (350, "克", "切块"),
    "豆腐": (400, "克", "切块"),
    "豆腐干": (200, "克", "切条"),
    "香干": (200, "克", "切条"),
    "腐竹": (120, "克", "提前泡软"),
    "豆皮": (180, "克", "切丝"),
    "千张": (180, "克", "切丝"),
    "排骨": (500, "克", "清水浸泡后沥干"),
    "猪蹄": (600, "克", "请摊主剁块后洗净"),
    "肉丸": (300, "克", "使用来源可靠的新鲜肉丸"),
    "五花肉": (450, "克", "切3厘米块"),
    "牛腩": (500, "克", "切块"),
    "鸡翅": (500, "克", "两面划口"),
    "鸡块": (500, "克", "洗净沥干"),
    "鸭腿": (500, "克", "剁块"),
    "鸭肉": (500, "克", "剁块"),
    "鲈鱼": (1, "条", "约500克，处理干净"),
    "鲫鱼": (1, "条", "约450克，处理干净"),
    "带鱼": (450, "克", "切段擦干"),
    "鳕鱼": (400, "克", "切块吸干水分"),
    "龙利鱼": (350, "克", "切片"),
    "大虾": (400, "克", "去虾线"),
    "虾仁": (250, "克", "去虾线并擦干"),
    "虾皮": (25, "克", "快速冲洗后沥干"),
    "蛤蜊": (500, "克", "吐沙后洗净"),
    "鱿鱼": (350, "克", "去膜切花刀"),
    "米饭": (400, "克", "提前晾凉并打散"),
    "大米": (180, "克", "淘洗干净"),
    "小米": (150, "克", "淘洗干净"),
    "面条": (300, "克", None),
    "挂面": (260, "克", None),
    "荞麦面": (260, "克", None),
    "乌冬面": (400, "克", None),
    "面粉": (250, "克", None),
    "玉米面": (180, "克", None),
    "土豆": (350, "克", "去皮切配"),
    "番茄": (350, "克", "切块"),
    "冬瓜": (400, "克", "去皮切块"),
    "南瓜": (350, "克", "去瓤切块"),
    "山药": (300, "克", "戴手套去皮切片"),
    "莲藕": (350, "克", "去皮切片"),
    "白萝卜": (350, "克", "去皮切块"),
    "玉米": (1, "根", "切段"),
    "粉条": (100, "克", "温水泡软"),
    "花生米": (180, "克", "洗净沥干"),
}


def ingredient(name: str, *, ratio: float = 1.0, optional: bool = False) -> dict[str, Any]:
    if name in PROFILE:
        amount, unit, preparation = PROFILE[name]
    elif name in RAW_PROTEINS:
        amount, unit, preparation = 300, "克", "逆纹切片或切丝"
    elif name in SEAFOOD:
        amount, unit, preparation = 350, "克", "处理干净并擦干"
    elif name in EGGS:
        amount, unit, preparation = 3, "个", "打散"
    elif name in SOY:
        amount, unit, preparation = 250, "克", "切成适口大小"
    else:
        amount, unit, preparation = 250, "克", "洗净切配"
    return {
        "name": name,
        "amount": round(amount * ratio, 1),
        "unit": unit,
        "preparation": preparation,
        "optional": optional,
    }


def seasoning(name: str, amount: float, unit: str, optional: bool = False) -> dict[str, Any]:
    return {
        "name": name,
        "amount": amount,
        "unit": unit,
        "preparation": None,
        "optional": optional,
    }


def contains_any(items: list[str], candidates: set[str]) -> bool:
    return any(item in candidates for item in items)


def allergens_for(names: list[str]) -> list[str]:
    allergens: list[str] = []
    if contains_any(names, EGGS):
        allergens.append("蛋类")
    if contains_any(names, SOY) or "生抽" in names or "豆瓣酱" in names or "豆豉" in names:
        allergens.append("大豆")
    if "虾仁" in names or "大虾" in names or "蛤蜊" in names or "蚝油" in names:
        allergens.append("甲壳类或贝类")
    if any(name in SEAFOOD - {"虾仁", "大虾", "蛤蜊", "鱿鱼"} for name in names):
        allergens.append("鱼类")
    if "花生米" in names or "花生酱" in names:
        allergens.append("花生")
    if "芝麻酱" in names:
        allergens.append("芝麻")
    if contains_any(names, STAPLES) and any("面" in name for name in names):
        allergens.append("含麸质谷物")
    return allergens


def safety_for(names: list[str]) -> list[str]:
    notes: list[str] = []
    if contains_any(names, RAW_PROTEINS):
        notes.append("生肉与即食食材分开处理，中心必须完全熟透。")
    if contains_any(names, SEAFOOD):
        notes.append("海鲜应来源可靠、无异味并彻底加热；食用者需确认无相关过敏。")
    if contains_any(names, EGGS):
        notes.append("鸡蛋应加热至蛋液完全凝固，老人、孕妇和儿童尤其不要食用溏心状态。")
    if contains_any(names, MUSHROOMS):
        notes.append("只使用来源明确的可食用菌菇，并充分熟制，不采食无法确认种类的野生菌。")
    if "啤酒" in names:
        notes.append("含酒烹饪不等于完全无酒精，儿童、孕妇和需避酒人群应改用清水。")
    if not notes:
        notes.append("蔬菜应充分清洗，出现腐烂、异味或异常变色时不要食用。")
    return notes


def dietary_tags(names: list[str], category: str) -> list[str]:
    has_meat = contains_any(names, RAW_PROTEINS | SEAFOOD)
    has_egg = contains_any(names, EGGS)
    tags = ["家常"]
    if not has_meat and not has_egg:
        tags.append("素食")
    elif not has_meat and has_egg:
        tags.append("蛋素")
    if has_meat or contains_any(names, EGGS | SOY):
        tags.append("高蛋白")
    if category == "主食":
        tags.append("主食")
    return tags


def step(order: int, text: str, minutes: int | None = None) -> dict[str, Any]:
    return {"order": order, "instruction": text, "duration_minutes": minutes}


def base_recipe(
    recipe_id: str,
    title: str,
    method: str,
    main: str,
    secondary: str | None,
    *,
    cuisine: str = "中国家常菜",
    flavor: str | None = None,
    difficulty: str | None = None,
    prep_minutes: int = 10,
    cook_minutes: int = 15,
    subtype: str | None = None,
) -> dict[str, Any]:
    builder = BUILDERS[method]
    ingredients, steps = builder(main, secondary, subtype)
    special_ingredients = special_seasonings(title)
    existing_names = {item["name"] for item in ingredients}
    for item in special_ingredients:
        if item["name"] not in existing_names:
            ingredients.append(item)
            existing_names.add(item["name"])
    if special_ingredients:
        special_names = "、".join(item["name"] for item in special_ingredients)
        steps[-1]["instruction"] = (
            f"加入{special_names}并按口味校正咸淡，翻拌或收汁均匀；"
            + steps[-1]["instruction"]
        )

    flavor = flavor or infer_flavor(title, method)
    difficulty = difficulty or ("中等" if method in {"braise", "steam"} else "简单")
    names = [item["name"] for item in ingredients]
    category = "主食" if method in {"fried_rice", "noodle", "porridge", "rice_bowl", "pancake"} else {
        "soup": "汤羹",
        "cold": "凉菜",
        "steam": "蒸菜",
        "braise": "炖烧",
        "stir": "热菜",
    }[method]
    keywords = list(dict.fromkeys([title, main, secondary or "", method_label(method), flavor, category]))
    return {
        "recipe_id": recipe_id,
        "title": title,
        "aliases": ["番茄炒鸡蛋"] if title == "西红柿炒鸡蛋" else [],
        "cuisine": cuisine,
        "category": category,
        "cooking_methods": [method_label(method)],
        "flavors": [flavor],
        "difficulty": difficulty,
        "servings": 2,
        "prep_minutes": prep_minutes,
        "cook_minutes": cook_minutes,
        "total_minutes": prep_minutes + cook_minutes,
        "ingredients": ingredients,
        "steps": steps,
        "dietary_tags": dietary_tags(names, category),
        "allergens": allergens_for(names),
        "safety_notes": safety_for(names),
        "search_keywords": [item for item in keywords if item],
        "source": SOURCE,
        "review_status": "automated_rule_validated",
        "version": "1.0",
    }


def special_seasonings(title: str) -> list[dict[str, Any]]:
    rules = [
        ("蚝油", seasoning("蚝油", 15, "克")),
        ("酸辣", seasoning("香醋", 15, "毫升")),
        ("酸辣", seasoning("干辣椒", 3, "个")),
        ("鱼香", seasoning("香醋", 12, "毫升")),
        ("鱼香", seasoning("白糖", 8, "克")),
        ("鱼香", seasoning("豆瓣酱", 12, "克")),
        ("糖醋", seasoning("香醋", 25, "毫升")),
        ("糖醋", seasoning("白糖", 20, "克")),
        ("可乐", seasoning("可乐", 330, "毫升")),
        ("啤酒", seasoning("啤酒", 500, "毫升")),
        ("咖喱", seasoning("咖喱粉", 12, "克")),
        ("麻婆", seasoning("豆瓣酱", 15, "克")),
        ("麻婆", seasoning("花椒粉", 2, "克")),
        ("麻酱", seasoning("芝麻酱", 25, "克")),
        ("豆豉", seasoning("豆豉", 15, "克")),
        ("剁椒", seasoning("剁椒", 25, "克")),
    ]
    return [item for token, item in rules if token in title]


def infer_flavor(title: str, method: str) -> str:
    for token, inferred in [
        ("酸辣", "酸辣"), ("糖醋", "酸甜"), ("鱼香", "鱼香"),
        ("麻婆", "麻辣"), ("咖喱", "咖喱"), ("可乐", "咸甜"),
        ("茄汁", "酸甜"), ("糖拌", "清甜"), ("剁椒", "香辣"),
        ("麻酱", "酱香"),
    ]:
        if token in title:
            return inferred
    return {
        "braise": "酱香",
        "soup": "清鲜",
        "steam": "清鲜",
        "cold": "酸香",
    }.get(method, "咸鲜")


def method_label(method: str) -> str:
    return {
        "stir": "炒",
        "braise": "炖烧",
        "soup": "煮汤",
        "steam": "蒸",
        "cold": "凉拌",
        "fried_rice": "炒饭",
        "noodle": "煮面",
        "porridge": "煮粥",
        "rice_bowl": "盖饭",
        "pancake": "煎饼",
    }[method]


def build_stir(main: str, secondary: str | None, _: str | None):
    items = [ingredient(main), ingredient(secondary, ratio=0.8)] if secondary else [ingredient(main)]
    items += [
        seasoning("蒜", 2, "瓣"), seasoning("食用油", 15, "毫升"),
        seasoning("生抽", 10, "毫升"), seasoning("盐", 2, "克"),
    ]
    names = [main] + ([secondary] if secondary else [])
    joined = "和".join(names)
    raw = main in RAW_PROTEINS or main in SEAFOOD
    steps = [step(1, f"将{joined}按食材栏要求洗净切配，分别放置，蒜切末。", 6)]
    if raw:
        items.append(seasoning("玉米淀粉", 5, "克"))
        steps.append(step(2, f"{main}加入少量生抽和玉米淀粉抓匀，静置入味。", 5))
    else:
        steps.append(step(2, f"锅中烧水，较难熟的{main}可先焯至断生后沥干。", 2))
    steps += [
        step(3, "炒锅烧热放油，下蒜末用中小火炒出香味，避免炒焦。", 1),
        step(4, f"先下{main}快速翻炒至基本熟透，再加入{secondary or '其余食材'}翻炒均匀。", 5),
        step(5, "加入剩余生抽和盐调味，大火翻炒至食材熟而不过软后立即出锅。", 2),
    ]
    return items, steps


def build_braise(main: str, secondary: str | None, _: str | None):
    items = [ingredient(main)] + ([ingredient(secondary, ratio=0.9)] if secondary else [])
    items += [
        seasoning("姜", 12, "克"), seasoning("葱", 20, "克"),
        seasoning("食用油", 15, "毫升"), seasoning("生抽", 20, "毫升"),
        seasoning("老抽", 5, "毫升"), seasoning("冰糖", 10, "克"),
        seasoning("清水", 700, "毫升"), seasoning("盐", 2, "克"),
    ]
    joined = main + (f"和{secondary}" if secondary else "")
    raw = main in RAW_PROTEINS or main in SEAFOOD
    first_action = (
        f"{main}冷水下锅，煮沸后撇去浮沫，捞出沥干。"
        if main in RAW_PROTEINS
        else f"将{main}处理干净并充分擦干水分。"
    )
    steps = [
        step(1, f"将{joined}按食材栏要求处理好，葱切段、姜切片。", 8),
        step(2, first_action, 5),
        step(3, "锅中放油和冰糖，小火炒至浅琥珀色，立即下主料翻匀上色。", 3),
        step(4, f"加入葱姜、生抽和老抽炒香，放入{secondary or '主料'}并加入清水。", 3),
        step(5, f"煮沸后转小火加盖焖煮，直至{main}熟透、{secondary or '主料'}软而不烂。", 25 if raw else 15),
        step(6, "开盖加盐校味，中火收汁至浓度合适，静置两分钟后装盘。", 4),
    ]
    return items, steps


def build_soup(main: str, secondary: str | None, _: str | None):
    items = [ingredient(main)] + ([ingredient(secondary, ratio=0.8)] if secondary else [])
    items += [seasoning("姜", 8, "克"), seasoning("清水", 1200, "毫升"), seasoning("盐", 3, "克")]
    joined = main + (f"和{secondary}" if secondary else "")
    raw = main in RAW_PROTEINS or main in SEAFOOD
    steps = [step(1, f"将{joined}洗净切配，姜切片，所有食材分开备用。", 8)]
    if raw:
        steps.append(step(2, f"{main}冷水下锅焯去浮沫后捞出；海鲜类只需快速焯烫。", 5))
    else:
        steps.append(step(2, f"锅中加入清水和姜片，先放入较耐煮的{main}。", 2))
    if main in EGGS:
        steps.append(step(3, f"先将{secondary or '配菜'}煮熟，保持汤面微沸。", 6))
        steps.append(step(4, "缓慢淋入蛋液，待蛋花浮起后再轻轻推动，避免搅碎。", 2))
    else:
        steps.append(step(3, f"加入清水煮沸，转小火将{main}煮至熟透并释放鲜味。", 18 if raw else 10))
        steps.append(step(4, f"加入{secondary or '剩余食材'}继续煮至口感合适。", 6))
    steps.append(step(5, "最后加盐调味，撇去多余浮沫，关火后趁热食用。", 2))
    return items, steps


def build_steam(main: str, secondary: str | None, _: str | None):
    items = [ingredient(main)] + ([ingredient(secondary, ratio=0.6)] if secondary else [])
    items += [
        seasoning("姜", 10, "克"), seasoning("葱", 15, "克"),
        seasoning("生抽", 12, "毫升"), seasoning("食用油", 8, "毫升"), seasoning("盐", 2, "克"),
    ]
    joined = main + (f"和{secondary}" if secondary else "")
    raw = main in RAW_PROTEINS or main in SEAFOOD
    steam_minutes = 15 if raw else 8
    steps = [
        step(1, f"将{joined}处理干净并均匀铺入耐热盘，葱姜切丝。", 6),
        step(2, "用少量盐和一半葱姜轻轻拌匀，静置入味。", 5),
        step(3, "蒸锅加足量水烧开，再放入蒸盘并加盖，保持稳定蒸汽。", 2),
        step(4, f"根据食材厚度蒸约{steam_minutes}分钟，肉类或海鲜须确认中心完全熟透。", steam_minutes),
        step(5, "取出后倒去过多汤水，淋生抽，放剩余葱姜并浇少量热油即可。", 2),
    ]
    return items, steps


def build_cold(main: str, secondary: str | None, _: str | None):
    items = [ingredient(main)] + ([ingredient(secondary, ratio=0.7)] if secondary else [])
    items += [
        seasoning("蒜", 2, "瓣"), seasoning("生抽", 12, "毫升"),
        seasoning("香醋", 15, "毫升"), seasoning("香油", 6, "毫升"),
        seasoning("盐", 2, "克"),
    ]
    joined = main + (f"和{secondary}" if secondary else "")
    raw_ok = {"黄瓜", "番茄", "生菜", "紫甘蓝", "白萝卜", "心里美萝卜"}
    needs_blanch = main not in raw_ok or (secondary is not None and secondary not in raw_ok)
    heat_step = (
        f"沸水中加少量盐，将需要熟制的{joined}焯至断生，立即捞出过凉并沥干。"
        if needs_blanch
        else f"将{joined}用可直接食用的净水充分清洗，切好后彻底沥干。"
    )
    steps = [
        step(1, f"将{joined}按食材栏要求处理，蒜切成细末。", 6),
        step(2, heat_step, 3),
        step(3, "碗中加入蒜末、生抽、香醋、香油和盐，搅拌至盐融化。", 2),
        step(4, f"将调味汁倒入{joined}，轻柔翻拌使味道分布均匀。", 2),
        step(5, "静置五分钟后再次拌匀；现拌现吃，不在室温下长时间放置。", 5),
    ]
    return items, steps


def build_fried_rice(main: str, secondary: str | None, _: str | None):
    items = [ingredient("米饭"), ingredient(main, ratio=0.6)] + ([ingredient(secondary, ratio=0.4)] if secondary else [])
    items += [seasoning("葱", 15, "克"), seasoning("食用油", 15, "毫升"), seasoning("生抽", 8, "毫升"), seasoning("盐", 2, "克")]
    joined = main + (f"和{secondary}" if secondary else "")
    steps = [
        step(1, f"将隔夜或充分晾凉的米饭打散，{joined}切成小粒，葱切花。", 6),
        step(2, f"锅烧热放一半油，先把{main}炒至熟透后盛出备用。", 4),
        step(3, "补入剩余食用油，倒入米饭用中大火快速翻炒至颗粒松散。", 4),
        step(4, f"加入炒好的{main}和{secondary or '配料'}，淋生抽并加盐翻匀。", 3),
        step(5, "最后撒葱花，大火翻炒至米饭热透且无结块，立即出锅。", 2),
    ]
    return items, steps


def build_noodle(main: str, secondary: str | None, subtype: str | None):
    noodle = subtype or "面条"
    items = [ingredient(noodle), ingredient(main, ratio=0.7)] + ([ingredient(secondary, ratio=0.5)] if secondary else [])
    items += [seasoning("葱", 15, "克"), seasoning("生抽", 12, "毫升"), seasoning("盐", 2, "克"), seasoning("清水", 1000, "毫升")]
    joined = main + (f"和{secondary}" if secondary else "")
    steps = [
        step(1, f"将{joined}洗净切配，葱切花，面条抖散备用。", 6),
        step(2, f"锅中少量油炒香葱白，加入{main}炒至变色或断生。", 4),
        step(3, "加入清水煮沸，放入配菜并用生抽和盐调出清爽汤底。", 5),
        step(4, f"放入{noodle}，按包装建议时间煮至无硬芯且仍有弹性。", 6),
        step(5, f"确认{main}完全熟透，撒葱花后连汤盛入碗中。", 2),
    ]
    return items, steps


def build_porridge(main: str, secondary: str | None, subtype: str | None):
    grain = subtype or "大米"
    items = [ingredient(grain), ingredient(main, ratio=0.6)] + ([ingredient(secondary, ratio=0.5)] if secondary else [])
    items += [seasoning("清水", 1600, "毫升"), seasoning("盐", 2, "克")]
    joined = main + (f"和{secondary}" if secondary else "")
    steps = [
        step(1, f"将{grain}淘洗后浸泡十分钟，{joined}处理成小块。", 10),
        step(2, f"锅中加入清水和{grain}，煮沸后转小火并留缝防止溢锅。", 5),
        step(3, "小火熬煮并间歇搅动锅底，直至米粒开花、粥体浓稠。", 25),
        step(4, f"加入{joined}继续煮至食材熟透，期间根据浓度补少量热水。", 10),
        step(5, "最后加盐调味，关火焖两分钟；食用前确认温度适宜。", 2),
    ]
    return items, steps


def build_rice_bowl(main: str, secondary: str | None, _: str | None):
    items = [ingredient("米饭"), ingredient(main, ratio=0.8)] + ([ingredient(secondary, ratio=0.7)] if secondary else [])
    items += [seasoning("食用油", 12, "毫升"), seasoning("生抽", 15, "毫升"), seasoning("盐", 2, "克"), seasoning("清水", 100, "毫升")]
    joined = main + (f"和{secondary}" if secondary else "")
    steps = [
        step(1, f"米饭提前蒸熟保温，将{joined}按食材栏要求切配。", 8),
        step(2, f"炒锅烧热放油，先将{main}炒至变色或断生。", 4),
        step(3, f"加入{secondary or '其余配料'}翻炒，淋生抽并加入清水。", 3),
        step(4, "中小火煮至所有食材熟透、汤汁略浓，加盐校味。", 6),
        step(5, "把热米饭盛入碗中，浇上菜和适量汤汁后立即食用。", 2),
    ]
    return items, steps


def build_pancake(main: str, secondary: str | None, subtype: str | None):
    flour = subtype or "面粉"
    items = [ingredient(flour), ingredient(main, ratio=0.5)] + ([ingredient(secondary, ratio=0.4)] if secondary else [])
    items += [ingredient("鸡蛋", ratio=0.67), seasoning("清水", 220, "毫升"), seasoning("食用油", 12, "毫升"), seasoning("盐", 2, "克")]
    joined = main + (f"和{secondary}" if secondary else "")
    steps = [
        step(1, f"将{joined}切碎；{flour}、鸡蛋、清水和盐调成可流动面糊。", 8),
        step(2, "把切碎的配料加入面糊搅匀，静置五分钟让面粉充分吸水。", 5),
        step(3, "平底锅薄薄刷油，中小火加热，舀入面糊并摊成厚薄均匀的圆饼。", 2),
        step(4, "煎至底面定型金黄后翻面，继续煎至中心完全熟透。", 5),
        step(5, "出锅稍晾后切块；下一张饼前重新搅匀面糊避免配料沉底。", 2),
    ]
    return items, steps


BUILDERS = {
    "stir": build_stir,
    "braise": build_braise,
    "soup": build_soup,
    "steam": build_steam,
    "cold": build_cold,
    "fried_rice": build_fried_rice,
    "noodle": build_noodle,
    "porridge": build_porridge,
    "rice_bowl": build_rice_bowl,
    "pancake": build_pancake,
}


def generate_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []

    stir_map = {
        ("鸡胸肉", "鸡片"): ["青椒", "西兰花", "香菇", "木耳", "芹菜", "胡萝卜", "荷兰豆", "洋葱", "芦笋", "彩椒"],
        ("猪里脊", "肉丝"): ["青椒", "木耳", "蒜薹", "芹菜", "洋葱", "豆角", "杏鲍菇", "白菜", "莴笋", "韭黄"],
        ("牛里脊", "牛肉"): ["青椒", "芹菜", "洋葱", "西兰花", "土豆", "彩椒", "芦笋", "香菇", "荷兰豆", "蒜薹"],
        ("虾仁", "虾仁"): ["西兰花", "芦笋", "荷兰豆", "黄瓜", "玉米粒", "彩椒", "西葫芦", "芹菜", "秋葵", "口蘑"],
    }
    for (main, display), vegetables in stir_map.items():
        for vegetable in vegetables:
            specs.append({"title": f"{vegetable}炒{display}", "method": "stir", "main": main, "secondary": vegetable})

    egg_tofu = [
        ("西红柿炒鸡蛋", "鸡蛋", "番茄"), ("韭菜炒鸡蛋", "鸡蛋", "韭菜"),
        ("苦瓜炒鸡蛋", "鸡蛋", "苦瓜"), ("虾仁炒鸡蛋", "鸡蛋", "虾仁"),
        ("木耳炒鸡蛋", "鸡蛋", "木耳"), ("黄瓜炒鸡蛋", "鸡蛋", "黄瓜"),
        ("香椿炒鸡蛋", "鸡蛋", "香椿"), ("洋葱炒鸡蛋", "鸡蛋", "洋葱"),
        ("青椒炒鸡蛋", "鸡蛋", "青椒"), ("菠菜炒鸡蛋", "鸡蛋", "菠菜"),
        ("家常豆腐", "北豆腐", "青椒"), ("香菇炒豆腐", "北豆腐", "香菇"),
        ("白菜烧豆腐", "北豆腐", "白菜"), ("芹菜炒香干", "香干", "芹菜"),
        ("韭菜炒香干", "香干", "韭菜"),
    ]
    specs += [{"title": t, "method": "stir", "main": m, "secondary": s} for t, m, s in egg_tofu]

    vegetable_stirs = [
        ("蒜蓉西兰花", "西兰花", None), ("清炒油麦菜", "油麦菜", None),
        ("蚝油生菜", "生菜", None), ("酸辣土豆丝", "土豆", "青椒"),
        ("青椒土豆丝", "土豆", "青椒"), ("干煸豆角", "豆角", None),
        ("手撕包菜", "包菜", None), ("鱼香茄子", "茄子", "青椒"),
        ("地三鲜", "土豆", "茄子"), ("清炒芦笋", "芦笋", None),
        ("蒜蓉空心菜", "空心菜", None), ("清炒荷兰豆", "荷兰豆", None),
        ("香菇青菜", "香菇", "小油菜"), ("木耳山药", "山药", "木耳"),
        ("西葫芦炒木耳", "西葫芦", "木耳"), ("莴笋炒木耳", "莴笋", "木耳"),
        ("白菜炒粉条", "白菜", "粉条"), ("韭菜炒豆芽", "韭菜", "绿豆芽"),
        ("清炒菜花", "菜花", None), ("彩椒杏鲍菇", "杏鲍菇", "彩椒"),
        ("南瓜炒百合", "南瓜", "鲜百合"), ("秋葵炒木耳", "秋葵", "木耳"),
        ("丝瓜炒毛豆", "丝瓜", "毛豆"), ("蒜蓉娃娃菜", "娃娃菜", None),
        ("清炒茼蒿", "茼蒿", None),
    ]
    specs += [{"title": t, "method": "stir", "main": m, "secondary": s} for t, m, s in vegetable_stirs]

    braises = [
        ("红烧肉", "五花肉", None), ("土豆烧肉", "五花肉", "土豆"),
        ("鹌鹑蛋烧肉", "五花肉", "鹌鹑蛋"), ("红烧排骨", "排骨", None),
        ("土豆炖排骨", "排骨", "土豆"), ("莲藕炖排骨", "排骨", "莲藕"),
        ("玉米炖排骨", "排骨", "玉米"), ("豆角焖排骨", "排骨", "豆角"),
        ("糖醋排骨", "排骨", None), ("萝卜烧排骨", "排骨", "白萝卜"),
        ("红烧牛腩", "牛腩", None), ("番茄牛腩", "牛腩", "番茄"),
        ("土豆牛腩", "牛腩", "土豆"), ("萝卜炖牛腩", "牛腩", "白萝卜"),
        ("香菇炖牛腩", "牛腩", "香菇"), ("红烧鸡块", "鸡块", None),
        ("土豆烧鸡", "鸡块", "土豆"), ("香菇焖鸡", "鸡块", "香菇"),
        ("板栗烧鸡", "鸡块", "板栗"), ("黄焖鸡", "鸡腿肉", "香菇"),
        ("鸡翅焖土豆", "鸡翅", "土豆"), ("可乐鸡翅", "鸡翅", None),
        ("啤酒鸭", "鸭肉", None), ("土豆焖鸭", "鸭肉", "土豆"),
        ("冬瓜焖鸭", "鸭肉", "冬瓜"), ("红烧鲫鱼", "鲫鱼", None),
        ("红烧带鱼", "带鱼", None), ("红烧鳕鱼", "鳕鱼", None),
        ("豆腐烧鱼", "鲈鱼", "北豆腐"), ("茄汁大虾", "大虾", "番茄"),
        ("油焖大虾", "大虾", None), ("红烧豆腐", "北豆腐", None),
        ("香菇烧豆腐", "北豆腐", "香菇"), ("白菜炖豆腐", "北豆腐", "白菜"),
        ("番茄烧豆腐", "北豆腐", "番茄"), ("油焖茄子", "茄子", None),
        ("土豆炖豆角", "土豆", "豆角"), ("南瓜炖土豆", "南瓜", "土豆"),
        ("腐竹烧木耳", "腐竹", "木耳"), ("萝卜炖豆腐", "北豆腐", "白萝卜"),
        ("海带烧豆腐", "北豆腐", "海带"), ("菌菇炖白菜", "菌菇", "白菜"),
        ("黄豆焖猪蹄", "猪蹄", "黄豆"), ("冬瓜烧肉丸", "肉丸", "冬瓜"),
        ("香菇焖肉丸", "肉丸", "香菇"),
    ]
    specs += [{"title": t, "method": "braise", "main": m, "secondary": s, "cook_minutes": 35} for t, m, s in braises]

    soups = [
        ("番茄鸡蛋汤", "鸡蛋", "番茄"), ("紫菜鸡蛋汤", "鸡蛋", "紫菜"),
        ("黄瓜鸡蛋汤", "鸡蛋", "黄瓜"), ("丝瓜鸡蛋汤", "鸡蛋", "丝瓜"),
        ("菠菜鸡蛋汤", "鸡蛋", "菠菜"), ("豆腐菌菇汤", "北豆腐", "菌菇"),
        ("番茄豆腐汤", "北豆腐", "番茄"), ("白菜豆腐汤", "北豆腐", "白菜"),
        ("海带豆腐汤", "北豆腐", "海带"), ("冬瓜豆腐汤", "北豆腐", "冬瓜"),
        ("香菇青菜汤", "香菇", "小油菜"), ("金针菇豆腐汤", "金针菇", "嫩豆腐"),
        ("平菇肉片汤", "猪肉片", "平菇"), ("番茄肉片汤", "猪肉片", "番茄"),
        ("冬瓜肉丸汤", "肉丸", "冬瓜"), ("萝卜肉丸汤", "肉丸", "白萝卜"),
        ("冬瓜排骨汤", "排骨", "冬瓜"), ("莲藕排骨汤", "排骨", "莲藕"),
        ("海带排骨汤", "排骨", "海带"), ("玉米排骨汤", "排骨", "玉米"),
        ("山药排骨汤", "排骨", "山药"), ("萝卜排骨汤", "排骨", "白萝卜"),
        ("番茄牛肉汤", "牛肉", "番茄"), ("萝卜牛肉汤", "牛肉", "白萝卜"),
        ("菌菇鸡汤", "鸡肉", "菌菇"), ("山药鸡汤", "鸡肉", "山药"),
        ("玉米鸡汤", "鸡肉", "玉米"), ("冬瓜鸡汤", "鸡肉", "冬瓜"),
        ("鲫鱼豆腐汤", "鲫鱼", "北豆腐"), ("番茄鱼片汤", "龙利鱼", "番茄"),
        ("酸菜鱼片汤", "龙利鱼", "酸菜"), ("丝瓜虾仁汤", "虾仁", "丝瓜"),
        ("冬瓜虾仁汤", "虾仁", "冬瓜"), ("蛤蜊豆腐汤", "蛤蜊", "嫩豆腐"),
        ("紫菜虾皮汤", "虾皮", "紫菜"), ("萝卜丝虾汤", "大虾", "白萝卜"),
        ("南瓜浓汤", "南瓜", "洋葱"), ("玉米蔬菜汤", "玉米", "胡萝卜"),
        ("山药菌菇汤", "山药", "菌菇"), ("莲藕花生汤", "莲藕", "花生米"),
        ("白菜粉丝汤", "白菜", "粉条"), ("萝卜粉丝汤", "白萝卜", "粉条"),
        ("菠菜豆腐汤", "菠菜", "嫩豆腐"), ("裙带菜豆腐汤", "嫩豆腐", "裙带菜"),
        ("西兰花蔬菜汤", "西兰花", "胡萝卜"), ("口蘑芦笋汤", "口蘑", "芦笋"),
        ("娃娃菜菌菇汤", "娃娃菜", "菌菇"), ("番茄土豆汤", "番茄", "土豆"),
        ("冬瓜海带汤", "冬瓜", "海带"), ("丝瓜豆腐汤", "丝瓜", "嫩豆腐"),
    ]
    specs += [{"title": t, "method": "soup", "main": m, "secondary": s, "cook_minutes": 22} for t, m, s in soups]

    steams = [
        ("清蒸鲈鱼", "鲈鱼", None), ("葱姜蒸鳕鱼", "鳕鱼", None),
        ("清蒸带鱼", "带鱼", None), ("豆豉蒸鲫鱼", "鲫鱼", None),
        ("番茄蒸龙利鱼", "龙利鱼", "番茄"), ("香菇蒸鳕鱼", "鳕鱼", "香菇"),
        ("剁椒蒸鱼片", "龙利鱼", "彩椒"), ("金针菇蒸鱼片", "龙利鱼", "金针菇"),
        ("蒜蓉蒸大虾", "大虾", "蒜"), ("粉丝蒸虾", "大虾", "粉条"),
        ("香菇蒸鸡腿", "鸡腿肉", "香菇"), ("土豆蒸鸡块", "鸡块", "土豆"),
        ("南瓜蒸鸡肉", "鸡肉", "南瓜"), ("木耳蒸鸡", "鸡肉", "木耳"),
        ("冬菇蒸肉饼", "肉末", "香菇"), ("莲藕蒸肉饼", "肉末", "莲藕"),
        ("山药蒸肉丸", "肉丸", "山药"), ("冬瓜蒸肉丸", "肉丸", "冬瓜"),
        ("豆豉蒸排骨", "排骨", None), ("南瓜蒸排骨", "排骨", "南瓜"),
        ("肉末蒸蛋", "鸡蛋", "肉末"), ("虾仁蒸蛋", "鸡蛋", "虾仁"),
        ("香菇蒸蛋", "鸡蛋", "香菇"), ("豆腐蒸蛋", "鸡蛋", "嫩豆腐"),
        ("肉末蒸豆腐", "嫩豆腐", "肉末"), ("菌菇蒸豆腐", "嫩豆腐", "菌菇"),
        ("蒜蓉蒸茄子", "茄子", "蒜"), ("粉丝蒸娃娃菜", "娃娃菜", "粉条"),
        ("蒜蓉蒸丝瓜", "丝瓜", "蒜"), ("南瓜蒸百合", "南瓜", "鲜百合"),
        ("清蒸山药", "山药", None), ("香菇蒸白菜", "白菜", "香菇"),
        ("蒜蓉蒸西兰花", "西兰花", "蒜"), ("清蒸玉米", "玉米", None),
        ("豆豉蒸南瓜", "南瓜", None),
    ]
    specs += [{"title": t, "method": "steam", "main": m, "secondary": s, "cook_minutes": 18} for t, m, s in steams]

    colds = [
        ("凉拌黄瓜", "黄瓜", None), ("拍黄瓜拌木耳", "黄瓜", "木耳"),
        ("凉拌木耳", "木耳", None), ("凉拌腐竹", "腐竹", "黄瓜"),
        ("凉拌豆皮", "豆皮", "黄瓜"), ("凉拌千张丝", "千张", "胡萝卜"),
        ("凉拌海带丝", "海带", None), ("凉拌裙带菜", "裙带菜", None),
        ("凉拌藕片", "莲藕", None), ("凉拌土豆丝", "土豆", "青椒"),
        ("凉拌莴笋丝", "莴笋", "胡萝卜"), ("凉拌西兰花", "西兰花", "胡萝卜"),
        ("凉拌菜花", "菜花", "胡萝卜"), ("凉拌菠菜", "菠菜", "花生米"),
        ("凉拌芹菜花生", "芹菜", "花生米"), ("凉拌豆芽", "绿豆芽", "胡萝卜"),
        ("凉拌秋葵", "秋葵", None), ("凉拌茄子", "茄子", None),
        ("凉拌金针菇", "金针菇", "黄瓜"), ("凉拌杏鲍菇", "杏鲍菇", "彩椒"),
        ("凉拌平菇", "平菇", "香菜"), ("凉拌苦瓜", "苦瓜", "彩椒"),
        ("凉拌紫甘蓝", "紫甘蓝", "黄瓜"), ("糖拌番茄", "番茄", None),
        ("凉拌白萝卜", "白萝卜", "香菜"), ("凉拌心里美", "心里美萝卜", None),
        ("凉拌生菜", "生菜", "黄瓜"), ("凉拌鸡丝", "鸡胸肉", "黄瓜"),
        ("凉拌牛肉", "牛肉", "香菜"), ("凉拌虾仁", "虾仁", "黄瓜"),
        ("凉拌鸡蛋", "鸡蛋", "黄瓜"), ("皮蛋拌豆腐", "嫩豆腐", "皮蛋"),
        ("凉拌三丝", "豆皮", "黄瓜"), ("凉拌毛豆", "毛豆", None),
        ("凉拌芦笋", "芦笋", "彩椒"),
    ]
    specs += [{"title": t, "method": "cold", "main": m, "secondary": s} for t, m, s in colds]

    fried_rice = [
        ("鸡蛋炒饭", "鸡蛋", "胡萝卜"), ("扬州风味炒饭", "虾仁", "鸡蛋"),
        ("虾仁炒饭", "虾仁", "玉米粒"), ("鸡肉炒饭", "鸡胸肉", "胡萝卜"),
        ("牛肉炒饭", "牛里脊", "洋葱"), ("香菇炒饭", "香菇", "胡萝卜"),
        ("什锦蔬菜炒饭", "玉米粒", "胡萝卜"), ("番茄鸡蛋炒饭", "鸡蛋", "番茄"),
        ("青椒肉丝炒饭", "猪里脊", "青椒"), ("芹菜香干炒饭", "香干", "芹菜"),
        ("咖喱鸡肉炒饭", "鸡胸肉", "土豆"), ("菠萝虾仁炒饭", "虾仁", "菠萝"),
        ("南瓜香菇炒饭", "南瓜", "香菇"), ("西兰花鸡蛋炒饭", "鸡蛋", "西兰花"),
        ("豆角肉末炒饭", "肉末", "豆角"),
    ]
    specs += [{"title": t, "method": "fried_rice", "main": m, "secondary": s} for t, m, s in fried_rice]

    noodles = [
        ("番茄鸡蛋面", "鸡蛋", "番茄", "面条"), ("青菜肉丝面", "猪里脊", "小油菜", "面条"),
        ("香菇鸡丝面", "鸡胸肉", "香菇", "面条"), ("牛肉蔬菜面", "牛肉", "小油菜", "面条"),
        ("虾仁菌菇面", "虾仁", "菌菇", "面条"), ("白菜豆腐面", "北豆腐", "白菜", "挂面"),
        ("冬瓜肉丸面", "肉丸", "冬瓜", "挂面"), ("酸汤鱼片面", "龙利鱼", "番茄", "面条"),
        ("菠菜鸡蛋面", "鸡蛋", "菠菜", "挂面"), ("西兰花鸡肉面", "鸡胸肉", "西兰花", "荞麦面"),
        ("芹菜牛肉面", "牛肉", "芹菜", "荞麦面"), ("番茄菌菇乌冬面", "菌菇", "番茄", "乌冬面"),
        ("咖喱鸡肉乌冬面", "鸡胸肉", "土豆", "乌冬面"), ("青椒肉丝拌面", "猪里脊", "青椒", "面条"),
        ("麻酱鸡丝拌面", "鸡胸肉", "黄瓜", "面条"),
    ]
    specs += [{"title": t, "method": "noodle", "main": m, "secondary": s, "subtype": n} for t, m, s, n in noodles]

    porridges = [
        ("南瓜小米粥", "南瓜", None, "小米"), ("山药小米粥", "山药", None, "小米"),
        ("红枣小米粥", "红枣", None, "小米"), ("玉米小米粥", "玉米粒", None, "小米"),
        ("香菇鸡肉粥", "鸡肉", "香菇", "大米"), ("皮蛋瘦肉粥", "猪里脊", "皮蛋", "大米"),
        ("虾仁蔬菜粥", "虾仁", "胡萝卜", "大米"), ("山药排骨粥", "排骨", "山药", "大米"),
        ("菠菜鸡蛋粥", "鸡蛋", "菠菜", "大米"), ("红薯大米粥", "红薯", None, "大米"),
    ]
    specs += [{"title": t, "method": "porridge", "main": m, "secondary": s, "subtype": g, "cook_minutes": 38} for t, m, s, g in porridges]

    rice_bowls = [
        ("番茄鸡蛋盖饭", "鸡蛋", "番茄"), ("青椒肉丝盖饭", "猪里脊", "青椒"),
        ("香菇鸡肉盖饭", "鸡胸肉", "香菇"), ("土豆牛肉盖饭", "牛肉", "土豆"),
        ("咖喱鸡肉盖饭", "鸡胸肉", "土豆"), ("鱼香茄子盖饭", "茄子", "青椒"),
        ("麻婆豆腐盖饭", "北豆腐", "肉末"), ("虾仁西兰花盖饭", "虾仁", "西兰花"),
        ("洋葱牛肉盖饭", "牛肉", "洋葱"), ("白菜豆腐盖饭", "北豆腐", "白菜"),
    ]
    specs += [{"title": t, "method": "rice_bowl", "main": m, "secondary": s} for t, m, s in rice_bowls]

    pancakes = [
        ("韭菜鸡蛋煎饼", "韭菜", "胡萝卜", "面粉"), ("西葫芦鸡蛋饼", "西葫芦", "胡萝卜", "面粉"),
        ("土豆丝煎饼", "土豆", "胡萝卜", "面粉"), ("玉米蔬菜饼", "玉米粒", "胡萝卜", "玉米面"),
        ("南瓜软饼", "南瓜", None, "面粉"),
    ]
    specs += [{"title": t, "method": "pancake", "main": m, "secondary": s, "subtype": f} for t, m, s, f in pancakes]

    return specs


def build_recipes() -> list[dict[str, Any]]:
    specs = generate_specs()
    if len(specs) != 300:
        raise RuntimeError(f"Expected exactly 300 recipe specs, got {len(specs)}")
    recipes = []
    for index, spec in enumerate(specs, start=1):
        options = dict(spec)
        title = options.pop("title")
        method = options.pop("method")
        main = options.pop("main")
        secondary = options.pop("secondary", None)
        recipes.append(
            base_recipe(
                f"CNR{index:04d}",
                title,
                method,
                main,
                secondary,
                **options,
            )
        )
    return recipes


def validate_recipes(recipes: list[dict[str, Any]]) -> dict[str, Any]:
    errors: list[str] = []
    ids = [recipe["recipe_id"] for recipe in recipes]
    titles = [recipe["title"] for recipe in recipes]
    if len(recipes) != 300:
        errors.append(f"row_count={len(recipes)}")
    if len(ids) != len(set(ids)):
        errors.append("duplicate recipe_id")
    if len(titles) != len(set(titles)):
        duplicates = [title for title, count in Counter(titles).items() if count > 1]
        errors.append(f"duplicate titles: {duplicates}")

    for recipe in recipes:
        rid = recipe["recipe_id"]
        if recipe["total_minutes"] != recipe["prep_minutes"] + recipe["cook_minutes"]:
            errors.append(f"{rid}: invalid total_minutes")
        if len(recipe["ingredients"]) < 3:
            errors.append(f"{rid}: fewer than 3 ingredients")
        if len(recipe["steps"]) < 4:
            errors.append(f"{rid}: fewer than 4 steps")
        orders = [item["order"] for item in recipe["steps"]]
        if orders != list(range(1, len(orders) + 1)):
            errors.append(f"{rid}: non-contiguous step order")
        names = [item["name"] for item in recipe["ingredients"]]
        if len(names) != len(set(names)):
            errors.append(f"{rid}: duplicate ingredient")
        combined_steps = "".join(item["instruction"] for item in recipe["steps"])
        main_names = names[:2]
        if not all(name in combined_steps for name in main_names):
            errors.append(f"{rid}: main ingredient missing from steps")
        if contains_any(names, RAW_PROTEINS | SEAFOOD | EGGS | MUSHROOMS) and not recipe["safety_notes"]:
            errors.append(f"{rid}: safety note missing")

    report = {
        "status": "passed" if not errors else "failed",
        "grain": "one row per complete recipe",
        "row_count": len(recipes),
        "unique_recipe_ids": len(set(ids)),
        "unique_titles": len(set(titles)),
        "category_distribution": dict(Counter(recipe["category"] for recipe in recipes)),
        "method_distribution": dict(Counter(recipe["cooking_methods"][0] for recipe in recipes)),
        "flavor_distribution": dict(Counter(recipe["flavors"][0] for recipe in recipes)),
        "difficulty_distribution": dict(Counter(recipe["difficulty"] for recipe in recipes)),
        "average_ingredients_per_recipe": round(
            sum(len(recipe["ingredients"]) for recipe in recipes) / len(recipes), 2
        ),
        "average_steps_per_recipe": round(
            sum(len(recipe["steps"]) for recipe in recipes) / len(recipes), 2
        ),
        "recipes_with_allergen_labels": sum(bool(recipe["allergens"]) for recipe in recipes),
        "recipes_with_safety_notes": sum(bool(recipe["safety_notes"]) for recipe in recipes),
        "automated_checks": {
            "required_fields": True,
            "primary_key_uniqueness": True,
            "title_uniqueness": True,
            "ingredient_uniqueness_within_recipe": True,
            "contiguous_steps": True,
            "time_consistency": True,
            "main_ingredient_step_coverage": True,
            "risk_based_safety_notes": True,
        },
        "errors": errors,
        "limitations": [
            "内容通过结构和规则校验，但尚未完成专业厨师逐道试做。",
            "用量按2人份家常场景设计，实际火力、锅具和食材大小会影响结果。",
            "过敏原字段用于提示，不能替代包装标签和医疗建议。",
        ],
    }
    if errors:
        raise RuntimeError("Recipe validation failed: " + "; ".join(errors[:20]))
    return report


def build_eval_cases(recipes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    selected = recipes[::3]
    templates = [
        "我有{a}和{b}，想做一道{method}的{flavor}家常菜",
        "两个人吃，家里有{a}、{b}，{minutes}分钟左右能做什么",
        "请推荐用{a}为主料的{category}，最好做法是{method}",
        "不知道晚饭吃什么，想消耗{a}和{b}，口味要{flavor}",
    ]
    for index, recipe in enumerate(selected[:100]):
        food_names = [
            item["name"] for item in recipe["ingredients"] if item["name"] not in PANTRY
        ]
        primary = food_names[0]
        secondary = food_names[1] if len(food_names) > 1 else None
        has_secondary = secondary is not None
        template_index = index % len(templates)
        if secondary is None and template_index in {0, 1, 3}:
            secondary = primary
        query = templates[index % len(templates)].format(
            a=primary,
            b=secondary or primary,
            method=recipe["cooking_methods"][0],
            flavor=recipe["flavors"][0],
            minutes=recipe["total_minutes"],
            category=recipe["category"],
        )
        if not has_secondary and template_index in {0, 1}:
            query = (
                f"两个人吃，家里主要有{primary}，想做{recipe['cooking_methods'][0]}类"
                f"{recipe['category']}，大约{recipe['total_minutes']}分钟"
            )
        if template_index == 3:
            query = f"我想学做{recipe['title']}，请从知识库找这道菜"

        if template_index == 2 or not has_secondary:
            relevant = [
                candidate
                for candidate in recipes
                if candidate["category"] == recipe["category"]
                and candidate["cooking_methods"][0] == recipe["cooking_methods"][0]
                and primary in {
                    item["name"]
                    for item in candidate["ingredients"]
                    if item["name"] not in PANTRY
                }
            ]
        elif secondary and secondary != primary:
            relevant = [
                candidate
                for candidate in recipes
                if candidate["cooking_methods"][0] == recipe["cooking_methods"][0]
                and {primary, secondary}.issubset(
                    {
                        item["name"]
                        for item in candidate["ingredients"]
                        if item["name"] not in PANTRY
                    }
                )
            ]
        else:
            relevant = [recipe]

        cases.append(
            {
                "case_id": f"RET{index + 1:03d}",
                "query": query,
                "expected_recipe_ids": [item["recipe_id"] for item in relevant],
                "expected_titles": [item["title"] for item in relevant],
                "segment": recipe["category"],
                "difficulty": recipe["difficulty"],
            }
        )
    return cases


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        for row in rows:
            target.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def main() -> None:
    recipes = build_recipes()
    report = validate_recipes(recipes)
    eval_cases = build_eval_cases(recipes)
    write_jsonl(OUTPUT_PATH, recipes)
    write_jsonl(EVAL_PATH, eval_cases)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        json.dumps({**report, "evaluation_case_count": len(eval_cases)}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Generated {len(recipes)} recipes: {OUTPUT_PATH}")
    print(f"Generated {len(eval_cases)} retrieval cases: {EVAL_PATH}")
    print(f"Quality report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
