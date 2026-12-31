"""Draws the interface's icons. Run from the repo root (see game/assets/README.md):

    python tools/art/ui/icons.py /tmp/icons game/assets/ui/icons            # all of them
    python tools/art/ui/icons.py /tmp/icons game/assets/ui/icons mend brace   # only these

One function an icon. The ones in GROUND are painted on a coloured square, for the action bar and
for effects; the rest keep their own outline, for gear, whose square is drawn by the game in the
colour of its rarity.
"""
import sys, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icon_kit import *

ICONS, GROUND = {}, {}


def icon(*names, on=None):
    def add(f):
        for n in names:
            ICONS[n] = f
            if on:
                GROUND[n] = on
        return f
    return add


# ---------- things used more than once

def shield(at=(0, 0, 0), turn=(0, 0, 0), size=1.0, face='paint:3E6E9E', trim='steel', boss='brass'):
    with Group(at, turn, size):
        half = curve([(.78, .8), (.8, .3), (.66, -.25), (.36, -.72), (0, -1.02)], 8)
        half = [(x, z) for x, _, z in curve([(0, .8), (.4, .84), (.78, .92)], 6)] + [(x, z) for x, _, z in half]
        o = half + [(-x, z) for x, z in reversed(half[1:-1])]
        plate(trim, o, .1, .05)
        plate(face, [(x * .84, z * .84 + .01) for x, z in o], .1, .03, at=(0, -.09, 0))
        ball(boss, (0, -.16, .06), (.24, .16, .24))
        ring(boss, .3, .035, (0, -.17, .06))
        for x, z in ((-.62, .7), (.62, .7), (-.62, .12), (.62, .12), (0, -.84)):
            ball(boss, (x, -.1, z), .06)


def round_shield(at=(0, 0, 0), turn=(0, 0, 0), size=1.0, face='wood'):
    with Group(at, turn, size):
        lathe(face, [(0, .16), (.5, .1), (.86, 0), (.86, -.08), (0, -.08)], turn=(90, 0, 0))
        ring('steel', .88, .085, (0, 0, 0))
        lathe('brass', [(0, .42), (.16, .36), (.28, .2), (.34, .12), (.34, .08)], turn=(90, 0, 0))
        for k in range(8):
            a = k / 8 * math.tau
            ball('brass', (.66 * math.cos(a), -.1, .66 * math.sin(a)), .05)


def lantern(at=(0, 0, 0), turn=(0, 0, 0), size=1.0, metal='brass', flame='FFC454', power=120):
    with Group(at, turn, size):
        lathe(metal, [(0, -.86), (.52, -.86), (.56, -.78), (.46, -.68), (.42, -.6)])
        lathe(metal, [(.46, .42), (.52, .48), (.3, .66), (.16, .74), (.16, .82), (0, .84)])
        lathe('glow:%s*2.2' % flame, [(.3, -.58), (.37, -.2), (.37, .1), (.3, .4)])
        for k in range(6):
            a = k / 6 * math.tau + .3
            tube(metal, [(.43 * math.cos(a), .43 * math.sin(a), -.64), (.47 * math.cos(a), .47 * math.sin(a), -.1), (.43 * math.cos(a), .43 * math.sin(a), .46)], .035)
        ring(metal, .2, .04, (0, 0, .98))
        flame_shape((0, -.42, -.08), .42, 'FFF2C0')
        lamp_at((0, -.9, -.1), flame, power)


def flame_shape(at=(0, 0, 0), size=1.0, color='FFC454', k=5, depth=.16):
    o = smooth2([(0, 1.0), (.2, .55), (.46, .1), (.42, -.42), (.0, -.7), (-.42, -.42), (-.46, .02), (-.18, .4)], 8)
    plate('glow:%s*%s' % (color, k), o, depth, .1, at=at, size=size)


def harpoon(at=(0, 0, 0), turn=(0, 0, 0), size=1.0, shaft='wood', head='steel', long=1.5):
    with Group(at, turn, size):
        tube(shaft, [(0, -long), (0, .62)], .055)
        rope([(math.cos(a * 9) * .075, math.sin(a * 9) * .075, .3 + a * .3) for a in np.linspace(0, 1, 30)], .025)
        plate(head, [(0, 1.42), (.16, 1.0), (.3, .62), (.3, .5), (.1, .72), (.07, .5), (-.07, .5), (-.1, .72), (-.3, .5), (-.3, .62), (-.16, 1.0)], .06, .025)


def cutlass(at=(0, 0, 0), turn=(0, 0, 0), size=1.0):
    with Group(at, turn, size):
        o = [(-.09, -.38), (-.13, .1), (-.1, .6), (.02, 1.02), (.26, 1.4), (.3, .98), (.24, .5), (.14, .05), (.1, -.38)]
        plate('steel', smooth2(o, 5), .035, .022)
        tube('leather', [(0, -.46), (.0, -.98)], .085)
        tube('brass', curve([(-.2, -.42), (.1, -.42), (.36, -.5), (.4, -.76), (.22, -.98), (.02, -1.02)]), .05)
        plate('brass', smooth2([(-.3, -.42), (.0, -.5), (.38, -.44), (.3, -.36), (-.2, -.34)], 5), .16, .04)
        ball('brass', (0, 0, -1.04), .1)


def wave(at=(0, 0, 0), size=1.0, m='water:2F9C9C', foam='bone', turn=(0, 0, 0)):
    with Group(at, turn, size):
        o = smooth2([(-1.2, -.7), (-1.1, -.1), (-.7, .5), (-.05, .82), (.5, .62), (.62, .2), (.4, .02), (.2, .16), (.28, .34), (.12, .44), (-.12, .22), (-.08, -.18), (.3, -.46), (1.2, -.5), (1.2, -.8)], 7)
        plate(m, o, .4, .08)
        tube(foam, curve([(-1.0, -.24, .16), (-.62, -.28, .6), (-.02, -.28, .88), (.56, -.28, .64), (.66, -.28, .18), (.4, -.28, .0), (.22, -.28, .14)]), .06, lambda t: .4 + 1.0 * t)
        for x, z, r in ((.72, .42, .06), (.86, .7, .045), (.6, .86, .05), (.92, .16, .05), (.2, 1.02, .045)):
            ball(foam, (x, -.25, z), r)


def arc(color, R=.95, start=200, part=.45, k=3, r=.07, at=(0, -.3, 0), turn=(0, 0, 0)):
    ring('glow:%s*%s' % (color, k), R, r, at, turn, 1, part, lambda t: math.sin(t * math.pi) ** .7 * (0.35 + t), start)


def sparks(color, spots, k=5):
    for x, z, r in spots:
        plate('glow:%s*%s' % (color, k), star(4, r, r * .28), .02, .01, at=(x, -.6, z))


def rays(color, n=12, r0=.55, r1=1.3, w=.07, k=1.6, y=.5, turn=0):
    for i in range(n):
        a = i / n * math.tau + math.radians(turn)
        e = r1 if i % 2 == 0 else r0 + (r1 - r0) * .62
        c, s = math.cos(a), math.sin(a)
        plate('glow:%s*%s' % (color, k), [(c * r0 - s * w, s * r0 + c * w), (c * e, s * e), (c * r0 + s * w, s * r0 - c * w)], .01, .004, at=(0, y, 0))


def chain(pts, r=.12, m='iron', t=.035):
    P = curve(pts, 30)
    d, last, i = 0, np.array(P[0]), 0
    for p in P[1:]:
        p = np.array(p); step = np.linalg.norm(p - last)
        d += step
        if d >= r * 1.45:
            d = 0
            a = math.degrees(math.atan2(p[2] - last[2], p[0] - last[0]))
            with Group(tuple(p), (0, -a, 0)):
                if i % 2 == 0:
                    ring(m, r, t, size=(1.15, 1, .72))
                else:
                    ring(m, r, t, turn=(90, 0, 0), size=(1.15, 1, .72))
            i += 1
        last = p


# ---------- the Gatewarden

STEEL_, PLUM, GOLDEN, LAMP, KELP_, FIRE = '3F7FB8', 'A83E70', 'C89428', 'C88A2C', '3E9A50', 'C4481C'


@icon('strike', on=STEEL_)
def _():
    round_shield((-.12, 0, -.05), (0, 0, 38), .95)
    arc('BFE4FF', 1.12, -60, .36, 3, .09)
    sparks('FFF0C0', [(.92, .55, .34), (.62, .95, .18), (1.05, .1, .16)])


@icon('sweep', on=STEEL_)
def _():
    pts = curve([(-1.05, -.2), (-.75, .55), (.0, .85), (.8, .5), (.95, -.2), (.45, -.7), (-.2, -.62)], 16)
    rope(pts, .15)
    ball('iron', (-.42, 0, -.55), .34)
    ring('iron', .13, .05, (-.2, -.1, -.3), (0, 40, 0))
    arc('9AD4FF', 1.2, 200, .6, 2.6, .07)


@icon('challenge', on=STEEL_)
def _():
    # the pilot's horn, hailing
    pts = curve([(-1.05, .55), (-.85, .05), (-.4, -.32), (.1, -.25), (.42, .12)], 14)
    tube('bone', pts, .3, lambda t: .28 + .75 * t ** 1.3)
    lathe('brass', [(.24, 0), (.3, .06), (.42, .3), (.46, .34), (.4, .34), (.24, .1)], (.36, 0, .05), (0, 38, 0))
    ring('brass', .16, .05, (-.62, 0, -.16), (0, 0, 60))
    tube('brass', [(-1.12, .72), (-1.02, .48)], .1)
    for i, R in enumerate((.35, .62, .9)):
        arc('FFE08A', R, 12, .16, 3.5, .06, (.5, -.3, .22))


@icon('bash', on=STEEL_)
def _():
    shield((-.3, 0, -.1), (8, -14, 30), .92)
    plate('glow:FFE9A8*4', star(8, .62, .24, 10), .04, .02, at=(.62, -.55, .28))
    plate('glow:FFFFFF*6', star(8, .34, .14, 0), .04, .02, at=(.62, -.62, .28))


@icon('brace', on=STEEL_)
def _():
    # an anchor, dug in
    with Group((0, 0, .02)):
        tube('iron', [(0, .62), (0, -.8)], .11)
        ring('iron', .2, .07, (0, 0, .8))
        tube('iron', [(-.42, .44), (.42, .44)], .08)
        ball('iron', (-.44, 0, .44), .11); ball('iron', (.44, 0, .44), .11)
        tube('iron', curve([(-.86, -.2), (-.66, -.62), (0, -.88), (.66, -.62), (.86, -.2)]), .11)
        for s in (-1, 1):
            plate('iron', [(s * .86, .1), (s * 1.08, -.28), (s * .66, -.3)], .14, .04)
        rope(curve([(.16, -.1, .8), (.5, -.2, .7), (.3, -.2, .2), (-.24, -.22, .05), (-.34, -.2, -.3), (.1, -.24, -.42), (.5, -.2, -.36)]), .07)


@icon('unbreakable', on='2F8C96')
def _():
    # the sea wall holds
    for r, z in enumerate((-.8, -.42, -.04, .34)):
        for k in range(4):
            x = -.98 + k * .62 + (.3 if r % 2 else 0)
            box('stone', (x * .9, .1, z), (.52, .5, .33), bevel=.07)
    wave((.25, -.42, .1), .82, 'water:39B7B2', turn=(0, 0, 0))


# ---------- the Lamplighter

@icon('mend', on=LAMP)
def _():
    rays('FFD884', 14, .5, 1.45, .09, .9)
    lantern((0, 0, -.08), (0, 7, 0), .98)


@icon('quick', on=LAMP)
def _():
    plate('glow:FFF6D8*7', star(4, 1.05, .2, 0), .05, .02, at=(0, -.2, 0))
    plate('glow:FFC24E*3', star(4, .72, .2, 45), .05, .02)
    ball('glow:FFFFFF*9', (0, -.3, 0), .2)
    ring('glow:FFB23E*2', .78, .035)
    sparks('FFE9B0', [(-.78, .68, .2), (.8, -.6, .24), (.72, .78, .13), (-.7, -.76, .14)])


@icon('rebuke', on=LAMP)
def _():
    # a bolt of lamplight, flung
    for r, c, k, y in ((.42, 'E07A18', 2, .1), (.29, 'FFC04E', 4, -.1), (.15, 'FFFFFF', 9, -.25)):
        ball('glow:%s*%s' % (c, k), (.5, y, .5), r)
        for a, L in ((225, 1.9), (212, 1.35), (238, 1.45)):
            t = math.radians(a)
            tube('glow:%s*%s' % (c, k), [(.5, y, .5), (.5 + L * math.cos(t), y, .5 + L * math.sin(t))], r * .92, lambda t: (1 - t) ** .8)
    sparks('FFF0C0', [(-.55, .65, .26), (.62, -.5, .32), (1.0, 1.0, .2)])


@icon('purify', on='B98A3A')
def _():
    # a curse's chain, broken by light
    chain([(-1.15, -.75), (-.75, -.45), (-.28, -.18)], .24, 'iron', .07)
    chain([(1.15, .8), (.75, .5), (.3, .2)], .24, 'iron', .07)
    plate('glow:FFF3C8*6', star(6, .62, .2, 0), .05, .02, at=(0, -.35, 0))
    ring('glow:C9A2FF*2', .9, .03, (0, .2, 0))


@icon('ward', on='2F9088')
def _():
    shield((0, .1, 0), (0, 0, 0), 1.02, 'paint:2C7C78', 'brass')
    lantern((0, -.45, .04), (0, 0, 0), .5, power=60)


@icon('sanctuary', on=LAMP)
def _():
    rays('FFD884', 18, .4, 1.6, .08, .9, y=.6)
    # the lamp in its arch
    o = [(-.78, -.95), (-.78, .2)] + [(.78 * math.cos(a), .2 + .8 * math.sin(a)) for a in np.linspace(math.pi, 0, 18)] + [(.78, .2), (.78, -.95)]
    i = [(.52, -.95), (.52, .2)] + [(.52 * math.cos(a), .2 + .54 * math.sin(a)) for a in np.linspace(0, math.pi, 18)] + [(-.52, .2), (-.52, -.95)]
    plate('stone', o + i, .3, .06)
    lantern((0, -.1, -.22), (0, 0, 0), .6, power=130)


# ---------- the Kelpwife

def frond(pts, r=.12, leaves=6, m='kelp', side=1):
    P = curve(pts, 12)
    tube(m, P, r * .55, (1.2, .4))
    for k in range(leaves):
        i = int((k + .7) / leaves * (len(P) - 2)); p, q = P[i], P[i + 1]
        a = math.degrees(math.atan2(q[2] - p[2], q[0] - p[0]))
        s = side * (1 if k % 2 else -1); L = .62 * (1 - .45 * k / leaves)
        with Group(p, (0, -a + s * 48, 0)):
            plate(m, smooth2([(0, -.0), (L * .4, .13), (L, 0), (L * .4, -.1)], 6), .04, .025, turn=(0, 0, s * 12))
            ball('kelp', (.05, -.05, 0), .075)


@icon('vine', on=KELP_)
def _():
    frond([(-.45, -1.1), (-.5, -.4), (.0, .1), (.5, .5), (.35, .95), (-.1, .85), (-.1, .5)], .17, 8)
    sparks('C8FFB0', [(.75, -.35, .22), (-.75, .55, .18), (.85, .85, .13)])


@icon('bark', on='2F8C80')
def _():
    # a scallop shell
    ribs = 9
    for k in range(ribs):
        a = math.radians(152 - k * (124 / (ribs - 1)))
        tip = (1.12 * math.cos(a), -.08 - .22 * math.sin(k / (ribs - 1) * math.pi), -.62 + 1.55 * math.sin(a))
        tube('shell', [(0, 0, -.66), (tip[0] * .5, tip[1] * 1.7, (tip[2] - .66) * .5), tip], .15, lambda t: .3 + 1.0 * t)
    plate('shell', smooth2([(-.42, -.62), (-.46, -.88), (0, -.94), (.46, -.88), (.42, -.62), (0, -.5)], 6), .22, .06)
    ring('glow:9CF5E4*1.6', 1.16, .03, (0, .3, .05))


@icon('bloom', on=KELP_)
def _():
    for n, R, m, y in ((8, .98, 'paint:3F9A5A', .12), (7, .72, 'paint:9BD65E', -.08), (6, .45, 'paint:F0E49A', -.24)):
        for k in range(n):
            a = k / n * 360 + n * 9
            with Group((0, y, 0), (0, a, 0)):
                plate(m, smooth2([(0, 0), (R * .34, R * .24), (R, 0), (R * .34, -R * .24)], 6), .03, .035, turn=(0, 0, -14))
    ball('glow:FFF2B0*4', (0, -.4, 0), .2)
    lamp_at((0, -1, 0), 'E8FFA0', 40)


@icon('dew', on='2F7FA0')
def _():
    def drop(x, z, s, y=0):
        lathe('water:7FE0F0', [(0, -.72), (.3, -.62), (.48, -.36), (.5, -.1), (.36, .2), (.16, .6), (0, 1.0)], (x, y, z), (0, 0, 0), s)
        ball('glow:FFFFFF*3', (x - .17 * s, y - .5 * s, z + .02), (.07 * s, .05 * s, .13 * s))
    drop(0, -.05, .95, -.2); drop(-.78, .42, .42); drop(.8, .5, .5); drop(.72, -.62, .34)
    sparks('E4FBFF', [(-.75, -.55, .22), (.25, .98, .15)])


@icon('bramble', on='3F7F7A')
def _():
    round_shield((0, .15, 0), (0, 0, 0), 1.08, 'verdigris')
    rnd = random.Random(4)
    for x, z, s in ((-.42, .3, .42), (.34, .4, .36), (.42, -.3, .44), (-.25, -.44, .38), (.0, .02, .3), (-.66, -.1, .24), (-.02, .72, .24), (.14, -.76, .22), (.72, .08, .22)):
        with Group((x, -.12, z), (90 + z * 34, x * 34, 0), s):
            for k in range(7):
                a = k / 7 * math.tau
                tube('shell' if k % 2 else 'bone', [(.72 * math.cos(a), .72 * math.sin(a), 0), (.5 * math.cos(a), .5 * math.sin(a), .6), (.3 * math.cos(a), .3 * math.sin(a), 1.0)], .3, (1.1, .5))
            ball('tar', (0, 0, .72), (.26, .16, .2))


@icon('tide', on='2C9466')
def _():
    wave((0, 0, -.02), 1.02, 'water:3FC07A', 'bone')
    frond([(-.85, -.4, -.9), (-.6, -.4, -.35), (-.2, -.4, -.3)], .1, 4)


# ---------- the Wrecker

@icon('slash', on=PLUM)
def _():
    cutlass((.02, 0, -.08), (0, 40, 0), .98)
    arc('FFC0DC', 1.12, 96, .34, 3, .08)


@icon('whirl', on=PLUM)
def _():
    cutlass((.18, 0, .2), (0, 52, 0), .68)
    cutlass((-.18, -.1, -.2), (0, 232, 0), .68)
    arc('FFB0D4', 1.12, 110, .42, 2.8, .08); arc('FFB0D4', 1.12, 290, .42, 2.8, .08)


@icon('thrust', on='B02A3C')
def _():
    with Group((0, 0, 0), (0, 218, 0), 1.0):
        plate('steel', [(0, 1.3), (.17, .85), (.15, -.1), (-.15, -.1), (-.17, .85)], .05, .035)
        plate('steel', [(0, 1.0), (.04, .7), (.04, 0), (-.04, 0), (-.04, .7)], .13, .02)
        box('brass', (0, 0, -.16), (.8, .2, .14))
        tube('leather', [(0, -.24), (0, -.72)], .1); ball('brass', (0, 0, -.82), .14)
    for x, z, r in ((-.95, -.55, .1), (-.5, -1.0, .08), (-1.05, -.95, .07)):
        ball('wax:C01E2E', (x, -.3, z), r)


@icon('jab', on=PLUM)
def _():
    with Group((-.15, 0, -.12), (0, 125, 0), 1.25):
        tube('leather', [(0, -.1), (0, .42)], .13)
        ball('brass', (0, 0, .6), .2); ring('brass', .13, .04, (0, 0, .42), (90, 0, 0))
        plate('brass', smooth2([(-.42, -.1), (0, -.22), (.42, -.1), (.3, .02), (-.3, .02)], 5), .22, .05)
        plate('steel', [(-.14, -.2), (.14, -.2), (.12, -1.4), (-.12, -1.4)], .05, .03)
    plate('glow:FFE9A8*4', star(8, .5, .2, 10), .04, .02, at=(.72, -.55, -.62))
    plate('glow:FFFFFF*6', star(8, .26, .11, 0), .04, .02, at=(.72, -.62, -.62))


@icon('riposte', on=PLUM)
def _():
    cutlass((.12, .05, -.1), (0, 40, 0), .92)
    with Group((0, 0, 0), (0, 0, 0), (-1, 1, 1)):
        cutlass((.12, -.12, -.1), (0, 40, 0), .92)
    sparks('FFF2D0', [(0, .3, .42)], 6)


@icon('bloodrush', on='A8772A')
def _():
    def die(at, turn, s, pips):
        with Group(at, turn, s):
            box('bone', (0, 0, 0), (1, 1, 1), bevel=.16)
            for face, spots in pips.items():
                for a, b in spots:
                    p = {'f': (a, -.5, b), 't': (a, b, .5), 'r': (.5, a, b)}[face]
                    ball('wax:8E1C2C', p, .095)
    five = [(-.24, -.24), (.24, .24), (-.24, .24), (.24, -.24), (0, 0)]; three = [(-.24, -.24), (0, 0), (.24, .24)]
    die((-.35, 0, -.28), (24, 18, 32), .95, {'f': five, 't': three, 'r': [(0, 0)]})
    die((.5, .1, .42), (30, -22, -28), .72, {'f': three, 't': five, 'r': [(-.2, .2), (.2, -.2)]})
    lathe('gold', [(0, .06), (.3, .05), (.36, .06), (.36, -.06), (0, -.06)], (.68, -.2, -.72), (70, 20, 0))


# ---------- the Harpooner

@icon('quickshot', on=GOLDEN)
def _():
    harpoon((-.08, 0, -.12), (0, 48, 0), .82, long=1.1)
    for z, L in ((.0, .7), (-.34, .95), (-.68, .6)):
        tube('glow:FFE9A0*2.4', [(-1.1 + .2, -.2, z - .3), (-1.1 + .2 + L * .7, -.2, z - .3 + L * .62)], .025, (0, 1))


@icon('piercing', on='B8862A')
def _():
    harpoon((-.05, -.1, -.1), (0, 45, 0), 1.0, 'drift', 'steel', 1.5)
    ring('glow:FFE07A*3', .46, .06, (.28, 0, .25), (0, 0, 62)); ring('glow:FFE07A*2', .64, .035, (-.12, 0, -.15), (0, 0, 62))
    sparks('FFFFFF', [(.92, .92, .34)], 7)


@icon('volley', on=GOLDEN)
def _():
    rays('FFE28A', 12, .5, 1.3, .06, 1, .5, 8)
    for x, z, y in ((-.52, .3, .1), (.42, .42, -.1), (.1, -.42, -.25)):
        harpoon((x - .12, y, z - .12), (0, 45, 0), .62, long=.35)


@icon('jarring', on=GOLDEN)
def _():
    # a barb with a hook, ringing
    tube('steel', curve([(.05, 1.05), (.05, .1), (.02, -.45), (-.32, -.78), (-.72, -.5), (-.66, -.12)]), .11, lambda t: 1.05 - .6 * t)
    plate('steel', [(-.66, .22), (-.42, -.2), (-.66, -.12), (-.9, -.22)], .08, .02)
    ring('steel', .17, .06, (.05, 0, 1.1))
    for R in (.42, .7, .98):
        arc('FFF0B0', R, -28, .16, 3, .05, (.1, -.2, .1)); arc('FFF0B0', R * .8, 152, .13, 2, .035, (.0, -.2, .3))


@icon('tumble', on=GOLDEN)
def _():
    # a sea boot, rolling over the deck
    for k, x in enumerate((-1, -.33, .34, 1.01)):
        box('drift', (x, .55, -.0), (.6, .1, 2.9), bevel=.03)
    with Group((.05, -.1, -.02), (0, 24, 0), .92):
        plate('paint:E0A82C', smooth2([(-.34, .85), (.22, .85), (.2, .1), (.3, -.22), (.78, -.36), (.86, -.62), (-.4, -.62), (-.36, 0)], 6), .4, .09)
        plate('tar', smooth2([(-.44, -.6), (.9, -.6), (.92, -.76), (-.42, -.78)], 5), .46, .04)
        plate('brass', [(-.4, .7), (.28, .7), (.28, .9), (-.4, .9)], .48, .03)
    arc('FFF2C0', 1.12, 130, .62, 2.6, .07)
    plate('glow:FFF2C0*2.6', [(1.0, -.62), (.52, -.82), (.92, -1.12)], .03, .02, at=(-.12, -.3, .02))


@icon('hawk', on='6E8FA0')
def _():
    # the gull's eye
    lid = smooth2([(-1.15, -.05), (-.5, .62), (.35, .62), (1.15, .0), (.45, -.55), (-.45, -.55)], 8)
    plate('bone', lid, .2, .08, at=(0, .1, 0))
    ball('glow:F2A81E*1.1', (0, .05, .02), (.58, .3, .58))
    ring('tar', .58, .06, (0, -.2, .02))
    ball('tar', (0, -.14, .02), (.27, .18, .27)); ball('glow:FFFFFF*5', (-.14, -.4, .18), .07)
    tube('tar', curve([(-1.2, -.2, -.02), (-.5, -.24, .68), (.4, -.24, .68), (1.2, -.2, .05)]), .075)
    tube('tar', curve([(-1.0, -.2, .3), (-.4, -.24, .98), (.5, -.24, .95)]), .05, lambda t: math.sin(t * math.pi))


# ---------- the Chandler

@icon('firebolt', on=FIRE)
def _():
    with Group((.12, 0, .1), (0, 0, 0)):
        for s, c, k, y in ((1.0, 'E8481C', 1.6, .1), (.72, 'FF9A2E', 3, -.1), (.42, 'FFF0B0', 6, -.25)):
            with Group((.18 - s * .1, y, .18 - s * .1), (0, 225, 0), s):
                plate('glow:%s*%s' % (c, k), smooth2([(0, 1.5), (.26, .7), (.52, .05), (.4, -.48), (0, -.66), (-.4, -.48), (-.52, .05), (-.16, .6)], 8), .12, .08)
    sparks('FFD08A', [(-.75, .1, .14), (-.2, -.85, .17), (.95, .0, .12)])


@icon('ignite', on=FIRE)
def _():
    # a tallow candle burning down over itself
    with Group((0, 0, -.18), (0, 0, 0), 1.0):
        lathe('wax:E8C88A', [(0, .3), (.3, .34), (.4, .3), (.43, 0), (.45, -.7), (0, -.75)])
        for x, z, l in ((-.34, .1, .5), (-.12, -.0, .8), (.16, .06, .55), (.36, .08, .72)):
            tube('wax:F0D49A', [(x, -.33, .28), (x * 1.05, -.42, z), (x * 1.05, -.42, z - l)], .1, lambda t: .7 + .6 * t)
        lathe('brass', [(.0, -.72), (.8, -.7), (.86, -.6), (.82, -.78), (0, -.86)])
        for s, c, k, y in ((.62, 'E8581C', 2, 0), (.42, 'FFB23E', 4, -.12), (.22, 'FFF6D0', 7, -.24)):
            flame_shape((0, y, .3 + s * .85), s, c, k)
        lamp_at((0, -.7, .9), 'FF9A3E', 60)


@icon('burst', on=FIRE)
def _():
    for n, R, r, c, k, y, t in ((9, 1.28, .62, 'C8301A', 1.5, .2, 5), (9, 1.0, .5, 'FF7A2A', 2.6, .0, 22), (8, .7, .34, 'FFC24E', 4, -.2, 0), (7, .4, .2, 'FFFBE0', 8, -.35, 10)):
        plate('glow:%s*%s' % (c, k), star(n, R, r, t), .06, .04, at=(0, y, 0))
    rnd = random.Random(2)
    for i in range(9):
        a = rnd.uniform(0, math.tau); d = rnd.uniform(.95, 1.25)
        box('tar', (d * math.cos(a), -.4, d * math.sin(a)), (.13, .13, .13), (rnd.uniform(0, 90),) * 3)


@icon('stifle', on='7A5A4A')
def _():
    # the snuffer comes down
    lathe('wax:E8C88A', [(0, -.3), (.24, -.3), (.27, -.4), (.29, -1.2), (0, -1.2)])
    lathe('brass', [(.0, .78), (.1, .74), (.2, .4), (.44, -.12), (.5, -.16), (.46, -.2), (.36, -.12)], (0, -.1, .0))
    ball('brass', (0, -.1, .84), .1)
    tube('brass', curve([(.1, -.1, .55), (.6, -.1, .72), (1.2, -.1, .62)]), .055)
    for dx, s in ((-.3, 1), (.3, .7)):
        tube('glow:C8D0D4*0.9', curve([(dx, -.4, .1), (dx - .22, -.4, .45), (dx + .12, -.4, .8), (dx - .14, -.4, 1.2)]), .07 * s, lambda t: 1 - .75 * t)


@icon('ember', on='A8322E')
def _():
    o = [((1 + .07 * math.sin(k * 2.3) + .05 * math.sin(k * 5.1)) * .98 * math.cos(k / 40 * math.tau), (1 + .07 * math.sin(k * 2.3) + .05 * math.cos(k * 3.7)) * .98 * math.sin(k / 40 * math.tau)) for k in range(40)]
    plate('wax:C43A2C', smooth2(o, 3), .2, .12)
    ring('wax:B02E24', .66, .07, (0, -.2, 0))
    flame_shape((0, -.24, -.05), .52, 'E8664A', .25, .08)
    ring('glow:FFB070*1.4', 1.16, .03, (0, .2, 0))


@icon('kindled', on=FIRE)
def _():
    ring('glow:FFC46A*1.5', 1.0, .04, (0, .4, .1)); rays('FFB04E', 16, .7, 1.45, .06, .9, .6)
    for s, c, k, y in ((1.02, 'E8501C', 1.8, .1), (.74, 'FF9E30', 3, -.1), (.46, 'FFE48A', 5, -.25), (.24, 'FFFFFF', 9, -.38)):
        flame_shape((0, y, -.12 - (1 - s) * .35), s, c, k)


# ---------- effects

@icon('wither', 'curse', on='6E3FA8')
def _():
    # a verse that withers: a note with a skull for a head
    ball('bone', (-.28, 0, -.38), (.52, .42, .46)); box('bone', (-.28, -.1, -.78), (.5, .4, .28), bevel=.1)
    for x in (-.47, -.1):
        ball('tar', (x, -.36, -.4), (.14, .1, .16)); ball('glow:C58AFF*5', (x, -.45, -.4), .055)
    tube('bone', [(.2, 0, -.35), (.24, 0, .95)], .075)
    plate('bone', smooth2([(.2, 1.0), (.62, .72), (.92, .3), (.8, -.05), (.72, .3), (.24, .55)], 6), .08, .03)
    for x, z in ((-.35, -.98), (-.2, -.98)):
        box('tar', (x, -.3, z + .16), (.025, .05, .16), bevel=.005)


@icon('brand', on='2C9C96')
def _():
    plate('tar', smooth2([(0, 1.05), (.8, .5), (.85, -.4), (0, -1.05), (-.85, -.4), (-.8, .5)], 6), .1, .04, at=(0, .15, 0))
    tube('glow:7FF5E0*3.4', curve([(-.45, .55), (.1, .75), (.5, .4), (.1, .05), (-.4, -.1), (-.1, -.5), (.45, -.45)]), .1, lambda t: .5 + math.sin(t * math.pi) * .8)
    for x, z in ((-.4, -.55), (.45, -.05), (-.1, .3)):
        ball('glow:C8FFF4*4', (x, -.15, z), .07)


@icon('netted', on='5E7A60')
def _():
    for k in range(-3, 4):
        rope([(k * .42 - .9, 0, -1.2), (k * .42 + .2, -.05 * abs(k), 0), (k * .42 + .9, 0, 1.2)], .055)
        rope([(k * .42 + .9, -.12, -1.2), (k * .42 - .2, -.16, 0), (k * .42 - .9, -.12, 1.2)], .055)
    for x, z in ((-.8, -.85), (0, -.98), (.8, -.85)):
        ball('iron', (x, -.3, z), .14)


@icon('tax', on='7A6A3A')
def _():
    for i, (x, z, t) in enumerate(((-.45, -.6, 80), (.1, -.72, 72), (.55, -.5, 84), (-.18, -.32, 78), (.34, -.2, 70))):
        lathe('gold', [(0, .07), (.34, .06), (.4, .07), (.4, -.07), (0, -.07)], (x, -.1 * i, z), (t - 60, 14 * i - 20, 0))
    plate('paper', [(-.75, .15), (.55, .3), (.7, 1.05), (-.62, .98)], .03, .02, at=(0, .1, 0), turn=(0, 0, 0))
    for z in (.48, .64, .8):
        tube('tar', [(-.5, .02, z), (.35, .02, z + .07)], .018)
    lathe('wax:C4302C', [(0, .08), (.2, .07), (.24, 0), (0, -.02)], (.45, -.05, .42), (90, 0, 0))


@icon('enrage', on='B0261E')
def _():
    for a in (-32, -8, 16):
        plate('glow:FF5A3A*2.6', smooth2([(-.06, 1.1), (.1, .3), (.02, -1.1), (-.14, -.2)], 6), .05, .03, at=(a / 34, -.1, 0), turn=(0, 14, 0))
        plate('glow:FFE0A0*5', smooth2([(-.02, .85), (.04, .3), (.0, -.8), (-.05, -.2)], 6), .05, .015, at=(a / 34, -.2, 0), turn=(0, 14, 0))


@icon('effect', on='4A6A74')
def _():
    ring('brass', .72, .09); ball('glow:8FE8DC*1.6', (0, 0, 0), .5); ring('brass', .95, .035)


# ---------- the ten trinkets

@icon('great_key')
def _():
    with Group((0, 0, 0), (0, 38, 0), .98):
        tube('iron', [(0, .3), (0, -1.05)], .1)
        ring('iron', .34, .1, (0, 0, .66)); ring('iron', .14, .06, (0, 0, .66))
        for a in (0, 120, 240):
            tube('iron', [(.14 * math.sin(math.radians(a)), .66 + .14 * math.cos(math.radians(a))), (.3 * math.sin(math.radians(a)), .66 + .3 * math.cos(math.radians(a)))], .05)
        lathe('brass', [(.1, 0), (.18, .05), (.18, .13), (.1, .18)], (0, 0, .14))
        plate('iron', [(.05, -.5), (.5, -.5), (.5, -.62), (.36, -.62), (.36, -.72), (.5, -.72), (.5, -1.0), (.34, -1.0), (.34, -.86), (.05, -.86)], .14, .03)


@icon('thimble')
def _():
    lathe('steel', [(0, .84), (.3, .8), (.46, .62), (.6, -.3), (.66, -.72), (.74, -.78), (.72, -.88), (.6, -.88)], (0, 0, .02), (12, 8, 0))
    for r in range(5):
        for k in range(16):
            a = k / 16 * math.tau + (r % 2) * .2; z = .5 - r * .17; R = .5 + r * .032
            ball('tar', (R * math.cos(a), R * math.sin(a), z), .035)
    lathe('gold', [(.655, -.52), (.7, -.5), (.71, -.6), (.67, -.62)], (0, 0, .02), (12, 8, 0))
    tube('steel', [(-.95, -.3, -.75), (.75, -.75, .8)], .035, (1, .3)); rope(curve([(-.95, -.3, -.75), (-1.1, -.3, -.2), (-.7, -.4, .3), (-1.0, -.3, .8)]), .03, 'wax:B8423A')


@icon('bell_rope')
def _():
    rope(curve([(.25, 1.25), (.2, .6), (-.1, .1), (.1, -.4)], 12), .13)
    ball('wax:A83A34', (.12, 0, -.48), (.22, .22, .18))
    for k in range(11):
        a = (k - 5) / 5
        tube('wax:C8524A', curve([(.12 + a * .14, -.1, -.55), (.12 + a * .3, -.14, -.85), (.12 + a * .36, -.1, -1.15)]), .045)
    rope(curve([(-.45, .1, .75), (.0, -.2, .5), (.45, .1, .65)]), .1)
    ring('brass', .2, .05, (.03, -.05, .2), (70, 0, 0))


@icon('shell')
def _():
    P = [(math.cos(t * 5.2) * (.12 + t * .66), -.25 * (1 - t), math.sin(t * 5.2) * (.12 + t * .66)) for t in np.linspace(0, 1.42, 90)]
    with Group((.1, 0, -.12), (0, 20, 0), .8):
        tube('shell', P, .42, lambda t: .14 + 1.0 * t ** 1.1)
        ball('glow:9CF5E4*2', (P[-1][0], -.1, P[-1][2]), .3)


@icon('tuning_fork')
def _():
    with Group((0, 0, -.02), (0, 32, 0), 1.0):
        tube('steel', curve([(-.27, 1.1), (-.28, .3), (-.2, -.05), (0, -.18), (.2, -.05), (.28, .3), (.27, 1.1)]), .1)
        tube('steel', [(0, -.18), (0, -.9)], .09); ball('brass', (0, 0, -.98), .15)
    for R in (.5, .74):
        arc('C9A2FF', R, -30, .13, 3, .05, (.45, -.2, .45)); arc('C9A2FF', R, 105, .13, 3, .05, (.35, -.2, .5))


@icon('gutting_knife')
def _():
    with Group((-.02, 0, .0), (0, 45, 0), .98):
        plate('steel', smooth2([(-.16, -.2), (-.2, .5), (-.02, 1.2), (.14, .8), (.2, .3), (.16, -.2)], 6), .04, .025)
        for z in (.1, .28, .46):
            plate('steel', [(.17, z), (.32, z + .08), (.19, z + .15)], .04, .01)
        plate('wood', smooth2([(-.14, -.2), (-.18, -.6), (-.12, -1.05), (.14, -1.05), (.12, -.6), (.16, -.2)], 5), .16, .05)
        for z in (-.38, -.62, -.86):
            ball('brass', (0, -.13, z), .045)


@icon('seal')
def _():
    with Group((0, 0, .1), (20, -26, 0), .95):
        lathe('wood', [(0, 1.0), (.2, .96), (.3, .78), (.2, .56), (.14, .3), (.2, .04)])
        lathe('brass', [(.2, .06), (.32, .0), (.52, -.1), (.55, -.3), (.5, -.34), (0, -.34)])
    o = [(.62 * (1 + .1 * math.sin(k * 2.1)) * math.cos(k / 30 * math.tau), .3 * (1 + .1 * math.sin(k * 1.7)) * math.sin(k / 30 * math.tau)) for k in range(30)]
    plate('wax:C4302C', smooth2(o, 3), .24, .09, at=(.12, -.1, -.78))


@icon('pitch_pot')
def _():
    lathe('iron', [(0, -.85), (.4, -.82), (.72, -.45), (.74, .0), (.52, .36), (.5, .46), (.62, .54), (.6, .6), (.44, .58), (.4, .44)], (0, 0, -.06))
    lathe('tar', [(0, .5), (.42, .5)], (0, 0, -.06))
    tube('tar', curve([(.42, -.4, .5), (.5, -.55, .2), (.48, -.62, -.1)]), .12, (1.2, .8)); tube('tar', curve([(-.3, -.5, .5), (-.36, -.66, .3)]), .1)
    tube('iron', curve([(-.6, 0, .4), (-.62, 0, .95), (0, 0, 1.2), (.62, 0, .95), (.6, 0, .4)]), .04)
    for s, c, k, y, x in ((.42, 'E8501C', 2, 0, -.06), (.28, 'FFB23E', 4, -.14, -.04), (.15, 'FFF6D0', 7, -.24, -.04)):
        flame_shape((x, y - .1, .46 + s * .7), s, c, k)
    lamp_at((0, -.8, .9), 'FF8A3E', 40)


@icon('lens')
def _():
    with Group((0, 0, .1), (0, 0, 0), 1.0):
        ring('brass', .74, .12); ring('brass', .9, .04)
        lathe('glass:9FE8DC', [(0, .2), (.35, .16), (.7, 0), (.35, -.12), (0, -.16)], turn=(90, 0, 0))
        for R in (.2, .38, .55):
            ring('glow:DFFFF6*1.1', R, .014, (0, -.22, 0))
        sparks('FFFFFF', [(-.28, .32, .26)], 6)
        for a in (0, 90, 180, 270):
            box('brass', (.86 * math.cos(math.radians(a)), 0, .86 * math.sin(math.radians(a))), (.16, .2, .16), (0, a, 0))
    tube('brass', [(0, 0, -.8), (0, 0, -1.15)], .09)


@icon('tide_glass')
def _():
    with Group((0, 0, 0), (0, 12, 0), .98):
        lathe('glass:A8ECE4', [(.5, .78), (.52, .5), (.3, .14), (.07, 0), (.3, -.14), (.52, -.5), (.5, -.78)])
        lathe('glow:3FD0C4*1.1', [(0, -.4), (.2, -.46), (.44, -.62), (.45, -.78), (0, -.78)]); lathe('glow:3FD0C4*1.0', [(0, .3), (.38, .32), (.2, .12), (.05, .02)])
        tube('glow:8FF5EA*2', [(0, -.1, .1), (0, -.1, -.5)], .025)
        for z in (.86, -.86):
            lathe('brass', [(0, -.08), (.66, -.08), (.7, 0), (.66, .08), (0, .08)], (0, 0, z))
        for a in (30, 150, 270):
            tube('brass', [(.6 * math.cos(math.radians(a)), .6 * math.sin(math.radians(a)), z) for z in (-.85, .85)], .05)


# ---------- the legendaries and the sets' trinkets

def bell(m='brass', at=(0, 0, 0), turn=(0, 0, 0), size=1.0):
    with Group(at, turn, size):
        lathe(m, [(0, .72), (.24, .68), (.36, .5), (.42, .1), (.52, -.3), (.74, -.58), (.76, -.68), (.66, -.66), (.5, -.5)])
        ring(m, .15, .06, (0, 0, .86)); ball('iron', (0, 0, -.72), .15)
        lathe(m, [(.43, .06), (.47, .03), (.45, -.02)]); lathe(m, [(.62, -.44), (.67, -.47), (.66, -.52)])


@icon('vesper_bell')
def _():
    ring('glow:FFD98A*1.6', 1.1, .035, (0, .3, .05)); bell('gold', (0, 0, .0), (0, 14, 0), 1.05)
    for R in (.95, 1.16):
        arc('FFF0B8', R, -34, .1, 3.4, .05); arc('FFF0B8', R, 178, .1, 3.4, .05)


@icon('tidecaller')
def _():
    # a mantle of water with a gold clasp
    for k in range(9):
        a = (k - 4) / 4
        tube('water:2FA8A8' if k % 2 else 'water:2A7F98', curve([(a * .28, -.2 * (1 - abs(a)), .72), (a * .62, -.28 * (1 - abs(a)), .3), (a * .86, -.2, -.35), (a * 1.0 + .08 * math.sin(k * 2), -.1, -1.02)]), .16, lambda t: .7 + .6 * t)
    tube('bone', curve([(-1.05, -.2, -.98), (-.6, -.3, -1.12), (-.1, -.3, -.98), (.4, -.3, -1.12), (1.05, -.2, -.96)]), .08)
    tube('gold', curve([(-.55, -.1, .55), (-.25, -.3, .8), (.25, -.3, .8), (.55, -.1, .55)]), .11)
    lathe('gold', [(0, .1), (.2, .08), (.26, 0), (0, -.02)], (0, -.5, .6), (90, 0, 0)); ball('glow:7FF5E8*3', (0, -.62, .6), .12)


@icon('undertow')
def _():
    # a maul with the sea wound round it
    with Group((0, 0, 0), (0, 38, 0), 1.0):
        tube('drift', [(0, .5), (0, -1.25)], .09)
        lathe('gold', [(0, -.62), (.32, -.6), (.36, -.5), (.27, -.44), (.27, .44), (.36, .5), (.32, .6), (0, .62)], (0, 0, .68), (0, 90, 0))
        ring('gold', .13, .05, (0, 0, .28), (90, 0, 0)); ball('gold', (0, 0, -1.28), .13)
    P = [(math.cos(t * 9) * (.35 + t * .65), math.sin(t * 9) * .3 - .1, -.5 + t * 1.1) for t in np.linspace(0, 1, 70)]
    tube('glow:3FD8D0*1.3', P, .075, lambda t: math.sin(t * math.pi))


@icon('breakwater')
def _():
    with Group((0, 0, -.12), (0, 10, 0), .92):
        plate('stone', smooth2([(0, .85), (.62, .45), (.68, -.35), (0, -.9), (-.68, -.35), (-.62, .45)], 6), .24, .08)
        for z in (.18, -.12, -.42):
            tube('glow:6FE8E0*2', curve([(-.4, -.24, z), (-.18, -.26, z + .15), (.04, -.26, z), (.24, -.26, z + .15), (.42, -.24, z)]), .04)
    ring('brass', .13, .05, (.0, 0, .84)); rope(curve([(0, 0, .95), (-.4, .1, 1.15), (-.7, .1, .9)]), .05); rope(curve([(0, 0, .95), (.4, .1, 1.15), (.7, .1, .9)]), .05)


@icon('vigil')
def _():
    lantern((0, 0, -.05), (0, -8, 0), .98, 'verdigris', '8CF5DC', 90)


@icon('wrecker')
def _():
    with Group((0, 0, 0), (0, 32, 0), 1.0):
        box('drift', (0, 0, -.05), (.4, .2, 2.0), bevel=.07)
        for k in range(5):
            box('tar', (.08, -.1, .55 - k * .3), (.28, .06, .06), (0, 18, 0), .02)
        tube('wax:B8302C', curve([(-.24, -.14, .72), (0, -.17, .66), (.24, -.14, .74)]), .06)
        rope(curve([(0, 0, .95), (.2, 0, 1.2), (-.1, 0, 1.25), (0, 0, .95)]), .05)


# ---------- weapons, by shape

def crook(m='wood', tip='brass'):
    with Group((-.12, 0, -.08), (0, 22, 0), .98):
        tube(m, curve([(0, -1.2), (0, .2), (.02, .75), (.3, 1.08), (.66, .92), (.62, .5), (.36, .5)]), .09, lambda t: 1.1 - .35 * t)
        lathe(tip, [(.1, 0), (.15, .04), (.15, .14), (.1, .18)], (0, 0, .1)); lathe(tip, [(0, -.06), (.12, 0), (.12, .2), (.1, .24)], (0, 0, -1.24))


ICONS['crook'] = lambda: crook()
@icon('vigil_weapon')
def _():
    crook('drift', 'gold'); lantern((.4, -.1, .1), (0, 0, 0), .34, 'gold', 'FFC454', 30)


@icon('hook')
def _():
    with Group((.1, 0, .02), (0, 28, 0), 1.0):
        tube('steel', curve([(0, -.2), (0, .5), (-.12, 1.0), (-.52, 1.12), (-.8, .8), (-.68, .48)]), .1, lambda t: 1.1 - .85 * t)
        tube('wood', [(0, -.15), (0, -1.15)], .13); lathe('brass', [(.13, 0), (.18, .04), (.18, .16), (.1, .2)], (0, 0, -.2)); ball('brass', (0, 0, -1.18), .15)


@icon('wrecker_weapon')
def _():
    with Group((.14, 0, .02), (0, 28, 0), 1.0):
        tube('steel', curve([(0, -.2), (0, .4), (-.12, .96), (-.55, 1.12), (-.9, .75), (-.72, .38)]), .13, lambda t: 1.1 - .85 * t)
        plate('steel', [(0, .1), (.42, .35), (.36, .62), (.0, .75)], .07, .03)
        rope([(math.cos(a * 30) * .13, math.sin(a * 30) * .13, -.2 - a * .7) for a in np.linspace(0, 1, 90)], .045, 'wax:A83A3A')
        tube('wood', [(0, -.15), (0, -1.15)], .11); ball('gold', (0, 0, -1.18), .16)


@icon('censer')
def _():
    chain([(.35, 1.2), (.15, .8), (.0, .42)], .11, 'brass', .035)
    lathe('brass', [(0, .42), (.14, .38), (.4, .1), (.5, -.06), (.52, -.12)]); lathe('brass', [(.52, -.16), (.5, -.34), (.3, -.62), (.16, -.7), (.26, -.84), (.28, -.92), (0, -.92)])
    lathe('glow:FF9A3E*2.5', [(.49, -.12), (.49, -.17)]); ring('brass', .52, .035, (0, 0, -.14), (90, 0, 0))
    for x, s in ((-.45, 1), (.4, .8)):
        tube('glow:C8D8DC*0.8', curve([(x * .7, -.3, .05), (x * 1.5, -.3, .4), (x * .9, -.3, .75), (x * 1.6, -.3, 1.1)]), .07 * s, lambda t: 1 - .8 * t)


@icon('mace')
def _():
    with Group((0, 0, 0), (0, 40, 0), 1.0):
        tube('wood', [(0, .35), (0, -1.15)], .085); ball('iron', (0, 0, .68), .3)
        for k in range(6):
            with Group((0, 0, .68), (0, 0, k * 60)):
                plate('steel', smooth2([(.18, .42), (.5, .2), (.5, -.2), (.18, -.42)], 4), .05, .025)
        ball('steel', (0, 0, 1.08), .12); ball('brass', (0, 0, -1.18), .13); lathe('brass', [(.09, 0), (.15, .03), (.15, .1), (.09, .13)], (0, 0, .18))


@icon('candlestick')
def _():
    with Group((0, 0, -.05), (0, 24, 0), .98):
        lathe('brass', [(0, -1.1), (.5, -1.1), (.52, -1.0), (.24, -.9), (.1, -.76), (.18, -.6), (.1, -.44), (.08, .1), (.18, .2), (.1, .32), (.14, .42), (.38, .5), (.4, .56), (0, .56)])
        lathe('wax:F0E0B8', [(.15, .56), (.15, 1.0), (.1, 1.02), (0, 1.0)]); flame_shape((0, -.05, 1.2), .2, 'FFC454', 6)


@icon('flail')
def _():
    with Group((-.3, 0, -.25), (0, 30, 0), 1.0):
        tube('wood', [(0, .55), (0, -.95)], .1); lathe('iron', [(.1, 0), (.15, .04), (.15, .2), (0, .24)], (0, 0, .42)); ball('iron', (0, 0, -.98), .13)
    chain([(.0, .42), (.3, .85), (.66, .7), (.72, .3)], .1, 'iron', .035)
    ball('iron', (.7, 0, -.05), .3)
    for a in range(0, 360, 45):
        for t in (0, 40, -40):
            d = (math.cos(math.radians(a)) * math.cos(math.radians(t)), -math.sin(math.radians(t + 20)), math.sin(math.radians(a)) * math.cos(math.radians(t)))
            tube('steel', [(.7 + d[0] * .25, d[1] * .25, -.05 + d[2] * .25), (.7 + d[0] * .47, d[1] * .47, -.05 + d[2] * .47)], .07, (1, 0))


def hammer(m, L=.55, R=.26, shaft='wood', bell_=False):
    with Group((0, 0, 0), (0, 40, 0), 1.0):
        tube(shaft, [(0, .95), (0, -1.2)], .09)
        lathe(m, [(0, -L), (R, -L), (R * 1.14, -L * .9), (R * .92, -L * .7), (R * .92, L * .7), (R * 1.14, L * .9), (R, L), (0, L)], (0, 0, .66), (0, 90, 0), steps=8 if not bell_ else 40, smooth=bell_)
        lathe('brass', [(.09, 0), (.15, .04), (.15, .1), (.09, .14)], (0, 0, .2)); ball('brass', (0, 0, -1.2), .12)


ICONS['maul'] = lambda: hammer('iron', .62, .34)
ICONS['hammer'] = lambda: hammer('brass', .5, .22, 'drift', True)


@icon('breakwater_weapon')
def _():
    hammer('stone', .66, .37, 'drift')
    with Group((0, 0, 0), (0, 40, 0), 1.0):
        for x in (-.32, .32):
            tube('glow:6FE8E0*2.2', [(x + .36 * 0, -.36 * math.cos(a), .66 + .36 * math.sin(a)) for a in np.linspace(-1.4, 1.4, 20)], .035)


@icon('staff')
def _():
    with Group((0, 0, -.1), (0, 28, 0), 1.0):
        tube('drift', curve([(0, -1.25), (.04, -.4), (-.03, .3), (0, .62)]), .08)
        for s in (-1, 1):
            tube('drift', curve([(0, .5), (s * .3, .72), (s * .3, 1.08), (s * .08, 1.28)]), .055, (1.2, .5))
        ball('glow:8FF0E0*2.2', (0, 0, .92), .19); lamp_at((0, -.5, .9), '8FF0E0', 20)


@icon('gaff')
def _():
    with Group((0, 0, -.05), (0, 38, 0), 1.0):
        tube('drift', [(0, .5), (0, -1.3)], .075); lathe('iron', [(.08, 0), (.13, .04), (.12, .3), (.06, .34)], (0, 0, .3))
        tube('steel', [(0, .5), (0, 1.3)], .07, (1, .1)); tube('steel', curve([(0, .55), (.35, .68), (.5, .4), (.36, .16)]), .06, (1, .3))


@icon('adze')
def _():
    with Group((0, 0, 0), (0, 36, 0), 1.0):
        tube('wood', curve([(.05, .85), (0, .1), (.06, -.6), (0, -1.15)]), .09)
        plate('steel', smooth2([(-.16, .92), (.3, .88), (.86, .55), (.94, .3), (.66, .46), (.2, .56), (-.16, .58)], 5), .4, .04); box('iron', (-.02, 0, .74), (.34, .3, .42))


@icon('spike')
def _():
    with Group((0, 0, 0), (0, 42, 0), 1.0):
        tube('steel', [(0, 1.25), (0, -.25)], .15, (.08, 1)); lathe('brass', [(.12, 0), (.24, .03), (.24, .1), (.12, .13)], (0, 0, -.32))
        lathe('wood', [(0, -1.1), (.16, -1.06), (.2, -.8), (.14, -.55), (.16, -.3), (0, -.3)]); rope(curve([(0, -.1, -1.05), (.3, -.1, -1.2), (.5, -.1, -.9)]), .04)


@icon('cutlass')
def _():
    cutlass((0, 0, -.08), (0, 38, 0), 1.0)


@icon('iron')
def _():
    with Group((0, 0, 0), (0, 40, 0), 1.0):
        plate('steel', [(-.3, 1.05), (.3, 1.05), (.12, .3), (.1, -.1), (-.1, -.1), (-.12, .3)], .1, .04)
        lathe('wood', [(0, -1.05), (.2, -1.0), (.22, -.7), (.16, -.4), (.18, -.12), (0, -.1)]); lathe('iron', [(0, -1.16), (.22, -1.14), (.23, -1.0), (.2, -.98)])


@icon('harpoon')
def _():
    harpoon((0, 0, -.02), (0, 42, 0), .9, 'drift', 'steel', 1.35)


# ---------- armour, by shape

def torso(m, trim='brass', sleeves=True, skirt=1.0, open_=False, y=0):
    if sleeves:
        for s in (-1, 1):
            tube(m, curve([(s * .42, y, .62), (s * .8, y - .05, .25), (s * .92, y - .16, -.3)]), .21, lambda t: 1.0 + .35 * t)
    lathe(m, [(.2, .86), (.3, .8), (.52, .62), (.5, .2), (.44, -.1), (.5 + .18 * skirt, -1.0), (.44 + .18 * skirt, -1.0)], (0, y, 0), size=(1, .62, 1))
    lathe(trim, [(.455, -.06), (.49, -.09), (.49, -.17), (.46, -.2)], (0, y, 0), size=(1.02, .68, 1))
    if open_:
        plate('tar', [(-.05, .6), (.05, .6), (.12, -.98), (-.12, -.98)], .05, .01, at=(0, y - .36, 0), turn=(-4, 0, 0))


@icon('robe')
def _():
    torso('cloth:6A5A4A'); tube('rope', [(0, -.35, -.15), (.05, -.42, -.7)], .035)
    plate('cloth:C8B890', smooth2([(-.3, .8), (.3, .8), (.4, .55), (0, .32), (-.4, .55)], 5), .08, .04, at=(0, -.28, 0))
    ring('brass', .1, .03, (0, -.4, .25))


@icon('vigil_armour')
def _():
    torso('cloth:2F8F88', 'gold'); plate('cloth:F0E2B8', [(-.16, .7), (.16, .7), (.22, -.98), (-.22, -.98)], .05, .02, at=(0, -.36, 0), turn=(-4, 0, 0))
    ball('glow:FFC454*3', (0, -.48, .32), .1); ring('gold', .15, .03, (0, -.46, .32))


@icon('cowl')
def _():
    lathe('cloth:4A5A5E', [(0, 1.05), (.34, .92), (.58, .5), (.6, 0), (.72, -.45), (1.0, -.85), (.94, -.9), (.6, -.6)], (0, .1, .02), (0, 0, 0), (1, .85, 1))
    ball('tar', (0, -.36, .2), (.4, .22, .5)); tube('cloth:7A8E90', curve([(-.44, -.42, -.2), (-.42, -.48, .4), (0, -.46, .82), (.42, -.48, .4), (.44, -.42, -.2), (0, -.62, -.42)], closed=True), .07, closed=True)


@icon('mail')
def _():
    torso('steel', 'leather', True, .5)
    for r in range(9):
        for k in range(9):
            z = .55 - r * .17; w = .46 if z > -.1 else .5
            x = (k - 4 + (r % 2) * .5) * .11
            if abs(x) < w - .04:
                ring('iron', .055, .016, (x, -.33 * math.sqrt(max(.05, 1 - (x / w) ** 2)) - .05, z), (20, 0, 0))


@icon('cloak')
def _():
    for k in range(9):
        a = (k - 4) / 4
        tube('cloth:3A5A78', curve([(a * .26, -.22 * (1 - abs(a)), .76), (a * .6, -.3 * (1 - abs(a)), .3), (a * .8, -.22, -.4), (a * .92, -.12, -1.04)]), .17, lambda t: .7 + .55 * t)
    tube('bone', curve([(-.6, -.1, .5), (-.28, -.32, .82), (.28, -.32, .82), (.6, -.1, .5)]), .15); lathe('brass', [(0, .1), (.18, .08), (.22, 0)], (0, -.5, .6), (90, 0, 0))


def boot(m='leather', at=(0, 0, 0), size=1.0, trim='brass'):
    with Group(at, (0, 0, 18), size):
        plate(m, smooth2([(-.34, .95), (.2, .95), (.18, .1), (.28, -.25), (.76, -.4), (.86, -.66), (-.4, -.66), (-.36, 0)], 6), .36, .1)
        plate('tar', smooth2([(-.44, -.64), (.9, -.64), (.92, -.8), (-.42, -.82)], 5), .44, .04); plate(trim, [(-.4, .78), (.26, .78), (.26, .98), (-.4, .98)], .46, .03)
        tube(trim, [(-.36, -.24, .1), (.2, -.24, .02)], .04)


ICONS['boots'] = lambda: (boot(at=(-.28, .25, .12), size=.86), boot(at=(.12, -.25, -.12), size=.92))


def _sandal(at, turn, s=1):
    with Group(at, turn, .95):
        plate('drift', smooth2([(-.3, 1.0), (.1, 1.08), (.32, .7), (.2, 0), (.26, -.7), (0, -1.0), (-.28, -.7), (-.2, 0), (-.36, .6)], 6), .14, .05)
        for z in (.55, .28, -.3, -.6):
            tube('leather', curve([(-.33, -.05, z), (0, -.36, z + .06), (.31, -.05, z)]), .055)
        tube('leather', [(0, -.36, .6), (0, -.36, .3)], .05)


ICONS['sandals'] = lambda: (_sandal((-.42, 0, .05), (0, -14, 0)), _sandal((.42, 0, -.05), (0, 14, 0)))


@icon('coat')
def _():
    torso('paint:3F4A4E', 'leather', True, 1.0, True)
    for z in (.42, .2, -.02, -.42):
        for s in (-1, 1):
            ball('brass', (s * .16, -.42 + .02 * abs(z), z), .05)
    for s in (-1, 1):
        plate('leather', [(s * .04, .72), (s * .36, .78), (s * .3, .44)], .06, .03, at=(0, -.34, 0))


@icon('wrecker_armour')
def _():
    torso('paint:7A2A46', 'gold', True, 1.1, True)
    for z in (.42, .2, -.02, -.42):
        for s in (-1, 1):
            ball('gold', (s * .16, -.42 + .02 * abs(z), z), .055)
    for s in (-1, 1):
        plate('gold', [(s * .04, .72), (s * .4, .8), (s * .32, .42)], .06, .03, at=(0, -.34, 0)); ball('gold', (s * .58, -.05, .66), (.2, .2, .1))


@icon('vest')
def _():
    torso('leather', 'brass', False, .35, True)
    for r in range(4):
        for k in (-2, -1, 1, 2):
            ball('steel', (k * .15, -.34 * math.sqrt(1 - (k * .15 / .56) ** 2) - .02, .45 - r * .3), .04)
    for s in (-1, 1):
        ball('leather', (s * .5, 0, .62), (.2, .24, .16))


@icon('breakwater_armour')
def _():
    torso('steel', 'gold', False, .3)
    plate('steel', smooth2([(-.45, .6), (0, .7), (.45, .6), (.36, 0), (0, -.12), (-.36, 0)], 6), .12, .06, at=(0, -.3, 0))
    for s in (-1, 1):
        ball('stone', (s * .62, 0, .56), (.32, .34, .26)); ring('gold', .28, .04, (s * .62, -.05, .42), (80, 0, 0))
    for z in (.36, .18):
        tube('glow:6FE8E0*1.8', curve([(-.26, -.46, z), (-.12, -.48, z + .1), (.02, -.48, z), (.14, -.48, z + .1), (.28, -.46, z)]), .03)


@icon('hat')
def _():
    with Group((0, 0, -.1), (24, 12, 0), 1.0):
        lathe('paint:D8A62E', [(0, .7), (.3, .64), (.46, .4), (.5, .02), (.76, -.1), (1.05, -.3), (1.02, -.36), (.5, -.12)], size=(1, 1.1, 1))
        lathe('leather', [(.5, .06), (.53, .02), (.53, -.05), (.5, -.06)], size=(1, 1.1, 1))


# ---------- money and the like

@icon('coin')
def _():
    lathe('gold', [(0, .08), (.6, .07), (.78, .12), (.86, .06), (.86, -.08), (0, -.08)], (0, 0, 0), (84, 0, 14), 1.1)
    with Group((0, -.14, 0), (0, 14, 0), .55):
        tube('gold', [(0, .55), (0, -.6)], .1); tube('gold', curve([(-.6, -.15), (-.45, -.5), (0, -.72), (.45, -.5), (.6, -.15)]), .1); ring('gold', .16, .08, (0, 0, .7)); tube('gold', [(-.32, .35), (.32, .35)], .08)


@icon('chest')
def _():
    with Group((0, 0, -.1), (14, 0, 24), .95):
        box('wood', (0, 0, -.36), (1.9, 1.1, .85), bevel=.05)
        lathe('wood', [(0, -.94), (.56, -.94), (.56, .94), (0, .94)], (0, 0, .1), (0, 90, 0))
        for x in (-.86, 0, .86):
            tube('brass', [(x, -.6 * math.cos(a), .1 + .6 * math.sin(a)) for a in np.linspace(0, math.pi, 24)], .07); box('brass', (x, -.56, -.36), (.16, .08, .9))
        box('brass', (0, -.6, .04), (.36, .14, .38)); ball('tar', (0, -.68, .02), (.05, .03, .09))


if __name__ == '__main__':
    work, out, names = sys.argv[1], sys.argv[2], sys.argv[3:] or list(ICONS)
    os.makedirs(work, exist_ok=True)
    for i, name in enumerate(names):
        reset()
        if name not in GROUND:
            bpy.context.scene.camera.data.lens = 93   # gear fills its square
        ICONS[name]()
        png = os.path.join(work, name + '.png')
        shoot(png)
        finish(png, os.path.join(out, name + '.png'), GROUND.get(name), sum(map(ord, name)))
