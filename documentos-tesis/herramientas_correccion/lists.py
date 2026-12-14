# Regenera la Lista de tablas y la Lista de figuras con las páginas que calculó Word.
# Uso: python lists.py <document.xml> <captions.json>   (modifica el archivo en sitio)
import sys, json, copy
from lxml import etree
sys.path.insert(0, __import__('os').path.dirname(__file__))
from lib_docx import q, txt, clean_clone

doc, cj = sys.argv[1], sys.argv[2]
items = json.load(open(cj, encoding='utf-8-sig'))
tree = etree.parse(doc)
body = tree.getroot().find(q('body'))


def rebuild(sdt, kind, upper):
    sc = sdt.find(q('sdtContent'))
    ps = sc.findall(q('p'))
    tpl = ps[1]
    for p in ps[1:-1]:
        sc.remove(p)
    anchor = ps[0]
    for it in [x for x in items if x['label'].startswith(kind)]:
        num = it['label'].split(' ', 1)[1]
        p = clean_clone(tpl)
        rs = p.findall(q('r'))
        rs[0].find(q('t')).text = f'{upper} {num} '
        rs[1].find(q('t')).text = it['title'].strip().rstrip('.')
        rs[2].find(q('t')).text = str(it['page'])
        anchor.addnext(p)
        anchor = p


for sdt in body.findall(q('sdt')):
    t = txt(sdt)
    if t.startswith('TABLA 1'):
        rebuild(sdt, 'Tabla', 'TABLA')
    elif t.startswith('FIGURA 1'):
        rebuild(sdt, 'Figura', 'FIGURA')
tree.write(doc, xml_declaration=True, encoding='UTF-8', standalone=True)
print('listas:', sum(1 for x in items if x['label'].startswith('Tabla')), 'tablas,',
      sum(1 for x in items if x['label'].startswith('Figura')), 'figuras')
