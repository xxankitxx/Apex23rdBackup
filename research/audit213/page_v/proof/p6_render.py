# Verifier page_v, P6: the project's own display.render with a made-up report (two books), written into my folder.
import sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, 'D:/ApexOptions/research/audits/doc210')
import display
side = lambda net: {"net": net, "fees": 412.5, "trades": 3, "wins": 2, "position": None}
report = {"day": "2026-12-28", "status": "Tracking", "session": "0123456789abcdef", "written_at": 1798435200, "comparable": True,
          "lag_ms": 95, "peak_frame": 1200, "peak_budget_us": 1250, "peak_prepare_us": 300, "peak_publish_us": 200, "max_excess_us": 50,
          "books": {"conductor_alt": {"native": side(1200.0), "variant": side(900.0)}, "apex_edge": {"native": side(-300.0), "variant": side(-450.0)}}}
try:
    html = display.render(report)
except Exception as e:                      # fall back to the smallest report the function accepts
    print('full report failed:', type(e).__name__, e); html = display.render({"day": "2026-12-28", "status": "Tracking"})
open('D:/ApexOptions/research/audit213/page_v/site/shadow_sample.html', 'w', encoding='utf-8').write(
    html.replace('<!-- live-refresh -->', '<script src="measure_small.js"></script>'))
print('written', len(html), 'chars; kicker line present:', 'Doc 210 &nbsp; / &nbsp; Paper only' in html, '; 11px rule present:', '.kicker{font-size:11px' in html)
