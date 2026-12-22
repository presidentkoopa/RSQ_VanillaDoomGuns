"""Look packs: a mod's own metals, wood and paint, by what a part is for. A weapon says its frame is '@frame' and which pack it wears; the forge, the hand
and the reload are the same for all. One weapon can be seen in any of them:  studio.py job=... look=0 pack=ruins shot=hero low=1

A part's job: barrel (and cylinder, slide), frame, small (trigger, screws, hammer), fittings (rings, caps, bands), grip (and stock, forend), strap, stone (a set piece).
The materials are kit/shelf.py's. A set that wants its own: copy one here under the mod's name and change it. `sky`: the light it is baked by."""
PACKS = dict(
    plain=dict(barrel='blued', frame='blued', small='steel', fittings='steel', grip='ebonite', strap='brown_leather', stone='jet'),
    gentleman=dict(barrel='blued', frame='case_hardened', small='fire_blue', fittings='gilt', grip='walnut', strap='brown_leather', stone='ruby'),        # the engraved Webley
    war=dict(barrel='blued', frame='parkerised', small='steel', fittings='parkerised', grip='bakelite', strap='brown_leather', stone='red_paint'),         # 1939 to 1945: Blade of Agony, Brutal Wolfenstein
    marines=dict(barrel='parkerised', frame='olive_paint', small='steel', fittings='yellow_paint', grip='olive_polymer', strap='dark_leather', stone='orange_paint'),    # Aliens
    uac=dict(barrel='parkerised', frame='grey_paint', small='black_paint', fittings='orange_paint', grip='polymer', strap='dark_leather', stone='red_paint'),     # Brutal Doom, Project Brutality
    grave=dict(barrel='black_iron', frame='old_silver', small='black_iron', fittings='old_silver', grip='bone', strap='dark_leather', stone='ruby'),        # Blood, Bloom, Bloody Hell
    ruins=dict(barrel='bronze', frame='green_bronze', small='old_brass', fittings='old_gold', grip='jade', strap='brown_leather', stone='turquoise'),       # adventure: Venturous's places each want their own
    # ---- drawn from the mods themselves, 2026-12-22: docs/MODS.md
    shadow=dict(barrel='parkerised', frame='black_paint', small='steel', fittings='old_silver', grip='lacquer', strap='dark_leather', stone='jade'),          # Shadow Warrior: black iron, studs, red lacquer
    pirate=dict(barrel='black_iron', frame='old_brass', small='steel', fittings='old_brass', grip='redwood', strap='brown_leather', stone='emerald'),            # Pirate Doom
    duke=dict(barrel='steel', frame='grey_paint', small='black_paint', fittings='yellow_paint', grip='polymer', strap='dark_leather', stone='orange_paint'),     # Duke Nukem: hazard yellow on gunmetal
    rebel=dict(barrel='black_paint', frame='black_iron', small='steel', fittings='copper', grip='bakelite', strap='tan_polymer', stone='blue_paint'),            # the Star Wars two: black, brown, scuffed
    cyber=dict(barrel='grey_polymer', frame='orange_paint', small='black_paint', fittings='steel', grip='polymer', strap='dark_leather', stone='blue_paint'),    # HacX
    toon=dict(barrel='gold', frame='purple_paint', small='gold', fittings='yellow_paint', grip='redwood', strap='brown_leather', stone='ruby'),                  # Golden Souls
    sixtyfour=dict(barrel='night_steel', frame='night_steel', small='steel', fittings='parkerised', grip='walnut', strap='brown_leather', stone='red_paint'),    # Doom 64 and Brutal Doom 64: blue-black
    royal=dict(barrel='gold', frame='white_paint', small='gold', fittings='gold', grip='marble', strap='dark_leather', stone='sapphire'),                  # bright and golden
)


def material(name, pack):
    """What '@frame' is in this pack; any other name is the shelf's own."""
    if not name.startswith('@'):
        return name
    if pack not in PACKS:
        raise SystemExit('no look pack called %r: there is %s' % (pack, ', '.join(PACKS)))
    return PACKS[pack][name[1:]]
