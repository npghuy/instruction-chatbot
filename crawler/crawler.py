import os
import re
import sys
import json
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md


# ----------------- Utils -----------------

def slugify(text: str) -> str:
    """Create a filesystem-safe slug."""
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text.strip("-") or "page"


# ----------------- Crawl ONE page -----------------

def crawl_classin_page(url: str, images_base_dir: str, slug: str) -> dict:
    """
    Crawl 1 trang:
      - Ưu tiên lấy nội dung trong <div class="betterdocs-entry-content">
      - Tải ảnh vào images/{slug}/...
      - Đường dẫn ảnh trong Markdown: images/{slug}/filename.ext
      - Convert sang Markdown
    """
    print(f"[INFO] Crawling: {url}")

    resp = requests.get(url, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # ---- Title ----
    title_tag = soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else ""

    # ---- MAIN CONTENT: betterdocs-entry-content ----
    betterdocs = soup.select("div.betterdocs-entry-content")
    if betterdocs:
        content_html = "".join(str(x) for x in betterdocs)
        content = BeautifulSoup(content_html, "html.parser")
    else:
        # Fallback (phòng cho trang khác không dùng betterdocs)
        content = (
            soup.select_one(".elementor-widget-theme-post-content")
            or soup.select_one("article .entry-content")
            or soup.select_one("article")
            or soup.body
        )

    # ---- image dir for this page: images/{slug} ----
    page_images_dir = os.path.join(images_base_dir, slug)
    os.makedirs(page_images_dir, exist_ok=True)

    # Markdown path root: images/{slug}/...
    markdown_image_prefix = f"images/{slug}"

    # ---- Download images + rewrite src ----
    img_counter = 0
    for img in content.find_all("img"):
        src = img.get("src") or img.get("data-src") or img.get("data-lazy-src")
        if not src:
            continue

        img_url = urljoin(url, src)
        parsed = urlparse(img_url)
        filename = os.path.basename(parsed.path) or f"image_{img_counter}.png"
        img_counter += 1

        local_path = os.path.join(page_images_dir, filename)
        rel_path = f"{markdown_image_prefix}/{filename}".replace("\\", "/")

        try:
            r = requests.get(img_url, timeout=20)
            r.raise_for_status()
            with open(local_path, "wb") as f:
                f.write(r.content)
            img["src"] = rel_path
            print(f"  [IMG] {img_url} -> {rel_path}")
        except Exception as e:
            print(f"  [WARN] Cannot download image: {img_url}: {e}")

    # ---- Remove header/footer noise ----
    for selector in ["nav", "header", "footer", ".breadcrumbs", ".site-header", ".site-footer"]:
        for tag in content.select(selector):
            tag.decompose()

    # ---- Convert HTML -> Markdown ----
    markdown_text = md(
        str(content),
        heading_style="ATX",
        strip=["script", "style"]
    ).strip()

    if not title:
        title = urlparse(url).path.strip("/") or url

    return {
        "url": url,
        "title": title,
        "markdown": markdown_text,
    }


# ----------------- Multi-page crawler -----------------

def crawl_pages(urls, output_dir: str):
    output_dir = os.path.abspath(output_dir)
    pages_dir = os.path.join(output_dir, "pages")
    images_base_dir = os.path.join(output_dir, "images")
    dataset_path = os.path.join(output_dir, "dataset.jsonl")

    os.makedirs(pages_dir, exist_ok=True)
    os.makedirs(images_base_dir, exist_ok=True)

    print(f"[INFO] Output dir:  {output_dir}")
    print(f"[INFO] Pages dir:   {pages_dir}")
    print(f"[INFO] Images base: {images_base_dir}")
    print(f"[INFO] Dataset:     {dataset_path}")

    with open(dataset_path, "w", encoding="utf-8") as dataset_f:
        for url in urls:
            url = url.strip()
            if not url:
                continue

            try:
                # Tạo slug trước, dùng chung cho:
                # - tên file markdown
                # - folder ảnh: images/{slug}
                path_part = urlparse(url).path.strip("/") or url
                slug = slugify(path_part)

                page_data = crawl_classin_page(url, images_base_dir, slug)

                md_path = os.path.join(pages_dir, f"{slug}.md")
                with open(md_path, "w", encoding="utf-8") as f_md:
                    f_md.write(f"# {page_data['title']}\n\n")
                    f_md.write(page_data["markdown"])

                print(f"[OK] Saved markdown: {md_path}")

                json.dump({
                    "url": page_data["url"],
                    "slug": slug,
                    "title": page_data["title"],
                    "markdown": page_data["markdown"]
                }, dataset_f, ensure_ascii=False)
                dataset_f.write("\n")

            except Exception as e:
                print(f"[ERROR] Failed: {url}: {e}")


# ----------------- CLI -----------------

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python crawler.py OUTPUT_DIR URL1 URL2 ...")
        print("  python crawler.py OUTPUT_DIR --file urls.txt")
        sys.exit(1)

    output_dir = sys.argv[1]

    if sys.argv[2] == "--file":
        urls_file = sys.argv[3]
        with open(urls_file, "r", encoding="utf-8") as f:
            urls = [x.strip() for x in f if x.strip()]
    else:
        urls = [x.strip() for x in sys.argv[2:]]

    # default to new data directory under project
    if output_dir in ("../classin_data", "classin_data"):
        output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "classin")

    crawl_pages(urls, output_dir)
