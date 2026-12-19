# Architecture

Starter kit of Claude skills for a non-technical small-business owner (Hebrew, workshops / creative business).
One source tree, two delivery formats.

## Layout

```
.claude-plugin/marketplace.json        marketplace (repo root) → points to plugins/business-kit
plugins/business-kit/
  .claude-plugin/plugin.json
  skills/<skill>/SKILL.md              8 skills, each self-contained
  skills/<skill>/references/*.md       loaded on demand (progressive disclosure)
  skills/<skill>/references/_shared/   COPIES of shared/ (generated, do not edit)
  skills/website-builder/assets/site-template/   static HTML/CSS starter
  skills/website-builder/scripts/check_site.py   stdlib-only QA gate
  skills/video-editor/scripts/*.py     ffmpeg + Pillow video helpers (cut, captions, loudness)
shared/                                single source for cross-skill knowledge
scripts/sync_shared.sh                 copies shared/ into every skill
scripts/build_zips.sh                  dist/*.zip (per-skill + one plugin zip)
tests/                                 structure, sync, sanitization, template checks
```

## Why copies of shared/

On claude.ai every skill is uploaded and loaded on its own, so a skill cannot read
another skill's folder. Each skill therefore carries its own copy of the shared
files (profile schema, Hebrew writing rules, working principles). `shared/` is the
only place to edit; `sync_shared.sh` regenerates the copies and `tests/` fails if
they drift.

## Data flow between skills

`onboarding` writes the brand profile (`brand-profile.md`, schema in
`shared/profile-schema.md`). Every other skill reads it first and stops to run
onboarding if it is missing. Where the profile lives depends on the app:

| App                                          | Location                                                             |
| -------------------------------------------- | -------------------------------------------------------------------- |
| Claude Code / Cowork / Desktop with a folder | `העסק-שלי/brand-profile.md` in the working folder                    |
| claude.ai chat                               | a Project named "העסק שלי": the file is added to the Project's files |

`website-builder` writes `העסק-שלי/אתר/`; `publish-site` deploys that folder.
`personal-brand` appends a "סיפור ומותג" section to the profile; `content-creator`
reads it.
`video-editor` records how she edits in the profile and works in
`העסק-שלי/סרטונים/<name>/`; captions are drawn with Pillow (no libass needed).
