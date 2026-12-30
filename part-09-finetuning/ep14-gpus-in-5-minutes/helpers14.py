def docs(ID, ch, cap, tag, items, foot, foot_at, dur, card_top=230, foot_top=800, tagcol=None):
    body = words(100, 90, 1720, h2(0.2, cap))
    body += f"      '<div class=\"card\" data-at=\"1.0\" style=\"left:100px;top:{card_top}px;width:1720px\">' +\n"
    if tag:
        st = f' style="color:{tagcol}"' if tagcol else ''
        body += f"      '<div class=\"tag\"{st}>{esc(tag)}</div>' +\n"
    for at, t in items: body += f"      '{sub(at, t)}' +\n"
    body += "      '</div>' +\n"
    if foot: body += words(100, foot_top, 1720, sub(foot_at, foot))
    S[ID] = scene(ID, ch, body, machine=False, dimc=True)
    check_last(ID, foot_at if foot else items[-1][0], dur)

def wide(ID, ch, cap, items, dur, top=175, cps=None, foot=None, foot_top=800):
    m = {}
    lines, t = seq(1.2, items, m, cps)
    body = words(100, 80, 1720, h2(0.2, cap)) + card(1.0, 100, top, 1720, lines)
    last = t - 0.3
    if foot:
        fa = round(t + 0.3, 1); body += words(100, foot_top, 1720, sub(fa, foot)); last = fa
    S[ID] = scene(ID, ch, body, machine=False, dimc=True)
    GEO[ID] = [(top, top + 52 + 39 * len(items))]
    check_last(ID, last, dur)
    return m

