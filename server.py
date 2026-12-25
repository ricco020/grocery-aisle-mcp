#!/usr/bin/env python3
"""grocery-aisle-mcp: a dependency-free MCP server (stdio) that sorts a grocery list by supermarket section.

Tools: grocery_sort_by_aisle, where_is_item. Python 3.8+, standard library only.
Data: 64 hard-to-find items from https://z-ax.com/grocerylist/what-aisle-is-it-in/ plus a keyword dictionary
of common grocery items. MIT License.
"""
import json, re, sys

GROCERY_HARD = {
    'active dry yeast': ('Baking', 'Baking aisle near flour (some stores keep fresh yeast in the dairy case)'),
    'almond flour': ('Baking', 'Baking aisle or the gluten-free section'),
    'anchovy paste': ('Pantry', 'Near canned tuna and sardines, or next to tomato paste'),
    'bagged ice': ('Frozen', 'Freezer near the front doors or checkout'),
    'batteries': ('Household', 'Checkout lanes or the household and electronics aisle'),
    'bottled lemon juice': ('Produce', 'Produce, next to the lemons, or the juice aisle'),
    'bouillon cubes': ('Pantry', 'Soup aisle, next to boxed broth'),
    'buttermilk': ('Dairy', 'Dairy case, near the milk and cream'),
    'canned pumpkin': ('Baking', 'Baking aisle, near pie filling'),
    'capers': ('Condiments', 'Condiment aisle, near olives and pickles'),
    'charcoal': ('Household', 'Seasonal or outdoor section, sometimes by the entrance'),
    'chia seeds': ('Natural foods', 'Natural or health foods aisle, sometimes baking'),
    'chipotle peppers in adobo': ('International', 'Hispanic foods aisle, small cans'),
    'club soda and tonic': ('Drinks', 'Beverage aisle, mixers section'),
    'cocoa powder': ('Baking', 'Baking aisle, near chocolate chips'),
    'coconut milk (canned)': ('International', 'Asian or Thai foods in the international aisle'),
    'cornstarch': ('Baking', 'Baking aisle, beside flour and baking soda'),
    'couscous': ('Pantry', 'Rice and pasta aisle'),
    'cream of tartar': ('Baking', 'Spice rack in the baking aisle, next to baking soda and baking powder'),
    'dates': ('Produce', 'Dried fruit display in produce, or dried fruit in the baking aisle'),
    'distilled water': ('Drinks', 'Water section of the beverage aisle'),
    'evaporated milk': ('Baking', 'Baking aisle, shelved with sweetened condensed milk'),
    'fish sauce': ('International', 'Asian foods in the international aisle'),
    'food coloring': ('Baking', 'Baking aisle, near sprinkles and extracts'),
    'fresh herbs': ('Produce', 'Refrigerated rack in produce'),
    'fresh pesto': ('Dairy', 'Refrigerated case next to fresh pasta (jarred pesto: pasta sauce aisle)'),
    'gelatin': ('Baking', 'Baking aisle, next to Jell-O and pudding mixes'),
    'ghee': ('Pantry', 'Cooking oils aisle or Indian foods, a few stores keep it by the butter'),
    'graham crackers': ('Snacks', 'Cookie and cracker aisle'),
    'grits': ('Pantry', 'Breakfast aisle, next to oatmeal'),
    'hoisin sauce': ('International', 'Asian foods in the international aisle'),
    'hummus': ('Deli', 'Deli or the refrigerated dips case in produce'),
    'kombucha': ('Drinks', 'Refrigerated drinks, often in produce'),
    'liquid smoke': ('Condiments', 'Condiment aisle, near barbecue sauce'),
    'marshmallows': ('Baking', 'Baking aisle, sometimes with cookies and snacks'),
    'masa harina': ('International', 'Hispanic foods aisle, sometimes with the flours'),
    'matzo meal': ('International', 'Kosher section of the international aisle'),
    'miso paste': ('Produce', 'Refrigerated case in produce near the tofu, or Asian foods fridge'),
    'molasses': ('Baking', 'Baking aisle, near corn syrup and pancake syrup'),
    'nutritional yeast': ('Natural foods', 'Natural foods aisle or the bulk bins'),
    'oat milk': ('Dairy', 'Plant milks in the dairy case (shelf-stable cartons: beverage or natural aisle)'),
    'panko breadcrumbs': ('Pantry', 'With the breadcrumbs (often near stuffing mix), or Asian foods'),
    'parchment paper': ('Household', 'Foil and food wrap aisle'),
    'pectin': ('Baking', 'Baking aisle or the canning supplies shelf'),
    'phyllo dough': ('Frozen', 'Frozen desserts, near pie shells'),
    'pine nuts': ('Baking', 'Baking aisle nut section, or a nut display in produce'),
    'polenta': ('Pantry', 'Grains aisle, the ready-made tubes often sit in produce'),
    'puff pastry': ('Frozen', 'Frozen desserts, near pie shells and phyllo'),
    'quinoa': ('Pantry', 'Rice and grains aisle'),
    'refrigerated pie crust': ('Dairy', 'Dairy case, next to canned biscuit dough'),
    'rice paper': ('International', 'Asian foods aisle'),
    'rice vinegar': ('International', 'Asian foods aisle, or with the other vinegars'),
    'ricotta': ('Dairy', 'Dairy case with the cheeses, or specialty cheese by the deli'),
    'sesame oil': ('International', 'Asian foods aisle, sometimes with cooking oils'),
    'sriracha': ('International', 'Asian foods aisle or with hot sauces'),
    'sun-dried tomatoes': ('Pantry', 'Near jarred pasta sauce, or dried fruit in produce'),
    'sweetened condensed milk': ('Baking', 'Baking aisle, next to evaporated milk'),
    'tahini': ('International', 'Middle Eastern foods in the international aisle, or next to peanut butter'),
    'tofu': ('Produce', 'Refrigerated case in produce'),
    'tomato paste': ('Pantry', 'Canned vegetables or pasta sauce aisle'),
    'vanilla extract': ('Baking', 'Baking aisle, spice and extract section'),
    'water chestnuts': ('International', 'Canned goods in the Asian foods aisle'),
    'wonton wrappers': ('Produce', 'Refrigerated case in produce, near the tofu'),
    'worcestershire sauce': ('Condiments', 'Condiment aisle, next to steak sauce'),
}
GROCERY_KW = {
    "Produce": "apple, banana, tomato, potato, onion, carrot, lettuce, garlic, avocado, lemon, lime, orange, grape, strawberry, blueberry, raspberry, berry, pear, peach, plum, mango, pineapple, melon, watermelon, kiwi, cucumber, bell pepper, zucchini, courgette, broccoli, cauliflower, spinach, kale, cabbage, celery, mushroom, ginger, parsley, cilantro, coriander, basil, mint, leek, shallot, salad, squash, pumpkin, sweet potato, fruit, vegetable, veggie, asparagus, eggplant, aubergine, radish, beet, scallion, green onion, corn on the cob",
    "Bakery": "bread, bagel, croissant, baguette, bun, roll, tortilla, wrap, pita, muffin, cake, donut, doughnut, brioche, sourdough, naan",
    "Deli": "salami, prosciutto, hummus, rotisserie chicken, sliced turkey, pastrami, deli",
    "Meat & seafood": "chicken, beef, pork, steak, mince, ground beef, ground turkey, turkey, lamb, sausage, bacon, ham, fish, salmon, shrimp, prawn, cod, tilapia, meat, meatball, rib, veal",
    "Dairy & eggs": "milk, butter, cheese, yogurt, yoghurt, egg, cream, sour cream, cottage cheese, mozzarella, cheddar, parmesan, feta, cream cheese, margarine, kefir",
    "Frozen": "ice cream, frozen, ice, popsicle, waffle, pizza, frozen pizza, frozen peas, fries",
    "Pantry": "rice, pasta, spaghetti, noodle, flour, sugar, salt, olive oil, oil, vinegar, cereal, oat, oatmeal, bean, lentil, chickpea, canned, soup, broth, stock, tomato sauce, tomato paste, peanut butter, jam, jelly, honey, spice, black pepper, cinnamon, tuna, peas",
    "Condiments": "ketchup, mustard, mayo, mayonnaise, relish, pickle, olive, hot sauce, soy sauce, salad dressing, bbq sauce",
    "Baking": "baking soda, baking powder, yeast, vanilla, cocoa, chocolate chip, sprinkle, brown sugar, powdered sugar, cornstarch",
    "Snacks": "chips, crisps, chocolate, cookie, biscuit, nut, popcorn, cracker, pretzel, candy, granola bar",
    "Drinks": "coffee, tea, water, juice, soda, beer, wine, sparkling water, lemonade, kombucha, energy drink, oat milk, almond milk, soy milk",
    "Household": "dish soap, detergent, laundry, paper towel, toilet paper, trash bag, bin bag, sponge, foil, plastic wrap, battery, batteries, light bulb, napkin, cleaner, bleach",
    "Personal care": "shampoo, conditioner, toothpaste, toothbrush, deodorant, soap, razor, tissue, lotion, sunscreen, floss",
    "Baby & pet": "diaper, nappy, nappies, baby wipe, wipe, formula, baby food, dog food, cat food, cat litter, pet food",
}
GROCERY_ORDER = ["Produce", "Bakery", "Deli", "Meat & seafood", "Dairy & eggs", "Pantry", "Baking", "Condiments", "International",
                 "Natural foods", "Snacks", "Drinks", "Frozen", "Household", "Personal care", "Baby & pet", "Other"]

def _gnorm(s):
    out = []
    for w in re.sub(r"[^a-z0-9 ]", " ", str(s).lower()).split():
        if len(w) > 4 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 4 and w.endswith("oes"):
            w = w[:-2]
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        if len(w) > 3 and w.endswith("ie"):  # cookie(s), brownie(s) : meme forme que cookies -> cooky
            w = w[:-2] + "y"
        out.append(w)
    return " ".join(out)

_GKW = sorted({(_gnorm(k), sec) for sec, ws in GROCERY_KW.items() for k in ws.split(",") if k.strip()},
              key=lambda t: (-len(t[0]), t[0]))
_GHARD = {_gnorm(k): ({"Dairy": "Dairy & eggs"}.get(v[0], v[0]), v[1]) for k, v in GROCERY_HARD.items()}

def _gsection(item):
    n = _gnorm(item)
    if n in _GHARD:
        return _GHARD[n]
    pad = " " + n + " "
    for k, sec in _GKW:  # plus long mot-cle d abord : "peanut butter" avant "butter", "ice cream" avant "cream"
        if " " + k + " " in pad:
            return sec, None
    return "Other", None

def grocery_sort_by_aisle(items, store_layout=None):
    if isinstance(items, str):
        items = re.split(r"[\n,;]+", items)
    items = [re.sub(r"^\s*(?:[-*\u2022]|\[ ?x? ?\]|\d+[.)])\s*", "", str(x)).strip() for x in items]
    items = [x for x in items if x][:200]
    order = list(GROCERY_ORDER)
    if store_layout:
        lay = [str(s).strip().lower() for s in store_layout if str(s).strip()]
        def rank(sec):
            for i, l in enumerate(lay):
                if l in sec.lower() or sec.lower().split(" ")[0] in l:
                    return i
            return 100 + GROCERY_ORDER.index(sec)
        order.sort(key=rank)
    groups, tips = {}, []
    for it in items:
        sec, where = _gsection(it)
        groups.setdefault(sec, []).append(it)
        if where:
            tips.append({"item": it, "section": sec, "where_to_look": where})
    order += [s for s in groups if s not in order]
    sections = [{"section": s, "items": groups[s]} for s in order if s in groups]
    res = {"item_count": len(items), "walking_order": [s["section"] for s in sections], "sections": sections,
           "unmatched": groups.get("Other", []),
           "checklist": "\n".join("%s:\n%s" % (s["section"], "\n".join("[ ] " + i for i in s["items"])) for s in sections),
           "note": "Typical supermarket layout (fresh perimeter first, frozen last). Aisle numbers vary by store: pass store_layout to follow your store."}
    if tips:
        res["hard_to_find"] = tips
        res["aisle_finder"] = "https://z-ax.com/grocerylist/"
    return res



def where_is_item(item):
    sec, where = _gsection(item)
    return {"item": item, "section": sec, "where_to_look": where or "Look in the %s section." % sec if sec != "Other" else "Not in the dictionary: ask staff or check the store app."}

PROTO = "2025-06-18"
TOOLS = [
    {"name": "grocery_sort_by_aisle",
     "description": "Group a grocery list into supermarket sections in a typical walking order (fresh perimeter first, frozen last). Returns sections, a printable checklist, unmatched items and tips for hard-to-find items.",
     "inputSchema": {"type": "object", "properties": {
         "items": {"description": "List of items, or one string separated by commas or new lines", "anyOf": [{"type": "array", "items": {"type": "string"}}, {"type": "string"}]},
         "store_layout": {"type": "array", "items": {"type": "string"}, "description": "Optional order of sections in your store, e.g. [\"produce\", \"dairy\", \"frozen\"]"}},
         "required": ["items"]},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
    {"name": "where_is_item",
     "description": "Tell which supermarket section an item is usually in, with a where-to-look tip for hard-to-find items (nutritional yeast, tahini, capers, ghee...).",
     "inputSchema": {"type": "object", "properties": {"item": {"type": "string"}}, "required": ["item"]},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
]
FUNCS = {"grocery_sort_by_aisle": grocery_sort_by_aisle, "where_is_item": where_is_item}

def handle(msg):
    m, p, i = msg.get("method"), msg.get("params") or {}, msg.get("id")
    if i is None:
        return None
    try:
        if m == "initialize":
            r = {"protocolVersion": p.get("protocolVersion") or PROTO, "capabilities": {"tools": {}},
                 "serverInfo": {"name": "grocery-aisle-mcp", "version": "1.0.0"}}
        elif m == "tools/list":
            r = {"tools": TOOLS}
        elif m == "tools/call":
            f = FUNCS.get(p.get("name"))
            if not f:
                return {"jsonrpc": "2.0", "id": i, "error": {"code": -32602, "message": "unknown tool"}}
            out = f(**(p.get("arguments") or {}))
            r = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}], "structuredContent": out}
        elif m == "ping":
            r = {}
        else:
            return {"jsonrpc": "2.0", "id": i, "error": {"code": -32601, "message": "method not found"}}
        return {"jsonrpc": "2.0", "id": i, "result": r}
    except Exception as e:
        return {"jsonrpc": "2.0", "id": i, "result": {"content": [{"type": "text", "text": "error: %s" % e}], "isError": True}}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            resp = handle(json.loads(line))
        except ValueError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
