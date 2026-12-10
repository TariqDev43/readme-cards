# readme-cards

**Animated GitHub profile cards you host yourself.** One Python file, no server, no dependencies.

<p align="center"><img src="demo/typing.svg" width="100%" alt="typing line"></p>
<p align="center">
  <img src="demo/stats.svg" width="49%" alt="stats card">
  <img src="demo/languages.svg" width="49%" alt="languages card">
</p>
<p align="center"><img src="demo/contrib.svg" width="100%" alt="3D contribution city"></p>

*Live demo: the cards above are real, made for [@TariqDev43](https://github.com/TariqDev43). They loop every 12 s, so visitors see the animation wherever they scroll.*

## What you get

| Card | What it shows | Animation |
|---|---|---|
| `stats.svg` | contributions, active days, per active day, repos, years, best day | numbers slide in one by one (loops) |
| `languages.svg` | your top 6 languages across your own repos | bar grows, names fade in (loops) |
| `contrib.svg` | the last 12 months as a 3D city | buildings rise in a wave, busiest days glow (loops) |
| `typing.svg` | your own lines, typed in a terminal | types, waits, deletes, loops |

## Why

- **Nothing to go down.** Hosted stat-card services pause or rate-limit. These are plain files in your own repo.
- **Private work counts.** With your own token, private contributions are included in the totals (only totals, never repo names).
- **Plays nicely.** Pure SVG + CSS/SMIL, so GitHub renders it. Respects `prefers-reduced-motion`. Every card has its own background, so it reads the same in light and dark mode.
- **Tiny.** Standard-library Python 3. No `pip install`.

## Quick start (on your computer)

```bash
curl -fsSLO https://raw.githubusercontent.com/TariqDev43/readme-cards/main/readme_cards.py
python3 readme_cards.py --user YOUR_LOGIN --out assets \
  --line "Hi, I'm Sam." --line "I build web apps." --line "Open to work."
```

Auth: set `GITHUB_TOKEN`, or be logged in with the [`gh` CLI](https://cli.github.com).
Then put them in your profile README:

```markdown
<img src="assets/typing.svg" width="100%">
<img src="assets/stats.svg" width="49%"> <img src="assets/languages.svg" width="49%">
<img src="assets/contrib.svg" width="100%">
```

## Keep them fresh (GitHub Action)

Copy [`examples/update-cards.yml`](examples/update-cards.yml) to `.github/workflows/` in your profile repo. It refreshes the cards every night.
The default `GITHUB_TOKEN` sees public activity only. To include private contributions, add a [fine-grained token](https://github.com/settings/tokens) with read access as a secret named `CARDS_TOKEN`.

## Options

| Flag | Default | |
|---|---|---|
| `--user` | (required) | GitHub login |
| `--out` | `assets` | output folder |
| `--accent` | `#F40D13` | main colour |
| `--hot` | `#ff7a3d` | colour of your busiest days |
| `--bg` / `--fg` / `--muted` | dark theme | background, text, labels |
| `--line` | none | a typing line (repeat it; leave out to skip `typing.svg`) |
| `--note` | none | small footer text on the 3D card |

Blue theme: `--accent "#2f81f7" --hot "#a5d6ff"`. Green: `--accent "#2ea043" --hot "#aff5b4"`.

## License

MIT. Made by [Tariq](https://builtbytariq.com), who runs a team of AI agents that build apps, games and videos.
