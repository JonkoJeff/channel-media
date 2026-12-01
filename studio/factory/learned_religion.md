# Learned rules: Belief Through Time (shared by every agent)

Written only by the analyst from real performance and accepted proposals.

## Rules
- 2026-10-13: No performance data yet; follow STYLE_religion.md and the owner's production rules.
- LOOP 26 Nov 2026 (BTT): status.json holds too few recent BTT views to rank episodes; change from rel28: searched pictures that could return figure paintings (Persian miniatures, Eden landscapes) replaced by calligraphy, objects and landscapes -> check the rel28 contact sheet for any figure of Adam or angels and for text-card fallbacks.
- QC 26 Nov 2026 (BTT, rel28): new free-form VISUAL searches returned a Christian relief of figures, a pub car park, a chest of drawers and a stamp, and failed searches reused them. Rule: in Quran episodes use only VISUAL queries already checked in a render (the 21 queries now in stories/28.txt), and view one frame of every picture scene before autoplan schedules it (add "hold" to result.json if bad).
- LOOP 29 Nov 2026 (BTT): no new ranking (BTT views not in status.json in usable numbers); change from rel06: shorter chapters (29, about 2 min each, so more chapter cards and music drops) and no Potiphar-scene picture searches -> check the rel06 image credits and frames, and retention.
- QC 30 Nov 2026 (BTT, rel07): about a quarter of the new VISUAL searches returned unsuitable pictures (nude mythology paintings, Civil War letters, tourist postcard, modern tent, martyrdom scene, nativity in a Moses chapter). Rule: new episodes reuse VISUAL queries already checked in a render (stories/07.txt after this fix, stories/28.txt); religion.yml now keeps "hold" on a re-render until QC removes it.
- QC 30 Nov 2026 (BTT, rel07 re-render): all sampled frames on topic, hold removed. Open defect seen in the Shorts: the title overlay in build.py shows a missing-glyph box at each line break (newline in the drawtext textfile); fix with one drawtext per line before a next render.
- LOOP 1 Dec 2026 (BTT): no new ranking (BTT views not in status.json in usable numbers). Change from rel08: Shorts title overlay drawn one line per drawtext (build.py), which removes the missing-glyph box seen at line breaks in rel07 -> check the rel08 Short covers/first 5 s.
