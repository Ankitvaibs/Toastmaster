"""Command line:  python -m answer_coach analyze ANSWER.m4a --question "..."
                  python -m answer_coach serve      (local web page)
                  python -m answer_coach history
"""
from __future__ import annotations

import argparse
import csv
import os
import sys


def main(argv=None):
    ap = argparse.ArgumentParser(prog="answer_coach", description="Coach for spoken answers.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze", help="analyse one recorded answer")
    a.add_argument("audio")
    a.add_argument("--question", "-q", required=True)
    a.add_argument("--engine", choices=["whisper", "align"], default="whisper")
    a.add_argument("--model", default="small.en", help="Whisper size: base.en, small.en, medium.en")
    a.add_argument("--transcript", help="exact words spoken (only for --engine align); text or a file path")
    a.add_argument("--out", help="folder for report.md / report.html / report.json")
    s = sub.add_parser("serve", help="open a local web page to record and analyse answers")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--model", default="small.en")
    sub.add_parser("history", help="show past scores")
    args = ap.parse_args(argv)

    if args.cmd == "analyze":
        from .pipeline import analyse
        tr = args.transcript
        if tr and os.path.exists(tr):
            tr = open(tr).read()
        res = analyse(args.audio, args.question, engine=args.engine, model=args.model,
                      transcript=tr, out_dir=args.out)
        print(res["markdown"])
        print(f"\nSaved to {res['dir']}", file=sys.stderr)
    elif args.cmd == "serve":
        from .web import serve
        serve(args.port, args.model)
    elif args.cmd == "history":
        from .pipeline import HOME
        p = os.path.join(HOME, "history.csv")
        if not os.path.exists(p):
            print("No answers analysed yet.")
            return
        rows = list(csv.reader(open(p)))
        cols = [0, 1, 3, 4, 5, 6, 8, 10]
        for r in rows:
            print(" | ".join(r[c][:40] for c in cols))


if __name__ == "__main__":
    main()
