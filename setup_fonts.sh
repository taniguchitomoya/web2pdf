#!/bin/bash

# setup_fonts.sh
# このスクリプトはUbuntu等のDebian系OSで日本語フォント(Noto Sans CJK JP)をインストールし、
# デフォルトフォントとして設定するための初期設定スクリプトです。

# root権限（sudo）で実行されているかチェック
if [ "$EUID" -ne 0 ]; then
  echo "エラー: このスクリプトは管理者権限が必要です。"
  echo "次のように実行してください: sudo bash $0"
  exit 1
fi

echo "--- 1/3: Noto CJKフォントをインストールしています ---"
apt-get update
apt-get install -y fonts-noto-cjk

echo "--- 2/3: フォント設定ファイル (fontconfig) を作成しています ---"
# /etc/fonts ディレクトリが存在しない場合は作成
mkdir -p /etc/fonts

# /etc/fonts/local.conf を作成・上書きします
cat << 'EOF' > /etc/fonts/local.conf
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
    <!-- sans-serif のデフォルトを Noto Sans CJK JP にする -->
    <match target="pattern">
        <test qual="any" name="family">
            <string>sans-serif</string>
        </test>
        <edit name="family" mode="prepend" binding="same">
            <string>Noto Sans CJK JP</string>
        </edit>
    </match>
    
    <!-- serif のデフォルトを Noto Serif CJK JP にする -->
    <match target="pattern">
        <test qual="any" name="family">
            <string>serif</string>
        </test>
        <edit name="family" mode="prepend" binding="same">
            <string>Noto Serif CJK JP</string>
        </edit>
    </match>
</fontconfig>
EOF

echo "--- 3/3: フォントキャッシュを更新しています ---"
fc-cache -fv

echo "=== すべての設定が完了しました！ ==="
echo "PDF化をテストして、日本語フォントが正しく適用されているか確認してみてください。"
