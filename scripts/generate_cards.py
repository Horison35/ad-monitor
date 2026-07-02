#!/usr/bin/env python3
"""
АД-Монитор v11.0 — Split Cards v2 (text overlap fixed)
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import matplotlib.patheffects as pe
import numpy as np
import textwrap
import warnings
warnings.filterwarnings('ignore')

plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.unicode_minus': False})

# ── Palette ──────────────────────────────────────────────────────────────────
BG      = '#0d0d1a'
BG2     = '#13132a'
BG3     = '#1a1a35'
CYAN    = '#00e5ff'
MAGENTA = '#ff2d78'
YELLOW  = '#ffd600'
GREEN   = '#00e676'
PURPLE  = '#b388ff'
ORANGE  = '#ff9100'
WHITE   = '#ffffff'
GREY    = '#8888aa'
GRID    = '#1e1e3a'

TYPE_COLORS = {
    'Управление':       CYAN,
    'Конфликт':         MAGENTA,
    'Законодательство': GREEN,
    'Данные':           YELLOW,
    'Санкция':          ORANGE,
    'Скандал':          PURPLE,
    'Стратегия':        '#40c4ff',
}

# ── Data ─────────────────────────────────────────────────────────────────────
events = [
    ('17.06', 'Управление',       'WADA',             'WADA ExCo: независимое тестирование'),
    ('17.06', 'Управление',       'WADA',             'WADA: ревизия реформ 2022'),
    ('17.06', 'Конфликт',         'USADA',            'USADA: план WADA — опасный шаг'),
    ('17.06', 'Конфликт',         'США / ONDCP',      'Белый дом: письмо за USADA'),
    ('19.06', 'Данные',           'РУСАДА',           'Реестр обновлён, 315 спортсменов'),
    ('22.06', 'Санкция',          'CAS / ITA',        'Асанидзе — 4 года, остарин'),
    ('22.06', 'Скандал',          'NADA (Герм.)',      'Швацер — новое дело, ЭПО'),
    ('23.06', 'Санкция',          'ITIA',             'Вондроушова — 4 года'),
    ('24.06', 'Законодательство', 'Россия',           'Путин подписал ФЗ об АД'),
    ('24.06', 'Данные',           'РУСАДА / КП',      '37 фигуристов протестированы'),
    ('24.06', 'Санкция',          'ITA / W.Boxing',   'Тегшжаргал — 2 года'),
    ('25.06', 'Стратегия',        'FISU',             'FISU CMI: стратегия АД'),
]

intl_sanctions = [
    ('М. Вондроушова', 'Чехия',    'Теннис',         'Отказ от пробы',  '4 года',  'ITIA',          '23.06'),
    ('К. Асанидзе',   'Грузия',   'Тяж. атлетика',  'Остарин (S1)',    '4 года',  'CAS / ITA',     '22.06'),
    ('Э. Тегшжаргал', 'Монголия', 'Бокс',            '3× whereabouts', '2 года',  'ITA / W.Boxing','24.06'),
]

rus_sanctions = [
    ('А. Романович', 'Самбо',               'Фуросемид (S5)',               '2 года', '05.05.2026', 'РУСАДА'),
    ('А. Ятманкин',  'Бодибилдинг',         'Отказ от сдачи пробы (п.4.3)', '4 года', '25.03.2026', 'РУСАДА'),
    ('А. Гиниятов',  'Водное поло',         'Метаболит ТГК (S8)',           '2 года', '20.04.2026', 'РУСАДА'),
    ('Д. Фоминская', 'Гребля (байд./кан.)', '19-норандростерон (S1.1)',     '3 года', '23.04.2026', 'РУСАДА'),
]

sport_counts = {
    'Бодибилдинг':   55,
    'Спорт. борьба': 48,
    'Пауэрлифтинг':  32,
    'Бокс':          28,
    'Дзюдо':         22,
    'Тяж. атлетика': 18,
    'Плавание':       8,
    'Самбо':          7,
    'Гребля':         4,
    'Водное поло':    2,
}

type_counts = {}
for ev in events:
    type_counts[ev[1]] = type_counts.get(ev[1], 0) + 1

sport_col_map = {
    'Самбо':               '#ff6e40',
    'Бодибилдинг':         ORANGE,
    'Водное поло':         CYAN,
    'Гребля (байд./кан.)': GREEN,
}


def save(fig, name):
    fig.savefig(f'/home/ubuntu/{name}', dpi=150, bbox_inches='tight',
                facecolor=BG, edgecolor='none')
    plt.close(fig)
    print(f'Saved: {name}')


# ═══════════════════════════════════════════════════════════════════════════════
# CARD 1 — KPI + Timeline
# ═══════════════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 8), facecolor=BG)

# Header
ax_h = fig.add_axes([0, 0.90, 1, 0.10])
ax_h.set_facecolor(BG)
ax_h.axis('off')
ax_h.text(0.5, 0.70, 'АД-МОНИТОР v11.0  ·  ХРОНОЛОГИЯ СОБЫТИЙ  17–25 июня 2026',
          transform=ax_h.transAxes, ha='center', va='center',
          fontsize=16, fontweight='bold', color=CYAN,
          path_effects=[pe.withStroke(linewidth=4, foreground=BG)])
ax_h.text(0.5, 0.18,
          'Источники: WADA · ITA · CAS · USADA · ITIA · РУСАДА · kremlin.ru · FISU',
          transform=ax_h.transAxes, ha='center', va='center', fontsize=9, color=GREY)

# KPI cards — wider spacing
kpi_data = [
    ('12',     'Событий\nпериода',    CYAN),
    ('3',      'Межд.\nсанкций',      ORANGE),
    ('4',      'Рос.\nсанкций',       MAGENTA),
    ('4 года', 'Макс.\nсанкция',      YELLOW),
    ('1',      'Новый закон\nРоссии', GREEN),
    ('315',    'В реестре\nРУСАДА',   PURPLE),
]
kpi_w, kpi_h = 0.13, 0.22
kpi_y = 0.64
kpi_gap = 0.016
total_w = len(kpi_data) * kpi_w + (len(kpi_data)-1) * kpi_gap
kpi_x0 = (1 - total_w) / 2
for i, (val, lbl, col) in enumerate(kpi_data):
    ax_k = fig.add_axes([kpi_x0 + i*(kpi_w+kpi_gap), kpi_y, kpi_w, kpi_h])
    ax_k.set_facecolor(BG3)
    for sp in ax_k.spines.values():
        sp.set_edgecolor(col); sp.set_linewidth(2)
    ax_k.set_xticks([]); ax_k.set_yticks([])
    ax_k.text(0.5, 0.60, val, transform=ax_k.transAxes, ha='center', va='center',
              fontsize=20, fontweight='bold', color=col,
              path_effects=[pe.withStroke(linewidth=3, foreground=BG3)])
    ax_k.text(0.5, 0.17, lbl, transform=ax_k.transAxes, ha='center', va='center',
              fontsize=8.5, color=GREY)

# Timeline — more vertical space, smaller fonts
ax_tl = fig.add_axes([0.015, 0.04, 0.97, 0.57])
ax_tl.set_facecolor(BG2)
for sp in ax_tl.spines.values():
    sp.set_edgecolor(GRID)
ax_tl.set_xlim(-0.3, len(events)+0.3)
ax_tl.set_ylim(0, 3.2)
ax_tl.set_xticks([]); ax_tl.set_yticks([])

# centre line
ax_tl.axhline(1.3, color=GREY, lw=1.2, alpha=0.35, xmin=0.01, xmax=0.99)

for i, (date, etype, org, desc) in enumerate(events):
    x = i + 0.5
    col = TYPE_COLORS.get(etype, WHITE)

    # dot on line
    ax_tl.plot(x, 1.3, 'o', color=col, markersize=10, zorder=5,
               markeredgecolor=BG, markeredgewidth=1.5)

    # date below line
    ax_tl.text(x, 0.15, date, ha='center', va='bottom', fontsize=7,
               color=GREY, fontweight='bold')

    # type label above line (top)
    ax_tl.text(x, 3.05, etype, ha='center', va='top', fontsize=7,
               color=col, fontweight='bold')

    # org label
    ax_tl.text(x, 2.60, org, ha='center', va='top', fontsize=6.5,
               color=WHITE, alpha=0.85)

    # description — wrap to 18 chars to avoid overlap
    wrapped = textwrap.fill(desc, width=16)
    ax_tl.text(x, 1.55, wrapped, ha='center', va='bottom', fontsize=5.5,
               color=GREY, linespacing=1.3)

    # connector
    ax_tl.plot([x, x], [1.3, 2.45], color=col, lw=0.7, alpha=0.3)

save(fig, 'card_01_kpi_timeline.png')


# ═══════════════════════════════════════════════════════════════════════════════
# CARD 2 — Charts
# ═══════════════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 9), facecolor=BG)

# Header
ax_h = fig.add_axes([0, 0.92, 1, 0.08])
ax_h.set_facecolor(BG); ax_h.axis('off')
ax_h.text(0.5, 0.60, 'АД-МОНИТОР v11.0  ·  АНАЛИТИКА ПЕРИОДА  17–25 июня 2026',
          transform=ax_h.transAxes, ha='center', va='center',
          fontsize=15, fontweight='bold', color=CYAN,
          path_effects=[pe.withStroke(linewidth=4, foreground=BG)])

# Donut — event types
ax_d = fig.add_axes([0.03, 0.10, 0.24, 0.78])
ax_d.set_facecolor(BG2)
for sp in ax_d.spines.values(): sp.set_edgecolor(GRID)
ax_d.set_title('Типы событий', color=CYAN, fontsize=11,
               fontweight='bold', pad=10, loc='left')
d_labels = list(type_counts.keys())
d_vals   = list(type_counts.values())
d_colors = [TYPE_COLORS.get(l, GREY) for l in d_labels]
wedges, _, autotexts = ax_d.pie(
    d_vals, colors=d_colors, autopct='%1.0f%%', startangle=90,
    wedgeprops=dict(width=0.52, edgecolor=BG, linewidth=2),
    pctdistance=0.76)
for at in autotexts:
    at.set_fontsize(8); at.set_color(BG); at.set_fontweight('bold')
patches = [mpatches.Patch(color=d_colors[i], label=f'{d_labels[i]} ({d_vals[i]})')
           for i in range(len(d_labels))]
ax_d.legend(handles=patches, loc='lower center', bbox_to_anchor=(0.5, -0.26),
            ncol=2, fontsize=8, frameon=False, labelcolor=WHITE)

# Horizontal bars — RUSADA sports
ax_b = fig.add_axes([0.32, 0.10, 0.34, 0.78])
ax_b.set_facecolor(BG2)
for sp in ax_b.spines.values(): sp.set_edgecolor(GRID)
ax_b.set_title('Виды спорта в реестре РУСАДА (19.06.2026)',
               color=CYAN, fontsize=11, fontweight='bold', pad=10, loc='left')
s_sorted = sorted(sport_counts.items(), key=lambda x: x[1], reverse=True)
s_names  = [s[0] for s in s_sorted]
s_vals   = [s[1] for s in s_sorted]
bar_cols = [MAGENTA, ORANGE, YELLOW, CYAN, GREEN, PURPLE,
            '#40c4ff', '#ff6e40', '#b9f6ca', '#ea80fc']
bars = ax_b.barh(s_names, s_vals, color=bar_cols[:len(s_names)],
                 edgecolor=BG, linewidth=0.8, height=0.6)
for bar, val in zip(bars, s_vals):
    ax_b.text(bar.get_width() + 0.6, bar.get_y() + bar.get_height()/2,
              str(val), va='center', ha='left', fontsize=9,
              color=WHITE, fontweight='bold')
ax_b.set_xlim(0, max(s_vals) * 1.18)
ax_b.tick_params(colors=GREY, labelsize=9)
ax_b.grid(axis='x', color=GRID, lw=0.5, alpha=0.6)
ax_b.invert_yaxis()

# Vertical bars — sanction durations
ax_dur = fig.add_axes([0.70, 0.10, 0.28, 0.78])
ax_dur.set_facecolor(BG2)
for sp in ax_dur.spines.values(): sp.set_edgecolor(GRID)
ax_dur.set_title('Сроки санкций (период)', color=CYAN,
                 fontsize=11, fontweight='bold', pad=10, loc='left')
dur_names = [
    'Вондроушова\n(Теннис)',
    'Асанидзе\n(Тяж.атл.)',
    'Тегшжаргал\n(Бокс)',
    'Горбачёв\n(Л/а)',
    'Ятманкин\n(Бодиб.)',
    'Фоминская\n(Гребля)',
    'Романович\n(Самбо)',
    'Гиниятов\n(Вод.поло)',
]
dur_vals  = [4, 4, 2, 5, 4, 3, 2, 2]
dur_cols  = [CYAN, ORANGE, YELLOW, MAGENTA, ORANGE, GREEN, '#ff6e40', '#40c4ff']
bars2 = ax_dur.bar(range(len(dur_names)), dur_vals,
                   color=dur_cols, edgecolor=BG, lw=0.8, width=0.6)
for j, (bar, val) in enumerate(zip(bars2, dur_vals)):
    ax_dur.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.08,
                f'{val} г.', ha='center', va='bottom',
                fontsize=8.5, color=WHITE, fontweight='bold')
ax_dur.set_xticks(range(len(dur_names)))
ax_dur.set_xticklabels(dur_names, fontsize=7.5, color=GREY)
ax_dur.set_ylim(0, max(dur_vals) * 1.28)
ax_dur.tick_params(axis='y', colors=GREY, labelsize=8)
ax_dur.grid(axis='y', color=GRID, lw=0.5, alpha=0.6)
ax_dur.set_ylabel('Лет', color=GREY, fontsize=9)

save(fig, 'card_02_charts.png')


# ═══════════════════════════════════════════════════════════════════════════════
# CARD 3 — International sanctions table
# ═══════════════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(20, 6.5), facecolor=BG)

ax_h = fig.add_axes([0, 0.88, 1, 0.12])
ax_h.set_facecolor(BG); ax_h.axis('off')
ax_h.text(0.5, 0.65, 'АД-МОНИТОР v11.0  ·  МЕЖДУНАРОДНЫЕ САНКЦИИ  17–25 июня 2026',
          transform=ax_h.transAxes, ha='center', va='center',
          fontsize=15, fontweight='bold', color=CYAN,
          path_effects=[pe.withStroke(linewidth=4, foreground=BG)])

ax_it = fig.add_axes([0.03, 0.12, 0.94, 0.73])
ax_it.set_facecolor(BG2)
for sp in ax_it.spines.values(): sp.set_edgecolor(GRID)
ax_it.axis('off')

# Column positions and widths — evenly spaced
i_headers = ['Спортсмен', 'Страна', 'Вид спорта', 'Нарушение', 'Санкция', 'Орган', 'Дата']
i_cx      = [0.02, 0.18, 0.30, 0.45, 0.65, 0.76, 0.91]

for hdr, cx in zip(i_headers, i_cx):
    ax_it.text(cx, 0.93, hdr, transform=ax_it.transAxes,
               ha='left', va='top', fontsize=10.5, fontweight='bold', color=CYAN)
ax_it.plot([0.01, 0.99], [0.85, 0.85], color=CYAN, lw=0.8, alpha=0.5,
           transform=ax_it.transAxes)

row_h = 0.26
for i, (name, country, sport, viol, sanc, org, date) in enumerate(intl_sanctions):
    y = 0.79 - i * row_h
    bg = BG3 if i % 2 == 0 else BG2
    ax_it.add_patch(FancyBboxPatch((0.005, y - 0.10), 0.99, row_h - 0.03,
                                   boxstyle='round,pad=0.005',
                                   facecolor=bg, edgecolor=GRID, lw=0.5,
                                   transform=ax_it.transAxes))
    row_d = [name, country, sport, viol, sanc, org, date]
    row_c = [WHITE, GREY, WHITE, GREY, YELLOW, CYAN, GREY]
    for val, cx, rc in zip(row_d, i_cx, row_c):
        ax_it.text(cx, y + 0.02, val, transform=ax_it.transAxes,
                   ha='left', va='center', fontsize=10, color=rc)

# RRS footer
rrs = [('М. Вондроушова', '10.0', 'Высокий',     YELLOW),
       ('К. Асанидзе',    '14.0', 'Критический', MAGENTA),
       ('Э. Тегшжаргал',  '11.4', 'Высокий',     ORANGE)]
fig.text(0.03, 0.05, 'Reputation Risk Score (RRS):', fontsize=8.5,
         color=GREY, fontweight='bold')
x_rrs = 0.24
for name, score, level, col in rrs:
    fig.text(x_rrs, 0.05, f'{name}: {score} ({level})', fontsize=8.5, color=col)
    x_rrs += 0.26

save(fig, 'card_03_intl_sanctions.png')


# ═══════════════════════════════════════════════════════════════════════════════
# CARD 4 — Russian sanctions table
# ═══════════════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(20, 7.5), facecolor=BG)

ax_h = fig.add_axes([0, 0.88, 1, 0.12])
ax_h.set_facecolor(BG); ax_h.axis('off')
ax_h.text(0.5, 0.70,
          'АД-МОНИТОР v11.0  ·  РОССИЙСКИЕ САНКЦИИ  (новые в реестре РУСАДА, 19.06.2026)',
          transform=ax_h.transAxes, ha='center', va='center',
          fontsize=14, fontweight='bold', color=MAGENTA,
          path_effects=[pe.withStroke(linewidth=4, foreground=BG)])
ax_h.text(0.5, 0.20,
          'Только спортсмены, впервые появившиеся в реестре в окне мониторинга 17–25 июня 2026',
          transform=ax_h.transAxes, ha='center', va='center', fontsize=8.5, color=GREY)

ax_rt = fig.add_axes([0.03, 0.13, 0.94, 0.72])
ax_rt.set_facecolor(BG2)
for sp in ax_rt.spines.values(): sp.set_edgecolor(GRID)
ax_rt.axis('off')

r_headers = ['Спортсмен', 'Вид спорта', 'Нарушение', 'Санкция', 'Дата начала', 'Орган']
r_cx      = [0.02, 0.22, 0.44, 0.70, 0.82, 0.93]

for hdr, cx in zip(r_headers, r_cx):
    ax_rt.text(cx, 0.93, hdr, transform=ax_rt.transAxes,
               ha='left', va='top', fontsize=10.5, fontweight='bold', color=MAGENTA)
ax_rt.plot([0.01, 0.99], [0.85, 0.85], color=MAGENTA, lw=0.8, alpha=0.5,
           transform=ax_rt.transAxes)

row_h_r = 0.20
for i, (name, sport, viol, sanc, date, org) in enumerate(rus_sanctions):
    y = 0.80 - i * row_h_r
    bg = BG3 if i % 2 == 0 else BG2
    ax_rt.add_patch(FancyBboxPatch((0.005, y - 0.08), 0.99, row_h_r - 0.03,
                                   boxstyle='round,pad=0.005',
                                   facecolor=bg, edgecolor=GRID, lw=0.5,
                                   transform=ax_rt.transAxes))
    sc = sport_col_map.get(sport, GREY)
    row_d = [name, sport, viol, sanc, date, org]
    row_c = [WHITE, sc, GREY, YELLOW, GREY, GREY]
    for val, cx, rc in zip(row_d, r_cx, row_c):
        ax_rt.text(cx, y + 0.02, val, transform=ax_rt.transAxes,
                   ha='left', va='center', fontsize=10, color=rc)

# Sport legend in footer
fig.text(0.03, 0.055, 'Виды спорта:', fontsize=8.5, color=GREY, fontweight='bold')
lx = 0.16
for sport, col in sport_col_map.items():
    rect = plt.Rectangle((lx, 0.035), 0.012, 0.030,
                          facecolor=col, transform=fig.transFigure, clip_on=False)
    fig.add_artist(rect)
    fig.text(lx + 0.015, 0.052, sport, fontsize=8.5, color=col)
    lx += 0.21

save(fig, 'card_04_rus_sanctions.png')


# ═══════════════════════════════════════════════════════════════════════════════
# CARD 5 — Analytics & Risks
# ═══════════════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(22, 8.5), facecolor=BG)

ax_h = fig.add_axes([0, 0.90, 1, 0.10])
ax_h.set_facecolor(BG); ax_h.axis('off')
ax_h.text(0.5, 0.60, 'АД-МОНИТОР v11.0  ·  АНАЛИТИКА И РИСКИ  17–25 июня 2026',
          transform=ax_h.transAxes, ha='center', va='center',
          fontsize=15, fontweight='bold', color=CYAN,
          path_effects=[pe.withStroke(linewidth=4, foreground=BG)])

insights = [
    (MAGENTA, 'ИНСТИТУЦИОНАЛЬНЫЙ\nКРИЗИС',
     'Конфликт WADA vs USADA вышел на уровень\n'
     'правительств. Белый дом открыто поддержал\n'
     'USADA — риск раскола глобальной АД-системы\n'
     'перед Олимпиадой.\n\n'
     'RRS для спонсоров USADA-атлетов: ВЫСОКИЙ'),
    (ORANGE, 'ДОМИНАЦИЯ\nБОДИБИЛДИНГА В РФ',
     '55 дисквалификаций (17% реестра РУСАДА).\n'
     'Преобладают анаболические стероиды (S1.1)\n'
     'и прямые отказы от сдачи проб (п.4.3).\n\n'
     'Репутационный риск ФББР: КРИТИЧЕСКИЙ'),
    (GREEN, 'ГАРМОНИЗАЦИЯ\nЗАКОНОДАТЕЛЬСТВА РФ',
     'ФЗ от 24.06.2026 — полное приведение норм\n'
     'РФ в соответствие с Кодексом WADA.\n\n'
     'Позитивный сигнал для международного\n'
     'спортивного маркетинга и переговоров\n'
     'о допуске российских спортсменов.'),
    (CYAN, 'ТЕННИС:\nПРЕЦЕДЕНТ ВОНДРОУШОВОЙ',
     '4 года за отказ от пробы — максимальная\n'
     'санкция ITIA за последние 3 года.\n\n'
     'Усиление whereabouts-контроля в туре WTA.\n'
     'Риск для спонсоров экс-чемпионки\n'
     'Уимблдона: ВЫСОКИЙ (RRS 10.0)'),
]

n = len(insights)
card_w = 0.215
gap = (1.0 - 0.04 - n * card_w) / (n - 1)
for i, (col, title, body) in enumerate(insights):
    x = 0.02 + i * (card_w + gap)
    ax_c = fig.add_axes([x, 0.07, card_w, 0.80])
    ax_c.set_facecolor(BG3)
    for sp in ax_c.spines.values():
        sp.set_edgecolor(col); sp.set_linewidth(2)
    ax_c.axis('off')
    # title
    ax_c.text(0.5, 0.93, title, transform=ax_c.transAxes,
              ha='center', va='top', fontsize=9.5, fontweight='bold', color=col,
              linespacing=1.4)
    ax_c.plot([0.05, 0.95], [0.80, 0.80], color=col, lw=0.8, alpha=0.5,
              transform=ax_c.transAxes)
    # body — pre-wrapped, left-aligned
    ax_c.text(0.07, 0.76, body, transform=ax_c.transAxes,
              ha='left', va='top', fontsize=8.5, color=WHITE,
              linespacing=1.55)

fig.text(0.5, 0.018,
         'RRS = Срок × Коэф. нарушения × Риск вида спорта  |  '
         'Отказ: ×3.5  |  Применение: ×2.0  |  АД-Монитор v11.0',
         ha='center', fontsize=7.5, color=GREY)

save(fig, 'card_05_analytics.png')

print('\nAll 5 cards regenerated successfully.')
