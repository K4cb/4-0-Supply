import html
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(os.path.dirname(BASE), "site.html")
SITE_URL = "https://thirdeyesupplyla.com/"
TELEGRAM_URL = "https://t.me/kqvzr"
INSTAGRAM_URL = "https://instagram.com/impulsemodzz"
HEADER_INTRO = "We got what you need! Giving you the best smoke and more. • 4$0 Supply est. 2026. • 5 years in the game 😎✌️"
SHIPPING_NOTE = "Prices do not include shipping. Shipping varies from $5–$20."

PULSE_X_FLAVORS = (
    "Banana Taffy Freeze, Blue Rancher, Blue Razz Ice, Grapefruit Refresher, Miami Mint, "
    "Orange Fcuking Fab, Raspberry Peach Lime, Sour Apple Ice, Sour Fcuking Fab, Sour Mango Pineapple, "
    "Strawberry B-Pop (Strawberry B Burst), Watermelon Ice, Blackberry B Burst, Lemon Heads, "
    "Lime Berry Orange, Cool Mint, White Peach Raspberry, Blackberry Blueberry, Strawberry Colada, "
    "Sour Straws, Strawberry Watermelon, ATL Mint (Meteor Edition), Orange Dragon (Meteor Edition), "
    "Pink &amp; Blue (Meteor Edition), Strawberry Kiwi Ice (Meteor Edition), CreamyMintz (Christmas Edition), "
    "PepperMintz (Christmas Edition), Cola Slush, Grape Slush, Orange Slush, Peach Perfect Slush, "
    "Wild Cherry Slush (Slush Edition), Blueberry Jam, Orange Jam, Peach Jam, Raspberry Jam, Strawberry Jam (Jam Edition), "
    "Dualicious, Pear Of Thieves, Orange Mint, Pink Berry Lemonade, Strawberry Dragon, "
    "Strawberry B Burst 0% NIC, Sour Fcuking Fab 0% NIC, Miami Mint 0% NIC, Blue Rancher 0% NIC, Sour Apple Ice 0% NIC"
)

PULSE_15K_FLAVORS = (
    "B Burst (Blow Pop), California Cherry, Fcuking Fab, Juicy Peach Ice, Meta Moon, Miami Mint, "
    "Pink Lemonade, Sour Apple Ice, Strawberry Banana, Strawberry Mango, Tropical Rainbow Blast, "
    "White Gummy Ice, Black Cherry, Blue Mint, Cherry Bomb, Dragon Melon, Grape Blow Pop, Mexico Mango, "
    "Crazy Melon, Berry Bliss, Watermelon Ice, Omg B-Burst, Grape Lemon, Blueberry Watermelon, "
    "Orange Creamsicle, Sour Apple Blow Pop, Blue Razz Ice, Frozen Watermelon, Frozen Blackberry Fab, "
    "Frozen Pina Colada, Frozen Strawberry, Frozen Cherry Apple, Frozen White Grape (Frozen Edition), "
    "Sour Blue Dust, Sour Cranapple, Sour Gush, Sour Strawberry, Sour Watermelon Drop (Sour Edition), "
    "Spooky Vanilla, Haunted Blueberry (Halloween Edition), Cool Mint (Planet Edition), IceyMintz, "
    "CreamyMintz, StoneMintz, Peppermintz, Black Mintz (Mintz Edition), Drop Sour Savers, Orange Mint Savers, "
    "Pineapple Savers, Wild Berry Savers, Strawberry Savers (Savers Edition), Strawberry Kiwi, "
    "Raspberry Watermelon, Peach Lemonade, Punch, Banana Ice (Thermal Edition), Tobacco, "
    "Fcuking Fab 0% NIC, Miami Mint 0% NIC, Strawberry B Burst 0% NIC, Watermelon Ice 0% NIC, Blue Razz Ice 0% NIC"
)

EXTRA_PRODUCTS = [
    {
        "is_new": True,
        "category": "disposable",
        "title": "Geek Bar Pulse X 25K",
        "description": (
            "GEEK BAR PULSE X DISPOSABLE — ~25,000 puffs (Regular Mode) / ~15,000 puffs (Pulse Mode). "
            "18ml e-liquid | 5% nicotine (50mg) | 820mAh USB-C rechargeable | Dual Mesh Coil | 3D curved screen.<br><br>"
            f"<strong>Available flavors:</strong><br>{PULSE_X_FLAVORS}<br><br>✅ AUTHENTIC ✅"
        ),
        "price": "1 for $20<br>10+ for $18 each<br>25+ for $16 each<br>50+ for $14.5 each<br>100+ for $13.5 each",
        "media": "",
        "remote_media": "",
        "remote_image": "",
        "image": "frames/geek-pulse-x.png",
    },
    {
        "is_new": True,
        "category": "disposable",
        "title": "Geek Bar Pulse 15K",
        "description": (
            "GEEK BAR PULSE DISPOSABLE — ~15,000 puffs (Regular Mode) / ~7,500 puffs (Pulse Mode). "
            "16ml e-liquid | 5% nicotine (50mg) | 650mAh USB-C rechargeable | Dual Mesh Coil | Large display screen.<br><br>"
            f"<strong>Available flavors:</strong><br>{PULSE_15K_FLAVORS}<br><br>✅ AUTHENTIC ✅"
        ),
        "price": "1 for $18<br>10+ for $16 each<br>25+ for $14.5 each<br>50+ for $13 each<br>100+ for $12 each",
        "media": "",
        "remote_media": "",
        "remote_image": "",
        "image": "frames/geek-pulse-15k.webp",
    },
]

CATEGORY_LABELS = {
    "flower": "Flower",
    "disposable": "Disposables",
    "wax": "Wax",
    "gummies": "Gummies",
    "mushrooms": "Mushrooms",
    "prerolls": "Prerolls",
    "other": "Other",
}

PRODUCT_PATTERN = re.compile(
    r'<div class="(product-card[^"]*)" '
    r'data-category="([^"]*)" '
    r'data-title="([^"]*)" '
    r'data-description="([^"]*)" '
    r'data-price="([^"]*)" '
    r'data-media="([^"]*)">'
    r'[\s\S]*?'
    r'<img src="([^"]+)"',
    re.MULTILINE,
)


def download_file(url: str, dest: str, timeout: int = 120) -> bool:
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    dest_dir = os.path.dirname(dest)
    if dest_dir:
        os.makedirs(dest_dir, exist_ok=True)
    result = subprocess.run(
        ["curl.exe", "-sL", url, "-o", dest],
        capture_output=True,
        timeout=timeout,
    )
    return result.returncode == 0 and os.path.exists(dest) and os.path.getsize(dest) > 0


def download_assets(products: list[dict], with_videos: bool = True) -> None:
    logo_dest = os.path.join(BASE, "logo.png")
    download_file(SITE_URL + "logo.png", logo_dest)

    seen = set()
    for product in products:
        remote_paths = [
            ("image", product["remote_image"]),
            ("media", product["remote_media"]),
        ]
        for kind, remote_path in remote_paths:
            if not remote_path or remote_path in seen:
                continue
            if kind == "media" and not with_videos:
                continue
            seen.add(remote_path)
            local_path = product["image"] if kind == "image" else product["media"]
            url = SITE_URL + remote_path.replace("\\", "/")
            dest = os.path.join(BASE, local_path.replace("/", os.sep))
            is_video = local_path.lower().endswith((".mp4", ".mov"))
            timeout = 600 if is_video else 120
            print(f"Downloading {local_path}...", flush=True)
            if not download_file(url, dest, timeout=timeout):
                print(f"  failed: {local_path}", flush=True)


def first_price_line(price_html: str) -> str:
    return price_html.split("<br>")[0]


def short_description(desc_html: str, max_len: int = 120) -> str:
    text = desc_html.replace("<br><br>", " ").replace("<br>", " ")
    return text if len(text) <= max_len else text[: max_len - 3].rstrip() + "..."


def parse_products(content: str) -> list[dict]:
    products = []
    for match in PRODUCT_PATTERN.finditer(content):
        card_class, category, title, description, price, media, image = match.groups()
        products.append(
            {
                "is_new": "new-arrival" in card_class,
                "category": category,
                "title": title,
                "description": description,
                "price": price,
                "remote_media": media,
                "remote_image": image,
                "media": media if media else "",
                "image": image,
            }
        )
    return products


def render_card(product: dict) -> str:
    cls = "product-card"
    if product["is_new"]:
        cls += " new-arrival"
    cat = html.escape(product["category"])
    title = html.escape(product["title"])
    label = CATEGORY_LABELS.get(product["category"], product["category"].title())
    image = html.escape(product["image"])
    media = html.escape(product["media"])
    desc_short = html.escape(short_description(product["description"]))
    price_short = html.escape(first_price_line(product["price"]))

    video_tag = ""
    if product["media"]:
        ext = product["media"].rsplit(".", 1)[-1].lower()
        mime = "video/quicktime" if ext == "mov" else "video/mp4"
        video_tag = f"""
                        <video class="product-video" loop muted playsinline preload="metadata" poster="{image}">
                            <source src="{media}" type="{mime}">
                        </video>"""

    return f"""                <article class="{cls}" data-category="{cat}" data-title="{title}" data-description="{product['description']}" data-price="{product['price']}" data-media="{media}" data-image="{image}">
                    <div class="media-container">
                        <img src="{image}" alt="{title}" class="product-image" loading="lazy">{video_tag}
                    </div>
                    <div class="product-info">
                        <span class="category-badge">{html.escape(label)}</span>
                        <h3 class="product-title hover-text">{title}</h3>
                        <p class="product-description">{desc_short}</p>
                        <p class="price">{price_short}</p>
                    </div>
                </article>"""


def build_html(products: list[dict]) -> str:
    cards = "\n".join(render_card(p) for p in products)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>4$0 Supply | Premium Advertising</title>
    <link rel="icon" type="image/png" href="logo.png">
    <link rel="stylesheet" href="styles.css">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=Outfit:wght@400;600;800&display=swap" rel="stylesheet">
</head>
<body>
    <canvas id="starfield"></canvas>
    <div class="bg-overlay"></div>

    <header>
        <div class="header-top">
            <a href="index.html" class="logo-link">
                <div class="logo-container">
                    <img src="logo.png" alt="4$0 Supply" class="logo-img">
                    <div class="brand-text">
                        <h1 class="hover-text">4$0 Supply</h1>
                        <span class="slogan">Fast Shipping, Guaranteed.</span>
                    </div>
                </div>
            </a>
            <nav class="nav-tabs">
                <a href="#products" class="hover-text">Products</a>
                <a href="faq.html" class="hover-text">FAQ</a>
                <a href="support.html" class="hover-text">Support</a>
            </nav>
        </div>
        <div class="header-intro">
            <p>{HEADER_INTRO}</p>
            <p class="shipping-note">{SHIPPING_NOTE}</p>
        </div>
    </header>

    <div class="catalog-toolbar">
        <div class="search-container">
            <input type="text" id="product-search" class="search-bar" placeholder="Search products...">
        </div>
        <div class="category-container">
            <div class="category-tabs">
                <button class="category-tab active" data-category="all">All</button>
                <button class="category-tab" data-category="flower">Flower</button>
                <button class="category-tab" data-category="disposable">Disposables</button>
                <button class="category-tab" data-category="wax">Wax</button>
                <button class="category-tab" data-category="gummies">Gummies</button>
                <button class="category-tab" data-category="mushrooms">Mushrooms</button>
                <button class="category-tab" data-category="prerolls">Prerolls</button>
            </div>
        </div>
        <p id="product-count" class="product-count">{len(products)} products</p>
    </div>

    <main id="products">
        <div class="container">
            <div class="section-title">
                <h2 class="hover-text">Current Selection</h2>
            </div>
            <section class="product-grid" id="product-list">
{cards}
            </section>
            <p id="empty-state" class="empty-state" hidden>No products match your search.</p>
        </div>
    </main>

    <div id="product-modal" class="modal-overlay">
        <div class="modal-content">
            <button class="modal-close" aria-label="Close">&times;</button>
            <div class="modal-body">
                <div class="modal-media">
                    <img id="modal-image" alt="">
                    <video id="modal-video" loop muted playsinline controls preload="metadata"></video>
                </div>
                <div class="modal-details">
                    <span id="modal-category" class="category-badge"></span>
                    <h2 id="modal-title"></h2>
                    <p id="modal-description"></p>
                    <div id="modal-price" class="modal-price-list"></div>
                    <a href="support.html" class="buy-button">Order Now</a>
                </div>
            </div>
        </div>
    </div>

    <footer>
        <div class="footer-socials">
            <a href="{TELEGRAM_URL}" class="hover-text" target="_blank" rel="noopener">Telegram @kqvzr</a>
            <a href="{INSTAGRAM_URL}" class="hover-text" target="_blank" rel="noopener">Instagram @impulsemodzz</a>
        </div>
        <p class="shipping-note">{SHIPPING_NOTE}</p>
        <p class="copyright">&copy; 2026 4$0 SUPPLY. ALL RIGHTS RESERVED.</p>
    </footer>
    <script src="script.js"></script>
</body>
</html>"""


def migrate_root_to_folders() -> None:
    """Move loose media files from project root into frames/ and videos/."""
    frames_dir = os.path.join(BASE, "frames")
    videos_dir = os.path.join(BASE, "videos")
    os.makedirs(frames_dir, exist_ok=True)
    os.makedirs(videos_dir, exist_ok=True)

    for name in os.listdir(BASE):
        src = os.path.join(BASE, name)
        if not os.path.isfile(src):
            continue
        lower = name.lower()
        if lower.endswith((".jpg", ".jpeg", ".png", ".webp", ".svg")) and name != "logo.png":
            dest = os.path.join(frames_dir, name)
            if not os.path.exists(dest):
                os.replace(src, dest)
                print(f"Moved {name} -> frames/{name}", flush=True)
        elif lower.endswith((".mp4", ".mov")):
            dest = os.path.join(videos_dir, name)
            if not os.path.exists(dest):
                os.replace(src, dest)
                print(f"Moved {name} -> videos/{name}", flush=True)


def main() -> None:
    with open(SOURCE, encoding="utf-8") as f:
        content = f.read()

    products = EXTRA_PRODUCTS + parse_products(content)
    if not products:
        raise SystemExit("No products found in site.html")

    migrate_root_to_folders()
    print(f"Found {len(products)} products. Downloading assets...", flush=True)
    download_assets(products)

    page = build_html(products)
    with open(os.path.join(BASE, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)

    print(f"Built index.html with {len(products)} products (images + videos).")


if __name__ == "__main__":
    main()
