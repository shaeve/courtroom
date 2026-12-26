# Putting the site online, step by step

This takes about 30 minutes and costs nothing. You do these steps yourself, because they need your accounts and your keys. Buttons on other companies' pages may have slightly different names by the time you read this.

**Before you start**
- You must be 18 or older. OpenRouter requires this of the account holder.
- Test the debates first: run a few on topics you know, and read the sources. See the [accuracy test](ACCURACY_TEST.md).
- Work on the branch `main`: it holds the website, and it is the one you push.
- The commands below run in the project folder with its Python environment switched on:
  ```powershell
  .venv\Scripts\activate
  ```
- Never put a key in a file that goes to GitHub, in a chat or in a screenshot. `.env` stays on your computer; git ignores it.

## 1. Put the code on GitHub
1. On github.com, create a new repository named `courtroom`. Private is fine. Add nothing to it: no README, no licence.
2. In a terminal in the project folder, run these, with your own user name:
   ```powershell
   git remote add origin https://github.com/YOUR-NAME/courtroom.git
   ```
   ```powershell
   git push -u origin main
   ```
3. On GitHub, open **Actions**. The run called "tests" must turn green, which takes a few minutes.

Your GitHub name and the project's whole history become visible to everyone who can see the repository.

## 2. Make the database at Neon
1. Create a free account at neon.com and a project. Choose the region **Singapore** if it is offered, because the site runs there.
2. Press **Connect**. Switch **connection pooling off**, and choose the plain connection string.
3. Copy the text that starts with `postgresql://`, without `psql` or quotes around it. It holds a password, so treat it like a key.

## 3. Start the site at Render
1. Create a free account at render.com and connect GitHub. Give it access to this one repository only.
2. Choose **New**, then **Blueprint**, and pick the repository. Render reads `render.yaml`.
3. Render asks for four values:

| Name | Value |
|---|---|
| `OPENROUTER_API_KEY` | your key from openrouter.ai |
| `GOOGLE_API_KEY` | your key from aistudio.google.com, **with billing off** |
| `TAVILY_API_KEY` | your key from app.tavily.com |
| `DATABASE_URL` | the text from step 2 |

4. Wait until the site is "Live". The first time takes several minutes. Its address looks like `https://courtroom.onrender.com`.

If it does not start, open **Logs**. The line that begins with "The site did not start" names the setting to correct. It never shows the value.

## 4. Check it
Without any AI call:
```powershell
python -m scripts.check_site https://YOUR-SITE.onrender.com
```
Then with one real debate. It needs 34 free calls:
```powershell
python -m scripts.check_site https://YOUR-SITE.onrender.com --debate
```
Open the debate's address on your phone. Then restart the site once in Render and check that the debate is still there.

## Living with the free plan
- **It sleeps** after 15 minutes without visitors. The next visitor waits about 1 to 2 minutes. On a test machine as slow as Render's, the site itself needed 47 seconds to start.
- **About 2 full debates a day** for everybody together: OpenRouter allows 50 free calls a day, and a debate needs 34 available but uses about 14. The day starts at 5:30 am in India. Your own computer uses the same allowance.
- **Then Gemini takes over by itself**, until Google's own free limit for your key is reached. Google AI Studio shows that limit. The site does not count these calls, so keep billing off: with billing on, strangers' debates would cost you money. Google may use what visitors type to improve its products, and the site says so.
- **Buying $10 of OpenRouter credit once** raises this to a thousand calls a day. Then also add `DAILY_CALL_LIMIT` with the value `1000` under **Environment** in Render. Without it, the site stops at 50. Tavily's 1,000 free searches a month run out next, after roughly 70 to 100 debates.
- **Anyone with the address can start debates.** There is no code and no limit per person, so one visitor can use up a day's free debates. Visitors with their own AI key do not use your free calls, but they do use your Tavily searches.
- **Debates are deleted after 30 days.**

## When something is wrong

| What you see | What to do |
|---|---|
| "Free debates used up" | Wait until 5:30 am in India, or use your own AI key in Settings |
| "The site's storage isn't answering" | Open Neon. The free month may be used up, the password may have changed, or `DATABASE_URL` in Render is not the right address |
| A debate is "interrupted" | Render restarted the site. Start it again |
| The site is gone until next month | Render's free hours or traffic are used up |
| Strangers use up the free debates every day | Switch the site off, as below, or ask for a limit per visitor to be added |

## Changing things
- **A new version:** push to `main`. Render takes it only if the tests at GitHub pass. Do it when no debate is running, because an update interrupts it.
- **A new key:** in Render, open the service, then **Environment**, change the value and save. If a key may have leaked, first delete the old one at OpenRouter, Tavily or Neon.
- **Back to the previous version:** in Render, open the service's list of deploys and choose **Rollback** on the last good one. Free versions are kept for only about 7 days. A rollback also switches automatic updates off; switch them on again in **Settings** once the problem is fixed.
- **Switching the site off:** in Render, open **Settings** and suspend the service. The debates stay in Neon until you delete the project there.
- **Newer packages:** change them on your computer, run all tests, then write the exact versions again and run the tests once more. This needs `pip install uv` first:
  ```powershell
  uv pip compile requirements.txt --python-version 3.13 --python-platform x86_64-manylinux_2_28 --no-emit-package pytest --no-annotate --upgrade -o requirements.lock
  ```
