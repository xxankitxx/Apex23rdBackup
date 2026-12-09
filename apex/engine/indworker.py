"""6 Dec: the indicator panel's worker process. Reads jobs from stdin (8-byte length, then a pickle made by
apex/engine/indpanel.Panel._send), computes every indicator and setup on the table, writes the dashboard's file.
Started by the live engine at below-normal priority; ends when its stdin closes."""
import pickle
import sys
import warnings


def main():
    warnings.simplefilter("ignore")
    from apex.engine import indpanel
    rd = sys.stdin.buffer
    while True:
        head = rd.read(8)
        if len(head) < 8:
            return
        n = int.from_bytes(head, "little")
        data = rd.read(n)
        if len(data) < n:
            return
        try:
            (C, d0, P, sg), day, nb, out = pickle.loads(data)
            v = indpanel._clean(indpanel.build_view(C, d0, P, sg, day, nb, indpanel.load_record()))
            indpanel.write_json(out, v)
        except Exception as e:
            try:
                indpanel.write_json(out, dict(ok=False, err=repr(e)))
            except Exception:
                pass


if __name__ == "__main__":
    main()
