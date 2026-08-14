#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор сайта для кондитера — ULTRA PREMIUM версия
С эффектами, анимациями и премиальным дизайном
"""

import os
import re
import html as html_mod
import traceback
import base64
from datetime import datetime

# Переход в папку со скриптом
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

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
    
    filters_html = '<button class="filter-chip active" data-cat="all">Все торты</button>'
    cards_html = []
    modals_html = []
    cake_names_js = []
    
    if not cakes:
        cards_html.append('    <div class="empty-state"><div class="empty-icon">🍰</div><div style="font-size:20px;font-weight:700;margin-top:12px;">Нет тортов в каталоге</div><div style="font-size:14px;margin-top:4px;color:var(--muted);">Добавьте файлы в папки images/, recipes/, prices/</div></div>')
    
    for c in cakes:
        safe_title = html_mod.escape(c["title"])
        safe_id = html_mod.escape(c["id"])
        safe_cat = html_mod.escape(slugify(c["category"]))
        cake_names_js.append("'%s':'%s'" % (safe_id, safe_title))
        if c["img"]:
            img_block = '<img src="%s/%s" alt="%s" loading="lazy">' % (IMAGES_DIR, html_mod.escape(c["img"]), safe_title)
        else:
            img_block = '<div style="background:%s;height:100%%;display:flex;align-items:center;justify-content:center;color:white;font-weight:700;text-align:center;padding:20px;">%s</div>' % (c["color"], safe_title)
        price_badge = '<div class="price-badge"><span class="price-badge-icon">⭐</span>%s</div>' % html_mod.escape(c["price_kg"] if c["price_kg"] else '2000 ₽/кг')
        cards_html.append('''
    <div class="card cake-card" data-cat="%s" onclick="openModal('%s')">
      <div class="card-img">%s%s
        <div class="card-overlay">
          <span class="card-overlay-text">Подробнее</span>
        </div>
      </div>
      <div class="card-body">
        <div class="card-title">%s</div>
        <div class="card-desc">%s</div>
        <div class="card-footer">
          <span class="card-price">%s</span>
          <span class="card-arrow">→</span>
        </div>
      </div>
    </div>''' % (safe_cat, safe_id, price_badge, img_block, safe_title, html_mod.escape(c["short"] or "Нет описания"), html_mod.escape(c["price_kg"] if c["price_kg"] else '2000 ₽/кг')))
        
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
        <div class="calc-row"><label>Топперы <span class="calc-hint">от 250 руб.</span></label><input type="number" id="calc-topper-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-row"><label>Шоколадные фигуры <span class="calc-hint">от 450 руб.</span></label><input type="number" id="calc-figura-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-row"><label>Безе <span class="calc-hint">от 120 руб.</span></label><input type="number" id="calc-bezhe-{id}" value="0" min="0" oninput="recalc('{id}')"></div>
        <div class="calc-total-line"><span class="calc-total-label">Итого:</span><span class="calc-total-val" id="calc-total-{id}">2000 ₽</span></div>
      </div>
      <button class="btn-cart" onclick="addToCart('{id}')">
        <span class="btn-cart-icon">🛒</span>
        <span>Добавить в корзину</span>
      </button>'''.format(id=safe_id)
        modals_html.append('''
  <div class="modal cake-modal" id="modal-%s">
    <div class="modal-header">
      <h2>%s</h2>
      <button class="modal-close" onclick="closeModal('%s')">✕</button>
    </div>
    <div class="modal-img">%s%s</div>
    <div class="modal-body">
      %s
      <div class="description">%s</div>
      %s
      <div class="section-title">💬 Отзывы</div>
      <div class="reviews" id="reviews-%s"><div class="empty-reviews">Пока нет отзывов. Будьте первым!</div></div>
      <div class="review-form">
        <input type="text" id="name-%s" placeholder="Ваше имя">
        <textarea id="text-%s" placeholder="Поделитесь впечатлениями..."></textarea>
        <button class="btn-primary" onclick="submitReview('%s')">✍️ Оставить отзыв</button>
      </div>
    </div>
  </div>''' % (safe_id, safe_title, safe_id, price_badge, img_block, price_block, formatted_text or '<p style="color:var(--muted)">Нет описания</p>', calc_block, safe_id, safe_id, safe_id, safe_id))
    
    projects_html = []
    for p in projects:
        safe_id = html_mod.escape(p["id"])
        safe_title = html_mod.escape(p["title"])
        gallery = []
        thumbs = []
        dots = []
        
        for i, img_path in enumerate(p["imgs"]):
            active = " active" if i == 0 else ""
            gallery.append('<img src="%s" class="proj-img%s" data-idx="%d" onclick="openPhotoModal(\'%s\', \'%s\', %d)" loading="lazy">' % (html_mod.escape(img_path), active, i, safe_id, html_mod.escape(img_path), i))
            thumbs.append('<img src="%s" class="proj-thumb%s" onclick="showProjImg(\'%s\', %d)" loading="lazy">' % (html_mod.escape(img_path), active, safe_id, i))
            dots.append('<span class="proj-dot%s" onclick="showProjImg(\'%s\', %d)"></span>' % (active, safe_id, i))
        
        projects_html.append('''
    <div class="project-card" data-aos="fade-up">
      <div class="proj-gallery" id="proj-gallery-%s">
        <div class="proj-main">%s</div>
        <div class="proj-thumbs">%s</div>
        <div class="proj-dots">%s</div>
      </div>
      <div class="proj-body">
        <h3>%s</h3>
        <p>%s</p>
        <div class="proj-hint">👆 Нажмите на фото для увеличения</div>
      </div>
    </div>''' % (safe_id, "\n      ".join(gallery), "\n      ".join(thumbs), "\n      ".join(dots), safe_title, html_mod.escape(p["desc"]).replace("\n", "<br>") or '<span style="color:var(--muted)">Нет описания</span>'))
    
    if not projects_html:
        projects_html.append('    <div class="empty-state"><div class="empty-icon">📷</div><div style="font-size:20px;font-weight:700;margin-top:12px;">Пока нет проектов</div><div style="font-size:14px;margin-top:4px;color:var(--muted);">Добавьте папку в projects/ с фото и desc.txt</div></div>')
    
    cards_js = ",".join("'%s'" % html_mod.escape(c["id"]) for c in cakes)
    names_js = ",".join(cake_names_js)

    html_template = '''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Кусочек счастья — авторские торты на заказ</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
  
  :root { 
    --bg: #faf6f2; 
    --fg: #2d1b14; 
    --card: #ffffff; 
    --border: #f0e6e0; 
    --muted: #7a5f54; 
    --primary: #8b5e3c; 
    --primary-light: #c4957a;
    --primary-dark: #6a4528;
    --gold: #d4a373;
    --shadow: 0 8px 40px rgba(139, 94, 60, 0.12);
    --shadow-hover: 0 20px 60px rgba(139, 94, 60, 0.20);
    --radius: 16px;
    --transition: 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    --font-serif: 'Playfair Display', serif;
    --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  }
  
  @media (prefers-color-scheme: dark) { 
    :root { 
      --bg: #1a1410; 
      --fg: #f0e6e0; 
      --card: #2d1f18; 
      --border: #3d2a20; 
      --muted: #c4957a; 
      --primary: #d4a88a; 
      --primary-light: #8b5e3c;
      --primary-dark: #c4957a;
      --gold: #d4a373;
      --shadow: 0 8px 40px rgba(0,0,0,0.4);
      --shadow-hover: 0 20px 60px rgba(0,0,0,0.6);
    } 
  }
  
  html { scroll-behavior: smooth; }
  
  body { 
    font-family: var(--font-sans); 
    background: var(--bg); 
    color: var(--fg); 
    padding: 0; 
    max-width: 1200px; 
    margin: 0 auto; 
    line-height: 1.6; 
    font-size: 16px;
    min-height: 100vh;
    overflow-x: hidden;
  }
  
  /* ===== PRELOADER ===== */
  #preloader {
    position: fixed;
    inset: 0;
    background: var(--bg);
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    gap: 24px;
    transition: opacity 0.8s ease, visibility 0.8s ease;
  }
  #preloader.hidden {
    opacity: 0;
    visibility: hidden;
  }
  .preloader-spinner {
    width: 60px;
    height: 60px;
    border: 3px solid var(--border);
    border-top-color: var(--primary);
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
  .preloader-text {
    font-family: var(--font-serif);
    font-size: 18px;
    color: var(--primary);
    letter-spacing: 4px;
  }
  
  /* ===== HERO ===== */
  .hero {
    background: linear-gradient(160deg, #2d1b14 0%, #4a2f24 40%, #2d1b14 100%);
    color: #fdf8f5;
    padding: 80px 20px 60px;
    text-align: center;
    border-radius: 0 0 60px 60px;
    position: relative;
    overflow: hidden;
    margin-bottom: 32px;
  }
  
  .hero::before {
    content: '';
    position: absolute;
    inset: 0;
    background: 
      radial-gradient(ellipse at 20% 50%, rgba(196, 149, 122, 0.15) 0%, transparent 60%),
      radial-gradient(ellipse at 80% 50%, rgba(196, 149, 122, 0.08) 0%, transparent 50%);
    pointer-events: none;
  }
  
  .hero::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, transparent, var(--gold), var(--primary-light), var(--gold), transparent);
    opacity: 0.5;
  }
  
  .hero-content {
    position: relative;
    z-index: 1;
    animation: heroFadeIn 1s ease;
  }
  
  @keyframes heroFadeIn {
    from { opacity: 0; transform: translateY(30px); }
    to { opacity: 1; transform: translateY(0); }
  }
  
  .hero-icon {
    font-size: 56px;
    margin-bottom: 12px;
    display: block;
    animation: float 3s ease-in-out infinite;
  }
  
  @keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
  }
  
  .hero h1 {
    font-family: var(--font-serif);
    font-size: clamp(40px, 8vw, 68px);
    font-weight: 800;
    letter-spacing: -1px;
    background: linear-gradient(135deg, #fdf8f5 0%, #d4a88a 50%, #fdf8f5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 8px;
  }
  
  .hero p {
    font-size: clamp(18px, 2.5vw, 24px);
    color: rgba(253, 248, 245, 0.8);
    font-weight: 300;
    letter-spacing: 1px;
    font-family: var(--font-serif);
  }
  
  .hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(253, 248, 245, 0.08);
    backdrop-filter: blur(16px);
    padding: 10px 24px;
    border-radius: 100px;
    font-size: 14px;
    color: rgba(253, 248, 245, 0.9);
    margin-top: 20px;
    border: 1px solid rgba(253, 248, 245, 0.08);
    letter-spacing: 0.5px;
  }
  
  .hero-badge-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--gold);
    display: inline-block;
    animation: pulse 2s ease-in-out infinite;
  }
  
  @keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(0.8); }
  }
  
  /* ===== CART BUTTON ===== */
  .cart-btn { 
    position: fixed; 
    top: 20px; 
    right: 20px; 
    z-index: 200; 
    width: 56px; 
    height: 56px; 
    border-radius: 50%; 
    background: var(--primary); 
    color: #fff; 
    border: none; 
    display: flex; 
    align-items: center; 
    justify-content: center; 
    font-size: 24px; 
    cursor: pointer; 
    box-shadow: var(--shadow); 
    transition: all var(--transition);
  }
  .cart-btn:hover { 
    transform: scale(1.08) translateY(-2px); 
    box-shadow: var(--shadow-hover); 
  }
  .cart-btn:active { transform: scale(0.92); }
  
  .cart-btn::before {
    content: '';
    position: absolute;
    inset: -4px;
    border-radius: 50%;
    border: 2px solid var(--primary-light);
    opacity: 0;
    transition: opacity var(--transition);
  }
  .cart-btn:hover::before { opacity: 0.3; }
  
  .cart-count { 
    position: absolute; 
    top: -4px; 
    right: -4px; 
    background: #e74c3c; 
    color: #fff; 
    font-size: 11px; 
    font-weight: 700; 
    min-width: 22px; 
    height: 22px; 
    border-radius: 11px; 
    display: flex; 
    align-items: center; 
    justify-content: center; 
    padding: 0 6px; 
    border: 2px solid var(--card);
  }
  
  /* ===== TABS ===== */
  .tabs { 
    display: flex; 
    gap: 12px; 
    margin: 0 16px 28px; 
    justify-content: center; 
    flex-wrap: wrap; 
  }
  
  .tab { 
    padding: 14px 32px; 
    border-radius: 100px; 
    border: 2px solid var(--border); 
    background: var(--card); 
    font-size: 15px; 
    cursor: pointer; 
    font-family: var(--font-sans); 
    color: var(--muted); 
    transition: all var(--transition); 
    font-weight: 600; 
    min-height: 50px; 
    box-shadow: 0 2px 12px rgba(0,0,0,0.04);
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .tab:hover { 
    border-color: var(--primary-light); 
    transform: translateY(-2px); 
    box-shadow: 0 8px 24px rgba(139, 94, 60, 0.08);
  }
  .tab.active { 
    background: var(--primary); 
    color: #fff; 
    border-color: var(--primary); 
    box-shadow: 0 6px 24px rgba(139, 94, 60, 0.3);
  }
  
  .section { display: none; } 
  .section.active { display: block; animation: sectionFade 0.5s ease; }
  
  @keyframes sectionFade { 
    from { opacity: 0; transform: translateY(16px); } 
    to { opacity: 1; transform: translateY(0); } 
  }
  
  /* ===== TOOLBAR ===== */
  .toolbar { 
    display: flex; 
    gap: 12px; 
    margin: 0 16px 20px; 
    flex-wrap: wrap; 
    align-items: center; 
  }
  
  .search-box { 
    flex: 1; 
    min-width: 200px; 
    position: relative; 
  }
  .search-box input { 
    width: 100%; 
    padding: 16px 20px 16px 52px; 
    border: 2px solid var(--border); 
    border-radius: var(--radius); 
    font-size: 16px; 
    background: var(--card); 
    color: var(--fg); 
    outline: none; 
    min-height: 52px; 
    transition: all var(--transition);
    font-family: var(--font-sans);
    box-shadow: 0 2px 12px rgba(0,0,0,0.04);
  }
  .search-box input:focus { 
    border-color: var(--primary); 
    box-shadow: 0 0 0 6px rgba(139, 94, 60, 0.08);
    transform: translateY(-1px);
  }
  .search-box svg { 
    position: absolute; 
    left: 18px; 
    top: 50%; 
    transform: translateY(-50%); 
    width: 20px; 
    height: 20px; 
    color: var(--muted); 
    pointer-events: none; 
    opacity: 0.6;
  }
  
  /* ===== FILTERS ===== */
  .filters { 
    display: flex; 
    gap: 10px; 
    margin: 0 16px 24px; 
    flex-wrap: nowrap; 
    overflow-x: auto; 
    padding-bottom: 8px; 
    -webkit-overflow-scrolling: touch; 
  }
  .filters::-webkit-scrollbar { height: 4px; }
  .filters::-webkit-scrollbar-track { background: var(--border); border-radius: 4px; }
  .filters::-webkit-scrollbar-thumb { background: var(--primary-light); border-radius: 4px; }
  
  .filter-chip { 
    padding: 12px 24px; 
    border-radius: 100px; 
    border: 2px solid var(--border); 
    background: var(--card); 
    font-size: 14px; 
    cursor: pointer; 
    font-family: var(--font-sans); 
    color: var(--muted); 
    transition: all var(--transition); 
    white-space: nowrap; 
    flex-shrink: 0; 
    min-height: 44px; 
    font-weight: 500;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
  }
  .filter-chip:hover { 
    border-color: var(--primary-light); 
    transform: translateY(-2px); 
    box-shadow: 0 8px 24px rgba(139, 94, 60, 0.08);
  }
  .filter-chip.active { 
    background: var(--primary); 
    color: #fff; 
    border-color: var(--primary); 
    box-shadow: 0 6px 20px rgba(139, 94, 60, 0.25);
  }
  
  /* ===== GRID ===== */
  .grid { 
    display: grid; 
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); 
    gap: 24px; 
    padding: 0 16px 40px;
  }
  
  /* ===== CARDS ===== */
  .card { 
    border: 1px solid var(--border); 
    border-radius: var(--radius); 
    overflow: hidden; 
    cursor: pointer; 
    background: var(--card); 
    transition: all var(--transition); 
    box-shadow: 0 4px 20px rgba(0,0,0,0.04);
    position: relative;
  }
  .card:hover { 
    transform: translateY(-8px) scale(1.01); 
    box-shadow: var(--shadow-hover); 
    border-color: var(--primary-light);
  }
  
  .card-img { 
    height: 240px; 
    overflow: hidden; 
    position: relative; 
    background: var(--bg);
  }
  .card-img img { 
    width: 100%; 
    height: 100%; 
    object-fit: cover; 
    display: block; 
    transition: transform 0.6s cubic-bezier(0.4, 0, 0.2, 1);
  }
  .card:hover .card-img img { transform: scale(1.06); }
  
  .card-overlay {
    position: absolute;
    inset: 0;
    background: rgba(45, 27, 20, 0.3);
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: all var(--transition);
    backdrop-filter: blur(2px);
  }
  .card:hover .card-overlay { opacity: 1; }
  
  .card-overlay-text {
    color: #fff;
    font-weight: 600;
    font-size: 16px;
    padding: 12px 28px;
    border: 2px solid rgba(255,255,255,0.4);
    border-radius: 100px;
    transform: scale(0.9);
    transition: all var(--transition);
    letter-spacing: 0.5px;
  }
  .card:hover .card-overlay-text { transform: scale(1); }
  
  .price-badge { 
    position: absolute; 
    top: 16px; 
    right: 16px; 
    background: rgba(45, 27, 20, 0.92);
    backdrop-filter: blur(12px);
    color: #fdf8f5; 
    padding: 8px 18px; 
    border-radius: 100px; 
    font-size: 14px; 
    font-weight: 700; 
    z-index: 2; 
    border: 1px solid rgba(255,255,255,0.08);
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .price-badge-icon {
    font-size: 12px;
  }
  
  .card-body { 
    padding: 20px 24px 18px; 
  }
  .card-title { 
    font-size: 20px; 
    font-weight: 700; 
    margin-bottom: 6px; 
    letter-spacing: -0.3px;
    font-family: var(--font-serif);
  }
  .card-desc { 
    font-size: 14px; 
    color: var(--muted); 
    line-height: 1.6; 
    display: -webkit-box; 
    -webkit-line-clamp: 2; 
    -webkit-box-orient: vertical; 
    overflow: hidden; 
  }
  
  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 14px;
    padding-top: 14px;
    border-top: 1px solid var(--border);
  }
  
  .card-price {
    font-weight: 700;
    color: var(--primary);
    font-size: 17px;
    font-family: var(--font-serif);
  }
  
  .card-arrow {
    color: var(--primary-light);
    font-size: 22px;
    transition: transform var(--transition);
    display: inline-block;
  }
  .card:hover .card-arrow { transform: translateX(6px); }
  
  /* ===== PROJECTS ===== */
  .projects-grid { 
    display: grid; 
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); 
    gap: 28px; 
    padding: 0 16px 40px;
  }
  
  .project-card { 
    border: 1px solid var(--border); 
    border-radius: var(--radius); 
    overflow: hidden; 
    background: var(--card); 
    transition: all var(--transition); 
    box-shadow: 0 4px 20px rgba(0,0,0,0.04);
  }
  .project-card:hover { 
    transform: translateY(-6px); 
    box-shadow: var(--shadow-hover); 
  }
  
  .proj-gallery { padding: 20px; }
  .proj-main { 
    height: 240px; 
    border-radius: 12px; 
    overflow: hidden; 
    margin-bottom: 12px; 
    position: relative; 
    background: var(--bg);
    cursor: pointer;
  }
  .proj-main img { 
    width: 100%; 
    height: 100%; 
    object-fit: cover; 
    display: none; 
    cursor: pointer;
    transition: transform 0.5s ease;
  }
  .proj-main img.active { display: block; animation: fadeIn 0.4s ease; }
  .proj-main:hover img.active { transform: scale(1.03); }
  
  .proj-thumbs { 
    display: flex; 
    gap: 10px; 
    margin-bottom: 10px; 
    overflow-x: auto; 
    padding-bottom: 4px;
  }
  .proj-thumbs::-webkit-scrollbar { height: 3px; }
  .proj-thumbs::-webkit-scrollbar-thumb { background: var(--primary-light); border-radius: 4px; }
  
  .proj-thumb { 
    width: 64px; 
    height: 64px; 
    border-radius: 10px; 
    object-fit: cover; 
    cursor: pointer; 
    border: 3px solid transparent; 
    opacity: 0.4; 
    transition: all var(--transition); 
    flex-shrink: 0;
  }
  .proj-thumb.active, .proj-thumb:hover { 
    opacity: 1; 
    border-color: var(--primary); 
    transform: scale(1.05);
  }
  
  .proj-dots { 
    display: flex; 
    gap: 8px; 
    justify-content: center; 
  }
  .proj-dot { 
    width: 8px; 
    height: 8px; 
    border-radius: 50%; 
    background: var(--border); 
    cursor: pointer; 
    transition: all var(--transition); 
  }
  .proj-dot.active { 
    background: var(--primary); 
    transform: scale(1.4);
  }
  
  .proj-body { 
    padding: 0 20px 20px; 
  }
  .proj-body h3 { 
    font-size: 20px; 
    font-weight: 700; 
    margin-bottom: 6px; 
    font-family: var(--font-serif);
  }
  .proj-body p { 
    font-size: 15px; 
    color: var(--muted); 
    line-height: 1.7; 
  }
  .proj-hint {
    margin-top: 10px;
    font-size: 13px;
    color: var(--muted);
    opacity: 0.6;
    letter-spacing: 0.3px;
  }
  
  /* ===== MODAL ===== */
  .modal-overlay { 
    position: fixed; 
    inset: 0; 
    background: rgba(0,0,0,0.6); 
    display: none; 
    align-items: flex-end; 
    justify-content: center; 
    padding: 0; 
    z-index: 100; 
    backdrop-filter: blur(12px);
  }
  .modal-overlay.open { display: flex; }
  
  .modal { 
    background: var(--card); 
    border-radius: 28px 28px 0 0; 
    max-width: 680px; 
    width: 100%; 
    max-height: 92vh; 
    overflow-y: auto; 
    display: none; 
    border: 1px solid var(--border); 
    animation: modalSlideUp 0.4s cubic-bezier(0.4, 0, 0.2, 1); 
  }
  
  @keyframes modalSlideUp { 
    from { transform: translateY(60px); opacity: 0; } 
    to { transform: translateY(0); opacity: 1; } 
  }
  
  .modal.open { display: block; }
  
  .modal-header { 
    padding: 24px 28px 0; 
    display: flex; 
    justify-content: space-between; 
    align-items: flex-start; 
    position: sticky; 
    top: 0; 
    background: var(--card); 
    z-index: 5; 
    border-radius: 28px 28px 0 0;
  }
  .modal-header h2 { 
    font-size: 24px; 
    font-weight: 800; 
    margin-right: 12px; 
    letter-spacing: -0.5px;
    font-family: var(--font-serif);
  }
  .modal-close { 
    background: none; 
    border: none; 
    cursor: pointer; 
    color: var(--muted); 
    font-size: 26px; 
    padding: 4px; 
    border-radius: 10px; 
    line-height: 1; 
    min-width: 44px; 
    min-height: 44px; 
    transition: all var(--transition);
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .modal-close:hover { 
    background: rgba(128,128,128,0.08); 
    transform: rotate(90deg);
  }
  
  .modal-img { 
    height: 280px; 
    margin: 20px 28px; 
    border-radius: 16px; 
    overflow: hidden; 
    position: relative; 
    background: var(--bg);
  }
  .modal-img img { 
    width: 100%; 
    height: 100%; 
    object-fit: cover; 
    display: block; 
  }
  
  .modal-body { 
    padding: 0 28px 28px; 
  }
  
  .section-title { 
    font-size: 18px; 
    font-weight: 700; 
    margin: 28px 0 14px; 
    font-family: var(--font-serif);
  }
  
  .description { 
    font-size: 15px; 
    line-height: 1.9; 
    color: var(--muted); 
    margin-bottom: 16px; 
  }
  
  .price-block { 
    background: rgba(139, 94, 60, 0.06); 
    border-radius: 12px; 
    padding: 18px 22px; 
    margin: 18px 0; 
    font-size: 15px; 
    border: 1px solid rgba(139, 94, 60, 0.08);
  }
  .price-row { 
    display: flex; 
    justify-content: space-between; 
    margin-bottom: 6px; 
  }
  .price-row:last-child { margin-bottom: 0; }
  .price-val { font-weight: 700; color: var(--primary); }
  
  /* ===== CALC ===== */
  .calc-wrap { 
    background: rgba(139, 94, 60, 0.04); 
    border-radius: 16px; 
    padding: 22px; 
    margin: 18px 0; 
    border: 1px solid var(--border);
  }
  .calc-title { 
    font-size: 18px; 
    font-weight: 700; 
    margin-bottom: 18px; 
    display: flex; 
    align-items: center; 
    gap: 10px; 
    font-family: var(--font-serif);
  }
  .calc-row { 
    display: flex; 
    justify-content: space-between; 
    align-items: center; 
    margin-bottom: 12px; 
    font-size: 15px; 
    min-height: 44px; 
  }
  .calc-row label { 
    display: flex; 
    align-items: center; 
    gap: 8px; 
    flex: 1; 
    font-weight: 500;
  }
  .calc-row .calc-hint { 
    color: var(--muted); 
    font-size: 12px; 
    font-weight: 400;
  }
  .calc-row input[type="number"] { 
    width: 68px; 
    padding: 10px 12px; 
    border: 2px solid var(--border); 
    border-radius: 10px; 
    font-size: 15px; 
    text-align: center; 
    background: var(--card); 
    color: var(--fg); 
    min-height: 44px; 
    transition: all var(--transition);
    font-family: var(--font-sans);
    font-weight: 600;
  }
  .calc-row input[type="number"]:focus { 
    outline: none; 
    border-color: var(--primary); 
    box-shadow: 0 0 0 4px rgba(139, 94, 60, 0.08);
  }
  .calc-row input[type="number"]::-webkit-inner-spin-button { opacity: 0.5; }
  .calc-berries { display: flex; gap: 8px; }
  .calc-berries input { width: 64px !important; }
  
  .calc-total-line { 
    margin-top: 18px; 
    padding-top: 18px; 
    border-top: 2px solid var(--border); 
    display: flex; 
    justify-content: space-between; 
    align-items: center; 
  }
  .calc-total-label { 
    font-weight: 700; 
    font-size: 18px; 
    font-family: var(--font-serif);
  }
  .calc-total-val { 
    font-weight: 800; 
    font-size: 32px; 
    color: var(--primary); 
    font-family: var(--font-serif);
  }
  
  .btn-cart { 
    width: 100%; 
    padding: 18px; 
    background: var(--primary); 
    color: #fff; 
    border: none; 
    border-radius: var(--radius); 
    font-size: 17px; 
    font-weight: 700; 
    cursor: pointer; 
    font-family: var(--font-sans); 
    margin: 14px 0; 
    min-height: 58px; 
    transition: all var(--transition); 
    box-shadow: 0 6px 24px rgba(139, 94, 60, 0.3);
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
  }
  .btn-cart:hover { 
    transform: translateY(-3px); 
    box-shadow: 0 12px 36px rgba(139, 94, 60, 0.4);
  }
  .btn-cart:active { transform: scale(0.98); }
  .btn-cart-icon { font-size: 20px; }
  
  /* ===== REVIEWS ===== */
  .review-item { 
    padding: 16px 0; 
    border-bottom: 1px solid var(--border); 
  }
  .review-item:last-child { border-bottom: none; }
  .review-header { 
    display: flex; 
    justify-content: space-between; 
    align-items: center;
    margin-bottom: 4px; 
  }
  .review-author { 
    font-size: 15px; 
    font-weight: 700; 
    font-family: var(--font-serif);
  }
  .review-date { 
    font-size: 12px; 
    color: var(--muted); 
  }
  .review-text { 
    font-size: 15px; 
    color: var(--muted); 
    line-height: 1.6; 
  }
  .empty-reviews {
    font-size: 14px;
    color: var(--muted);
    padding: 10px 0;
  }
  
  .review-form { 
    margin-top: 18px; 
    padding-top: 18px; 
    border-top: 1px solid var(--border); 
  }
  .review-form input, 
  .review-form textarea { 
    width: 100%; 
    padding: 16px 20px; 
    border: 2px solid var(--border); 
    border-radius: var(--radius); 
    font-size: 15px; 
    margin-bottom: 12px; 
    background: var(--card); 
    color: var(--fg); 
    font-family: var(--font-sans); 
    outline: none; 
    min-height: 48px; 
    transition: all var(--transition);
  }
  .review-form input:focus,
  .review-form textarea:focus {
    border-color: var(--primary);
    box-shadow: 0 0 0 4px rgba(139, 94, 60, 0.08);
  }
  .review-form textarea { min-height: 100px; resize: vertical; }
  
  .btn-primary { 
    padding: 16px 32px; 
    background: var(--primary); 
    color: #fff; 
    border: none; 
    border-radius: var(--radius); 
    font-size: 15px; 
    font-weight: 700; 
    cursor: pointer; 
    font-family: var(--font-sans); 
    min-height: 52px; 
    transition: all var(--transition);
  }
  .btn-primary:hover { 
    transform: translateY(-2px); 
    box-shadow: 0 8px 28px rgba(139, 94, 60, 0.3);
  }
  .btn-primary:active { transform: scale(0.98); }
  
  /* ===== PHOTO MODAL ===== */
  .photo-modal .modal {
    max-width: 900px;
  }
  .photo-modal-body {
    padding: 8px 28px 28px;
    text-align: center;
  }
  .photo-modal-body img {
    width: 100%;
    height: auto;
    max-height: 75vh;
    object-fit: contain;
    border-radius: 14px;
    background: var(--bg);
    box-shadow: 0 4px 24px rgba(0,0,0,0.08);
  }
  
  /* ===== EMPTY STATE ===== */
  .empty-state { 
    text-align: center; 
    padding: 80px 20px; 
    color: var(--muted); 
    grid-column: 1 / -1; 
  }
  .empty-icon {
    font-size: 64px;
    margin-bottom: 12px;
    display: block;
  }
  
  /* ===== CART MODAL ===== */
  .cart-modal .modal { 
    border-radius: 28px 28px 0 0; 
    max-height: 85vh; 
  }
  .cart-modal .modal-header { 
    padding: 24px 28px; 
    border-bottom: 1px solid var(--border); 
    position: static;
  }
  
  .cart-item { 
    display: flex; 
    gap: 14px; 
    padding: 16px 0; 
    border-bottom: 1px solid var(--border); 
    align-items: flex-start; 
  }
  .cart-item:last-child { border-bottom: none; }
  .cart-item-info { flex: 1; }
  .cart-item-title { 
    font-weight: 700; 
    font-size: 16px; 
    margin-bottom: 4px; 
    font-family: var(--font-serif);
  }
  .cart-item-meta { 
    font-size: 13px; 
    color: var(--muted); 
    line-height: 1.6; 
  }
  .cart-item-price { 
    font-weight: 700; 
    font-size: 17px; 
    white-space: nowrap; 
    margin-left: 8px; 
    color: var(--primary);
    font-family: var(--font-serif);
  }
  .cart-item-remove { 
    background: none; 
    border: none; 
    color: #e74c3c; 
    font-size: 20px; 
    cursor: pointer; 
    padding: 6px; 
    min-width: 36px; 
    min-height: 36px; 
    display: flex; 
    align-items: center; 
    justify-content: center; 
    border-radius: 10px;
    transition: all var(--transition);
  }
  .cart-item-remove:hover { 
    background: rgba(231, 76, 60, 0.08); 
    transform: scale(1.1);
  }
  
  .cart-empty { 
    text-align: center; 
    padding: 50px 20px; 
    color: var(--muted); 
    font-size: 16px; 
  }
  
  .cart-footer { 
    position: sticky; 
    bottom: 0; 
    background: var(--card); 
    padding: 18px 28px; 
    border-top: 1px solid var(--border); 
    display: flex; 
    justify-content: space-between; 
    align-items: center; 
    border-radius: 0 0 28px 28px;
  }
  .cart-footer-label { 
    font-size: 14px; 
    color: var(--muted); 
  }
  .cart-footer-total { 
    font-size: 28px; 
    font-weight: 800; 
    color: var(--primary); 
    font-family: var(--font-serif);
  }
  .cart-clear { 
    background: none; 
    border: 2px solid var(--border); 
    color: var(--muted); 
    padding: 12px 24px; 
    border-radius: 100px; 
    font-size: 13px; 
    cursor: pointer; 
    font-family: var(--font-sans); 
    transition: all var(--transition);
    font-weight: 600;
  }
  .cart-clear:hover { 
    border-color: #e74c3c; 
    color: #e74c3c; 
    transform: scale(1.02);
  }
  
  /* ===== RESPONSIVE ===== */
  @media (min-width: 640px) { 
    .modal-overlay { 
      align-items: center; 
      padding: 20px; 
    } 
    .modal { 
      border-radius: 28px; 
      max-height: 90vh; 
    } 
    .cart-modal .modal { 
      border-radius: 28px; 
      max-height: 80vh; 
      width: 500px; 
    } 
    .hero { 
      padding: 100px 40px 70px;
      border-radius: 0 0 80px 80px;
      margin-bottom: 40px;
    }
  }
  
  @media (max-width: 480px) { 
    .grid { 
      grid-template-columns: 1fr; 
      gap: 18px;
      padding: 0 12px 30px;
    } 
    .projects-grid { 
      grid-template-columns: 1fr; 
      padding: 0 12px 30px;
      gap: 20px;
    } 
    .card-img { height: 200px; }
    .modal-img { height: 200px; margin: 16px 20px; }
    .modal-body { padding: 0 20px 20px; }
    .modal-header { padding: 20px 20px 0; }
    .modal-header h2 { font-size: 20px; }
    .calc-wrap { padding: 16px; }
    .calc-total-val { font-size: 24px; }
    .tabs { margin: 0 12px 20px; gap: 8px; }
    .tab { padding: 10px 18px; font-size: 13px; min-height: 40px; }
    .filters { margin: 0 12px 16px; gap: 6px; }
    .filter-chip { padding: 8px 16px; font-size: 13px; min-height: 36px; }
    .toolbar { margin: 0 12px 14px; }
    .cart-btn { top: 12px; right: 12px; width: 48px; height: 48px; font-size: 20px; }
    .hero { padding: 40px 16px 32px; margin-bottom: 16px; }
    .hero h1 { font-size: 30px; }
    .hero p { font-size: 16px; }
    .hero-icon { font-size: 40px; }
    .hero-badge { font-size: 12px; padding: 8px 16px; }
    .card-body { padding: 16px 18px 14px; }
    .card-title { font-size: 17px; }
    .price-badge { font-size: 12px; padding: 6px 14px; top: 12px; right: 12px; }
    .proj-main { height: 200px; }
    .proj-gallery { padding: 14px; }
    .proj-thumb { width: 50px; height: 50px; }
    .cart-footer-total { font-size: 22px; }
    .cart-footer { padding: 14px 20px; }
    .photo-modal .modal { max-width: 100%; }
    .photo-modal-body { padding: 4px 16px 16px; }
  }
  
  /* ===== SCROLLBAR ===== */
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: var(--bg); }
  ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 10px; }
  ::-webkit-scrollbar-thumb:hover { background: var(--primary-light); }
  
  /* ===== ANIMATIONS ===== */
  @keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
  }
</style>
</head>
<body>

<!-- PRELOADER -->
<div id="preloader">
  <div class="preloader-spinner"></div>
  <div class="preloader-text">Загрузка...</div>
</div>

<!-- HERO -->
<div class="hero">
  <div class="hero-content">
    <span class="hero-icon">🎂</span>
    <h1>Кусочек счастья</h1>
    <p>Авторские торты на заказ из натуральных продуктов</p>
    <span class="hero-badge">
      <span class="hero-badge-dot"></span>
      Ручная работа • Доставка по городу
    </span>
  </div>
</div>

<button class="cart-btn" onclick="openCart()" aria-label="Корзина">
  🛒
  <span class="cart-count" id="cartCount" style="display:none;">0</span>
</button>

<div class="tabs">
  <button class="tab active" data-tab="catalog">🎂 Каталог</button>
  <button class="tab" data-tab="projects">📷 Проекты</button>
</div>

<div id="catalog" class="section active">
  <div class="toolbar">
    <div class="search-box">
      <svg viewBox="0 0 24 24" fill="none"><path d="M11.5 3C16.1944 3 20 6.80558 20 11.5C20 13.523 19.2933 15.381 18.1132 16.8404L21.1364 19.8636C21.4879 20.2151 21.4879 20.7849 21.1364 21.1364C20.7849 21.4879 20.2151 21.4879 19.8636 21.1364L16.8404 18.1132C15.381 19.2933 13.523 20 11.5 20C6.80558 20 3 16.1944 3 11.5C3 6.80558 6.80558 3 11.5 3ZM11.5 18.2C15.2003 18.2 18.2 15.2003 18.2 11.5C18.2 7.79969 15.2003 4.8 11.5 4.8C7.79969 4.8 4.8 7.79969 4.8 11.5C4.8 15.2003 7.79969 18.2 11.5 18.2Z" fill="currentColor"/></svg>
      <input type="text" id="searchCatalog" placeholder="Поиск по названию или описанию...">
    </div>
  </div>
  <div class="filters" id="filters">
    ''' + filters_html + '''
  </div>
  <div class="grid" id="cakeGrid">
    ''' + "\n    ".join(cards_html) + '''
  </div>
  <div class="empty-state" id="emptyCatalog" style="display:none;">
    <div class="empty-icon">🔍</div>
    <div style="font-size:20px;font-weight:700;margin-top:12px;">Ничего не найдено</div>
    <div style="font-size:14px;margin-top:4px;color:var(--muted);">Попробуйте другой запрос или фильтр</div>
  </div>
</div>

<div id="projects" class="section">
  <div class="toolbar">
    <div class="search-box">
      <svg viewBox="0 0 24 24" fill="none"><path d="M11.5 3C16.1944 3 20 6.80558 20 11.5C20 13.523 19.2933 15.381 18.1132 16.8404L21.1364 19.8636C21.4879 20.2151 21.4879 20.7849 21.1364 21.1364C20.7849 21.4879 20.2151 21.4879 19.8636 21.1364L16.8404 18.1132C15.381 19.2933 13.523 20 11.5 20C6.80558 20 3 16.1944 3 11.5C3 6.80558 6.80558 3 11.5 3ZM11.5 18.2C15.2003 18.2 18.2 15.2003 18.2 11.5C18.2 7.79969 15.2003 4.8 11.5 4.8C7.79969 4.8 4.8 7.79969 4.8 11.5C4.8 15.2003 7.79969 18.2 11.5 18.2Z" fill="currentColor"/></svg>
      <input type="text" id="searchProjects" placeholder="Поиск по проектам...">
    </div>
  </div>
  <div class="projects-grid" id="projectsGrid">
    ''' + "\n    ".join(projects_html) + '''
  </div>
  <div class="empty-state" id="emptyProjects" style="display:none;">
    <div class="empty-icon">🔍</div>
    <div style="font-size:20px;font-weight:700;margin-top:12px;">Ничего не найдено</div>
  </div>
</div>

<div class="modal-overlay" id="modalOverlay" onclick="if(event.target===this)closeAllModals()">
  ''' + "\n  ".join(modals_html) + '''
</div>

<!-- PHOTO MODAL -->
<div class="modal-overlay" id="photoModal" onclick="if(event.target===this)closePhotoModal()">
  <div class="modal photo-modal" id="photoModalContent">
    <div class="modal-header">
      <h2 id="photoModalTitle">Фото проекта</h2>
      <button class="modal-close" onclick="closePhotoModal()">✕</button>
    </div>
    <div class="photo-modal-body">
      <img id="photoModalImg" src="" alt="Фото проекта">
    </div>
  </div>
</div>

<div class="modal-overlay cart-modal" id="cartOverlay" onclick="if(event.target===this)closeCart()">
  <div class="modal" id="cartModal">
    <div class="modal-header">
      <h2>🛒 Корзина</h2>
      <button class="modal-close" onclick="closeCart()">✕</button>
    </div>
    <div class="modal-body" style="padding-bottom:0;">
      <div class="cart-empty" id="cartEmpty">Корзина пуста</div>
      <div id="cartList"></div>
    </div>
    <div class="cart-footer" id="cartFooter" style="display:none;">
      <div>
        <div class="cart-footer-label">Итого</div>
        <div class="cart-footer-total" id="cartTotal">0 ₽</div>
      </div>
      <button class="cart-clear" onclick="clearCart()">Очистить</button>
    </div>
  </div>
</div>

<script>
const allIds = [''' + cards_js + '''];
const CAKE_NAMES = {''' + names_js + '''};

// PRELOADER
window.addEventListener('load', () => {
  setTimeout(() => {
    document.getElementById('preloader').classList.add('hidden');
  }, 600);
});

// TABS
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    tab.classList.add('active');
    document.getElementById(tab.dataset.tab).classList.add('active');
  });
});

// FILTERS
function initFilters() {
  const cards = document.querySelectorAll('.cake-card');
  const cats = new Set();
  cards.forEach(c => { if(c.dataset.cat) cats.add(c.dataset.cat); });
  const container = document.getElementById('filters');
  const allBtn = container.querySelector('[data-cat="all"]');
  container.innerHTML = '';
  container.appendChild(allBtn);
  Array.from(cats).sort().forEach(cat => {
    const btn = document.createElement('button');
    btn.className = 'filter-chip';
    btn.dataset.cat = cat;
    btn.textContent = cat.charAt(0).toUpperCase() + cat.slice(1);
    container.appendChild(btn);
  });
}
initFilters();

let activeCat = 'all';
document.getElementById('filters').addEventListener('click', (e) => {
  if (!e.target.classList.contains('filter-chip')) return;
  document.querySelectorAll('.filter-chip').forEach(b => b.classList.remove('active'));
  e.target.classList.add('active');
  activeCat = e.target.dataset.cat;
  filterCatalog();
});

function filterCatalog() {
  const q = document.getElementById('searchCatalog').value.toLowerCase();
  let visible = 0;
  document.querySelectorAll('.cake-card').forEach(card => {
    const catMatch = activeCat === 'all' || card.dataset.cat === activeCat;
    const txtMatch = !q || card.innerText.toLowerCase().includes(q);
    const show = catMatch && txtMatch;
    card.style.display = show ? '' : 'none';
    if (show) visible++;
  });
  document.getElementById('emptyCatalog').style.display = visible ? 'none' : '';
}
document.getElementById('searchCatalog').addEventListener('input', filterCatalog);

document.getElementById('searchProjects').addEventListener('input', (e) => {
  const q = e.target.value.toLowerCase();
  let visible = 0;
  document.querySelectorAll('.project-card').forEach(card => {
    const show = !q || card.innerText.toLowerCase().includes(q);
    card.style.display = show ? '' : 'none';
    if (show) visible++;
  });
  document.getElementById('emptyProjects').style.display = visible ? 'none' : '';
});

function showProjImg(projId, idx) {
  const gallery = document.getElementById('proj-gallery-' + projId);
  if (!gallery) return;
  gallery.querySelectorAll('.proj-img').forEach((img, i) => img.classList.toggle('active', i === idx));
  gallery.querySelectorAll('.proj-thumb').forEach((t, i) => t.classList.toggle('active', i === idx));
  gallery.querySelectorAll('.proj-dot').forEach((d, i) => d.classList.toggle('active', i === idx));
}

function openPhotoModal(projectId, imgSrc, idx) {
  const modal = document.getElementById('photoModal');
  const img = document.getElementById('photoModalImg');
  const title = document.getElementById('photoModalTitle');
  const gallery = document.getElementById('proj-gallery-' + projectId);
  const projectCard = gallery ? gallery.closest('.project-card') : null;
  const projectTitle = projectCard ? projectCard.querySelector('h3').textContent : 'Фото проекта';
  img.src = imgSrc;
  title.textContent = projectTitle + ' — фото ' + (idx + 1);
  modal.classList.add('open');
  document.getElementById('photoModalContent').classList.add('open');
  document.body.style.overflow = 'hidden';
}

function closePhotoModal() {
  document.getElementById('photoModal').classList.remove('open');
  document.getElementById('photoModalContent').classList.remove('open');
  document.body.style.overflow = '';
}

function recalc(id) {
  const weight = parseFloat(document.getElementById('calc-weight-' + id)?.value) || 0;
  let total = weight * 2000;
  const pryanik = (parseInt(document.getElementById('calc-pryanik-' + id)?.value) || 0) * 400;
  const ledenec = (parseInt(document.getElementById('calc-ledenec-' + id)?.value) || 0) * 350;
  const shar = (parseInt(document.getElementById('calc-shar-' + id)?.value) || 0) * 450;
  const topper = (parseInt(document.getElementById('calc-topper-' + id)?.value) || 0) * 250;
  const figura = (parseInt(document.getElementById('calc-figura-' + id)?.value) || 0) * 450;
  const bezhe = (parseInt(document.getElementById('calc-bezhe-' + id)?.value) || 0) * 120;
  const yagodyWeight = parseFloat(document.getElementById('calc-yagody-' + id)?.value) || 0;
  const yagodyPrice = parseFloat(document.getElementById('calc-yagody-price-' + id)?.value) || 0;
  const yagody = (yagodyWeight / 100) * yagodyPrice;
  total += pryanik + ledenec + shar + topper + figura + bezhe + yagody;
  const el = document.getElementById('calc-total-' + id);
  if (el) el.textContent = total.toLocaleString('ru-RU') + ' ₽';
}

function getCart() {
  try { const c = localStorage.getItem('cake_cart'); return c ? JSON.parse(c) : []; }
  catch(e) { return []; }
}
function saveCart(list) { localStorage.setItem('cake_cart', JSON.stringify(list)); updateCartUI(); }

function addToCart(id) {
  const weight = parseFloat(document.getElementById('calc-weight-' + id)?.value) || 1;
  const pryanik = parseInt(document.getElementById('calc-pryanik-' + id)?.value) || 0;
  const ledenec = parseInt(document.getElementById('calc-ledenec-' + id)?.value) || 0;
  const shar = parseInt(document.getElementById('calc-shar-' + id)?.value) || 0;
  const topper = parseInt(document.getElementById('calc-topper-' + id)?.value) || 0;
  const figura = parseInt(document.getElementById('calc-figura-' + id)?.value) || 0;
  const bezhe = parseInt(document.getElementById('calc-bezhe-' + id)?.value) || 0;
  const yagodyWeight = parseFloat(document.getElementById('calc-yagody-' + id)?.value) || 0;
  const yagodyPrice = parseFloat(document.getElementById('calc-yagody-price-' + id)?.value) || 0;
  let total = weight * 2000;
  total += pryanik*400 + ledenec*350 + shar*450 + topper*250 + figura*450 + bezhe*120 + (yagodyWeight/100)*yagodyPrice;
  const item = { id: id, name: CAKE_NAMES[id] || id, weight: weight, pryanik, ledenec, shar, topper, figura, bezhe, yagodyWeight, yagodyPrice, total, time: Date.now() };
  const cart = getCart();
  cart.push(item);
  saveCart(cart);
  const btn = document.querySelector('#modal-' + id + ' .btn-cart');
  if (btn) { 
    btn.innerHTML = '<span class="btn-cart-icon">✅</span><span>Добавлено!</span>';
    btn.style.background = '#27ae60';
    setTimeout(() => {
      btn.innerHTML = '<span class="btn-cart-icon">🛒</span><span>Добавить в корзину</span>';
      btn.style.background = '';
    }, 1500);
  }
}

function removeFromCart(idx) {
  const cart = getCart();
  cart.splice(idx, 1);
  saveCart(cart);
}
function clearCart() { saveCart([]); }

function updateCartUI() {
  const cart = getCart();
  const countEl = document.getElementById('cartCount');
  if (countEl) {
    countEl.textContent = cart.length;
    countEl.style.display = cart.length ? 'flex' : 'none';
  }
  const listEl = document.getElementById('cartList');
  const emptyEl = document.getElementById('cartEmpty');
  const footerEl = document.getElementById('cartFooter');
  if (!cart.length) {
    if (listEl) listEl.innerHTML = '';
    if (emptyEl) emptyEl.style.display = '';
    if (footerEl) footerEl.style.display = 'none';
    return;
  }
  if (emptyEl) emptyEl.style.display = 'none';
  if (footerEl) footerEl.style.display = 'flex';
  let totalAll = 0;
  if (listEl) {
    listEl.innerHTML = cart.map((item, idx) => {
      totalAll += item.total;
      let meta = [];
      if (item.weight !== 1) meta.push(item.weight + ' кг');
      if (item.pryanik) meta.push('Пряники: ' + item.pryanik);
      if (item.ledenec) meta.push('Леденцы: ' + item.ledenec);
      if (item.shar) meta.push('Шары: ' + item.shar);
      if (item.topper) meta.push('Топперы: ' + item.topper);
      if (item.figura) meta.push('Фигуры: ' + item.figura);
      if (item.bezhe) meta.push('Безе: ' + item.bezhe);
      if (item.yagodyWeight) meta.push('Ягоды: ' + item.yagodyWeight + ' г');
      if (!meta.length) meta.push('Без украшений');
      return '<div class="cart-item">' +
        '<div class="cart-item-info">' +
          '<div class="cart-item-title">' + item.name + '</div>' +
          '<div class="cart-item-meta">' + meta.join(' • ') + '</div>' +
        '</div>' +
        '<div class="cart-item-price">' + item.total.toLocaleString('ru-RU') + ' ₽</div>' +
        '<button class="cart-item-remove" onclick="removeFromCart(' + idx + ')">🗑</button>' +
      '</div>';
    }).join('');
  }
  const totalEl = document.getElementById('cartTotal');
  if (totalEl) totalEl.textContent = totalAll.toLocaleString('ru-RU') + ' ₽';
}

function openCart() {
  updateCartUI();
  document.getElementById('cartOverlay').classList.add('open');
  document.getElementById('cartModal').classList.add('open');
  document.body.style.overflow = 'hidden';
}
function closeCart() {
  document.getElementById('cartOverlay').classList.remove('open');
  document.getElementById('cartModal').classList.remove('open');
  document.body.style.overflow = '';
}

function getReviews(id) {
  try { const r = localStorage.getItem('cake_reviews_' + id); return r ? JSON.parse(r) : []; }
  catch(e) { return []; }
}
function saveReviews(id, list) { localStorage.setItem('cake_reviews_' + id, JSON.stringify(list)); }
function fmtDate(d) { return new Date(d).toLocaleDateString('ru-RU'); }

function renderReviews(id) {
  const list = getReviews(id);
  const el = document.getElementById('reviews-' + id);
  if (!el) return;
  if (!list.length) { el.innerHTML = '<div class="empty-reviews">Пока нет отзывов. Будьте первым!</div>'; return; }
  el.innerHTML = list.map(r => '<div class="review-item"><div class="review-header"><span class="review-author">' + r.name + '</span><span class="review-date">' + fmtDate(r.date) + '</span></div><div class="review-text">' + r.text + '</div></div>').join('');
}

function openModal(id) {
  document.querySelectorAll('.modal').forEach(m => m.classList.remove('open'));
  const modal = document.getElementById('modal-' + id);
  if (modal) {
    modal.classList.add('open');
    document.getElementById('modalOverlay').classList.add('open');
    document.body.style.overflow = 'hidden';
    renderReviews(id);
    recalc(id);
  }
}
function closeModal(id) {
  const modal = document.getElementById('modal-' + id);
  if (modal) modal.classList.remove('open');
  document.getElementById('modalOverlay').classList.remove('open');
  document.body.style.overflow = '';
}
function closeAllModals() {
  document.querySelectorAll('.modal').forEach(m => m.classList.remove('open'));
  document.getElementById('modalOverlay').classList.remove('open');
  document.getElementById('cartOverlay').classList.remove('open');
  closePhotoModal();
  document.body.style.overflow = '';
}

function submitReview(id) {
  const nameInput = document.getElementById('name-' + id);
  const textInput = document.getElementById('text-' + id);
  if (!nameInput || !textInput) return;
  const name = (nameInput.value || 'Гость').trim();
  const text = textInput.value.trim();
  if (!text) return;
  const list = getReviews(id);
  list.unshift({name: name, text: text, date: Date.now()});
  saveReviews(id, list);
  renderReviews(id);
  textInput.value = '';
}

updateCartUI();
</script>

</body>
</html>'''

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html_template)
    
    print("\n" + "=" * 60)
    print("✅ ГОТОВО!")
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