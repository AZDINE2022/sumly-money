# -*- coding: utf-8 -*-
"""Helpers for writing article HTML in Python when drafting. Output goes into the "h" field of the article JSON."""
def table(caption, heads, rows, first_row_header=True):
    th = ''.join('<th scope="col">%s</th>' % h for h in heads)
    body = ''
    for r in rows:
        cells = ''
        for i, c in enumerate(r):
            if i == 0 and first_row_header:
                cells += '<th scope="row">%s</th>' % c
            else:
                cells += '<td data-l="%s">%s</td>' % (heads[i], c)
        body += '<tr>%s</tr>' % cells
    return '<p><b>%s</b></p><div class="mtw"><table class="mt"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (caption, th, body)

DISC = '<p>This guide is general information to help you understand and compare your options. For your own situation, a qualified adviser can review the details.</p>'

_F = "font-family=\"'Plus Jakarta Sans',system-ui,sans-serif\""

def bar_figure(title, rows, caption, desc=None):
    """A second in-article chart. rows: (label, value_text, value, color). Bars scale to the largest value."""
    top = max(r[2] for r in rows)
    colors = {'BL': '#6AA6FF', 'LI': '#C6F432', 'AM': '#F5B544'}
    h = 120 + 120 * len(rows)
    o = ('<figure class="ig"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 %d" role="img" aria-label="%s">'
         '<rect width="1080" height="%d" rx="32" fill="#0F2640"/>'
         '<text x="50" y="76" font-size="46" font-weight="800" fill="#EAF1F8" %s>%s</text>') % (h, desc or title, h, _F, title)
    for i, (label, text, val, c) in enumerate(rows):
        y = 120 + 120 * i
        o += ('<text x="50" y="%d" font-size="34" font-weight="600" fill="#B9CBDD" %s>%s</text>'
              '<text x="1030" y="%d" font-size="38" font-weight="800" fill="#EAF1F8" text-anchor="end" %s>%s</text>'
              '<rect x="50" y="%d" width="%d" height="34" rx="12" fill="%s"/>') % (y + 34, _F, label, y + 34, _F, text, y + 52, max(24, round(980 * val / top)), colors[c])
    return o + '</svg><figcaption>%s</figcaption></figure>' % caption
