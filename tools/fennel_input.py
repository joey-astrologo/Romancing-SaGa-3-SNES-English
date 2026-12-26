"""Controller-only presses for event 842 in the opening movies."""
SLOT=0x410000+5*0x842


def installed(image):
    return image[SLOT:SLOT+3]==bytes.fromhex('00b953')


def presses(image,hero='katarina',offset=0):
    if not installed(image):
        return {}
    if hero not in ('katarina','monika'):
        raise ValueError(hero)
    regions=[(2609,2673),(5562,6424)]
    # The eight-W Monika test confirms the keyboard 90 frames before Luna.
    last=5686 if hero=='monika' and offset!=510 else 5687
    times=[2622,2637,2669,5573,5606,5628,5654,last,6419]
    if hero=='katarina':
        regions.append((7360,7663))
        times.extend((7379,7600,7647))
    keys={n+offset:None for start,end in regions for n in range(start,end)}
    for t in times:
        for n in range(t,t+4):
            keys[n+offset]=8
    return keys


def town(image):
    """Preserve the corridor timing through the longer walk to Myules."""
    keys=presses(image)
    if keys:
        for start in (7379,7600):
            for t in range(start,start+4):
                keys[t]=None
        for start in (7377,7603):
            for t in range(start,start+4):
                keys[t]=8
    if keys and image[0x411400:0x411403]==bytes.fromhex('e0c053'):
        # Event 400 has six waits. This controller schedule reaches the
        # original Myules handoff with the same wandering NPC positions.
        keys.update(dict.fromkeys(range(8420,8650)))
        for t in (8459,8489,8519,8549,8599,8639):
            keys.update(dict.fromkeys(range(t,t+4),8))
        # The next confrontation needs its own pauses before Myules.
        if image[0x411441:0x411446]==bytes.fromhex('00c353b2c9'):
            from . import marjoram_intrusion
            keys.update(marjoram_intrusion.town())
            # On the prison build the first B59 question is already ready
            # six ticks earlier. Preserve the field timing on the town tape.
            if image[0x41145a:0x41145f]==bytes.fromhex('00d05396d3'):
                from . import oregano_escape_town
                keys.update(oregano_escape_town.town())
                # The door also runs when the player never took the key.
                # Keep the same recorded town encounters after that lookup.
                if image[0x411450:0x411455]==bytes.fromhex('dbb153abb2'):
                    keys.update(dict.fromkeys(range(12293,12297)))
                    keys.update(dict.fromkeys(range(12288,12292),8))
    return keys
