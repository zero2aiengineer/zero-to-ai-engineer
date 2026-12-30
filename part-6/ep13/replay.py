"""Replays every REPL line shown on screen through a real console."""
import code, io, contextlib, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "parse.py")).read()
UK = 'q = "How much is UK delivery?"'
EU = 'q = "How long does delivery to Europe take?"'
sessions = {
 "scrape": ['text = soup.get_text("\\n", strip=True)', 'lines = text.splitlines()', 'len(lines)', 'lines[4:8]', 'lines[10]'],
 "pdf-mess": ['plain = page.extract_text()', 'lines = plain.splitlines()', 'lines[4:8]', 'lines[8:12]'],
 "steal": [UK, 'docs["track-order"] = text', 'search(docs, q)'],
 "soup": ['main = soup.find("main")', 'print(main.get_text("\\n", strip=True))'],
 "strip": ['len(clean_html(html).splitlines())'],
 "clean-check": [UK, 'docs["track-order"] = clean_html(html)', 'search(docs, q)'],
 "pypdf": ['len(reader.pages)', 'lines = plain.splitlines()', 'lines[-1]'],
 "layout": ['lt = pdf_text(page)', 'print(*lt.splitlines()[4:8], sep="\\n")'],
 "rows": ['rows = table_rows(pdf_text(page))', 'rows[2]'],
 "row-text": ['t = row_texts(rows)', 'print(t[1])'],
 "table-check": [EU, 'search(docs | {"pdf": plain}, q)', 't = row_texts(table_rows(pdf_text(page)))',
                 'rows = dict(uk=t[0], eu=t[1], world=t[2])', 'search(docs | rows, q)'],
}
for name, lines in sessions.items():
    con = code.InteractiveConsole()
    exec(compile(src, "parse.py", "exec"), con.locals)
    if name == "row-text":
        con.push('rows = table_rows(pdf_text(page))')
    print("=====", name)
    for l in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            con.push(l)
        print(">>> " + l)
        print(buf.getvalue(), end="")
