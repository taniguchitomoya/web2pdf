import sys
import argparse
import urllib.parse
import os
import datetime
import glob
import importlib.util
import re
from playwright.sync_api import sync_playwright

def load_rules():
    rules = []
    current_dir = os.path.dirname(os.path.abspath(__file__))
    rule_files = glob.glob(os.path.join(current_dir, "rule_*.py"))
    
    for file_path in rule_files:
        module_name = os.path.splitext(os.path.basename(file_path))[0]
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if hasattr(module, 'match') and hasattr(module, 'get_suffix'):
                rules.append(module)
    return rules

def get_urls():
    parser = argparse.ArgumentParser(description="Convert Web pages to PDF. Supports dynamic scrolling and handles Japanese fonts.")
    parser.add_argument("urls", nargs="*", help="URLs to convert")
    parser.add_argument("--out", "-o", default=".", help="Output directory (default: current directory)")
    parser.add_argument("--max-scrolls", type=int, default=50, help="Maximum number of page scrolls for infinite scroll (default: 50)")
    args = parser.parse_args()

    urls = args.urls
    # 標準入力からのURL読み込み（パイプ対応）
    if not sys.stdin.isatty():
        urls.extend([line.strip() for line in sys.stdin if line.strip()])
    
    return urls, args.out, args.max_scrolls

def safe_filename(url, page=None, rules=None):
    parsed = urllib.parse.urlparse(url)
    domain = parsed.netloc.replace(':', '_')
    if not domain:
        domain = "unknown_domain"
        
    # 現在の日付日時秒を取得 (YYYYMMDD_HHMMSS)
    now_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    suffix = ""
    if page and rules:
        for rule in rules:
            if rule.match(url):
                try:
                    s = rule.get_suffix(page)
                    if s:
                        # ファイル名に使用できない文字を置換
                        s = re.sub(r'[\\/*?:"<>|]', '_', s)
                        suffix = f"_{s}"
                except Exception as e:
                    print(f"  [Warning] Failed to extract suffix using {rule.__name__}: {e}")
                break
    
    return f"{now_str}_{domain}{suffix}.pdf"

def scroll_page(page, max_scrolls=50):
    """
    ページを下までスクロールして動的コンテンツ（遅延読み込みなど）を表示させる。
    無限スクロール対策として max_scrolls で制限をかける。
    """
    for _ in range(max_scrolls):
        # 1画面分スクロール
        page.evaluate("window.scrollBy(0, window.innerHeight)")
        page.wait_for_timeout(500) # 読み込み待ち
        
        # ページ最下部に到達したかチェック
        at_bottom = page.evaluate("(window.innerHeight + window.scrollY) >= document.body.scrollHeight")
        if at_bottom:
            page.wait_for_timeout(1500) # 追加コンテンツのロードをもう少し待つ
            at_bottom_again = page.evaluate("(window.innerHeight + window.scrollY) >= document.body.scrollHeight")
            if at_bottom_again:
                break
    
    # 印刷用にページトップへ戻す（固定ヘッダー対策等）
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(500)

def main():
    urls, output_dir, max_scrolls = get_urls()
    if not urls:
        print("エラー: URLが指定されていません。")
        print("使い方: python web2pdf.py <url1> <url2> ... または echo <url> | python web2pdf.py")
        sys.exit(1)
        
    os.makedirs(output_dir, exist_ok=True)
    
    rules = load_rules()
    if rules:
        print(f"Loaded {len(rules)} rule file(s).")

    with sync_playwright() as p:
        # Chromiumブラウザをヘッドレスモードで起動
        browser = p.chromium.launch(headless=True)
        
        # 中華フォント問題を回避するため、ロケールとタイムゾーンを日本に設定
        context = browser.new_context(
            locale='ja-JP',
            timezone_id='Asia/Tokyo',
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36'
        )
        
        for url in urls:
            if not url.startswith("http://") and not url.startswith("https://"):
                url = "https://" + url
                
            page = context.new_page()
            print(f"Loading {url} ...")
            try:
                # ネットワーク接続がアイドル状態になるまで待機
                page.goto(url, wait_until="networkidle", timeout=60000)
                
                # HTMLのlang属性を明示的にjaに設定（中華フォント回避のダメ押し）
                page.evaluate('document.documentElement.lang = "ja";')
                
                # 日本語フォントを優先させるCSSを注入
                css_injection = """
                body {
                    font-family: "Helvetica Neue", Arial, "Hiragino Kaku Gothic ProN", "Hiragino Sans", Meiryo, "Noto Sans CJK JP", "IPAGothic", sans-serif !important;
                }
                ::-webkit-scrollbar { display: none; }
                """
                page.add_style_tag(content=css_injection)
                
                print("  Scrolling to load dynamic content...")
                scroll_page(page, max_scrolls)
                
                filename = safe_filename(url, page, rules)
                filepath = os.path.join(output_dir, filename)
                
                print(f"  Saving PDF to {filepath} ...")
                # PDFとして保存
                page.pdf(
                    path=filepath,
                    format="A4",
                    print_background=True,
                    margin={"top": "1cm", "right": "1cm", "bottom": "1cm", "left": "1cm"}
                )
                print(f"  Done: {filepath}")
            except Exception as e:
                print(f"  Error processing {url}: {e}")
            finally:
                page.close()
                
        browser.close()

if __name__ == "__main__":
    main()
