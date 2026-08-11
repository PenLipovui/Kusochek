#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор сайта для кондитера.
Кладите фото в images/ (jpg, jpeg, png, webp, gif, svg)
Кладите описания в recipes/ (.txt) с тем же именем файла
Запустите: python generate.py
"""

import os
import re
import html

script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
print("=" * 60)
print("РАБОЧАЯ ПАПКА:", os.getcwd())
print("=" * 60)

IMAGES_DIR = "images"
RECIPES_DIR = "recipes"
OUTPUT = "index.html"
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg")

def slugify(name):
    return re.sub(r"[^\w]", "", name.lower())

def find_images():
    result = {}
    if not os.path.isdir(IMAGES_DIR):
        print(f"\n[!] ПАПКА '{IMAGES_DIR}/' НЕ НАЙДЕНА!")
        return result
    files = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(IMAGE_EXTS)]
    print(f"\n[OK] Папка '{IMAGES_DIR}/' найдена. Фото: {len(files)}")
    for f in files:
        print(f"       → {f}")
        name = os.path.splitext(f)[0]
        result[slugify(name)] = f
    return result

def find_recipes():
    result = {}
    if not os.path.isdir(RECIPES_DIR):
        print(f"\n[!] ПАПКА '{RECIPES_DIR}/' НЕ НАЙДЕНА!")
        return result
    files = [f for f in os.listdir(RECIPES_DIR) if f.lower().endswith(".txt")]
    print(f"\n[OK] Папка '{RECIPES_DIR}/' найдена. Описания: {len(files)}")
    for f in files:
        path = os.path.join(RECIPES_DIR, f)
        try:
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
        except Exception as e:
            print(f"     [!] Ошибка чтения {f}: {e}")
            continue
        print(f"       → {f} ({len(content)} символов)")
        name = os.path.splitext(f)[0]
        result[slugify(name)] = (f, content)
    return result

def build():
    images = find_images()
    recipes = find_recipes()
    all_slugs = set(images.keys()) | set(recipes.keys())

    print("\n" + "=" * 60)
    print("СОПОСТАВЛЕНИЕ:")
    print("=" * 60)
    if not all_slugs:
        print("[!] Ничего не найдено! Положите файлы в папки images/ и recipes/")
        print("    Имена должны совпадать (например: napoleon.jpg и napoleon.txt)")
        return

    for slug in sorted(all_slugs):
        img = images.get(slug)
        rec = recipes.get(slug)
        img_name = img if img else "— (нет фото)"
        rec_name = rec[0] if rec else "— (нет описания)"
        status = "✓" if (img and rec) else ("~ фото" if img else "~ описание")
        print(f"  {status} '{slug}': фото={img_name}, описание={rec_name}")

    cakes = []
    for slug in sorted(all_slugs):
        img = images.get(slug)
        rec = recipes.get(slug)
        if rec:
            title = os.path.splitext(rec[0])[0].replace("_", " ").replace("-", " ")
            full_text = rec[1]
        else:
            title = os.path.splitext(img)[0].replace("_", " ").replace("-", " ") if img else slug
            full_text = ""

        # Краткое описание для карточки — первые 150 символов
        short = full_text.replace('\n', ' ').strip()
        short = short[:150] + "..." if len(short) > 150 else short

        hue = hash(title) % 360
        color = "linear-gradient(135deg, hsl(%d, 60%%, 75%%) 0%%, hsl(%d, 50%%, 55%%) 100%%)" % (hue, hue)

        cakes.append({
            "id": slug,
            "title": title.title(),
            "short": short,
            "text": full_text,
            "img": img,
            "color": color,
        })

    cards_html = []
    modals_html = []

    for c in cakes:
        safe_title = html.escape(c["title"])
        safe_id = html.escape(c["id"])

        if c["img"]:
            img_block = '<img src="%s/%s" alt="%s" style="width:100%%;height:100%%;object-fit:cover;display:block;">' % (IMAGES_DIR, html.escape(c["img"]), safe_title)
        else:
            img_block = '<div style="width:100%%;height:100%%;display:flex;align-items:center;justify-content:center;background:%s;color:#fff;font-size:18px;font-weight:600;text-align:center;padding:16px;">%s</div>' % (c["color"], safe_title)

        cards_html.append(
            '<div class="card" onclick="openModal(\'%s\')">\n'
            '      <div class="card-img">%s</div>\n'
            '      <div class="card-body">\n'
            '        <div class="card-title">%s</div>\n'
            '        <div class="card-desc">%s</div>\n'
            '      </div>\n'
            '    </div>' % (safe_id, img_block, safe_title, html.escape(c["short"] or "Нет описания"))
        )

        # Описание с сохранением переносов строк
        formatted_text = html.escape(c["text"]).replace('\n', '<br>')

        modals_html.append(
            '<div class="modal" id="modal-%s">\n'
            '    <div class="modal-header">\n'
            '      <h2>%s</h2>\n'
            '      <button class="modal-close" onclick="closeModal(\'%s\')" aria-label="Закрыть">✕</button>\n'
            '    </div>\n'
            '    <div class="modal-img">%s</div>\n'
            '    <div class="modal-body">\n'
            '      <div class="description">%s</div>\n'
            '      <div class="section-title">Отзывы</div>\n'
            '      <div class="reviews" id="reviews-%s"><div style="font-size:14px;color:#888;padding:8px 0;">Пока нет отзывов. Будьте первым!</div></div>\n'
            '      <div class="review-form">\n'
            '        <input type="text" id="name-%s" placeholder="Ваше имя">\n'
            '        <textarea id="text-%s" placeholder="Поделитесь впечатлениями..."></textarea>\n'
            '        <button class="btn-primary" onclick="submitReview(\'%s\')">Оставить отзыв</button>\n'
            '      </div>\n'
            '    </div>\n'
            '  </div>' % (
                safe_id, safe_title, safe_id, img_block,
                formatted_text or '<p style="color:#888">Нет описания</p>',
                safe_id, safe_id, safe_id, safe_id
            )
        )

    cards_js = ",".join("'%s'" % html.escape(c["id"]) for c in cakes)

    html_template = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Кондитерская «Сладкая ложка»</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif;
    background: #fafafa; color: #111; padding: 16px; max-width: 960px; margin: 0 auto;
  }
  .header { text-align: center; margin-bottom: 24px; }
  .header h1 { font-size: 28px; font-weight: 600; margin-bottom: 6px; }
  .header p { font-size: 15px; color: #666; }
  .toolbar { display: flex; gap: 12px; margin-bottom: 20px; flex-wrap: wrap; align-items: center; }
  .search-box { flex: 1; min-width: 200px; position: relative; }
  .search-box input {
    width: 100%; padding: 10px 12px 10px 36px; border: 1px solid #ddd; border-radius: 10px;
    font-size: 15px; background: #fff; outline: none;
  }
  .search-box input:focus { border-color: #111; }
  .search-box svg {
    position: absolute; left: 10px; top: 50%; transform: translateY(-50%);
    width: 18px; height: 18px; color: #999; pointer-events: none;
  }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }
  .card {
    border: 1px solid #e5e5e5; border-radius: 12px; overflow: hidden; cursor: pointer;
    background: #fff; transition: transform .15s, box-shadow .15s;
  }
  .card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
  .card-img { height: 180px; overflow: hidden; }
  .card-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .card-body { padding: 14px 16px; }
  .card-title { font-size: 17px; font-weight: 600; margin-bottom: 6px; }
  .card-desc { font-size: 14px; color: #555; line-height: 1.5; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
  .modal-overlay {
    position: fixed; inset: 0; background: rgba(0,0,0,0.5);
    display: none; align-items: center; justify-content: center;
    padding: 20px; z-index: 100;
  }
  .modal-overlay.open { display: flex; }
  .modal {
    background: #fff; border-radius: 12px; max-width: 640px; width: 100%;
    max-height: 90vh; overflow-y: auto; display: none;
    border: 1px solid #e5e5e5;
  }
  .modal.open { display: block; }
  .modal-header {
    padding: 20px 24px 0; display: flex; justify-content: space-between; align-items: flex-start;
  }
  .modal-header h2 { font-size: 22px; font-weight: 600; margin-right: 12px; }
  .modal-close {
    background: none; border: none; cursor: pointer; color: #888;
    font-size: 20px; padding: 4px; border-radius: 8px; line-height: 1;
  }
  .modal-close:hover { background: #f0f0f0; }
  .modal-img { height: 220px; margin: 16px 24px; border-radius: 10px; overflow: hidden; }
  .modal-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .modal-body { padding: 0 24px 20px; }
  .section-title { font-size: 15px; font-weight: 600; margin: 20px 0 10px; }
  .description {
    font-size: 14px; line-height: 1.7; color: #444;
    margin-bottom: 16px;
  }
  .description strong, .description b {
    color: #111; font-weight: 600;
  }
  .review-item { padding: 12px 0; border-bottom: 1px solid #eee; }
  .review-item:last-child { border-bottom: none; }
  .review-header { display: flex; justify-content: space-between; margin-bottom: 4px; }
  .review-author { font-size: 14px; font-weight: 600; }
  .review-date { font-size: 12px; color: #aaa; }
  .review-text { font-size: 14px; color: #555; line-height: 1.5; }
  .review-form { margin-top: 16px; padding-top: 16px; border-top: 1px solid #eee; }
  .review-form input, .review-form textarea {
    width: 100%; padding: 10px 12px; border: 1px solid #ddd; border-radius: 10px;
    font-size: 14px; margin-bottom: 10px; background: #fff; font-family: inherit; outline: none;
  }
  .review-form textarea { min-height: 80px; resize: vertical; }
  .btn-primary {
    padding: 10px 20px; background: #111; color: #fff; border: none;
    border-radius: 10px; font-size: 14px; font-weight: 600; cursor: pointer; font-family: inherit;
  }
  .btn-primary:hover { opacity: 0.85; }
  .empty-state { text-align: center; padding: 48px 20px; color: #888; grid-column: 1 / -1; }
  @media (prefers-color-scheme: dark) {
    body { background: #111; color: #eee; }
    .card, .modal { background: #1a1a1a; border-color: #333; }
    .search-box input, .review-form input, .review-form textarea { background: #222; color: #eee; border-color: #444; }
    .description, .review-text { color: #bbb; }
    .card-desc { color: #aaa; }
    .review-date { color: #888; }
    .review-item, .review-form { border-color: #333; }
    .modal-close:hover { background: #333; }
    .btn-primary { background: #eee; color: #111; }
  }
</style>
</head>
<body>

<div class="header">
  <h1>Кондитерская «Сладкая ложка»</h1>
  <p>Каталог тортов с описаниями и отзывами</p>
</div>

<div class="toolbar">
  <div class="search-box">
    <svg viewBox="0 0 24 24" fill="none"><path d="M11.5 3C16.1944 3 20 6.80558 20 11.5C20 13.523 19.2933 15.381 18.1132 16.8404L21.1364 19.8636C21.4879 20.2151 21.4879 20.7849 21.1364 21.1364C20.7849 21.4879 20.2151 21.4879 19.8636 21.1364L16.8404 18.1132C15.381 19.2933 13.523 20 11.5 20C6.80558 20 3 16.1944 3 11.5C3 6.80558 6.80558 3 11.5 3ZM11.5 18.2C15.2003 18.2 18.2 15.2003 18.2 11.5C18.2 7.79969 15.2003 4.8 11.5 4.8C7.79969 4.8 4.8 7.79969 4.8 11.5C4.8 15.2003 7.79969 18.2 11.5 18.2Z" fill="currentColor"/></svg>
    <input type="text" id="searchInput" placeholder="Поиск по названию или описанию...">
  </div>
</div>

<div class="grid" id="cakeGrid">
  """ + "\n  ".join(cards_html) + """
</div>

<div class="empty-state" id="emptyState" style="display:none;">
  <div>Ничего не найдено</div>
  <div style="font-size:13px;margin-top:4px;">Попробуйте изменить запрос</div>
</div>

<div class="modal-overlay" id="modalOverlay" onclick="if(event.target===this)closeAllModals()">
  """ + "\n  ".join(modals_html) + """
</div>

<script>
const allIds = [""" + cards_js + """];
let currentSearch = '';

function getReviews(id) {
  try { const r = localStorage.getItem('cake_reviews_' + id); return r ? JSON.parse(r) : []; }
  catch(e) { return []; }
}
function saveReviews(id, list) { localStorage.setItem('cake_reviews_' + id, JSON.stringify(list)); }
function fmtDate(d) { return new Date(d).toLocaleDateString('ru-RU'); }

function renderReviews(id) {
  const list = getReviews(id);
  const el = document.getElementById('reviews-' + id);
  if (!list.length) { el.innerHTML = '<div style="font-size:14px;color:#888;padding:8px 0;">Пока нет отзывов. Будьте первым!</div>'; return; }
  el.innerHTML = list.map(r => '<div class="review-item"><div class="review-header"><span class="review-author">' + r.name + '</span><span class="review-date">' + fmtDate(r.date) + '</span></div><div class="review-text">' + r.text + '</div></div>').join('');
}

function openModal(id) {
  document.querySelectorAll('.modal').forEach(m => m.classList.remove('open'));
  document.getElementById('modal-' + id).classList.add('open');
  document.getElementById('modalOverlay').classList.add('open');
  renderReviews(id);
}
function closeModal(id) {
  document.getElementById('modal-' + id).classList.remove('open');
  document.getElementById('modalOverlay').classList.remove('open');
}
function closeAllModals() {
  document.querySelectorAll('.modal').forEach(m => m.classList.remove('open'));
  document.getElementById('modalOverlay').classList.remove('open');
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

document.getElementById('searchInput').addEventListener('input', (e) => {
  currentSearch = e.target.value.toLowerCase();
  let visible = 0;
  document.querySelectorAll('.card').forEach(card => {
    const txt = card.innerText.toLowerCase();
    const show = !currentSearch || txt.includes(currentSearch);
    card.style.display = show ? '' : 'none';
    if (show) visible++;
  });
  document.getElementById('emptyState').style.display = visible ? 'none' : '';
});
</script>

</body>
</html>"""

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(html_template)

    print("\n" + "=" * 60)
    print("ГОТОВО! Создано карточек: %d" % len(cakes))
    print("Файл: %s (%d байт)" % (os.path.abspath(OUTPUT), os.path.getsize(OUTPUT)))
    print("=" * 60)

if __name__ == "__main__":
    build()
    input("\nНажмите Enter для выхода...")
