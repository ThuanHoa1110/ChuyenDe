"""Export 5 individual UI design screens (1280x800) from design.html using Chrome headless."""

import re
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DESIGN_HTML = BASE_DIR / "design.html"
OUT_DIR = BASE_DIR / "reports" / "design"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    html_text = DESIGN_HTML.read_text(encoding="utf-8")

    for idx in range(1, 6):
        screen_id = f"screen-0{idx}"
        # Hide showcase bar and other screens so only the target screen renders cleanly at 1280x800
        inject_css = f"""
        <style>
          body {{ padding: 0 !important; margin: 0 !important; background: #f1f5f9 !important; overflow: hidden !important; }}
          #showcase-header {{ display: none !important; }}
          .screen-frame {{ display: none !important; margin: 0 !important; border-radius: 0 !important; border: none !important; box-shadow: none !important; }}
          #{screen_id} {{ display: grid !important; width: 1280px !important; height: 800px !important; }}
        </style>
        </head>
        """
        single_html = html_text.replace("</head>", inject_css)
        tmp_html = OUT_DIR / f"_tmp_{screen_id}.html"
        tmp_html.write_text(single_html, encoding="utf-8")

        out_png = OUT_DIR / f"screen_0{idx}.png"
        subprocess.run([
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--screenshot={out_png}",
            "--window-size=1280,800",
            tmp_html.as_uri()
        ], check=True)
        tmp_html.unlink(missing_ok=True)
        print(f"Exported {out_png} ({out_png.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
