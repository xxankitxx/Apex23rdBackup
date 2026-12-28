p='apex/preview_server.py'; b=open(p,'rb').read(); nl=b'\r\n' in b
s=b.decode('utf-8').replace('\r\n','\n')
assert 'recorded_command' not in s
def r(a,c):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,c)
r('''"""
Preview Server for ApexOptions Dashboard UI (100-Agent Council Demo).
Starts a standalone local server on http://127.0.0.1:8785 to preview the
Advance Holding Conviction HUD and Post-Entry Detailed Explanation Card.
"""''','''"""
Preview of the owner's screen on http://127.0.0.1:8785. No engine, no gateway, no orders.

  py -3.13 -m apex.preview_server [port]            the real page on a recorded session, with a trade held and the total
                                                    score computed from that session's own prices (25 Dec 2026)
  py -3.13 -m apex.preview_server [port] flat       another scene: flat, pending, held_win, held_lose, full_orb, full_apex,
                                                    full_loss, sale, gap20, stall, clock2, closed ...
  py -3.13 -m apex.preview_server [port] sample     the older made-up trade. It has no real quotes, so it can show NO score

The recorded scenes are served by research/ui30/rig (README.md there says what is recorded and what is made up). The made-up
trade never had a score because the page refuses one without true publication stamps, order book, chain and stocks.
"""''')
r('''def run_preview(port: int = 8785):
''','''RIG = os.path.join(_ROOT, "research", "ui30", "rig")
LIVE_PORTS = (8780, 8788)


def recorded_command(port: int, scene: str = "held_win"):
    """The command that serves the real page on a recorded session, or None when node or the recordings are missing."""
    import shutil
    import tempfile
    node, tape = shutil.which("node"), os.path.join(RIG, "tape")
    if port in LIVE_PORTS or not node or not os.path.isfile(os.path.join(RIG, "server.mjs")):
        return None
    if not (os.path.isdir(tape) and any(os.path.isfile(os.path.join(tape, d, "head.json")) for d in os.listdir(tape))):
        return None
    return [node, os.path.join(RIG, "server.mjs"), "--port", str(port), "--work", os.path.join(tempfile.gettempdir(), "apex_preview"),
            "--static", STATIC_DIR, "--scenario", scene]


def run_recorded(port: int, scene: str = "held_win") -> bool:
    """Serve the recorded session until Ctrl+C. False when it cannot be served (the caller then shows the sample)."""
    import subprocess
    cmd = recorded_command(port, scene)
    if cmd is None:
        return False
    print(f"\\nPREVIEW, recorded session of 24 Dec 2026, scene '{scene}'. No orders, no engine.")
    print(f"Open http://127.0.0.1:{port}/?scenario={scene}   (the first answer takes 10 to 60 s; all scenes: http://127.0.0.1:{port}/rig)\\n", flush=True)
    p = subprocess.Popen(cmd, cwd=RIG)
    try:
        return p.wait() == 0
    except KeyboardInterrupt:
        return True
    finally:
        if p.poll() is None:
            p.terminate()


def run_preview(port: int = 8785):
''')
r('''    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8785
    run_preview(port)''','''    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8785
    scene = sys.argv[2] if len(sys.argv) > 2 else "held_win"
    if port in LIVE_PORTS:
        sys.exit(f"refused: {port} is a live port")
    if scene == "sample" or not run_recorded(port, scene):
        run_preview(port)''')
s=s.replace('live trades of ts_c20_9y','live trades of Pullback').replace('"champion": "t28_fill"','"champion": "conductor"')
r('("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"))\n        run','("apex_edge", "spot_orb45"))\n        run')
r('for b in ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")]','for b in ("apex_edge", "spot_orb45")]')
s=s.replace('"ts_c20_9y"','"apex_edge"')
r('{"name": "t28_fill", "pnl_rs": 39195.0','{"name": "apex_edge", "pnl_rs": 39195.0'); r('{"name": "t28_fwd", "pnl_rs"','{"name": "spot_orb45", "pnl_rs"')
r('"src"] = "spot_orb45", "noise_brk"','"src"] = "spot_orb45", "apex_edge"')
open(p,'wb').write((s.replace('\n','\r\n') if nl else s).encode('utf-8'))
