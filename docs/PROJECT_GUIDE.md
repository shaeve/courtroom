# Courtroom: The Complete Project Guide

**Code:** <https://github.com/shaeve/courtroom>
**Live site:** <https://courtroom-production.up.railway.app> (section 16).

*Written 26 December 2026 and updated on 28 December 2026. The project was called DebateGraph in its first version.*

This is the full report on the project: the problem, the ideas behind it, how every part works, why it was built this way, what went wrong, what was measured, and the questions you are likely to be asked. After reading only this file, you should be able to explain any part of it.

**Three words used throughout:** visitors of the website read "trial"; the code says "debate" for the same thing. "PRO" argues for the statement and "CON" against it. A "point" is one argument with its evidence.

**How sure is each statement?** Labels show where it comes from:

| Label | Meaning |
|---|---|
| **[Ran]** | Checked by running it, or from saved results |
| **[Code]** | Read in the code |
| **[Notes]** | From the project's own records, not run again |
| **[Reconstructed]** | A reason that was worked out later |
| **[Estimate]**, **[Opinion]** | Worked out or judged, not measured |
| **[Not verified]** | Not tested |

| If you want | Read |
|---|---|
| A quick overview | Sections 1 and 2 |
| The ideas from zero | Section 3 |
| How everything fits together, with diagrams | Section 7 |
| One real example from start to finish | Section 9 |
| Results and how far to trust them | Section 10 |
| Decisions, options and trade-offs | Section 11 |
| Bug stories | Section 12 |
| To run it | Section 16 |
| Plans for more accuracy and many users | Section 19 |
| Every method with its proper name | Section 20 |
| Interview practice, for any role | Section 21 |
| The whole project described for a resume | Section 22 |
| A demo | Section 23 |
| Answers to the "Test yourself" questions | Section 25 |

**Where the numbers come from:** the code, the automatic tests, `evaluation/` and the documents listed in section 24.4. Where something was not measured, this guide says so. Dates and times are from the project's private work history; the public repository starts with one combined commit.

## Table of contents

- [1. Summary](#1-summary)
   - [1.1 Read this first](#11-read-this-first)
   - [1.2 What happens in each step](#12-what-happens-in-each-step)
   - [1.3 Main results](#13-main-results)
   - [1.4 The 30-second version](#14-the-30-second-version)
   - [1.5 The 2-minute version](#15-the-2-minute-version)
- [2. Problem statement](#2-problem-statement)
   - [The problem](#the-problem)
   - [Who has this problem](#who-has-this-problem)
   - [Objectives](#objectives)
   - [Scope](#scope)
- [3. Basics, from zero](#3-basics-from-zero)
   - [Large language model (LLM)](#large-language-model-llm)
   - [Prompt](#prompt)
   - [RAG and agentic RAG](#rag-and-agentic-rag)
   - [Tool calling](#tool-calling)
   - [Agent and ReAct](#agent-and-react)
   - [Workflow or agent?](#workflow-or-agent)
   - [LangChain and LangGraph](#langchain-and-langgraph)
   - [Structured output](#structured-output)
   - [LLM as a judge](#llm-as-a-judge)
   - [Security words](#security-words)
   - [Rate limits](#rate-limits)
   - [The maths](#the-maths)
- [4. Models and algorithms](#4-models-and-algorithms)
   - [4.1 Which models do what](#41-which-models-do-what)
   - [4.2 Why these models](#42-why-these-models)
   - [4.3 The two models compared](#43-the-two-models-compared)
   - [4.4 The algorithms](#44-the-algorithms)
   - [4.5 Why two sides and a judge](#45-why-two-sides-and-a-judge)
- [5. Data](#5-data)
   - [5.1 What data is used](#51-what-data-is-used)
   - [5.2 The ten test claims (evaluation/claims.json)](#52-the-ten-test-claims-evaluationclaimsjson)
   - [5.3 Cleaning](#53-cleaning)
   - [5.4 Problems that remain](#54-problems-that-remain)
   - [5.5 Splits and data leakage](#55-splits-and-data-leakage)
- [6. Training and fine-tuning](#6-training-and-fine-tuning)
   - [6.1 What was done instead](#61-what-was-done-instead)
   - [6.2 Two prompt changes](#62-two-prompt-changes)
   - [6.3 When would fine-tuning help?](#63-when-would-fine-tuning-help)
- [7. Architecture](#7-architecture)
   - [7.1 The big picture](#71-the-big-picture)
   - [7.2 The ten steps](#72-the-ten-steps)
   - [7.3 Inside one research step](#73-inside-one-research-step)
   - [7.4 What happens when you press "Start" on the website](#74-what-happens-when-you-press-start-on-the-website)
   - [7.5 Which file uses which](#75-which-file-uses-which)
   - [7.6 When something fails](#76-when-something-fails)
- [8. Code walkthrough](#8-code-walkthrough)
   - [8.1 The engine (debate/)](#81-the-engine-debate)
   - [8.2 The website (web/)](#82-the-website-web)
   - [8.3 Other files](#83-other-files)
   - [8.4 The parts interviewers may ask about](#84-the-parts-interviewers-may-ask-about)
   - [8.5 Every file in detail](#85-every-file-in-detail)
- [9. One real trial, step by step](#9-one-real-trial-step-by-step)
   - [Step 1: frame (done at 5.6 s)](#step-1-frame-done-at-56-s)
   - [Step 2: fact-check (8.6 s)](#step-2-fact-check-86-s)
   - [Step 3: research (8.6 to 65.3 s)](#step-3-research-86-to-653-s)
   - [Step 4: source check](#step-4-source-check)
   - [Step 5: rebuttals (68.3 s and 70.0 s)](#step-5-rebuttals-683-s-and-700-s)
   - [Step 6: gate (70.0 s)](#step-6-gate-700-s)
   - [Step 7: judge (73.3 s)](#step-7-judge-733-s)
   - [Step 8: recount by code](#step-8-recount-by-code)
   - [What to say about this example](#what-to-say-about-this-example)
- [10. Evaluation](#10-evaluation)
   - [10.1 What is measured, and what isn't](#101-what-is-measured-and-what-isnt)
   - [10.2 The ten results](#102-the-ten-results-ran)
   - [10.3 Metric 1: share of right verdicts](#103-metric-1-share-of-right-verdicts)
   - [10.4 Metric 2: recall for each kind](#104-metric-2-recall-for-each-kind)
   - [10.5 Metric 3: baselines](#105-metric-3-baselines)
   - [10.6 Metric 4: calibration](#106-metric-4-calibration)
   - [10.7 Metric 5: sources](#107-metric-5-sources)
   - [10.8 Metric 6: calls and time](#108-metric-6-calls-and-time)
   - [10.9 What this test can't show](#109-what-this-test-cant-show)
   - [10.10 How to read one verdict](#1010-how-to-read-one-verdict)
- [11. Design decisions and trade-offs](#11-design-decisions-and-trade-offs)
   - [11.1 Big decisions](#111-big-decisions)
   - [11.2 Smaller decisions](#112-smaller-decisions)
   - [11.3 What we gained and paid](#113-what-we-gained-and-paid)
- [12. Challenges and bugs](#12-challenges-and-bugs)
   - [12.1 The four main challenges](#121-the-four-main-challenges)
   - [12.2 Eight bugs to know well](#122-eight-bugs-to-know-well-notes)
   - [12.3 The other bugs in short](#123-the-other-bugs-in-short)
   - [12.4 The other bugs, step by step](#124-the-other-bugs-step-by-step)
- [13. How it improved](#13-how-it-improved)
   - [13.1 Timeline](#131-timeline-ran)
   - [13.2 Before and after](#132-before-and-after)
   - [13.3 Number of tests](#133-number-of-tests)
- [14. Testing](#14-testing)
   - [14.1 How to test a program with an AI inside](#141-how-to-test-a-program-with-an-ai-inside)
   - [14.2 What is tested](#142-what-is-tested-ran)
   - [14.3 Three tests to describe in an interview](#143-three-tests-to-describe-in-an-interview)
   - [14.4 What runs on GitHub](#144-what-runs-on-github)
   - [14.5 What is not covered](#145-what-is-not-covered)
   - [14.6 Run the tests](#146-run-the-tests)
- [15. Frontend and design](#15-frontend-and-design)
   - [15.1 The pages](#151-the-pages)
   - [15.2 Why it looks like this](#152-why-it-looks-like-this)
   - [15.3 How the pages work](#153-how-the-pages-work-code)
   - [15.4 Guide for a first-time user](#154-guide-for-a-first-time-user)
- [16. Setup and deployment](#16-setup-and-deployment)
   - [16.1 Run it on your computer](#161-run-it-on-your-computer)
   - [16.2 Settings](#162-settings)
   - [16.3 How it gets online](#163-how-it-gets-online)
   - [16.4 Limits of free hosting](#164-limits-of-free-hosting-notes)
   - [16.5 Common problems](#165-common-problems)
- [17. Security, privacy, ethics and licences](#17-security-privacy-ethics-and-licences)
   - [17.1 Dangers and protection](#171-dangers-and-protection)
   - [17.2 What happens to a visitor's own key](#172-what-happens-to-a-visitors-own-key)
   - [17.3 Privacy](#173-privacy)
   - [17.4 Ethics](#174-ethics)
   - [17.5 Licences](#175-licences)
- [18. Advantages, limitations and risks](#18-advantages-limitations-and-risks)
   - [18.1 Advantages](#181-advantages)
   - [18.2 Limitations](#182-limitations)
   - [18.3 Risks](#183-risks-opinion)
- [19. Future scope](#19-future-scope)
   - [19.1 Short answer to say aloud](#191-short-answer-to-say-aloud)
   - [19.2 Better accuracy, in order](#192-better-accuracy-in-order)
   - [19.3 Better data](#193-better-data)
   - [19.4 Faster](#194-faster)
   - [19.5 Many users at once](#195-many-users-at-once)
   - [19.6 Running it for real users](#196-running-it-for-real-users)
   - [19.7 What to do first](#197-what-to-do-first)
   - [19.8 New features people might want](#198-new-features-people-might-want)
- [20. Methods glossary](#20-methods-glossary)
   - [20.1 Agents](#201-agents)
   - [20.2 Sources and judging](#202-sources-and-judging)
   - [20.3 Software and safety](#203-software-and-safety)
   - [20.4 Evaluation](#204-evaluation)
   - [20.5 What not to say](#205-what-not-to-say)
- [21. Interview questions](#21-interview-questions)
   - [The project](#the-project)
   - [AI and machine learning basics](#ai-and-machine-learning-basics)
   - [Agents and LangGraph](#agents-and-langgraph)
   - [Sources and safety](#sources-and-safety)
   - [Evaluation](#evaluation)
   - [Engineering in general](#engineering-in-general)
   - [Backend and database](#backend-and-database)
   - [Frontend](#frontend)
   - [Hosting and DevOps](#hosting-and-devops)
   - [Testing and quality](#testing-and-quality)
   - [Data and analysis](#data-and-analysis)
   - [Teamwork and product](#teamwork-and-product)
   - [What went wrong](#what-went-wrong)
   - [Scaling and next steps](#scaling-and-next-steps)
   - [Difficult follow-ups](#difficult-follow-ups)
- [22. Resume: the full project description](#22-resume-the-full-project-description)
   - [22.1 Basic facts](#221-basic-facts)
   - [22.2 Resume entries, ready to copy](#222-resume-entries-ready-to-copy)
   - [22.3 Descriptions in three lengths](#223-descriptions-in-three-lengths)
   - [22.4 Every feature](#224-every-feature)
   - [22.5 Every tool](#225-every-tool)
   - [22.6 Every skill and method](#226-every-skill-and-method)
   - [22.7 Numbers you can use](#227-numbers-you-can-use)
   - [22.8 Resume lines by topic](#228-resume-lines-by-topic)
   - [22.9 Explain the difficult words](#229-explain-the-difficult-words)
   - [22.10 Example: how to tailor it](#2210-example-how-to-tailor-it)
   - [22.11 GitHub About text](#2211-github-about-text)
- [23. Demo script (3 to 5 minutes)](#23-demo-script-3-to-5-minutes)
- [24. Glossary and references](#24-glossary-and-references)
   - [24.1 Glossary](#241-glossary)
   - [24.2 Papers](#242-papers)
   - [24.3 Models and tools](#243-models-and-tools)
   - [24.4 Other documents in this repository](#244-other-documents-in-this-repository)
- [25. Answers to "Test yourself"](#25-answers-to-test-yourself)
- [26. What is not verified yet](#26-what-is-not-verified-yet)

---

## 1. Summary

### 1.1 Read this first

Courtroom is a website and command-line tool. You give it a claim, a decision or a question. Two AI researchers argue opposite sides with evidence from the live web, and an AI judge rules on every point.

- **Live:** https://courtroom-production.up.railway.app
- **Code:** https://github.com/shaeve/courtroom

```text
Your text
   |
 frame          moderator writes one clear statement and search queries
   |
 fact_check     only for claims: looks for published fact-checks
   |
   +--> pro_research --+
   +--> con_research --+   both work at the same time
                       |
   +--> pro_rebut -----+
   +--> con_rebut -----+   each side answers the other
                       |
 gate           another round? (the website always has one)
   |
 judge          rules on every point, then code recounts
```

The names are the real step names in `debate/graph.py`. **[Code]**

### 1.2 What happens in each step

1. **Frame:** the moderator turns your text into one statement.
2. **Fact-checks:** for a claim, code searches 12 known fact-checking and news sites.
3. **Research:** PRO and CON each choose their own searches and pages, inside fixed limits.
4. **Source check:** code drops invented links and opens cited pages that nobody read. An AI copies a passage that supports each point, and code checks that the passage is on the page word for word.
5. **Rebuttal:** each side answers the other.
6. **Verdict:** each point *stands*, is *weakened* or is *refuted*. Code adds up the rulings and warns if they disagree with the judge.

**Tools used:** Python, LangGraph, LangChain, Pydantic, FastAPI, SQLAlchemy, SQLite or Postgres, plain JavaScript, pytest and GitHub Actions. The default model is Nemotron 3.5 Super (free, through OpenRouter). Gemini 3.5 Flash Lite is the backup.

### 1.3 Main results

| Measured | Result | Label |
|---|---|---|
| Ten claims with published answers, on Gemini | 8 right, 2 unsure, 0 wrong | [Ran] |
| Same model and claims, no research | 6 right, 1 unsure, 3 wrong | [Ran] |
| Points with a supporting page, first test | 43 of 85 (51%) | [Ran] |
| Same ten claims, with the source change of 27 December | 51 of 78 (65%). Ratings: 9 right, 1 unsure, 0 wrong | [Ran] |
| Links added by that change that are weak | 2 of 13. The limit was 1 in 10, so half of the change was taken out | [Ran] |
| Supported points without the part that was taken out | 45 of 78 (58%), worked out from the same run | [Ran] |
| Automatic tests | 717 pass, or 787 with Postgres | [Ran] |
| Most AI calls in a quick trial | 28, plus 6 spare for retries | [Code] |

**How to read this:**
- Ten claims is a small test. The 95% range for "8 of 10" is about 49% to 94%.
- The tests show that the program works as written. They don't show that its verdicts are true.
- The second source test missed one target: too many of the added links were weak. So the check of uncited pages was removed on 28 December. The 65% was measured with it, and doesn't describe the current version.

### 1.4 The 30-second version

> "Courtroom is a fact-checking system I built with LangGraph. You paste a rumour, and two AI agents research opposite sides on the web. They answer each other, and a judge rules on every point. An AI picks the quotes, but my code checks that each quote is really on the page. On ten claims with published answers it got eight right, two unsure and none wrong. The same model without research got three wrong. Ten is a small test, and I say so."

### 1.5 The 2-minute version

> "If you ask one AI whether a rumour is true, you get one confident answer that is hard to check. I wanted an answer you can check.
>
> So I built it like a court. A moderator turns your text into one statement. PRO argues for it and CON argues against it. Each agent decides what to search and which pages to open. The limits on searches and AI calls are in code, because a model can ignore a prompt.
>
> The sources took the most work. My first version called a link verified if the model had only asked to open it. Now the page must really load. Then I found real links about the wrong thing: a page about eggs was used for a claim about milk. So now an AI must copy a supporting passage, and code looks for it on the page. If it isn't there, the link is removed.
>
> After the rebuttals, the judge rules on every point, and code recounts the result. The website runs three trials at once and keeps up to ten more in line.
>
> I tested ten claims with published answers. Eight were right, two unsure and none wrong. In seven of the ten, it used the page that held the published answer. So it is good at finding and weighing existing evidence. It isn't proven on brand-new rumours."

**Test yourself**
1. Which parts of the source check are done by AI, and which by code?
2. Why must you mention that seven trials used the published answer's own page?
3. What do the 717 tests prove, and what don't they prove?

## 2. Problem statement

### The problem

A rumour takes seconds to share and much longer to check. Two easy shortcuts both have a problem:

| Shortcut | Problem |
|---|---|
| Trust the first search result | It may be the rumour itself, or an advert |
| Ask one AI chat | It may be out of date, invent a source or agree with how you asked |

**Real example from the test [Ran]:** without research, the model said Rs 2,000 notes are no longer legal tender in India. The Reserve Bank of India says they are. With research, the same model got it right.

### Who has this problem

- People who get forwarded messages and want to check them before sharing.
- People making a decision who only look for reasons to say yes.
- Students and writers who need both sides with sources.

It matters because wrong beliefs about health, money or law can hurt people.

### Objectives

| Objective | What I did for it |
|---|---|
| Argue both sides fairly | Neither agent sees the other's list until both are finished |
| Let people check the facts | Supporting links show a passage from the page |
| Don't invent sources | Code decides which links count |
| Keep it free | Free models and strict call limits |
| Be honest about doubt | "Tie" and "unverifiable" are allowed answers |

### Scope

**It does:**
- Handle claims, decisions and open questions.
- Run a full trial, only the reasons for, or only the reasons against.
- Quote from your own pasted text of up to 2,000 characters, if it is a decision or question longer than 300 characters. A pasted claim is never quoted as proof of itself.
- Let you choose from five AI services.

**It does not:**
- Check pictures, audio or video.
- Open posts behind a login, such as Instagram.
- Have user accounts or a limit per visitor.
- Score how reliable a website is.
- Give medical, legal or financial advice.

**Test yourself**
1. Why is a pasted claim never quoted as support?
2. Name two things the project doesn't do, and what each means for a user.
3. Why is "unverifiable" a useful answer?

## 3. Basics, from zero

### Large language model (LLM)

An LLM is a program that learned from a huge amount of text to predict the next **token** (a word or part of a word). It turns scores into probabilities with **softmax**.

Example with the scores 2, 1 and 0:
1. Raise *e* (about 2.718) to each score: 7.39, 2.72 and 1.
2. Add them: 11.11.
3. Divide each by the total: 0.67, 0.24 and 0.09. Together they make 1.

Three facts about LLMs shaped this project:
- **Knowledge cutoff:** it doesn't know what happened after its training.
- **No memory:** it only knows what you send in each call.
- **Hallucination:** it can state something false, or invent a source, and still sound sure.

### Prompt

A **system prompt** gives the role and rules. A **user message** gives the task. All role prompts are in `debate/prompts.py`. **[Code]**

### RAG and agentic RAG

**RAG** (retrieval-augmented generation) means finding useful text first, then giving it to the model to answer from. Basic RAG searches once. Here the model chooses what to search and can do it several times, which is often called **agentic RAG**.

### Tool calling

The model can't open a website. It can only ask:
1. The model writes a request, such as `web_search("does coffee stunt growth")`.
2. My code runs the search.
3. The result goes back to the model.

There are three tools in `debate/tools.py`: `web_search`, `fetch_page` and `calculator`. Code runs every tool, so the safety checks belong there. **[Code]**

### Agent and ReAct

An **agent** is an LLM in a loop: think, use a tool, read the result, repeat. This pattern is called **ReAct** (reason and act). A loop must end, so `build_tool_agent` in `debate/agents.py` limits both the model's replies and its tool uses. In a quick trial, each researcher gets 4 replies and 8 tool uses. **[Code]**

### Workflow or agent?

| Term | Who picks the next step? |
|---|---|
| Workflow | The programmer |
| Agent | The model |
| Multi-agent system | Several agents with different roles |

Courtroom is a fixed workflow with agents inside it. That is the most accurate way to describe it in an interview.

### LangChain and LangGraph

**LangChain** gives one way to talk to many AI services. **LangGraph** describes a program as steps joined by arrows.

| Term | Meaning | Here |
|---|---|---|
| State | Data shared by all steps | `DebateState` |
| Node | One step | `judge` |
| Edge | What runs next | `gate` to `judge` |
| Fan-out and join | Start two steps, then wait for both | PRO and CON |
| Reducer | Rule for joining two writes | `add_or_reset` |
| Checkpoint | Saved progress | Lets the backup model continue a trial |

**Reducer example:** PRO writes `[A]` and CON writes `[B]` at the same time. Without a rule, LangGraph gives an error. The reducer joins them into `[A, B]`.

### Structured output

Free text such as "CON mostly wins" is hard for a program to use. **Structured output** makes the model fill in a form. The form is a **Pydantic** class, which lists the fields and allowed values. For example, a ruling must be `stands`, `weakened` or `refuted`. If the answer doesn't fit, `ask_structured` sends the error back and asks once more. **[Code]**

### LLM as a judge

This means using a model to grade text. It is quick, but it can prefer longer answers or its own style. Here it must rule on each point with a reason. Code checks that no point was missed, but it can't check that a ruling is fair.

### Security words

- **Prompt injection:** a web page tells the model "ignore your rules". Web text is marked as untrusted, and the tools can do little harm. This lowers the risk but doesn't remove it.
- **SSRF** (server-side request forgery): someone makes your server open a private address. Code refuses those addresses.
- **XSS** (cross-site scripting): outside text runs as code in a visitor's browser. The site adds it only as plain text.

### Rate limits

A free service answers **HTTP 429** when you call too often. "Busy, try again soon" and "today's allowance is used up" can both be 429. Waiting helps only with the first. `is_busy` and `is_used_up` in `debate/retry.py` tell them apart. **[Code]**

### The maths

**Weighted tally:** points = credit x weight. Credit is 1 for stands, 0.5 for weakened and 0 for refuted.

Made-up example:
- PRO: stands with weight 8, weakened with weight 6. That is 8 + 3 = **11**.
- CON: stands with weight 7, refuted with weight 9. That is 7 + 0 = **7**.
- PRO leads the count, 11 to 7.

**Confidence interval:** 8 of 10 is 80%, but ten other claims could give another result. The 95% range, about 49% to 94%, shows how unsure a test of ten is.

**Calibration:** if a judge says "90% sure" many times, it should be right about 90% of those times. Ten claims are too few to measure this well.

**Test yourself**
1. Is Courtroom a workflow or an agent? Explain in two sentences.
2. Why does `transcript` need a reducer?
3. One side has a point that stands with weight 6 and one that is weakened with weight 4. What is its score?

---

## 4. Models and algorithms

### 4.1 Which models do what

| Job | Model on the live site | Backup |
|---|---|---|
| Moderator, PRO, CON and judge | Nemotron 3.5 Super (free, through OpenRouter) | Gemini 3.5 Flash Lite (free, through Google) |
| Tests | `ScriptedModel`, a pretend model with fixed answers | None |

- One model plays every role by default. Only the instructions change.
- Each role can have its own model, for example with `DEBATE_JUDGE_MODEL`. **[Code]**
- The backup steps in when the main model is too slow, too busy or used up for the day. It continues the same trial and doesn't start again. **[Code]**

### 4.2 Why these models

**They were chosen because they worked in a short check. They were not ranked by quality.** The check (`scripts/check_model.py`) asks: can the model use tools, and can it fill in the judge's form?

| Model | Result **[Notes]** |
|---|---|
| Nemotron 3.5 Super | Used tools, filled the form, finished real trials. **Chosen** |
| GLM 5.3, Intellect 4 and Gemma 4 31B (free versions) | Overloaded on every try, so not really tested |
| Particle 1 (free version) | Filled the form, but was too busy to test its tool use |
| Gemini 3.5 Flash Lite | Passed: 4 calls in 18 seconds. **Chosen as backup** |
| Gemini 3.6 Flash | Passed, but 4 calls took 92 seconds |

### 4.3 The two models compared

| | Nemotron 3.5 Super | Gemini 3.5 Flash Lite |
|---|---|---|
| Free allowance | 50 calls a day for the account | We ran out at 500 calls in a day |
| Time for a quick trial **[Notes]** | 199 to 288 s | 24 to 119 s |
| Ten-claim test | **Not taken** | 8 of 10 right |

**Weak point to know:** the accuracy result belongs to Gemini, but the live site tries Nemotron first. Never say "the site is 80% accurate".

**Alternatives**

| Option | Good | Bad |
|---|---|---|
| Paid model for everything | Probably reasons better | Costs money for every visitor |
| Paid model only as judge | Only 1 to 4 calls a trial | Still costs money, and not measured |
| Small model on my own computer | Private, no daily limit | Needs a strong graphics card |
| **Free hosted models (chosen)** | Nobody has to pay | Daily limits, and often busy |

### 4.4 The algorithms

#### A. Research agent with a budget (`build_tool_agent`)

**What it does:** runs the ReAct loop from section 3, with hard limits. **[Code]**

| Depth | Replies for each side | Tool uses | Of those, searches at most |
|---|---|---|---|
| quick (used by the website) | 4 | 8 | 4 |
| standard | 10 | 16 | 8 |
| deep | 24 | 30 | 15 |

- **Why only half may be searches:** in the first real trial, the agent used every tool on searching and opened no page.
- **Strength:** it always stops and always gives an answer.
- **Weakness:** it may stop just before finding something useful.
- **Alternative:** LangChain's ready-made agent. It needs less code, but these limits would be harder to control.

#### B. Was the page really opened? (`verify_sources`)

Example run on 27 December, where a point names three addresses: **[Ran]**

| Address | What the tools did | Result |
|---|---|---|
| `https://a.org/x/` | Opened it | Counts as read |
| `https://b.org` | Only saw it in search results | "Search only" |
| `https://made-up.org` | Never met it | Dropped |

Then the program tries to open up to four "search only" pages for each side, in at most 20 seconds and with no AI call (`open_cited` in `debate/sources.py`). **[Code]**

**Weakness:** an opened page can still be about the wrong thing. Algorithm C deals with that.

#### C. Does the page support the point? (`check_links`, `find_passage`, `apply_checks`)

1. The moderator model gets the points and up to eight of the pages they cite.
2. It copies a passage of 5 to 40 words and calls it *direct*, *related* or *none*.
3. Code looks for the same words in the same order on the page.
4. Code shows the whole sentence, because half a sentence can say the opposite.

Example run on 27 December. The page says: "It is not true that drinking coffee stunts growth in children." **[Ran]**

| The model copies | Code answers |
|---|---|
| "drinking coffee stunts growth in children" | Found. It shows the full text with "It is not true that..." |
| "drinking coffee **slows** growth in children" | Not found, one word is different |
| "coffee stunts" | Refused, too short |

| Result | The link |
|---|---|
| Direct, and found | Kept as "Supports this" |
| Related, and found | Listed apart as "Related page" |
| None, or not found | Removed |
| The check itself failed | Kept as "Page read, not checked" |

- **Strength:** a made-up quote can't pass.
- **Weakness:** an AI still decides whether the passage *fits*. Of the 13 links added by the change of 27 December, two were weak. At first the check also looked at pages a point did not cite. That part was removed on 28 December, because the limit for weak links was set before the test.
- **Alternatives:** fuzzy matching allows small differences, but then "is" and "is not" look almost the same. An NLI model (natural language inference, trained to tell whether one text supports another) would be a second model to host.

#### D. Quotes from pasted text (`own_quotes`)

If you paste a decision or question of more than 300 characters, points can quote your text. A quote proves what your text says, not that it is true. A pasted claim is never quoted, so a rumour can't support itself. **[Code]**

#### E. Recount (`compute_tally`)

Section 3 has this example. The code gives PRO 11, CON 7, majority PRO. **[Ran]**

The tie rule is: difference / total below 5%.
- 11 against 7: 4 / 18 = 22%, so PRO leads.
- 10 against 10.5: 0.5 / 20.5 = 2.4%, so it is a tie.

**Weakness:** it uses the judge's own rulings, so it checks the adding up and not the truth. The values 1, 0.5, 0 and 5% were chosen by hand and not tuned on data.

#### F. Did the judge skip a point? (`match_rulings`)

It pairs each ruling with a point by its title. If a point was skipped, the judge is asked once more. If that second call fails, the first verdict stays, with a warning. Numbered points would be simpler, and that is an idea for later.

### 4.5 Why two sides and a judge

| Design | Good | Bad |
|---|---|---|
| One model, one answer | Fast | Easily led by how you ask |
| One model writes both sides | Cheap | Both sides use the same search |
| Several models vote | Fewer random mistakes | They can share the same mistake |
| **Two agents and a judge (chosen)** | Someone always looks for the other side | More calls, and one side may defend something false |

To reduce the last problem, agents are told to rate weak evidence low and to return an empty list if they find nothing.

**Not verified:** I never tested "two agents" against "one agent with search". So I can't claim that the debate itself makes answers better. This is a likely interview question.

**Test yourself**
1. Why can't you say that the live site is 80% accurate?
2. What does `find_passage` prove, and what doesn't it prove?
3. Scores are 20 and 21. Is it a tie? Show the maths.

## 5. Data

### 5.1 What data is used

There is no training data, because nothing was trained.

| Data | Source | Size |
|---|---|---|
| Web pages | Tavily search, or DuckDuckGo without a key | First 8,000 characters of each page |
| Published fact-checks | Search limited to 12 sites | At most 2 pages, 4,000 characters each |
| Test claims | Written from published sources | 10 claims |

Whole pages aren't saved. Only links and short passages stay in the result. **[Notes]**

### 5.2 The ten test claims (`evaluation/claims.json`)

| Published answer | Claims | Examples |
|---|---|---|
| False | 4 | GST on UPI above Rs 2,000, three red ticks on WhatsApp |
| True | 4 | Rs 2,000 notes are legal tender, aspartame |
| Mixed | 2 | Canadian waiting lists, Nature's Own bread |

- **Labels:** they come from the publishers, such as Snopes, BOOM, the RBI and the WHO.
- **Licence:** the claims are in my own words and link to the source. The pages belong to their publishers.

**Scoring rule** (`score` in `scripts/score_claims.py`): **[Code]**

| Published | Right | Wrong | Unsure |
|---|---|---|---|
| False | false, mostly false | true, mostly true | mixed, unverifiable |
| True | true, mostly true | false, mostly false | mixed, unverifiable |
| Mixed | mixed | true, false | mostly true, mostly false, unverifiable |

**Simple baseline:** a program that always says "false" gets 4 right and 6 wrong. A test with only false claims would make that useless program look perfect, so the claims are balanced.

### 5.3 Cleaning

| Step | Why |
|---|---|
| Remove scripts, menus, headers, footers and buttons | They aren't the article |
| Send non-text files, such as PDFs, to a second reader | A PDF read as plain text is unreadable |
| Stop at 2 MB or 30 seconds for a page | A huge or slow page must not block a trial |
| Mark web text as untrusted | It may contain instructions for the AI |
| Make text comparable | Capitals, line breaks and "2,000" against "2000" shouldn't matter |

### 5.4 Problems that remain

- Websites aren't scored for reliability. A blog and a government page can both count.
- The date of a page isn't checked.
- The models aren't told today's date. **[Code]**
- Some sites and many PDFs refuse to open. In one trial on 27 December, 6 of the 8 extra pages failed. Tavily's page reader was switched off in that run. **[Ran]**

### 5.5 Splits and data leakage

There is no train, validation and test split, because there is no training. **Leakage** means the answer slips into the test. It can happen in three ways:

| Kind | Handled? |
|---|---|
| Changing the system or claims to fit the test | Claims and scoring rule were fixed before the first run. The script stops if the claims change |
| The system finds the published answer | **Not prevented.** It used the answer's own page for 7 of 10 claims |
| The model saw the claim during its training | Can't be ruled out. Without research it got 6 of 10 |

**Be careful here:** all ten claims have now been used again to judge the source change. If I keep improving the system on the same ten claims, they stop being a fair test. A new set of claims would be needed.

**Test yourself**
1. Why is "always say false" a useful baseline?
2. A claim's published answer is "mixed", and the system says "mostly false". Right, wrong or unsure?
3. What does using the answer's own page mean for new rumours?

## 6. Training and fine-tuning

**Nothing was trained or fine-tuned.** No model layer was changed. There are no epochs, learning rates or training hardware to report. Don't say "I trained a model" in an interview.

### 6.1 What was done instead

| What I can say | Meaning |
|---|---|
| Prompt engineering | Writing the role and rules for each agent |
| Agentic RAG | The model chooses which web evidence to fetch |
| Error analysis | Reading real outputs to find what goes wrong |
| Model selection | Choosing a model with a short practical check |

### 6.2 Two prompt changes

**1. Links were lost.** Researchers named a source but left out its address. Each version was run once: **[Notes]**

| Version | Points with the right link |
|---|---|
| First instruction | 0 of 4 |
| Added a list of the opened pages | 0 of 4 |
| Also told the model to use that list | 4 of 4 |

**Lesson:** giving the model information wasn't enough. The instruction also had to allow using it. Links still got lost sometimes, so code now asks a second time.

**2. The checker was too strict.** It called correct passages only "related". The new instruction accepts a passage that states the main claim, even if small details are missing. Two links known to be wrong were still refused. **[Notes]**

### 6.3 When would fine-tuning help?

The best place is the link check. A small model could learn from pairs of *point* and *passage*, labelled supports, related or doesn't support. It could be faster and wouldn't use the daily calls. It would need a few hundred pairs labelled by people, and those don't exist yet.

**Test yourself**
1. An interviewer asks, "Which layers did you fine-tune?" What do you say?
2. Why did the list of opened pages not help at first?
3. What data would you need to train a link checker?

---

## 7. Architecture

### 7.1 The big picture

```mermaid
flowchart LR
    V[Visitor's browser] <-->|HTTP, asks for progress| W[Web app<br/>web/app.py]
    W --> J[Job runner<br/>web/jobs.py]
    J <--> DB[(Database<br/>SQLite or Postgres)]
    J --> R[Runner<br/>debate/runner.py]
    C[Command line<br/>main.py] --> R
    R --> G[LangGraph workflow<br/>debate/graph.py]
    L[LangGraph server<br/>debate/server.py] --> G
    G --> M[AI service<br/>OpenRouter, Gemini, ...]
    G --> T[Tools<br/>debate/tools.py]
    T --> S[Tavily or DuckDuckGo search]
    T --> P[Web pages]
```

There are three ways in and one engine. The website and command line go through `runner.py`, which adds the call limit and the backup model. The LangGraph server goes straight to the graph, so it doesn't have those two protections. **[Code]**

### 7.2 The ten steps

```mermaid
flowchart TD
    S([Start]) --> F[frame]
    F -->|--review| A[approve_plan]
    F -->|claim| FC[fact_check]
    F -->|decision or open| R{mode}
    A -->|approved, claim| FC
    A -->|approved, other| R
    A -->|stopped| E
    FC --> R
    R -->|both or pros| PR[pro_research]
    R -->|both or cons| CR[con_research]
    PR -->|both| LR[lists_ready]
    CR -->|both| LR
    PR -->|pros| E([End])
    CR -->|cons| E
    LR --> PB[pro_rebut]
    LR --> CB[con_rebut]
    PB --> G[gate]
    CB --> G
    G -->|another round| LR2[both rebuttals again]
    G -->|stop| J[judge]
    J --> E
```

| Step | Input | Output | AI calls when all goes well |
|---|---|---|---|
| `frame` | Your text | Clear statement, search queries | 1 |
| `approve_plan` | The statement | Your approval (only with `--review`) | 0 |
| `fact_check` | The claim | Published fact-checks | 0 |
| `pro_research` and `con_research` | Statement, fact-checks | Up to 5 points each | 3 to 7 for each side |
| `lists_ready` | Both lists | Start signal for the rebuttals | 0 |
| `pro_rebut` and `con_rebut` | Both lists | One answer each | 1 or 2 for each side |
| `gate` | Last round | Go on or stop | 0 at the round limit, else 1 |
| `judge` | Everything | Verdict | 1 |

**Quick trial:** at most 28 calls, plus 6 spare for retries, which makes 34. **[Ran]**

### 7.3 Inside one research step

```mermaid
flowchart TD
    Q[Plan, queries, fact-checks] --> AG[Tool agent: search and read]
    AG --> D[Report in plain text]
    D --> X[List the points as a form]
    X --> V[verify_sources: was each page really opened?]
    V --> K{Pages opened, but no link?}
    K -->|yes| X2[Ask once more]
    K -->|no| O[Sort by strength, keep the top 5]
    X2 --> O
    O --> OC[open_cited: open cited pages nobody read]
    OC --> C[check_links: is there a supporting passage?]
    C --> Z[Points with checked links]
```

Writing the report and filling the form are two separate calls. This costs one more call, but the model can first think freely and then fill the form.

### 7.4 What happens when you press "Start" on the website

1. The browser sends your topic to `POST /api/debates`.
2. `web/app.py` checks its length and fields.
3. `web/jobs.py` looks for a free place and reserves 34 calls in the database.
4. A background thread runs the trial. You get a private link.
5. Each finished step is saved.
6. The page keeps asking for progress. This is called **polling**.
7. At the end, the result is saved and unused calls are given back.

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as web/app.py
    participant J as web/jobs.py
    participant D as Database
    participant G as Graph
    B->>A: POST /api/debates (topic, mode)
    A->>A: check length and fields
    A->>J: start
    J->>D: is a place free? reserve 34 calls
    J-->>B: id of the private link
    J->>G: run in a background thread
    loop every step
        G->>J: node finished
        J->>D: save the step
        B->>A: GET /api/debates/id
        A->>D: read
        A-->>B: progress
    end
    G->>J: verdict
    J->>D: save result, give back unused calls
    B->>A: GET result
```

**Why polling:** it still works if you close the tab or lose your connection. A live stream would feel smoother, but it needs more care when the connection drops.

### 7.5 Which file uses which

| File | Uses |
|---|---|
| `web/app.py` | `web/jobs.py`, `debate/model_check.py` |
| `web/jobs.py` | `web/store.py`, `debate/runner.py` |
| `debate/runner.py` | `debate/graph.py`, `debate/usage.py` |
| `debate/graph.py` | agents, support, sources, factcheck, tools, prompts, schemas |
| `debate/agents.py` | config, retry |
| `debate/tools.py`, `debate/factcheck.py` | `debate/web.py` |

The `debate` folder never uses the `web` folder. So the engine also works without the website.

### 7.6 When something fails

| Problem | What happens |
|---|---|
| A page doesn't open | The agent gets an error text and can pick another page |
| Tavily search fails | DuckDuckGo is tried |
| AI service is busy | Waits about 5 s, then 15 s, then the backup model takes over |
| A reply takes over 2 minutes | The backup repeats only the failed step |
| One side fails for good | The other side stops too, to save calls |
| Judge skips a point | It is asked once more, then a warning is shown |
| Trial passes 10 minutes | It stops with a message (website only) |
| Three trials are running | Up to 10 more wait in line |
| The host restarts | The trial is marked "interrupted" and unused calls are returned |

**Test yourself**
1. Which way in has no call limit, and why?
2. Why does the trial wait for both sides before the rebuttals?
3. What does the backup model repeat, and what does it keep?

## 8. Code walkthrough

**Size:** the engine has about 2,900 lines of Python in 22 files. The website has about 1,000 lines of Python and 770 lines of HTML, CSS and JavaScript. The tests have about 5,700 lines. **[Ran]**

### 8.1 The engine (`debate/`)

| File | What it does | Main functions |
|---|---|---|
| `config.py` | Settings, model choice, three depths | `get_llms`, `max_searches` |
| `providers.py` | Connects to five AI services | `build_model` |
| `openrouter.py` | Cuts off a reply after 120 s | `openrouter_model` |
| `speed.py` | Keeps calls under the limit per minute | `EvenlySpaced`, `PerMinute` |
| `retry.py` | Decides whether to try again | `is_busy`, `is_used_up`, `call_model` |
| `usage.py` | Counts every AI call | `CallCounter` |
| `runner.py` | Runs one trial with limit and backup | `run`, `worst_case_calls` |
| `state.py` | The data shared by all steps | `DebateState`, `add_or_reset` |
| `schemas.py` | The forms, and the recount | `match_rulings`, `compute_tally` |
| `graph.py` | The ten steps and their order | `build_graph`, `run_debate` |
| `agents.py` | The agent loop | `build_tool_agent`, `ask_structured`, `verify_sources` |
| `tools.py` | The three tools | `web_search`, `fetch_page`, `calculator` |
| `web.py` | Searches and reads pages safely | `search`, `read_page`, `validate_public_url` |
| `factcheck.py` | Finds published fact-checks | `find_fact_checks` |
| `sources.py` | Opens cited pages nobody read | `open_cited` |
| `support.py` | Looks for the passage on the page | `find_passage`, `apply_checks`, `own_quotes` |
| `prompts.py` | The text of every role | |
| `report.py` | Writes the report file | `render_markdown` |
| `errors.py` | Clear error messages, hides keys | `explain`, `hide_keys` |
| `model_check.py` | "Test connection" in Settings | `check_model` |
| `server.py` | Entry point for a LangGraph server | `debate`, `debate_review` |

(File 22 is `__init__.py`, which has 5 lines.)

### 8.2 The website (`web/`)

| File | What it does |
|---|---|
| `__main__.py` | Checks the settings and starts the site |
| `app.py` | The web addresses below |
| `jobs.py` | Runs up to three trials at once, keeps the line, stops a trial after 10 minutes |
| `store.py` | Saves trials, counts the day's calls, hides trials after 30 days |
| `limits.py` | Refuses requests over 10,000 bytes, adds security headers |
| `static/` | The pages: `index.html`, `app.js`, `render.js`, `style.css` |

| Address | Use |
|---|---|
| `POST /api/debates` | Start a trial |
| `GET /api/debates/{id}` | Progress and result |
| `GET /api/debates/{id}/report.md` | Download the report |
| `POST /api/check` | Test your own AI key |
| `GET /api/status` | Can a trial start now? |
| `GET /api/sources`, `GET /api/examples` | AI services, saved example |

### 8.3 Other files

- `main.py`: the command line. Options: `--mode`, `--depth`, `--rounds`, `--review` and `--out`.
- `scripts/check_model.py`: tries out a model.
- `scripts/score_claims.py`: runs the ten-claim test.
- `scripts/check_site.py`: checks the live site.
- `scripts/demo_site.py`: the real pages with a pretend AI.
- `scripts/make_test_report.py`: runs the tests and writes the report.
- `tests/fakes.py`: `ScriptedModel`, the pretend AI used by the tests.

### 8.4 The parts interviewers may ask about

**A. How the daily limit stays correct with two visitors**

If the code first reads "20 calls left" and then subtracts, two visitors could both read 20. This is a **race condition**: the result depends on who is faster. So `store.py` checks and subtracts in one database command:

```sql
UPDATE days SET calls = calls + 34
WHERE day = '2026-12-26' AND calls + 34 <= 50
```

The database handles one update after the other. The second visitor changes nothing and gets a clear message.

**B. Why AI keys are passed as arguments**

If a visitor's key were stored in an environment variable, another visitor's trial could use it by mistake. So each key goes only to its own client. **[Code]**

**C. Why the project does its own retries**

One client library kept trying a busy model for about an hour. **[Notes]** Every hidden try could use up the free allowance. Those hidden retries are off, and `retry.py` counts every try.

**D. The safe calculator** **[Ran]**

| Input | Result |
|---|---|
| `(1200*0.18)/12` | 18.0 |
| `9**9**9` | Refused: exponent too large |
| `__import__('os')` | Refused: unsupported expression |
| `50% + 10` | Refused: write 50/100 |

It uses Python's `ast` module, which splits a sum into its parts, and allows only arithmetic. It never uses `eval`, because `eval` could run any code.

**E. Private addresses are refused** **[Ran]**

| Address | Result |
|---|---|
| `http://127.0.0.1:8000/` | Refused: the computer itself |
| `http://169.254.169.254/...` | Refused: cloud servers keep secrets there |
| `file:///etc/passwd` | Refused: not a web address |
| `https://www.who.int/` | Allowed |

**F. Pausing with `--review`**

LangGraph saves the state and waits for you. When it continues, it runs that step **again from its first line**. So nothing before the pause may have a lasting effect. For example, sending an email there would send it twice.

**G. Most calls for each depth** **[Ran]**

| Depth | 1 round | 2 rounds | One side only |
|---|---|---|---|
| quick | 28 | 34 | 15 |
| standard | 44 | 54 | 27 |
| deep | 76 | 90 | 55 |

Six spare calls are added to each number.

**H. The tool budget, with real numbers (`run_tools`)**

A researcher at `quick` depth has 8 tool uses, at most 4 of them searches, and 4 replies. Here is what CON did in the trial of section 9:

| Reply | Asked for | What ran | Uses so far | Searches so far |
|---|---|---|---|---|
| 1 | 1 search, badly formed | 1, and it failed | 1 | 1 |
| 2 | 4 searches | 3; the fourth was refused by the search limit | 4 | 4 |
| 3 | 4 pages | 4 | 8 | 4 |
| Forced answer | Nothing more allowed | `finalize` writes the report | 8 | 4 |

Two details matter. A failed use still counts, or a broken tool could be tried for ever. And a refused request still gets an answer ("Not run: ..."), because AI services expect a reply to every tool request.

**I. Rounds and the gate**

`round` counts *finished* rounds. With a limit of 2:

| Step | `round` before | What happens |
|---|---|---|
| `lists_ready` | - | Sets 0 |
| Both rebuttals | 0 | Written as round 1 |
| `gate` | 0 | 1 finished, 1 < 2, so the model is asked: go on? |
| Both rebuttals | 1 | Round 2. Each side now sees the other's answer from round 1 |
| `gate` | 1 | 2 finished, 2 ≥ 2: stop, without asking a model |

### 8.5 Every file in detail

#### `main.py`: the command line

`main` reads the options (`--mode`, `--depth`, `--rounds`, `--review`, `--out`), runs one debate and prints the report. `_progress` prints a line for each finished step. `_ask_human` shows the framed topic when `--review` is on; you can approve, retype or abort. At the end it prints how many model calls were used, even after an error.

#### `debate/config.py`: settings

- `DEFAULT_MODEL`: the free Nemotron model.
- `DEPTHS`: the three effort levels.

| Depth | Replies per researcher | Tool uses per researcher | Tool uses per rebuttal | Points per side |
|---|---|---|---|---|
| `quick` | 4 | 8 | 1 | 5 |
| `standard` | 10 | 16 | 3 | 8 |
| `deep` | 24 | 30 | 5 | 12 |

- `max_searches(budget)`: half the budget, rounded up. The rest is kept for reading pages.
- `get_llms`: builds the main model and any special model for a role.
- `SPEEDS`: one shared speed limit for each service. OpenRouter: 18 calls a minute, a little under its limit of 20. Gemini: 14, under its free limit of 15 (`debate/speed.py`).
- `TESTED_METHODS`: remembers that the default model needs `json_schema`.

One-sided modes double the replies and tool uses, and ask for up to 15 points.

#### `debate/providers.py`: five AI services

`SOURCES` lists OpenRouter, Groq, Google Gemini, Claude and ChatGPT, each with its key setting, its address and whether it was really tested. `build_model("source:name", api_key)` creates the client.

**Why keys are passed as arguments:** if a visitor's key were put into an environment variable, two visitors could end up using each other's key. `_drop_owner_headers` also stops the owner's private headers from travelling with a visitor's request.

#### `debate/openrouter.py`: a client that cannot hang

`_TimedStream` stops a reply that takes more than 120 seconds in total. An ordinary timeout only measures the gap between two pieces, so a reply that trickles in could last forever. `_check_reply` finds errors that OpenRouter sends inside a reply marked as successful.

#### `debate/retry.py`: waiting politely

- `is_busy`: may the same request work soon? True for codes such as 429 and 503, unless the message says that the day's allowance is gone.
- `is_used_up`: is the allowance or credit gone?
- `wait_before_retry`: 5 seconds, then 15, or what the service asks for. Never more than 60, never more than two retries.
- `call_model`: every call to a model goes through here. It also checks the stop signal.

**Why own retries:** the client libraries retry silently. One library kept trying a busy model for about an hour, and each hidden try could use up the free allowance. Their retries are off, so every try is counted.

#### `debate/usage.py`: counting

`CallCounter` is told before each request leaves, so failures count too. It uses a lock because PRO and CON run at the same time. Past its limit, it raises `CallLimitReached`.

#### `debate/runner.py`: one safe run

`worst_case_calls` works out the most calls a run can need. `run` sets the limit to that number plus `SPARE_CALLS` (6) for retries, and starts the graph. If the main model is too slow, busy or used up, the backup model **goes on from the step that failed**. LangGraph saves a checkpoint after every step, so `run` builds the same graph with the other model, gives it the same checkpoints and passes `resume=True` to `run_debate`. A side that had already finished keeps its points. Both models share one call limit. There is no switch when the trial's time is up, for a wrong key, or for a visitor's own key. `RunResult.finished_by` names the backup.

`SideStop` in `retry.py` ends PRO when CON fails, or the other way round, and remembers the real error. It does not touch the website's own stop signal, so the trial can go on.

#### `debate/state.py`: the shared state

`DebateState` holds everything the nodes share. `add_or_reset` merges parallel writes. `DebateInput` lists the only three things that a caller of the hosted version may set: question, mode and rounds.

#### `debate/schemas.py`: the forms

- Forms filled by a model: `DebatePlan`, `PointList`, `LinkChecks`, `GateDecision`, `Verdict`.
- Made only by code: `Support`, `Turn`, `Tally`, and the field `unruled_points`. The code-only fields are hidden from the model with `SkipJsonSchema`, so that it cannot fill them in.
- `match_rulings` and `compute_tally`: see section 4.5.

#### `debate/graph.py`: the workflow

The main file. `build_graph` creates the agents, defines the ten nodes inside it, and connects them.

| Function | Job | Why it is written that way |
|---|---|---|
| `frame` | Makes the plan and clears old values | A server may reuse one thread for several questions |
| `approve_plan` | Calls `interrupt` | Nothing before the pause has side effects, because the node runs again from the top when it continues |
| `make_research_node(side)` | Returns the node for PRO or CON | One function for both, so that the sides are treated the same |
| `check_links` | Asks for passages, then calls `apply_checks` | The moderator does it, because the side chose its own links |
| `make_rebuttal_node(side)` | Gives both lists to one side | A side sees the other's last rebuttal only from the round before |
| `gate` | Checks the round limit first, then asks the model | The limit costs no call and cannot be talked around |
| `judge` | Asks for rulings, finds missing ones, asks again | Coverage is checked by code |
| `_check_request` | Numbers the points and pages | Marks lines in a page that look like "PAGE 2", so that one page cannot pretend to be another |
| `_stops_the_other_side` | Sets a stop signal if a side fails | Saves calls |
| `run_debate` | Streams the run and handles pauses | Used by the runner and the tests |
| `default_checkpointer` | In-memory saver with a list of allowed types | Loading unknown types from saved data can be dangerous |

#### `debate/agents.py`: the reusable agent

- `build_tool_agent`: three nodes, `agent`, `tools` and `finalize`. If the model asks for five tools with two left, two run and three get the answer "Not run: tool budget reached".
- `UNUSABLE_NUDGE`: an empty or broken reply is sent back with an explanation, and it uses up a turn, so a confused model cannot loop.
- `plain_text_history`: rewrites the conversation without tool blocks for the final answer, because some services refuse tool blocks when no tools are offered.
- `ask_structured`: asks for a form, with one more try.
- `run_agent`: reports what the tools **really did**. A request alone counts for nothing.
- `verify_sources`: the two-level link check.

#### `debate/tools.py`: the three tools

- `web_search`: 6 results with title, address and a short text.
- `fetch_page`: the first 8,000 characters of a page.
- `calculator`: reads the sum with Python's `ast` module and allows only numbers and arithmetic. It never uses `eval`, which could run any code. `%` means the remainder, so "50% + 10" is refused instead of answered wrongly. Exponents above 100 and whole numbers above 10,000 bits are refused before they are computed, and so are infinite results.
- `_untrusted`: wraps web text in markers, and removes such markers from the text itself, so that a page cannot "close" the wrapper.

Every tool returns text for the model and a separate record for the code: did it work, and which addresses did it touch? Tools never raise an error.

#### `debate/web.py`: search and reading

- `search`: Tavily first, DuckDuckGo as backup.
- `read_page`: Firecrawl if its key is set, then a plain download, then Tavily's reader.
- `validate_public_url`: allows only `http` and `https`, and only public addresses.
- `_CheckedBackend`: connects to exactly the address that was checked. This closes the DNS-rebinding gap.
- Limits: 2 MB before and after unpacking, 30 seconds for the whole page, text types only, 3 redirects, each checked again.
- `why`: errors are described in the program's own words, so that a failed page cannot send text to the model.

Pages that ask for a login (401) or payment (402) are not tried with another reader.

#### `debate/factcheck.py`: published fact-checks

`find_fact_checks` searches 12 sites, including Snopes, PolitiFact, Full Fact, AFP, Alt News, BOOM, Factly and Africa Check. It keeps one page for each site and reads the first two. Both sides and the judge get the same pages, so that neither side has an advantage.

#### `debate/sources.py`: open the pages nobody read

- `open_cited`: reads up to four pages for a side at the same time, for its strongest points first. A page that fails or is too slow changes nothing.
- `with_opened`: such a page now counts as read.
- `read_public`: refuses private addresses, like `fetch_page`.

#### `debate/support.py`: is the passage on the page?

- `_tokens`: cuts text into words with their positions.
- `find_passage`: finds the passage and returns the page's own sentence around it. A passage must have at least 5 words or 15 letters (or 8 signs in languages written without spaces), so that one common word cannot count, and at most 600 characters.
- `apply_checks`: keeps, relabels or removes each link.

#### `debate/prompts.py`, `report.py`, `errors.py`, `model_check.py`, `server.py`

- `prompts.py`: all role texts in one place, so they can be read and compared.
- `report.py`: `render_markdown` writes the downloadable report. Text from the web is escaped, so it cannot add links or pictures.
- `errors.py`: `explain` turns an error into one line; `hide_keys` replaces every key in it, also a partly hidden one. A reply that does not fit the form is never repeated, because it holds the visitor's topic.
- `model_check.py`: `check_model` tries a tool and the judge's form with at most 6 calls. "Test connection" in Settings uses it.
- `server.py`: `debate` and `debate_review`, named in `langgraph.json` for a LangGraph server.

#### `web/app.py`: the web API

| Address | What it does |
|---|---|
| `POST /api/debates` | Starts a trial |
| `GET /api/debates/{id}` | Progress, then the result |
| `GET /api/debates/{id}/report.md` | The report as a file |
| `POST /api/check` | Tests a visitor's own model and key. Usually under a minute, about 3 minutes at most; three tests at once |
| `GET /api/status` | Can a trial start now? |
| `GET /api/sources`, `GET /api/examples` | The AI services; saved examples (one real trial so far) |
| `GET /health` | For the host |
| `/`, `/d/{id}`, `/e/{id}` | The pages |

Unknown fields are refused, so a visitor cannot ask for `deep` depth. `bad_input` writes its own message, because FastAPI's standard one repeats the input, which could contain a key.

#### `web/jobs.py`: three trials at once and a line

`Jobs.start` checks that fewer than three trials run (`MAX_RUNNING`), reserves calls and starts a thread. Otherwise the trial joins the line, at most 10 (`MAX_WAITING`). `_keep_line` is one more thread that starts the next trial when a place is free. Order counts, with one exception: a trial that waits for the site's free calls lets one pass that uses a visitor's own key. A trial waits for free calls only while a running trial holds some that it may give back.

The line is only in memory, because a waiting request can hold a visitor's key. The database gets the status `waiting`, never the key. So a restart ends the line, and the page says so.

`_work` runs a trial, saves each step, sends a sign of life every 30 seconds and stops it after 10 minutes. `status` remembers its answer, so that an open page does not keep a free database awake. `backup_ready` pauses the backup for an hour after its allowance runs out.

#### `web/store.py`: the database

Two tables: `debates`, and `days`, which counts calls. `create` reserves calls in **one** SQL statement:

```sql
UPDATE days SET calls = calls + 34 WHERE day = '2026-12-26' AND calls + 34 <= 50
```

If two visitors click at the same moment, the database runs one update after the other. The second finds too few calls and changes nothing. Reading first and writing afterwards would let both through: this is a **race condition**.

`_settle` closes a trial and gives back unused calls, once only. `ours` names the trials that this copy of the site still has, so a long database failure does not end them. Trials cannot be read after 30 days, and are deleted then. A private link has 128 random bits, so it cannot be guessed.

#### `web/limits.py` and `web/__main__.py`

- `Guard` refuses requests above 10,000 bytes and adds the security headers to every reply.
- `__main__.py` checks the settings at the start, names a wrong one without showing its value, and switches LangSmith tracing off. `OpenRouterAllowance` asks OpenRouter how many free calls are left.

#### `web/static/`: the pages

`index.html` is the frame, `app.js` has the pages and the polling, `render.js` draws results, and `style.css` has the look. There is no framework and no build step. The function `el` creates every element and adds text only as text, never as HTML.

#### `scripts/` and `evaluation/`

| File | Use |
|---|---|
| `scripts/check_model.py` | Tries a model before you rely on it |
| `scripts/score_claims.py` | Runs and scores the ten claims |
| `scripts/make_test_report.py` | Runs the tests and writes `docs/TEST_REPORT.md` |
| `scripts/check_site.py` | Checks a site after it goes online |
| `scripts/demo_site.py` | The real pages with a pretend AI |
| `evaluation/claims.json` | The claims and their published answers |
| `evaluation/results/` | One file for each scored trial, with its full report |
| `evaluation/example_trial.json` | Every step of the trial in the next section |

#### `tests/`

`fakes.py` holds `ScriptedModel`, a pretend chat model that makes real tool calls and fills real forms. So the tests run the real graph without a network or a key. Section 14 has the details.

**Test yourself**
1. Why is "read, then subtract" wrong for the daily limit?
2. Why does the calculator not use `eval`?
3. Which file would you open if a trial used too many calls?

## 9. One real trial, step by step

**Topic:** "Drinking coffee stunts your growth". It ran on 26 December 2026 with Gemini 3.5 Flash Lite.
**Cost:** 73.3 seconds and 17 AI calls. All numbers come from `evaluation/example_trial.json`. **[Ran]**

This trial is older than today's version, so `open_cited` wasn't part of it.

### Step 1: frame (done at 5.6 s)

- **Kind:** claim
- **Statement:** "Drinking coffee stunts growth in children and adolescents."
- **One PRO query:** "does coffee inhibit calcium absorption in adolescents"
- **One CON query:** "origin of the myth that coffee stunts growth"

### Step 2: fact-check (8.6 s)

It found one file: a draft school health document from California. It had nothing to do with coffee and height. The step didn't help, but the trial could go on.

### Step 3: research (8.6 to 65.3 s)

Both agents first used the search tool in the wrong way. They got an error, read it and tried again. This is ReAct correcting itself. It still used up one reply and one search on each side.

| | PRO | CON |
|---|---|---|
| Searches that worked | 3 | 3 |
| Pages opened | 2 | 4 |
| AI calls | 7 | 6 |
| Finished at | 27.7 s | 65.3 s |

One page for CON arrived only at 54.8 s, about 42 seconds after CON asked for it. PRO was finished long before but had to wait. Since then, a page may take at most 30 seconds.

### Step 4: source check

| PRO's point | Passage found on the page | Result |
|---|---|---|
| Caffeine slows bone growth in animals | "In young rats, caffeine at 120 to 180 mg per kilogram of body weight per day shortened the long bones..." | Direct: kept |
| Caffeine blocks calcium | "Caffeine causes only a very small drop in calcium absorption, fully offset by 1 to 2 tablespoons of milk..." | Related: not proof |

The second passage really speaks **against** PRO. Without this check, the page would have been shown as PRO's proof.

### Step 5: rebuttals (68.3 s and 70.0 s)

- **PRO:** accepted that genes matter most, but said high doses in growing children were ignored.
- **CON:** answered that the rat dose was toxic and far above normal coffee drinking.

### Step 6: gate (70.0 s)

The saved log says: "round 1: stop (max rounds 1)". No AI call was needed.

### Step 7: judge (73.3 s)

| Side | Point | Ruling | Weight | Counts |
|---|---|---|---|---|
| PRO | Bone growth in rats | weakened | 5 | 2.5 |
| PRO | Calcium | refuted | 4 | 0 |
| PRO | Coffee replaces milk | weakened | 5 | 2.5 |
| PRO | Sleep and growth hormone | weakened | 6 | 3 |
| PRO | Safety limits for children | stands | 6 | 6 |
| CON | Genes and food decide height | stands | 9 | 9 |
| CON | Long studies found no link | stands | 9 | 9 |
| CON | Calcium loss is tiny | stands | 8 | 8 |
| CON | The myth came from adverts | stands | 8 | 8 |
| CON | The real concern is sleep | stands | 7 | 7 |

### Step 8: recount by code

- PRO: 2.5 + 0 + 2.5 + 3 + 6 = **14**
- CON: 9 + 9 + 8 + 8 + 7 = **41**
- Difference: 27 / 55 = 49%, far above the 5% tie rule

Code and judge agree. **Final answer: false, 95% confidence.**

### What to say about this example

- **Good:** you can see why each point won or lost.
- **Weak:** many sources were coffee blogs or shops, which gain from saying coffee is harmless. The code doesn't rank sources by reliability.
- **Weak:** a quote being on a page doesn't make the page right.

**Test yourself**
1. Why was the calcium page not accepted as proof for PRO?
2. Work out PRO's score yourself from the table.
3. What is the biggest weakness of this trial's sources?

---

## 10. Evaluation

### 10.1 What is measured, and what isn't

| Question | Measured? |
|---|---|
| Does the program do what the code promises? | Yes, 717 tests |
| Is the verdict right on claims with a known answer? | A little: ten claims, one model |
| Does research help? | A little: the same ten claims without research |
| Do the links support their points? | A little: small samples |
| Would a second run give the same verdict? | **No** |
| Is two sides better than one agent with search? | **No** |
| How accurate is the default model, Nemotron? | **No** |
| Are decisions and open questions argued well? | **No**, they have no right answer to compare with |
| Do real users find it helpful? | **No** |

### 10.2 The ten results **[Ran]**

| # | Claim (shortened) | Published | Courtroom | Confidence | Model alone |
|---|---|---|---|---|---|
| 1 | GST on UPI above Rs 2,000 | false | false, right | 100% | right |
| 2 | Three red ticks on WhatsApp | false | false, right | 100% | right |
| 3 | Blue Cross warned of a deadly new COVID-19 variant | false | false, right | 100% | right |
| 4 | Sugar makes kids hyperactive | false | false, right | 100% | right |
| 5 | Rs 2,000 notes are legal tender | true | true, right | 100% | **wrong** |
| 6 | Cakes contain titanium dioxide | true | true, right | 95% | right |
| 7 | Fred Rogers sued the KKK and won | true | true, right | 95% | **wrong** |
| 8 | Aspartame possibly causes cancer | true | true, right | 95% | right |
| 9 | 30,000 Canadians died waiting | mixed | mostly false, unsure | 85% | unsure |
| 10 | Bread is a sponge due to additives | mixed | mostly false, unsure | 90% | **wrong** |

The scoring rule is in section 5.2.

### 10.3 Metric 1: share of right verdicts

**Formula:** right / all = 8 / 10 = **0.80**

**Why used:** it is easy to understand.
**What it hides:** which kinds of claim fail, and how much luck was involved.

**Confidence range (Wilson interval).** This gives the range of true rates that fit the result. Here p = 0.8, n = 10, and z = 1.96 for 95%.

1. z squared = 3.84
2. Centre = (0.8 + 3.84/20) / (1 + 3.84/10) = 0.992 / 1.384 = 0.717
3. Half width = 1.96 x sqrt(0.8 x 0.2/10 + 3.84/400) / 1.384 = 0.227
4. Range = 0.717 - 0.227 to 0.717 + 0.227 = **0.49 to 0.94**

So the true rate could be about half, or about 94%. With 80 right out of 100, the range would be 0.71 to 0.87.

### 10.4 Metric 2: recall for each kind

**Recall** here means: of all claims of one kind, how many were right?

| Kind | Right | Recall |
|---|---|---|
| False | 4 of 4 | 1.00 |
| True | 4 of 4 | 1.00 |
| Mixed | 0 of 2 | 0.00 |

**Average (macro recall):** (1 + 1 + 0) / 3 = **0.67**

**Why used:** the 0.80 hides that both half-true claims were missed. Two claims don't prove a weakness, but they show where to look next.

### 10.5 Metric 3: baselines

A **baseline** is a simple method to compare with.

| Method | Right |
|---|---|
| Always say "false" | 4 of 10 |
| Same model, no research | 6 of 10 |
| Courtroom | 8 of 10 |

**Is the gain real?** Courtroom was right on two claims that the model alone missed (5 and 7). It never happened the other way round. The **McNemar test** looks only at claims where the two methods differ. With two such claims, p = 0.5. This means a gap this one-sided happens by chance half the time.

**Say:** "Research looks helpful, but ten claims can't prove it."

### 10.6 Metric 4: calibration

This checks whether the judge deserves its confidence.

- Average confidence: **0.96**
- Share right: **0.80**
- Gap: **0.16**, so the judge is too sure of itself

**Brier score** = average of (confidence - result) squared. The result is 1 if right, otherwise 0.

| Claims | Each one adds | Together |
|---|---|---|
| Five right at 100% | 0 | 0 |
| Three right at 95% | 0.0025 | 0.0075 |
| One not right at 85% | 0.7225 | 0.7225 |
| One not right at 90% | 0.81 | 0.81 |

Total 1.54 / 10 = **0.154**. Zero is perfect. Always saying 50% would give 0.25.

### 10.7 Metric 5: sources

| Test | Result |
|---|---|
| Points with a supporting page, first test | 43 of 85 (51%) **[Ran]** |
| Same ten claims, with the source change | 51 of 78 (65%) **[Ran]** |
| The same run, without the part that was removed later | 45 of 78 (58%) **[Ran]** |
| Weak links among those the change added | 2 of 13 **[Ran]** |
| Kept links that clearly fit, in four earlier trials | 10 of 11 **[Notes]** |

- **Careful:** the number of supported points rose from 43 to 51, but the number of points also fell from 85 to 78. Both raise the percentage.
- An AI assistant judged whether the links fit, not a person.
- At least two of the 45 links kept in the first test don't clearly support their point. **[Notes]**

### 10.8 Metric 6: calls and time

| | Lowest | Average | Highest |
|---|---|---|---|
| AI calls | 9 | 16.1 | 19 |
| Seconds | 28 | 69.5 | 103 |

These are for the ten claims on Gemini. **[Ran]** The free allowance is counted in calls, so calls are the real cost.

### 10.9 What this test can't show

- **The answer could often be found.** The published answer's own page was used for 7 of 10 claims.
- **Two trials tested little of the agents.** In claims 1 and 3, the agents used no tools. They relied on the fact-checks that code gave them. **[Notes]**
- **Each claim ran once.** Models can answer differently each time.
- **I chose the claims for balance.** They aren't a random sample of real rumours.

### 10.10 How to read one verdict

1. Look at the rulings. Which points decided the result?
2. Open their links. Who wrote those pages?
3. Look for warnings, such as "Incomplete verdict".
4. Read 95% as "the judge is sure", not "right 95 times in 100".

**Test yourself**
1. Work out the Wilson range idea in words: why is 8 of 10 weaker than 80 of 100?
2. What does the macro recall show that 0.80 hides?
3. What does p = 0.5 mean here?

## 11. Design decisions and trade-offs

Most reasons here are **[Reconstructed]** from the code, notes and plans, because there was no decision log from the start.

### 11.1 Big decisions

**1. How to organise the agents**

| Option | Good | Bad |
|---|---|---|
| **LangGraph (chosen)** | Parallel steps, limits, saved progress | More to learn |
| Simple LangChain chain | Easy | Straight line only |
| AutoGen group chat | Quick to set up conversations | Less control over limits |
| Own Python code | No library | I must write joining and saving myself |

- **Why:** the project needed parallel steps, limits, a pause for a person and saved progress. **[Reconstructed]**
- **Given up:** simplicity.
- **Change it when:** the flow becomes a straight line.

**2. Should each side see the other's research?**

- **Chosen:** no, only the finished lists.
- **Why:** if CON reads PRO's sources first, it may argue about those and not find its own. This is called **anchoring**.
- **Given up:** both may open the same page.

**3. Which links count?**

| Option | Good | Bad |
|---|---|---|
| Trust the model | No work | It can invent links |
| Check that the page was opened | Simple | The page may be about something else |
| **Also find the passage on the page (chosen)** | A made-up quote can't pass | More calls, some good links are lost |
| A person checks | Most reliable | Too slow for a website |

- **Why:** real trials showed links that were wrong or proved nothing.

**4. How is the winner decided?**

- **Chosen:** the judge rules on every point, and code recounts.
- **Other options:** the judge just names a winner, or code only counts points.
- **Why:** you can see the reason for each point, and adding mistakes are caught.
- **Given up:** short answers. The weights are still the judge's opinion.

**5. Free or paid models?**

- **Chosen:** free by default, with a choice in Settings.
- **Why:** the project had to cost nothing, but anyone with a key should be able to use another model.
- **Given up:** speed and maybe quality.
- **Change it when:** the site has regular users or a budget.

**6. What if the free calls run out?**

| Option | Good | Bad |
|---|---|---|
| Stop until tomorrow | Simple | Site is useless after a few trials |
| **Switch to Gemini (chosen)** | Site keeps working | We can't see how many calls are left |
| Pay | Reliable | Strangers spend your money |

- **Later addition:** Gemini can also finish a trial that has already started, because a slow judge had ruined one.

**7. Login, invite code or open?**

- **Chosen:** open to everyone.
- **Why:** it should be easy to use. An invite code was built first and then removed.
- **Given up:** fairness. One person can use up the day's trials.
- **Change it when:** someone misuses it. A limit per visitor should come first.

**8. How many trials at once?**

- **Chosen:** three, then ten in line.
- **Why:** at first only one could run, and everybody else was turned away.
- **Why not more:** all trials share one limit of calls per minute, so more places would slow everyone down.

**9. What kind of website?**

| Option | Good | Bad |
|---|---|---|
| **One FastAPI app with plain pages (chosen)** | One thing to run, fits free hosting | Job handling had to be written |
| React plus LangGraph server | Live streaming ready | Two things to host |
| Streamlit | Fast to build | Less control over long jobs |

- **Given up:** ready-made live streaming.

**10. Where to host?**

- **Chosen:** Railway for the site and Neon for the database.
- **Why:** Render asked for payment. The site needs a program that keeps running, because trials take a minute or more.
- **Given up:** certainty. The free Railway trial lasts at most 30 days, and then the Free plan must be chosen.

**11. Which search?**

On five rumours, Tavily found 1 to 5 fact-checking sites for each. DuckDuckGo found none. **[Notes]** So Tavily was chosen, with DuckDuckGo as backup. **Given up:** it needs a key and has a monthly limit.

### 11.2 Smaller decisions

| Decision | Reason |
|---|---|
| Half the tools are kept for reading | An early trial only searched and opened nothing |
| Moderator checks links, not PRO or CON | A side may defend its own links |
| Exact word match | "Is" and "is not" look alike to fuzzy matching |
| Whole sentence shown | Half a sentence can mean the opposite |
| Visitor's key stays in the browser tab | The site never saves it |
| 2,000 characters for a topic | Enough for a pasted post or project description |
| Exact versions in `requirements.lock` | The host installs what was tested |

### 11.3 What we gained and paid

| Gained | Paid |
|---|---|
| Reasons you can check | Longer answers, more calls |
| Two separate views | About twice the research |
| Strict sources | Some good links are lost |
| No cost | Few trials a day, busy models |
| Hard limits | Some research is cut short |
| No login | No fairness between visitors |

**Test yourself**
1. Why might CON do worse research if it saw PRO's sources first?
2. Which decision would you change first if 1,000 people used the site?
3. Why is "it was free" an honest reason, and what did it cost?

---

## 12. Challenges and bugs

### 12.1 The four main challenges

1. **A verdict can look right with weak support.** Most of the work went into showing weak support clearly.
2. **Free AI models are unreliable.** They can be busy, slow or send broken forms.
3. **AI programs are hard to test.** The answer can change each time.
4. **Strangers can use the site.** So keys, private addresses and web text need protection.

### 12.2 Eight bugs to know well **[Notes]**

**Bug 1: a made-up link could count as verified**
- **Symptom:** none yet. It was found by reading the code before any real run.
- **Cause:** the code trusted what the model *asked* to open, even if the page didn't load.
- **Fix:** only pages that really opened count.
- **Checked:** a test with a pretend model that cites a made-up address.
- **Lesson:** trust what happened, not what was asked for.

**Bug 2: the first real trial opened no pages**
- **Symptom:** the verdict sounded sensible, but 0 of 10 points had a source.
- **Cause:** both agents used all their tools on searching.
- **Fix:** at most half the tools may be searches.
- **Checked:** in the next trial, 2 of 6 points had an opened page.
- **Lesson:** read the full output, not only the final answer.

**Bug 3: all links disappeared**
- **Symptom:** 0 of 10 points had a link, and the judge's confidence fell to 35%.
- **How it was investigated:** that one step was run alone, changing one thing at a time (section 6.2).
- **Cause:** the agent wrote source names without addresses.
- **Fix:** the step now gets the list of opened pages, with permission to use it. If no point has a link, code asks once more.
- **Checked:** 7 of 7 points had links in the next research run.
- **Lesson:** change one thing at a time. The first idea alone didn't work.

**Bug 4: a real link that proved nothing**
- **Symptom:** the verdict on "bananas with milk are poisonous" was right, but one linked page was about eggs.
- **Cause:** "the page was read" was treated as "the page supports the point".
- **Fix:** a supporting passage must be found on the page.
- **Checked:** two links known to be wrong were refused each time.
- **Lesson:** a source must be opened **and** fit the point.

**Bug 5: a hidden retry that lasted up to an hour**
- **Symptom:** a model check seemed to hang.
- **Cause:** the client library kept retrying without saying so.
- **Fix:** hidden retries are off. The project does at most two, and counts them.
- **Checked:** tests with a pretend AI service on the same computer.
- **Lesson:** find out what your libraries do when something fails.

**Bug 6: a slow judge ruined a whole trial**
- **Symptom:** both sides had finished, then the judge took too long and everything was lost.
- **Cause:** the backup model could only start new trials, not continue one.
- **Fix:** LangGraph saves each finished step, so the backup repeats only the failed one.
- **Checked:** `test_the_backup_finishes_a_debate_whose_judge_is_too_slow`.
- **Lesson:** save progress before the expensive last step.

**Bug 7: a tiny page could fill the memory**
- **Symptom:** in a code review, a test page of 404 bytes grew to 332 MB when unpacked. The host has 512 MB.
- **Cause:** the 2 MB limit counted the download, not the unpacked page.
- **Fix:** unpacking also stops at 2 MB, and one 30-second limit covers the whole page.
- **Checked:** `test_a_small_compressed_page_cannot_fill_the_memory`.
- **Lesson:** put the limit where the damage happens.

**Bug 8: a test that failed only sometimes (27 December)**
- **Symptom:** 1 of 720 tests failed in one of GitHub's four jobs. It passed everywhere else.
- **How it was investigated:** a 0.4-second delay was added on purpose, and the old test failed.
- **Cause:** the test gave every normal reply only 0.3 seconds. A busy machine can be slower.
- **Fix:** 1.5 seconds. The feature itself was fine.
- **Checked:** with the same delay, the new test passed. Then all four jobs passed.
- **Lesson:** this is called a **flaky test**. Find its cause, and don't just run it again.

### 12.3 The other bugs in short

| Bug | Fix | Lesson |
|---|---|---|
| Calculator froze on powers inside powers | The size is estimated before calculating | A limit must act before the work |
| Judge skipped a point and nobody noticed | Code compares rulings with points | Look for what is missing |
| A correct ruling wasn't recognised | "Title: detail" is accepted too | Models follow a format only roughly |
| Link check was too strict | The main claim is enough | Count good links lost too |
| A quote could lose "It is not true that" | The whole sentence is shown | A quote needs its context |
| A page could pretend to be another page | Fake "PAGE 2" lines are marked | Prompt injection can copy your own markers |
| A new copy of the site ended running trials | A sign of life every 30 s | During an update, two copies can run |
| An open page kept the database awake | The status answer is remembered | Small repeated requests add up |
| An old trial leaked into a new one | State is cleared at the start | Data that only grows needs a reset |
| Errors could show keys | `hide_keys` cleans each message | Keys often leak through errors |
| The pretend model misread a prompt | Test code was fixed | The test can be wrong too |
| Users couldn't see what was judged | "Statement on trial" is shown | Show the question you really answered |
| Pages inside a form were skipped | Only buttons and choice lists are skipped | "Not empty" doesn't mean "read" |
| A finished verdict could be lost | The first verdict is kept if a second try fails | An extra step must not cost what you have |

### 12.4 The other bugs, step by step

**The calculator could freeze the program.**
*Symptom:* sums with powers inside powers never finished. *Cause:* the limit was on the exponent, not on the size of the result, so repeated powers grew without end. *Fix:* the size is estimated **before** computing (`_check_size`). *Lesson:* a limit must stop the work, not judge it afterwards.

**The judge could skip a point without anyone noticing.**
*Cause:* the recount used whatever rulings it was given. *Fix:* `match_rulings` compares rulings with points, asks once more, then shows a warning. *Lesson:* check for what is missing as well as for what is there.

**A correct ruling was not recognised.**
*Symptom:* "no ruling" for points that had one. *Cause:* the judge copied "title: detail" instead of the title. *Fix:* `_names_point` accepts that form. *Lesson:* models follow a format roughly, so be strict about meaning and relaxed about form.

**The new check was too strict.**
*Symptom:* true passages were called only "related". *Cause:* the instruction demanded every detail. *Fix:* the main claim is enough. *Lesson:* measure both kinds of mistake, wrong links kept and good links lost.

**A cut quotation could say the opposite.**
*Symptom:* found in review. A passage could start after "It is not true that". *Fix:* the page's own whole sentence is shown, also around abbreviations such as "Dr.". *Lesson:* a quotation without its context can lie.

**A page could pretend to be another page.**
*Cause:* pages are numbered for the checker, and a page could contain the line "PAGE 2". *Fix:* such lines are marked. *Lesson:* prompt injection also reaches the places where you use markers yourself.

**A second copy of the site could end a running trial.**
*Cause:* when a host updates a site, the old and new copies run together for a while. The new one marked all running trials as interrupted. *Fix:* a sign of life every 30 seconds; only a trial that is silent for 90 seconds is ended. *Lesson:* "only one copy runs" is rarely true at a host.

**An open page kept the database awake.**
*Cause:* the page asks for the status all the time, and each question reached the database. A free database is limited by the time it is awake. *Fix:* the answer is remembered until something changes. *Lesson:* small repeated requests have a price.

**An old debate leaked into a new one.**
*Cause:* on a LangGraph server, one thread can hold several questions, and an adding reducer kept the old rebuttals. *Fix:* `add_or_reset` and a reset in `frame`. *Lesson:* state that only grows needs a way to start again.

**Error messages could show keys.**
*Cause:* some libraries print the headers they send. *Fix:* `hide_keys` cleans every message. The web API writes its own message for wrong input, because the standard one repeats it. *Lesson:* keys leak through errors more easily than through code.

**A bug in the test itself.**
*Symptom:* the first test run expected 6 rulings and got 9. *Cause:* the pretend model read the prompt wrongly and counted titles twice. *Lesson:* when a test fails, the test is a suspect too.

**The visitor could not see what was judged.**
*Symptom:* found in the same review. The moderator rewrites every topic as one statement, and the verdict is about that statement, but the page showed only the topic. *Fix:* "Statement on trial" is shown while the trial runs and beside the verdict. *Lesson:* show people the question that was really answered.

**Whole pages were skipped as "forms".**
*Symptom:* found in a second review, with test pages. A page kept only its title, but counted as read. *Cause:* the reader skipped everything inside a form, and some sites put the entire page in one. A menu that was never closed did the same. *Fix:* only buttons and lists of choices are skipped, an article always ends a menu, and a page with almost no text goes to the second reader. *Lesson:* "not empty" is not the same as "read".

**A finished verdict could be thrown away.**
*Symptom:* found in the same review. The judge missed one point and was asked again. If that second call failed, the whole trial failed. *Fix:* the first verdict is kept, with its warning. The second try for forgotten links works the same way. *Lesson:* an optional improvement must never cost what you already have.

**Test yourself**
1. Tell bug 4 in 30 seconds: symptom, cause, fix, lesson.
2. How was it shown that bug 8 was in the test and not in the feature?
3. Which bug shows that you must read the whole output?

## 13. How it improved

### 13.1 Timeline **[Ran]**

| When | What changed |
|---|---|
| 25 Dec, 03:43 | First version: graph, three tools, command line, 23 tests |
| 25 Dec, morning | Source checks, limits and calculator fixes |
| 25 Dec, evening | First real trial, free default model |
| 25 Dec, night | Tavily search, fact-check lookup, five AI services |
| 26 Dec, early | Website, saved trials, Settings |
| 26 Dec, afternoon | Lost links fixed, ready for hosting |
| 26 Dec, evening | Open to everyone, switch to Gemini, passage check |
| 26 Dec, 22:12 | Accuracy test recorded, new name Courtroom |
| 27 Dec, 00:55 | Live site added to the docs |
| 27 Dec, daytime | Longer texts, quotes, backup mid-trial, three trials at once |
| 27 Dec, evening | Two code reviews fixed, more points with a source |

**Something to be ready for:** this history covers four days, from 25 to 28 December. The public GitHub history starts on 26 December and has 16 commits, because it is a clean copy. An interviewer may ask how so much was built so fast. Tell the truth about how you worked and which tools helped you, and make sure you can explain every part yourself.

### 13.2 Before and after

| | First version | Now |
|---|---|---|
| Default model | Paid, never run | Free, checked in real trials |
| "Verified" link | The model asked for it | The page opened and a passage was found |
| Skipped points | Not noticed | Asked once more, then a warning |
| Search | DuckDuckGo | Tavily, with DuckDuckGo as backup |
| Cost limit | Tools only | Also AI calls for each trial and each day |
| Busy model | Trial failed | Wait, retry, backup model |
| Ways to use it | Command line | Website, command line, LangGraph server |
| Tests | 23 | 717 |
| Accuracy | Not measured | 8 of 10 on Gemini, small test |

### 13.3 Number of tests

| When | Tests |
|---|---|
| 25 Dec, 03:43 | 23 |
| 25 Dec, 11:13 | 88 |
| 25 Dec, 23:07 | 263 |
| 26 Dec, 01:21 | 367 |
| 26 Dec, 16:04 | 433 |
| 26 Dec, 22:23 | 507 |
| 27 Dec, after the waiting line | 566 |
| 27 Dec, after the first review | 634 |
| 27 Dec, after the second review | 698 |
| 27 Dec, after more points with a source | 720 |
| 28 Dec, after the check of uncited pages was removed | 717 |

More tests don't mean better verdicts. They mean that more behaviour is checked after each change.

**Test yourself**
1. What changed in the meaning of "verified"?
2. Which improvement has a measured result, and how strong is that result?
3. Someone asks, "Was this built in four days?" What is your honest answer?

## 14. Testing

### 14.1 How to test a program with an AI inside

Real AI answers change, cost calls and need the internet. So the tests replace the **model**, not the **program**.

- `ScriptedModel` in `tests/fakes.py` gives fixed answers.
- The real graph, limits and source checks run around it.
- For AI services, the real client libraries talk to a small pretend server on the same computer.

A stand-in like this is called a **test double**, or a fake.

### 14.2 What is tested **[Ran]**

There are 456 test functions in 29 files. Many run with several inputs, which makes 717 tests.

| Area | Tests |
|---|---|
| Pages and quotes that support points | 95 |
| Web API and long topics | 71 |
| Choice of AI service and key | 63 |
| Search and page reading | 60 |
| Judge, private addresses, fact-checks | 60 |
| Background trials | 49 |
| Command line and accuracy script | 48 |
| Call limit, retries, backup | 40 |
| Tool budget and OpenRouter | 40 |
| Source evidence | 36 |
| Going online | 26 |
| Saved trials and daily limit | 24 |
| Website pages | 23 |
| Model for each role, visitor safety | 23 |
| Calculator | 19 |
| LangGraph server | 16 |
| Full flow, one-sided modes, review and others | 14 |
| Form answers and model check | 10 |
| **Total** | **717** |

With a real Postgres database, the storage tests run a second time. That makes 787.

### 14.3 Three tests to describe in an interview

1. **Many starts at once:** several threads start trials at the same moment. Exactly three may get a place.
2. **The key is nowhere:** after a trial with a visitor's key, the test searches the database and log for it.
3. **Harmful text:** a topic with HTML in it must appear as plain text.

### 14.4 What runs on GitHub

This is **CI** (continuous integration): checks that run by themselves after every push.

| Job | What it checks |
|---|---|
| `tests` | All 787 tests, with Postgres |
| `install (3.12)` and `install (3.14)` | The README's install steps work on two Python versions |
| `image` | The Docker image builds, starts with 512 MB of memory and answers |

Railway waits for these jobs. On 27 December one test failed, so Railway kept the old version online. **[Ran]**

### 14.5 What is not covered

- Whether verdicts are true (see section 10).
- Clicking through the pages. This was checked by hand in a browser.
- Real calls to Groq, Claude and ChatGPT. Only pretend servers were used.
- Many real visitors at the same time.
- **Linting** (automatic checks of code style and simple mistakes). There is no lint setup.
- **Test coverage** (how much of the code the tests run). It was never measured.
- Automatic checks for packages with known security problems.

The last three are small jobs that recruiters may look for.

### 14.6 Run the tests

```powershell
python -m pytest -q
```

It needs no key and no internet. It takes about two to three minutes on this laptop, and about one to one and a half minutes on GitHub.

**Test yourself**
1. Why replace the model but not the graph?
2. What is the difference between 717 and 787?
3. Name two things the tests don't cover, and how you would add them.

---

## 15. Frontend and design

### 15.1 The pages

| Page | What it is for |
|---|---|
| **New** | Write a topic, choose the kind of trial, start |
| **Trial** | Watch the steps, then read the result |
| **Saved** | Trials started in this browser |
| **Settings** | Choose an AI service, model and key |
| **Guide** | What the labels mean and what the site can't do |

![The start page](images/website-start.png)

![The steps of a running trial](images/website-live.png)

![A result](images/website-result.png)

### 15.2 Why it looks like this

The style follows a reference picture: cream page, thin black lines, square corners, and orange and yellow blocks.

| Choice | Reason |
|---|---|
| PRO is always orange, CON always yellow | You see the side quickly |
| Sides are also named in words | Some people can't tell the colours apart |
| Verdict first, details below | Most people want the answer first |
| Passages under each point | You can check without leaving the page |
| Works in light, dark, phone and computer view | It follows the device |
| No outside fonts, scripts or trackers | More private, and safer |

### 15.3 How the pages work **[Code]**

- There are four files in `web/static/`: `index.html`, `app.js`, `render.js` and `style.css`.
- It uses plain JavaScript, with no framework such as React and no build step.
- `app.js` changes the page without a full reload.
- `render.js` draws the results. Text from outside is added only as text, never as HTML.
- While a trial runs, the page keeps asking the server for progress.
- The list under **Saved** is kept in your browser. There is no public list.

**Alternative:** React would help if the site had many more pages. For about 770 lines, plain JavaScript is easier to explain and run.

### 15.4 Guide for a first-time user

1. Open **New** and write one clear topic. For a social media post, paste its text.
2. Choose a full trial, only the pros or only the cons.
3. Press **Start the trial**. It usually takes a few minutes, and you may close the page.
4. Read the rating or the stronger case.
5. Look at each point: does it stand, is it weakened or is it refuted?
6. Check the source label:

| Label | Meaning |
|---|---|
| Supports this | The page was read, and the shown passage is on it |
| Related page | About something similar, not proof |
| Page read, not checked | Opened, but the check didn't work |
| Search result only | The page was not read |
| From the pasted text | From your own text; nobody checked if it is true |
| No supporting source | Treat it as an opinion |

**Good topic:** "Rs 2,000 notes are still legal tender in India."
**Bad topic:** "Is this true?"

**Test yourself**
1. Why are PRO and CON named in words as well as colours?
2. What is the difference between "Supports this" and "Related page"?
3. When would you choose React here?

## 16. Setup and deployment

### 16.1 Run it on your computer

You need Python 3.12 to 3.14 and a free OpenRouter key. A free Tavily key makes search much better.

Get the code:

```powershell
git clone https://github.com/shaeve/courtroom.git
```

```powershell
cd courtroom
```

Make a virtual environment (a separate place for this project's packages):

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1
```

On macOS or Linux, use `source .venv/bin/activate`.

Install the packages:

```powershell
pip install -r requirements.txt
```

Make your settings file, then write your keys in it:

```powershell
Copy-Item .env.example .env
```

Start the website and open http://127.0.0.1:8000:

```powershell
python -m web
```

Or run one trial without the website:

```powershell
python main.py "Is it true that drinking hot water cures the flu?" --depth quick --rounds 1
```

To see the pages without a key or real AI, run this and open http://127.0.0.1:8123:

```powershell
python -m scripts.demo_site
```

### 16.2 Settings

| Setting | Use | If empty |
|---|---|---|
| `OPENROUTER_API_KEY` | Key for the default model | The default model can't run |
| `TAVILY_API_KEY` | Better search | DuckDuckGo |
| `GOOGLE_API_KEY` | Key for Gemini | Gemini can't run |
| `GROQ_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` | Other AI services | Not available |
| `FIRECRAWL_API_KEY` | Extra page reader, never tried for real | Plain download |
| `DEBATE_MODEL` | Main model | Free Nemotron |
| `DEBATE_BACKUP_MODEL` | Takes over when the main model fails | No backup |
| `DEBATE_PRO_MODEL`, `DEBATE_CON_MODEL`, `DEBATE_JUDGE_MODEL`, `DEBATE_MODERATOR_MODEL` | Own model for one role | Main model |
| `DEBATE_STRUCTURED_METHOD` | How the model fills in forms | What worked in our check |
| `DEBATE_MAX_ROUNDS` | Most rebuttal rounds | 2 (the website uses 1) |
| `DEBATE_DEPTH` | Effort on a LangGraph server | `standard` |
| `DEBATE_DEBUG` | `1` shows full errors | Short errors |
| `DAILY_CALL_LIMIT` | AI calls a day on the site's key | 50 |
| `DATABASE_URL` | Where trials are saved | The file `website.db` |
| `SITE_HOSTED` | `1` refuses to start without Postgres and an AI key | Local mode |
| `HOST`, `PORT` | Address of the site | `127.0.0.1`, 8000 |

### 16.3 How it gets online

```text
push to GitHub
   |
GitHub Actions: four jobs run the tests and build the image
   |                     |
 pass                  fail
   |                     |
Railway builds and     Old version stays online
starts the new one
   |
Neon Postgres keeps the trials
```

- **Docker** packs the program with everything it needs, so it runs the same way on every computer.
- The `Dockerfile` uses a small Python 3.13 image, exact package versions, and a user without admin rights.
- It copies only the `debate` and `web` folders, so `.env` can't get in. **[Code]**
- Keys are typed into Railway's settings, not into files.
- **Health check:** `/health` tells the host that the program is running.
- **Going back:** use Railway's list of deployments, or undo the change with `git revert` and push. I haven't practised this. **[Not verified]**

### 16.4 Limits of free hosting **[Notes]**

| Limit | Effect |
|---|---|
| Railway trial: $5 once, for at most 30 days | After that, the site stops until the Free plan is chosen |
| Free plan: $5 of use a month | About $2.50 expected, an estimate from memory use |
| The site may sleep after 5 to 10 quiet minutes on the Free plan | The next visitor waits |
| 512 MB of memory | At most 234 MB was measured, before the latest changes |
| 50 free OpenRouter calls a day | About 2 full trials, then Gemini |
| 500 free Gemini calls a day | About 30 trials |
| 1,000 Tavily searches a month | About 70 to 100 trials (estimate) |

These were checked from 25 to 27 December 2026. Free plans change often.

### 16.5 Common problems

| Problem | What to do |
|---|---|
| The error names a missing key | Add it to `.env` and restart |
| The model is busy | Wait, or set a backup model |
| "Today's free trials are used up" | It resets at 5:30 am in India, or use your own key |
| Few sources | Set `TAVILY_API_KEY` |
| Broken forms | Run `python scripts/check_model.py source:model` |
| Port 8000 is in use | Set `PORT` to another number |
| Trial is "interrupted" | The program restarted, so start the trial again |

**Test yourself**
1. What stops a broken version from going online?
2. Why does the site use Neon and not a file for its data?
3. Why does the Dockerfile not copy the whole folder?

## 17. Security, privacy, ethics and licences

### 17.1 Dangers and protection

| Danger | Protection | What is still open |
|---|---|---|
| A web page gives the AI orders (prompt injection) | Web text is marked as untrusted. Tools can only search, read and calculate | It can still influence an argument |
| Opening private addresses (SSRF) | Only public addresses, checked again at every redirect | A second reader, such as Tavily, opens some pages for us |
| Outside code in a page (XSS) | Text only, plus a rule that blocks foreign scripts | None known |
| Harmful sums | Calculator without `eval` | None known |
| Leaked keys | Not saved in the database, hidden in errors | Visitors must trust the site while a trial runs |
| Very large requests | Refused over 10,000 bytes | None known |
| Huge or slow web pages | Limits of 2 MB and 30 seconds | None known |
| One visitor uses all free trials | Daily limit protects the key | **No limit per visitor** |

"None known" doesn't mean "impossible". The code had two reviews, but no professional security test.

The rule that blocks foreign scripts is called a **content security policy**. The live site sends it. **[Ran]**

**Not in place:** automatic checks for packages with known security problems, and alerts when something goes wrong.

### 17.2 What happens to a visitor's own key

1. It is kept in the browser tab, not in permanent browser storage.
2. It goes to the server with the trial request.
3. The server holds it in memory while the trial waits or runs.
4. It is never written to the database.
5. **Forget my key** in Settings deletes it from the browser.

### 17.3 Privacy

- Topics go to an AI service and to a search service. Free services may keep what they get.
- Trials can be read for 30 days by anyone who has the link.
- There are no accounts and no trackers.
- Logs hold short error messages, not topics.

**Advice for users:** don't paste names, phone numbers or private messages.

### 17.4 Ethics

- **A wrong verdict can hurt someone.** The site shows sources and doubts, and says it isn't proof.
- **It could be used against a person.** The Guide page asks people not to do that, but code doesn't stop it.
- **One side may defend something false.** Agents are told to be honest and rate weak evidence low.
- **"Judge" is only a picture.** The verdict has no legal meaning.
- **Bias:** the models, search results and list of 12 fact-checking sites can all lean one way. The prompts are in English.

### 17.5 Licences

| Part | Licence |
|---|---|
| Courtroom | MIT: others may use and change it if they keep the licence text |
| LangGraph, LangChain, Pydantic, FastAPI, SQLAlchemy, ddgs, pytest | MIT |
| uvicorn, httpx, python-dotenv | BSD 3-Clause |
| psycopg | LGPL 3.0 |
| AI models, search and web pages | Their owners' terms |

The package licences come from the project's notes and weren't checked again. **[Notes]**

**Test yourself**
1. Can prompt injection still happen here? What is the worst likely result?
2. Follow a visitor's key from browser to deletion.
3. Which security gap would you fix first, and why?

---

## 18. Advantages, limitations and risks

### 18.1 Advantages

| Advantage | What it means for a user |
|---|---|
| Both sides are researched | You see the best case against your first idea |
| Every ruling has a reason | You can disagree with one point and still use the rest |
| Source quotes are checked | The shown passage is really on the page |
| Doubt is visible | Weak points have labels and warnings |
| Free to use | It runs on free models and free search |
| Five AI services to choose from | You don't depend on one company |

### 18.2 Limitations

| Limitation | What it means in practice |
|---|---|
| Only ten claims were tested | Don't give an accuracy percentage |
| The default model wasn't tested for accuracy | The 8 of 10 belongs to Gemini |
| Both mixed claims were rated too low | Be careful with half-true claims |
| The judge is too confident | 95% doesn't mean right 95 times in 100 |
| Sources aren't ranked | A shop's blog can count like a medical site |
| An AI decides whether a passage fits | Read the passage yourself |
| Many points have no supporting page | In the first test, only 43 of 85 had one |
| One model usually plays all roles | The judge may like arguments in its own style |
| Only the first 8,000 characters of a page are read | Proof further down is missed |
| Links in rebuttals aren't checked | Trust the lists more than the rebuttals |
| Models aren't told today's date | "Last month" may be misunderstood |
| Progress is kept only in memory | If the site restarts, a running trial is lost |
| Three trials at once | Not ready for a large crowd |

### 18.3 Risks **[Opinion]**

| Risk | How likely | What helps |
|---|---|---|
| A free model disappears or changes | High | One setting changes the model |
| One person uses up the day's trials | Medium | Backup model, own keys |
| Someone trusts a wrong verdict | Medium | Sources, warnings, Guide page |
| The hosting trial ends | Certain, after at most 30 days | Choose the Free plan in time |
| Search gets worse or runs out | Medium | DuckDuckGo as backup, though it is weaker |
| Billing gets switched on for the Gemini key | Low, but costly | Keep it off. Code can't prevent this |

**Test yourself**
1. Name the three limits that matter most to a user.
2. Why can one model playing every role be a problem?
3. Which risk is certain, and what must the owner do?

## 19. Future scope

**Nothing in this section is built.** In an interview, say "I would", not "I did".

### 19.1 Short answer to say aloud

> "First I'd measure it properly: a hundred claims, each run three times. I can't improve what I can't measure. Second, I'd rank sources, because a shop's blog can count like a medical site today. Third, I'd move trials into a separate queue, so more people can use it at once."

### 19.2 Better accuracy, in order

| Step | Why | How to check it |
|---|---|---|
| 1. At least 100 claims, 30 of them mixed | Ten can't show a real change | Smaller confidence range |
| 2. Run each claim three times | Shows if verdicts are stable | How often all three agree |
| 3. Compare with one agent plus search | Shows if the debate helps at all | Same claims, both designs |
| 4. Hide fact-checking sites in one test | Shows what the agents can do alone | Compare both versions |
| 5. Rank sources | Many trials lean on blogs | Right verdicts before and after |
| 6. Tell the models today's date | Needed for claims about "now" | Claims with dates |
| 7. Split mixed claims into parts | Both misses were mixed claims | Recall on mixed claims |
| 8. Use a different judge model | Less liking for its own style | Same claims, other judge |
| 9. Correct the confidence | It said 0.96 and was right 0.80 | Brier score |

An **ablation study** would also help. You remove one part at a time, such as the rebuttals, and see what gets worse. It shows which parts are worth their cost.

### 19.3 Better data

- Use public sets of checked claims, such as **AVeriTeC** and **FEVER**. Check their licences first.
- Let two people label the mixed claims. **Cohen's kappa** measures how much they agree beyond luck.
- Collect new claims each month, because a model may have learned the old ones.
- Label a few hundred pairs of point and passage to test the link check.

### 19.4 Faster

| Change | Why it helps |
|---|---|
| Wait less for slow pages | The slower side holds up the whole trial |
| Save searches and pages for a day (**caching**) | Both sides may open the same page |
| Reuse a recent verdict for the same claim | No new AI calls |
| Use a small, fast model for simple steps | Framing needs less thinking than judging |

To spot the same claim in different words, you could use **embeddings**: lists of numbers that are close together when meanings are close. The project doesn't use them today.

### 19.5 Many users at once

**What limits it today:** first the free AI calls, then the three places.

```text
Visitors
   |
Load balancer (shares visitors between copies)
   |
Web copies  -->  Queue  -->  Workers run the trials
                               |          |
                           Postgres     Cache
```

| Need | Change |
|---|---|
| More trials at once | A **queue** such as Redis, with separate **workers** that run trials |
| Trials that survive a restart | Save progress in Postgres, not in memory |
| Fair use | Accounts or a limit per visitor |
| Respect the AI service's limit | One shared limit for all workers |
| Live progress | Server-sent events, with polling as backup |

**Worked example [Estimate]:** one trial takes about 70 seconds.
1. One worker that runs one trial at a time finishes 3,600 / 70 = about **51 trials an hour**.
2. For 1,000 trials an hour, you need about **20 workers**.
3. At about 16 calls each, that is **16,000 AI calls an hour**.
4. Our shared Gemini limit is 14 calls a minute, or **840 an hour**.

So AI calls are the real limit, not the web server. More workers alone wouldn't help.

### 19.6 Running it for real users

| Area | What I would add |
|---|---|
| Monitoring | Failed trials, time for each step, calls, links kept or removed |
| Alerts | A message when failures rise |
| Tracing | A record of each AI and tool call, with topics hidden |
| Quality check | A small set of claims before any new prompt or model goes live |
| Feedback | A "this looks wrong" button |
| Cost | Cost per trial and a monthly limit |
| Security | Limit per visitor, checks for unsafe packages, regular key changes |
| Law | Terms, privacy page, a way to ask for deletion |
| "Retraining" | Nothing is trained. Review the model, prompts and test claims regularly |

### 19.7 What to do first

| When | What | Why |
|---|---|---|
| This week | Finish the second half of the ten-claim test | The new source feature is only half measured |
| This week | Limit per visitor | One person can use up the day |
| Next | Lint, test coverage and package checks | Small jobs that make the repo easier to trust |
| Next | 100 claims and today's date | Everything else depends on measuring |
| Then | Rank sources | The clearest weakness |
| Later | Queue and workers | Only when people really have to wait |

### 19.8 New features people might want

- Compare two options, such as "Job A or job B?".
- Paste an article's link and check its main claim.
- Hindi and other languages.
- Upload a PDF.
- A browser button or a WhatsApp bot.

**Test yourself**
1. Why would 20 workers not be enough for 1,000 trials an hour?
2. What is an ablation study, and which part would you remove first?
3. Why should measuring come before new features?

## 20. Methods glossary

I checked that the functions named here exist in the code. **[Code]**

### 20.1 Agents

| What was done | Proper name | Where |
|---|---|---|
| Fixed steps with free agents inside | Agentic workflow, multi-agent system | `debate/graph.py` |
| Model searches, reads and decides again | ReAct agent, tool calling | `build_tool_agent` |
| Both sides work at the same time | Fan-out and join | `build_graph` |
| Joining two writes | Reducer | `add_or_reset` |
| Pausing for a person | Human-in-the-loop | `approve_plan` |
| Agents with opposite jobs | Adversarial debate | `RESEARCHER`, `REBUTTAL` |
| Limits on replies and tools | Budgeted agent loop | `Depth`, `max_searches` |

### 20.2 Sources and judging

| What was done | Proper name | Where |
|---|---|---|
| Answers based on pages found live | Agentic RAG | `debate/tools.py` |
| Only pages that really opened count | Source attribution check | `verify_sources` |
| Opening cited pages nobody read | Evidence retrieval step | `open_cited` |
| Finding the quote word for word | Exact token-sequence matching | `find_passage` |
| Asking if a passage supports a point | Citation support check | `check_links` |
| Making text comparable | Text normalisation | `_tokens` |
| Filling in a form | Structured output, schema validation | `ask_structured` |
| A model grades each point | LLM-as-a-judge | `judge` |
| Adding up with weights | Weighted scoring | `compute_tally` |

### 20.3 Software and safety

| What was done | Proper name | Where |
|---|---|---|
| Refusing private addresses | SSRF protection | `validate_public_url` |
| Connecting only to the checked address | DNS pinning | `_CheckedBackend` |
| Marking web text as untrusted | Prompt-injection mitigation | `_untrusted` |
| Safe sums | AST evaluation with an allow-list | `safe_eval` |
| Waiting longer before each retry | Retry with back-off | `wait_before_retry` |
| Another model takes over | Failover | `run` |
| Continuing from the failed step | Checkpoint and resume | `run_debate` |
| Counting and limiting AI calls | Usage limit | `CallCounter` |
| Checking and subtracting together | Atomic conditional update | `Store.create` |
| Regular sign of life | Heartbeat | `web/jobs.py` |
| Asking for progress again and again | Polling | `web/static/app.js` |
| Blocking foreign scripts | Content security policy | `HEADERS` |
| Pretend model in tests | Test double (fake) | `ScriptedModel` |
| Tests after each push | Continuous integration | `.github/workflows/` |

### 20.4 Evaluation

| What was done | Proper name |
|---|---|
| Fixing claims and rules before the test | Pre-registration (informal) |
| Comparing with a simple method | Baseline |
| Range for a small sample | Wilson score interval |
| Comparing two methods on the same claims | McNemar test |
| Comparing confidence with results | Calibration, Brier score |
| Checking whether the answer was findable | Leakage analysis |

### 20.5 What not to say

| Don't say | Say |
|---|---|
| "I trained a model" | "I built a system around existing models" |
| "It is 80% accurate" | "8 of 10 on a small test with Gemini" |
| "It is production-ready" | "It is live on free hosting, without load tests" |
| "It has users" | "It is public, with no known users yet" |
| "It is fully autonomous" | "Agents are free inside fixed steps" |
| "Every fact is verified" | "Quotes are checked. An AI decides if they fit" |
| "It uses a vector database" | "It searches the live web" |

**Test yourself**
1. Give the proper name for "check and subtract in one command".
2. What is the difference between failover and retry?
3. Correct this sentence: "My AI verifies every fact."

---

## 21. Interview questions

The questions are grouped by topic, so you can prepare the groups that fit your interview. Practise the answers in your own words.

### The project

**1. What does it do?** You give it a rumour or a decision. Two AI agents research opposite sides, answer each other, and a judge rules on every point.

**2. What problem does it solve?** One AI answer is hard to check. Here you see both sides, the sources and the reasons.

**3. What type of AI project is it?** Agentic AI. Language models use tools inside a fixed workflow.

**4. How is it different from a chatbot with web search?** It must argue against itself, and code checks its quotes. A chatbot is faster. I haven't compared them in a test.

**5. Is it live?** Yes, on Railway, with a Postgres database at Neon. It is free hosting, with a small shared daily limit.

**6. Which part is the most important?** The source check. It improved three times: page asked for, page opened, passage found.

**7. Explain it to someone who isn't technical.** Imagine a court. One helper collects proof that a message is true, another collects proof that it's false, and a judge explains the decision. You can open the proof yourself.

### AI and machine learning basics

**8. What is an LLM?** A model that learned from huge amounts of text to predict the next token.

**9. What is attention?** A way for the model to decide how much each word matters to another word. It is the main idea in Transformers.

**10. What does softmax do?** It turns scores into probabilities that add up to 1.

**11. What is a hallucination?** The model says something false or invents a source, but sounds sure.

**12. What is RAG?** Search first, then answer from what was found.

**13. RAG or fine-tuning?** RAG gives the model fresh facts. Fine-tuning changes how it behaves. News needs fresh facts, so I used RAG.

**14. Did you train a model?** No. I used existing models. My work is the system, checks and evaluation around them.

**15. What would you fine-tune?** A small link checker that says whether a passage supports a point. It needs a few hundred labelled pairs.

**16. What is overfitting? Could it happen here?** A model learns the training data but fails on new data. I trained nothing, but I could still fit my prompts to the same ten claims. So I need new claims.

**17. What is temperature?** It controls how random the next token is. I left each service's default, so results can change between runs.

**18. Do you use embeddings or a vector database?** No. I search the live web. Embeddings could help find repeated claims later.

### Agents and LangGraph

**19. What is an agent?** A model in a loop. It picks a tool, reads the result and decides again.

**20. Is yours an agent or a workflow?** A workflow with agents inside. Code fixes the order, and agents are free while researching.

**21. What is ReAct?** Reason and act: think, use a tool, look, repeat.

**22. Who runs the tools?** My code. The model only asks, so safety checks go in the tools.

**23. Why LangGraph?** It gives parallel steps, limits, pauses and saved progress.

**24. Why not AutoGen or CrewAI?** I wanted exact control over the order and limits. I haven't built it in both, so I can't say mine is better.

**25. What is a reducer?** A rule for joining two writes. PRO and CON write at the same time, and mine adds both.

**26. How do the two sides stay independent?** They have separate searches. Each sees the other's list only when both are finished.

**27. How do you stop endless loops?** Code limits replies, tools and rounds. A model can stop earlier, but not later.

**28. How many AI calls does one trial use?** 9 to 19 in my test. The website allows at most 34.

**29. What is structured output?** The model fills in a form, and Pydantic checks it. If it is wrong, the error goes back once.

### Sources and safety

**30. How do you stop made-up links?** A link counts as support only if the page opened and the passage is on it word for word.

**31. Can a bad link still pass?** Yes. An AI decides whether the passage fits. In one small check, 10 of 11 fitted.

**32. Why not match by similarity?** "Is safe" and "is not safe" look almost the same.

**33. How do you handle unreliable websites?** Not well yet. Nothing ranks them. It is high on my list.

**34. What is prompt injection?** Text on a page that gives the AI orders. I mark web text as untrusted and allow only harmless tools. That lowers the risk but doesn't remove it.

**35. What is SSRF?** Someone makes a server open a private address. My model picks addresses, so code refuses private ones.

**36. How do you protect a visitor's key?** It stays in the browser tab and in memory during a trial. It is never saved in the database.

### Evaluation

**37. How accurate is it?** On ten claims with Gemini: 8 right, 2 unsure, 0 wrong. The 95% range is about 49% to 94%, so I don't quote a percentage.

**38. Is it better than the model alone?** 8 against 6 right, and 0 against 3 wrong. It looks better, but ten claims can't prove it.

**39. How did you keep the test fair?** I fixed the claims, answers and scoring rule first, and ran each claim once.

**40. Was there data leakage?** Partly. It found the answer's own page for 7 of 10 claims. That is useful in real life, but makes the test easier.

**41. What did it get wrong?** Two mixed claims were rated "mostly false". It found the facts, but gave too much weight to the misleading part.

**42. What is calibration?** Whether confidence matches results. Mine said 0.96 on average and was right 0.80, so it is too confident.

**43. What is the Brier score?** The average squared gap between confidence and result. Mine is 0.154, and zero is perfect.

**44. Why the Wilson interval?** It works better for small samples than the simple formula.

**45. Precision or recall: which did you use?** Recall for each kind of claim: 1.0 for false, 1.0 for true, 0 for mixed. For links, 10 of 11 is a precision.

**46. Is a model judging models a problem?** Yes, it can share their mistakes. So code checks the quotes, and I tested against published answers.

**47. How would you test decisions with no right answer?** People would compare two answers without knowing which system wrote each one.

### Engineering in general

**48. How do you test without a real model?** A pretend model gives fixed answers inside the real graph. There are 717 tests, and they need no key.

**49. What do the tests not show?** Whether verdicts are true, or how the site behaves with many users.

**50. What if two people start at the same moment?** One database command checks and subtracts together. This prevents a race condition.

**51. Why SQLite and Postgres?** SQLite needs no setup on a computer. A free host loses files, so the live site uses Postgres.

**52. What happens if the AI is busy?** It waits and tries again up to twice. Then a backup model continues from the failed step.

**53. What does your CI do?** Every push runs all tests, tries the install steps on two Python versions, and builds the Docker image.

**54. Why polling?** Updates come every few seconds and go one way. It also survives a closed tab.

### Backend and database

**55. What does your API look like?** It is a small JSON API in FastAPI. `POST /api/debates` starts a trial and returns its id. `GET /api/debates/{id}` returns the progress, then the result.

**56. How do you check user input?** Pydantic models refuse unknown fields. A topic can have 2,000 characters, and a request 10,000 bytes.

**57. Why run trials in the background?** A trial takes a minute or more. A normal web request shouldn't stay open that long, so the page gets an id at once and asks for progress.

**58. Why threads?** Most of the time is spent waiting for the network, so threads work well for three trials. For many more, I would use separate workers.

**59. What is in the database?** Two tables. `debates` holds the trials with their steps and results. `days` counts the AI calls of each day.

**60. What if the database is down?** A running trial goes on. Saving the result is tried again after 1, 5 and 20 seconds, and the page tells the visitor.

**61. How private is a trial?** Its link has 128 random bits, so it can't be guessed, and there is no public list. But anyone who has the link can read it.

### Frontend

**62. How does the page work without a framework?** `app.js` picks the page and asks for progress. `render.js` draws the results. There are only a few pages, so plain JavaScript is enough.

**63. Where does the browser keep data?** A visitor's key is in session storage, which belongs to one tab. The list of trials is in local storage, which stays after closing the browser.

**64. How do you prevent XSS?** Outside text is added only as text, never as HTML. A content security policy also blocks foreign scripts.

**65. What if the connection breaks during a trial?** The trial runs on the server, so it continues. The page keeps asking and shows the progress again when the connection is back.

**66. Is it accessible?** Sides and rulings are named in words, not only by colour, and it works on phones. I haven't done a full accessibility test.

### Hosting and DevOps

**67. How does a change get online?** I push to GitHub. Four jobs test it and build the image. Railway puts it online only if they pass.

**68. Has that ever stopped a bad release?** Yes. On 27 December one test failed at GitHub, and Railway kept the old version online until it was fixed.

**69. What is good about your Dockerfile?** It uses a small Python image, exact package versions and a user without admin rights. It copies only the two folders that the site needs.

**70. Where are the secrets?** In the host's settings, or in a local `.env` file that Git ignores. They are never in the code or the image.

**71. What happens while a new version starts?** Two copies can run for a while. Each trial sends a sign of life every 30 seconds, so the new copy doesn't end trials that still run.

**72. What monitoring do you have?** Only a health check and short error logs. There are no alerts yet, and I would add them before inviting many users.

### Testing and quality

**73. What kinds of tests are there?** Small tests for single functions, tests of the whole graph with a pretend model, and tests of the real client libraries against a pretend server.

**74. What is a parametrised test?** One test that runs with several inputs. That is why 456 test functions make 717 tests.

**75. How do you fix a bug?** First I look for a test that fails because of the bug. Then I fix the code until it passes, and run all other tests.

**76. What is your test coverage?** It was never measured, so I don't quote a number.

**77. How would you test the pages automatically?** With a browser testing tool such as Playwright. So far, the pages were checked by hand and with one-off scripts.

### Data and analysis

**78. How did you choose the ten claims?** For balance: four false, four true and two mixed, from different topics. They aren't a random sample, so the result can't stand for all rumours.

**79. How many claims would you need?** About 100 give a range of roughly 8 points up or down, if 80% are right. Comparing two versions needs more, because the differences are small.

**80. Which numbers would you put on a dashboard?** Finished and failed trials, time for each step, AI calls for each trial, and the share of points with a supporting page.

**81. Your supported points rose from 51% to 65%. Is that a success?** Only partly. The count rose from 43 to 51, while the number of points fell from 85 to 78. But 2 of the 13 added links were weak, and my limit was 1 in 10. So I took out the part that checked uncited pages. Without its links it is 45 of 78 (58%).

### Teamwork and product

**82. How do you know that people want this?** I don't yet. It has no known users. I would ask a few people to check the same rumour with and without the site, and watch where they get stuck.

**83. What did you decide not to build?** User accounts, picture checks and a React frontend. They would have cost time without answering the main question: can people check the verdict?

**84. How did you deal with feedback?** Two reviews of the whole code found problems. Each was checked first, then fixed, with a test where the behaviour could be tested.

**85. What was the hardest trade-off?** Free against reliable. Free models let anyone try it, but they are slow or busy at times. The backup model was the answer.

### What went wrong

**86. Tell me about a hard bug.** All links vanished from one trial. I tested that step alone and changed one thing at a time. The model needed both the list of opened pages and permission to use it.

**87. What surprised you?** All tests passed, but the first real trial opened no page. It spent every tool on searching.

**88. Tell me about a flaky test.** One test failed in one GitHub job. I added a small delay on purpose and got a failure from the same time limit. The limit in the test was too short, not the feature.

**89. What would you do differently?** Use a real model and make the claim test much earlier.

### Scaling and next steps

**90. What limits it today?** Free AI calls first, then three trials at once.

**91. How would you scale it?** A queue with workers, saved progress in Postgres, a cache, and one shared speed limit. AI calls would still be the main limit.

**92. How would you monitor it?** Failure rate, time for each step, number of calls, links removed, and a small claim test before each change.

**93. What would you build next?** A test with 100 claims. Without it, I can't tell if other changes help.

### Difficult follow-ups

**94. "Ten claims prove nothing."** "They don't prove accuracy. They show no obvious big fault, and that mixed claims need work."

**95. "This is just an API wrapper."** "The model is an API. My project adds limits, source checks, a recount, evaluation and a service around it."

**96. "Does the debate help at all?"** "I don't know yet. I compared it with no research, not with one agent that can search. That is a test I need."

**97. "The better speaker may win."** "That is a real risk. Both sides use the same model, and the judge sees the source labels. I would test it without rebuttals."

**98. "Two of your ten trials used no tools."** "True. Code had already given them a fact-check. I would repeat the test with that step switched off."

**99. "You built this in four days?"** Give an honest answer about how you worked and which tools helped you. Then offer to explain any file. Choose two files beforehand that you can explain line by line.

---

## 22. Resume: the full project description

This section describes the whole project for any role. It is much longer than a resume entry should be. Copy the lines that fit a job, and leave out the rest.

**Before you copy a line:** use it only if you can explain it. If someone asks how you worked, say honestly which tools helped you.

### 22.1 Basic facts

| | |
|---|---|
| **Name** | Courtroom |
| **What it is** | A website and command-line tool where AI agents debate a claim with evidence from the web, and a judge rules on every point |
| **Field** | Agentic AI, automated fact-checking, decision support |
| **Code** | https://github.com/shaeve/courtroom |
| **Live site** | https://courtroom-production.up.railway.app |
| **Licence** | MIT |
| **Status** | Online on free hosting, with no known users yet |
| **Size** | About 2,900 lines for the engine, 1,000 for the web server, 770 for the pages and 5,700 for tests |

### 22.2 Resume entries, ready to copy

Both entries are for any role. The numbers come from the code, the tests and the saved results.

#### Detailed version

> **Courtroom: Multi-Agent Fact-Checking and Debate System**
> *Python, LangGraph, LangChain, Pydantic, FastAPI, PostgreSQL, SQLAlchemy, Docker, GitHub Actions, JavaScript*
> Live: courtroom-production.up.railway.app | Code: github.com/shaeve/courtroom
>
> - Built a 10-node LangGraph workflow in which 2 tool-calling LLM agents research opposite sides of a claim in parallel, rebut each other, and an LLM judge rules on every point, with a weighted recount in code.
> - Developed a citation check that opens cited pages and matches quoted passages word for word; in a 4-trial review, 10 of 11 accepted links clearly supported their point.
> - Evaluated on 10 claims with published answers using Gemini 3.5 Flash Lite: 8 correct, 2 unsure, 0 wrong, compared with 6 correct, 1 unsure and 3 wrong for the same model without research.
> - Limited each quick trial to at most 34 LLM calls through fixed budgets for replies, searches and tool use; test trials used 16 calls and 70 seconds on average.
> - Built a FastAPI and PostgreSQL service that runs 3 trials at once with a queue of 10, and prevents race conditions in the daily call limit with one atomic SQL update.
> - Added retries, timeouts, a shared rate limiter and checkpoint-based failover, so a backup model continues a trial from the failed step.
> - Secured page fetching against SSRF and DNS rebinding, capped downloads at 2 MB and 30 seconds, and set a strict Content Security Policy.
> - Wrote 717 automated tests that need no API key (787 runs with PostgreSQL) and deployed with Docker on Railway, behind a 4-job GitHub Actions pipeline.

#### Short version

> **Courtroom: Multi-Agent Fact-Checking System** | *Python, LangGraph, FastAPI, PostgreSQL, Docker*
>
> - Built and deployed a LangGraph system in which 2 tool-calling LLM agents debate a claim with live web evidence and an LLM judge rules on every point, with word-for-word citation checks; it got 8 of 10 test claims right and 0 wrong (same model without research: 6 right, 3 wrong), backed by 717 automated tests.

**How to use them**
- The detailed version has eight bullets. For a one-page resume, keep the three or four that fit the job best.
- Keep "8 of 10" as it is. Don't change it to "80% accuracy", because ten claims are too few for that.
- If someone asks about the 10 of 11: an AI assistant compared those links with their points, before the source change of 27 December.

### 22.3 Descriptions in three lengths

**One line**

> Courtroom, a web app where two AI agents debate a claim with live web evidence and a judge rules on every point, with quotes checked word for word by code.

**Short**

> Courtroom is a multi-agent fact-checking and decision-support system. Two LLM agents research opposite sides of a claim on the live web, answer each other, and an LLM judge rules on every point. Code checks that each supporting page was opened and that the quoted passage is on it. It is built with Python, LangGraph, FastAPI and PostgreSQL, deployed with Docker on Railway, and tested automatically on every push.

**Full**

> Courtroom takes a rumour, a decision or a question and puts it on trial. A moderator turns the text into one clear statement. For a claim, the program first looks for published fact-checks. Then two tool-using agents, PRO and CON, research opposite sides at the same time, inside fixed limits. They search the web, read pages and do sums. Each side then answers the other's points, and a judge rules whether each point stands, is weakened or is refuted. Code adds the rulings up again and warns if the total disagrees with the judge.
>
> Sources are checked in steps. A page must really have been opened, a model copies the passage that supports the point, and code looks for that passage on the page word for word. Points without a supporting page are marked.
>
> The web service runs three trials at once and keeps up to ten more in line. It stays inside a daily limit of AI calls, tries again when a model is busy, and lets a backup model continue from the failed step. Visitors can use their own API key, which is never saved in the database. Trials are stored for 30 days in PostgreSQL.
>
> It has 717 automatic tests that need no API key, and 787 run with a real PostgreSQL database. On a small test of ten claims with published answers, it got 8 right, 2 unsure and 0 wrong. The same model without research got 6 right, 1 unsure and 3 wrong.

### 22.4 Every feature

| Area | Features |
|---|---|
| **Kinds of trial** | Full trial, only the pros, only the cons |
| **Input** | A claim, a decision or a question, up to 2,000 characters. Long decisions and questions can be quoted as evidence |
| **Research** | Parallel agents, web search, page reading, a calculator, a lookup of published fact-checks |
| **Source check** | Opened pages only, exact passage match, "supports" and "related" shown apart, unsupported points marked |
| **Debate** | Rebuttals, one round on the website and more on the command line, an early stop when nothing new comes |
| **Judging** | A ruling, weight and reason for each point, a rating for claims, a stronger case for decisions, a recount by code |
| **Human control** | The command line can pause so that a person approves or changes the plan |
| **AI services** | OpenRouter, Google, Groq, Anthropic and OpenAI, with a separate model for each role if wanted |
| **When things fail** | Limited retries, a backup model, continuing from the failed step, clear error messages |
| **Website** | Five pages, live steps, saved trials, a finished example, a report to download, light and dark, phone and computer |
| **Ways to use it** | Website, command line, LangGraph server, Python import |

### 22.5 Every tool

| Group | Used here | For what |
|---|---|---|
| **Languages** | Python 3.12 to 3.14, JavaScript, HTML, CSS, SQL through SQLAlchemy | Engine, server, pages, storage |
| **Agents** | LangGraph, LangChain | Steps, shared state, checkpoints, tools, model connections |
| **Models** | Nemotron 3.5 Super, Gemini 3.5 Flash Lite | Main model, backup and accuracy test |
| **Data checks** | Pydantic, JSON schema | Forms that models and visitors fill in |
| **Search and reading** | Tavily, DuckDuckGo through ddgs, HTTPX, HTTPCore | Finding and opening pages. Firecrawl can be switched on, but was never tried for real |
| **Backend** | FastAPI, Uvicorn, Python threads | JSON API and background trials |
| **Database** | PostgreSQL at Neon, SQLite, SQLAlchemy Core, psycopg | Trials and daily call counts |
| **Frontend** | Plain JavaScript, no framework | Pages, progress, results |
| **Testing** | pytest, a pretend chat model, a pretend server | Tests without keys or internet |
| **Hosting** | Docker, Railway, GitHub Actions | Image, live site, automatic checks |
| **Other** | Git, GitHub, python-dotenv, Mermaid | Versions, settings, diagrams |

### 22.6 Every skill and method

| Area | Skills and methods | Where to show it |
|---|---|---|
| **LLM applications** | Prompt design for five jobs, structured output, tool calling, choosing models by a check | `debate/prompts.py`, `debate/schemas.py`, `debate/model_check.py` |
| **Agents** | Multi-agent workflow, ReAct loop, budgets, parallel branches, reducers, conditional routing, human-in-the-loop | `debate/graph.py`, `debate/agents.py`, `debate/state.py` |
| **Retrieval** | Agentic RAG on the live web, citation checks, exact passage matching, text normalisation | `debate/tools.py`, `debate/sources.py`, `debate/support.py` |
| **Evaluation** | Baseline, claims fixed before the test, recall, confusion table, Wilson interval, McNemar test, calibration, Brier score, leakage analysis | `scripts/score_claims.py`, section 10 |
| **Backend** | API design, input checks, background jobs, waiting line, rate limits, error handling | `web/app.py`, `web/jobs.py`, `debate/speed.py` |
| **Database** | Table design, atomic updates, two database systems with one code base, cleaning up old rows | `web/store.py` |
| **Reliability** | Timeouts, retry with back-off, failover, checkpoints, heartbeat | `debate/retry.py`, `debate/runner.py` |
| **Security** | SSRF protection, DNS pinning, prompt-injection mitigation, content security policy, safe calculator, hiding keys | `debate/web.py`, `debate/tools.py`, `debate/errors.py` |
| **Frontend** | Page routing, polling, browser storage, responsive layout, accessible labels | `web/static/` |
| **DevOps** | Docker image with a non-root user, fixed package versions, CI with four jobs, health check, secrets outside the code | `Dockerfile`, `.github/workflows/tests.yml` |
| **Testing** | Unit and integration tests, test doubles, parametrised tests, finding a flaky test | `tests/`, section 14 |
| **Problem solving** | Testing one step alone, changing one thing at a time, checking a review comment before fixing it | Section 12 |
| **Writing** | README, project guide, accuracy report, test report | `docs/` |

### 22.7 Numbers you can use

| Number | What it is | Say this with it |
|---|---|---|
| 8 right, 2 unsure, 0 wrong of 10 | Claims with published answers, on Gemini | A small test. The 95% range is about 49% to 94% |
| 6 right, 1 unsure, 3 wrong of 10 | Same model without research | The difference is not proven (p = 0.5) |
| 10 of 11 | Kept links that clearly fitted their point, in four trials | Judged by an AI assistant, before the source change of 27 December |
| 43 of 85 | Points with a supporting page in the ten-claim test | The rest are marked as unsupported |
| 717 and 787 | Tests without and with PostgreSQL | They don't measure whether verdicts are true |
| 9 to 19 | AI calls for each trial in the test, 16 on average | A quick trial can use 34 at most |
| 28 to 103 seconds | Time for each trial in the test, 70 on average | On Gemini. The default model is slower |
| 3 and 10 | Trials at once, and places in line | Set by hand, no load test |
| 5 and 12 | AI services it can use, and fact-checking and news sites it searches | |

### 22.8 Resume lines by topic

Every line is about this project. Take three or four.

**AI and agents**
- Built a multi-agent system in LangGraph where two tool-using LLM agents research opposite sides of a claim in parallel, answer each other, and an LLM judge rules on every point.
- Set hard limits in code for model replies, searches, tool uses and rounds, so every trial ends within a known number of AI calls.
- Used structured output with Pydantic for plans, points and verdicts, with one corrected retry when a model returns a broken form.

**Sources and retrieval**
- Built a source check that accepts a link as support only if the page was opened and the quoted passage is on it word for word. In a small review, 10 of 11 kept links clearly fitted their point.
- Added a step that opens cited pages no agent had read, without an extra AI call.

**Evaluation and data**
- Tested on 10 claims with published answers, fixed before the first run: 8 right, 2 unsure, 0 wrong, against 6 right and 3 wrong for the same model without research.
- Reported confidence intervals, calibration and answer leakage, and wrote down where the test is too small to prove a gain.

**Backend and database**
- Built a FastAPI service that runs trials in the background, three at once with a waiting line of ten, and stores results in PostgreSQL or SQLite.
- Prevented a race condition in the daily call limit with one atomic SQL update that checks and reserves calls together.

**Reliability and security**
- Added retries, timeouts and a backup model that continues a trial from the failed step.
- Protected the server against SSRF and DNS rebinding, limited the effect of prompt injection, and set a strict content security policy.

**Frontend**
- Built a responsive website in plain JavaScript with live progress, source labels, light and dark views, and no trackers or outside scripts.

**DevOps and testing**
- Put the site online with Docker, Railway and Neon, with GitHub Actions running the tests and starting the image before each release.
- Wrote 717 tests that run without API keys or internet, using a pretend chat model inside the real workflow.

### 22.9 Explain the difficult words

| Word | Simple meaning | A question you may get |
|---|---|---|
| **Multi-agent** | Several AI roles with different jobs | Why two sides? So that someone always looks for the other view. It isn't proven better than one agent with search |
| **Tool-using** | The model asks for a search, and code does it | Who runs the tools? Code, so the limits and safety checks are there |
| **LLM judge** | A model that grades with fixed choices | What if it is wrong? Its reasons are visible, and code checks the adding up |
| **Structured output** | The model fills in a form | What if the form is broken? The error goes back once |
| **Word for word** | Same words and numbers in the same order | Who decides that it fits? A model. Code only proves that the words are there |
| **Calibration** | Whether confidence matches results | Is it good here? No, it was 0.96 sure on average and right 0.80 |
| **Leakage** | The answer can be found during the test | Did that happen? Yes, in 7 of 10 claims |
| **Atomic** | Fully done or not at all | Why? Two visitors could both take the last calls |
| **SSRF** | Tricking a server into opening a private address | Why here? A model chooses which addresses to open |
| **Failover** | A second service takes over | Does it start again? No, it continues from the failed step |
| **CI** | Automatic checks after each push | Did it ever help? Yes, it stopped a release on 27 December |

### 22.10 Example: how to tailor it

1. Mark the main words in the job advert.
2. Find the same areas in section 22.6.
3. Take three or four lines from section 22.8, with the best fit first.
4. List only the tools from section 22.5 that you can talk about.
5. Practise the matching questions in section 21.

This is how one entry can look:

> **Courtroom: AI agents that debate and check claims** | Python, LangGraph, FastAPI, PostgreSQL, Docker
> github.com/shaeve/courtroom
>
> - Built a multi-agent system in LangGraph where two tool-using LLM agents research opposite sides of a claim in parallel, answer each other, and an LLM judge rules on every point.
> - Built a source check that accepts a link as support only if the page was opened and the quoted passage is on it word for word.
> - Tested on 10 claims with published answers: 8 right, 2 unsure, 0 wrong, against 6 right and 3 wrong for the same model without research.
> - Put it online with Docker and Railway, with 717 automatic tests that run before each release.

### 22.11 GitHub About text

> Two AI agents debate a claim with web evidence and a judge rules on every point. Small test: 8 of 10 right, 0 wrong. Live: courtroom-production.up.railway.app

---

## 23. Demo script (3 to 5 minutes)

**Before the demo:** finish one trial on the same day, so it is under **Saved**. Open the site early, because it may be asleep.

| Time | Do | Say |
|---|---|---|
| 0:00 | Show the start page | "You can put any rumour on trial." |
| 0:20 | Start "Drinking coffee stunts your growth" | "It uses free models, so it needs a minute or more." |
| 0:40 | Point to the steps | "Both sides research at the same time and can't see each other's work." |
| 1:20 | Open the saved trial | "Here is one from earlier. First the rating, then each point." |
| 1:50 | Show "Supports this" | "Code found this sentence on the page, word for word." |
| 2:20 | Show a point without support | "Here the site says that no page supports it." |
| 2:45 | Open a source | "You can check it yourself." |
| 3:00 | Show the diagram | "The order is fixed. Agents are free inside their steps." |
| 3:30 | Show the ten results | "Eight right, two unsure, none wrong. It is a small test." |
| 4:00 | Return to the live trial | "Let's see the verdict." |
| 4:30 | Finish | "Next I would test 100 claims and rank sources." |

**If something fails**

| Problem | What to do |
|---|---|
| AI is busy | Use the saved trial and explain the free limits |
| No internet | Run `python -m scripts.demo_site`, and say that its AI is pretend |
| Trial isn't finished | Continue. It runs in the background |
| Verdict is wrong | Open the rulings and show which point caused it |
| Site doesn't open | Show the pictures in `docs/images` |

---

## 24. Glossary and references

### 24.1 Glossary

| Term | Simple meaning |
|---|---|
| Ablation study | Remove one part to see what it was worth |
| Agent | A model that chooses its next action |
| API key | A secret text that shows who is calling |
| Atomic | Happens fully or not at all |
| Baseline | A simple method to compare with |
| Brier score | Average squared gap between confidence and result |
| Calibration | Whether confidence matches results |
| Checkpoint | Saved progress |
| CI | Checks that run after each push |
| Confidence interval | Range of true values that fit a result |
| Docker | Packs a program with everything it needs |
| Embedding | A list of numbers that stands for a text's meaning. Not used here |
| Failover | Switching to a backup |
| Fine-tuning | Training an existing model further. Not done here |
| Flaky test | A test that fails only sometimes |
| Hallucination | False content said with confidence |
| Leakage | The answer slips into the test |
| LLM | Large language model |
| McNemar test | Compares two methods on the same examples |
| Polling | Asking again and again for progress |
| Precision | Of what was kept, how much is right |
| Prompt injection | Orders hidden in text the AI reads |
| Pydantic | Python library that checks data |
| Race condition | The result depends on who is faster |
| RAG | Search first, then answer |
| ReAct | Think, act, look, repeat |
| Recall | Of what should be found, how much was found |
| Reducer | Rule for joining two writes |
| SSRF | Making a server open a private address |
| Token | A word or part of a word |
| Wilson interval | Confidence range for small samples |
| XSS | Outside code running in a web page |

### 24.2 Papers

All links opened on 27 December 2026. **[Ran]**

| Paper | Why it matters |
|---|---|
| [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | Transformers |
| [ReAct](https://arxiv.org/abs/2210.03629) | The agent loop |
| [Toolformer](https://arxiv.org/abs/2302.04761) | Models that use tools |
| [Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401) | RAG |
| [AI safety via debate](https://arxiv.org/abs/1805.00899) | Two sides and a judge |
| [Multiagent Debate](https://arxiv.org/abs/2305.14325) | Models that debate |
| [Judging LLM-as-a-Judge](https://arxiv.org/abs/2306.05685) | Good and bad sides of AI judges |
| [Calibration of Neural Networks](https://arxiv.org/abs/1706.04599) | Confidence against results |
| [Not what you've signed up for](https://arxiv.org/abs/2302.12173) | Prompt injection |

**Data for a larger test (not used yet):** [FEVER](https://arxiv.org/abs/1803.05355), [AVeriTeC](https://arxiv.org/abs/2305.13117) and [LIAR](https://arxiv.org/abs/1705.00648).

### 24.3 Models and tools

[OpenRouter](https://openrouter.ai) (Nemotron 3.5 Super), [Google AI Studio](https://aistudio.google.com) (Gemini 3.5 Flash Lite), [Tavily](https://tavily.com), [LangGraph and LangChain](https://docs.langchain.com), [FastAPI](https://fastapi.tiangolo.com), [Pydantic](https://docs.pydantic.dev), [Railway](https://railway.com) and [Neon](https://neon.com).

### 24.4 Other documents in this repository

| Document | Content |
|---|---|
| [ACCURACY_TEST.md](ACCURACY_TEST.md) | The ten claims in full |
| [FIRST_REAL_RUNS.md](FIRST_REAL_RUNS.md) | What happened in the first real trials |
| [TEST_REPORT.md](TEST_REPORT.md) | Every automatic test |
| [GOING_ONLINE.md](GOING_ONLINE.md) | Hosting, step by step |
| [LANGGRAPH_SERVER.md](LANGGRAPH_SERVER.md) | Running it with LangGraph's own server and Studio |
| [STUDY_GUIDE.md](STUDY_GUIDE.md) | A shorter guide, closer to the code |
| [plans/](plans/) | The design and the work plans, as written at the time |

---

## 25. Answers to "Test yourself"

### Section 1
1. AI copies the passage and decides if it fits. Code checks that the page opened and the words are there.
2. The answer was easy to find in those trials, so they say little about new rumours.
3. They prove that the tested behaviour works. They don't prove that verdicts are true.

### Section 2
1. A rumour would otherwise support itself.
2. Examples: it can't check pictures, so users need another tool. It has no limit per visitor, so one person can use up the day.
3. It is better than guessing when there isn't enough evidence.

### Section 3
1. It is a workflow, because code fixes the order. Agents choose freely only inside some steps.
2. PRO and CON write to it at the same time.
3. 6 x 1 + 4 x 0.5 = 8.

### Section 4
1. The site tries Nemotron first, but the test used Gemini. Ten claims are also too few.
2. It proves that the words are on the page. It doesn't prove that they fit the point or are true.
3. 1 / 41 = 2.4%. That is below 5%, so it is a tie.

### Section 5
1. It scores 4 of 10 without thinking, so a useful system must do better.
2. Unsure.
3. New rumours have no such page. They are harder, and I haven't measured them.

### Section 6
1. "None. I used existing models and changed the prompts and the system."
2. The instruction didn't allow using the list.
3. Pairs of point and passage, labelled by people as supports, related or doesn't support.

### Section 7
1. The LangGraph server, because it doesn't go through `runner.py`.
2. Each side must answer the other's full list.
3. It repeats the failed step and keeps the finished ones.

### Section 8
1. Two visitors can read the same number before either subtracts.
2. `eval` can run any code.
3. `debate/runner.py` for the limit, or `debate/usage.py` for the counting.

### Section 9
1. It said the calcium drop is very small, which speaks against PRO.
2. 2.5 + 0 + 2.5 + 3 + 6 = 14.
3. Many were coffee blogs or shops, which gain from a good result for coffee.

### Section 10
1. Luck matters more in a small sample. The ranges are 0.49 to 0.94 and 0.71 to 0.87.
2. Both mixed claims were missed.
3. By chance alone, a gap this one-sided happens half the time.

### Section 11
1. It may react to PRO's sources and not search for its own. This is anchoring.
2. My choice: open access without a limit per visitor. A queue comes next.
3. Money is a real limit. The cost was slow or busy models and few trials a day.

### Section 12
1. The verdict was right, but one source was about eggs. Opened pages counted as proof. Now a passage must be found. Lesson: a source must also fit.
2. A small delay added on purpose made the old test fail, and the new one passed.
3. Bug 2: a sensible verdict with no sources.

### Section 13
1. Before, the model only had to ask for the page. Now it must open and hold a passage.
2. Research: 6 to 8 right of 10, but p = 0.5. The source change missed its limit for weak links, so half of it was removed.
3. The history covers four days. Say so, and explain honestly how you worked.

### Section 14
1. The model's answers change. The graph is my program, so the real one must be tested.
2. With Postgres, 70 storage tests run a second time.
3. Clicks: use a browser testing tool such as Playwright. Many users: use a load testing tool such as Locust.

### Section 15
1. Some people can't tell the colours apart.
2. The first directly supports the point. The second is only about something similar.
3. If the site gets many more pages or complex screens.

### Section 16
1. Railway waits for GitHub's checks and keeps the old version if one fails.
2. Files on the free host are lost at a restart.
3. The folder can hold `.env` and saved trials.

### Section 17
1. Yes. The worst likely result is a wrong or one-sided verdict, because the tools can do little harm.
2. Browser tab, request, server memory, AI service, then "Forget my key" or closing the tab. A browser can bring back a closed tab.
3. A limit per visitor, because one person can use up the day.

### Section 18
1. My choice: small accuracy test, no source ranking, and an AI decides whether passages fit.
2. The judge may like its own style and share the same mistakes.
3. The Railway trial ends. The owner must choose the Free plan in time.

### Section 19
1. They need 16,000 AI calls an hour. The Gemini limit allows 840.
2. Removing one part to see what it is worth. I would remove the rebuttals first.
3. Without measuring, you can't tell if a feature helps.

### Section 20
1. Atomic conditional update.
2. A retry asks the same service again. Failover moves to another one.
3. "My code checks that quotes are on the page. An AI decides whether they fit."

---

## 26. What is not verified yet

- The accuracy of the default model, Nemotron.
- Whether two sides and a judge do better than one agent that can search.
- The ten claims on the version without the check of uncited pages. Its 58% is worked out, not run.
- How the site behaves with many visitors.
- How much of the code the tests cover.
- Going back to an older version at the host.
- The licences of the packages. They come from older notes.
