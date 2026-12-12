# Submitting a mod pack

Open a pull request adding `packs/<pack-id>.json`. Use the same GitHub owner as every member mod. Members must already be published in this catalog. Membership is ordered and each member keeps its own release and download. The game's individual Mods view continues to expose every member.

```json
{
  "owner": "your-github-name",
  "author": "Your display name",
  "name": {"en": "Frontier patrol"},
  "description": {"en": "A coherent patrol configuration."},
  "designGoal": "Explain the intended play experience.",
  "gameVersions": "Describe the tested game releases.",
  "minGameVersion": "2026.12.02",
  "maxGameVersion": "2026.12.31",
  "loadOrder": "Explain the intended order and overrides. Members are listed in recommended order.",
  "tested": "Link or describe evidence that all members were tested together, including supported versions and co-op where applicable.",
  "members": [
    {"id": "your_published_mod", "minVersion": "1.0", "maxVersion": "1.9", "reason": "Explain how this member contributes to the goal."}
  ]
}
```

`minGameVersion`, `maxGameVersion`, `author`, and each member's `maxVersion` are optional. Version bounds use the game's numeric component comparison. A pack contains 1–64 unique members. The checker verifies ownership, published references, and current member version compatibility. Actual runtime requirements belong in each mod's dependencies.

Maintainer approval is required before publication. Review the pack's mechanics, balance, progression, load order, and narrative continuity as a complete configuration. Resolve conflicting overrides, progression blockers, and story contradictions before approval. Authors must explain the purpose of every member and provide evidence from testing the full configuration. Material membership or compatibility changes require a new reviewed pull request. Automatic checks support this review. Maintainers decide whether the resulting play experience is suitable for publication.

On merge, the publisher adds the reviewed metadata to `catalog.json` without changing its format version. Older game versions keep reading the individual `mods` array. Removing the pack submission removes the pack from the catalog. Individual mods and their releases continue through their existing submission workflow.

A new member becomes available after the updated pack is reviewed. Players choose when to install it. Installation preserves individual enable/disable choices, existing newer versions, and existing load order. It asks before installing missing members and dependencies, reports partial failures, and retries missing work on the next attempt.
