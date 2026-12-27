from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--hook", default="")
    args = parser.parse_args()

    title = args.title.strip()
    hook = args.hook.strip() or "Ieklausies līdz pēdējai sekundei."
    if not title:
        raise SystemExit("Song title is required.")

    safe_title = title.replace("\n", " ").strip()
    safe_hook = hook.replace("\n", " ").strip()
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = Path("output/music_campaign.md")
    out.parent.mkdir(parents=True, exist_ok=True)

    content = f"""# Music campaign: {safe_title}

Generated: {date} UTC
Status: DRAFT - human review required before publishing

## Campaign angle
Lead with the strongest emotional or rhythmic moment. The first 1-2 seconds must contain the hook, not an intro or logo. Make three distinct edits from the same track and compare retention.

## Source hook
{safe_hook}

## TikTok / Reels / Shorts: 3 test edits
1. **Instant hook (10-15 sec):** Start on the strongest beat or lyric. On-screen text: "{safe_hook}".
2. **Build and payoff (15-20 sec):** Show the setup in the first 3 seconds, then land on the chorus/drop. Cut on the beat.
3. **Audience prompt (12-18 sec):** Use the most replayable section. On-screen text: "Which part should we use for the full version?"

## Caption variants
- LV: "{safe_title}" 🎧 Kurš fragments paliek galvā? 
- EN: "{safe_title}" 🎧 Which part gets stuck in your head?
- RU: "{safe_title}" 🎧 Какой момент зацепил сильнее всего?

## Short-form opening lines
- LV: "Pagaidi līdz šai vietai..."
- EN: "Wait for this part..."
- RU: "Дослушай до этого момента..."

## Hashtag sets
- LV: #GatisjonakMusic #JaunaDziesma #LatvijasMūzika #TikTokMusic
- EN: #GatisjonakMusic #NewMusic #MusicTok #SongOfTheDay
- RU: #GatisjonakMusic #НоваяМузыка #Музыка #TikTokMusic

## Publishing test
- Publish one edit first, then compare the next edits using watch time, completion rate, rewatches, shares, saves and profile visits.
- Keep the winning opening and replace only one variable at a time.
- Do not buy followers, use engagement pods, or spam comments.
- AI-generated or materially AI-edited realistic audio/video must carry the platform's required disclosure.

## Production checklist
- [ ] Use the real mastered song audio.
- [ ] Export vertical 9:16, 1080x1920, clean audio, readable captions.
- [ ] Confirm rights and platform disclosure requirements.
- [ ] Review the final edit manually.
- [ ] Publish only after explicit approval.

This file is an editable campaign brief, not a rendered video and not a published post.
"""
    out.write_text(content, encoding="utf-8")
    print(f"Campaign pack created: {out}")


if __name__ == "__main__":
    main()
