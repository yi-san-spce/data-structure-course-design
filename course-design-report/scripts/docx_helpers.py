# -*- coding: utf-8 -*-
"""docx_helpers —— python-docx 就地改写工具集（课程设计报告专用）。

设计目标：在用户已填好封面的 docx 草稿上，**严格保留每个段落的原样式名**
（标题用 Normal/Plain Text/Heading 3/Heading 4，正文用"正文样式""正文 2"等），
只替换正文文字、按需增删段落、插入配图与题注，绝不动封面与样式定义。

核心约定（务必遵守，否则容易踩坑）
--------------------------------
1. **先捕获锚点对象，再改动**。``doc.paragraphs`` 的下标会随插入/删除变化，
   所以先把所有目标段落（和表格）对象取出存进变量，之后只对对象操作，
   不要再依赖旧下标。
2. **保留样式**：``settext`` 只改首个 run 的文字并删除多余 run，从而保留段落
   样式与中文字体（eastAsia=宋体等）。新增段落用 ``clone_after`` 克隆邻近同类段。
3. **多退少补**：``rewrite_seq`` 把一组连续段落改写为若干行，行多则在末尾克隆补足，
   行少则删除多余段。
4. **插图/题注**：``Inserter`` 以模板里一处"图X"居中题注段为样板，克隆出居中
   图片段与题注段；题注样式天然继承模板。
5. **清理占位图**：模板草稿常在图题位置内嵌空的占位图片，改写后用
   ``remove_placeholder_images`` 删掉，避免与新图重复。
6. **覆盖已嵌图片字节**：``overwrite_media`` 用 zipfile 重写 ``word/media/imageN.png``，
   在不动 rels 的情况下替换某张已写入的图。
7. **代码装进带边框文本框**：``code_box_after`` 用单格表格(1×1)+四边实线边框当"文本框"，
   把整段代码逐行放进框内，与上方解释文字视觉隔开；已内置 xml:space=preserve 保留缩进。

典型用法
--------
    import docx
    from docx_helpers import settext, clone_after, rewrite_seq, Inserter

    d = docx.Document('草稿.docx')
    P = d.paragraphs

    # 1) 先捕获锚点（改动前）
    a_purpose = P[43]
    a_req     = [P[i] for i in range(45, 51)]
    a_cap     = P[88]              # 模板里一处"图X"居中题注段，做插图样板

    # 2) 改写
    settext(a_purpose, '本课程设计围绕……')
    rewrite_seq(a_req, ['要求一……', '要求二……', '要求三……'])

    # 3) 插图（以 a_cap 为题注样板）
    ins = Inserter(d, template_para=a_cap, assets_dir='report_assets')
    ins.img_before(a_cap, 'fig_module.png', 15.5)
    settext(a_cap, '图2  系统功能结构图')

    d.save('草稿.docx')

终端运行脚本时，Windows 下务必设 ``PYTHONIOENCODING=utf-8``，否则 print 中文乱码。
"""
import copy
import os
import zipfile
import shutil

from docx.shared import Cm, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.text.paragraph import Paragraph

XMLSPACE = '{http://www.w3.org/XML/1998/namespace}space'


# ============================================================
#  段落文字改写（保留样式）
# ============================================================
def settext(p, text):
    """替换段落文字，保留首个 run 的格式，删除其余 run。返回该段。

    这是保留模板样式的关键：不新建段、不动样式名，只改第一个 run 的文本，
    从而继承原段落的样式与中文字体设置。
    """
    runs = p.runs
    if not runs:
        p.add_run(text)
        return p
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    return p


def clone_after(ref_p, text=''):
    """在 ref_p 之后插入一个克隆段落（继承其样式/字体），写入 text，返回新段。"""
    el = copy.deepcopy(ref_p._p)
    ref_p._p.addnext(el)
    np = Paragraph(el, ref_p._parent)
    settext(np, text)
    return np


def clone_before(ref_p, text=''):
    """在 ref_p 之前插入一个克隆段落（继承其样式/字体），写入 text，返回新段。"""
    el = copy.deepcopy(ref_p._p)
    ref_p._p.addprevious(el)
    np = Paragraph(el, ref_p._parent)
    settext(np, text)
    return np


def del_para(p):
    """从文档中删除一个段落。"""
    p._p.getparent().remove(p._p)


def rewrite_seq(objs, lines):
    """把已捕获的连续段落 objs 改写为 lines；多退少补。返回末段。

    - len(lines) == len(objs)：逐段替换文字。
    - len(lines) >  len(objs)：先逐段替换，再在末尾克隆补足剩余行。
    - len(lines) <  len(objs)：先逐段替换，再删除多余段。
    克隆/删除都继承 objs 原有样式，适合"保留模板若干条目、改写其文字并增删条目"。
    """
    n = min(len(objs), len(lines))
    for i in range(n):
        settext(objs[i], lines[i])
    if len(lines) > len(objs):
        prev = objs[-1]
        for ln in lines[len(objs):]:
            prev = clone_after(prev, ln)
        return prev
    elif len(objs) > len(lines):
        for p in objs[len(lines):]:
            del_para(p)
        return objs[len(lines) - 1] if lines else None
    return objs[-1] if objs else None


def clone_block_after(ref_p, lines, style=None):
    """在 ref_p 之后连续克隆出多段（如整块 C 代码、连续正文）。返回末段。

    每段都克隆自 ref_p，故继承同一样式；可用 style 覆盖（传入某段的 .style）。
    适合在"代码块占位段""算法正文标题段"之后，整段整段地补内容。
    """
    prev = ref_p
    for ln in lines:
        prev = clone_after(prev, ln)
        if style is not None:
            prev.style = style
    return prev


# ============================================================
#  代码文本框（带边框的单元格盛放整段代码）
# ============================================================
def _set_cell_border(tc, sz=6, color='000000'):
    """给单元格四边加实线边框（sz 单位 1/8 磅，6=0.75磅）。"""
    tcPr = tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement('w:' + edge)
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), str(sz))
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), color)
        borders.append(e)
    tcPr.append(borders)


def code_box_after(ref_p, code_lines, *, font='Times New Roman',
                   ea_font='宋体', size_pt=10.5, line_pt=None,
                   width_cm=None, shade=None):
    """在 ref_p 之后插入一个**带边框的单元格文本框**，把整段代码逐行放进去。

    报告里"每个源文件的代码要装进一个文本框、与解释文字用边框隔开"的标准做法：
    用单格表格（1×1）当文本框最稳妥——真正的 Word 文本框(VML)难以逐行填充。
    每行代码是框内一个独立段落，行首缩进用 xml:space=preserve 保留。

    参数
    ----
    ref_p      : 锚点段（代码框插到它后面）。
    code_lines : 代码行列表（不含换行符）。
    font/ea_font/size_pt : 西文字体/中文字体/字号（默认新罗马 + 宋体 五号=10.5pt）。
    line_pt    : 固定行距磅值（如 21）；None 表示不设、用单倍行距（代码更紧凑）。
    width_cm   : 框宽（None 自适应页面宽度）。
    shade      : 底纹色（如 'F2F2F2' 浅灰）；None 为白底。
    返回插入的 table 对象（其后可再 clone_after 继续写正文）。
    """
    # 在 ref_p 后先放一个空段，再把表格插到该空段位置（python-docx 只能 add_table 到文末，
    # 故手工构造 tbl XML 并 addnext）。这里改用：先在文末建表，再移动其 XML 到锚点后。
    doc_part = ref_p._parent
    tbl = OxmlElement('w:tbl')
    # 表属性
    tblPr = OxmlElement('w:tblPr')
    style = OxmlElement('w:tblStyle'); style.set(qn('w:val'), 'TableGrid'); tblPr.append(style)
    tblW = OxmlElement('w:tblW')
    if width_cm:
        tblW.set(qn('w:w'), str(int(width_cm * 567))); tblW.set(qn('w:type'), 'dxa')
    else:
        tblW.set(qn('w:w'), '5000'); tblW.set(qn('w:type'), 'pct')
    tblPr.append(tblW)
    tbl.append(tblPr)
    grid = OxmlElement('w:tblGrid'); col = OxmlElement('w:gridCol'); grid.append(col); tbl.append(grid)
    # 单行单列
    tr = OxmlElement('w:tr')
    tc = OxmlElement('w:tc')
    tcPr = OxmlElement('w:tcPr')
    tc.append(tcPr)
    _set_cell_border(tc)
    if shade:
        sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear')
        sh.set(qn('w:fill'), shade); tcPr.append(sh)
    for ln in (code_lines or ['']):
        p = OxmlElement('w:p')
        pPr = OxmlElement('w:pPr')
        if line_pt:
            sp = OxmlElement('w:spacing')
            sp.set(qn('w:line'), str(int(line_pt * 20)))
            sp.set(qn('w:lineRule'), 'exact')
            pPr.append(sp)
        p.append(pPr)
        r = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        rf = OxmlElement('w:rFonts')
        rf.set(qn('w:ascii'), font); rf.set(qn('w:hAnsi'), font)
        rf.set(qn('w:eastAsia'), ea_font); rPr.append(rf)
        szEl = OxmlElement('w:sz'); szEl.set(qn('w:val'), str(int(size_pt * 2))); rPr.append(szEl)
        r.append(rPr)
        t = OxmlElement('w:t'); t.set(XMLSPACE, 'preserve'); t.text = ln
        r.append(t)
        p.append(r)
        tc.append(p)
    tr.append(tc)
    tbl.append(tr)
    # 挂到锚点段之后
    ref_p._p.addnext(tbl)
    # 表格后补一个空段，避免与下一表格/内容粘连（Word 要求表后有段落）
    empty = OxmlElement('w:p')
    tbl.addnext(empty)
    from docx.table import Table
    return Table(tbl, doc_part)


# ============================================================
#  插图与题注（以模板某居中题注段为样板，天然继承样式）
# ============================================================
class Inserter:
    """图片/题注插入器。以模板里一处"图X"居中段为样板克隆，保证样式一致。

    参数
    ----
    doc          : docx.Document 对象。
    template_para: 模板里一处居中题注段（如"图2 ……"），作为新建段的样板。
    assets_dir   : 图片所在目录（相对/绝对均可）。
    """

    def __init__(self, doc, template_para, assets_dir):
        self.doc = doc
        self.tpl = copy.deepcopy(template_para._p)
        self.assets = assets_dir

    def _new(self, ref_p, before=False):
        el = copy.deepcopy(self.tpl)
        if before:
            ref_p._p.addprevious(el)
        else:
            ref_p._p.addnext(el)
        return Paragraph(el, ref_p._parent)

    def _put_img(self, np, img, width_cm):
        for r in list(np.runs):
            r._r.getparent().remove(r._r)
        np.alignment = WD_ALIGN_PARAGRAPH.CENTER
        path = img if os.path.isabs(img) else os.path.join(self.assets, img)
        np.add_run().add_picture(path, width=Cm(width_cm))
        return np

    def img_before(self, ref_p, img, width_cm):
        """在 ref_p 之前插入居中图片段，返回该段。"""
        return self._put_img(self._new(ref_p, before=True), img, width_cm)

    def img_after(self, ref_p, img, width_cm):
        """在 ref_p 之后插入居中图片段，返回该段。"""
        return self._put_img(self._new(ref_p, before=False), img, width_cm)

    def cap_after(self, ref_p, text):
        """在 ref_p 之后插入居中题注段（文字），返回该段。"""
        np = self._new(ref_p, before=False)
        settext(np, text)
        np.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return np


# ============================================================
#  占位图清理 / 已嵌图片字节覆盖
# ============================================================
def find_image_paragraphs(doc):
    """返回所有内嵌图片的段落列表 [(paragraph, [embed_id, ...]), ...]。

    便于先打印排查：哪些段落含图、文本是否为空、embed id 是多少，
    据此判断哪些是模板旧占位图。
    """
    out = []
    for p in doc.paragraphs:
        blips = p._p.findall('.//' + qn('a:blip'))
        if not blips:
            continue
        ids = [b.get(qn('r:embed')) for b in blips]
        out.append((p, ids))
    return out


def remove_placeholder_images(doc, embed_ids=None, only_empty_text=True):
    """删除模板残留的占位图段落。

    参数
    ----
    embed_ids       : 指定要删的 embed id 集合（如 {'rId8', 'rId9'}）；
                      None 表示按 only_empty_text 规则删全部"空文本含图"段。
    only_empty_text : True 时仅删段落文本为空的图片段（避免误删正文配图）。
    返回被删段落数。先用 ``find_image_paragraphs`` 排查再决定参数。
    """
    to_del = []
    for p, ids in find_image_paragraphs(doc):
        if only_empty_text and p.text.strip() != '':
            continue
        if embed_ids is not None and not any(i in embed_ids for i in ids):
            continue
        to_del.append(p)
    for p in to_del:
        p._p.getparent().remove(p._p)
    return len(to_del)


def overwrite_media(docx_path, member, new_image_path):
    """用 new_image_path 的字节覆盖 docx 内 member（如 'word/media/image5.png'）。

    保持 rels 不变，仅替换图片字节——用于刷新某张已写入文档的图而不重排版式。
    会原地重写 docx_path。member 名称可先用 zipfile 列出确认。
    """
    tmp = docx_path + '.tmp.zip'
    with zipfile.ZipFile(docx_path, 'r') as zin:
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
            for n in zin.namelist():
                if n == member:
                    with open(new_image_path, 'rb') as f:
                        zout.writestr(n, f.read())
                else:
                    zout.writestr(n, zin.read(n))
    shutil.move(tmp, docx_path)


def list_media(docx_path):
    """列出 docx 内 word/media/ 下的图片成员及字节大小，辅助辨认占位图与新图。"""
    out = []
    with zipfile.ZipFile(docx_path, 'r') as z:
        for info in z.infolist():
            if info.filename.startswith('word/media/'):
                out.append((info.filename, info.file_size))
    return out


# ============================================================
#  结构勘探（改写前先摸清文档）
# ============================================================
def dump_structure(doc, with_index=True):
    """逐段打印 [下标] (样式名) 文字 ，并标注含图段落，辅助定位锚点。

    改写前先跑一遍，记录各章标题/正文/代码/图题/表格的段落下标与样式名。
    """
    for i, p in enumerate(doc.paragraphs):
        has_img = bool(p._p.findall('.//' + qn('a:blip')))
        tag = ' [图]' if has_img else ''
        txt = p.text.strip()
        head = f'[{i}] ' if with_index else ''
        print(f'{head}({p.style.name}){tag} {txt[:60]}')


def dump_tables(doc):
    """打印每个表格的行列数与首列文字，辅助定位"项目基本情况表"等。"""
    for ti, t in enumerate(doc.tables):
        print(f'--- table #{ti}: {len(t.rows)}行 x {len(t.columns)}列 ---')
        for r in t.rows:
            print('   |', ' | '.join(c.text.strip()[:20] for c in r.cells))
