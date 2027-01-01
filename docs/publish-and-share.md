# Publish and share your own copy

## Put your own copy on GitHub

**In the browser, no commands**

1. On GitHub, choose **New repository**. Name it `home-designer-skill`, pick Public or Private, and do not add a README.
2. Choose **uploading an existing file**, and drag in everything from this folder.
3. Commit. Hidden files such as `.gitignore` and `.github` may be skipped by drag and drop. Add them with **Add file > Create new file** if you want them.

**With git**

```bash
cd home-designer-skill
git init -b main
git add .
git status                 # read the list: no personal plans or photos
git commit -m "Home designer skill"
git remote add origin https://github.com/YOUR-NAME/home-designer-skill.git
git push -u origin main
```

**With the GitHub CLI**, after the commit: `gh repo create home-designer-skill --public --source . --push`

## Make it easy to install

1. Run `python tools/package.py` to make `download/home-designer.zip`, and commit it.
2. Optional, on GitHub: **Releases > Draft a new release**, tag `v1.0.0`, and attach `home-designer.zip`.
3. Share the link to the ZIP, the repo or the release. People download one file and upload it to Claude.

On Team and Enterprise plans, an uploaded skill can also be shared with colleagues inside Claude, if the organisation allows it. On other plans, each person uploads their own copy.

## Before every push

- [ ] `python tests/test_scripts.py --build` passes
- [ ] No address, names, meter numbers, real floor plans or photos in the change
- [ ] No keys or passwords
- [ ] The sample house is still an invented one

## Update it

Edit the files in `home-designer/`, run the tests, run `python tools/package.py`, and commit both. People who installed the old ZIP need to upload the new one.
