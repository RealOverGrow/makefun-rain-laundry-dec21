# Build notes — rain-laundry (authored, batch28-midday)

Gate: program/v1 image entry; requirements JSON carried no explicit
size/dimension check, so the proven image gate is applied:
`$OUTPUT_DIR/entry.png` (default `/output/entry.png`), 1024x1024 PNG,
at most 1 MiB, at least 400,000 bytes (Lessons 40/49: rich scene,
<100KB is a reject). Title = canonical scene phrase, no gag subtitle:
"Rain Starts the Second the Laundry Goes Out".

Composition candidates (8 considered, first discarded):
1. Whole yard already in a downpour, laundry soaked through. DISCARDED
   first — that is minute ten, not the exact second it starts.
2. Split sky: smug sun left, one dark cloud parked only over the line,
   owner pinning the last sheet as the first fat drops land. CHOSEN —
   canonical grievance (the sky waited), joke reads in 2s at thumbnail.
3. Owner sprinting with armful of shirts, socks escaping.
4. Cat under the line shaking one wet paw at the owner.
5. Umbrella opened over the laundry instead of the owner.
6. Rain cloud with a stopwatch, laundry still in the basket.
7. Close-up of one white sheet, first dark wet spots blooming.
8. Owner glaring up, cloud politely holding one drop over her nose.

Delivery audit (Lessons 40/41): main.py writes ONLY
$OUTPUT_DIR/entry.png (default /output), stdlib only, deterministic,
gate asserted in program (PNG magic, 400,000–1,048,576 bytes,
1024x1024), main wrapped so partial failure still writes a valid
image. No print-only delivery, no repo-local output path.
Preview rendered and eyeballed: first render's rain was a downpour
obscuring the face — thinned to first fat drops; grain tuned so the
output lands rich (~740KB) under the 1 MiB cap.
<!-- authored build notes, batch28-midday -->
