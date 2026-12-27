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

## 1. Check the code on GitHub
The code is at <https://github.com/shaeve/courtroom>. Open **Actions** there. The newest run called "tests" must be green, because only tested versions should go online.

To use your own copy, fork the repository first, and work in your fork.

## 2. Make the database at Neon
1. Create a free account at neon.com and a project. Choose the region **Singapore** if it is offered, because the site runs there.
2. Press **Connect**. Switch **connection pooling off**, and choose the plain connection string. If the address contains `-pooler`, delete that word with its dash.
3. Copy the text that starts with `postgresql://`, without `psql` or quotes around it. It holds a password, so treat it like a key.

## 3. Start the site at Railway
1. Sign up at railway.com **with GitHub**. No card is needed. Railway checks the GitHub account by itself. If your trial is called "Limited", the site cannot reach every service it needs.
2. Create a new project from a GitHub repository, and give Railway access to this one repository only. It finds the `Dockerfile` and builds the site from it. The first start fails, because the keys are still missing.
3. Open the service, then **Variables**, and add four:

| Name | Value |
|---|---|
| `OPENROUTER_API_KEY` | your key from openrouter.ai |
| `GOOGLE_API_KEY` | your key from aistudio.google.com, **with billing off** |
| `TAVILY_API_KEY` | your key from app.tavily.com |
| `DATABASE_URL` | the text from step 2 |

4. Deploy the changes and wait until the deployment is active.
5. In **Settings**, under networking, generate a domain. The address ends in `.up.railway.app`.
6. Also in **Settings**: set the healthcheck path to `/health`, and switch on **Wait for CI**, so that only versions whose tests passed go online.

If it does not start, open the logs. The line that begins with "The site did not start" names the setting to correct. It never shows the value.

**After the trial.** A new account starts with a trial: $5 once, for at most 30 days. Then the site stops. Choose the **Free** plan on Railway's plans page and deploy again. It gives $5 of use every month, without a card.

## 4. Check it
Without any AI call:
```powershell
python -m scripts.check_site https://YOUR-SITE.up.railway.app
```
Then with one real debate. It needs 34 free calls:
```powershell
python -m scripts.check_site https://YOUR-SITE.up.railway.app --debate
```
Open the debate's address on your phone. Then restart the site once in Railway and check that the debate is still there.

## Living with the free plan
- **It can sleep.** On the Free plan, Railway stops a site that has sent nothing for 5 to 10 minutes. The next visitor wakes it and has to wait.
- **$5 of use a month.** Memory costs $10 per GB a month there, and the site used at most 234 MB when measured, so about $2.50 if it never slept, plus a little for the processor. If the $5 run out, the site stops until the next month.
- **About 2 full debates a day** for everybody together: OpenRouter allows 50 free calls a day, and a debate needs 34 available but uses about 14. The day starts at 5:30 am in India. Your own computer uses the same allowance.
- **Then Gemini takes over by itself**, until Google's own free limit for your key is reached. Google AI Studio shows that limit. The site does not count these calls, so keep billing off: with billing on, strangers' debates would cost you money. Google may use what visitors type to improve its products, and the site says so.
- **Buying $10 of OpenRouter credit once** raises this to a thousand calls a day. Then also add `DAILY_CALL_LIMIT` with the value `1000` under **Variables** in Railway. Never set it higher than your real allowance. Without it, the site stops at 50. Tavily's 1,000 free searches a month run out next, after roughly 70 to 100 debates.
- **Anyone with the address can start debates.** There is no code and no limit per person, so one visitor can use up a day's free debates. Visitors with their own AI key do not use your free calls, but they do use your Tavily searches.
- **Debates are deleted after 30 days.**

## When something is wrong

| What you see | What to do |
|---|---|
| "Free trials used up" | Wait until 5:30 am in India, or use your own AI key in Settings |
| "The site's storage isn't answering" | Open Neon. The free month may be used up, the password may have changed, or `DATABASE_URL` in Railway is not the right address |
| A debate is "interrupted" | Railway restarted the site. Start it again |
| The site has stopped | The trial is over (choose the Free plan and deploy again), or the month's $5 are used up |
| Strangers use up the free debates every day | Switch the site off, as below, or ask for a limit per visitor to be added |

## Another host
- **Render** works too: `render.yaml` holds its settings. Choose **New**, then **Blueprint**, and enter the same four values. Its free sites sleep after 15 minutes without visitors.
- **Any host that takes a `Dockerfile`** can run the site. It needs the four values above, 512 MB of memory and one running copy.

## Changing things
- **A new version:** push to `main`. With **Wait for CI** on, Railway takes it only if the tests at GitHub pass. Do it when no debate is running, because an update interrupts it.
- **A new key:** in Railway, open the service, then **Variables**, change the value and deploy. If a key may have leaked, first delete the old one at OpenRouter, Tavily or Neon.
- **Back to the previous version:** in Railway, open the service's list of deployments and look for a rollback on the last good one. If there is none, undo the change with `git revert` and push.
- **Switching the site off:** in Railway, remove the active deployment, or delete the service in **Settings**. The debates stay in Neon until you delete the project there.
- **Newer packages:** change them on your computer, run all tests, then write the exact versions again and run the tests once more. This needs `pip install uv` first:
  ```powershell
  uv pip compile requirements.txt --python-version 3.13 --python-platform x86_64-manylinux_2_28 --no-emit-package pytest --no-annotate --upgrade -o requirements.lock
  ```
