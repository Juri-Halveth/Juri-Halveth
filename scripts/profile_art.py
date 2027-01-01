"""Static artwork for the profile builder. No scripts, remote fonts or raster assets."""

from html import escape

CARD = (392, 206)
BANNER = (790, 144)


def sky(width, height):
    """Fixed coordinates keep the star field identical between builds."""
    points = []
    for i in range(width // 6):
        x = 12 + (i * 193 + i * i * 7) % (width - 24)
        y = 8 + (i * 61 + i * i * 3) % (height - 16)
        radius = ('.5', '.8', '1', '.6', '.5')[i % 5]
        points.append(f'<circle cx="{x}" cy="{y}" r="{radius}" opacity=".{2 + i % 6}"/>')
    return '<g fill="#e1eaff">' + ''.join(points) + '</g>'


def sparks(points):
    return ''.join(
        f'<path transform="translate({x} {y}) scale({scale})" '
        'd="M0 -6Q.6 -.7 5 0Q.6 .7 0 6Q-.6 .7 -5 0Q-.6 -.7 0 -6" fill="currentColor"/>'
        for x, y, scale in points
    )


def scene(size, title, description, body, accent, base):
    w, h = size
    inset = 0 if size == BANNER else 4
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title description" color="{accent}" font-family="Segoe UI,Arial,sans-serif">
<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>
<defs>
<linearGradient id="night" x2="0" y2="1"><stop stop-color="{base}"/><stop offset="1" stop-color="#0b101e"/></linearGradient>
<radialGradient id="glow"><stop stop-color="{accent}" stop-opacity=".65"/><stop offset=".48" stop-color="{accent}" stop-opacity=".21"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<linearGradient id="metal" x1="0" y1="0" x2=".95" y2=".75"><stop stop-color="#fff"/><stop offset=".52" stop-color="{accent}"/><stop offset="1" stop-color="{accent}" stop-opacity=".48"/></linearGradient>
<linearGradient id="glass" x2=".15" y2="1"><stop stop-color="{accent}" stop-opacity=".5"/><stop offset="1" stop-color="{accent}" stop-opacity=".06"/></linearGradient>
<clipPath id="frame"><rect x="{inset // 2}" y="{inset}" width="{w - inset}" height="{h - inset * 2}" rx="15"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="url(#night)"/>
{body}
</g></svg>
'''


def banner_svg(tagline):
    # Two families of curves meet at the bright, narrow waist of the hourglass.
    threads = []
    for i in range(25):
        threads.append(
            f'<path d="M325 {151 - i * 2} C457 {141 - i * 5} 520 {8 - i * 3} 606 72 S748 {171 - i * 4} 829 {23 + i * 5}" opacity=".{13 + i}"/>'
        )
        threads.append(
            f'<path d="M325 {-7 + i * 2} C457 {3 + i * 5} 520 {136 + i * 3} 606 72 S748 {-27 + i * 4} 829 {121 - i * 5}" opacity=".{13 + i}"/>'
        )
    art = f"""<defs>
<linearGradient id="stream"><stop stop-color="#a88fff" stop-opacity="0"/><stop offset=".32" stop-color="#a081ff"/><stop offset=".56" stop-color="#fff4e2"/><stop offset=".7" stop-color="#ffc16b"/><stop offset="1" stop-color="#fd782f" stop-opacity=".35"/></linearGradient>
<radialGradient id="gold"><stop stop-color="#ffe2ad"/><stop offset=".24" stop-color="#ff9953" stop-opacity=".38"/><stop offset="1" stop-color="#ff9953" stop-opacity="0"/></radialGradient>
</defs>
<ellipse cx="474" cy="69" rx="216" ry="152" fill="url(#glow)" opacity=".55"/>
<ellipse cx="677" cy="68" rx="126" ry="116" fill="url(#gold)" opacity=".43"/>
{sky(790, 144)}
<g fill="none" stroke="url(#stream)" stroke-width=".92">{''.join(threads)}</g>
<g fill="none" stroke="#dac6ff" stroke-width=".8" opacity=".42">
<ellipse cx="606" cy="72" rx="107" ry="68"/><ellipse cx="606" cy="72" rx="174" ry="99" transform="rotate(-16 606 72)"/>
<circle cx="606" cy="72" r="52" stroke-dasharray="1 5"/>
</g>
<g fill="#fff2cf"><circle cx="499" cy="72" r="2"/><circle cx="713" cy="72" r="2"/><circle cx="606" cy="4" r="2"/></g>
<circle cx="606" cy="72" r="51" fill="url(#gold)"/>
<ellipse cx="606" cy="72" rx="99" ry="3" fill="url(#gold)"/>
<path d="M606 44 Q607 71 626 72Q607 73 606 100Q605 73 586 72Q605 71 606 44" fill="#ffffec"/>
{sparks([(377, 36, 0.85), (509, 119, 0.75), (458, 60, 0.7), (743, 48, 1.1), (691, 103, 0.6)])}
<text x="38" y="75" font-size="54" letter-spacing="7" font-weight="650" fill="#f7f8ff">HALVETH</text>
<text x="41" y="111" font-size="23" letter-spacing=".5" fill="#d2d7ee">{escape(tagline)}</text>"""
    return scene(BANNER, 'Halveth', tagline, art, '#9d84ff', '#11172b')


def orbit():
    rings = ''.join(
        f'<ellipse rx="{r}" ry="{r / 6:.1f}" opacity="{a}"/>'
        for r, a in [(116, '.18'), (101, '.35'), (87, '.6'), (76, '.85'), (62, '.6')]
    )
    return f"""<g transform="rotate(-13)">
<ellipse rx="139" ry="33" fill="url(#glow)"/>
<g fill="none" stroke="currentColor" stroke-width="1">{rings}</g>
<circle r="49" fill="url(#glow)"/>
<circle r="32" fill="#070918" stroke="currentColor" stroke-width="5" stroke-opacity=".46"/>
<circle r="30" fill="#060815" stroke="url(#metal)" stroke-width="2.2"/>
<path d="M-39 1C-35-49 34-51 39 1" stroke="#b984ff" fill="none" stroke-width="1.5"/>
<path d="M-32 -4A32 32 0 0 1 31 -6" stroke="#fff5ff" fill="none" stroke-width="2.4"/>
<path d="M-85 0Q0 24 85 0Q0 39 -85 0" fill="#8151ef"/>
<path d="M-91 0Q0 15 91 0Q0 30 -91 0" fill="url(#metal)"/>
<path d="M-72 3Q0 19 72 3" stroke="#fff7de" stroke-width="2" fill="none"/>
<g fill="#faf7ff"><circle cx="-86" cy="5" r="2.3"/><circle cx="91" cy="-7" r="1.8"/></g>
</g>"""


def flask():
    return """<g fill="none" stroke="currentColor">
<g opacity=".44" stroke-width="1">
<ellipse rx="90" ry="23" transform="rotate(-16)"/><ellipse rx="90" ry="23" transform="rotate(16)"/>
<circle r="50" stroke-dasharray="1 5"/></g>
<g stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
<path d="M-12 -37V-11L-35 26Q-41 39-25 39H25Q41 39 35 26L12-11V-37Z" stroke="url(#metal)" fill="#103038"/>
<rect x="-16" y="-43" width="32" height="7" rx="3.5" fill="#22464a" stroke="#c3ffed"/>
<path d="M-19 9C-4 0 5 20 20 9L31 28Q34 34 25 34H-25Q-34 34-31 28Z" fill="url(#glass)" stroke="none"/>
<path d="M-19 9C-4 0 5 20 20 9" stroke="#96ffe4"/>
<path d="M-7 -29V-13M-10-6L-17 4" stroke="#d4fff2" opacity=".9"/>
</g>
<circle cx="33" cy="-28" r="4"/><circle cx="24" cy="-17" r="2.5"/><circle cx="-5" cy="20" r="3"/>
<g fill="#c2ffeb" stroke="none"><circle cx="6" cy="2" r="2.5"/><circle cx="9" cy="27" r="1.6"/><circle cx="-66" cy="3" r="3"/><circle cx="66" cy="33" r="2.3"/></g>
</g>"""


def search():
    return """<g stroke="currentColor" stroke-linejoin="round" fill="none">
<g opacity=".38"><circle cx="5" r="52" stroke-dasharray="2 5"/>
<path d="M-105 7L-77-13L-52 3M41-17L64-28L95 4L72 17L41-17M64-28L72 17"/>
<circle cx="64" cy="-28" r="3"/><circle cx="95" cy="4" r="2"/><circle cx="72" cy="17" r="2"/><circle cx="-77" cy="-13" r="3"/></g>
<g transform="translate(-13 -4) rotate(-12)" stroke-width="1.8">
<rect x="-34" y="-27" width="49" height="62" rx="6" fill="#182f51"/>
<rect x="-25" y="-36" width="50" height="63" rx="6" fill="#142442" stroke="url(#metal)"/>
<path d="M-16-23H11M-16-14H6M-16-5H9M-16 4H4" stroke-width="2.5" stroke-linecap="round"/></g>
<path d="M34 19L52 37" stroke-width="8" stroke-linecap="round"/>
<path d="M34 17L52 35" stroke="#e1f3ff" stroke-width="2" stroke-linecap="round"/>
<circle cx="17" cy="2" r="25" stroke="url(#metal)" stroke-width="3" fill="#112749"/>
<circle cx="17" cy="2" r="21" stroke-opacity=".65" fill="url(#glass)"/>
<path d="M-1 6L10-3L20 6L31-9" stroke-width="1.6"/>
<g fill="#ebf8ff"><circle cx="10" cy="-3" r="2.5"/><circle cx="20" cy="6" r="2.5"/><circle cx="31" cy="-9" r="2.5"/></g>
</g>"""


def book():
    return """<g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">
<g opacity=".46"><path d="M-52 -4H-71L-87 -20H-100M-51 13H-72L-82 23H-98M52-4H71L87-20H100M51 13H72L82 23H98"/>
<circle cx="-100" cy="-20" r="2"/><circle cx="100" cy="-20" r="2"/><circle cx="-98" cy="23" r="2"/><circle cx="98" cy="23" r="2"/></g>
<g stroke-width="2.3">
<path d="M-47-5V32Q-17 32 0 43Q17 32 47 32V-5" fill="#302131"/>
<path d="M-40-12Q-15-12 0 0Q15-12 40-12V25Q16 25 0 37Q-16 25-40 25Z" fill="url(#glass)" stroke="url(#metal)"/>
<path d="M0 1V36M-31-3Q-19-2-9 4M-31 5Q-19 6-9 12M-31 13Q-19 14-9 20M31-3Q19-2 9 4M31 5Q19 6 9 12M31 13Q19 14 9 20" stroke-width="1.6"/>
<path d="M-13-40L-23-31L-13-22M13-40L23-31L13-22M4-45L-4-17" stroke="#ffe6aa" stroke-width="3.1"/>
</g></g>"""


MOTIFS = {'korridot': orbit, 'research': flask, 'nova': search, 'learning': book}


def card_svg(common, localized):
    title = localized['title']
    caption = localized['caption']
    description = ' '.join(localized['description'] + [localized['mode'], ', '.join(common['tech'])])
    art = f"""<ellipse cx="196" cy="60" rx="175" ry="113" fill="url(#glow)" opacity=".54"/>
{sky(392, 115)}
<g transform="translate(196 62)">{MOTIFS[common['id']]()}</g>
{sparks([(65, 75, 0.9), (113, 29, 0.7), (269, 27, 0.85), (311, 78, 0.65), (106, 99, 0.58)])}
<path d="M355 34L367 22M355 22H367V34" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<g text-anchor="middle">
<text x="196" y="146" font-size="29" font-weight="650" fill="#f7f9ff">{escape(title)}</text>
<text x="196" y="178" font-size="18" fill="currentColor">{escape(caption)}</text>
</g>"""
    return scene(CARD, title, description, art, common['accent'], common['shade'])


STRIP = (392, 84)
SYMBOLS = {
    'field': (
        '#aabaff',
        """<path d="M-21 0Q-7-22 9-12L18-6M-21 0Q-7 22 9 12L18 6"/>
<path d="M-19 0H19" stroke-dasharray="2 5"/>
<circle cx="-19" cy="0" r="3" fill="currentColor"/><circle cx="18" cy="-6" r="3"/>
<circle cx="18" cy="6" r="3" fill="currentColor"/>""",
    ),
    'state': (
        '#69e7dc',
        """<path d="M-21-5L0-18L21-5L0 8Z" fill="url(#glass)"/>
<path d="M-21 3L0 16L21 3M0-18V8" stroke-opacity=".85"/>
<circle cx="0" cy="8" r="2" fill="currentColor"/>""",
    ),
    'station': (
        '#8ed0ff',
        """<path d="M0-21L18-11V10L0 21L-18 10V-11ZM-18-11L0 0L18-11M0 0V21"/>
<path d="M-9-5L0-11L8-6L0 0Z" fill="currentColor"/><circle r="2.6" fill="currentColor"/>""",
    ),
    'review': (
        '#ffd58c',
        """<path d="M-17-15L0 15L17-15ZM0-15V15" stroke-opacity=".65"/>
<g fill="currentColor"><circle cx="-17" cy="-15" r="3"/><circle cy="-15" r="3"/><circle cx="17" cy="-15" r="3"/></g>
<circle cy="13" r="9" fill="#121d35"/><path d="M-4 13L-1 16L5 10"/>""",
    ),
}


def strip_svg(key, name, purpose):
    accent, symbol = SYMBOLS[key]
    art = f"""<ellipse cx="46" cy="42" rx="86" ry="80" fill="url(#glow)" opacity=".32"/>
<g transform="translate(46 42)" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none">{symbol}</g>
<text x="89" y="37" fill="#f3f6ff" font-weight="600" font-size="20">{escape(name)}</text>
<text x="89" y="60" fill="#c6d1e5" font-size="16">{escape(purpose)}</text>
<path d="M354 48L366 36M354 36H366V48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>"""
    return scene(STRIP, name, purpose, art, accent, '#151e30')
