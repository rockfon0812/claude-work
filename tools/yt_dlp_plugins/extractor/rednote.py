"""yt-dlp 外掛：讓 yt-dlp 認得小紅書國際網址 rednote.com（使用者 2026-11-17：「這個網址可以，之後路徑用這個」）。

台灣網路把 www.xiaohongshu.com 導到封鎖頁；同一則筆記改用 www.rednote.com 可以連線。
解析方式和 yt-dlp 內建的 XiaoHongShuIE 相同（讀頁面裡的 window.__INITIAL_STATE__），只是網域不同。
安裝位置：.venv/Lib/site-packages/yt_dlp_plugins/extractor/rednote.py（這份是原始檔，改了要再複製過去）。
不登入、不用 cookie。
"""
from yt_dlp.extractor.xiaohongshu import XiaoHongShuIE


class RedNoteIE(XiaoHongShuIE):
    _VALID_URL = r'https?://(?:www\.)?rednote\.com/(?:[a-z]{2}(?:-[a-zA-Z]+)?/)?(?:explore|discovery/item)/(?P<id>[\da-f]+)'
    IE_NAME = 'RedNote'
    IE_DESC = '小紅書（rednote.com 網址）'
    _TESTS = []
