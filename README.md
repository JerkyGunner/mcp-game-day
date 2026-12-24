# MCP Game Day

One web page for Marvel Crisis Protocol game nights, with three tabs:

- **Game Day**: pick your affiliation and opponent, then follow the steps from setup to squad, tactics, deployment and matchup notes. Inhumans and Wakanda are loaded, and a roster locked in from Roster Roulette also works.
- **Roster Roulette**: spin a random roster for any affiliation, weighted towards characters that fit, then lock it in for Game Day.
- **Crisis Roller**: roll a random Secure, Extract and Threat for a casual game, copy it as an image, or send it straight to Game Day.

## Using it

Live copy: https://jerkygunner.github.io/mcp-game-day/ (GitHub Pages, served from `main`).

Open `index.html` in any browser. It's a single self-contained file, so it needs no install or server. Fonts load from Google Fonts, and the zip import in Crisis Roller loads JSZip from cdnjs, so an internet connection helps.

The live copy is a Claude artifact. When it runs on claude.ai, a locked roster also syncs across your devices. On GitHub Pages, signing in with Google saves these to the site's Firebase project instead (`siteCloud` in `index.html`, using `/js/cloud.js` from the jerkygunner.github.io repo): results, the locked roster, Roulette's unavailable characters, the detailed rosters and the Crisis Roller's pictures.

The detailed rosters aren't part of `index.html` here. `my-rosters.json` delivers them: when the owner signs in, any roster in it that is newer than the account's copy is saved to the account, and the page then reads the account. Both files are built from the artifact, never edited by hand. Everything else is saved in the browser.

## Sources

Crisis and character data, including the crisis maps used for deployment, come from Jarvis Protocol, and event figures come from Longshanks tournament results. Card text isn't reproduced, so check the real card when in doubt.
