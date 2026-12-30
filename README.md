# RintaroKARASHIMA.github.io

Personal portfolio of Rintaro Karashima — https://rintarokarashima.github.io

A small, dependency-light static site generator written in Python ([build.py](build.py)):
content is kept as YAML, rendered with Jinja2 templates, and deployed to GitHub Pages by GitHub Actions.

## Structure

```
data/         Content (YAML) — profile, publications, experience, education, skills, awards, languages
templates/    Jinja2 templates — base layout, partials, and one template per page
static/       Assets copied as-is — CSS, JS, images, CV
build.py      Generator: data + templates -> _site/
.github/workflows/deploy.yml   Builds and deploys on push to main
```

## Local development

```sh
pip install -r requirements.txt
python build.py --serve     # http://localhost:8000
```

`python build.py` alone writes the site to `_site/`. All links in the output are relative,
so `_site/` can also be opened with any static file server (e.g. VS Code Live Server).

## Updating content

Edit the YAML in `data/` and push to `main`. For example, add a talk to `data/publications.yml`:

```yaml
- type: oral            # journal | preprint | oral | poster
  lang: en
  date: 2026-09-01      # used for sorting / year grouping
  date_text: Sep. 1–3, 2026
  title: "Talk title"
  venue: Conference name
  location: City, Country
  refereed: true        # optional
  links:
    url: https://example.org/
```
