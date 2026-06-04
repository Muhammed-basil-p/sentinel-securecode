# Push to GitHub (one-time)

Your code is committed locally. Complete these steps once to publish:

## Step 1 — Log in to GitHub CLI

Open PowerShell and run:

```powershell
gh auth login
```

Choose:

- **GitHub.com**
- **HTTPS**
- **Login with a web browser** (easiest)
- Paste the one-time code when prompted

## Step 2 — Create repo and push

```powershell
cd "c:\Users\muham\.cursor\projects\C-Users-muham-AppData-Local-Temp-1484e0c6-280e-4726-ba34-7c69d780f7e2\sentinel-securecode"

gh repo create sentinel-securecode --public `
  --description "Source code security analyzer with scoring and SQLi remediation" `
  --source . --remote origin --push
```

If the repo already exists on GitHub:

```powershell
git push -u origin main
```

## Step 3 — Verify

Open: **https://github.com/Muhammed-basil-p/sentinel-securecode**

---

### Alternative (no GitHub CLI)

1. Create repo at https://github.com/new — name: `sentinel-securecode`, Public, no README.
2. Run:

```powershell
cd "c:\Users\muham\.cursor\projects\C-Users-muham-AppData-Local-Temp-1484e0c6-280e-4726-ba34-7c69d780f7e2\sentinel-securecode"
git push -u origin main
```

Sign in when Git Credential Manager prompts you.
