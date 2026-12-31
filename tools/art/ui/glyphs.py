"""Writes the interface's small signs as SVG, white, for the game to wash with a colour.

    python3 tools/art/ui/glyphs.py game/assets/ui/glyphs

One family: solid shapes with a heavy even line, on a square of 64.
"""
import math, os, sys
out = sys.argv[1] if len(sys.argv) > 1 else 'game/assets/ui/glyphs'
S = 'fill="none" stroke="#fff" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"'


def p(d, w=None):
    """A solid shape, or with a width, a line."""
    return '<path d="%s" %s/>' % (d, S % w if w else 'fill="#fff" fill-rule="evenodd"')


def c(x, y, r, w=None):
    return '<circle cx="%s" cy="%s" r="%s" %s/>' % (x, y, r, S % w if w else 'fill="#fff"')


def turn(a, s):
    return '<g transform="rotate(%s 32 32)">%s</g>' % (a, s)


SWORD = p('M32 3 L38 12 V38 H26 V12 Z') + p('M17 38 H47 V44 H17 Z') + p('M29 44 H35 V55 H29 Z') + c(32, 57.5, 4)
teeth = ''.join(turn(a, p('M28 2 H36 L38 14 H26 Z')) for a in range(0, 360, 45))

G = {
    'tank': p('M32 4 L55 11 V31 C55 45 45 54 32 60 C19 54 9 45 9 31 V11 Z M32 12 L17 16.5 V31 C17 40 23 47 32 51.5 Z'),
    'healer': p('M24 6 H40 V24 H58 V40 H40 V58 H24 V40 H6 V24 H24 Z'),
    'dps': turn(45, SWORD),
    'swords': turn(45, SWORD) + turn(-45, SWORD),
    'time': p('M14 5 H50 V12 H46 C46 23 40 27 36 32 C40 37 46 41 46 52 H50 V59 H14 V52 H18 C18 41 24 37 28 32 C24 27 18 23 18 12 H14 Z M25 14 C26 20 30 24 32 26 C34 24 38 20 39 14 Z'),
    'skull': p('M32 4 C16 4 7 15 7 28 C7 37 11 42 17 45 V55 H24 V49 H29 V55 H35 V49 H40 V55 H47 V45 C53 42 57 37 57 28 C57 15 48 4 32 4 Z M21 24 A6.5 7 0 1 0 21.1 24 Z M43 24 A6.5 7 0 1 0 43.1 24 Z M32 36 L28 43 H36 Z'),
    # a ship's lantern: ring, pointed cap, glass that swells, foot
    'lamp': p('M32 10 L46 23 H18 Z M20 26 H44 L49 38 L44 52 H20 L15 38 Z M32 28 C37 34 39.5 37 39.5 41.5 A7.5 7.5 0 0 1 24.5 41.5 C24.5 37 27 34 32 28 Z M17 55 H47 V61 H17 Z') + p('M32 9 A4 4 0 1 1 32.1 9', 3),
    'count': p('M13 12 V52 M25 12 V52 M37 12 V52 M49 12 V52 M5 44 L59 20', 6),
    'gear': p('M22 6 C25 12 39 12 42 6 L58 14 L53 29 L46 27 V58 H18 V27 L11 29 L6 14 Z'),
    'weapon': turn(45, SWORD),
    'armour': p('M22 6 C25 12 39 12 42 6 L58 14 L53 29 L46 27 V58 H18 V27 L11 29 L6 14 Z'),
    'trinket': p('M10 6 C12 20 22 24 32 25 C42 24 52 20 54 6', 4.5) + p('M32 24 L46 38 L32 60 L18 38 Z M32 32 L25 39 L32 50 Z'),
    'map': p('M5 12 L22 5 L42 12 L59 5 V52 L42 59 L22 52 L5 59 Z M22 13 V44 L42 51 V20 Z'),
    'compass': c(32, 32, 26, 5) + p('M44 18 L36 37 L20 46 L28 27 Z'),
    'settings': c(32, 32, 16, 6) + c(32, 32, 5) + ''.join(turn(a, p('M32 32 V5', 5) + c(32, 5, 3.4)) for a in range(0, 360, 45)),
    'keys': p('M6 16 H58 V50 H6 Z M12 22 V28 H19 V22 Z M25 22 V28 H32 V22 Z M38 22 V28 H52 V22 Z M12 35 V44 H18 V35 Z M23 36 V43 H42 V36 Z M47 35 V44 H52 V35 Z'),
    'sound': p('M6 23 H17 L32 9 V55 L17 41 H6 Z') + p('M41 22 C46 28 46 36 41 42 M49 14 C58 25 58 39 49 50', 5),
    'mute': p('M6 23 H17 L32 9 V55 L17 41 H6 Z') + p('M42 24 L57 40 M57 24 L42 40', 5),
    'back': p('M30 12 L10 32 L30 52 M11 32 H55', 8),
    'left': p('M42 8 L18 32 L42 56', 9), 'right': p('M22 8 L46 32 L22 56', 9), 'down': p('M8 22 L32 46 L56 22', 9), 'up': p('M8 42 L32 18 L56 42', 9),
    'check': p('M9 34 L25 50 L56 14', 9), 'cross': p('M13 13 L51 51 M51 13 L13 51', 9),
    'lock': p('M12 28 H52 V58 H12 Z M32 36 A5 5 0 0 0 29.5 45 L28 52 H36 L34.5 45 A5 5 0 0 0 32 36 Z') + p('M20 28 V19 C20 4 44 4 44 19 V28', 6),
    'star': p('M32 3 L40.5 22 L61 24.5 L46 38.5 L50 59 L32 48.5 L14 59 L18 38.5 L3 24.5 L23.5 22 Z'),
    'plus': p('M32 9 V55 M9 32 H55', 9), 'minus': p('M9 32 H55', 9),
    'note': p('M50 5 C32 10 18 26 14 46 L8 59 L13 60 L19 48 C38 46 54 28 57 6 Z M44 16 L22 42 L24 34 Z'),
    'trash': p('M14 20 H50 L46 59 H18 Z M23 27 L25 52 H29 L28 27 Z M36 27 L35 52 H39 L41 27 Z M10 10 H24 V5 H40 V10 H54 V16 H10 Z'),
    'boss': p('M6 50 L4 18 L19 32 L32 8 L45 32 L60 18 L58 50 Z M10 54 H54 V60 H10 Z'),
    'eye': p('M2 32 C14 12 50 12 62 32 C50 52 14 52 2 32 Z M32 20 A12 12 0 1 0 32.1 20 Z') + c(32, 32, 6),
    'team': c(32, 17, 10) + p('M14 56 C14 38 22 31 32 31 C42 31 50 38 50 56 Z') + c(11, 25, 6.5) + p('M2 50 C2 38 6 34 13 34 C10 40 9 45 9 50 Z') + c(53, 25, 6.5) + p('M62 50 C62 38 58 34 51 34 C54 40 55 45 55 50 Z'),
    'copy': p('M6 6 H40 V16 H22 V46 H6 Z M26 20 H58 V58 H26 Z M33 29 V34 H51 V29 Z M33 41 V46 H51 V41 Z'),
    'load': p('M32 5 V38 M18 25 L32 39 L46 25', 8) + p('M6 42 H14 V52 H50 V42 H58 V60 H6 Z'),
    'save': p('M32 39 V7 M18 20 L32 6 L46 20', 8) + p('M6 42 H14 V52 H50 V42 H58 V60 H6 Z'),
    'reset': p('M14 22 A21 21 0 1 1 11 36', 7) + p('M5 9 L9 29 L28 22 Z'),
    'info': p('M32 4 A28 28 0 1 0 32.1 4 Z M28 14 H36 V22 H28 Z M27 27 H37 V50 H27 Z'),
    'patrol': p('M20 6 C27 6 28 14 27 21 L25 28 H15 C11 18 12 6 20 6 Z M15 32 H25 C25 39 15 39 15 32 Z M44 24 C52 24 53 36 49 46 H39 L37 39 C36 32 37 24 44 24 Z M39 50 H49 C49 57 39 57 39 50 Z'),
    'gate': p('M8 60 V26 C8 -2 56 -2 56 26 V60 H49 V27 C49 7 15 7 15 27 V60 Z') + p('M23 18 V58 M32 14 V58 M41 18 V58 M15 32 H49 M15 45 H49', 4),
    'flag': p('M12 4 H18 V60 H12 Z M20 7 C32 1 40 15 56 8 V34 C40 41 32 27 20 33 Z'),
    'coin': p('M32 4 A28 28 0 1 0 32.1 4 Z M32 11 A21 21 0 1 1 31.9 11 Z') + c(32, 21, 4, 3.5) + p('M32 25 V46 M20 38 C22 48 42 48 44 38 M25 31 H39', 4),
    'chest': p('M8 28 C8 10 16 8 22 8 H42 C48 8 56 10 56 28 Z M8 32 H26 V41 H38 V32 H56 V56 H8 Z M29 28 H35 V38 H29 Z'),
    'range': c(32, 32, 20, 5) + p('M32 3 V16 M32 48 V61 M3 32 H16 M48 32 H61', 5) + c(32, 32, 4),
    'play': p('M14 5 L56 32 L14 59 Z'), 'pause': p('M12 6 H26 V58 H12 Z M38 6 H52 V58 H38 Z'),
    'home': p('M4 32 L32 6 L60 32 L55 37 L32 16 L9 37 Z M14 37 L32 21 L50 37 V58 H38 V42 H26 V58 H14 Z'),
    'anchor': c(32, 11, 6, 5) + p('M32 17 V58 M20 26 H44 M8 38 C10 52 22 58 32 58 C42 58 54 52 56 38', 6) + p('M2 42 L9 30 L18 41 Z M62 42 L55 30 L46 41 Z'),
    'speed': p('M8 50 A28 28 0 1 1 56 50', 6) + p('M32 42 L46 20', 6) + c(32, 42, 6),
    'mouse': p('M32 4 C18 4 12 13 12 24 V42 C12 53 20 60 32 60 C44 60 52 53 52 42 V24 C52 13 46 4 32 4 Z M29 11 V28 H19 V24 C19 17 22 12 29 11 Z M35 11 C42 12 45 17 45 24 V28 H35 Z'),
}
os.makedirs(out, exist_ok=True)
for name, body in G.items():
    with open(os.path.join(out, name + '.svg'), 'w') as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">%s</svg>\n' % body)
