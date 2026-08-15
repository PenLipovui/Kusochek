#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генератор сайта для кондитера. Запустите: python generate.py"""

import os, re, html as html_mod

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

# ===== НАСТРОЙКИ TELEGRAM =====
# Бот: @kuso4ek_bot
TELEGRAM_BOT_TOKEN = "8747408808:AAEBAOnLO6Qe3gUAU6pIoLqvbR0blyxjPdg"
TELEGRAM_CHAT_ID = "1407590354"
# ===============================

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
        return result
    for f in os.listdir(IMAGES_DIR):
        if f.lower().endswith(IMAGE_EXTS):
            result[slugify(os.path.splitext(f)[0])] = f
    return result

def find_recipes():
    result = {}
    if not os.path.isdir(RECIPES_DIR):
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

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

:root {
  --cream: #FDF5FA;
  --cream-dark: #F8E8F0;
  --primary: #9C4F96;
  --primary-light: #B76BB0;
  --primary-dark: #7A3D75;
  --rose: #C97B7B;
  --rose-light: #E8A5A5;
  --text: #4A2047;
  --text-muted: #8B6B88;
  --card-bg: #FFFFFF;
  --bg: #FDF5FA;
  --border: rgba(156,79,150,0.1);
  --shadow: 0 8px 32px rgba(156,79,150,0.08);
  --shadow-hover: 0 16px 48px rgba(156,79,150,0.14);
  --radius: 20px;
  --radius-sm: 14px;
  --success: #27ae60;
}

@media (prefers-color-scheme: dark) {
  :root {
    --cream: #1a1018;
    --cream-dark: #2a1a28;
    --text: #F8E8F0;
    --text-muted: #B89BB5;
    --card-bg: #2a1a28;
    --bg: #1a1018;
    --border: rgba(156,79,150,0.15);
    --shadow: 0 8px 32px rgba(0,0,0,0.3);
    --shadow-hover: 0 16px 48px rgba(0,0,0,0.4);
  }
}

* { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
  font-size: 15px;
  overflow-x: hidden;
}
.hero {
  position: relative;
  padding: 60px 20px 50px;
  text-align: center;
  background: linear-gradient(135deg, var(--cream-dark) 0%, var(--cream) 50%, #fff0f8 100%);
  overflow: hidden;
}
.hero::before {
  content: '';
  position: absolute;
  top: -50%; left: -50%; right: -50%; bottom: -50%;
  background: radial-gradient(circle at 30% 20%, rgba(156,79,150,0.1) 0%, transparent 50%),
               radial-gradient(circle at 70% 80%, rgba(201,123,123,0.08) 0%, transparent 50%);
  animation: float 20s ease-in-out infinite;
}
@keyframes float {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  33% { transform: translate(30px, -30px) rotate(2deg); }
  66% { transform: translate(-20px, 20px) rotate(-1deg); }
}
.hero-content { position: relative; z-index: 1; max-width: 640px; margin: 0 auto; }
.hero-logo {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: clamp(28px, 5vw, 42px);
  font-weight: 800;
  color: var(--primary);
  line-height: 1.1;
  margin-bottom: 8px;
  letter-spacing: 0.04em;
}
.hero-subtitle {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: clamp(16px, 3vw, 22px);
  font-weight: 600;
  color: var(--rose);
  margin-bottom: 16px;
}
.hero-desc {
  font-size: 15px;
  color: var(--text-muted);
  max-width: 480px;
  margin: 0 auto 24px;
  line-height: 1.7;
}
.hero-contacts {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
  margin-bottom: 28px;
}
.hero-contact {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--card-bg);
  border: 1.5px solid var(--border);
  padding: 10px 20px;
  border-radius: 100px;
  font-size: 14px;
  font-weight: 500;
  color: var(--primary);
  text-decoration: none;
  box-shadow: var(--shadow);
  transition: all .2s;
}
.hero-contact:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-hover);
  border-color: var(--primary-light);
}
.hero-stats {
  display: flex; justify-content: center; gap: 40px;
  margin-top: 24px;
}
.hero-stat { text-align: center; }
.hero-stat-num {
  font-family: 'Playfair Display', serif;
  font-size: 32px; font-weight: 700;
  color: var(--primary);
  line-height: 1;
}
.hero-stat-label {
  font-size: 12px; font-weight: 500;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-top: 6px;
}
.cart-btn {
  position: fixed; top: 20px; right: 20px; z-index: 200;
  width: 56px; height: 56px; border-radius: 50%;
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-light) 100%);
  color: #fff; border: none;
  display: flex; align-items: center; justify-content: center;
  font-size: 24px; cursor: pointer;
  box-shadow: var(--shadow-hover);
  transition: all .3s cubic-bezier(.34,1.56,.64,1);
}
.cart-btn:hover { transform: scale(1.1) rotate(-5deg); }
.cart-btn:active { transform: scale(0.95); }
.cart-count {
  position: absolute; top: -2px; right: -2px;
  background: var(--rose); color: #fff;
  font-size: 11px; font-weight: 700;
  min-width: 22px; height: 22px; border-radius: 11px;
  display: flex; align-items: center; justify-content: center;
  padding: 0 6px;
  box-shadow: 0 2px 8px rgba(201,123,123,0.4);
}
.tabs-wrap {
  position: sticky; top: 0; z-index: 50;
  background: rgba(253,245,250,0.9);
  backdrop-filter: blur(20px) saturate(1.8);
  border-bottom: 1px solid var(--border);
  padding: 12px 20px;
}
.tabs {
  display: flex; gap: 8px; justify-content: center;
  max-width: 960px; margin: 0 auto;
}
.tab {
  padding: 12px 28px; border-radius: 100px;
  border: 1.5px solid transparent;
  background: transparent;
  font-size: 15px; cursor: pointer; font-family: inherit;
  color: var(--text-muted); transition: all .25s;
  font-weight: 600;
}
.tab:hover { color: var(--primary); }
.tab.active {
  background: var(--card-bg);
  color: var(--primary);
  border-color: var(--primary-light);
  box-shadow: var(--shadow);
}
.section { display: none; padding: 32px 20px 60px; max-width: 1200px; margin: 0 auto; }
.section.active { display: block; animation: fadeIn .5s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0); } }
.toolbar { display: flex; gap: 12px; margin-bottom: 24px; flex-wrap: wrap; align-items: center; }
.search-box { flex: 1; min-width: 240px; position: relative; }
.search-box input {
  width: 100%; padding: 14px 14px 14px 48px;
  border: 1.5px solid var(--border); border-radius: var(--radius-sm);
  font-size: 15px; background: var(--card-bg); color: var(--text);
  outline: none; transition: all .2s;
  box-shadow: var(--shadow);
}
.search-box input:focus { border-color: var(--primary-light); box-shadow: 0 0 0 4px rgba(156,79,150,0.1); }
.search-box svg {
  position: absolute; left: 16px; top: 50%; transform: translateY(-50%);
  width: 20px; height: 20px; color: var(--text-muted); pointer-events: none;
}
.filters { display: flex; gap: 10px; margin-bottom: 28px; flex-wrap: nowrap; overflow-x: auto; padding-bottom: 6px; -webkit-overflow-scrolling: touch; }
.filters::-webkit-scrollbar { display: none; }
.filter-chip {
  padding: 10px 22px; border-radius: 100px;
  border: 1.5px solid var(--border);
  background: var(--card-bg);
  font-size: 14px; cursor: pointer; font-family: inherit;
  color: var(--text-muted); transition: all .2s;
  white-space: nowrap; flex-shrink: 0; font-weight: 500;
  box-shadow: var(--shadow);
}
.filter-chip:hover { border-color: var(--primary-light); color: var(--primary); transform: translateY(-1px); }
.filter-chip.active {
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-light) 100%);
  color: #fff; border-color: transparent;
  box-shadow: 0 4px 16px rgba(156,79,150,0.3);
}
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 24px; }
.card {
  border-radius: var(--radius);
  overflow: hidden; cursor: pointer;
  background: var(--card-bg);
  border: 1px solid var(--border);
  box-shadow: var(--shadow);
  transition: all .4s cubic-bezier(.34,1.56,.64,1);
  position: relative;
}
.card:hover {
  transform: translateY(-8px) scale(1.01);
  box-shadow: var(--shadow-hover);
}
.card-img { height: 220px; overflow: hidden; position: relative; }
.card-img img { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform .6s ease; }
.card:hover .card-img img { transform: scale(1.08); }
.card-img::after {
  content: '';
  position: absolute; bottom: 0; left: 0; right: 0; height: 60%;
  background: linear-gradient(to top, rgba(0,0,0,0.4) 0%, transparent 100%);
  pointer-events: none;
}
.card-badge {
  position: absolute; top: 16px; left: 16px;
  background: rgba(255,255,255,0.95);
  backdrop-filter: blur(10px);
  padding: 6px 14px; border-radius: 100px;
  font-size: 12px; font-weight: 600;
  color: var(--primary);
  text-transform: uppercase; letter-spacing: 0.04em;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.price-badge {
  position: absolute; bottom: 16px; right: 16px;
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-light) 100%);
  color: #fff; padding: 8px 16px;
  border-radius: 12px; font-size: 14px; font-weight: 700;
  z-index: 2; box-shadow: 0 4px 12px rgba(156,79,150,0.3);
}
.card-body { padding: 20px 24px 24px; }
.card-title {
  font-family: 'Playfair Display', serif;
  font-size: 20px; font-weight: 700;
  margin-bottom: 8px; color: var(--primary-dark);
}
.card-desc { font-size: 14px; color: var(--text-muted); line-height: 1.7; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.card-footer {
  display: flex; justify-content: space-between; align-items: center;
  margin-top: 16px; padding-top: 16px;
  border-top: 1px solid var(--border);
}
.card-btn {
  display: inline-flex; align-items: center; gap: 6px;
  font-size: 13px; font-weight: 600; color: var(--primary);
  background: none; border: none; cursor: pointer;
  transition: gap .2s;
}
.card-btn:hover { gap: 10px; }
.modal-overlay {
  position: fixed; inset: 0; background: rgba(30,10,28,0.6);
  display: none; align-items: flex-end; justify-content: center;
  padding: 0; z-index: 100;
  backdrop-filter: blur(8px);
}
.modal-overlay.open { display: flex; }
.modal {
  background: var(--card-bg); border-radius: 28px 28px 0 0;
  max-width: 680px; width: 100%; max-height: 92vh; overflow-y: auto;
  display: none; border: 1px solid var(--border);
  box-shadow: 0 -20px 60px rgba(0,0,0,0.2);
  animation: slideUp .35s cubic-bezier(.34,1.56,.64,1);
}
@keyframes slideUp { from { transform: translateY(60px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
.modal.open { display: block; }
.modal-header {
  padding: 24px 28px 0; display: flex; justify-content: space-between; align-items: flex-start;
  position: sticky; top: 0; background: var(--card-bg); z-index: 5;
}
.modal-header h2 {
  font-family: 'Playfair Display', serif;
  font-size: 26px; font-weight: 700; color: var(--primary-dark);
  margin-right: 16px;
}
.modal-close {
  background: var(--cream-dark); border: none; cursor: pointer;
  color: var(--text-muted); font-size: 20px;
  width: 40px; height: 40px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  transition: all .2s;
}
.modal-close:hover { background: var(--rose); color: #fff; transform: rotate(90deg); }
.modal-img { height: 260px; margin: 16px 28px; border-radius: 20px; overflow: hidden; position: relative; box-shadow: var(--shadow); }
.modal-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
.modal-body { padding: 0 28px 28px; }
.section-title {
  font-family: 'Playfair Display', serif;
  font-size: 20px; font-weight: 700;
  margin: 28px 0 14px; color: var(--primary-dark);
  display: flex; align-items: center; gap: 10px;
}
.description { font-size: 15px; line-height: 1.8; color: var(--text-muted); margin-bottom: 20px; }
.price-block {
  background: linear-gradient(135deg, rgba(156,79,150,0.06) 0%, rgba(201,123,123,0.04) 100%);
  border-radius: 16px; padding: 18px 20px;
  margin: 20px 0; border: 1px solid rgba(156,79,150,0.12);
}
.price-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.price-row:last-child { margin-bottom: 0; }
.price-val { font-weight: 700; font-size: 16px; color: var(--primary-dark); }
.calc-wrap {
  background: linear-gradient(135deg, rgba(156,79,150,0.06) 0%, rgba(201,123,123,0.04) 100%);
  border-radius: 20px; padding: 24px;
  margin: 24px 0; border: 1px solid rgba(156,79,150,0.12);
}
.calc-title {
  font-family: 'Playfair Display', serif;
  font-size: 18px; font-weight: 700;
  margin-bottom: 20px; color: var(--primary-dark);
  display: flex; align-items: center; gap: 10px;
}
.calc-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; font-size: 15px; }
.calc-row label { display: flex; align-items: center; gap: 8px; flex: 1; color: var(--text); }
.calc-row .calc-hint { color: var(--text-muted); font-size: 12px; font-weight: 400; }
.calc-row input[type="number"] {
  width: 72px; padding: 10px; border: 1.5px solid var(--border);
  border-radius: 12px; font-size: 15px; text-align: center;
  background: var(--card-bg); color: var(--text);
  font-family: 'Inter', sans-serif; font-weight: 600;
  transition: all .2s;
}
.calc-row input[type="number"]:focus { outline: none; border-color: var(--primary-light); box-shadow: 0 0 0 4px rgba(156,79,150,0.1); }
.calc-berries { display: flex; gap: 8px; }
.calc-berries input { width: 68px !important; }
.calc-total-line {
  margin-top: 18px; padding-top: 18px;
  border-top: 2px dashed var(--border);
  display: flex; justify-content: space-between; align-items: center;
}
.calc-total-label { font-weight: 700; font-size: 16px; color: var(--primary-dark); }
.calc-total-val {
  font-weight: 800; font-size: 28px;
  color: var(--primary);
}
.btn-cart {
  width: 100%; padding: 16px;
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-light) 100%);
  color: #fff; border: none; border-radius: var(--radius-sm);
  font-size: 16px; font-weight: 700; cursor: pointer;
  font-family: inherit; margin: 20px 0;
  box-shadow: 0 8px 24px rgba(156,79,150,0.25);
  transition: all .3s cubic-bezier(.34,1.56,.64,1);
  display: flex; align-items: center; justify-content: center; gap: 10px;
}
.btn-cart:hover { transform: translateY(-2px); box-shadow: 0 12px 32px rgba(156,79,150,0.35); }
.btn-cart:active { transform: scale(0.98); }
.review-item { padding: 16px 0; border-bottom: 1px solid var(--border); }
.review-item:last-child { border-bottom: none; }
.review-header { display: flex; justify-content: space-between; margin-bottom: 6px; align-items: center; }
.review-author { font-size: 15px; font-weight: 700; color: var(--primary-dark); }
.review-date { font-size: 12px; color: var(--text-muted); font-weight: 500; }
.review-text { font-size: 15px; color: var(--text-muted); line-height: 1.6; }
.review-form { margin-top: 20px; padding-top: 20px; border-top: 1px solid var(--border); }
.review-form input, .review-form textarea {
  width: 100%; padding: 14px; border: 1.5px solid var(--border);
  border-radius: var(--radius-sm); font-size: 15px;
  margin-bottom: 12px; background: var(--card-bg); color: var(--text);
  font-family: inherit; outline: none; transition: all .2s;
}
.review-form input:focus, .review-form textarea:focus { border-color: var(--primary-light); box-shadow: 0 0 0 4px rgba(156,79,150,0.1); }
.review-form textarea { min-height: 100px; resize: vertical; }
.btn-primary {
  padding: 14px 28px;
  background: linear-gradient(135deg, var(--rose) 0%, var(--rose-light) 100%);
  color: #fff; border: none;
  border-radius: var(--radius-sm); font-size: 15px;
  font-weight: 700; cursor: pointer; font-family: inherit;
  box-shadow: 0 4px 16px rgba(201,123,123,0.3);
  transition: all .2s;
}
.btn-primary:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(201,123,123,0.4); }
.empty-state { text-align: center; padding: 60px 20px; color: var(--text-muted); grid-column: 1 / -1; }
.empty-state-icon { font-size: 48px; margin-bottom: 16px; opacity: .5; }
.projects-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 24px; }
.project-card {
  border-radius: var(--radius); overflow: hidden;
  background: var(--card-bg); border: 1px solid var(--border);
  box-shadow: var(--shadow); transition: all .4s cubic-bezier(.34,1.56,.64,1);
}
.project-card:hover { transform: translateY(-6px); box-shadow: var(--shadow-hover); }
.proj-gallery { padding: 16px; }
.proj-main { height: 220px; border-radius: 16px; overflow: hidden; margin-bottom: 12px; position: relative; box-shadow: var(--shadow); }
.proj-main img { width: 100%; height: 100%; object-fit: cover; display: none; transition: transform .5s ease; }
.proj-main img.active { display: block; }
.project-card:hover .proj-main img.active { transform: scale(1.05); }
.proj-thumbs { display: flex; gap: 8px; margin-bottom: 8px; overflow-x: auto; padding-bottom: 4px; }
.proj-thumb { width: 64px; height: 64px; border-radius: 10px; object-fit: cover; cursor: pointer; border: 2.5px solid transparent; opacity: 0.5; transition: all .2s; }
.proj-thumb.active, .proj-thumb:hover { opacity: 1; border-color: var(--primary-light); }
.proj-dots { display: flex; gap: 8px; justify-content: center; }
.proj-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--border); cursor: pointer; transition: all .2s; }
.proj-dot.active { background: var(--primary-light); width: 24px; border-radius: 4px; }
.proj-body { padding: 0 20px 20px; }
.proj-body h3 {
  font-family: 'Playfair Display', serif;
  font-size: 20px; font-weight: 700; margin-bottom: 10px; color: var(--primary-dark);
}
.proj-body p { font-size: 15px; color: var(--text-muted); line-height: 1.7; }
.cart-modal .modal { border-radius: 28px 28px 0 0; max-height: 88vh; }
.cart-modal .modal-header { padding: 24px 28px; border-bottom: 1px solid var(--border); }
.cart-item { display: flex; gap: 16px; padding: 18px 0; border-bottom: 1px solid var(--border); align-items: center; }
.cart-item:last-child { border-bottom: none; }
.cart-item-info { flex: 1; }
.cart-item-title { font-weight: 700; font-size: 16px; color: var(--primary-dark); margin-bottom: 4px; }
.cart-item-meta { font-size: 13px; color: var(--text-muted); line-height: 1.5; }
.cart-item-price { font-weight: 800; font-size: 18px; color: var(--primary-dark); white-space: nowrap; margin-left: 8px; }
.cart-item-remove {
  background: rgba(201,123,123,0.1); border: none; color: var(--rose);
  font-size: 18px; cursor: pointer; padding: 8px;
  width: 36px; height: 36px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  transition: all .2s;
}
.cart-item-remove:hover { background: var(--rose); color: #fff; }
.cart-empty { text-align: center; padding: 48px 20px; color: var(--text-muted); font-size: 15px; }
.cart-empty-icon { font-size: 56px; margin-bottom: 16px; opacity: .4; }
.cart-footer {
  position: sticky; bottom: 0; background: var(--card-bg);
  padding: 20px 28px; border-top: 1px solid var(--border);
  display: flex; justify-content: space-between; align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}
.cart-footer-left { flex: 1; }
.cart-footer-label { font-size: 15px; color: var(--text-muted); font-weight: 500; }
.cart-footer-total {
  font-family: 'Playfair Display', serif;
  font-size: 26px; font-weight: 800; color: var(--primary-dark);
}
.cart-footer-right {
  display: flex; gap: 10px; align-items: center;
  flex-wrap: wrap;
}
.btn-checkout {
  padding: 14px 28px;
  background: linear-gradient(135deg, var(--success) 0%, #2ecc71 100%);
  color: #fff; border: none;
  border-radius: var(--radius-sm); font-size: 15px;
  font-weight: 700; cursor: pointer; font-family: inherit;
  box-shadow: 0 4px 16px rgba(39,174,96,0.3);
  transition: all .2s;
  display: flex; align-items: center; gap: 8px;
}
.btn-checkout:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(39,174,96,0.4); }
.btn-checkout:active { transform: scale(0.98); }
.cart-clear {
  background: none; border: 1.5px solid var(--border);
  color: var(--text-muted); padding: 10px 20px;
  border-radius: 12px; font-size: 13px; cursor: pointer;
  font-family: inherit; font-weight: 600;
  transition: all .2s;
}
.cart-clear:hover { border-color: var(--rose); color: var(--rose); }
.checkout-modal .modal { max-width: 520px; }
.checkout-modal .modal-body { padding: 0 28px 28px; }
.checkout-form-group { margin-bottom: 16px; }
.checkout-form-group label {
  display: block; font-size: 14px; font-weight: 600;
  color: var(--text-muted); margin-bottom: 6px;
}
.checkout-form-group input,
.checkout-form-group select,
.checkout-form-group textarea {
  width: 100%; padding: 14px 16px;
  border: 1.5px solid var(--border); border-radius: var(--radius-sm);
  font-size: 15px; background: var(--card-bg); color: var(--text);
  font-family: inherit; outline: none; transition: all .2s;
}
.checkout-form-group input:focus,
.checkout-form-group select:focus,
.checkout-form-group textarea:focus {
  border-color: var(--primary-light);
  box-shadow: 0 0 0 4px rgba(156,79,150,0.1);
}
.checkout-form-group textarea { min-height: 80px; resize: vertical; }
.checkout-form-row { display: flex; gap: 12px; }
.checkout-form-row .checkout-form-group { flex: 1; }
.checkout-summary {
  background: var(--cream-dark); border-radius: var(--radius-sm);
  padding: 16px 20px; margin: 16px 0;
}
.checkout-summary-row {
  display: flex; justify-content: space-between;
  padding: 6px 0; font-size: 14px;
}
.checkout-summary-total {
  font-weight: 800; font-size: 20px;
  color: var(--primary-dark); padding-top: 8px;
  border-top: 2px solid var(--border);
}
.btn-submit-order {
  width: 100%; padding: 16px;
  background: linear-gradient(135deg, var(--success) 0%, #2ecc71 100%);
  color: #fff; border: none; border-radius: var(--radius-sm);
  font-size: 17px; font-weight: 700; cursor: pointer;
  font-family: inherit; margin-top: 12px;
  box-shadow: 0 4px 16px rgba(39,174,96,0.3);
  transition: all .2s;
  display: flex; align-items: center; justify-content: center; gap: 10px;
}
.btn-submit-order:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(39,174,96,0.4); }
.btn-submit-order:active { transform: scale(0.98); }
.delivery-options {
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
  margin: 8px 0 4px;
}
.delivery-option {
  padding: 10px 12px;
  border: 2px solid var(--border);
  border-radius: var(--radius-sm);
  text-align: center;
  cursor: pointer;
  transition: all .2s;
  font-size: 13px;
  font-weight: 500;
  background: var(--card-bg);
}
.delivery-option:hover { border-color: var(--primary-light); }
.delivery-option.active {
  border-color: var(--primary);
  background: rgba(156,79,150,0.06);
  color: var(--primary);
}
.delivery-option-icon { font-size: 24px; display: block; margin-bottom: 4px; }
@media (min-width: 640px) {
  .modal-overlay { align-items: center; padding: 20px; }
  .modal { border-radius: 28px; max-height: 90vh; }
  .cart-modal .modal { border-radius: 28px; max-height: 85vh; width: 520px; }
  .checkout-modal .modal { border-radius: 28px; max-height: 85vh; width: 520px; }
  .hero { padding: 80px 20px 60px; }
}
@media (max-width: 480px) {
  .grid { grid-template-columns: 1fr; }
  .projects-grid { grid-template-columns: 1fr; }
  .hero-logo { font-size: 26px; }
  .hero-subtitle { font-size: 16px; }
  .hero-stats { gap: 24px; }
  .card-img { height: 200px; }
  .calc-row { font-size: 14px; }
  .calc-row input[type="number"] { width: 60px; padding: 8px; }
  .hero-contacts { flex-direction: column; align-items: center; }
  .checkout-form-row { flex-direction: column; gap: 0; }
  .cart-footer { flex-direction: column; align-items: stretch; }
  .cart-footer-right { justify-content: stretch; }
  .cart-footer-right .btn-checkout { flex: 1; justify-content: center; }
}
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--primary-light); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--primary); }
"""

HTML_HEADER = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Кусочек счастья — Домашний кондитер Вероника</title>
<style>
{css}
</style>
</head>
<body>

<button class="cart-btn" onclick="openCart()" aria-label="Корзина">
  🛒
  <span class="cart-count" id="cartCount" style="display:none;">0</span>
</button>

<div class="hero">
  <div class="hero-content">
    <div class="hero-logo">🍰 КУСОЧЕК СЧАСТЬЯ</div>
    <div class="hero-subtitle">Домашний кондитер Вероника</div>
    <div class="hero-desc">Торты, капкейки, зефир, бенто-торт и д.р. Ручная работа с любовью. Натуральные ингредиенты, неповторимый вкус.</div>
    <div class="hero-contacts">
      <a class="hero-contact" href="tel:+79260768680">📞 8 (926) 076-86-80</a>
      <a class="hero-contact" href="https://vk.ru/v.m.homecake" target="_blank">💬 VK</a>
    </div>
    <div class="hero-stats">
      <div class="hero-stat"><div class="hero-stat-num">{cake_count}</div><div class="hero-stat-label">тортов</div></div>
      <div class="hero-stat"><div class="hero-stat-num">{project_count}</div><div class="hero-stat-label">проектов</div></div>
      <div class="hero-stat"><div class="hero-stat-num">100%</div><div class="hero-stat-label">натурально</div></div>
    </div>
  </div>
</div>

<div class="tabs-wrap">
  <div class="tabs">
    <button class="tab active" data-tab="catalog">🎂 Каталог</button>
    <button class="tab" data-tab="projects">📷 Портфолио</button>
  </div>
</div>

<div id="catalog" class="section active">
  <div class="toolbar">
    <div class="search-box">
      <svg viewBox="0 0 24 24" fill="none"><path d="M11.5 3C16.1944 3 20 6.80558 20 11.5C20 13.523 19.2933 15.381 18.1132 16.8404L21.1364 19.8636C21.4879 20.2151 21.4879 20.7849 21.1364 21.1364C20.7849 21.4879 20.2151 21.4879 19.8636 21.1364L16.8404 18.1132C15.381 19.2933 13.523 20 11.5 20C6.80558 20 3 16.1944 3 11.5C3 6.80558 6.80558 3 11.5 3ZM11.5 18.2C15.2003 18.2 18.2 15.2003 18.2 11.5C18.2 7.79969 15.2003 4.8 11.5 4.8C7.79969 4.8 4.8 7.79969 4.8 11.5C4.8 15.2003 7.79969 18.2 11.5 18.2Z" fill="currentColor"/></svg>
      <input type="text" id="searchCatalog" placeholder="Поиск по названию или описанию...">
    </div>
  </div>
  <div class="filters" id="filters">
    {filters}
  </div>
  <div class="grid" id="cakeGrid">
"""

HTML_FOOTER = """
  </div>
  <div class="empty-state" id="emptyCatalog" style="display:none;">
    <div class="empty-state-icon">🔍</div>
    <div style="font-size:18px;font-weight:600;margin-bottom:8px;">Ничего не найдено</div>
    <div style="font-size:14px;">Попробуйте другой запрос или фильтр</div>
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
    {projects}
  </div>
  <div class="empty-state" id="emptyProjects" style="display:none;">
    <div class="empty-state-icon">🔍</div>
    <div style="font-size:18px;font-weight:600;margin-bottom:8px;">Ничего не найдено</div>
  </div>
</div>

<div class="modal-overlay" id="modalOverlay" onclick="if(event.target===this)closeAllModals()">
  {modals}
</div>

<div class="modal-overlay cart-modal" id="cartOverlay" onclick="if(event.target===this)closeCart()">
  <div class="modal" id="cartModal">
    <div class="modal-header">
      <h2>🛒 Корзина</h2>
      <button class="modal-close" onclick="closeCart()">✕</button>
    </div>
    <div class="modal-body" id="cartBody" style="padding-bottom:0;">
      <div class="cart-empty" id="cartEmpty">
        <div class="cart-empty-icon">🛒</div>
        <div style="font-size:18px;font-weight:600;margin-bottom:8px;">Корзина пуста</div>
        <div style="font-size:14px;">Добавьте торты из каталога</div>
      </div>
      <div id="cartList"></div>
    </div>
    <div class="cart-footer" id="cartFooter" style="display:none;">
      <div class="cart-footer-left">
        <div class="cart-footer-label">Итого к оплате</div>
        <div class="cart-footer-total" id="cartTotal">0 ₽</div>
      </div>
      <div class="cart-footer-right">
        <button class="cart-clear" onclick="clearCart()">Очистить</button>
        <button class="btn-checkout" onclick="openCheckout()">
          📝 Оформить заказ
        </button>
      </div>
    </div>
  </div>
</div>

<!-- CHECKOUT MODAL -->
<div class="modal-overlay checkout-modal" id="checkoutOverlay" onclick="if(event.target===this)closeCheckout()">
  <div class="modal" id="checkoutModal">
    <div class="modal-header">
      <h2>📝 Оформление заказа</h2>
      <button class="modal-close" onclick="closeCheckout()">✕</button>
    </div>
    <div class="modal-body">
      <form onsubmit="submitOrder(event)">
        <div class="checkout-form-group">
          <label>Ваше имя *</label>
          <input type="text" id="checkoutName" placeholder="Иван Иванов" required>
        </div>
        <div class="checkout-form-row">
          <div class="checkout-form-group">
            <label>Телефон *</label>
            <input type="tel" id="checkoutPhone" placeholder="+7 999 123 45 67" required>
          </div>
          <div class="checkout-form-group">
            <label>Email</label>
            <input type="email" id="checkoutEmail" placeholder="ivan@mail.ru">
          </div>
        </div>
        <div class="checkout-form-group">
          <label>Способ связи</label>
          <div class="delivery-options">
            <div class="delivery-option active" data-channel="telegram">
              <span class="delivery-option-icon">📱</span>
              Telegram
            </div>
          </div>
        </div>
        <div class="checkout-form-group">
          <label>Адрес доставки</label>
          <input type="text" id="checkoutAddress" placeholder="Улица, дом, квартира">
        </div>
        <div class="checkout-form-group">
          <label>Дата и время доставки</label>
          <input type="datetime-local" id="checkoutDateTime">
        </div>
        <div class="checkout-form-group">
          <label>Комментарий к заказу</label>
          <textarea id="checkoutComment" placeholder="Особые пожелания, аллергии, поздравления..."></textarea>
        </div>

        <div class="checkout-summary" id="checkoutSummary">
          <div class="checkout-summary-row"><span>Товаров в корзине:</span><span id="checkoutItemsCount">0</span></div>
          <div class="checkout-summary-row"><span>Сумма заказа:</span><span id="checkoutTotal">0 ₽</span></div>
          <div class="checkout-summary-row checkout-summary-total"><span>Итого к оплате:</span><span id="checkoutTotalFinal">0 ₽</span></div>
        </div>

        <button type="submit" class="btn-submit-order">
          ✅ Отправить заказ
        </button>
        <div style="text-align:center;margin-top:10px;font-size:13px;color:var(--text-muted);">
          Мы свяжемся с вами в течение 15 минут
        </div>
      </form>
    </div>
  </div>
</div>

<script>
{js}
</script>

</body>
</html>
"""

JS_TEMPLATE = """
const allIds = [{cards_js}];
const CAKE_NAMES = {{{names_js}}};

// ===== TABS =====
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    tab.classList.add('active');
    document.getElementById(tab.dataset.tab).classList.add('active');
  });
});

// ===== FILTERS =====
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

// ===== PROJECTS GALLERY =====
function showProjImg(projId, idx) {
  const gallery = document.getElementById('proj-gallery-' + projId);
  if (!gallery) return;
  gallery.querySelectorAll('.proj-img').forEach((img, i) => img.classList.toggle('active', i === idx));
  gallery.querySelectorAll('.proj-thumb').forEach((t, i) => t.classList.toggle('active', i === idx));
  gallery.querySelectorAll('.proj-dot').forEach((d, i) => d.classList.toggle('active', i === idx));
}

// ===== CALCULATOR =====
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
  document.getElementById('calc-total-' + id).textContent = total.toLocaleString('ru-RU') + ' ₽';
}

// ===== CART =====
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
  if (btn) { btn.innerHTML = '✅ Добавлено!'; setTimeout(() => btn.innerHTML = '🛒 Добавить в корзину', 1500); }
}

function removeFromCart(idx) {
  const cart = getCart();
  cart.splice(idx, 1);
  saveCart(cart);
}
function clearCart() { saveCart([]); updateCartUI(); }

function updateCartUI() {
  const cart = getCart();
  const countEl = document.getElementById('cartCount');
  countEl.textContent = cart.length;
  countEl.style.display = cart.length ? 'flex' : 'none';
  const listEl = document.getElementById('cartList');
  const emptyEl = document.getElementById('cartEmpty');
  const footerEl = document.getElementById('cartFooter');
  if (!cart.length) {
    listEl.innerHTML = '';
    emptyEl.style.display = '';
    footerEl.style.display = 'none';
    return;
  }
  emptyEl.style.display = 'none';
  footerEl.style.display = 'flex';
  let totalAll = 0;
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
  document.getElementById('cartTotal').textContent = totalAll.toLocaleString('ru-RU') + ' ₽';
}

function openCart() {
  updateCartUI();
  document.getElementById('cartOverlay').classList.add('open');
  document.getElementById('cartModal').classList.add('open');
}
function closeCart() {
  document.getElementById('cartOverlay').classList.remove('open');
  document.getElementById('cartModal').classList.remove('open');
}

// ===== CHECKOUT =====
function openCheckout() {
  const cart = getCart();
  if (!cart.length) {
    alert('Корзина пуста! Добавьте торты перед оформлением.');
    return;
  }
  
  const total = cart.reduce((sum, item) => sum + item.total, 0);
  document.getElementById('checkoutItemsCount').textContent = cart.length;
  document.getElementById('checkoutTotal').textContent = total.toLocaleString('ru-RU') + ' ₽';
  document.getElementById('checkoutTotalFinal').textContent = total.toLocaleString('ru-RU') + ' ₽';
  
  const now = new Date();
  now.setDate(now.getDate() + 1);
  const iso = now.toISOString().slice(0, 16);
  document.getElementById('checkoutDateTime').value = iso;
  
  document.getElementById('checkoutOverlay').classList.add('open');
  document.getElementById('checkoutModal').classList.add('open');
}
function closeCheckout() {
  document.getElementById('checkoutOverlay').classList.remove('open');
  document.getElementById('checkoutModal').classList.remove('open');
}

function submitOrder(e) {
  e.preventDefault();
  
  const name = document.getElementById('checkoutName').value.trim();
  const phone = document.getElementById('checkoutPhone').value.trim();
  const email = document.getElementById('checkoutEmail').value.trim();
  const address = document.getElementById('checkoutAddress').value.trim();
  const dateTime = document.getElementById('checkoutDateTime').value;
  const comment = document.getElementById('checkoutComment').value.trim();
  
  if (!name) {
    alert('Пожалуйста, заполните поле "Ваше имя"');
    document.getElementById('checkoutName').focus();
    return;
  }
  if (!phone) {
    alert('Пожалуйста, заполните поле "Телефон"');
    document.getElementById('checkoutPhone').focus();
    return;
  }
  
  const cart = getCart();
  const total = cart.reduce((sum, item) => sum + item.total, 0);
  
  let orderText = '🍰 НОВЫЙ ЗАКАЗ!\\n\\n';
  orderText += '👤 Имя: ' + name + '\\n';
  orderText += '📞 Телефон: ' + phone + '\\n';
  if (email) orderText += '📧 Email: ' + email + '\\n';
  orderText += '📱 Способ связи: Telegram\\n';
  if (address) orderText += '📍 Адрес: ' + address + '\\n';
  if (dateTime) {
    const d = new Date(dateTime);
    orderText += '📅 Дата/время: ' + d.toLocaleString('ru-RU') + '\\n';
  }
  if (comment) orderText += '📝 Комментарий: ' + comment + '\\n';
  
  orderText += '\\n📦 СОСТАВ ЗАКАЗА:\\n';
  cart.forEach((item, i) => {
    orderText += (i+1) + '. ' + item.name + ' — ' + item.total.toLocaleString('ru-RU') + ' ₽\\n';
    let details = [];
    if (item.weight !== 1) details.push(item.weight + ' кг');
    if (item.pryanik) details.push('Пряники: ' + item.pryanik);
    if (item.ledenec) details.push('Леденцы: ' + item.ledenec);
    if (item.shar) details.push('Шары: ' + item.shar);
    if (item.topper) details.push('Топперы: ' + item.topper);
    if (item.figura) details.push('Фигуры: ' + item.figura);
    if (item.bezhe) details.push('Безе: ' + item.bezhe);
    if (item.yagodyWeight) details.push('Ягоды: ' + item.yagodyWeight + ' г');
    if (details.length) orderText += '   — ' + details.join(', ') + '\\n';
  });
  orderText += '\\n💰 ИТОГО: ' + total.toLocaleString('ru-RU') + ' ₽\\n';
  
  // ===== ОТПРАВКА В TELEGRAM =====
  const token = '8747408808:AAEBAOnLO6Qe3gUAU6pIoLqvbR0blyxjPdg';
  const chatId = '1407590354';
  const url = 'https://api.telegram.org/bot' + token + '/sendMessage';
  
  console.log('📤 Отправка заказа в Telegram...');
  
  fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      chat_id: chatId,
      text: orderText,
      parse_mode: 'HTML'
    })
  })
  .then(response => response.json())
  .then(data => {
    console.log('📥 Ответ:', data);
    if (data.ok) {
      console.log('✅ Заказ отправлен!');
    } else {
      console.log('❌ Ошибка:', data.description);
      copyToClipboard(orderText);
    }
  })
  .catch(err => {
    console.log('❌ Ошибка:', err);
    copyToClipboard(orderText);
  });
  
  function copyToClipboard(text) {
    try {
      navigator.clipboard.writeText(text);
      alert('✅ Заказ скопирован в буфер обмена!\\n\\nВставьте его в Telegram вручную.');
    } catch(e) {
      alert('⚠️ ' + text);
    }
  }
  
  alert('✅ Заказ оформлен!\\n\\nМы свяжемся с вами в течение 15 минут.');
  
  clearCart();
  closeCheckout();
  closeCart();
}

// ===== REVIEWS =====
function getReviews(id) {
  try { const r = localStorage.getItem('cake_reviews_' + id); return r ? JSON.parse(r) : []; }
  catch(e) { return []; }
}
function saveReviews(id, list) { localStorage.setItem('cake_reviews_' + id, JSON.stringify(list)); }
function fmtDate(d) { return new Date(d).toLocaleDateString('ru-RU'); }

function renderReviews(id) {
  const list = getReviews(id);
  const el = document.getElementById('reviews-' + id);
  if (!list.length) { el.innerHTML = '<div style="font-size:14px;color:var(--text-muted);padding:8px 0;">Пока нет отзывов. Будьте первым!</div>'; return; }
  el.innerHTML = list.map(r => '<div class="review-item"><div class="review-header"><span class="review-author">' + r.name + '</span><span class="review-date">' + fmtDate(r.date) + '</span></div><div class="review-text">' + r.text + '</div></div>').join('');
}

function openModal(id) {
  document.querySelectorAll('.modal').forEach(m => m.classList.remove('open'));
  document.getElementById('modal-' + id).classList.add('open');
  document.getElementById('modalOverlay').classList.add('open');
  renderReviews(id);
  recalc(id);
}
function closeModal(id) {
  document.getElementById('modal-' + id).classList.remove('open');
  document.getElementById('modalOverlay').classList.remove('open');
}
function closeAllModals() {
  document.querySelectorAll('.modal').forEach(m => m.classList.remove('open'));
  document.getElementById('modalOverlay').classList.remove('open');
  document.getElementById('cartOverlay').classList.remove('open');
  document.getElementById('checkoutOverlay').classList.remove('open');
}

function submitReview(id) {
  const name = (document.getElementById('name-' + id).value || 'Гость').trim();
  const text = document.getElementById('text-' + id).value.trim();
  if (!text) return;
  const list = getReviews(id);
  list.unshift({name: name, text: text, date: Date.now()});
  saveReviews(id, list);
  renderReviews(id);
  document.getElementById('text-' + id).value = '';
}

updateCartUI();
"""

def build():
    images = find_images()
    recipes = find_recipes()
    prices = find_prices()
    projects = find_projects()
    all_slugs = set(images.keys()) | set(recipes.keys()) | set(prices.keys())
    print("\n[КАТАЛОГ] Найдено тортов:", len(all_slugs))
    print("[ПРОЕКТЫ] Найдено проектов:", len(projects))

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
        short = short[:120] + "…" if len(short) > 120 else short
        cakes.append({"id": slug, "title": title.title(), "category": category, "short": short, "text": full_text, "img": img, "price_kg": price_kg, "decor": decor})

    filters_html = '<button class="filter-chip active" data-cat="all">Все торты</button>'
    for cat in sorted(all_categories):
        safe_cat = html_mod.escape(slugify(cat))
        filters_html += '<button class="filter-chip" data-cat="' + safe_cat + '">' + html_mod.escape(cat) + '</button>'

    cards_html = []
    modals_html = []
    cake_names_js = []
    all_ids_js = []

    for c in cakes:
        safe_title = html_mod.escape(c["title"])
        safe_id = html_mod.escape(c["id"])
        safe_cat = html_mod.escape(slugify(c["category"]))
        safe_cat_display = html_mod.escape(c["category"])

        cake_names_js.append("'" + safe_id + "':'" + safe_title + "'")
        all_ids_js.append("'" + safe_id + "'")

        if c["img"]:
            img_block = '<img src="' + IMAGES_DIR + '/' + html_mod.escape(c["img"]) + '" alt="' + safe_title + '">'
        else:
            img_block = '<svg viewBox="0 0 400 300" style="width:100%;height:100%;"><rect width="400" height="300" fill="#f8e8f0"/><text x="50%" y="50%" text-anchor="middle" dy=".3em" font-size="32" fill="#9C4F96">🍰</text><text x="50%" y="62%" text-anchor="middle" font-size="14" fill="#9C4F96">' + safe_title + '</text></svg>'

        price_val = html_mod.escape(c["price_kg"] if c["price_kg"] else '2000 ₽/кг')

        cards_html.append(
            '    <div class="card cake-card" data-cat="' + safe_cat + '" onclick="openModal(\'' + safe_id + '\')">\n' +
            '      <div class="card-img">\n' +
            '        <div class="card-badge">' + safe_cat_display + '</div>\n' +
            '        <div class="price-badge">' + price_val + '</div>\n' +
            '        ' + img_block + '\n' +
            '      </div>\n' +
            '      <div class="card-body">\n' +
            '        <div class="card-title">' + safe_title + '</div>\n' +
            '        <div class="card-desc">' + html_mod.escape(c["short"] or "Нет описания") + '</div>\n' +
            '        <div class="card-footer">\n' +
            '          <span class="card-btn">Подробнее →</span>\n' +
            '          <span style="font-size:13px;color:var(--text-muted);font-weight:500;">от ' + price_val + '</span>\n' +
            '        </div>\n' +
            '      </div>\n' +
            '    </div>'
        )

        price_block = ""
        if c["price_kg"] or c["decor"]:
            price_block = '<div class="price-block">'
            if c["price_kg"]:
                price_block += '<div class="price-row"><span>💰 Цена за кг</span><span class="price-val">' + html_mod.escape(c["price_kg"]) + '</span></div>'
            if c["decor"]:
                price_block += '<div class="price-row"><span>🎀 Украшения</span><span class="price-val">' + html_mod.escape(c["decor"]) + '</span></div>'
            price_block += '</div>'

        formatted_text = html_mod.escape(c["text"]).replace("\n", "<br>")

        calc_block = (
            '<div class="calc-wrap">\n' +
            '        <div class="calc-title">🧮 Расчёт стоимости</div>\n' +
            '        <div class="calc-row"><label>Вес торта, кг</label><input type="number" id="calc-weight-' + safe_id + '" value="1" min="0.5" step="0.1" oninput="recalc(\'' + safe_id + '\')"></div>\n' +
            '        <div style="text-align:right;font-size:13px;color:var(--text-muted);margin-bottom:14px;">2000 ₽/кг</div>\n' +
            '        <div style="font-size:14px;font-weight:700;margin-bottom:12px;color:var(--text-muted);">Украшения</div>\n' +
            '        <div class="calc-row"><label>Пряник <span class="calc-hint">от 400 ₽</span></label><input type="number" id="calc-pryanik-' + safe_id + '" value="0" min="0" oninput="recalc(\'' + safe_id + '\')"></div>\n' +
            '        <div class="calc-row"><label>Леденцы <span class="calc-hint">от 350 ₽</span></label><input type="number" id="calc-ledenec-' + safe_id + '" value="0" min="0" oninput="recalc(\'' + safe_id + '\')"></div>\n' +
            '        <div class="calc-row"><label>Шоколадные шары <span class="calc-hint">от 450 ₽</span></label><input type="number" id="calc-shar-' + safe_id + '" value="0" min="0" oninput="recalc(\'' + safe_id + '\')"></div>\n' +
            '        <div class="calc-row"><label>Ягоды <span class="calc-hint">г × цена/100г</span></label><div class="calc-berries"><input type="number" id="calc-yagody-price-' + safe_id + '" value="150" min="0" placeholder="₽" oninput="recalc(\'' + safe_id + '\')"><input type="number" id="calc-yagody-' + safe_id + '" value="0" min="0" placeholder="г" oninput="recalc(\'' + safe_id + '\')"></div></div>\n' +
            '        <div class="calc-row"><label>Топперы <span class="calc-hint">от 250 ₽</span></label><input type="number" id="calc-topper-' + safe_id + '" value="0" min="0" oninput="recalc(\'' + safe_id + '\')"></div>\n' +
            '        <div class="calc-row"><label>Шоколадные фигуры <span class="calc-hint">от 450 ₽</span></label><input type="number" id="calc-figura-' + safe_id + '" value="0" min="0" oninput="recalc(\'' + safe_id + '\')"></div>\n' +
            '        <div class="calc-row"><label>Безе на палочке <span class="calc-hint">от 120 ₽</span></label><input type="number" id="calc-bezhe-' + safe_id + '" value="0" min="0" oninput="recalc(\'' + safe_id + '\')"></div>\n' +
            '        <div class="calc-total-line"><span class="calc-total-label">Итого:</span><span class="calc-total-val" id="calc-total-' + safe_id + '">2000 ₽</span></div>\n' +
            '      </div>\n' +
            '      <button class="btn-cart" onclick="addToCart(\'' + safe_id + '\')">🛒 Добавить в корзину</button>'
        )

        modals_html.append(
            '  <div class="modal cake-modal" id="modal-' + safe_id + '">\n' +
            '    <div class="modal-header"><h2>' + safe_title + '</h2><button class="modal-close" onclick="closeModal(\'' + safe_id + '\')">✕</button></div>\n' +
            '    <div class="modal-img"><div class="price-badge">' + price_val + '</div>' + img_block + '</div>\n' +
            '    <div class="modal-body">\n' +
            '      ' + price_block + '\n' +
            '      <div class="description">' + (formatted_text or '<p style="color:var(--text-muted)">Нет описания</p>') + '</div>\n' +
            '      ' + calc_block + '\n' +
            '      <div class="section-title">⭐ Отзывы</div>\n' +
            '      <div class="reviews" id="reviews-' + safe_id + '"><div style="font-size:14px;color:var(--text-muted);padding:8px 0;">Пока нет отзывов. Будьте первым!</div></div>\n' +
            '      <div class="review-form">\n' +
            '        <input type="text" id="name-' + safe_id + '" placeholder="Ваше имя">\n' +
            '        <textarea id="text-' + safe_id + '" placeholder="Поделитесь впечатлениями..."></textarea>\n' +
            '        <button class="btn-primary" onclick="submitReview(\'' + safe_id + '\')">✨ Оставить отзыв</button>\n' +
            '      </div>\n' +
            '    </div>\n' +
            '  </div>'
        )

    projects_html = []
    for p in projects:
        safe_id = html_mod.escape(p["id"])
        safe_title = html_mod.escape(p["title"])
        gallery = []
        for i, img_path in enumerate(p["imgs"]):
            active = " active" if i == 0 else ""
            gallery.append('<img src="' + html_mod.escape(img_path) + '" class="proj-img' + active + '" data-idx="' + str(i) + '">')
        thumbs = []
        for i, img_path in enumerate(p["imgs"]):
            active = " active" if i == 0 else ""
            thumbs.append('<img src="' + html_mod.escape(img_path) + '" class="proj-thumb' + active + '" onclick="showProjImg(\'' + safe_id + '\', ' + str(i) + ')">')
        dots = []
        for i in range(len(p["imgs"])):
            active = " active" if i == 0 else ""
            dots.append('<span class="proj-dot' + active + '" onclick="showProjImg(\'' + safe_id + '\', ' + str(i) + ')"></span>')

        projects_html.append(
            '    <div class="project-card">\n' +
            '      <div class="proj-gallery" id="proj-gallery-' + safe_id + '">\n' +
            '        <div class="proj-main">' + "\n        ".join(gallery) + '</div>\n' +
            '        <div class="proj-thumbs">' + "\n        ".join(thumbs) + '</div>\n' +
            '        <div class="proj-dots">' + "\n        ".join(dots) + '</div>\n' +
            '      </div>\n' +
            '      <div class="proj-body">\n' +
            '        <h3>' + safe_title + '</h3>\n' +
            '        <p>' + html_mod.escape(p["desc"]).replace("\n", "<br>") + '</p>\n' +
            '      </div>\n' +
            '    </div>'
        )

    if not projects_html:
        projects_html.append(
            '    <div class="empty-state" style="grid-column:1/-1;">\n' +
            '      <div class="empty-state-icon">📷</div>\n' +
            '      <div style="font-size:18px;font-weight:600;margin-bottom:8px;">Пока нет проектов</div>\n' +
            '      <div style="font-size:14px;">Добавьте папку в projects/ с фото и desc.txt</div>\n' +
            '    </div>'
        )

    cards_js = ",".join(all_ids_js)
    names_js = ",".join(cake_names_js)

    html = HTML_HEADER.replace("{css}", CSS)
    html = html.replace("{cake_count}", str(len(cakes)))
    html = html.replace("{project_count}", str(len(projects)))
    html = html.replace("{filters}", filters_html)

    html += "\n".join(cards_html)

    js = JS_TEMPLATE.replace("{cards_js}", cards_js)
    js = js.replace("{{{names_js}}}", "{" + names_js + "}")

    footer = HTML_FOOTER.replace("{projects}", "\n".join(projects_html))
    footer = footer.replace("{modals}", "\n".join(modals_html))
    footer = footer.replace("{js}", js)

    html += footer

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html)

    print("\n" + "=" * 60)
    print("✅ ГОТОВО!")
    print("Каталог: %d тортов, Проекты: %d" % (len(cakes), len(projects)))
    print("Категории: " + ", ".join(sorted(all_categories)))
    print("Файл: %s (%d байт)" % (os.path.abspath(OUTPUT), os.path.getsize(OUTPUT)))
    print("=" * 60)
    print("\n📱 Telegram бот: @kuso4ek_bot")
    print("   Заказы будут приходить в Telegram!")

if __name__ == "__main__":
    build()
    input("\nНажмите Enter для выхода...")