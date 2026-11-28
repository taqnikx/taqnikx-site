# taqnikx.in

The website of TaqnikX and Kaagaz Banao, the free SOP and step-by-step guide maker for Chrome and Edge.
Plain HTML and CSS, hosted free on GitHub Pages. No build step is needed to publish.

## Pages

TaqnikX is the company; each product lives in its own folder.

| Address | What |
| --- | --- |
| `/` | TaqnikX company home: products, promises, about, contact |
| `/privacy/` | website privacy (taqnikx.in itself) |
| `/kaagaz-banao/` | Kaagaz Banao home: promo video, features, FAQ |
| `/kaagaz-banao/how-to-make-an-sop/` | guide article |
| `/kaagaz-banao/sop-templates/` | list of templates with filter |
| `/kaagaz-banao/sop-templates/<name>/` | one page per template |
| `/kaagaz-banao/vs-scribe-tango/` | comparison |
| `/kaagaz-banao/privacy/` | extension privacy policy (use this in the Chrome and Edge store listings) |
| `/kaagaz-banao/downloads/` | Word and PDF templates |

Also: `assets/site.css`, `assets/site.js`, `assets/img/`, `sitemap.xml`, `robots.txt`, `404.html`, `CNAME`.

**Adding the next product:** give it its own folder (`/<product-name>/`), add a card in `company_home()` in `tools/build.py`, a column in the footer, and its own privacy page.

## Changing text

All pages are made by `tools/build.py`. Change the text there (company about, templates, steps, prices, FAQ), then:

```bash
python3 tools/build.py          # pages and sitemap
python3 tools/build.py --docs   # also the Word and PDF templates (needs: pip install python-docx, and LibreOffice)
```

Commit the changed files. **Check the Scribe and Tango prices every 3–6 months** and change `CHECKED` in `tools/build.py`.

## Put it online (GitHub Pages)

1. Create a new public repository on GitHub, for example `taqnikx/taqnikx.in`, and push these files to the `main` branch.
2. In the repository: **Settings → Pages → Build and deployment → Source: Deploy from a branch**, branch `main`, folder `/ (root)`, Save.
3. On the same page, **Custom domain**: `taqnikx.in` → Save (the `CNAME` file already holds it).
4. In GoDaddy → **DNS** for taqnikx.in, add these records. **Do not touch the MX and TXT records of ImprovMX** — email keeps working.

   | Type | Name | Value |
   | --- | --- | --- |
   | A | @ | 185.199.108.153 |
   | A | @ | 185.199.109.153 |
   | A | @ | 185.199.110.153 |
   | A | @ | 185.199.111.153 |
   | AAAA | @ | 2606:50c0:8000::153 |
   | AAAA | @ | 2606:50c0:8001::153 |
   | AAAA | @ | 2606:50c0:8002::153 |
   | AAAA | @ | 2606:50c0:8003::153 |
   | CNAME | www | `<your-github-username>.github.io` |

   Delete any other **A** record on `@` (for example GoDaddy's "Parked" record) and any old **CNAME** on `www`.
5. Wait until GitHub shows the domain as checked (minutes to a few hours), then tick **Enforce HTTPS**.
6. Optional: in GitHub **Settings → Pages**, verify the domain for your account so nobody else can claim it.

## After it is live

- Chrome Web Store and Edge Partner Center: set the privacy policy URL to `https://taqnikx.in/kaagaz-banao/privacy/` and the website to `https://taqnikx.in/kaagaz-banao/`.
- Google Search Console: add `taqnikx.in` (DNS TXT record in GoDaddy) and submit `https://taqnikx.in/sitemap.xml`.
- Bing Webmaster Tools: import from Search Console.

## Privacy of the site

No analytics, no cookies. Fonts come from Google Fonts. The YouTube video loads (privacy-enhanced mode) only when someone presses play.
