#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор сайта для кондитера.
Структура:
  images/     — фото тортов для каталога
  recipes/    — описания тортов ([Категория] в первой строке)
  prices/     — цены (2 строки: цена за кг, украшения)
  projects/   — готовые проекты (подпапки с фото + desc.txt)
Запустите: python generate.py
"""

import os
import re
import html as html_mod
import traceback

# ===== ВАЖНО: ПЕРЕХОДИМ В ПАПКУ С ФАЙЛОМ =====
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
# =============================================

print("=" * 60)
print("РАБОЧАЯ ПАПКА:", os.getcwd())
print("=" * 60)

IMAGES_DIR = "images"
RECIPES_DIR = "recipes"
PRICES_DIR = "prices"
PROJECTS_DIR = "projects"
OUTPUT = "index.html"
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg")

def slugify(name):
    return re.sub(r"[^\w]", "", name.lower())

def parse_recipe(text):
    lines = text.splitlines()
    category = "Другое"
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("[") and stripped.endswith("]"):
            category = stripped[1:-1].strip()
            lines = lines[:i] + lines[i+1:]
            break
        else:
            break
    desc = "\n".join(lines).strip()
    return category, desc

def parse_price(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    price_kg = ""
    decor = ""
    for line in lines:
        low = line.lower()
        if any(w in low for w in ["кг", "цена", "стоимость", "руб"]):
            m = re.search(r"[\d\s]+", line)
            price_kg = (m.group().replace(" ", "") + " ₽/кг") if m else line
        elif any(w in low for w in ["украш", "декор"]):
            m = re.search(r"[\d\s]+", line)
            decor = (m.group().replace(" ", "") + " ₽") if m else line
    if not price_kg and lines:
        price_kg = lines[0]
    if not price_kg or price_kg.strip() in ("", "₽/кг"):
        price_kg = '2000 ₽/кг'
    if not decor and len(lines) > 1:
        decor = lines[1]
    return price_kg, decor

def find_images():
    result = {}
    if not os.path.isdir(IMAGES_DIR):
        print(f"  ⚠️ Папка '{IMAGES_DIR}' не найдена")
        return result
    for f in os.listdir(IMAGES_DIR):
        if f.lower().endswith(IMAGE_EXTS):
            result[slugify(os.path.splitext(f)[0])] = f
    return result

def find_recipes():
    result = {}
    if not os.path.isdir(RECIPES_DIR):
        print(f"  ⚠️ Папка '{RECIPES_DIR}' не найдена")
        return result
    for f in os.listdir(RECIPES_DIR):
        if f.lower().endswith(".txt"):
            with open(os.path.join(RECIPES_DIR, f), "r", encoding="utf-8") as file:
                content = file.read()
            result[slugify(os.path.splitext(f)[0])] = (f, content)
    return result

def find_prices():
    result = {}
    if not os.path.isdir(PRICES_DIR):
        print(f"  ⚠️ Папка '{PRICES_DIR}' не найдена")
        return result
    for f in os.listdir(PRICES_DIR):
        if f.lower().endswith(".txt"):
            with open(os.path.join(PRICES_DIR, f), "r", encoding="utf-8") as file:
                content = file.read()
            result[slugify(os.path.splitext(f)[0])] = (f, content)
    return result

def find_projects():
    projects = []
    if not os.path.isdir(PROJECTS_DIR):
        print(f"  ⚠️ Папка '{PROJECTS_DIR}' не найдена")
        return projects
    for name in sorted(os.listdir(PROJECTS_DIR)):
        path = os.path.join(PROJECTS_DIR, name)
        if not os.path.isdir(path):
            continue
        imgs = []
        desc = ""
        for f in sorted(os.listdir(path)):
            fp = os.path.join(path, f)
            if f.lower().endswith(IMAGE_EXTS):
                imgs.append(os.path.join(PROJECTS_DIR, name, f).replace("\\", "/"))
            elif f.lower() == "desc.txt":
                with open(fp, "r", encoding="utf-8") as file:
                    desc = file.read().strip()
        imgs = imgs[:5]
        projects.append({"id": slugify(name), "title": name.replace("_", " ").replace("-", " ").title(), "imgs": imgs, "desc": desc})
    return projects

def hue(title):
    return abs(hash(title)) % 360

def grad(title):
    h = hue(title)
    return "linear-gradient(135deg, hsl(%d, 60%%, 75%%) 0%%, hsl(%d, 50%%, 55%%) 100%%)" % (h, h)

def build():
    images = find_images()
    recipes = find_recipes()
    prices = find_prices()
    projects = find_projects()
    all_slugs = set(images.keys()) | set(recipes.keys()) | set(prices.keys())
    
    print("\n[КАТАЛОГ] Найдено тортов:", len(all_slugs))
    print("[ПРОЕКТЫ] Найдено проектов:", len(projects))
    
    if not all_slugs and not projects:
        print("\n⚠️  НЕ НАЙДЕНО НИ ОДНОГО ТОРТА И НИ ОДНОГО ПРОЕКТА!")
        print("   Создайте папки и добавьте файлы:")
        print(f"   - {IMAGES_DIR}/  — изображения")
        print(f"   - {RECIPES_DIR}/  — описания (.txt)")
        print(f"   - {PRICES_DIR}/  — цены (.txt)")
        print(f"   - {PROJECTS_DIR}/  — папки с фото и desc.txt")
    
    cakes = []
    all_categories = set()
    
    for slug in sorted(all_slugs):
        img = images.get(slug)
        rec = recipes.get(slug)
        pr = prices.get(slug)
        if rec:
            title = os.path.splitext(rec[0])[0].replace("_", " ").replace("-", " ")
            category, full_text = parse_recipe(rec[1])
        else:
            title = os.path.splitext(img)[0].replace("_", " ").replace("-", " ") if img else slug
            category, full_text = "Другое", ""
        all_categories.add(category)
        if pr:
            price_kg, decor = parse_price(pr[1])
        else:
            price_kg, decor = "2000 ₽/кг", ""
        short = full_text.replace("\n", " ").strip()
        short = short[:150] + "..." if len(short) > 150 else short
        cakes.append({"id": slug, "title": title.title(), "category": category, "short": short, "text": full_text, "img": img, "color": grad(title), "price_kg": price_kg, "decor": decor})
    
    filters_html = '<button class="filter-chip active" data-cat="all">Все</button>'
    cards_html = []
    modals_html = []
    cake_names_js = []
    
    if not cakes:
        cards_html.append('    <div class="empty-state" style="grid-column:1/-1;"><div>🍰 Нет тортов в каталоге</div><div style="font-size:13px;margin-top:4px;">Добавьте файлы в папки images/, recipes/, prices/</div></div>')
    
    for c in cakes:
        safe_title = html_mod.escape(c["title"])
        safe_id = html_mod.escape(c["id"])
        safe_cat = html_mod.escape(slugify(c["category"]))
        cake_names_js.append("'%s':'%s'" % (safe_id, safe_title))
        if c["img"]:
            img_block = '<img src="%s/%s" alt="%s">' % (IMAGES_DIR, html_mod.escape(c["img"]), safe_title)
        else:
            img_block = '<div style="background:%s;height:100%%;display:flex;align-items:center;justify-content:center;color:white;font-weight:700;text-align:center;padding:20px;">%s</div>' % (c["color"], safe_title)
        price_badge = '<div class="price-badge">%s</div>' % html_mod.escape(c["price_kg"] if c["price_kg"] else '2000 ₽/кг')
        cards_html.append('    <div class="card cake-card" data-cat="%s" onclick="openModal(\'%s\')">\n      <div class="card-img">%s%s</div>\n      <div class="card-body">\n        <div class="card-title">%s</div>\n        <div class="card-desc">%s</div>\n      </div>\n    </div>' % (safe_cat, safe_id, price_badge, img_block, safe_title, html_mod.escape(c["short"] or "Нет описания")))
        price_block = ""
        if c["price_kg"] or c["decor"]:
            price_block = '<div class="price-block">'
            if c["price_kg"]:
                price_block += '<div class="price-row"><span>💰 Цена за кг</span><span class="price-val">%s</span></div>' % html_mod.escape(c["price_kg"])
            if c["decor"]:
                price_block += '<div class="price-row"><span>🎀 Украшения</span><span class="price-val">%s</span></div>' % html_mod.escape(c["decor"])
            price_block += '</div>'
        formatted_text = html_mod.escape(c["text"]).replace("\n", "<br>")
        calc_block = '''<div class="calc-wrap">
        <div class="calc-title">🧮 Расчёт стоимости</div>
        <div class="calc-row"><label>Вес торта, кг</label><input type="number" id="calc-weight-{id}" value="1" min="0.5" step="0.1" oninput="recalc('{id}')"></div>
        <div style="text-align:right;font-size:13px;color:var(--muted);margin-bottom:12px;">2000 ₽/кг</div>
        <div style="font-size:14px;font-weight:700;margin-bottom:10px;color:var(--muted);">Украшения</div>
        <div class="calc-row"><label>Пряник <span class="calc-hint">от 400 руб.</span></label><input type="number" id="calc-pryanik-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-row"><label>Леденцы <span class="calc-hint">от 350 руб.</span></label><input type="number" id="calc-ledenec-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-row"><label>Шоколадные шары <span class="calc-hint">от 450 руб.</span></label><input type="number" id="calc-shar-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-row"><label>Ягоды <span class="calc-hint">вес, г × цена/100г</span></label><div class="calc-berries"><input type="number" id="calc-yagody-price-{id}" value="150" min="0" placeholder="₽" oninput="recalc('{id}')"><input type="number" id="calc-yagody-{id}" value="0" min="0" placeholder="г" oninput="recalc('{id}')"></div></div>
        <div class="calc-row"><label>Топперы не съедобные <span class="calc-hint">от 250 руб.</span></label><input type="number" id="calc-topper-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-row"><label>Шоколадные фигуры <span class="calc-hint">от 450 руб.</span></label><input type="number" id="calc-figura-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-row"><label>Безе на палочке <span class="calc-hint">от 120 руб.</span></label><input type="number" id="calc-bezhe-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-total-line"><span class="calc-total-label">Итого:</span><span class="calc-total-val" id="calc-total-{id}">2000 ₽</span></div>
      </div>
      <button class="btn-cart" onclick="addToCart('{id}')">🛒 Добавить в корзину</button>'''.format(id=safe_id)
        modals_html.append('  <div class="modal cake-modal" id="modal-%s">\n    <div class="modal-header"><h2>%s</h2><button class="modal-close" onclick="closeModal(\'%s\')">✕</button></div>\n    <div class="modal-img">%s%s</div>\n    <div class="modal-body">\n      %s\n      <div class="description">%s</div>\n      %s\n      <div class="section-title">Отзывы</div>\n      <div class="reviews" id="reviews-%s"><div style="font-size:14px;color:var(--muted);padding:8px 0;">Пока нет отзывов. Будьте первым!</div></div>\n      <div class="review-form">\n        <input type="text" id="name-%s" placeholder="Ваше имя">\n        <textarea id="text-%s" placeholder="Поделитесь впечатлениями..."></textarea>\n        <button class="btn-primary" onclick="submitReview(\'%s\')">Оставить отзыв</button>\n      </div>\n    </div>\n  </div>' % (safe_id, safe_title, safe_id, price_badge, img_block, price_block, formatted_text or '<p style="color:var(--muted)">Нет описания</p>', calc_block, safe_id, safe_id, safe_id, safe_id))
    
    projects_html = []
    for p in projects:
        safe_id = html_mod.escape(p["id"])
        safe_title = html_mod.escape(p["title"])
        gallery = []
        for i, img_path in enumerate(p["imgs"]):
            active = " active" if i == 0 else ""
            gallery.append('<img src="%s" class="proj-img%s" data-idx="%d">' % (html_mod.escape(img_path), active, i))
        thumbs = []
        for i, img_path in enumerate(p["imgs"]):
            active = " active" if i == 0 else ""
            thumbs.append('<img src="%s" class="proj-thumb%s" onclick="showProjImg(\'%s\', %d)">' % (html_mod.escape(img_path), active, safe_id, i))
        dots = []
        for i in range(len(p["imgs"])):
            active = " active" if i == 0 else ""
            dots.append('<span class="proj-dot%s" onclick="showProjImg(\'%s\', %d)"></span>' % (active, safe_id, i))
        projects_html.append('    <div class="project-card">\n    <div class="proj-gallery" id="proj-gallery-%s">\n      <div class="proj-main">%s</div>\n      <div class="proj-thumbs">%s</div>\n      <div class="proj-dots">%s</div>\n    </div>\n    <div class="proj-body">\n      <h3>%s</h3>\n      <p>%s</p>\n    </div>\n  </div>' % (safe_id, "\n      ".join(gallery), "\n      ".join(thumbs), "\n      ".join(dots), safe_title, html_mod.escape(p["desc"]).replace("\n", "<br>") or '<span style="color:var(--muted)">Нет описания</span>'))
    
    if not projects_html:
        projects_html.append('    <div class="empty-state" style="grid-column:1/-1;"><div>📷 Пока нет проектов</div><div style="font-size:13px;margin-top:4px;">Добавьте папку в projects/ с фото и desc.txt</div></div>')
    
    cards_js = ",".join("'%s'" % html_mod.escape(c["id"]) for c in cakes)
    names_js = ",".join(cake_names_js)

    html_template = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Кусочек счастья</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
  :root { --bg: #fafafa; --fg: #111; --card: #fff; --border: #e5e5e5; --muted: #666; --primary: #111; --radius: 12px; }
  @media (prefers-color-scheme: dark) { :root { --bg: #111; --fg: #eee; --card: #1a1a1a; --border: #333; --muted: #aaa; --primary: #eee; } }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; background: var(--bg); color: var(--fg); padding: 12px; max-width: 960px; margin: 0 auto; line-height: 1.6; font-size: 16px; }
  .header { text-align: center; margin-bottom: 16px; position: relative; padding-top: 8px; }
  .header h1 { font-size: 24px; font-weight: 700; margin-bottom: 4px; letter-spacing: -0.3px; }
  .header p { font-size: 14px; color: var(--muted); }
  .cart-btn { position: fixed; top: 12px; right: 12px; z-index: 200; width: 48px; height: 48px; border-radius: 50%; background: var(--primary); color: var(--bg); border: none; display: flex; align-items: center; justify-content: center; font-size: 22px; cursor: pointer; box-shadow: 0 4px 12px rgba(0,0,0,0.25); transition: transform .15s; }
  .cart-btn:active { transform: scale(0.92); }
  .cart-count { position: absolute; top: -4px; right: -4px; background: #e74c3c; color: #fff; font-size: 11px; font-weight: 700; min-width: 20px; height: 20px; border-radius: 10px; display: flex; align-items: center; justify-content: center; padding: 0 5px; }
  .tabs { display: flex; gap: 8px; margin-bottom: 16px; justify-content: center; flex-wrap: wrap; }
  .tab { padding: 10px 20px; border-radius: var(--radius); border: 1px solid var(--border); background: var(--card); font-size: 15px; cursor: pointer; font-family: inherit; color: var(--muted); transition: all .15s; font-weight: 600; min-height: 44px; }
  .tab:hover { border-color: var(--primary); }
  .tab.active { background: var(--primary); color: var(--bg); border-color: var(--primary); }
  .section { display: none; } .section.active { display: block; }
  .toolbar { display: flex; gap: 10px; margin-bottom: 12px; flex-wrap: wrap; align-items: center; }
  .search-box { flex: 1; min-width: 200px; position: relative; }
  .search-box input { width: 100%; padding: 12px 12px 12px 40px; border: 1px solid var(--border); border-radius: var(--radius); font-size: 16px; background: var(--card); color: var(--fg); outline: none; min-height: 44px; }
  .search-box input:focus { border-color: var(--primary); }
  .search-box svg { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); width: 18px; height: 18px; color: var(--muted); pointer-events: none; }
  .filters { display: flex; gap: 8px; margin-bottom: 14px; flex-wrap: nowrap; overflow-x: auto; padding-bottom: 4px; -webkit-overflow-scrolling: touch; }
  .filters::-webkit-scrollbar { display: none; }
  .filter-chip { padding: 8px 16px; border-radius: 20px; border: 1px solid var(--border); background: var(--card); font-size: 14px; cursor: pointer; font-family: inherit; color: var(--muted); transition: all .15s; white-space: nowrap; flex-shrink: 0; min-height: 36px; }
  .filter-chip:hover { border-color: var(--primary); }
  .filter-chip.active { background: var(--primary); color: var(--bg); border-color: var(--primary); }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px; }
  .card { border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; cursor: pointer; background: var(--card); transition: transform .15s, box-shadow .15s; }
  .card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
  .card-img { height: 200px; overflow: hidden; position: relative; }
  .card-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .card-body { padding: 14px 16px; }
  .card-title { font-size: 17px; font-weight: 700; margin-bottom: 6px; }
  .card-desc { font-size: 14px; color: var(--muted); line-height: 1.5; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
  .price-badge { position: absolute; top: 10px; right: 10px; background: var(--primary); color: var(--bg); padding: 6px 12px; border-radius: 8px; font-size: 13px; font-weight: 700; z-index: 2; }
  .modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.6); display: none; align-items: flex-end; justify-content: center; padding: 0; z-index: 100; backdrop-filter: blur(4px); }
  .modal-overlay.open { display: flex; }
  .modal { background: var(--card); border-radius: 16px 16px 0 0; max-width: 640px; width: 100%; max-height: 92vh; overflow-y: auto; display: none; border: 1px solid var(--border); animation: slideUp .25s ease; }
  @keyframes slideUp { from { transform: translateY(40px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
  .modal.open { display: block; }
  .modal-header { padding: 16px 20px 0; display: flex; justify-content: space-between; align-items: flex-start; position: sticky; top: 0; background: var(--card); z-index: 5; }
  .modal-header h2 { font-size: 20px; font-weight: 700; margin-right: 12px; }
  .modal-close { background: none; border: none; cursor: pointer; color: var(--muted); font-size: 22px; padding: 4px; border-radius: 8px; line-height: 1; min-width: 36px; min-height: 36px; }
  .modal-close:hover { background: rgba(128,128,128,0.1); }
  .modal-img { height: 220px; margin: 12px 20px; border-radius: 10px; overflow: hidden; position: relative; }
  .modal-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .modal-body { padding: 0 20px 20px; }
  .section-title { font-size: 16px; font-weight: 700; margin: 20px 0 10px; }
  .description { font-size: 15px; line-height: 1.7; color: var(--muted); margin-bottom: 16px; }
  .price-block { background: rgba(128,128,128,0.08); border-radius: 10px; padding: 14px 16px; margin: 14px 0; font-size: 15px; }
  .price-row { display: flex; justify-content: space-between; margin-bottom: 8px; }
  .price-row:last-child { margin-bottom: 0; }
  .price-val { font-weight: 700; }
  .calc-wrap { background: rgba(128,128,128,0.08); border-radius: 12px; padding: 16px; margin: 16px 0; }
  .calc-title { font-size: 16px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px; }
  .calc-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; font-size: 15px; min-height: 36px; }
  .calc-row label { display: flex; align-items: center; gap: 6px; flex: 1; }
  .calc-row .calc-hint { color: var(--muted); font-size: 12px; }
  .calc-row input[type="number"] { width: 64px; padding: 8px; border: 1px solid var(--border); border-radius: 8px; font-size: 15px; text-align: center; background: var(--card); color: var(--fg); min-height: 40px; }
  .calc-row input[type="number"]:focus { outline: none; border-color: var(--primary); }
  .calc-berries { display: flex; gap: 6px; }
  .calc-berries input { width: 60px !important; }
  .calc-total-line { margin-top: 12px; padding-top: 12px; border-top: 2px solid var(--border); display: flex; justify-content: space-between; align-items: center; }
  .calc-total-label { font-weight: 700; font-size: 16px; }
  .calc-total-val { font-weight: 800; font-size: 24px; color: var(--primary); }
  .btn-cart { width: 100%; padding: 14px; background: var(--primary); color: var(--bg); border: none; border-radius: var(--radius); font-size: 16px; font-weight: 700; cursor: pointer; font-family: inherit; margin: 14px 0; min-height: 52px; transition: opacity .15s, transform .1s; }
  .btn-cart:active { transform: scale(0.98); opacity: 0.85; }
  .review-item { padding: 12px 0; border-bottom: 1px solid var(--border); }
  .review-item:last-child { border-bottom: none; }
  .review-header { display: flex; justify-content: space-between; margin-bottom: 4px; }
  .review-author { font-size: 15px; font-weight: 700; }
  .review-date { font-size: 12px; color: var(--muted); }
  .review-text { font-size: 15px; color: var(--muted); line-height: 1.5; }
  .review-form { margin-top: 16px; padding-top: 16px; border-top: 1px solid var(--border); }
  .review-form input, .review-form textarea { width: 100%; padding: 12px; border: 1px solid var(--border); border-radius: var(--radius); font-size: 15px; margin-bottom: 10px; background: var(--card); color: var(--fg); font-family: inherit; outline: none; min-height: 44px; }
  .review-form textarea { min-height: 90px; resize: vertical; }
  .btn-primary { padding: 12px 24px; background: var(--primary); color: var(--bg); border: none; border-radius: var(--radius); font-size: 15px; font-weight: 700; cursor: pointer; font-family: inherit; min-height: 44px; }
  .btn-primary:active { opacity: 0.85; }
  .empty-state { text-align: center; padding: 48px 20px; color: var(--muted); grid-column: 1 / -1; }
  .projects-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px; }
  .project-card { border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; background: var(--card); transition: transform .15s, box-shadow .15s; }
  .project-card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
  .proj-gallery { padding: 12px; }
  .proj-main { height: 200px; border-radius: 8px; overflow: hidden; margin-bottom: 8px; position: relative; }
  .proj-main img { width: 100%; height: 100%; object-fit: cover; display: none; }
  .proj-main img.active { display: block; }
  .proj-thumbs { display: flex; gap: 6px; margin-bottom: 6px; overflow-x: auto; }
  .proj-thumb { width: 56px; height: 56px; border-radius: 6px; object-fit: cover; cursor: pointer; border: 2px solid transparent; opacity: 0.6; transition: all .15s; }
  .proj-thumb.active, .proj-thumb:hover { opacity: 1; border-color: var(--primary); }
  .proj-dots { display: flex; gap: 6px; justify-content: center; }
  .proj-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--border); cursor: pointer; transition: all .15s; }
  .proj-dot.active { background: var(--primary); }
  .proj-body { padding: 0 16px 16px; }
  .proj-body h3 { font-size: 17px; font-weight: 700; margin-bottom: 8px; }
  .proj-body p { font-size: 15px; color: var(--muted); line-height: 1.6; }
  .cart-modal .modal { border-radius: 16px 16px 0 0; max-height: 85vh; }
  .cart-modal .modal-header { padding: 16px 20px; border-bottom: 1px solid var(--border); }
  .cart-item { display: flex; gap: 12px; padding: 14px 0; border-bottom: 1px solid var(--border); align-items: flex-start; }
  .cart-item:last-child { border-bottom: none; }
  .cart-item-info { flex: 1; }
  .cart-item-title { font-weight: 700; font-size: 15px; margin-bottom: 4px; }
  .cart-item-meta { font-size: 13px; color: var(--muted); line-height: 1.5; }
  .cart-item-price { font-weight: 700; font-size: 16px; white-space: nowrap; margin-left: 8px; }
  .cart-item-remove { background: none; border: none; color: #e74c3c; font-size: 20px; cursor: pointer; padding: 4px; min-width: 32px; min-height: 32px; display: flex; align-items: center; justify-content: center; }
  .cart-empty { text-align: center; padding: 40px 20px; color: var(--muted); font-size: 15px; }
  .cart-footer { position: sticky; bottom: 0; background: var(--card); padding: 14px 20px; border-top: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; }
  .cart-footer-label { font-size: 15px; color: var(--muted); }
  .cart-footer-total { font-size: 22px; font-weight: 800; }
  .cart-clear { background: none; border: 1px solid var(--border); color: var(--muted); padding: 8px 16px; border-radius: 8px; font-size: 13px; cursor: pointer; font-family: inherit; }
  @media (min-width: 640px) { .modal-overlay { align-items: center; padding: 20px; } .modal { border-radius: 16px; max-height: 90vh; } .cart-modal .modal { border-radius: 16px; max-height: 80vh; width: 480px; } body { padding: 20px; } .header h1 { font-size: 28px; } }
  @media (max-width: 380px) { .grid { grid-template-columns: 1fr; } .projects-grid { grid-template-columns: 1fr; } .header h1 { font-size: 20px; } .tab { padding: 8px 14px; font-size: 14px; } .calc-row { font-size: 14px; } .calc-row input[type="number"] { width: 56px; padding: 6px; } }
</style>
</head>
<body>

<button class="cart-btn" onclick="openCart()" aria-label="Корзина">
  🛒
  <span class="cart-count" id="cartCount" style="display:none;">0</span>
</button>

<div class="header">
  <h1>Кусочек счастья</h1>
  <p>Домашние торты на заказ</p>
</div>

<div class="tabs">
  <button class="tab active" data-tab="catalog">🎂 Каталог тортов</button>
  <button class="tab" data-tab="projects">📷 Готовые проекты</button>
</div>

<div id="catalog" class="section active">
  <div class="toolbar">
    <div class="search-box">
      <svg viewBox="0 0 24 24" fill="none"><path d="M11.5 3C16.1944 3 20 6.80558 20 11.5C20 13.523 19.2933 15.381 18.1132 16.8404L21.1364 19.8636C21.4879 20.2151 21.4879 20.7849 21.1364 21.1364C20.7849 21.4879 20.2151 21.4879 19.8636 21.1364L16.8404 18.1132C15.381 19.2933 13.523 20 11.5 20C6.80558 20 3 16.1944 3 11.5C3 6.80558 6.80558 3 11.5 3ZM11.5 18.2C15.2003 18.2 18.2 15.2003 18.2 11.5C18.2 7.79969 15.2003 4.8 11.5 4.8C7.79969 4.8 4.8 7.79969 4.8 11.5C4.8 15.2003 7.79969 18.2 11.5 18.2Z" fill="currentColor"/></svg>
      <input type="text" id="searchCatalog" placeholder="Поиск по названию или описанию...">
    </div>
  </div>
  <div class="filters" id="filters">
    """
    html_template += "    " + filters_html + "\n  </div>\n  <div class=\"grid\" id=\"cakeGrid\">\n"
    html_template += "\n    ".join(cards_html) + "\n  </div>\n  <div class=\"empty-state\" id=\"emptyCatalog\" style=\"display:none;\">\n    <div>Ничего не найдено</div>\n    <div style=\"font-size:13px;margin-top:4px;\">Попробуйте другой запрос или фильтр</div>\n  </div>\n</div>\n\n<div id=\"projects\" class=\"section\">\n  <div class=\"toolbar\">\n    <div class=\"search-box\">\n      <svg viewBox=\"0 0 24 24\" fill=\"none\"><path d=\"M11.5 3C16.1944 3 20 6.80558 20 11.5C20 13.523 19.2933 15.381 18.1132 16.8404L21.1364 19.8636C21.4879 20.2151 21.4879 20.7849 21.1364 21.1364C20.7849 21.4879 20.2151 21.4879 19.8636 21.1364L16.8404 18.1132C15.381 19.2933 13.523 20 11.5 20C6.80558 20 3 16.1944 3 11.5C3 6.80558 6.80558 3 11.5 3ZM11.5 18.2C15.2003 18.2 18.2 15.2003 18.2 11.5C18.2 7.79969 15.2003 4.8 11.5 4.8C7.79969 4.8 4.8 7.79969 4.8 11.5C4.8 15.2003 7.79969 18.2 11.5 18.2Z\" fill=\"currentColor\"/></svg>\n      <input type=\"text\" id=\"searchProjects\" placeholder=\"Поиск по проектам...\">\n    </div>\n  </div>\n  <div class=\"projects-grid\" id=\"projectsGrid\">\n"
    html_template += "\n    ".join(projects_html) + "\n  </div>\n  <div class=\"empty-state\" id=\"emptyProjects\" style=\"display:none;\">\n    <div>Ничего не найдено</div>\n  </div>\n</div>\n\n<div class=\"modal-overlay\" id=\"modalOverlay\" onclick=\"if(event.target===this)closeAllModals()\">\n"
    html_template += "\n  ".join(modals_html) + "\n</div>\n\n<div class=\"modal-overlay cart-modal\" id=\"cartOverlay\" onclick=\"if(event.target===this)closeCart()\">\n  <div class=\"modal\" id=\"cartModal\">\n    <div class=\"modal-header\" style=\"position:static;\">\n      <h2>🛒 Корзина</h2>\n      <button class=\"modal-close\" onclick=\"closeCart()\">✕</button>\n    </div>\n    <div class=\"modal-body\" id=\"cartBody\" style=\"padding-bottom:0;\">\n      <div class=\"cart-empty\" id=\"cartEmpty\">Корзина пуста</div>\n      <div id=\"cartList\"></div>\n    </div>\n    <div class=\"cart-footer\" id=\"cartFooter\" style=\"display:none;\">\n      <div>\n        <div class=\"cart-footer-label\">Итого</div>\n        <div class=\"cart-footer-total\" id=\"cartTotal\">0 ₽</div>\n      </div>\n      <button class=\"cart-clear\" onclick=\"clearCart()\">Очистить</button>\n    </div>\n  </div>\n</div>\n\n<script>\n"
    html_template += "const allIds = [" + cards_js + "];\nconst CAKE_NAMES = {" + names_js + "};\n\ndocument.querySelectorAll('.tab').forEach(tab => {\n  tab.addEventListener('click', () => {\n    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));\n    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));\n    tab.classList.add('active');\n    document.getElementById(tab.dataset.tab).classList.add('active');\n  });\n});\n\nfunction initFilters() {\n  const cards = document.querySelectorAll('.cake-card');\n  const cats = new Set();\n  cards.forEach(c => { if(c.dataset.cat) cats.add(c.dataset.cat); });\n  const container = document.getElementById('filters');\n  const allBtn = container.querySelector('[data-cat=\"all\"]');\n  container.innerHTML = '';\n  container.appendChild(allBtn);\n  Array.from(cats).sort().forEach(cat => {\n    const btn = document.createElement('button');\n    btn.className = 'filter-chip';\n    btn.dataset.cat = cat;\n    btn.textContent = cat.charAt(0).toUpperCase() + cat.slice(1);\n    container.appendChild(btn);\n  });\n}\ninitFilters();\n\nlet activeCat = 'all';\ndocument.getElementById('filters').addEventListener('click', (e) => {\n  if (!e.target.classList.contains('filter-chip')) return;\n  document.querySelectorAll('.filter-chip').forEach(b => b.classList.remove('active'));\n  e.target.classList.add('active');\n  activeCat = e.target.dataset.cat;\n  filterCatalog();\n});\n\nfunction filterCatalog() {\n  const q = document.getElementById('searchCatalog').value.toLowerCase();\n  let visible = 0;\n  document.querySelectorAll('.cake-card').forEach(card => {\n    const catMatch = activeCat === 'all' || card.dataset.cat === activeCat;\n    const txtMatch = !q || card.innerText.toLowerCase().includes(q);\n    const show = catMatch && txtMatch;\n    card.style.display = show ? '' : 'none';\n    if (show) visible++;\n  });\n  document.getElementById('emptyCatalog').style.display = visible ? 'none' : '';\n}\ndocument.getElementById('searchCatalog').addEventListener('input', filterCatalog);\n\ndocument.getElementById('searchProjects').addEventListener('input', (e) => {\n  const q = e.target.value.toLowerCase();\n  let visible = 0;\n  document.querySelectorAll('.project-card').forEach(card => {\n    const show = !q || card.innerText.toLowerCase().includes(q);\n    card.style.display = show ? '' : 'none';\n    if (show) visible++;\n  });\n  document.getElementById('emptyProjects').style.display = visible ? 'none' : '';\n});\n\nfunction showProjImg(projId, idx) {\n  const gallery = document.getElementById('proj-gallery-' + projId);\n  if (!gallery) return;\n  gallery.querySelectorAll('.proj-img').forEach((img, i) => img.classList.toggle('active', i === idx));\n  gallery.querySelectorAll('.proj-thumb').forEach((t, i) => t.classList.toggle('active', i === idx));\n  gallery.querySelectorAll('.proj-dot').forEach((d, i) => d.classList.toggle('active', i === idx));\n}\n\nfunction recalc(id) {\n  const weight = parseFloat(document.getElementById('calc-weight-' + id)?.value) || 0;\n  let total = weight * 2000;\n  const pryanik = (parseInt(document.getElementById('calc-pryanik-' + id)?.value) || 0) * 400;\n  const ledenec = (parseInt(document.getElementById('calc-ledenec-' + id)?.value) || 0) * 350;\n  const shar = (parseInt(document.getElementById('calc-shar-' + id)?.value) || 0) * 450;\n  const topper = (parseInt(document.getElementById('calc-topper-' + id)?.value) || 0) * 250;\n  const figura = (parseInt(document.getElementById('calc-figura-' + id)?.value) || 0) * 450;\n  const bezhe = (parseInt(document.getElementById('calc-bezhe-' + id)?.value) || 0) * 120;\n  const yagodyWeight = parseFloat(document.getElementById('calc-yagody-' + id)?.value) || 0;\n  const yagodyPrice = parseFloat(document.getElementById('calc-yagody-price-' + id)?.value) || 0;\n  const yagody = (yagodyWeight / 100) * yagodyPrice;\n  total += pryanik + ledenec + shar + topper + figura + bezhe + yagody;\n  document.getElementById('calc-total-' + id).textContent = total.toLocaleString('ru-RU') + ' ₽';\n}\n\nfunction getCart() {\n  try { const c = localStorage.getItem('cake_cart'); return c ? JSON.parse(c) : []; }\n  catch(e) { return []; }\n}\nfunction saveCart(list) { localStorage.setItem('cake_cart', JSON.stringify(list)); updateCartUI(); }\n\nfunction addToCart(id) {\n  const weight = parseFloat(document.getElementById('calc-weight-' + id)?.value) || 1;\n  const pryanik = parseInt(document.getElementById('calc-pryanik-' + id)?.value) || 0;\n  const ledenec = parseInt(document.getElementById('calc-ledenec-' + id)?.value) || 0;\n  const shar = parseInt(document.getElementById('calc-shar-' + id)?.value) || 0;\n  const topper = parseInt(document.getElementById('calc-topper-' + id)?.value) || 0;\n  const figura = parseInt(document.getElementById('calc-figura-' + id)?.value) || 0;\n  const bezhe = parseInt(document.getElementById('calc-bezhe-' + id)?.value) || 0;\n  const yagodyWeight = parseFloat(document.getElementById('calc-yagody-' + id)?.value) || 0;\n  const yagodyPrice = parseFloat(document.getElementById('calc-yagody-price-' + id)?.value) || 0;\n  let total = weight * 2000;\n  total += pryanik*400 + ledenec*350 + shar*450 + topper*250 + figura*450 + bezhe*120 + (yagodyWeight/100)*yagodyPrice;\n  const item = { id: id, name: CAKE_NAMES[id] || id, weight: weight, pryanik, ledenec, shar, topper, figura, bezhe, yagodyWeight, yagodyPrice, total, time: Date.now() };\n  const cart = getCart();\n  cart.push(item);\n  saveCart(cart);\n  const btn = document.querySelector('#modal-' + id + ' .btn-cart');\n  if (btn) { btn.textContent = '✅ Добавлено!'; setTimeout(() => btn.textContent = '🛒 Добавить в корзину', 1200); }\n}\n\nfunction removeFromCart(idx) {\n  const cart = getCart();\n  cart.splice(idx, 1);\n  saveCart(cart);\n}\nfunction clearCart() { saveCart([]); }\n\nfunction updateCartUI() {\n  const cart = getCart();\n  const countEl = document.getElementById('cartCount');\n  countEl.textContent = cart.length;\n  countEl.style.display = cart.length ? 'flex' : 'none';\n  const listEl = document.getElementById('cartList');\n  const emptyEl = document.getElementById('cartEmpty');\n  const footerEl = document.getElementById('cartFooter');\n  if (!cart.length) {\n    listEl.innerHTML = '';\n    emptyEl.style.display = '';\n    footerEl.style.display = 'none';\n    return;\n  }\n  emptyEl.style.display = 'none';\n  footerEl.style.display = 'flex';\n  let totalAll = 0;\n  listEl.innerHTML = cart.map((item, idx) => {\n    totalAll += item.total;\n    let meta = [];\n    if (item.weight !== 1) meta.push(item.weight + ' кг');\n    if (item.pryanik) meta.push('Пряники: ' + item.pryanik);\n    if (item.ledenec) meta.push('Леденцы: ' + item.ledenec);\n    if (item.shar) meta.push('Шары: ' + item.shar);\n    if (item.topper) meta.push('Топперы: ' + item.topper);\n    if (item.figura) meta.push('Фигуры: ' + item.figura);\n    if (item.bezhe) meta.push('Безе: ' + item.bezhe);\n    if (item.yagodyWeight) meta.push('Ягоды: ' + item.yagodyWeight + ' г');\n    if (!meta.length) meta.push('Без украшений');\n    return '<div class=\"cart-item\">' +\n      '<div class=\"cart-item-info\">' +\n        '<div class=\"cart-item-title\">' + item.name + '</div>' +\n        '<div class=\"cart-item-meta\">' + meta.join(' • ') + '</div>' +\n      '</div>' +\n      '<div class=\"cart-item-price\">' + item.total.toLocaleString('ru-RU') + ' ₽</div>' +\n      '<button class=\"cart-item-remove\" onclick=\"removeFromCart(' + idx + ')\">🗑</button>' +\n    '</div>';\n  }).join('');\n  document.getElementById('cartTotal').textContent = totalAll.toLocaleString('ru-RU') + ' ₽';\n}\n\nfunction openCart() {\n  updateCartUI();\n  document.getElementById('cartOverlay').classList.add('open');\n  document.getElementById('cartModal').classList.add('open');\n}\nfunction closeCart() {\n  document.getElementById('cartOverlay').classList.remove('open');\n  document.getElementById('cartModal').classList.remove('open');\n}\n\nfunction getReviews(id) {\n  try { const r = localStorage.getItem('cake_reviews_' + id); return r ? JSON.parse(r) : []; }\n  catch(e) { return []; }\n}\nfunction saveReviews(id, list) { localStorage.setItem('cake_reviews_' + id, JSON.stringify(list)); }\nfunction fmtDate(d) { return new Date(d).toLocaleDateString('ru-RU'); }\n\nfunction renderReviews(id) {\n  const list = getReviews(id);\n  const el = document.getElementById('reviews-' + id);\n  if (!list.length) { el.innerHTML = '<div style=\"font-size:14px;color:var(--muted);padding:8px 0;\">Пока нет отзывов. Будьте первым!</div>'; return; }\n  el.innerHTML = list.map(r => '<div class=\"review-item\"><div class=\"review-header\"><span class=\"review-author\">' + r.name + '</span><span class=\"review-date\">' + fmtDate(r.date) + '</span></div><div class=\"review-text\">' + r.text + '</div></div>').join('');\n}\n\nfunction openModal(id) {\n  document.querySelectorAll('.modal').forEach(m => m.classList.remove('open'));\n  document.getElementById('modal-' + id).classList.add('open');\n  document.getElementById('modalOverlay').classList.add('open');\n  renderReviews(id);\n  recalc(id);\n}\nfunction closeModal(id) {\n  document.getElementById('modal-' + id).classList.remove('open');\n  document.getElementById('modalOverlay').classList.remove('open');\n}\nfunction closeAllModals() {\n  document.querySelectorAll('.modal').forEach(m => m.classList.remove('open'));\n  document.getElementById('modalOverlay').classList.remove('open');\n  document.getElementById('cartOverlay').classList.remove('open');\n}\n\nfunction submitReview(id) {\n  const name = (document.getElementById('name-' + id).value || 'Гость').trim();\n  const text = document.getElementById('text-' + id).value.trim();\n  if (!text) return;\n  const list = getReviews(id);\n  list.unshift({name: name, text: text, date: Date.now()});\n  saveReviews(id, list);\n  renderReviews(id);\n  document.getElementById('text-' + id).value = '';\n}\n\nupdateCartUI();\n</script>\n\n</body>\n</html>"""
    
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html_template)
    
    print("\n" + "=" * 60)
    print("ГОТОВО!")
    print("Каталог: %d тортов, Проекты: %d" % (len(cakes), len(projects)))
    print("Категории: " + ", ".join(sorted(all_categories)))
    print("Файл: %s (%d байт)" % (os.path.abspath(OUTPUT), os.path.getsize(OUTPUT)))
    print("=" * 60)

def main():
    try:
        build()
        print("\n✅ Генерация завершена успешно!")
        print("Откройте файл index.html в браузере.")
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ ПРОИЗОШЛА ОШИБКА:")
        print("=" * 60)
        print(traceback.format_exc())
        print("=" * 60)

if __name__ == "__main__":
    main()
    print("\n" + "-" * 60)
    input("Нажмите Enter для выхода...")