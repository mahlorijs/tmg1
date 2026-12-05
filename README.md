# TMG Quality Services website (Flask)

HTML5, CSS3, JavaScript and Python Flask. Pages are Jinja templates; the content lives in `app.py`.

## Run it locally

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                      # http://127.0.0.1:5000
```

## Run it in production

```bash
export SECRET_KEY="a-long-random-string"
gunicorn -w 2 -b 0.0.0.0:8000 app:app
```

Optional settings for emailing enquiries (every enquiry is also saved to `instance/enquiries.jsonl`):

| Variable | Purpose |
|---|---|
| `SMTP_HOST`, `SMTP_PORT` | Mail server (port defaults to 587, STARTTLS) |
| `SMTP_USER`, `SMTP_PASSWORD` | Mail server login |
| `SMTP_FROM`, `ENQUIRY_TO` | Sender and recipient addresses |

## Where things are

- `app.py`: page routes, the stats, programmes, partners, welcome captions, form validation and enquiry storage.
- `templates/`: one template per page; `base.html` holds the header, footer, loader and floating buttons; `macros.html` holds the icons.
- `static/css/main.css`: palette, layout, animations, responsive rules and reduced-motion rules.
- `static/js/main.js`: loader, sticky header, page transitions, scroll reveals, counters, typing, magnetic buttons, ripples, flip and tilt cards, carousel, gallery filters, welcome video.
- `static/video/`: the welcome video (placeholder until TMG supplies the Sign Language recording), its poster and `welcome.vtt` captions.

## Before going live

- Replace the placeholder welcome video with the approved Sign Language recording, and update the presenter and script credits.
- Replace the social media links with TMG's real accounts (currently the platform home pages).
- Add partner logos only after TMG supplies the files and permission.
- Gallery tiles are placeholders. Add approved photos with consent before use.
- Approve the privacy notice and add the Information Officer's name and contact details.
- Enquiries are stored in a plain file. For production, store them in a database and add rate limiting on the contact form.
- Test in Safari, Firefox and on real phones and tablets.
