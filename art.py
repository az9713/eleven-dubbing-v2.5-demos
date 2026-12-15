"""Original square sleeve illustrations in SVG."""

import random


def sleeve(song):
    rng = random.Random(42)
    R = rng.uniform
    pick = rng.choice
    sky, mid, base, orb, light, deep = (
        ("#3d326c", "#e36b78", "#ffb467", "#ffe599", "#ffc290", "#201e41")
        if song
        else ("#060f2b", "#155281", "#50a7b8", "#fff7d3", "#ffdb78", "#091630")
    )
    items = [
        f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600">
    <defs>
    <linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset=".68" stop-color="{mid}"/><stop offset="1" stop-color="{base}"/></linearGradient>
    <linearGradient id="water" x2=".15" y2="1"><stop stop-color="{mid}"/><stop offset=".8" stop-color="{deep}"/></linearGradient>
    <radialGradient id="halo"><stop stop-color="{orb}" stop-opacity=".36"/><stop offset="1" stop-color="{orb}" stop-opacity="0"/></radialGradient>
    <filter id="texture"><feTurbulence baseFrequency=".58" numOctaves="3" stitchTiles="stitch"/></filter>
    </defs>
    <path fill="url(#sky)" d="M0 0H600V410H0z"/>'''
    ]
    add = items.append

    def box(x, y, w, h, c, opacity=1):
        add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c}" opacity="{opacity:.2f}"/>'
        )

    def line(x, y, X, Y, c, w=1):
        add(
            f'<path d="M{x:.1f} {y:.1f}L{X:.1f} {Y:.1f}" stroke="{c}" stroke-width="{w:.1f}"/>'
        )

    def dot(x, y, r, c):
        add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

    cx, cy, r = (375, 296, 97) if song else (413, 158, 53)
    for i in range(65):
        dot(int(R(0, 600)), int(R(0, 230)), pick([0.55, 0.7, 0.9, 1.4]), orb)
    dot(cx, cy, r * 2.25, "url(#halo)")
    dot(cx, cy, r, orb)
    for i in range(16):
        x, y = R(-120, 575), R(130, 355)
        for j in range(5):
            box(
                x + R(-30, 34),
                y + R(-5, 5),
                R(20, 152),
                R(0.35, 3.5),
                pick([base, orb, sky]),
                R(0.065, 0.22),
            )
    for x, y, k in [(246, 174, 0.8), (211, 193, 1.1), (172, 185, 0.52)] if song else []:
        add(
            f'<path transform="translate({x} {y}) scale({k})" fill="{deep}" d="M-15 -6 Q-6 -6 0 0 Q5 -9 16 -10 Q6 -6 0 5 Q-8 -4 -15 -6"/>'
        )
    add(
        f'<path d="M0 302L57 329L92 319L140 344L210 325L243 336L285 341L320 358L399 340L442 350L537 286L562 303L600 297V400H0Z" fill="{sky}" opacity=".48"/>'
    )
    if not song:
        for layer in range(2):
            x = -5
            while x < 600:
                w = R(13, 46)
                h = R(35, 135) * (1 + abs(x - 300) / 480) if layer == 0 else R(18, 85)
                y = 399 - h
                c = ["#1a4361", "#102b49"][layer]
                box(x, y, w, h, c)
                box(x + 4, y - 5, w / 2, 6, c)
                if R(0, 1) < 0.32:
                    line(x + 6, y, x + 6, y - 23, c, 1.7)
                    dot(round(x + 6), round(y - 23), 1.5, "#ff645d")
                for xx in range(int(x + 3), int(x + w - 4), 7):
                    for yy in range(int(y + 8), 392, 10):
                        if R(0, 1) < 0.45:
                            box(
                                xx,
                                yy,
                                4,
                                2.8,
                                pick([light, "#74cfde", "#ff8865"]),
                                R(0.35, 1),
                            )
                x += w + R(0.2, 3)
    else:
        add(
            f'<path d="M0 286L55 297L170 365L217 386L265 391L340 397L600 398V430H0Z M600 325L540 358L451 395H600Z" fill="{deep}"/>'
        )
        for _ in range(90):
            box(R(0, 186), R(371, 397), R(1, 5), 1.7, light)
    box(0, 398, 600, 202, "url(#water)")
    for i in range(365):
        x = R(0, 600)
        y = R(399, 600)
        if song and abs(x - cx) < R(12, 105):
            c = orb
        elif not song and min(abs(x - p) for p in [77, 174, 332, 452, 501]) < 13:
            c = light
        else:
            c = pick([deep, sky, mid, base])
        box(x, y, R(3, 49), R(0.5, 2.7), c, R(0.16, 0.93))
    if not song:
        # Elevated railway
        box(0, 382, 600, 19, deep)
        for x in [17, 333, 572]:
            box(x, 400, 16, 57, deep)
            line(x + 8, 431, x - 24, 400, deep, 8)
            line(x + 8, 431, x + 40, 400, deep, 8)
        box(0, 380, 600, 2, light)
        for x in [-59, 123, 305]:
            add(
                f'<rect x="{x}" y="326" width="179" height="50" rx="6" fill="#b6ccd3"/>'
            )
            box(x, 355, 179, 16, "#254968")
            box(x, 357, 179, 4, "#ff9e48")
            box(x + 17, 321, 48, 5, "#142648")
            for j in range(7):
                xx = x + 6 + j * 24
                box(xx, 334, 21, 18, deep)
                box(xx + 1, 335, 19, 16, pick([light, "#fff6cd", "#ffb45c"]))
                if j in (1, 5):
                    box(xx, 332, 21, 41, "#34536c")
                    for off in [2, 11]:
                        box(xx + off, 335, 8, 15, light)
                elif R(0, 1) < 0.9:
                    dot(xx + 8, 345, 3, deep)
                    box(xx + 4, 348, 9, 4, deep)
            box(x + 8, 376, 160, 5, deep)
        box(471, 333, 11, 19, deep)
        dot(480, 364, 3, "#ff6147")
        dot(480, 364, 18, "url(#halo)")
        for x in [24, 257, 519]:
            box(x, 267, 5, 116, deep)
            line(x - 17, 269, x + 24, 269, deep, 4)
            line(x, 294, x + 23, 269, deep, 3)
            add(
                f'<path d="M{x} 268q130 29 262 0" fill="none" stroke="{deep}" stroke-width="2"/>'
            )
        line(0, 305, 600, 305, deep, 1.8)
    # Foreground coastal road, fence, power lines
    add(f'<path d="M0 506L600 493V600H0Z" fill="{deep}"/>')
    for x in range(3, 620, 55):
        line(x, 449 - 0.022 * x, x, 528, deep, 6)
    for y in [447, 475, 503]:
        line(0, y, 600, y - 13, deep, 5)
        line(0, y - 3, 600, y - 16, base, 1)
    for _ in range(94):
        x = R(-40, 600)
        box(
            x, R(515, 600), R(3, 114), R(0.5, 2), pick([mid, light, sky]), R(0.06, 0.33)
        )
    for x, h, w in [(89, 41, 15), (557, 184, 9)]:
        line(x, h, x + 6, 535, deep, w)
        for dy in [13, 48, 76]:
            line(x - 38, h + dy, x + 42, h + dy, deep, w * 0.42)
            for dx in [-31, -19, 24, 36]:
                line(x + dx, h + dy, x + dx, h + dy - 10, deep, 4)
        line(x, h + 137, x + 39, h + 76, deep, 4)
    for i in [0, 12, 36, 71, 75, 99]:
        add(
            f'<path d="M-20 {i + 26}L65 {i + 47}Q320 {i + 196} 588 {i + 184}L640 {i + 164}" fill="none" stroke="{deep}" stroke-width="{1.4 if i != 71 else 4}"/>'
        )
    # A passenger in a windblown yellow coat
    if not song:
        add("""<g transform="translate(224 425)">
        <path d="M-11 49L-7 94L-16 100H-2L4 60L8 96L18 97L14 91L16 48" fill="#050b1a"/>
        <path d="M-10 9Q-9 -12 4 -11Q17 -9 14 3L10 12L17 24L22 59L-27 60L-15 26Z" fill="#ffc342"/>
        <path d="M-12 18L-24 50L-18 51L-8 34L-12 60H-26Z M8 15L13 51L19 59L16 26Z" fill="#d48329"/>
        <path d="M-11 10Q-2 15 11 10L7 18L-8 19Z" fill="#fa9c2d"/>
        <path d="M-5 10Q-26 4 -47 15L-29 12L-51 21L-6 15Z" fill="#fa6457"/></g>""")
    else:
        for dx, dy in [(0, 0), (4, 4)]:
            line(0, 555 + dy, 600, 534 + dy, light, 1.5)
        for x in [0, 193, 396]:
            line(x, 584, x + 100, 580, base, 4)
    add(
        '<rect width="600" height="600" filter="url(#texture)" opacity=".17" style="mix-blend-mode:screen"/></svg>'
    )
    return "".join(items)
