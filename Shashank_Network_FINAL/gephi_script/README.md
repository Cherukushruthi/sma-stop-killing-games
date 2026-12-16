# Slide 8 figure — made with Gephi (Gephi Toolkit 0.10.1)

`GephiFigure.java` runs Gephi's own engine (the import, filter, appearance, preview and export code of Gephi 0.10.1) on `results/08_reply_network.gexf`:

1. Open the GEXF as **directed** in a new workspace.
2. Keep the DrL positions stored in the GEXF (seed 42). **No ForceAtlas2, no Modularity in Gephi** — all numbers come from the notebook.
3. Filters → Topology → **Giant Component** (stored in the project): 22,664 users, 36,251 links.
4. Appearance → Nodes → Colour → **Partition on `community_name`**: the 5 largest communities in #257de0, #00b894, #f2a600, #008a17, #ec4647 (same as the Python figure); all others #cfcfcf.
5. Appearance → Nodes → Size → **Ranking on `pagerank`**, min 2, max 30.
6. Preview: edges #b4b4b4, thickness 0.25 (rescaled by weight), opacity 35%, straight, no arrows; no node borders; **node labels off**.
7. Export `08_reply_network_gephi.svg` and `.png` (4000 × 4000); save `reply_network.gephi`.

Run (Java 21, toolkit jar from https://github.com/gephi/gephi-toolkit/releases/tag/v0.10.1):

```
javac -proc:none -cp gephi-toolkit-0.10.1-all.jar GephiFigure.java
xvfb-run -a java --add-opens=java.base/java.net=ALL-UNNAMED --add-opens=java.base/java.lang=ALL-UNNAMED \
  --add-opens=java.base/java.util=ALL-UNNAMED --add-opens=java.base/java.io=ALL-UNNAMED \
  --add-opens=java.base/java.lang.reflect=ALL-UNNAMED --add-opens=java.desktop/java.awt=ALL-UNNAMED \
  --add-opens=java.base/java.security=ALL-UNNAMED --add-opens=java.prefs/java.util.prefs=ALL-UNNAMED \
  -Xmx6g -cp gephi-toolkit-0.10.1-all.jar:. GephiFigure results/08_reply_network.gexf results \
  "EU law, child protection & surveillance|Early campaign debate & comment drama|Reactions to the streamer dispute|Personal credibility dispute|Petition push: sign & end-of-life plans"
```

Opening `reply_network.gephi` in Gephi desktop shows the same workspace; the Giant Component query is in the Filters panel (click Filter if the full graph shows).
