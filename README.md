# 酷馬和春嬌每日AI新聞Podcast

RSS feed: https://jacky-chuang.github.io/kuma-chunjiao-ai-podcast/feed.xml

每天的排程任務把 `episodes/YYYY-MM-DD.mp3` 與同名 `.json`（title、description、duration 秒數）放進 `episodes/`，
執行 `python3 build_feed.py --keep 60` 重建 `feed.xml` 與 `index.html`，再推上 main（GitHub Pages 從 main 根目錄發布）。
