"""Generate the public, read-only résumé pages from the editable originals."""
from pathlib import Path
from shutil import copyfile

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
OUT = ROOT / "_site"
SITE_URL = "https://resume.remi-guan.com/"


def render(language: str) -> None:
    chinese = language == "ZH"
    base = "./" if chinese else "../"
    page = OUT if chinese else OUT / "en"
    page.mkdir(parents=True, exist_ok=True)

    stem = f"Remi-Guan-Resume-{language}"
    pdf = f"{stem}.pdf"
    source = (ROOT / f"{stem}.html").read_text(encoding="utf-8")

    # Keep the résumé, print styles and embedded artwork licenses. The local
    # editor is useful in a downloaded copy, but has no place on the public site.
    content, editor = source.split('<aside class="editor"', 1)
    _, credits = editor.split("</script>", 1)
    if '<main id="resume">' not in content or "</main>" not in content:
        raise ValueError(f"Missing résumé markup in {stem}.html")

    nav = f"""
<nav class="resume-nav" aria-label="{'简历语言与下载' if chinese else 'Language and download'}">
  <a lang="zh-CN" hreflang="zh-CN" href="{base}"{' aria-current="page"' if chinese else ''}>中文</a>
  <a lang="en" hreflang="en" href="{base}en/"{'' if chinese else ' aria-current="page"'}>English</a>
  <a class="pdf" href="{base}{pdf}" download>
    <svg aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none">
      <path d="M12 3v12m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>
    </svg>
    {'下载 PDF' if chinese else 'Download PDF'}
  </a>
</nav>
"""
    canonical = SITE_URL if chinese else SITE_URL + "en/"
    head = f"""<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="zh-CN" href="{SITE_URL}">
<link rel="alternate" hreflang="en" href="{SITE_URL}en/">
<link rel="stylesheet" href="{base}site.css">
</head>"""
    html = content.replace("</head>", head)
    html = html.replace('<main id="resume">', '<main id="resume">' + nav, 1)
    (page / "index.html").write_text(html + credits, encoding="utf-8")
    copyfile(ROOT / pdf, OUT / pdf)


if __name__ == "__main__":
    render("ZH")
    render("EN")
    copyfile(SITE / "site.css", OUT / "site.css")
