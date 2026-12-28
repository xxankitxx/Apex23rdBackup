def test_a():
    from research.audits.doc210 import live_worker as w
    from uuid import uuid4
    import os
    from pathlib import Path
    root=w.folder(os.environ["APEX_DATA"],9499)
    w.Archive(root,"2026-12-28",uuid4().hex)
    assert Path(root).name=="shadow24_9499"
