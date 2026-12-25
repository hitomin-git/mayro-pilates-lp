"""new3 をメインのHPに差し替える（dist/ を直接書き換える）。

残すもの: trial / reservation / privacypolicy / 404.html / CNAME / .nojekyll
削除    : new3 / lifestyle-tone / devices / 使われなくなった旧HPの部品
転送    : menu/ staff/ は Lifestyle の該当箇所へ
"""
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

DIST = Path(__file__).resolve().parent.parent / "dist"
NEW = DIST / "new3"
SITE = "https://mayro-pilates.com/"


def read(path):
    return path.read_bytes().decode("utf-8")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def gtm_snippets():
    old = read(DIST / "index.html")
    head = re.search(r"<!-- Google Tag Manager -->.*?<!-- End Google Tag Manager -->", old, re.S)
    body = re.search(r"<noscript>\s*<iframe src=\"https://www\.googletagmanager\.com.*?</noscript>", old, re.S)
    if not head or not body:
        sys.exit("今のHPから計測タグ(GTM)が見つかりません")
    return head.group(0), body.group(0)


def prepare_page(path, url, head_tag, body_tag):
    s = read(path)
    s, n = re.subn(r"[ \t]*<meta name=\"robots\" content=\"noindex,nofollow\">\r?\n?", "", s)
    if n != 1:
        sys.exit(f"{path}: noindex が {n} 件")
    s = re.sub(r"<head>", lambda m: "<head>\n    " + head_tag, s, count=1)
    s = s.replace("</head>", f'  <link rel="canonical" href="{url}">\n  </head>', 1)
    s, n = re.subn(r"<body[^>]*>", lambda m: m.group(0) + "\n    " + body_tag, s, count=1)
    if n != 1:
        sys.exit(f"{path}: <body> がありません")
    write(path, s)


def redirect(path, target):
    write(path, f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{SITE}lifestyle/">
<title>Mayro Pilates Studio</title>
</head>
<body><p><a href="{target}">新しいページへ移動します</a></p></body>
</html>
""")


REF = re.compile(r"""(?:href|src|poster|data-image)=["']([^"']+)["']|url\(\s*["']?([^"')]+)["']?\s*\)""")


def local_refs(path):
    """path が参照しているサイト内ファイルを返す"""
    base = SITE + path.relative_to(DIST).as_posix()
    for a, b in REF.findall(read(path)):
        # HTML内の url() は css/ 基準の書き方なので、data-image のほうで確認する
        if b and path.suffix == ".html":
            continue
        ref = (a or b).strip()
        if ref.startswith(("#", "data:", "mailto:", "tel:", "javascript:", "http:", "https:")):
            continue
        full = urljoin(base, ref)
        if not full.startswith(SITE):
            continue
        rel = unquote(urlsplit(full).path.lstrip("/"))
        if rel == "" or rel.endswith("/"):
            rel += "index.html"
        yield ref, DIST / rel


def main():
    if not NEW.exists():
        sys.exit("dist/new3 がありません（差し替え済み）")
    head_tag, body_tag = gtm_snippets()

    shutil.rmtree(NEW / "lifestyle-tone", ignore_errors=True)
    for page, url in (("index.html", SITE),
                      ("lifestyle/index.html", SITE + "lifestyle/"),
                      ("medical/index.html", SITE + "medical/")):
        prepare_page(NEW / page, url, head_tag, body_tag)

    old_parts = [p for d in ("assets", "css", "js") for p in (DIST / d).rglob("*") if p.is_file()]

    moved = set()
    for src in sorted(NEW.rglob("*")):
        if not src.is_file() or src.suffix.lower() == ".mov":
            continue
        dst = DIST / src.relative_to(NEW)
        if dst.exists() and dst != DIST / "index.html" and dst.read_bytes() != src.read_bytes():
            sys.exit(f"同名で中身が違うファイルがあります: {dst.relative_to(DIST)}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        moved.add(dst)
    shutil.rmtree(NEW)
    shutil.rmtree(DIST / "devices", ignore_errors=True)
    shutil.rmtree(DIST / "menu", ignore_errors=True)
    shutil.rmtree(DIST / "staff", ignore_errors=True)
    redirect(DIST / "menu" / "index.html", "/lifestyle/#price")
    redirect(DIST / "staff" / "index.html", "/lifestyle/#staff")

    # 残すページにある旧メニューのリンクを新しいページへ
    policy = DIST / "privacypolicy" / "index.html"
    s = read(policy)
    s = s.replace('href="../menu/"', 'href="../lifestyle/#price"')
    s = s.replace('href="../staff/"', 'href="../lifestyle/#staff"')
    s = s.replace('href=".././#review"', 'href="../lifestyle/#review"')
    s = s.replace('href=".././#faq"', 'href="../lifestyle/#faq"')
    write(policy, s)

    # 使われなくなった旧HPの部品を削除
    used, queue = set(), [p for p in DIST.rglob("*.html") if "assets" not in p.relative_to(DIST).parts[:1]]
    while queue:
        page = queue.pop()
        if page in used:
            continue
        used.add(page)
        if page.suffix in (".html", ".css"):
            queue.extend(t for _, t in local_refs(page) if t.is_file())
    removed = 0
    for p in old_parts:
        if p not in used and p not in moved:
            p.unlink()
            removed += 1

    # リンク切れがないか確認
    broken = []
    pages = [DIST / "index.html", DIST / "404.html"] + [
        DIST / d / "index.html" for d in ("lifestyle", "medical", "privacypolicy", "menu", "staff")]
    pages += list((DIST / "css").glob("*.css"))
    for page in pages:
        for ref, target in local_refs(page):
            if not target.is_file():
                broken.append(f"{page.relative_to(DIST)} -> {ref}")
    if broken:
        sys.exit("リンク切れ:\n" + "\n".join(sorted(set(broken))))
    print(f"差し替え完了: {len(moved)} ファイルを移動、旧部品 {removed} 件を削除")


if __name__ == "__main__":
    main()
