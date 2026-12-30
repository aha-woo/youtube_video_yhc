from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHAR_DIR = ROOT / "assets" / "svg" / "characters"
PROP_DIR = ROOT / "assets" / "svg" / "props"
ACC_DIR = ROOT / "assets" / "svg" / "accessories"
CATALOG_PATH = ROOT / "assets" / "catalog" / "assets_catalog.json"

INK = "#1C1C1E"
RED = "#D94E3B"
YELLOW = "#F2C94C"
BLUE = "#2B5B84"
PAPER_WHITE = "#FFFDF8"


def _svg(content: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" '
        'width="512" height="512" fill="none" '
        f'stroke="{INK}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">\n'
        f"{content}\n"
        "</svg>\n"
    )


def _shadow(cx: int = 256, rx: int = 78) -> str:
    return (
        f'  <ellipse cx="{cx}" cy="462" rx="{rx}" ry="11" '
        f'fill="{INK}" fill-opacity="0.11" stroke="none" />'
    )


def _head(cx: int, cy: int, r: int = 58, fill: str = PAPER_WHITE) -> str:
    return f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="11" />'


# ---------------------------------------------------------------------------
# Characters (unified viewBox 0 0 512 512, grounded baseline y=455)
# ---------------------------------------------------------------------------

CHARACTER_SVGS: list[tuple[str, str, list[str], str]] = [
    (
        "stick_stand",
        "Relaxed friendly stick figure standing upright with subtle wave.",
        ["character", "stand", "neutral", "narrator"],
        _svg(
            "\n".join([
                _shadow(256, 72),
                # legs
                '  <path d="M242 332 C236 375 224 415 218 453" />',
                '  <path d="M270 332 C276 375 288 415 294 453" />',
                '  <path d="M204 453 L228 453" />',
                '  <path d="M284 453 L308 453" />',
                # torso + subtle neckerchief accent
                '  <path d="M256 196 C252 242 254 288 256 334" />',
                f'  <path d="M242 206 Q256 226 270 206" stroke="{BLUE}" stroke-width="10" />',
                # arms
                '  <path d="M254 226 C222 246 202 276 198 310" />',
                '  <path d="M258 226 C298 214 334 196 352 162" />',
                '  <path d="M342 152 Q358 148 364 164" />',
                _head(256, 132),
                # face
                f'  <circle cx="238" cy="126" r="5.5" fill="{INK}" stroke="none" />',
                f'  <circle cx="274" cy="126" r="5.5" fill="{INK}" stroke="none" />',
                '  <path d="M226 108 Q238 100 248 106" stroke-width="7" />',
                '  <path d="M264 106 Q274 100 286 108" stroke-width="7" />',
                '  <path d="M236 149 Q256 168 278 148" stroke-width="8" />',
            ])
        ),
    ),
    (
        "stick_think",
        "Thoughtful stick figure rubbing chin with floating mini thought bubbles.",
        ["character", "think", "curious", "idea"],
        _svg(
            "\n".join([
                _shadow(248, 70),
                # thought dots
                f'  <circle cx="348" cy="96" r="10" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <circle cx="378" cy="70" r="15" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                # legs
                '  <path d="M238 332 C232 378 222 418 216 453" />',
                '  <path d="M264 332 C278 378 286 416 290 453" />',
                '  <path d="M202 453 L226 453" />',
                '  <path d="M280 453 L306 453" />',
                # torso
                '  <path d="M250 198 C246 244 248 290 250 334" />',
                # arm folded across waist
                '  <path d="M248 232 C214 252 212 286 248 288 L286 280" />',
                # arm to chin
                '  <path d="M252 232 C292 246 312 224 278 182" />',
                _head(246, 134),
                # thoughtful face looking up-right
                f'  <circle cx="234" cy="126" r="5.5" fill="{INK}" stroke="none" />',
                f'  <circle cx="270" cy="123" r="5.5" fill="{INK}" stroke="none" />',
                '  <path d="M220 111 L244 109" stroke-width="7" />',
                '  <path d="M258 102 Q272 92 286 104" stroke-width="7" />',
                '  <path d="M238 156 Q256 152 268 159" stroke-width="8" />',
            ])
        ),
    ),
    (
        "stick_confused",
        "Confused stick figure scratching head with red question marks.",
        ["character", "confused", "curious", "question", "army"],
        _svg(
            "\n".join([
                _shadow(256, 74),
                # big floating question marks
                f'  <path d="M358 106 C358 84 396 84 394 108 C392 124 374 126 374 140" stroke="{RED}" stroke-width="11" />',
                f'  <circle cx="374" cy="158" r="6" fill="{RED}" stroke="none" />',
                f'  <path d="M126 122 C126 106 152 106 150 124 C148 136 138 138 138 148" stroke="{BLUE}" stroke-width="8" />',
                f'  <circle cx="138" cy="162" r="4.5" fill="{BLUE}" stroke="none" />',
                # legs slightly tilted
                '  <path d="M244 334 C230 378 216 418 210 453" />',
                '  <path d="M268 334 C282 378 294 418 302 453" />',
                '  <path d="M196 453 L222 453" />',
                '  <path d="M292 453 L316 453" />',
                # torso leaning slightly
                '  <path d="M252 198 C246 244 250 288 256 334" />',
                # left arm out palm up
                '  <path d="M248 228 C210 242 182 264 156 248" />',
                # right arm scratching head
                '  <path d="M256 226 C318 222 332 162 292 114" />',
                _head(248, 134),
                # funny pith-style helmet band accent hint? Keep clean versatile character!
                # quizzical face
                f'  <circle cx="228" cy="128" r="6" fill="{INK}" stroke="none" />',
                f'  <circle cx="268" cy="128" r="6" fill="{INK}" stroke="none" />',
                '  <path d="M214 104 Q228 92 242 104" stroke-width="7" />',
                '  <path d="M254 112 Q268 118 282 106" stroke-width="7" />',
                '  <path d="M226 156 C238 148 250 166 266 150" stroke-width="8" />',
            ])
        ),
    ),
    (
        "stick_shrug",
        "Sarcastic stick figure shrugging both palms up with raised eyebrow.",
        ["character", "shrug", "sarcastic", "idk", "easy"],
        _svg(
            "\n".join([
                _shadow(256, 82),
                # legs wide stance
                '  <path d="M242 332 C226 376 212 418 206 453" />',
                '  <path d="M270 332 C286 376 300 418 308 453" />',
                '  <path d="M192 453 L218 453" />',
                '  <path d="M298 453 L324 453" />',
                # torso
                '  <path d="M256 196 C256 244 256 288 256 334" />',
                # shrugged shoulders arms
                '  <path d="M254 224 C216 208 176 258 134 228" />',
                '  <path d="M122 222 L144 218" stroke-width="9" />',
                '  <path d="M258 224 C296 208 336 258 378 228" />',
                '  <path d="M368 218 L390 222" stroke-width="9" />',
                # shoulder shrug lines
                f'  <path d="M194 186 L180 168" stroke="{YELLOW}" stroke-width="8" />',
                f'  <path d="M318 186 L332 168" stroke="{YELLOW}" stroke-width="8" />',
                _head(256, 134),
                # sarcastic smirk + eyes
                f'  <circle cx="236" cy="128" r="5.5" fill="{INK}" stroke="none" />',
                f'  <circle cx="276" cy="128" r="5.5" fill="{INK}" stroke="none" />',
                '  <path d="M222 108 L246 112" stroke-width="7" />',
                '  <path d="M262 104 Q276 92 292 106" stroke-width="7" />',
                '  <path d="M232 154 Q256 164 282 146" stroke-width="8" />',
            ])
        ),
    ),
    (
        "stick_point",
        "Confident stick figure pointing right toward a whiteboard or chart.",
        ["character", "point", "explain", "present"],
        _svg(
            "\n".join([
                _shadow(234, 76),
                # legs
                '  <path d="M222 332 C206 376 194 416 188 453" />',
                '  <path d="M248 332 C264 376 280 416 290 453" />',
                '  <path d="M174 453 L200 453" />',
                '  <path d="M280 453 L306 453" />',
                # torso leaning forward slightly
                '  <path d="M246 196 C236 244 234 290 236 334" />',
                # hand on hip
                '  <path d="M240 228 C194 240 184 274 226 290" />',
                # pointing arm with red baton/pointer tip
                '  <path d="M246 226 C292 218 336 206 392 190" />',
                f'  <path d="M388 190 L446 174" stroke="{RED}" stroke-width="9" />',
                f'  <circle cx="448" cy="173" r="8" fill="{RED}" stroke="none" />',
                _head(248, 130),
                # eager confident face
                f'  <circle cx="236" cy="124" r="5.5" fill="{INK}" stroke="none" />',
                f'  <circle cx="272" cy="124" r="5.5" fill="{INK}" stroke="none" />',
                '  <path d="M222 106 Q236 98 248 106" stroke-width="7" />',
                '  <path d="M260 104 Q274 96 286 104" stroke-width="7" />',
                '  <path d="M234 148 Q256 164 278 146" stroke-width="8" />',
            ])
        ),
    ),
    (
        "stick_shocked",
        "Shocked stick figure leaping back with wide eyes and exclamation sparks.",
        ["character", "shocked", "surprise", "disbelief"],
        _svg(
            "\n".join([
                _shadow(256, 86),
                # red shock rays around head
                f'  <path d="M168 92 L134 72" stroke="{RED}" stroke-width="9" />',
                f'  <path d="M158 134 L118 134" stroke="{RED}" stroke-width="9" />',
                f'  <path d="M344 92 L378 72" stroke="{RED}" stroke-width="9" />',
                f'  <path d="M354 134 L394 134" stroke="{RED}" stroke-width="9" />',
                f'  <path d="M256 54 L256 26" stroke="{YELLOW}" stroke-width="10" />',
                # legs bent in shock
                '  <path d="M242 328 C210 370 198 410 192 453" />',
                '  <path d="M270 328 C302 370 314 410 322 453" />',
                '  <path d="M178 453 L206 453" />',
                '  <path d="M312 453 L340 453" />',
                # torso arched slightly
                '  <path d="M256 196 C248 242 252 288 256 330" />',
                # arms flung outward
                '  <path d="M252 228 C206 208 164 218 144 176" />',
                '  <path d="M260 228 C306 208 348 218 368 176" />',
                _head(256, 134),
                # huge wide eyes + O mouth
                f'  <circle cx="234" cy="124" r="11" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="6" />',
                f'  <circle cx="234" cy="124" r="4" fill="{INK}" stroke="none" />',
                f'  <circle cx="278" cy="124" r="11" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="6" />',
                f'  <circle cx="278" cy="124" r="4" fill="{INK}" stroke="none" />',
                f'  <ellipse cx="256" cy="158" rx="13" ry="17" fill="{RED}" stroke="{INK}" stroke-width="7" />',
            ])
        ),
    ),
    (
        "stick_panic",
        "Panicking stick figure holding head with sweat drops and shake lines.",
        ["character", "panic", "farmer", "stress", "desperate"],
        _svg(
            "\n".join([
                _shadow(256, 80),
                # sweat drops
                f'  <path d="M172 118 C164 134 176 144 182 132 Z" fill="{BLUE}" stroke="{BLUE}" stroke-width="4" />',
                f'  <path d="M342 108 C334 124 346 134 352 122 Z" fill="{BLUE}" stroke="{BLUE}" stroke-width="4" />',
                # panic zigzag lines
                f'  <path d="M148 168 L130 156 L142 146 L124 136" stroke="{RED}" stroke-width="7" />',
                f'  <path d="M364 168 L382 156 L370 146 L388 136" stroke="{RED}" stroke-width="7" />',
                # legs trembling
                '  <path d="M244 334 C224 374 232 414 216 453" />',
                '  <path d="M268 334 C288 374 280 414 296 453" />',
                '  <path d="M202 453 L228 453" />',
                '  <path d="M286 453 L312 453" />',
                # torso hunched
                '  <path d="M256 200 C244 246 250 292 256 334" />',
                # hands grabbing sides of head
                '  <path d="M252 232 C188 228 168 176 196 122" />',
                '  <path d="M260 232 C324 228 344 176 316 122" />',
                _head(256, 138),
                # frantic face
                f'  <circle cx="234" cy="130" r="8" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="5" />',
                f'  <circle cx="234" cy="130" r="3" fill="{INK}" stroke="none" />',
                f'  <circle cx="278" cy="130" r="8" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="5" />',
                f'  <circle cx="278" cy="130" r="3" fill="{INK}" stroke="none" />',
                '  <path d="M218 108 L244 118" stroke-width="7" />',
                '  <path d="M294 108 L268 118" stroke-width="7" />',
                '  <path d="M228 168 Q242 150 256 168 Q270 150 284 168" stroke-width="8" />',
            ])
        ),
    ),
    (
        "stick_smug",
        "Smug victorious stick figure with arms crossed and cool grin.",
        ["character", "smug", "cool", "win", "relief"],
        _svg(
            "\n".join([
                _shadow(256, 76),
                # little gold sparkles
                f'  <path d="M352 94 L352 122 M338 108 L366 108" stroke="{YELLOW}" stroke-width="8" />',
                f'  <path d="M158 112 L158 134 M147 123 L169 123" stroke="{YELLOW}" stroke-width="7" />',
                # legs relaxed confident stance
                '  <path d="M242 332 C230 376 218 418 212 453" />',
                '  <path d="M270 332 C282 376 294 418 302 453" />',
                '  <path d="M198 453 L226 453" />',
                '  <path d="M290 453 L318 453" />',
                # torso leaning back slightly
                '  <path d="M258 196 C250 244 252 290 256 334" />',
                # arms crossed
                '  <path d="M254 226 C214 238 202 272 222 278 L296 270" />',
                '  <path d="M258 226 C298 238 310 264 294 282 L218 266" />',
                _head(260, 130),
                # shades accent
                f'  <rect x="220" y="114" width="34" height="22" rx="6" fill="{INK}" stroke="{INK}" stroke-width="6" />',
                f'  <rect x="266" y="114" width="34" height="22" rx="6" fill="{INK}" stroke="{INK}" stroke-width="6" />',
                '  <path d="M254 122 L266 122" stroke-width="6" />',
                f'  <path d="M228 122 L238 118" stroke="{PAPER_WHITE}" stroke-width="3.5" />',
                f'  <path d="M274 122 L284 118" stroke="{PAPER_WHITE}" stroke-width="3.5" />',
                '  <path d="M238 158 Q266 168 288 148" stroke-width="8" />',
            ])
        ),
    ),
]

# ---------------------------------------------------------------------------
# Props & Symbols (unified viewBox 0 0 512 512)
# ---------------------------------------------------------------------------

PROP_SVGS: list[tuple[str, str, str, list[str], str]] = [
    (
        "symbol_arrow",
        "symbol",
        "Hand-drawn bold red curved arrow pointing right.",
        ["arrow", "direction", "pointer"],
        _svg(
            "\n".join([
                f'  <path d="M68 296 C158 192 312 184 422 246" stroke="{RED}" stroke-width="18" />',
                f'  <path d="M358 184 L434 252 L344 298" stroke="{RED}" stroke-width="18" />',
                f'  <path d="M98 318 C178 242 290 232 374 268" stroke="{INK}" stroke-width="6" opacity="0.22" />',
            ])
        ),
    ),
    (
        "symbol_question",
        "symbol",
        "Large hand-drawn question mark with yellow highlight halo.",
        ["question", "mystery", "unknown"],
        _svg(
            "\n".join([
                f'  <circle cx="256" cy="256" r="176" fill="{YELLOW}" fill-opacity="0.32" stroke="none" />',
                f'  <path d="M174 176 C174 96 338 96 334 182 C330 246 254 250 256 322" stroke="{INK}" stroke-width="26" />',
                f'  <circle cx="256" cy="396" r="22" fill="{RED}" stroke="{INK}" stroke-width="10" />',
            ])
        ),
    ),
    (
        "symbol_cross",
        "symbol",
        "Bold red marker X cross indicating wrong or failed.",
        ["cross", "wrong", "no", "fail"],
        _svg(
            "\n".join([
                f'  <circle cx="256" cy="256" r="186" fill="{RED}" fill-opacity="0.14" stroke="{RED}" stroke-width="12" stroke-dasharray="28 18" />',
                f'  <path d="M150 150 L362 362" stroke="{RED}" stroke-width="28" />',
                f'  <path d="M362 150 L150 362" stroke="{RED}" stroke-width="28" />',
            ])
        ),
    ),
    (
        "symbol_check",
        "symbol",
        "Hand-drawn bold checkmark inside soft yellow circle.",
        ["check", "yes", "correct", "done"],
        _svg(
            "\n".join([
                f'  <circle cx="256" cy="256" r="176" fill="{YELLOW}" fill-opacity="0.28" stroke="{INK}" stroke-width="10" />',
                f'  <path d="M148 264 L224 342 L374 166" stroke="{BLUE}" stroke-width="28" />',
            ])
        ),
    ),
    (
        "symbol_trophy",
        "symbol",
        "Hand-drawn golden victory trophy with sparkle lines.",
        ["trophy", "win", "champion", "undefeated"],
        _svg(
            "\n".join([
                f'  <path d="M164 114 L348 114 C346 218 310 278 256 278 C202 278 166 218 164 114 Z" fill="{YELLOW}" stroke="{INK}" stroke-width="12" />',
                '  <path d="M166 146 C104 146 104 226 176 226" stroke-width="12" />',
                '  <path d="M346 146 C408 146 408 226 336 226" stroke-width="12" />',
                '  <path d="M256 278 L256 364" stroke-width="14" />',
                f'  <rect x="182" y="364" width="148" height="36" rx="10" fill="{YELLOW}" stroke="{INK}" stroke-width="12" />',
                '  <rect x="150" y="400" width="212" height="36" rx="10" fill="#1C1C1E" stroke="none" />',
                f'  <path d="M256 154 L268 184 L300 186 L276 206 L284 236 L256 220 L228 236 L236 206 L212 186 L244 184 Z" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="7" />',
                f'  <path d="M98 74 L120 96 M414 74 L392 96 M256 42 L256 76" stroke="{RED}" stroke-width="10" />',
            ])
        ),
    ),
    (
        "prop_emu",
        "prop",
        "Humorous hand-drawn giant emu bird sprinting with wild eyes and fluffy feathers.",
        ["emu", "bird", "australia", "fast", "animal"],
        _svg(
            "\n".join([
                _shadow(250, 96),
                # speedy dust clouds & motion lines
                f'  <path d="M68 250 L124 250" stroke="{BLUE}" stroke-width="9" />',
                f'  <path d="M52 292 L116 292" stroke="{BLUE}" stroke-width="9" />',
                f'  <path d="M78 334 L128 334" stroke="{BLUE}" stroke-width="9" />',
                # long running legs
                '  <path d="M226 322 C202 368 164 402 146 444" stroke-width="12" />',
                '  <path d="M134 446 L168 446 M146 444 L172 456" stroke-width="9" />',
                '  <path d="M268 322 C296 364 316 404 334 448" stroke-width="12" />',
                '  <path d="M318 450 L356 450 M332 448 L358 438" stroke-width="9" />',
                # shaggy big oval body
                f'  <path d="M150 264 C138 198 202 162 280 184 C346 202 368 264 338 312 C304 362 182 356 150 264 Z" fill="#C9A87C" stroke="{INK}" stroke-width="12" />',
                # shaggy feather strokes (asymmetric ticks, no face-like symmetry)
                '  <path d="M174 226 L196 238 M178 248 L194 256" stroke-width="6.5" opacity="0.65" />',
                '  <path d="M226 210 L248 220 M242 252 L262 264" stroke-width="6.5" opacity="0.6" />',
                '  <path d="M292 232 L310 244 M206 296 L228 304 M276 296 L296 306" stroke-width="6.5" opacity="0.65" />',
                '  <path d="M158 292 C140 296 132 284 126 276" stroke-width="9" />',
                # long s-curved emu neck
                f'  <path d="M314 226 C356 184 344 128 364 84" stroke="{INK}" stroke-width="26" />',
                '  <path d="M314 226 C356 184 344 128 364 84" stroke="#C9A87C" stroke-width="10" />',
                # head + cheeky hair tuft
                f'  <circle cx="378" cy="78" r="32" fill="#C9A87C" stroke="{INK}" stroke-width="11" />',
                '  <path d="M362 46 L350 28 M374 44 L374 22 M386 48 L398 30" stroke-width="7" />',
                # beak
                f'  <path d="M406 72 L456 88 L404 98 Z" fill="{YELLOW}" stroke="{INK}" stroke-width="9" />',
                # goofy determined eye
                f'  <circle cx="386" cy="72" r="10" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="5" />',
                f'  <circle cx="389" cy="72" r="4.5" fill="{INK}" stroke="none" />',
                '  <path d="M372 56 L402 62" stroke-width="6" />',
            ])
        ),
    ),
    (
        "prop_wheat",
        "prop",
        "Hand-drawn bundle of golden Australian wheat stalks.",
        ["wheat", "farm", "crop", "field"],
        _svg(
            "\n".join([
                _shadow(256, 86),
                # stems
                '  <path d="M236 446 C220 344 184 242 152 132" stroke-width="10" />',
                '  <path d="M256 446 C256 328 256 214 256 88" stroke-width="11" />',
                '  <path d="M276 446 C294 344 328 244 360 138" stroke-width="10" />',
                # center wheat grains
                f'  <ellipse cx="236" cy="112" rx="18" ry="10" transform="rotate(-40 236 112)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="276" cy="112" rx="18" ry="10" transform="rotate(40 276 112)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="234" cy="156" rx="20" ry="11" transform="rotate(-40 234 156)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="278" cy="156" rx="20" ry="11" transform="rotate(40 278 156)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="234" cy="202" rx="20" ry="11" transform="rotate(-40 234 202)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="278" cy="202" rx="20" ry="11" transform="rotate(40 278 202)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                # left wheat grains
                f'  <ellipse cx="140" cy="154" rx="17" ry="9" transform="rotate(-55 140 154)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="182" cy="144" rx="17" ry="9" transform="rotate(20 182 144)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="154" cy="196" rx="18" ry="9" transform="rotate(-55 154 196)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="196" cy="186" rx="18" ry="9" transform="rotate(20 196 186)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                # right wheat grains
                f'  <ellipse cx="372" cy="160" rx="17" ry="9" transform="rotate(55 372 160)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="330" cy="150" rx="17" ry="9" transform="rotate(-20 330 150)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="358" cy="202" rx="18" ry="9" transform="rotate(55 358 202)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <ellipse cx="316" cy="192" rx="18" ry="9" transform="rotate(-20 316 192)" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                # red ribbon tie
                f'  <rect x="208" y="344" width="96" height="28" rx="12" fill="{RED}" stroke="{INK}" stroke-width="9" />',
            ])
        ),
    ),
    (
        "prop_machinegun",
        "prop",
        "Stylized cartoon 1930s Lewis-style tripod machine gun doodle with comic muzzle puffs.",
        ["machinegun", "army", "ammo", "war", "weapon"],
        _svg(
            "\n".join([
                _shadow(240, 118),
                # tripod legs
                '  <path d="M236 286 L154 446" stroke-width="14" />',
                '  <path d="M254 286 L254 442" stroke-width="12" />',
                '  <path d="M270 286 L342 446" stroke-width="14" />',
                # barrel housing (iconic wide Lewis cooling shroud)
                f'  <rect x="148" y="198" width="246" height="58" rx="18" fill="#6F7780" stroke="{INK}" stroke-width="12" />',
                # cooling lines
                '  <path d="M262 214 L372 214" stroke-width="6" />',
                '  <path d="M262 240 L372 240" stroke-width="6" />',
                # pan magazine on top
                f'  <ellipse cx="222" cy="184" rx="48" ry="18" fill="{BLUE}" stroke="{INK}" stroke-width="10" />',
                # wooden stock
                f'  <path d="M148 216 L76 232 L68 278 L148 250 Z" fill="#C49A6C" stroke="{INK}" stroke-width="11" />',
                # muzzle tip & comic puff
                f'  <rect x="394" y="216" width="32" height="22" rx="6" fill="{INK}" stroke="none" />',
                f'  <path d="M438 226 L478 202 M442 228 L488 228 M438 232 L474 256" stroke="{RED}" stroke-width="11" />',
                f'  <circle cx="446" cy="227" r="14" fill="{YELLOW}" stroke="{RED}" stroke-width="6" />',
            ])
        ),
    ),
    (
        "prop_map_au",
        "prop",
        "Hand-drawn simplified map of Australia with red target pin in Western Australia.",
        ["map", "australia", "geography", "western"],
        _svg(
            "\n".join([
                f'  <path d="M108 214 C106 168 158 144 214 134 C252 128 286 100 318 118 C346 134 366 112 396 146 C432 186 446 254 416 312 C386 368 326 376 276 350 C236 330 184 358 134 342 C96 330 82 290 104 252 C110 240 108 228 108 214 Z" fill="#F2E2BA" stroke="{INK}" stroke-width="12" />',
                # Tasmania
                f'  <path d="M350 400 C368 394 388 408 380 426 C370 440 344 434 344 414 Z" fill="#F2E2BA" stroke="{INK}" stroke-width="10" />',
                # WA dashed border
                f'  <path d="M214 134 L214 344" stroke="{BLUE}" stroke-width="7" stroke-dasharray="14 12" />',
                # target pin in Western Australia
                f'  <circle cx="158" cy="252" r="28" fill="{RED}" fill-opacity="0.22" stroke="{RED}" stroke-width="7" />',
                f'  <circle cx="158" cy="252" r="10" fill="{RED}" stroke="none" />',
                f'  <path d="M158 252 C158 206 196 196 196 170 C196 150 162 150 162 172" stroke="{RED}" stroke-width="8" />',
                f'  <circle cx="179" cy="168" r="12" fill="{RED}" stroke="{INK}" stroke-width="6" />',
                f'  <circle cx="179" cy="168" r="4" fill="{PAPER_WHITE}" stroke="none" />',
            ])
        ),
    ),
    (
        "prop_bunny",
        "prop",
        "Adorable fluffy cream bunny with huge cheeks and hilarious angry determined eyebrows.",
        ["bunny", "rabbit", "hare", "napoleon", "cute", "angry"],
        _svg(
            "\n".join([
                _shadow(256, 86),
                # floppy yet fierce tall ears
                f'  <path d="M214 198 C176 112 186 48 214 48 C238 48 248 118 240 190 Z" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="11" />',
                f'  <path d="M214 176 C198 118 204 72 216 74 C226 76 230 120 226 172 Z" fill="#F2B8B0" stroke="none" />',
                f'  <path d="M276 196 C272 114 294 46 322 54 C346 62 332 132 300 202 Z" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="11" />',
                f'  <path d="M286 176 C288 120 302 74 314 78 C326 82 316 126 296 174 Z" fill="#F2B8B0" stroke="none" />',
                # puffy tail
                f'  <circle cx="144" cy="366" r="34" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="10" />',
                # plump sitting body
                f'  <ellipse cx="252" cy="356" rx="108" ry="88" fill="#FBF5E8" stroke="{INK}" stroke-width="12" />',
                # tiny determined front paws
                f'  <ellipse cx="218" cy="436" rx="28" ry="18" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="9" />',
                f'  <ellipse cx="294" cy="436" rx="28" ry="18" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="9" />',
                # big round head
                f'  <ellipse cx="262" cy="242" rx="88" ry="74" fill="#FBF5E8" stroke="{INK}" stroke-width="12" />',
                # rosy cheeks
                '  <ellipse cx="198" cy="264" rx="16" ry="10" fill="#F2B8B0" opacity="0.7" stroke="none" />',
                '  <ellipse cx="326" cy="264" rx="16" ry="10" fill="#F2B8B0" opacity="0.7" stroke="none" />',
                # fiercely determined angled eyebrows + shiny eyes
                f'  <circle cx="230" cy="238" r="9" fill="{INK}" stroke="none" />',
                f'  <circle cx="227" cy="234" r="3" fill="{PAPER_WHITE}" stroke="none" />',
                f'  <circle cx="294" cy="238" r="9" fill="{INK}" stroke="none" />',
                f'  <circle cx="291" cy="234" r="3" fill="{PAPER_WHITE}" stroke="none" />',
                f'  <path d="M204 206 L250 226" stroke="{RED}" stroke-width="9" />',
                f'  <path d="M320 206 L274 226" stroke="{RED}" stroke-width="9" />',
                # cute pink nose & angry grimace w mouth
                f'  <path d="M250 256 L274 256 L262 268 Z" fill="{RED}" stroke="{INK}" stroke-width="4" />',
                '  <path d="M242 282 Q262 268 282 282" stroke-width="7" />',
                # whiskers
                '  <path d="M180 254 L148 248 M182 268 L146 274" stroke-width="5.5" />',
                '  <path d="M342 254 L374 248 M340 268 L376 274" stroke-width="5.5" />',
            ])
        ),
    ),
    (
        "prop_cage",
        "prop",
        "Hand-drawn slatted wooden rabbit crate with an open hinged door and straw tufts.",
        ["cage", "crate", "wood", "rabbit", "hunt"],
        _svg(
            "\n".join([
                # crate body (no ground shadow so floating sticker outline stays crisp)
                f'  <rect x="92" y="168" width="276" height="260" rx="12" fill="#D5B07E" stroke="{INK}" stroke-width="12" />',
                # dark interior opening
                f'  <rect x="122" y="198" width="216" height="202" rx="6" fill="#4B3E31" stroke="{INK}" stroke-width="8" />',
                # slats inside back wall
                '  <path d="M168 198 L168 400 M216 198 L216 400 M264 198 L264 400 M312 198 L312 400" stroke="#7A654D" stroke-width="7" />',
                # straw tufts poking out
                f'  <path d="M148 398 L128 368 M168 398 L178 364 M284 398 L302 370" stroke="{YELLOW}" stroke-width="9" />',
                # swung-open door on right side
                f'  <path d="M368 178 L452 208 L452 406 L368 422 Z" fill="#C49A6C" stroke="{INK}" stroke-width="11" />',
                '  <path d="M396 190 L396 416 M424 200 L424 410" stroke-width="7" />',
                # motion swing arc
                f'  <path d="M324 148 Q396 132 438 178" stroke="{RED}" stroke-width="8" stroke-dasharray="14 10" />',
            ])
        ),
    ),
    (
        "prop_bicorne",
        "prop",
        "Iconic black Napoleon bicorne hat with French tricolor cockade badge.",
        ["bicorne", "hat", "napoleon", "france", "empire"],
        _svg(
            "\n".join([
                # grand bicorne silhouette (no ground shadow so floating sticker outline stays crisp)
                f'  <path d="M56 322 C92 178 186 112 256 112 C326 112 420 178 456 322 C398 358 114 358 56 322 Z" fill="#2A2B30" stroke="{INK}" stroke-width="12" />',
                # subtle gold trim ridge
                f'  <path d="M84 304 C138 202 202 146 256 146 C310 146 374 202 428 304" stroke="{YELLOW}" stroke-width="9" />',
                # French tricolor cockade
                f'  <circle cx="256" cy="242" r="42" fill="{RED}" stroke="{INK}" stroke-width="8" />',
                f'  <circle cx="256" cy="242" r="27" fill="{PAPER_WHITE}" stroke="none" />',
                f'  <circle cx="256" cy="242" r="14" fill="{BLUE}" stroke="none" />',
                # gold button strap
                f'  <path d="M256 286 L256 340" stroke="{YELLOW}" stroke-width="10" />',
                f'  <circle cx="256" cy="328" r="11" fill="{YELLOW}" stroke="{INK}" stroke-width="6" />',
            ])
        ),
    ),
]


CHARACTER_SVGS.extend([
    (
        "stick_napoleon",
        "Determined stick figure dressed as Napoleon with iconic bicorne hat, blue coat lapels, red epaulettes, and hand tucked in coat.",
        ["character", "napoleon", "emperor", "france", "history"],
        _svg(
            "\n".join([
                _shadow(256, 78),
                # legs in boots
                '  <path d="M242 332 C232 376 222 418 216 453" />',
                '  <path d="M270 332 C282 376 292 418 300 453" />',
                '  <path d="M202 453 L228 453" />',
                '  <path d="M288 453 L314 453" />',
                # blue imperial coat tail torso triangle
                f'  <path d="M256 196 L216 334 L296 334 Z" fill="{BLUE}" stroke="{INK}" stroke-width="11" />',
                f'  <path d="M256 206 L256 328" stroke="{PAPER_WHITE}" stroke-width="14" />',
                # red epaulettes
                f'  <circle cx="222" cy="212" r="13" fill="{RED}" stroke="{INK}" stroke-width="7" />',
                f'  <circle cx="290" cy="212" r="13" fill="{RED}" stroke="{INK}" stroke-width="7" />',
                # left arm behind back
                '  <path d="M222 222 C192 252 198 292 226 300" />',
                # iconic right arm tucked into coat
                '  <path d="M290 222 C318 248 298 272 258 262" />',
                # head
                _head(256, 152, 54),
                # proud face
                f'  <circle cx="238" cy="148" r="5.5" fill="{INK}" stroke="none" />',
                f'  <circle cx="274" cy="148" r="5.5" fill="{INK}" stroke="none" />',
                '  <path d="M224 132 L248 136" stroke-width="7" />',
                '  <path d="M264 136 L288 132" stroke-width="7" />',
                '  <path d="M238 172 Q256 180 274 170" stroke-width="7.5" />',
                # iconic bicorne hat perched on head
                f'  <path d="M160 120 C190 58 228 42 256 42 C284 42 322 58 352 120 C316 128 196 128 160 120 Z" fill="#2A2B30" stroke="{INK}" stroke-width="10" />',
                f'  <circle cx="256" cy="92" r="16" fill="{RED}" stroke="{INK}" stroke-width="5" />',
                f'  <circle cx="256" cy="92" r="9" fill="{PAPER_WHITE}" stroke="none" />',
                f'  <circle cx="256" cy="92" r="4.5" fill="{BLUE}" stroke="none" />',
            ])
        ),
    ),
    (
        "stick_laugh",
        "Stick figure laughing heartily with closed crescent eyes and joyful tears.",
        ["character", "laugh", "funny", "sarcastic", "joy"],
        _svg(
            "\n".join([
                _shadow(256, 78),
                # legs slightly bouncing
                '  <path d="M242 330 C226 374 214 414 210 453" />',
                '  <path d="M270 330 C286 374 298 414 304 453" />',
                '  <path d="M196 453 L222 453" />',
                '  <path d="M294 453 L320 453" />',
                # torso leaning back slightly
                '  <path d="M250 198 C242 246 250 290 256 332" />',
                # arms holding belly and pointing upward
                '  <path d="M248 230 C206 248 206 286 254 292" />',
                '  <path d="M252 228 C302 218 338 194 358 158" />',
                # laugh sound ticks
                f'  <path d="M352 94 L378 82 M360 116 L388 112" stroke="{YELLOW}" stroke-width="8" />',
                _head(246, 134),
                # joyful tears
                f'  <path d="M188 128 C178 140 186 150 194 140 Z" fill="{BLUE}" stroke="{BLUE}" stroke-width="4" />',
                f'  <path d="M304 128 C314 140 306 150 298 140 Z" fill="{BLUE}" stroke="{BLUE}" stroke-width="4" />',
                # laughing squinted eyes + wide open grin
                '  <path d="M218 126 Q230 112 242 126" stroke-width="8" />',
                '  <path d="M254 126 Q266 112 278 126" stroke-width="8" />',
                f'  <path d="M220 148 Q248 184 276 148 Z" fill="{RED}" stroke="{INK}" stroke-width="7" />',
            ])
        ),
    ),
    (
        "stick_runner",
        "Energetic stick figure sprinting forward with red headband, pumping arms, and comic speed lines.",
        ["character", "runner", "marathon", "sprint", "olympics"],
        _svg(
            "\n".join([
                _shadow(256, 86),
                # comic speed lines behind runner
                f'  <path d="M74 172 L144 172 M56 226 L132 226 M86 286 L150 286" stroke="{BLUE}" stroke-width="8" />',
                # sprinting legs (front knee lifted, back leg kicking)
                '  <path d="M242 324 L190 388 L142 426" />',
                '  <path d="M262 324 L318 378 L302 453" />',
                '  <path d="M294 453 L328 453" />',
                # leaning torso + marathon bib
                '  <path d="M286 196 C272 240 258 282 250 326" />',
                f'  <rect x="242" y="232" width="54" height="44" rx="6" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="7" transform="rotate(12 269 254)" />',
                f'  <path d="M256 250 L282 256 M254 264 L276 269" stroke="{RED}" stroke-width="6" />',
                # pumping arms
                '  <path d="M278 220 L336 250 L368 214" />',
                '  <path d="M274 222 L212 248 L184 214" />',
                # head leaning forward
                _head(300, 134, 54),
                # red sweatband + fluttering tails
                f'  <path d="M248 112 Q300 100 352 114 L348 128 Q300 116 250 126 Z" fill="{RED}" stroke="{INK}" stroke-width="6" />',
                f'  <path d="M248 118 Q218 112 194 126 M248 124 Q220 132 198 144" stroke="{RED}" stroke-width="9" />',
                # determined face
                f'  <circle cx="294" cy="136" r="5.5" fill="{INK}" stroke="none" />',
                f'  <circle cx="328" cy="136" r="5.5" fill="{INK}" stroke="none" />',
                '  <path d="M282 122 L306 128 M316 128 L340 122" stroke-width="6.5" />',
                '  <path d="M294 160 Q314 166 332 156" stroke-width="7.5" />',
            ])
        ),
    ),
    (
        "stick_exhausted",
        "Overheated exhausted stick figure hunched over knees, gasping with sweat drops and wavy heat lines.",
        ["character", "exhausted", "tired", "heat", "marathon", "dehydrated"],
        _svg(
            "\n".join([
                _shadow(256, 84),
                # wavy heat lines above head
                f'  <path d="M180 68 Q190 52 180 36 M256 58 Q266 42 256 26 M332 68 Q342 52 332 36" stroke="{RED}" stroke-width="7" />',
                # trembling knees & grounded feet
                '  <path d="M226 322 Q204 384 204 453" />',
                '  <path d="M280 322 Q304 384 302 453" />',
                '  <path d="M188 453 L218 453" />',
                '  <path d="M290 453 L320 453" />',
                # slumped curved torso
                '  <path d="M254 322 C230 278 242 232 288 210" />',
                # arms propped heavily on knees
                '  <path d="M276 226 C248 266 224 316 212 368" />',
                '  <path d="M284 226 C312 268 308 316 296 368" />',
                # slumped head
                _head(308, 162, 54),
                # sweat drops
                f'  <path d="M236 146 C224 162 234 176 244 162 Z" fill="{BLUE}" stroke="{BLUE}" stroke-width="4" />',
                f'  <path d="M378 158 C368 172 378 184 386 172 Z" fill="{BLUE}" stroke="{BLUE}" stroke-width="4" />',
                # dizzy X/spiral tired eyes + panting mouth with tongue
                '  <path d="M282 150 L298 164 M298 150 L282 164" stroke-width="7" />',
                '  <path d="M320 150 L336 164 M336 150 L320 164" stroke-width="7" />',
                f'  <path d="M292 184 Q310 176 328 184 Q324 206 310 206 Q296 206 292 184 Z" fill="{RED}" stroke="{INK}" stroke-width="6.5" />',
            ])
        ),
    ),
])

PROP_SVGS.extend([
    (
        "prop_poison_bottle",
        "prop",
        "Vintage green glass apothecary bottle with skull-and-crossbones poison label and cork stopper (floating, no ground shadow).",
        ["poison", "strychnine", "bottle", "toxic", "marathon", "history"],
        _svg(
            "\n".join([
                # eerie green vapor wisps above cork
                '  <path d="M230 92 Q216 68 234 48 M282 88 Q298 64 280 42" stroke="#5B9A59" stroke-width="8" />',
                # cork stopper
                f'  <path d="M226 112 L286 112 L278 156 L234 156 Z" fill="#C99A6B" stroke="{INK}" stroke-width="10" />',
                # bottle neck + rim
                f'  <rect x="218" y="150" width="76" height="24" rx="10" fill="#4F8A5B" stroke="{INK}" stroke-width="10" />',
                f'  <rect x="228" y="174" width="56" height="36" fill="#4F8A5B" stroke="{INK}" stroke-width="10" />',
                # rounded green glass apothecary body
                f'  <path d="M168 242 C168 208 214 206 256 206 C298 206 344 208 344 242 L352 406 C352 434 330 448 256 448 C182 448 160 434 160 406 Z" fill="#4F8A5B" stroke="{INK}" stroke-width="11" />',
                # glass highlight stripe
                '  <path d="M188 258 L184 396" stroke="#A6D9A8" stroke-width="10" />',
                # parchment warning label
                f'  <rect x="188" y="256" width="136" height="136" rx="12" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="8" />',
                # skull & crossbones doodle
                f'  <circle cx="256" cy="306" r="28" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="8" />',
                f'  <circle cx="245" cy="302" r="6" fill="{INK}" stroke="none" />',
                f'  <circle cx="267" cy="302" r="6" fill="{INK}" stroke="none" />',
                '  <path d="M244 334 L268 334" stroke-width="7" />',
                f'  <path d="M214 352 L298 378 M298 352 L214 378" stroke="{RED}" stroke-width="10" />',
            ])
        ),
    ),
    (
        "prop_vintage_car",
        "prop",
        "Charming 1904 brass-era red open-top touring motorcar with spoked wheels and exhaust puffs (floating, no ground shadow).",
        ["car", "motorcar", "1904", "vintage", "cheat", "vehicle"],
        _svg(
            "\n".join([
                # comic exhaust puffs behind tailpipe
                f'  <circle cx="66" cy="350" r="18" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="7" />',
                f'  <circle cx="96" cy="364" r="12" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="6" />',
                # red touring body + hood
                f'  <path d="M124 274 L214 274 L232 232 L386 244 L416 320 L118 320 Z" fill="{RED}" stroke="{INK}" stroke-width="11" />',
                # high brass seat back + steering column
                f'  <path d="M132 274 L124 192 C124 176 146 172 162 178 L184 274 Z" fill="#8C3327" stroke="{INK}" stroke-width="10" />',
                f'  <path d="M244 274 L216 206 M200 206 L232 206" stroke="{INK}" stroke-width="9" />',
                # windshield frame
                f'  <path d="M254 242 L262 170" stroke="{BLUE}" stroke-width="10" />',
                # brass radiator grill + headlamp
                f'  <rect x="378" y="246" width="26" height="72" rx="6" fill="{YELLOW}" stroke="{INK}" stroke-width="8" />',
                f'  <circle cx="418" cy="264" r="16" fill="{YELLOW}" stroke="{INK}" stroke-width="8" />',
                # chassis rail
                f'  <path d="M112 326 L422 326" stroke="{INK}" stroke-width="12" />',
                # big vintage spoked wheels
                f'  <circle cx="170" cy="348" r="54" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="12" />',
                f'  <circle cx="170" cy="348" r="16" fill="{YELLOW}" stroke="{INK}" stroke-width="8" />',
                '  <path d="M170 296 L170 400 M118 348 L222 348 M133 311 L207 385 M207 311 L133 385" stroke-width="6" />',
                f'  <circle cx="358" cy="348" r="54" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="12" />',
                f'  <circle cx="358" cy="348" r="16" fill="{YELLOW}" stroke="{INK}" stroke-width="8" />',
                '  <path d="M358 296 L358 400 M306 348 L410 348 M321 311 L395 385 M395 311 L321 385" stroke-width="6" />',
            ])
        ),
    ),
    (
        "prop_gold_medal",
        "prop",
        "Vintage 1904 Olympic gold medal on blue-and-red striped ribbon with comic sparkles (floating, no ground shadow).",
        ["medal", "gold", "olympics", "winner", "prize", "award"],
        _svg(
            "\n".join([
                # ribbon V-straps
                f'  <path d="M164 78 L222 78 L256 206 L216 206 Z" fill="{BLUE}" stroke="{INK}" stroke-width="10" />',
                f'  <path d="M348 78 L290 78 L256 206 L296 206 Z" fill="{RED}" stroke="{INK}" stroke-width="10" />',
                # gold clasp bar
                f'  <rect x="208" y="196" width="96" height="26" rx="8" fill="{YELLOW}" stroke="{INK}" stroke-width="9" />',
                # medal medallion
                f'  <circle cx="256" cy="322" r="102" fill="{YELLOW}" stroke="{INK}" stroke-width="11" />',
                f'  <circle cx="256" cy="322" r="76" fill="#FBE18A" stroke="{INK}" stroke-width="7" />',
                # bold star emblem in center
                f'  <polygon points="256,266 271,304 312,306 280,331 291,370 256,347 221,370 232,331 200,306 241,304" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="7" />',
                # sparkle ticks
                f'  <path d="M118 278 L138 286 M112 322 L134 322 M394 278 L374 286 M400 322 L378 322 M256 442 L256 462" stroke="{YELLOW}" stroke-width="9" />',
            ])
        ),
    ),
    (
        "prop_apple",
        "prop",
        "Half-bitten green orchard apple with comic sour stink lines for the 1904 marathon snack break (floating, no ground shadow).",
        ["apple", "fruit", "orchard", "food", "snack", "marathon"],
        _svg(
            "\n".join([
                # comic sour / stink squiggle lines
                '  <path d="M174 114 Q162 90 176 68 M332 108 Q346 86 332 64" stroke="#6B9E45" stroke-width="8" />',
                # stem & leaf
                f'  <path d="M256 174 C256 138 272 118 288 106" stroke="#6B4423" stroke-width="11" />',
                f'  <path d="M266 144 C296 112 340 116 346 148 C316 164 284 162 266 144 Z" fill="#6AA84F" stroke="{INK}" stroke-width="9" />',
                # green apple body with big bite taken out of right side
                f'  <path d="M256 184 C202 152 132 192 132 284 C132 372 184 434 236 426 C248 424 256 418 256 418 C256 418 264 424 276 426 C318 434 358 394 370 338 C342 332 324 308 326 284 C328 260 344 240 368 232 C354 186 300 156 256 184 Z" fill="#93C45B" stroke="{INK}" stroke-width="11" />',
                # exposed cream bite flesh + seed
                f'  <path d="M366 234 C338 242 324 262 324 286 C324 310 340 330 368 338" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="9" />',
                # gloss highlight on left cheek
                '  <path d="M174 234 C162 262 162 294 174 320" stroke="#D9F0B8" stroke-width="10" />',
            ])
        ),
    ),
    (
        "prop_eiffel_tower",
        "prop",
        "Iconic hand-drawn Eiffel Tower with warm iron lattice and base arch (floating, no ground shadow).",
        ["eiffel", "tower", "paris", "france", "landmark", "steel"],
        _svg(
            "\n".join([
                # top antenna & observation spire
                f'  <path d="M256 44 L256 96" stroke="{INK}" stroke-width="10" />',
                f'  <rect x="234" y="96" width="44" height="18" rx="4" fill="{YELLOW}" stroke="{INK}" stroke-width="8" />',
                # main tapering iron body
                f'  <path d="M240 114 C236 226 196 346 132 454 L184 454 C202 400 222 372 256 372 C290 372 310 400 328 454 L380 454 C316 346 276 226 272 114 Z" fill="#8C6D53" stroke="{INK}" stroke-width="11" />',
                # second deck & first deck platforms
                f'  <rect x="206" y="232" width="100" height="22" rx="6" fill="{YELLOW}" stroke="{INK}" stroke-width="8" />',
                f'  <rect x="172" y="330" width="168" height="26" rx="6" fill="{YELLOW}" stroke="{INK}" stroke-width="8" />',
                # decorative cross-bracing lattice lines
                '  <path d="M236 164 L276 164 M228 202 L284 202 M214 282 L298 282 M234 140 L278 228 M278 140 L234 228 M208 256 L304 328 M304 256 L208 328" stroke-width="6.5" />',
                # graceful arch under first deck
                f'  <path d="M180 454 C194 388 222 366 256 366 C290 366 318 388 332 454" stroke="{INK}" stroke-width="10" />',
            ])
        ),
    ),
    (
        "prop_money_suitcase",
        "prop",
        "Vintage brown leather briefcase bursting open with green banknote stacks (floating, no ground shadow).",
        ["money", "suitcase", "cash", "bribe", "scam", "finance"],
        _svg(
            "\n".join([
                # flying/bursting banknote stacks sticking out top
                f'  <rect x="136" y="140" width="96" height="58" rx="6" fill="#6AA84F" stroke="{INK}" stroke-width="9" transform="rotate(-10 184 169)" />',
                f'  <rect x="218" y="124" width="106" height="62" rx="6" fill="#7EC262" stroke="{INK}" stroke-width="9" transform="rotate(4 271 155)" />',
                f'  <rect x="288" y="146" width="92" height="56" rx="6" fill="#6AA84F" stroke="{INK}" stroke-width="9" transform="rotate(14 334 174)" />',
                f'  <circle cx="270" cy="156" r="14" fill="{YELLOW}" stroke="{INK}" stroke-width="6" />',
                # suitcase handle
                f'  <path d="M212 204 C212 170 300 170 300 204" stroke="{INK}" stroke-width="11" />',
                # leather briefcase body
                f'  <rect x="104" y="206" width="304" height="206" rx="22" fill="#8B5A3C" stroke="{INK}" stroke-width="11" />',
                # leather straps & brass clasps
                f'  <rect x="158" y="206" width="30" height="206" fill="#6B4229" stroke="{INK}" stroke-width="8" />',
                f'  <rect x="324" y="206" width="30" height="206" fill="#6B4229" stroke="{INK}" stroke-width="8" />',
                f'  <rect x="152" y="284" width="42" height="32" rx="6" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <rect x="318" y="284" width="42" height="32" rx="6" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <path d="M104 274 L408 274" stroke="{INK}" stroke-width="8" />',
            ])
        ),
    ),
    (
        "prop_money_box",
        "prop",
        "Mysterious mahogany Rumanian Money Box contraption with brass cranks and protruding bill (floating, no ground shadow).",
        ["box", "money", "machine", "scam", "lustig", "vintage"],
        _svg(
            "\n".join([
                # protruding crisp green banknote out of front slot
                f'  <path d="M196 320 L316 320 L330 404 L182 404 Z" fill="#7EC262" stroke="{INK}" stroke-width="9" />',
                f'  <circle cx="256" cy="362" r="18" fill="{YELLOW}" stroke="{INK}" stroke-width="6" />',
                # polished mahogany box body
                f'  <rect x="128" y="156" width="256" height="186" rx="18" fill="#7B3F24" stroke="{INK}" stroke-width="11" />',
                # top brass lid trim + mystery dials
                f'  <rect x="148" y="176" width="216" height="58" rx="10" fill="#9E5634" stroke="{INK}" stroke-width="8" />',
                f'  <circle cx="196" cy="205" r="18" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <circle cx="256" cy="205" r="18" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                f'  <circle cx="316" cy="205" r="18" fill="{YELLOW}" stroke="{INK}" stroke-width="7" />',
                # output slot
                f'  <rect x="176" y="294" width="160" height="26" rx="8" fill="{INK}" stroke="none" />',
                # brass side crank handle
                f'  <path d="M384 248 L428 248 L428 192" stroke="{YELLOW}" stroke-width="14" />',
                f'  <path d="M384 248 L428 248 L428 192" stroke="{INK}" stroke-width="7" />',
                f'  <circle cx="428" cy="186" r="16" fill="{RED}" stroke="{INK}" stroke-width="8" />',
            ])
        ),
    ),
    (
        "prop_secret_folder",
        "prop",
        "Confidential manila government dossier folder with red wax seal (floating, no ground shadow).",
        ["secret", "dossier", "folder", "government", "forged", "document"],
        _svg(
            "\n".join([
                # folder tab
                f'  <path d="M116 146 L116 112 C116 98 128 92 142 92 L248 92 L274 134 L396 134 C408 134 416 142 416 154 L416 392 C416 408 404 418 388 418 L124 418 C108 418 98 408 98 392 L98 146 Z" fill="#EAD5A6" stroke="{INK}" stroke-width="11" />',
                # peeking white official document sheet
                f'  <rect x="136" y="138" width="248" height="44" rx="6" fill="{PAPER_WHITE}" stroke="{INK}" stroke-width="8" />',
                # front flap
                f'  <rect x="98" y="168" width="318" height="250" rx="18" fill="#F2E2BC" stroke="{INK}" stroke-width="11" />',
                # red classified box + stripes
                f'  <rect x="140" y="212" width="166" height="54" rx="8" fill="{PAPER_WHITE}" stroke="{RED}" stroke-width="8" transform="rotate(-4 223 239)" />',
                f'  <path d="M162 238 L284 234" stroke="{RED}" stroke-width="11" />',
                # red wax seal + ribbons
                f'  <path d="M318 346 L300 404 M346 346 L364 404" stroke="{RED}" stroke-width="12" />',
                f'  <circle cx="332" cy="332" r="36" fill="{RED}" stroke="{INK}" stroke-width="9" />',
                f'  <circle cx="332" cy="332" r="18" fill="#F28574" stroke="{INK}" stroke-width="5" />',
            ])
        ),
    ),
    (
        "prop_handcuffs",
        "prop",
        "Vintage steel police handcuffs linked by short chain (floating, no ground shadow).",
        ["handcuffs", "arrest", "police", "prison", "alcatraz", "crime"],
        _svg(
            "\n".join([
                # connecting chain links in center
                f'  <ellipse cx="256" cy="242" rx="34" ry="16" fill="none" stroke="{INK}" stroke-width="11" />',
                f'  <ellipse cx="222" cy="242" rx="18" ry="12" fill="none" stroke="#8C97A4" stroke-width="8" />',
                f'  <ellipse cx="290" cy="242" rx="18" ry="12" fill="none" stroke="#8C97A4" stroke-width="8" />',
                # left cuff ring
                f'  <circle cx="154" cy="276" r="76" fill="none" stroke="{INK}" stroke-width="26" />',
                f'  <circle cx="154" cy="276" r="76" fill="none" stroke="#B6C0CC" stroke-width="12" />',
                f'  <rect x="174" y="210" width="38" height="32" rx="8" fill="#8C97A4" stroke="{INK}" stroke-width="8" />',
                f'  <circle cx="193" cy="226" r="5" fill="{INK}" stroke="none" />',
                # right cuff ring
                f'  <circle cx="358" cy="276" r="76" fill="none" stroke="{INK}" stroke-width="26" />',
                f'  <circle cx="358" cy="276" r="76" fill="none" stroke="#B6C0CC" stroke-width="12" />',
                f'  <rect x="300" y="210" width="38" height="32" rx="8" fill="#8C97A4" stroke="{INK}" stroke-width="8" />',
                f'  <circle cx="319" cy="226" r="5" fill="{INK}" stroke="none" />',
            ])
        ),
    ),
])


# ---------------------------------------------------------------------------
# Overlay Accessories / Hats (aligned to standard stick head cx=256, cy=132)
# ---------------------------------------------------------------------------

ACCESSORY_SVGS: list[tuple[str, str, list[str], str]] = [
    (
        "acc_straw_hat",
        "Vintage 1900s Edwardian straw boater hat with red ribbon (overlays onto any stick figure).",
        ["accessory", "hat", "straw", "1904", "vintage", "summer"],
        _svg(
            "\n".join([
                f'  <ellipse cx="256" cy="84" rx="88" ry="16" fill="{YELLOW}" stroke="{INK}" stroke-width="9" />',
                f'  <path d="M204 82 L208 42 C226 34 286 34 304 42 L308 82 Z" fill="#F8E19C" stroke="{INK}" stroke-width="9" />',
                f'  <path d="M206 68 Q256 76 306 68 L307 82 Q256 90 205 82 Z" fill="{RED}" stroke="{INK}" stroke-width="6" />',
            ])
        ),
    ),
    (
        "acc_top_hat",
        "Classic Victorian black silk top hat with golden hatband (overlays onto any stick figure).",
        ["accessory", "hat", "tophat", "victorian", "1800s", "rich"],
        _svg(
            "\n".join([
                f'  <ellipse cx="256" cy="84" rx="84" ry="15" fill="#2A2B30" stroke="{INK}" stroke-width="9" />',
                f'  <path d="M210 82 L202 22 C224 14 288 14 310 22 L302 82 Z" fill="#2A2B30" stroke="{INK}" stroke-width="9" />',
                f'  <path d="M208 66 Q256 74 304 66 L302 80 Q256 88 210 80 Z" fill="{YELLOW}" stroke="{INK}" stroke-width="6" />',
            ])
        ),
    ),
    (
        "acc_crown",
        "Golden royal crown with crimson points and jewels (overlays onto any stick figure).",
        ["accessory", "crown", "king", "queen", "royal", "monarch"],
        _svg(
            "\n".join([
                f'  <path d="M202 86 L194 34 L230 60 L256 22 L282 60 L318 34 L310 86 Z" fill="{YELLOW}" stroke="{INK}" stroke-width="9" />',
                f'  <circle cx="256" cy="64" r="8" fill="{RED}" stroke="{INK}" stroke-width="5" />',
                f'  <circle cx="224" cy="70" r="6" fill="{BLUE}" stroke="{INK}" stroke-width="4" />',
                f'  <circle cx="288" cy="70" r="6" fill="{BLUE}" stroke="{INK}" stroke-width="4" />',
            ])
        ),
    ),
    (
        "acc_detective_hat",
        "Vintage noir fedora / detective hat with dark ribbon (overlays onto any stick figure).",
        ["accessory", "hat", "fedora", "detective", "noir", "mystery"],
        _svg(
            "\n".join([
                f'  <path d="M170 86 Q256 64 342 86 Q256 98 170 86 Z" fill="#6D5C4D" stroke="{INK}" stroke-width="9" />',
                f'  <path d="M202 80 C206 42 232 34 256 44 C280 34 306 42 310 80 Z" fill="#7D6B5B" stroke="{INK}" stroke-width="9" />',
                f'  <path d="M204 68 Q256 76 308 68 L309 80 Q256 88 203 80 Z" fill="#2A2B30" stroke="{INK}" stroke-width="5" />',
            ])
        ),
    ),
    (
        "acc_beret",
        "Jaunty tilted French/Cuban artist & postman beret (overlays onto any stick figure).",
        ["accessory", "hat", "beret", "france", "cuba", "europe"],
        _svg(
            "\n".join([
                f'  <path d="M196 86 C188 46 238 30 296 42 C328 50 326 80 302 86 Q248 76 196 86 Z" fill="{BLUE}" stroke="{INK}" stroke-width="9" />',
                f'  <path d="M254 38 L262 24" stroke="{INK}" stroke-width="8" />',
            ])
        ),
    ),
    (
        "acc_sunglasses",
        "Cool dark vintage sunglasses positioned over stick-figure eyes.",
        ["accessory", "glasses", "sunglasses", "cool", "comedy"],
        _svg(
            "\n".join([
                f'  <rect x="210" y="114" width="40" height="24" rx="7" fill="#1C1C1E" stroke="{INK}" stroke-width="6" />',
                f'  <rect x="262" y="114" width="40" height="24" rx="7" fill="#1C1C1E" stroke="{INK}" stroke-width="6" />',
                f'  <path d="M250 124 L262 124 M200 122 L210 122 M302 122 L312 122" stroke="{INK}" stroke-width="6" />',
                '  <path d="M218 122 L228 130 M270 122 L280 130" stroke="#FFFDF8" stroke-width="4" />',
            ])
        ),
    ),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize persistent local SVG asset library.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing SVG files.")
    args = parser.parse_args()

    CHAR_DIR.mkdir(parents=True, exist_ok=True)
    PROP_DIR.mkdir(parents=True, exist_ok=True)
    ACC_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    existing: dict[str, dict] = {}
    if CATALOG_PATH.exists():
        data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        for entry in data.get("assets", []):
            existing[entry["id"]] = entry

    generated = 0
    skipped = 0

    for asset_id, desc, tags, svg_text in CHARACTER_SVGS:
        svg_path = CHAR_DIR / f"{asset_id}.svg"
        rel_path = svg_path.relative_to(ROOT).as_posix()
        if svg_path.exists() and not args.force:
            skipped += 1
        else:
            svg_path.write_text(svg_text, encoding="utf-8")
            generated += 1
        if asset_id not in existing or args.force:
            existing[asset_id] = {
                "id": asset_id,
                "category": "character",
                "desc": desc,
                "tags": tags,
                "file": rel_path,
                "view_box": "0 0 512 512",
                "baseline_y": 455,
                "source": "library_builtin",
            }
        else:
            existing[asset_id]["file"] = rel_path

    for asset_id, category, desc, tags, svg_text in PROP_SVGS:
        svg_path = PROP_DIR / f"{asset_id}.svg"
        rel_path = svg_path.relative_to(ROOT).as_posix()
        if svg_path.exists() and not args.force:
            skipped += 1
        else:
            svg_path.write_text(svg_text, encoding="utf-8")
            generated += 1
        if asset_id not in existing or args.force:
            existing[asset_id] = {
                "id": asset_id,
                "category": category,
                "desc": desc,
                "tags": tags,
                "file": rel_path,
                "view_box": "0 0 512 512",
                "baseline_y": None,
                "source": "library_builtin",
            }
        else:
            existing[asset_id]["file"] = rel_path

    for asset_id, desc, tags, svg_text in ACCESSORY_SVGS:
        svg_path = ACC_DIR / f"{asset_id}.svg"
        rel_path = svg_path.relative_to(ROOT).as_posix()
        if svg_path.exists() and not args.force:
            skipped += 1
        else:
            svg_path.write_text(svg_text, encoding="utf-8")
            generated += 1
        if asset_id not in existing or args.force:
            existing[asset_id] = {
                "id": asset_id,
                "category": "accessory",
                "desc": desc,
                "tags": tags,
                "file": rel_path,
                "view_box": "0 0 512 512",
                "baseline_y": None,
                "source": "library_builtin",
            }
        else:
            existing[asset_id]["file"] = rel_path

    assets_list = sorted(existing.values(), key=lambda x: (x["category"], x["id"]))
    CATALOG_PATH.write_text(
        json.dumps({"version": 2, "assets": assets_list}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"SVG library ready: generated={generated}, skipped={skipped}, total_catalog={len(assets_list)}")


if __name__ == "__main__":
    main()
