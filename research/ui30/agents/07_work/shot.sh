C="/c/Program Files/Google/Chrome/Application/chrome.exe"; P="D:/ApexOptions/research/ui30/agents/07_work"
"$C" --headless=new --user-data-dir="$P/chrome" --allow-file-access-from-files --window-size=1280,880 --screenshot="$P/demo.png" "file:///$P/demo.html" 2>/dev/null
"$C" --headless=new --user-data-dir="$P/chrome" --allow-file-access-from-files --window-size=520,1300 --screenshot="$P/demo_narrow.png" "file:///$P/demo.html" 2>/dev/null
