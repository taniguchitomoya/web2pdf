import re

def match(url):
    return "koubai.nta.go.jp" in url

def get_suffix(page):
    try:
        # 「実施局署」の次のセルからテキストを取得
        kyoku_text = page.locator('th:has-text("実施局署") + td').inner_text(timeout=5000)
        # 「公売公告番号」の次のセルからテキストを取得
        koubai_no_text = page.locator('th:has-text("公売公告番号") + td').inner_text(timeout=5000)
        
        # 空白や改行を削除
        kyoku = re.sub(r'\s+', '', kyoku_text)
        koubai_no = re.sub(r'\s+', '', koubai_no_text)
        
        if kyoku and koubai_no:
            return f"{kyoku}-{koubai_no}"
    except Exception as e:
        print(f"    [Rule Error] Failed to extract suffix for koubai: {e}")
    
    return ""
