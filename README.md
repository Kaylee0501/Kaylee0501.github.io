# Xintong Li

Source for [kaylee0501.github.io](https://kaylee0501.github.io/).

## Files

| Path | Content |
| --- | --- |
| `content/profile.yaml` | Bio, research interests, contact details, and job search note |
| `content/news.yaml` | News |
| `content/publications.yaml` | Full publication list, including homepage summaries |
| `content/site.yaml` | Homepage publication selection, section order, and navigation |
| `content/experience.yaml` | Research experience |
| `content/honors.yaml`, `content/service.yaml`, `content/personal.yaml` | Other page content |
| `assets/images/`, `assets/documents/` | Portrait, publication figures, and CV |
| `assets/css/site.css` | Styling |
| `templates/` | Page layouts |
| `scripts/` | Build and preview scripts |

## Build

```bash
python3 -m pip install -r requirements.txt
python3 scripts/manage.py check
python3 scripts/manage.py build
```

The generated site is in `_site/`. Pushes to `master` are published through `.github/workflows/pages.yml`.
