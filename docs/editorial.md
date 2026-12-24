# English review log

Keep these decisions open until the editing pass. Check the remaster, the Japanese event and the complete SFC scene before changing a shared message. Review both the wording and the rendered result.

## Radom after the goblin battle · Steam 61940

The [Japanese exchange and Steam comparison](army-radom.md#review-the-meaning-of-61940) differ over responsibility. In Japanese, Radom says that his own decision deserves death. In English he attributes the betrayal to Godwin. The trial keeps Steam and the live Godwin reference. Review the surrounding scene before considering any change.

## Dialogue and pilot

Use Steam by default, including punctuation. Flag spelling and phrasing concerns here and check timing after reflow. The [story](../work/steam-fidelity/index.html) and [pilot](../work/pilot-fidelity/index.html) reports identify 21 earlier differences across 152 distinct lines checked. The earlier “Our trek to Podorui” choice on 61252 solved a spacing problem. Preserve it in the reference and compare the full Steam line before replacing it. The [combined experiment](../work/juniper-integrated/index.html) uses the Steam version of all 21, including the full reply in [61252](camp-supplies.md) with five-pixel word gaps. Review omitted name inserts separately, including the Loanne lookup in [60902](camp-council.md).

## War council and help text

Keep 61531 and 61644 as printed, then revisit the double contraction and the preposition in [Mikhail’s thanks](camp-juniper.md). Record the name omissions in [the tavern](pilot-steam.md) and [Monika’s reply](camp-julian.md) with their source lines. Check Aim’s article and the eight potential gameplay discrepancies in [the help study](help-fidelity.md). Verify targeting and effects against native behavior before deciding on any change to Steam’s description. Leave the underlying skill data unchanged.

## System 341 · Wallet overflow

**Open** · [Payment examples](../work/rowan4/wallet/index.html). Steam pairs “You receive” with “but could not carry all of them.” Keep that wording for now. Review the tense alongside system 339, including the singular and plural forms.

## System 339 · Item received

**Open** · [Dragon Scale](../work/aspen3/cases/trial/base/11212.png) · [Fish Scale](../work/aspen3/cases/trial/fish/11212.png)

The remaster uses “You receive” followed by the item name and an exclamation point. The Japanese ends in 手に入れた, a completed action. Try **“You received”** on the first line and keep the item placeholder and punctuation on the second. Review the tense alongside the other battle results before applying this to all drops.

The first line measures 63 pixels in Bold today and would take 69 of the 80 available pixels. Both second lines already fit. Check outlines, item articles, plural names, successive drops and any alternate full-inventory messages. The Aspen ROM retains the remaster wording.

## Skills · Mark next to the cost

**Explained in the test fixture** · [F06](../work/birch-numbers-static.html#F06-SPECIAL) · [Seven controlled skill lists](../work/linden-skills.html) · [Trace and analysis](skill-linden.md)

Forcing Everfrost Crystal and Folk Song into Khalid’s list makes both skills miss the native category lookup. A leftover icon coordinate produces ジ4, then 14. Neither value represents a verified cost. The original Japanese cartridge behaves identically. Valid two-digit costs clear their tens when replaced by one-digit costs. Exclude the two invalid rows from digit spacing reviews. Reopen this if the mark appears with an ordinary loadout.

## Balm and Panacea · Where they work

The [item-use tests](item-help-use.md) confirm that the original game rejects these two items in the field. They restore 100 and 200 HP respectively in combat. The Steam descriptions omit the Japanese qualification about battle use. Keep the Steam text for now and review whether adding “in battle” would help players understand the field restriction. Check the full three-line panel again if the wording changes.

## Faerie Stone · Target count

The Steam help says “Deals damage to an enemy in battle.” The [forest test](../work/item-forest/index.html) recorded damage to two surviving enemies on successive frames. Keep the Steam text pending review of the targeting rules and other formations.

## Equipment and item recipients · Point labels

The [item panel](item-target.md) follows the approved WP and MP crown labels in Equipment. Steam records 157 and 428 use SP for WP. Review cross-screen consistency during editing, including item descriptions, help text and the abbreviated gender and attribute labels. Keep the current equipment choice pending review.
