# Data used

The MIT licence covers our code only. No site was crawled for this project. All fetched on 31 December 2026.

| Data | In this repo? | Licence |
|---|---|---|
| WhoTracks.me, by Ghostery | Summary figures only (`src/trackermap/survey.json`) | CC BY 4.0 |
| Open Terms Archive, `contrib-versions` | Summary figures only | ODC-BY 1.0 |
| Open Terms Archive, `contrib-declarations` | No | EUPL 1.2 |
| Company pages used to confirm owners | Only the fact and a link (`src/trackermap/owners.json`) | Facts we wrote down ourselves |
| DuckDuckGo Tracker Radar | **No.** Optional download by the user | CC BY-NC-SA 4.0, non-commercial |
| The Cedar Lamp shop (`src/trackermap/example/`) | Yes, made up by us | MIT |

## WhoTracks.me
- Source: https://github.com/ghostery/whotracks.me, monthly table from its public bucket: `https://s3.amazonaws.com/data.whotracks.me/2026-11/global/sites_trackers.csv`. One download.
- Licence: the License section of the project's README puts the WhoTracks.me content and data under the "Creative Commons Attribution 4.0 license". Its separate TrackerDB is non-commercial, and we did not use it.
- Changes: joined with policy texts, filtered at 10% of visits, and counted.

## Open Terms Archive
- Source: https://github.com/OpenTermsArchive/contrib-versions, commit 1a302d8, by anonymous `git clone`. Policy addresses come from https://github.com/OpenTermsArchive/contrib-declarations.
- Licence: Open Data Commons Attribution 1.0. The README says you are free to share "as long as you attribute the resulting works to Open Terms Archive contributors". These results are based on work by **Open Terms Archive contributors**.
- The licence covers the collection. Each policy text still belongs to its company, so no policy text is included here.

## Owner list
Written for this project. Each owner was confirmed on the company's own public page, opened once each. It was not made from Tracker Radar.

## Tracker Radar
- Source: https://github.com/duckduckgo/tracker-radar, commit 84a6cd7. `trackermap radar` prints the licence and saves the file where the user asks.
- We compared our finished owner list with it once. Only the summary number in the README comes from that. Credit: DuckDuckGo Tracker Radar.
