# MRA Shop Floor Dashboard — Self-Hosting on GitHub (free)

This folder is a ready-to-go website. Once set up, your dashboard lives at a free
web address (no PC, no Azure, no PowerShell), and **it rebuilds itself whenever you
update the workbook**.

How it works, in plain English:
- `site/` holds the dashboard webpage.
- `MRA_Shop_Board_v6_9_7.xlsx` is your workbook (the data).
- A free GitHub "robot" reads the workbook and refreshes the dashboard's data automatically.

---

## ONE-TIME SETUP (about 10 minutes)

### 1. Make a free GitHub account
Go to **https://github.com** → **Sign up**. It's free. Verify your email.

### 2. Create a new repository ("repo" = a project folder in the cloud)
- Click the **+** (top-right) → **New repository**.
- **Repository name:** `mra-shop-dashboard`
- Set it to **Public**  *(required for free hosting — see Privacy note below)*.
- Leave everything else as-is → click **Create repository**.

### 3. Upload these files
On the new repo page, click **“uploading an existing file”** (or **Add file → Upload files**).
- Open this `github` folder on your PC.
- Select **everything inside it** (the `site` folder, `build_data.py`, the `.xlsx`,
  and the `.github` folder) and **drag it all** onto the GitHub upload box.
  - If the `.github` folder won't drag, see **“If the robot file won't upload”** below.
- At the bottom, click **Commit changes**.

### 4. Turn on the website
- In the repo, click **Settings** (top menu) → **Pages** (left menu).
- Under **Build and deployment → Source**, choose **GitHub Actions**.
  *(That's it — no other Pages settings needed.)*

### 5. Wait for the green check ✓
- Click the **Actions** tab. You'll see "Build & deploy MRA dashboard" running.
- When it finishes (green check, ~1–2 min), your dashboard is live at:

      https://YOUR-USERNAME.github.io/mra-shop-dashboard/

  Put that address on the shop TV / bookmark it on your phone. Done!

---

## UPDATING THE DATA LATER

Whenever you change jobs, tasks, or projects:

1. Edit the workbook in Excel as you normally do, and **save** it.
2. Go to your GitHub repo → click the file **`MRA_Shop_Board_v6_9_7.xlsx`** →
   click the **pencil/Upload** (or **Add file → Upload files**) and drop in the new
   saved copy → **Commit changes**.
3. The robot rebuilds the dashboard automatically (~1 minute). Refresh the dashboard.

> The dashboard page also auto-refreshes every 30 seconds, so the TV updates on its own
> once the rebuild finishes. No need to touch the TV.

*(Later we can automate step 2 so editing in OneDrive updates the site with zero clicks —
ask when you're ready.)*

---

## OPTIONAL TOUCHES
- **Logo:** add your logo as `site/logo.png` (upload it into the `site` folder). It shows
  in the header automatically. No logo = the red “MRA” wordmark.
- **Brand color:** in `site/index.html`, near the top, change `--brand:#e11d2a;` to your
  exact MRA red.

## PRIVACY NOTE
A free GitHub site requires a **Public** repo, which means the workbook file and the
dashboard data are publicly viewable by anyone with the link — the same data already shows
on the dashboard itself. If you need it private, options are a paid GitHub plan or a
two-repo setup; just ask and I'll set it up.

## IF THE ROBOT FILE WON'T UPLOAD (the `.github` folder)
Some browsers skip folders that start with a dot. If so:
1. In the repo, click **Add file → Create new file**.
2. In the name box, type exactly:  `.github/workflows/build.yml`
3. Open `build.yml` from this folder in Notepad, copy everything, paste it in, **Commit**.

## TROUBLESHOOTING
- **Actions tab shows a red X:** click it to see the error. Most often it's the workbook
  name — it must be exactly `MRA_Shop_Board_v6_9_7.xlsx`. (If you rename the workbook,
  also update the name at the top of `build_data.py`.)
- **Site shows old data:** make sure the latest workbook was committed and the Actions run
  finished green, then hard-refresh the page (Ctrl+F5).
