# Utilidades para editar document.xml con lxml conservando el formato del documento.
import copy, re
from lxml import etree

WNS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W = '{%s}' % WNS
W14 = '{http://schemas.microsoft.com/office/word/2010/wordml}'
XMLNS = '{http://www.w3.org/XML/1998/namespace}'


def q(tag):
    return W + tag


def txt(el):
    return ''.join(t.text or '' for t in el.iter(q('t')))


TAG_RE = re.compile(r'(<i>|</i>|<b>|</b>|<hl>|</hl>)')


def parse_markup(s):
    """'texto <i>cursiva</i> <hl>pendiente</hl>' -> [(texto, {flags})]"""
    segs, flags = [], set()
    for part in TAG_RE.split(s):
        if part in ('<i>', '<b>', '<hl>'):
            flags.add(part[1:-1])
        elif part in ('</i>', '</b>', '</hl>'):
            flags.discard(part[2:-1])
        elif part:
            segs.append((part, frozenset(flags)))
    return segs


def _set_flag(rpr, tag, on):
    for t in (tag, tag + 'Cs') if tag in ('b', 'i') else (tag,):
        for e in rpr.findall(q(t)):
            rpr.remove(e)
    if on:
        order = ['rStyle', 'rFonts', 'b', 'bCs', 'i', 'iCs', 'caps', 'smallCaps', 'strike', 'dstrike',
                 'outline', 'shadow', 'emboss', 'imprint', 'noProof', 'snapToGrid', 'vanish', 'webHidden',
                 'color', 'spacing', 'w', 'kern', 'position', 'sz', 'szCs', 'highlight', 'u', 'effect',
                 'bdr', 'shd', 'fitText', 'vertAlign', 'rtl', 'cs', 'em', 'lang', 'eastAsianLayout',
                 'specVanish', 'oMath']
        names = [tag, tag + 'Cs'] if tag in ('b', 'i') else [tag]
        for name in names:
            el = etree.Element(q(name))
            if name == 'highlight':
                el.set(q('val'), 'yellow')
            idx = order.index(name)
            pos = len(rpr)
            for k, child in enumerate(rpr):
                cn = etree.QName(child).localname
                if cn in order and order.index(cn) > idx:
                    pos = k
                    break
            rpr.insert(pos, el)


def make_run(text, base_rpr=None, flags=frozenset(), force_bold=None, force_italic=None):
    r = etree.Element(q('r'))
    rpr = copy.deepcopy(base_rpr) if base_rpr is not None else etree.Element(q('rPr'))
    for e in rpr.findall(q('rStyle')):
        if e.get(q('val')) in ('nfasis', 'Hipervnculo'):
            rpr.remove(e)
    for e in rpr.findall(q('lang')):
        rpr.remove(e)
    b = force_bold if force_bold is not None else None
    i = force_italic if force_italic is not None else None
    if 'b' in flags:
        b = True
    if 'i' in flags:
        i = True
    if b is not None:
        _set_flag(rpr, 'b', b)
    if i is not None:
        _set_flag(rpr, 'i', i)
    _set_flag(rpr, 'highlight', 'hl' in flags)
    if len(rpr):
        r.append(rpr)
    t = etree.SubElement(r, q('t'))
    t.text = text
    t.set(XMLNS + 'space', 'preserve')
    return r


KEEP = {q('pPr'), q('bookmarkStart'), q('bookmarkEnd')}


def first_rpr(p):
    for r in p.iter(q('r')):
        rp = r.find(q('rPr'))
        if r.find(q('t')) is not None:
            return copy.deepcopy(rp) if rp is not None else None
    return None


def set_par(p, markup, base_rpr='auto', bold=None, italic=None):
    """Reemplaza el texto de un párrafo conservando pPr y marcadores."""
    if base_rpr == 'auto':
        base_rpr = first_rpr(p)
    for ch in list(p):
        if ch.tag not in KEEP:
            p.remove(ch)
    segs = parse_markup(markup) if isinstance(markup, str) else markup
    for text, flags in segs:
        p.append(make_run(text, base_rpr, flags, force_bold=bold, force_italic=italic))
    return p


def clean_clone(el):
    c = copy.deepcopy(el)
    for x in c.iter():
        for a in (W14 + 'paraId', W14 + 'textId'):
            if a in x.attrib:
                del x.attrib[a]
    for bm in list(c.iter(q('bookmarkStart'))) + list(c.iter(q('bookmarkEnd'))):
        bm.getparent().remove(bm)
    return c


def new_par(template, markup, base_rpr='auto', bold=None, italic=None):
    p = clean_clone(template)
    rpr = first_rpr(template) if base_rpr == 'auto' else base_rpr
    return set_par(p, markup, base_rpr=rpr, bold=bold, italic=italic)


def insert_after(ref, *els):
    cur = ref
    for e in els:
        cur.addnext(e)
        cur = e
    return cur


def set_run_flags(p, bold=None, italic=None):
    for r in p.iter(q('r')):
        if r.find(q('t')) is None:
            continue
        rpr = r.find(q('rPr'))
        if rpr is None:
            rpr = etree.Element(q('rPr'))
            r.insert(0, rpr)
        if bold is not None:
            _set_flag(rpr, 'b', bold)
        if italic is not None:
            _set_flag(rpr, 'i', italic)
    # también el rPr de marca de párrafo
    ppr = p.find(q('pPr'))
    if ppr is not None and ppr.find(q('rPr')) is not None:
        rpr = ppr.find(q('rPr'))
        if bold is not None:
            _set_flag(rpr, 'b', bold)
        if italic is not None:
            _set_flag(rpr, 'i', italic)


# ---------- tablas ----------

def rows(tbl):
    return tbl.findall(q('tr'))


def cells(tr):
    return tr.findall(q('tc'))


def set_cell(tc, markup, bold=None, italic=None):
    ps = tc.findall(q('p'))
    p0 = ps[0]
    rpr = None
    for p in ps:
        rpr = first_rpr(p)
        if rpr is not None:
            break
    for p in ps[1:]:
        tc.remove(p)
    set_par(p0, markup, base_rpr=rpr, bold=bold, italic=italic)


def build_table(template_tbl, header, body, widths):
    """Crea una tabla nueva con el estilo de template_tbl (fila 0 = encabezado, fila 1 = cuerpo)."""
    t = clean_clone(template_tbl)
    trs = rows(t)
    head_tpl, body_tpl = trs[0], trs[1]
    for tr in trs:
        t.remove(tr)
    grid = t.find(q('tblGrid'))
    for g in list(grid):
        grid.remove(g)
    for wd in widths:
        g = etree.SubElement(grid, q('gridCol'))
        g.set(q('w'), str(wd))
    tw = t.find(q('tblPr')).find(q('tblW'))
    if tw is not None:
        tw.set(q('w'), str(sum(widths)))
        tw.set(q('type'), 'dxa')

    def mk_row(tpl, values, bold=None):
        tr = clean_clone(tpl)
        tcs = cells(tr)
        base = tcs[0]
        for tc in tcs:
            tr.remove(tc)
        for k, v in enumerate(values):
            tc = clean_clone(base)
            tcw = tc.find(q('tcPr')).find(q('tcW'))
            tcw.set(q('w'), str(widths[k]))
            tcw.set(q('type'), 'dxa')
            for gs in tc.find(q('tcPr')).findall(q('gridSpan')) + tc.find(q('tcPr')).findall(q('vMerge')):
                gs.getparent().remove(gs)
            set_cell(tc, v, bold=bold)
            tr.append(tc)
        return tr

    t.append(mk_row(head_tpl, header))
    for vals in body:
        t.append(mk_row(body_tpl, vals))
    return t
