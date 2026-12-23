# Irish Islands Federation website

A bilingual (English and Irish) website made of plain files. No WordPress, database or login.

## Put it online with GitHub Pages
1. Create a repository on GitHub and upload everything in this folder, including `docs`.
2. Go to **Settings > Pages**. Under "Build and deployment", choose **Deploy from a branch**, then the `main` branch and the `/docs` folder.
3. Check the draft at the address GitHub gives you.
4. When the Federation approves it, add the domain in **Settings > Pages > Custom domain** and follow GitHub's DNS instructions. Tick **Enforce HTTPS** once it is available. This step replaces the old site, so save a copy of the old site first.

GitHub adds a file called `CNAME` to `docs` when you set the domain. The build clears `docs`, so once you have the domain, put a copy of `CNAME` in `src/root/`. The build copies everything in that folder into `docs`.

## Launch checklist
- [ ] Federation sign-off on content, name and address
- [ ] Fluent speaker has checked `src/content_ga.py`
- [ ] Gaps in the content log (`CONTENT-LOG.md`, kept outside this public repository) filled
- [ ] Original logo file saved over `src/assets/logo.png` (the current one is cropped, from Facebook)
- [ ] Email address and postal address confirmed
- [ ] Privacy notice reviewed by the Federation
- [ ] In `build.py`, set `DRAFT=False` and check `SITE`. This removes the "New in this draft" labels and lets search engines list the site. It also removes links to the old site's text, which stop working when the domain moves.
- [ ] Run `python3 build.py` and upload the changes

## Make changes with Claude
Give Claude this folder or repository and ask in plain words, for example:
- "Add an event: AGM on 18 September 2027 on Clare Island, in both languages."
- "Add this news post in English and Irish, dated today, under Island housing."
- "Update the email address everywhere."

Then ask it to run `python3 build.py` and check the result.

## Where things are
| Change | File |
|---|---|
| English text, news, events | `src/content_en.py` |
| Irish text, news, events | `src/content_ga.py` |
| Islands and populations | `src/islands.py` |
| News years and topics | `META` in `build.py` |
| Web address, email, Facebook link | top of `build.py` |
| Colours and layout | `src/assets/style.css` |

Do not edit `docs` by hand, because the build replaces it. Add each news post and event to both language files.

Past events move to "Past events" by themselves. Events also get an "Add to calendar" file.

Font: Figtree, SIL Open Font License (`src/fonts/LICENSE.txt`). Map outline: Natural Earth, public domain.
