"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "papers": ["from inspect_pdf import info, size",
            "info('invoice.pdf')  # (pages, bytes)",
            "info('invoice_scan.pdf')",
            "size('sales.png')"],
 "wrong": ["from docs import *", "why_not('invoice_scan.pdf')"],
 "textlayer": ["from inspect_pdf import text",
               "text('invoice.pdf', 1).splitlines()[:2]",
               "text('invoice.pdf', 1).splitlines()[-1]"],
 "scan": ["text('invoice_scan.pdf', 1)",
          "size('invoice.pdf'), size('invoice_scan.pdf')"],
 "docblock": ["b = pdf_block('invoice.pdf')",
              "b['type'], b['source']['media_type']",
              "len(b['source']['data'])",
              "ask(b, PROMPT)[:44]",
              "from urllib.request import urlopen; import json",
              "json.load(urlopen('http://127.0.0.1:8103'))"],
 "imgblock": ["c = image_block('sales.png')",
              "c['source']['media_type'], len(c['source']['data'])",
              "ask(c, CHART_PROMPT)[:46]",
              "json.load(urlopen('http://127.0.0.1:8103'))['order']"],
 "cost": ["n = 2  # pages", "per_page = 3000 + 1568  # text high + image max",
          "n * per_page", "round(n * per_page * 1.80 / 1_000_000, 4)",
          "round(610 * 9.00 / 1_000_000, 4)"],
 "fields": ["inv = extract_invoice('invoice.pdf')",
            "inv.supplier, inv.invoice_number",
            "len(inv.lines), inv.total",
            "inv.lines[6]"],
 "totals": ["from pydantic import ValidationError",
            "try: extract_invoice('invoice_scan.pdf')\nexcept ValidationError: print('caught')",
            "why_not('invoice_scan.pdf')"],
 "chart": ["reply = read_chart('sales.png')", "reply['Children']",
           "check_chart(reply, 'sales.csv')"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
