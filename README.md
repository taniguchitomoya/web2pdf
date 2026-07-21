# Web2PDF

Web2PDFは、Playwrightを使用してウェブページをPDF化するPythonスクリプトです。動的コンテンツ（遅延読み込み）に対応するための自動スクロール機能を備えています（Linux等のヘッドレス環境向けにOSレベルでのフォント設定スクリプトも同梱しています）。

また、プラグイン（ルールファイル）を追加することで、特定のサイトに応じたファイル名の自動付与（例：ページ内からテキストを抽出してサフィックスにする）が可能です。

## 必要条件

- Python 3.7以上

## インストール

1. リポジトリをクローンするか、ファイルをダウンロードします。
2. 依存パッケージをインストールします。

```bash
pip install -r requirements.txt
```

3. Playwrightのブラウザをインストールします。

```bash
playwright install chromium
```

## 使い方

単一または複数のURLを指定してPDF化します。

```bash
python web2pdf.py "https://example.com"
```

標準入力（パイプ）からのURLの読み込みにも対応しています。

```bash
echo "https://example.com" | python web2pdf.py
```

### オプション

- `--out`, `-o`: 出力ディレクトリを指定します（デフォルトはカレントディレクトリ）。
- `--max-scrolls`: 無限スクロール対策としての最大スクロール回数を指定します（デフォルトは50）。

例:
```bash
python web2pdf.py "https://example.com" -o ./pdfs --max-scrolls 20
```

## サイト固有のサフィックス機能（プラグイン）

スクリプトと同じディレクトリに `rule_*.py` という名前のファイルを作成することで、特定のサイトに対してファイル名の末尾に付加するサフィックスを動的に設定できます。

### ルールファイルの作成方法

例として `rule_koubai.py` が同梱されています。
ルールファイルは以下の2つの関数を実装する必要があります。

- `match(url)`: URLがルールの対象サイトかどうかを判定し `True` / `False` を返します。
- `get_suffix(page)`: Playwrightの `page` オブジェクトからDOM要素などを抽出し、サフィックス文字列を返します。

**例 (rule_sample.py):**

```python
import re

def match(url):
    return "example.com" in url

def get_suffix(page):
    # h1タグのテキストを抽出してサフィックスにする例
    title = page.locator('h1').first.inner_text()
    title = re.sub(r'[\\/*?:"<>|]', '', title)  # ファイル名に使えない文字を削除
    return title
```

## 動作環境のフォントについて
Linux等のヘッドレスブラウザ環境で実行する際、中国語フォント（いわゆる中華フォント）や文字化けを避けるため、OS側に日本語フォント（`fonts-noto-cjk`等）をインストールし、`fontconfig` で日本語優先に設定する必要があります。
初期設定用として同梱されている `setup_fonts.sh` を利用することで、Ubuntu/Debian環境向けのフォントセットアップが可能です。

## ライセンス
MIT License
