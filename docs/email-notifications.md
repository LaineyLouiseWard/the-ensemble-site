# Email Notifications (new-article alerts)

Send a branded email to subscribers when a new article goes live. Built on
[Resend](https://resend.com) (already used for the submission form), free at our scale
(3,000 emails/month, 100/day).

People join the list three ways, all feeding the same Resend audience:
- **Subscribe form** on the homepage (`src/components/SubscribeForm.astro` →
  `src/pages/api/subscribe.ts`) adds them automatically.
- **Submission form:** the "Also email me when new posts go up" box adds the writer.
- **Manual:** add contacts yourself in the Resend dashboard, or with
  `scripts/add-contacts.mjs` (below).

The subscribe endpoint needs a **full-access** Resend key (`RESEND_FULL_API_KEY`) and
`RESEND_AUDIENCE_ID`. **These must be set in Vercel** (Project → Settings → Environment
Variables) for the live form to work — not just in your local `.env`.

The design lives in [`templates/newsletter-email.html`](../templates/newsletter-email.html):
the site masthead is the frame, the post cover sits inside it, then title, blurb, and a
"Read the article" button. It uses Georgia (email clients ignore web fonts) and a
table layout so it renders in Gmail/Outlook.

---

## Test it first (no domain, no audience needed)

Before any domain setup, send yourself the real email to check how it looks:

```
node scripts/send-newsletter.mjs creation-of-a-break --test you@example.com
```

This sends a single email from `onboarding@resend.dev` (Resend's sandbox sender). Two
limits to know: without a verified domain Resend **only delivers to your own Resend
account email**, and the sender address is fixed to `onboarding@resend.dev` — you can set
the *display name* ("The Ensemble Edit") but not the address (so no
`the-ensemble-site@resend.dev`; that needs a domain you own). Good enough to preview the
design; the branded address + sending to others comes after domain verification below.

## One-time setup (you do this once, in the Resend dashboard)

1. **Verify a sending domain.** Without one, Resend only delivers to *your own* address.
   The submission form and the newsletter send from `NEWSLETTER_FROM` (the form falls
   back to `hello@the-ensemble-edit.com`), so that domain must be verified under
   **Resend → Domains** (add the DNS records it shows). Free.
2. **Create an Audience** under **Resend → Audiences**, and note its ID. Newer Resend
   calls the sendable list a *Segment* — copy whichever ID the broadcast screen asks for.
3. **Add the env vars** below to `.env` (and to Vercel's project env if you ever run the
   script there). Broadcasts need a full-access key; the form's send-only
   `RESEND_API_KEY` can't create them.

```
RESEND_FULL_API_KEY=...            # full access (contacts + broadcasts)
NEWSLETTER_FROM=The Ensemble Edit <hello@your-verified-domain>
SITE_URL=https://the-ensemble-edit.com   # your live domain, no trailing slash
RESEND_SEGMENT_ID=...              # or RESEND_AUDIENCE_ID=... (whichever Resend gives you)
```

4. **Subscribers** then arrive through the forms. Add anyone else by hand or with
   `scripts/add-contacts.mjs`, always with their consent.

---

## Sending an alert for a new article

After the article PR is **merged and live** (the cover image must be deployed before the
email can show it):

```
node scripts/send-newsletter.mjs <slug>
# e.g.
node scripts/send-newsletter.mjs creation-of-a-break

# feature TWO posts in one email (first = hero with blurb+button, second = "Also new"):
node scripts/send-newsletter.mjs <slug1> <slug2>

# THREE posts, one box each (first = large box with cover, blurb and link; second and
# third = two smaller boxes, side by side on wide screens and stacked on phones):
node scripts/send-newsletter.mjs <slug1> <slug2> <slug3>

# FOUR posts (as for three, plus a slim fourth box across the bottom):
node scripts/send-newsletter.mjs <slug1> <slug2> <slug3> <slug4>

# check the layout locally without touching Resend (open the file in a browser;
# run with SITE_URL=http://localhost:4399 while `yarn dev` is running to see images):
node scripts/send-newsletter.mjs <slug> --preview /tmp/email.html
```

The script:

- reads the post's frontmatter (title, blurb, track, date, author) and the author's
  avatar, which appears as a mini icon beside the byline,
- ensures a stable cover copy exists at `public/email/<slug>.png` (creating it from the
  post cover if missing — commit & deploy that file before sending),
- in the three- and four-post emails, shows `public/email/<slug>-card.jpg` in the smaller boxes
  when that file exists, else the full cover. Crop each one by hand to 3:2, 600 px wide,
  so the boxes match (commit & deploy these too),
- fills the template and **creates the broadcast as a draft** (it never sends).

Then go to **[resend.com/broadcasts](https://resend.com/broadcasts)**, open the draft,
preview it, and click **Send** when you're ready. Because you press send yourself,
editing or re-running the script can never email anyone twice.

### Prefer no script? (manual route)

Open the HTML template, replace the `{{DOUBLE_BRACE}}` tokens by hand, paste it into a new
broadcast's **Code** editor in Resend, and send. Leave `{{{RESEND_UNSUBSCRIBE_URL}}}`
untouched — Resend fills the unsubscribe link automatically (it is required).

---

## Adding subscribers in bulk

With their consent, add addresses to the audience from the command line instead of the
dashboard:

```
node scripts/add-contacts.mjs someone@ucd.ie another@gmail.com
node scripts/add-contacts.mjs --file emails.txt   # one per line, commas fine
```

Uses `RESEND_FULL_API_KEY` + `RESEND_AUDIENCE_ID`. Duplicates are harmless (Resend
dedupes by address); invalid addresses are skipped and reported.

---

## Comment alerts to authors

When someone comments on a post, or replies to a comment, the GitHub Action
`.github/workflows/comment-alerts.yml` runs `scripts/notify-comment.mjs`, which emails
that post's authors the comment and a link back to it. Only authors listed in the
`AUTHOR_EMAILS` repo secret get alerts, so the addresses never sit in the public repo.
The secret can't be read back, so to add someone, set the whole list again:

```
gh secret set AUTHOR_EMAILS --body '{"lainey": "her@email", "anton": "his@email"}'
```

The keys are author ids (`src/content/authors/<id>.json`). The Action also needs the
`RESEND_API_KEY` repo secret (the send-only key the submission form uses).

---

## Notes

- **Unsubscribe is built in.** Resend adds and manages it via `{{{RESEND_UNSUBSCRIBE_URL}}}`.
  Never send a bulk email without it (legal requirement, and good practice).
- **Don't BCC a list from code.** It leaks addresses, has no unsubscribe, and gets flagged
  as spam. The Audience + broadcast flow avoids all of that.
- **Cover image must be a live URL.** Email can't use the site's hashed `_astro/` paths, so
  the script publishes a stable copy at `/email/<slug>.png`.
