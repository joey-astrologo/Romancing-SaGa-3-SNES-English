# Cassava · Wilmington and the voyage to Zweig

[Gallery](../work/cassava/index.html) · [Evidence](../work/cassava/verified.json)

Private 8 MiB ExHiROM on Cardoon. Apply the IPS to an unheadered Japanese v1.1 image. Hardware checks remain deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Cassava-ExHiROM.sfc) | c5e6b0418d84b10b8b279a58d0b854339017d91dffb38a71307f828395f4fef6 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Cassava-ExHiROM.ips) | ba709ddde9d529f3d2e280f577202198b59eb3eaaf0f2516708684e88924dcfc |

## Wilmington

[Fullbright and the townspeople](../work/cassava/c5e6b041/town/index.html) cover 18 Steam records in eight scripts. Katarina travels from Pidona to the inn, the street and Fullbright’s locked office. Assisted checks then set business and party state to visit Fullbright. Both proposals have one additional manual pause. Both answers are checked. The refusal changes the business flag at the original moment. The 18 pairs compare 58,218 samples and 57 panels. The alternate agent opens an untranslated company screen.

## The escort

[Compare the two farewells and name cases](../work/larkspur-guardian/c470f25f/index.html). Five Steam records in four scripts cover Julian’s assignment, the farewell, the cabin scene and the noise below deck. The shared farewell uses the wide window on both routes. Retyping Julian matches the default. The live-name tests include Luna, I and eight W’s. Six cumulative visits match the isolated translation across 33,379 samples and 35 pictures.

One rapid tap arrives two ticks before the English farewell waits for input. The next tap advances. In that test control returns 28 ticks later and the stairs are reached eight ticks later. Only the low clock byte changes in the party block. Money, random cursor and destination agree. On a normal tape both versions advance together. In Julian’s cabin route the temporary clock difference lasts 38 samples. The verifier reconstructs the entire party block to exclude other changes.

Use `python3 -B -m tools.cassava_stage` to verify the recordings and IPS round trip. Use `python3 -B -m tools.cassava_report` for the summary.
