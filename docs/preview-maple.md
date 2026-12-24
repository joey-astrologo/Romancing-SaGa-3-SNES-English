# Maple · private English preview

[Playable ROM](../build/latest-build/RS3-English-Maple.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Maple.ips) · [Interactive gallery](../work/maple-preview.html) · [Name comparisons](../work/maple-names.html) · [Replay results](../work/maple1/results.json) · [Previous build](preview-cedar.md)

Open the 4 MiB ROM directly or apply the IPS once to a clean headerless Japanese Rev 1 image. Use a separate playtest save. This is a partial translation.

## Try JulianA

1. Choose Julian. Press Start to keep the English default. To rename him instead, move down to the keyboard and press B four times. The remaining Japanese characters appear while you erase the original name.
2. Enter Julian, then highlight A. The [blue A](../work/maple-preview.html#julian) shows the next letter. Press A to commit it. A second blue A previews a possible eighth letter. Press Start and the preview disappears.
3. Compare the name on the star, weapon and confirmation pages. The typed name now uses the same proportional Bold lettering as the default. The keyboard grid keeps its fixed positions.

The [full gallery](../work/maple-names.html) follows JulianA and four other spellings. Sarah says her own name early in the game, so the dialogue screenshots use Sarah renamed with the controller. The file screenshots use Katarina, who can save early. The battle comparisons use a Julian checkpoint with the custom names supplied in memory. An independent controller run enters ABC and reaches Julian’s first battle.

## New English text

- **[Doppelslasher!](../work/maple-preview.html#bosses)** appears in Katarina’s speech bubble against Gwayne and Abyssal Naga. The [two encounters](battle-maple.md) use a prepared solo character. Both retain the previous action and damage timing. Other positions and the victory messages still need work.
- **[Monika’s answer](../work/maple-preview.html#camp)** appears in the lower window when she accepts the trip to Podorui. The [shorter ending](camp-maple.md) keeps the original pause and the game still looks up Brother. The question above her remains in Japanese.

## Coverage

The [tests](regression.md#maple-preview) include 732 distinct unit tests, 49 event routes, 1,541 markers, 27 standard reloads and 15 additional custom name reloads across three emulator cores. All eight protagonists retain their opening seeds. Business screens, other battle formations and physical SNES and FXPak Pro play remain unverified.

The 52 relocated events contain 114 translated passages beyond the pilot. The seven script gaps total 3,075 bytes, with 155 bytes before the camp. The [8 MiB experiment](maple-expansion.md) stays separate from this build.

| File | SHA-256 |
| --- | --- |
| ROM | `86cefa13efda90d73b52b30c7e6d7c2a11bcb002aa126578588546c4d9ef9b55` |
| IPS | `69892a25da38e46253bfe2d794742768ce0e864776f691e645a97317accd8aee` |
