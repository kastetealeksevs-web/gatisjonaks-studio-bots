# Cloud Video Factory

This workflow renders a vertical 3D Mechanic short on GitHub-hosted runners, without requiring the owner's phone or a local computer.

- Manual run: Actions → Cloud Video Factory → Run workflow.
- Scheduled run: daily at 08:15 UTC (08:15 Ireland winter time).
- Output artifact: `gatisjonaks-mechanic-3d-short`, containing MP4 and ffprobe QA metadata.
- No publishing, paid APIs, account secrets, or platform credentials are used.
- Current first renderer: a stylised 3D turbocharger explainer. It is a pipeline proof, not yet approved as final premium content. Review the MP4 visually and audibly before queue status changes or publication.
- GitHub Actions free-minute quotas and availability apply; scheduled runs are not guaranteed 24/7.


## Evidence update — 2026-12-29

- Scheduled run 52564639623 completed successfully and produced the 4.88 MB artifact `gatisjonaks-mechanic-3d-trilingual-short` (artifact 18166830927). LV/RU/EN MP4s passed the workflow's technical stream, resolution, duration and audio checks. This is a technical prototype, not yet final premium content.
- Renderer updated with curved intake/exhaust streams, machined fasteners and camera push-in. LV/RU/EN burned-in captions and branded title overlays are being added. The compatibility fix for Blender 5's Action API is in commit `9818a351dab312c02667990462178fb6deb9599f`; render run 52598322653 is in progress.
- Public-repository standard GitHub-hosted runners are free under GitHub's current billing guidance; artifacts still have retention/storage limits. See https://docs.github.com/en/actions/concepts/billing-and-usage.
