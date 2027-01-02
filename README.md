# Reshma Panibhate (Ray) — Portfolio

**Live site (main branch):** https://ray021207.github.io/portfolio_v2/

A human-centered applied AI and engineering portfolio, designed around case studies, technical evidence, and personal curiosity. The approved design palette is warm ivory, forest green, sage, graphite and copper.

## Structure

- `index.html`: editorial introduction, HECOS flagship case study, selected research and automation, problem-solving approach, career journey, capabilities, Lab, recognition, photo journal and contact.
- `projects/index.html`: filterable selected case studies and links to all four original project categories.
- `projects/asu-research.html`: two studies under a single ASU role, with research limitations and privacy boundaries.
- Existing project pages: unchanged evidence and original demonstrations, styled using the shared editorial design system.
- `assets/editorial.css`: shared palette, typography, responsive layouts, focus states, reduced motion, and case-study styling.
- Existing icon artwork, approved portrait, original personal photography, original figures and résumé remain in the repository.

The HECOS metrics are based on controlled synthetic-data tests and implemented software features, not clinical efficacy or patient adoption. The Wayfair work is an Extern program case study, not an internal production deployment. No participant records or confidential study material are exposed.

## Preview and checks

```bash
python -m http.server 8000
python scripts/qa_static.py
```

Open http://localhost:8000/ in a browser. Work filters and mobile navigation use the existing vanilla JavaScript. The site does not intercept scrolling, and supports reduced motion.

The previous forest-green hero, 3D work gallery, and their original source/assets remain in Git history. Original technical and personal visuals have been preserved; the homepage now prioritizes case studies and preserves the nature aesthetic in the Lab and photo journal.

The source artifacts and their caveats remain documented under `assets/evidence/README.md`.
