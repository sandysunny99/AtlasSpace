# ADR-008: relationship graphs, 3d-force-graph or the current three.js code

Status: **decided, keep the current code** (2026-12-11). Revisit when a graph needs more than a few thousand nodes.

## What exists
The spatial view (`app/index.html`) draws its 3D Knowledge Network with the bundled three.js r170 and its own force layout (300 iterations, nodes capped per topic: the six largest files per sub-topic, two duplicate links each). No extra dependency.

## Candidate: vasturiano/3d-force-graph
Facts from the npm registry on 2026-12-11:

| | 3d-force-graph 1.80.3 |
|---|---|
| Licence | MIT. Dependencies (latest versions, registry `license` field): MIT for three-forcegraph, three-render-objects, kapsule, accessor-fn, d3-force-3d, ngraph.forcelayout, tinycolor2, data-bind-mapper; ISC for d3-scale, d3-scale-chromatic, d3-array; BSD-3-Clause for ngraph.graph. All compatible with Apache-2.0 |
| Requires | `three >= 0.179`, plus `three-forcegraph`, `three-render-objects`, `kapsule`, `accessor-fn` |
| Pulls in | `d3-force-3d`, `ngraph.forcelayout`, `ngraph.graph`, `d3-scale`, `d3-scale-chromatic`, `d3-array`, `tinycolor2`, `data-bind-mapper` |
| Unpacked size | 16.2 MB (npm `unpackedSize`, includes sources and builds) |

## Comparison
| Criterion | Current code | 3d-force-graph |
|---|---|---|
| New dependencies | 0 | 5 direct, 13 packages in total (deeper transitive ones not listed) |
| three.js | r170, already bundled | needs r179 or newer: the whole spatial view would move to a newer three.js and need re-testing |
| Layout quality | simple force layout, fine for the few hundred nodes shown | d3-force-3d or ngraph, mature, interactive drag |
| Large graphs | not measured beyond the current caps | built for thousands of nodes (project claim, not measured here) |
| Security review | our code only; DOM built from escaped strings | node labels default to HTML tooltips (`nodeLabel`), which must be given text only |
| Offline, no build step | yes | needs vendoring a bundled build (it is an ES module tree) |

## Decision
Keep the current code. The graph shows at most a few hundred nodes, the brief says not to add rendering dependencies until they are required, and adopting 3d-force-graph would also force a three.js upgrade.

## When to revisit
If Phase 5 adds semantic links (embeddings) and the graph needs thousands of nodes, or users need to drag nodes: measure the current layout on 5k and 20k nodes first. If it cannot hold 30 frames per second, vendor 3d-force-graph with a pinned three.js upgrade, set text-only labels, and add it to DEPENDENCY_LICENSES, THIRD_PARTY_NOTICES and the SBOM.

Performance of either option was **not measured** in this decision.
