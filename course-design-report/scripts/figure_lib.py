# -*- coding: utf-8 -*-
"""figure_lib —— 程序设计图符号库（白底、纯黑线条与文字、无彩色填充）。

供课程设计报告配图复用。严格遵循程序设计图标准：
  - 符号：圆角矩形=起止(terminal)，矩形=处理(rect)，菱形=判断(decision)，
          平行四边形=输入/输出(io)。
  - 连线：line=无箭头直线（结构图用），arrow=带箭头（流程图用），
          poly_arrow=折线最后一段带箭头（直角回路用）。
  - 流程图判断分支用文字标注 'Y'/'N'；功能结构图（组织树）连线**不带箭头**。

典型用法
--------
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from figure_lib import use_cjk_font, rect, terminal, decision, io, \
        line, arrow, poly_arrow, org_tree

    use_cjk_font()                       # 装好中文字体（SimHei / 微软雅黑）

    # --- 画流程图 ---
    fig, ax = plt.subplots(figsize=(7, 10))
    ax.set_xlim(0, 60); ax.set_ylim(0, 100); ax.axis('off')
    terminal(ax, 30, 94, 24, 6, '开始')
    decision(ax, 30, 80, 24, 10, 'x > 0 ?')
    arrow(ax, (30, 91), (30, 85))
    ...
    fig.savefig('fig_flow.png', dpi=150, bbox_inches='tight')

    # --- 画功能结构图（组织树，连线无箭头）---
    fig, ax = org_tree(
        root='共享单车城市\\n运维调度系统',
        groups=[
            ('运维操作管理', ['投放\\n新单车', '故障报修\\n下架', '调度转移']),
            ('租还车业务',   ['市民\\n租车', '市民\\n还车']),
            ('检索与分析',   ['哈希检索', '负载分析', '快排排行']),
            ('数据与系统',   ['报表导出', '持久化', '菜单交互']),
        ])
    fig.savefig('fig_module.png', dpi=150, bbox_inches='tight')

所有函数固定为纯黑白；不要在调用处再设颜色，以免破坏"程序设计图标准"。
"""
import matplotlib
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon

# 统一线宽与黑白配色（务必保持纯黑白，勿改成彩色）
LW = 1.1
EC = 'black'   # edge / 线条颜色
FC = 'white'   # 填充颜色

# 全局字号缩放：set_font_scale(1.3) 让所有符号/树文字整体放大 30%，
# 配合更高 dpi 可让嵌入 docx 的图"字更大更清晰"。默认 1.0 不变。
_FS_SCALE = 1.0


def set_font_scale(scale):
    """设置全局字号缩放系数（影响 rect/terminal/decision/io 与 org_tree*）。

    注意：脚本里直接用 ax.text() 画的标题/注释/Y-N 标注不受此影响，
    需在脚本侧自行乘以同一系数（见 example）。
    """
    global _FS_SCALE
    _FS_SCALE = float(scale)


def font_scale():
    """返回当前全局字号缩放系数，供脚本侧的 ax.text 乘用。"""
    return _FS_SCALE


def use_cjk_font():
    """设置中文字体，避免图中中文显示为方块。优先 SimHei，回退微软雅黑。"""
    matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun']
    matplotlib.rcParams['axes.unicode_minus'] = False


# ============================================================
#  基本符号（以 (cx, cy) 为几何中心，w/h 为宽高）
# ============================================================
def rect(ax, cx, cy, w, h, text, fs=10):
    """矩形 = 处理框。"""
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h,
                           facecolor=FC, edgecolor=EC, lw=LW, zorder=2))
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs * _FS_SCALE,
            color='black', zorder=3)


def terminal(ax, cx, cy, w, h, text, fs=10):
    """圆角矩形 = 起止框（开始 / 结束）。"""
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                 boxstyle=f"round,pad=0.02,rounding_size={h / 2.2}",
                 facecolor=FC, edgecolor=EC, lw=LW, zorder=2))
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs * _FS_SCALE, zorder=3)


def decision(ax, cx, cy, w, h, text, fs=9.5):
    """菱形 = 判断框。分支记得用 ax.text 标注 Y/N。"""
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy),
                          (cx, cy - h / 2), (cx - w / 2, cy)],
                         closed=True, facecolor=FC, edgecolor=EC,
                         lw=LW, zorder=2))
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs * _FS_SCALE, zorder=3)


def io(ax, cx, cy, w, h, text, fs=10):
    """平行四边形 = 输入 / 输出框。"""
    sk = w * 0.16
    ax.add_patch(Polygon([(cx - w / 2 + sk, cy + h / 2), (cx + w / 2, cy + h / 2),
                          (cx + w / 2 - sk, cy - h / 2), (cx - w / 2, cy - h / 2)],
                         closed=True, facecolor=FC, edgecolor=EC,
                         lw=LW, zorder=2))
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs * _FS_SCALE, zorder=3)


# ============================================================
#  连线
# ============================================================
def line(ax, p1, p2):
    """无箭头直线。功能结构图（组织树）一律用它。"""
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='black', lw=LW, zorder=1)


def arrow(ax, p1, p2):
    """带箭头直线（p1 -> p2）。流程图用。"""
    ax.annotate('', xy=p2, xytext=p1,
                arrowprops=dict(arrowstyle='-|>', color='black', lw=LW,
                                shrinkA=0, shrinkB=0))


def poly_arrow(ax, pts):
    """折线，前面各段为直线、最后一段带箭头。用于直角回路 / 分支绕行。

    pts 为顶点列表 [(x0,y0), (x1,y1), ...]，至少两点。
    """
    for i in range(len(pts) - 2):
        line(ax, pts[i], pts[i + 1])
    arrow(ax, pts[-2], pts[-1])


# ============================================================
#  组织结构树（功能结构图）—— 连线无箭头，直角母线汇接
# ============================================================
def org_tree(root, groups, *,
             figsize=None, leaf_w=6.6, leaf_h=13, leaf_pitch=7.8,
             cat_w=15, cat_h=6, root_w=36, root_h=7,
             leaf_fs=9.5, cat_fs=11, root_fs=12.5):
    """绘制三层组织结构树：根 -> 功能组 -> 叶子模块（连线不带箭头）。

    参数
    ----
    root   : 根节点文字（可含 '\\n' 换行）。
    groups : [(组名, [叶子1, 叶子2, ...]), ...]，每组叶子数量可不同。
    其余为尺寸/字号微调，通常用默认值即可。

    返回 (fig, ax)，调用方负责 savefig。
    这是功能结构图的标准画法——与流程图的关键区别是**连线无箭头**。
    """
    import matplotlib.pyplot as plt

    leaves = [it for _, items in groups for it in items]
    n = len(leaves)

    x0 = 3
    leaf_cx = [x0 + leaf_w / 2 + i * leaf_pitch for i in range(n)]
    span_w = (leaf_cx[-1] + leaf_w / 2 + x0) if n else 40

    if figsize is None:
        figsize = (max(8, span_w / 9.0), 7.6)
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, span_w); ax.set_ylim(0, 78); ax.axis('off')

    leaf_top_y = 30
    leaf_cy = leaf_top_y - leaf_h / 2
    # 叶子（高窄盒，仿教材组织结构图样式）
    for cx, t in zip(leaf_cx, leaves):
        rect(ax, cx, leaf_cy, leaf_w, leaf_h, t, fs=leaf_fs)

    # 第二层：功能组，水平居中于其所辖叶子
    cat_cy = 47
    cat_cx = []
    spans = []
    idx = 0
    for name, items in groups:
        a, b = idx, idx + len(items)
        spans.append((a, b))
        cx = sum(leaf_cx[a:b]) / (b - a)
        cat_cx.append(cx)
        rect(ax, cx, cat_cy, cat_w, cat_h, name, fs=cat_fs)
        idx = b

    # 第一层：根，水平居中于全部功能组。
    # 关键：若根的水平落点贴近某个功能组的中心（奇数组时即正中那一组），
    # 则吸附到该组中心，使"根→母线"竖线与该组"母线→组"竖线落在同一条 x 上、
    # 重合为一条直线；否则二者会形成两条几乎共线却错开几毫米的竖线，
    # 在结构图里看起来像断裂/错位（程序设计图大忌）。
    root_cx = sum(cat_cx) / len(cat_cx)
    _near = min(cat_cx, key=lambda c: abs(c - root_cx))
    if abs(_near - root_cx) < leaf_pitch * 0.75:
        root_cx = _near
    root_cy = 64
    rect(ax, root_cx, root_cy, root_w, root_h, root, fs=root_fs)

    # 根 — 组：直角母线（无箭头）
    bus1_y = (root_cy - root_h / 2 + cat_cy + cat_h / 2) / 2
    line(ax, (root_cx, root_cy - root_h / 2), (root_cx, bus1_y))
    line(ax, (min(cat_cx), bus1_y), (max(cat_cx), bus1_y))
    for cx in cat_cx:
        line(ax, (cx, bus1_y), (cx, cat_cy + cat_h / 2))

    # 组 — 叶：每组一条直角母线（无箭头）
    for (a, b), ccx in zip(spans, cat_cx):
        grp = leaf_cx[a:b]
        bus_y = (cat_cy - cat_h / 2 + leaf_top_y) / 2
        line(ax, (ccx, cat_cy - cat_h / 2), (ccx, bus_y))
        if len(grp) > 1:
            line(ax, (min(grp), bus_y), (max(grp), bus_y))
        for cx in grp:
            line(ax, (cx, bus_y), (cx, leaf_top_y))

    return fig, ax


def org_tree4(root, groups, *, figsize=None,
              mod_w=9.0, mod_h=4.5, mod_pitch=11.0,
              sub_w=9.6, sub_h=3.3, sub_gap=0.9):
    """四层组织结构树：根 -> 功能组 -> 模块 -> 明细（连线无箭头）。

    比 org_tree 多一层"明细"，明细在模块正下方竖直堆叠、链式相连，
    适合需要把每个模块的具体操作步骤一并展示的"详细功能结构图"。

    参数
    ----
    root   : 根节点文字。
    groups : [(组名, [(模块名, [明细1, 明细2, ...]), ...]), ...]。
    返回 (fig, ax)。
    """
    import matplotlib.pyplot as plt

    modules = [(g, m, subs) for g, mods in groups for (m, subs) in mods]
    n_mod = len(modules)

    x0 = 2
    mod_cx = [x0 + mod_w / 2 + i * mod_pitch for i in range(n_mod)]
    W = mod_cx[-1] + mod_w / 2 + x0 if n_mod else 40
    H = 100

    if figsize is None:
        figsize = (W / 8.0, 11.5)
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')

    y_root, y_cat, y_mod = 94, 78, 60
    y_sub_top = 50

    # 第三层：模块
    for cx, (g, m, subs) in zip(mod_cx, modules):
        rect(ax, cx, y_mod, mod_w, mod_h, m, fs=9.5)

    # 第四层：明细（每模块下竖直链式排列）
    for cx, (g, m, subs) in zip(mod_cx, modules):
        y = y_sub_top
        line(ax, (cx, y_mod - mod_h / 2), (cx, y + sub_h / 2))
        for s in subs:
            rect(ax, cx, y, sub_w, sub_h, s, fs=8.5)
            y_next = y - (sub_h + sub_gap)
            if s != subs[-1]:
                line(ax, (cx, y - sub_h / 2), (cx, y_next + sub_h / 2))
            y = y_next

    # 第二层：功能组
    cat_w, cat_h = 12, 6
    idx = 0
    cat_cx = []
    for g, mods in groups:
        a, b = idx, idx + len(mods)
        cx = sum(mod_cx[a:b]) / (b - a)
        cat_cx.append(cx)
        rect(ax, cx, y_cat, cat_w, cat_h, g, fs=11)
        bus_y = (y_cat - cat_h / 2 + y_mod + mod_h / 2) / 2
        line(ax, (cx, y_cat - cat_h / 2), (cx, bus_y))
        grp = mod_cx[a:b]
        if len(grp) > 1:
            line(ax, (min(grp), bus_y), (max(grp), bus_y))
        for mx in grp:
            line(ax, (mx, bus_y), (mx, y_mod + mod_h / 2))
        idx = b

    # 第一层：根（同 org_tree：根落点贴近某组中心时吸附，使两段竖线重合为一条）
    root_cx = sum(cat_cx) / len(cat_cx)
    _near = min(cat_cx, key=lambda c: abs(c - root_cx))
    if abs(_near - root_cx) < mod_pitch * 0.75:
        root_cx = _near
    rect(ax, root_cx, y_root, 34, 7, root, fs=13)
    bus1_y = (y_root - 3.5 + y_cat + cat_h / 2) / 2
    line(ax, (root_cx, y_root - 3.5), (root_cx, bus1_y))
    line(ax, (min(cat_cx), bus1_y), (max(cat_cx), bus1_y))
    for cx in cat_cx:
        line(ax, (cx, bus1_y), (cx, y_cat + cat_h / 2))

    return fig, ax
