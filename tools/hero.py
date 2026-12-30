"""Draw the opening scene: two market stalls at dusk and a curtain that hides the scales.

What it does: writes the shapes of the scene; the coins move, the lamps breathe, the curtain sways.
Who calls it: tools/build_docs.py, for docs/img/hero.svg.
What it returns: SVG shapes for a canvas of 760 by 430, without the <svg> tag.

    left stall (full price)  -> coins ->  [curtain, scales behind it]  <- coins <- right stall (discount)
                                                                            |
                                                  the busy stall loses coins through a hole in the counter
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Fixed chance puts the stars in the same place in every build.
import random

# Colours of light, sky, ground and soft gold are shared by all parts.
DEFS = """<defs>
<linearGradient id="h-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1030"/>
<stop offset=".45" stop-color="#3b1d5e"/><stop offset=".72" stop-color="#b0406b"/><stop offset="1" stop-color="#f59e5b"/></linearGradient>
<linearGradient id="h-ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1633"/><stop offset="1" stop-color="#0b0a09"/></linearGradient>
<linearGradient id="h-cloth" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5b0f2c"/><stop offset=".12" stop-color="#b3264f"/>
<stop offset=".25" stop-color="#6d1235"/><stop offset=".4" stop-color="#c92f5b"/><stop offset=".5" stop-color="#6d1235"/>
<stop offset=".62" stop-color="#c92f5b"/><stop offset=".76" stop-color="#6d1235"/><stop offset=".9" stop-color="#b3264f"/><stop offset="1" stop-color="#5b0f2c"/></linearGradient>
<linearGradient id="h-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff3b0"/><stop offset=".5" stop-color="#facc15"/><stop offset="1" stop-color="#a16207"/></linearGradient>
<radialGradient id="h-lamp"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".95"/><stop offset=".25" stop-color="#ffc45e" stop-opacity=".45"/><stop offset="1" stop-color="#ffc45e" stop-opacity="0"/></radialGradient>
<radialGradient id="h-sun"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".9"/><stop offset="1" stop-color="#ff9e5b" stop-opacity="0"/></radialGradient>
<clipPath id="h-frame"><rect width="760" height="430" rx="14"/></clipPath></defs>"""

# Hills, roofs and lit windows give the market a town to stand in.
TOWN = """<rect width="760" height="430" fill="url(#h-sky)"/><ellipse cx="380" cy="300" rx="330" ry="120" fill="url(#h-sun)"/>
<path d="M0 262C90 214 160 246 240 226S400 246 500 216S680 240 760 208V320H0Z" fill="#4a1f55" opacity=".75"/>
<path d="M0 300V262h34v-22l22-16 22 16v30h40v-44h40v44h26v-26l26-18 26 18v34h330v-40l24-18 24 18v18h34v-36h44v36h22v-20l24-16 22 14V300Z" fill="#24112f"/>
<g fill="#ffcf70"><rect class="twinkle" x="50" y="248" width="7" height="9"/><rect x="126" y="236" width="7" height="9"/><rect class="twinkle" x="142" y="252" width="7" height="9"/>
<rect x="206" y="252" width="7" height="9"/><rect x="590" y="248" width="7" height="9"/><rect class="twinkle" x="660" y="238" width="7" height="9"/><rect x="674" y="252" width="7" height="9"/></g>
<circle cx="118" cy="62" r="25" fill="#fff1cf"/><circle cx="129" cy="54" r="22" fill="#151339"/>
<path d="M0 318H760V430H0Z" fill="url(#h-ground)"/>
<g stroke="#6b3a63" stroke-opacity=".45" fill="none"><path d="M0 346H760M0 374H760M0 404H760M60 318L-40 430M160 318L90 430M260 318L222 430M360 318L352 430M460 318L486 430M560 318L618 430M660 318L752 430"/></g>"""

# The balance stands behind the curtain: its shadow is visible, its answer is not.
SCALES = """<g><rect x="286" y="122" width="188" height="206" fill="#1b0d22"/><ellipse cx="380" cy="230" rx="110" ry="96" fill="url(#h-lamp)" opacity=".55"/>
<g fill="none" stroke="url(#h-gold)" stroke-width="5" stroke-linecap="round"><path d="M380 168V312M350 316H410"/><path d="M322 196L438 184"/></g>
<g fill="none" stroke="#e8c35a" stroke-width="1.6"><path d="M322 196L304 250M322 196L340 250M438 184L420 238M438 184L456 238"/></g>
<path d="M300 250H344C340 268 304 268 300 250ZM416 238H460C456 256 420 256 416 238Z" fill="url(#h-gold)"/><circle cx="380" cy="166" r="8" fill="url(#h-gold)"/>
<path class="float" style="animation-duration:9s" d="M284 118H476V300C460 316 448 300 432 314S404 302 388 316S356 302 340 315S304 302 284 314Z" fill="url(#h-cloth)" opacity=".86"/>
<path d="M276 104H484V126C470 142 457 142 443 126C430 142 416 142 402 126C388 142 372 142 358 126C344 142 330 142 317 126C303 142 290 142 276 126Z" fill="#8c1b40" stroke="#f4c95d" stroke-width="2"/>
<rect x="270" y="98" width="10" height="230" rx="4" fill="#5a2f1f"/><rect x="480" y="98" width="10" height="230" rx="4" fill="#5a2f1f"/><rect x="262" y="92" width="236" height="12" rx="6" fill="#7a4327"/>
<circle cx="380" cy="66" r="30" fill="#1b0d22" stroke="url(#h-gold)" stroke-width="5"/><circle class="twinkle" cx="380" cy="66" r="24" fill="#ffe9a8" opacity=".16"/>
<path d="M380 66V47M380 66L369 54" stroke="#ffe9a8" stroke-width="3.4" stroke-linecap="round"/>
<g fill="#facc15"><circle cx="380" cy="43" r="2"/><circle cx="403" cy="66" r="2"/><circle cx="380" cy="89" r="2"/><circle cx="357" cy="66" r="2"/></g></g>"""


# Place across, place down and colour of each lamp; the right rope mirrors the left one.
LAMPS = """
170 112 #ff9e5b
210 119 #ffd166
250 112 #f472b6
512 112 #f472b6
552 119 #ffd166
592 112 #ff9e5b
"""


# Both stalls share one shape, so only colour and crowd differ: that is what an experiment is.
def _stall(x: float, stripes: tuple[str, str], goods: str) -> str:
    """Return one stall with a striped roof, a counter and its goods."""
    # Eight stripes make the roof; the scalloped edge comes from the arcs.
    roof = "".join(
        # Each stripe is a slanted piece with a round end.
        f'<path d="M{22 + i * 17:g} 148L{10 + i * 20:g} 190a10 10 0 0 0 20 0L{39 + i * 17:g} 148Z" fill="{stripes[i % 2]}"/>'
        # From left to right.
        for i in range(8)
    )
    # Three rows of fruit fill the counter.
    fruit = "".join(
        # Small circles read as fruit from any distance.
        f'<circle cx="{30 + i * 12:g}" cy="{250 - (i % 3) * 7:g}" r="7.5" fill="{goods}" stroke="#1b0d22" stroke-width="1"/>'
        # Eleven pieces cover the width.
        for i in range(11)
    )
    # The group is moved as a whole.
    return (
        # Everything below is relative to the left edge of the stall.
        f'<g transform="translate({x:g} 0)">'
        # Lamp light falls on the counter.
        '<ellipse cx="90" cy="226" rx="100" ry="76" fill="url(#h-lamp)" opacity=".6"/>'
        # Posts and the dark inside.
        '<path d="M20 190V322M160 190V322" stroke="#5a2f1f" stroke-width="7"/>'
        # The counter in front.
        '<rect x="8" y="254" width="164" height="66" rx="5" fill="#7a4327"/><path d="M8 272H172M50 254V320M92 254V320M134 254V320" stroke="#4d2817" stroke-width="2"/>'
        # Goods, roof and lamp.
        f'{fruit}{roof}<rect x="18" y="142" width="144" height="8" rx="4" fill="#f7e3c0"/>'
        # The lamp breathes slowly.
        '<circle class="twinkle" cx="90" cy="212" r="26" fill="url(#h-lamp)"/><circle cx="90" cy="212" r="5" fill="#fff3c4"/></g>'
    )


# People are simple shapes in the dark, so nobody is pictured.
def _person(x: float, y: float, size: float, colour: str) -> str:
    """Return a visitor seen from behind."""
    # Head, coat and basket.
    return (
        # Scale gives depth.
        f'<g transform="translate({x:g} {y:g}) scale({size:g})"><circle cx="0" cy="-44" r="9" fill="{colour}"/>'
        # A coat that widens towards the ground.
        f'<path d="M-13 0C-15 -22 -10 -34 0 -34S15 -22 13 0Z" fill="{colour}"/></g>'
    )


# A coin that travels, plus one that rests on the path when motion is off.
def _coins(path: str, count: int, seconds: float) -> str:
    """Return coins that follow a path for ever."""
    # Negative starts spread the coins over the path from the first moment.
    return "".join(
        # The class dot is hidden by the motion switch of the page.
        f'<g class="dot"><circle r="6.5" fill="url(#h-gold)" stroke="#8a5a00"/><path d="M-2.5 -3v6M2 -3v6" stroke="#8a5a00" stroke-width="1.2"/>'
        # Equal distances between the coins.
        f'<animateMotion dur="{seconds:g}s" begin="-{seconds * i / count:.2f}s" repeatCount="indefinite" path="{path}"/></g>'
        # One turn per coin.
        for i in range(count)
    )


# The scene in the order of depth: sky first, coins last.
def scene() -> str:
    """Return the whole scene."""
    # The seed fixes the sky.
    chance = random.Random(4)
    # Stars live in the upper half only.
    stars = "".join(
        # Every second star twinkles.
        f'<circle class="{"twinkle" if i % 2 else ""}" style="animation-delay:-{i % 7}s" cx="{chance.uniform(8, 752):.0f}" '
        # Small and of different size.
        f'cy="{chance.uniform(8, 170):.0f}" r="{chance.uniform(0.6, 1.8):.1f}" fill="#fff"/>'
        # Enough stars for a clear evening.
        for i in range(70)
    )
    # Lamps hang on a rope between the stalls and the curtain.
    lamps = "".join(
        # The rope hangs lower in the middle of each half.
        f'<g class="float" style="animation-delay:-{i * 0.7:.1f}s"><circle cx="{x}" cy="{y}" r="17" fill="url(#h-lamp)"/>'
        # A paper lamp with a warm colour.
        f'<ellipse cx="{x}" cy="{y}" rx="7" ry="8.500" fill="{colour}"/></g>'
        # Position and colour of each lamp.
        for i, (x, y, colour) in enumerate(line.split() for line in LAMPS.strip().splitlines())
    )
    # The rope itself.
    rope = '<path d="M130 92C170 118 230 124 268 98M494 98C532 124 592 118 632 92" fill="none" stroke="#1b0d22" stroke-width="2"/>'
    # Few visitors on the left, a crowd on the right: the discount sells more.
    crowd = _person(118, 352, 1.05, "#1a0f2b") + "".join(
        # Two rows of people in front of the discount stall.
        _person(560 + i * 27, 350 + (i % 2) * 12, 1.05 + (i % 2) * 0.15, "#1a0f2b" if i % 2 else "#2b1640")
        # Six people make a queue.
        for i in range(6)
    )
    # Lost coins lie in the dark under the busy stall.
    lost = "".join(
        # Flat ellipses look like coins on the ground.
        f'<ellipse cx="{x}" cy="{y}" rx="8" ry="3.2" fill="url(#h-gold)" opacity=".85"/>'
        # A loose heap below the hole.
        for x, y in ((520, 392), (536, 399), (506, 401), (524, 407), (545, 390), (494, 393), (538, 410))
    )
    # Coins from both stalls to the curtain.
    streams = _coins("M176 236C216 176 262 168 314 176", 5, 6.0) + _coins("M586 236C546 172 500 160 446 168", 9, 6.0)
    # Coins that fall through the hole: the discount given to everybody.
    streams += _coins("M588 286C560 306 534 340 522 392", 5, 3.6)
    # The hole in the counter, with a warm edge.
    hole = '<ellipse cx="588" cy="288" rx="12" ry="6.5" fill="#0b0a09" stroke="#f87171" stroke-width="2"/>'
    # Left stall in mint, right stall in pink, as in the other figures.
    stalls = _stall(12, ("#6ee7b7", "#f7f3e8"), "#fb923c") + _stall(552, ("#f472b6", "#fff1cf"), "#bef264")
    # The things behind the people, from back to front.
    behind = f"{TOWN}{stars}{rope}{lamps}{SCALES}{stalls}{hole}{lost}"
    # The clip keeps the round corners; coins fly in front of everything.
    return f'{DEFS}<g clip-path="url(#h-frame)">{behind}{crowd}{streams}</g>'
