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
