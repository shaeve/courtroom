# Courtroom: Test Report

**Result: 509 passed, 0 failed, 0 skipped, out of 509 tests** (suite time 155.27 s)

Run on 26 Dec 2026 from commit `a3f0453` plus uncommitted changes. This file is written by `python scripts/make_test_report.py`, which runs pytest and reads its results file. Do not edit it by hand.

## 1. Read this first: what these tests do and do not prove

These tests use a **fake (scripted) chat model** and fake search tools, so no API key or internet is needed. The fake model still makes real tool calls and returns real structured objects, so the **real LangGraph pipeline** runs: routing, parallel branches, loops, reducers, interrupt/resume, tally and report. The structured-output tests use the real Anthropic client against a fake API on the same machine.

- **They prove:** the orchestration and safety code works as designed (control flow, round and tool limits, source checking, judge coverage, human pause/resume, tally maths, SSRF and calculator guards, server entry point).
- **They do not prove:** that a real LLM gives good arguments, that live web search or Firecrawl works, that the project works on LangSmith hosting, or that verdicts are correct. For that, see the small test in ACCURACY_TEST.md.

## 2. Summary

| Area | Tests | Passed |
|---|---|---|
| Web API | 59 | 59 |
| Tool budget and final answer | 20 | 20 |
| Model check script | 5 | 5 |
| Going online | 23 | 23 |
| Pages that support their points | 59 | 59 |
| CLI | 12 | 12 |
| Published fact-checks | 13 | 13 |
| Tool-calling agent loop | 2 | 2 |
| Full debate flow | 3 | 3 |
| One-sided modes | 2 | 2 |
| Human-in-the-loop | 2 | 2 |
| Majority tally and report | 2 | 2 |
| Background debates | 25 | 25 |
| Judge coverage | 13 | 13 |
| OpenRouter | 20 | 20 |
| Website pages | 18 | 18 |
| Choice of AI source and key | 56 | 56 |
| A model for each agent | 10 | 10 |
| Call limit, retries and backup model | 28 | 28 |
| The accuracy test | 12 | 12 |
| Server entry point | 16 | 16 |
| Source evidence | 23 | 23 |
| Saved debates and daily allowance | 19 | 19 |
| Structured output | 5 | 5 |
| Safe calculator | 11 | 11 |
| SSRF / URL guard | 13 | 13 |
| HTML text extraction | 1 | 1 |
| Safe for visitors | 10 | 10 |
| Search and page reading | 27 | 27 |
| **Total** | **509** | **509** |

- `tests/test_api.py`: 59 tests
- `tests/test_budget.py`: 20 tests
- `tests/test_check_model.py`: 5 tests
- `tests/test_check_site.py`: 18 tests
- `tests/test_cli.py`: 12 tests
- `tests/test_factcheck.py`: 13 tests
- `tests/test_graph.py`: 11 tests
- `tests/test_hosting.py`: 6 tests
- `tests/test_jobs.py`: 25 tests
- `tests/test_judge.py`: 13 tests
- `tests/test_openrouter.py`: 20 tests
- `tests/test_pages.py`: 18 tests
- `tests/test_providers.py`: 56 tests
- `tests/test_roles.py`: 10 tests
- `tests/test_runner.py`: 28 tests
- `tests/test_score_claims.py`: 12 tests
- `tests/test_server.py`: 16 tests
- `tests/test_source_links.py`: 24 tests
- `tests/test_sources.py`: 15 tests
- `tests/test_store.py`: 19 tests
- `tests/test_structured.py`: 5 tests
- `tests/test_support.py`: 42 tests
- `tests/test_tools.py`: 22 tests
- `tests/test_visitors.py`: 10 tests
- `tests/test_web.py`: 30 tests

## 3. Environment

```
Python 3.13.18 on Windows
ddgs 9.16.1
fastapi 0.168.5
httpx 0.29.0
langchain 1.7.1
langchain-anthropic 1.9.3
langchain-core 1.9.6
langchain-google-genai 4.6.1
langchain-groq 1.2.1
langchain-openai 1.8.11
langchain-openrouter 0.3.1
langgraph 1.3.6
pydantic 2.14.4
pytest 9.2.0
python-dotenv 1.2.4
sqlalchemy 2.1.10
uvicorn 0.58.0
```

## 4. Every test, one by one

| # | File | Test | Case | Result | Time (s) | What it proves |
|---|---|---|---|---|---|---|
| 1 | test_api.py | `test_anyone_can_start_a_debate` | - | PASSED | 0.206 | A debate starts without any code and can then be read. |
| 2 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes0` | PASSED | 0.043 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 3 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes1` | PASSED | 0.055 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 4 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes2` | PASSED | 0.053 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 5 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes3` | PASSED | 0.052 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 6 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes4` | PASSED | 0.082 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 7 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes5` | PASSED | 0.056 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 8 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes6` | PASSED | 0.055 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 9 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes7` | PASSED | 0.059 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 10 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes8` | PASSED | 0.075 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 11 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes9` | PASSED | 0.052 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 12 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes10` | PASSED | 0.057 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 13 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes11` | PASSED | 0.075 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 14 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes12` | PASSED | 0.056 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 15 | test_api.py | `test_a_visitors_ai_reaches_the_debate` | - | PASSED | 0.408 | The visitor's source, model, key and roles arrive unchanged. |
| 16 | test_api.py | `test_an_instagram_link_asks_for_the_text` | `https://www.instagram.com/p/abc/` | PASSED | 0.138 | A bare Instagram link is answered with a request for the post's text. |
| 17 | test_api.py | `test_an_instagram_link_asks_for_the_text` | `instagram.com/reel/xyz` | PASSED | 0.128 | A bare Instagram link is answered with a request for the post's text. |
| 18 | test_api.py | `test_an_instagram_link_asks_for_the_text` | ` https://instagr.am/p/1 ` | PASSED | 0.136 | A bare Instagram link is answered with a request for the post's text. |
| 19 | test_api.py | `test_busy_and_used_up_are_explained` | `error0-409-One trial is running` | PASSED | 0.073 | A busy site and a used-up day each have their own message. |
| 20 | test_api.py | `test_busy_and_used_up_are_explained` | `error1-429-used up` | PASSED | 0.054 | A busy site and a used-up day each have their own message. |
| 21 | test_api.py | `test_an_unknown_debate_is_not_found` | - | PASSED | 0.114 | Unknown links give "not found". |
| 22 | test_api.py | `test_the_report_can_be_downloaded_when_it_is_ready` | - | PASSED | 0.203 | The report downloads as a Markdown file once finished. |
| 23 | test_api.py | `test_status_says_whether_free_debates_are_open` | - | PASSED | 0.159 | The page can tell whether free debates are open and when they reset. |
| 24 | test_api.py | `test_a_full_debate_that_does_not_fit_suggests_a_one_sided_one` | - | PASSED | 0.090 | With 21 to 33 calls left, the site says that a one-sided debate still fits. |
| 25 | test_api.py | `test_sources_are_listed_with_what_was_really_tested` | - | PASSED | 0.044 | Sources we have not really run are marked "not tested". |
| 26 | test_api.py | `test_the_model_check_uses_only_the_visitors_key` | - | PASSED | 0.076 | The connection test uses the visitor's own key, never the owner's. |
| 27 | test_api.py | `test_large_requests_are_refused` | `9000-422` | PASSED | 0.057 | Requests over 10 KB are refused. |
| 28 | test_api.py | `test_large_requests_are_refused` | `11000-413` | PASSED | 0.052 | Requests over 10 KB are refused. |
| 29 | test_api.py | `test_a_large_request_without_a_stated_size_is_refused_too` | - | PASSED | 0.055 | The size limit also holds when the size is not announced. |
| 30 | test_api.py | `test_every_reply_has_the_security_headers` | - | PASSED | 0.187 | Every reply, errors included, tells the browser to run only our own files. |
| 31 | test_api.py | `test_the_documentation_pages_are_off` | - | PASSED | 0.104 | The automatic API pages are not public. |
| 32 | test_api.py | `test_neither_key_nor_topic_is_logged` | - | PASSED | 0.142 | Keys and topics do not appear in logs. |
| 33 | test_api.py | `test_health` | - | PASSED | 0.042 | The host can check that the site is alive. |
| 34 | test_api.py | `test_a_database_failure_is_explained` | - | PASSED | 0.061 | If the storage fails, the visitor gets a clear message. |
| 35 | test_api.py | `test_a_host_may_check_with_head` | `/` | PASSED | 0.053 | A host's short "are you alive" check works. |
| 36 | test_api.py | `test_a_host_may_check_with_head` | `/health` | PASSED | 0.048 | A host's short "are you alive" check works. |
| 37 | test_api.py | `test_openrouters_own_count_is_asked_for_free_models_only` | `data0-7` | PASSED | 0.004 | OpenRouter's own remaining count is used for free models, and asked rarely. |
| 38 | test_api.py | `test_openrouters_own_count_is_asked_for_free_models_only` | `data1-None` | PASSED | 0.002 | OpenRouter's own remaining count is used for free models, and asked rarely. |
| 39 | test_api.py | `test_an_unexpected_error_has_our_message_and_headers` | - | PASSED | 0.061 | A bug in our code gives a plain message with the security headers, and logs no key. |
| 40 | test_api.py | `test_a_hosted_site_starts_with_all_its_settings` | - | PASSED | 2.945 | With every setting in place, the hosted site starts on the host's port. |
| 41 | test_api.py | `test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value` | `DATABASE_URL-` | PASSED | 0.007 | A missing or weak setting stops the start, and the message never shows its value. |
| 42 | test_api.py | `test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value` | `DATABASE_URL-sqlite:///PRIVATE.db` | PASSED | 0.007 | A missing or weak setting stops the start, and the message never shows its value. |
| 43 | test_api.py | `test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value` | `DATABASE_URL-psql 'postgresql://u:PRIVATE@h/d'` | PASSED | 0.008 | A missing or weak setting stops the start, and the message never shows its value. |
| 44 | test_api.py | `test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value` | `OPENROUTER_API_KEY-` | PASSED | 0.009 | A missing or weak setting stops the start, and the message never shows its value. |
| 45 | test_api.py | `test_an_unreadable_database_address_is_explained_without_showing_it` | - | PASSED | 0.080 | A malformed database address stops the start, without being shown. |
| 46 | test_api.py | `test_a_refused_database_password_stops_the_start` | - | PASSED | 0.078 | A wrong database password stops the start with a clear reason. |
| 47 | test_api.py | `test_without_its_database_the_site_still_opens_and_says_so` | - | PASSED | 8.269 | If the database is away, the pages still open and explain it. |
| 48 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `1,000-DAILY_CALL_LIMIT` | PASSED | 0.011 | A number setting with other text in it is named, and its value is not shown. |
| 49 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `1,000-PORT` | PASSED | 0.009 | A number setting with other text in it is named, and its value is not shown. |
| 50 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `PRIVATE-DAILY_CALL_LIMIT` | PASSED | 0.010 | A number setting with other text in it is named, and its value is not shown. |
| 51 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `PRIVATE-PORT` | PASSED | 0.009 | A number setting with other text in it is named, and its value is not shown. |
| 52 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `-5-DAILY_CALL_LIMIT` | PASSED | 0.007 | A number setting with other text in it is named, and its value is not shown. |
| 53 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `-5-PORT` | PASSED | 0.010 | A number setting with other text in it is named, and its value is not shown. |
| 54 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `0-DAILY_CALL_LIMIT` | PASSED | 0.012 | A number setting with other text in it is named, and its value is not shown. |
| 55 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `0-PORT` | PASSED | 0.013 | A number setting with other text in it is named, and its value is not shown. |
| 56 | test_api.py | `test_no_address_a_debate_visits_is_logged` | - | PASSED | 11.446 | Search addresses, which hold visitors' topics, never reach the log. |
| 57 | test_api.py | `test_on_a_computer_the_site_needs_no_settings` | - | PASSED | 0.060 | At home, the site starts without any website settings. |
| 58 | test_api.py | `test_a_backup_model_is_checked_at_the_start_and_used` | - | PASSED | 3.502 | A backup model without its key stops the start, and the message names the key. |
| 59 | test_api.py | `test_the_website_never_sends_traces` | - | PASSED | 0.070 | Visitors' topics never go to LangSmith, whatever the settings say. |
| 60 | test_budget.py | `test_batch_over_budget_runs_only_the_calls_that_fit` | - | PASSED | 0.051 | Two calls with a budget of 1: exactly one runs, and only that one is credited. |
| 61 | test_budget.py | `test_batch_within_budget_runs_everything` | - | PASSED | 0.034 | A batch that fits the budget runs in full. |
| 62 | test_budget.py | `test_zero_budget_runs_and_lists_nothing` | - | PASSED | 0.027 | With a budget of 0 no tool runs or is listed, and the agent still answers. |
| 63 | test_budget.py | `test_failed_calls_use_up_budget` | - | PASSED | 0.028 | Failed calls count against the budget, so the cap stays hard. |
| 64 | test_budget.py | `test_finalize_request_contains_no_tool_blocks` | - | PASSED | 0.120 | The forced final-answer request is plain text with no tool calls or tool messages. |
| 65 | test_budget.py | `test_plain_text_history_flattens_content_blocks_and_alternates_roles` | - | PASSED | 0.003 | Provider-specific content blocks become text, and human and AI turns alternate. |
| 66 | test_budget.py | `test_page_text_cannot_close_the_untrusted_wrapper` | - | PASSED | 0.002 | A web page cannot fake the marker that ends untrusted content. |
| 67 | test_budget.py | `test_report_never_credits_a_tool_that_did_not_run` | - | PASSED | 0.295 | The report's 'fact-checked with' line never names a skipped tool. |
| 68 | test_budget.py | `test_searches_cannot_use_the_budget_kept_for_reading` | - | PASSED | 0.038 | At most half the tool budget goes on searches, so pages get read (a real model once spent it all on searching). |
| 69 | test_budget.py | `test_a_model_that_only_searches_still_stops_on_time` | - | PASSED | 0.061 | A model that keeps asking for refused searches still stops within its budget. |
| 70 | test_budget.py | `test_half_the_budget_is_for_searching` | `1-1` | PASSED | 0.003 | The search share is half of the budget, rounded up. |
| 71 | test_budget.py | `test_half_the_budget_is_for_searching` | `3-2` | PASSED | 0.004 | The search share is half of the budget, rounded up. |
| 72 | test_budget.py | `test_half_the_budget_is_for_searching` | `4-2` | PASSED | 0.003 | The search share is half of the budget, rounded up. |
| 73 | test_budget.py | `test_half_the_budget_is_for_searching` | `10-5` | PASSED | 0.008 | The search share is half of the budget, rounded up. |
| 74 | test_budget.py | `test_half_the_budget_is_for_searching` | `24-12` | PASSED | 0.006 | The search share is half of the budget, rounded up. |
| 75 | test_budget.py | `test_researchers_are_told_their_budget` | - | PASSED | 0.272 | Researchers are told how many tool uses and searches they have. |
| 76 | test_budget.py | `test_turns_and_tool_uses_are_limited_separately` | `1-4-5` | PASSED | 0.056 | Several pages can be read in one AI call, and asking one page at a time cannot buy more calls. |
| 77 | test_budget.py | `test_turns_and_tool_uses_are_limited_separately` | `4-8-3` | PASSED | 0.046 | Several pages can be read in one AI call, and asking one page at a time cannot buy more calls. |
| 78 | test_budget.py | `test_turns_and_tool_uses_are_limited_separately` | `3-8-4` | PASSED | 0.054 | Several pages can be read in one AI call, and asking one page at a time cannot buy more calls. |
| 79 | test_budget.py | `test_an_empty_final_answer_is_not_replaced_by_earlier_chatter` | - | PASSED | 0.034 | An empty final answer stays empty. |
| 80 | test_check_model.py | `test_working_model_passes_every_check` | - | PASSED | 1.345 | A model that uses the tool and fills the verdict both ways passes, in 4 calls. |
| 81 | test_check_model.py | `test_failures_are_reported_without_stopping` | - | PASSED | 0.232 | If every call fails, all three checks are reported as failed, in at most 6 calls. |
| 82 | test_check_model.py | `test_answer_without_using_the_tool_fails_the_tool_check` | - | PASSED | 0.249 | A right answer without using the tool does not count. |
| 83 | test_check_model.py | `test_verdict_that_skips_a_point_fails` | - | PASSED | 0.201 | A verdict that skips a point does not count. |
| 84 | test_check_model.py | `test_a_model_that_cannot_be_created_does_not_stop_the_next` | - | PASSED | 0.233 | A model that is gone or not set up is reported, and the next one is still checked. |
| 85 | test_check_site.py | `test_a_healthy_site_passes_without_starting_a_debate` | - | PASSED | 0.154 | The live-site checker passes a healthy site and uses no AI calls. |
| 86 | test_check_site.py | `test_each_fault_is_found` | `/health-reply0-answer` | PASSED | 0.078 | The checker notices each of seven faults. |
| 87 | test_check_site.py | `test_each_fault_is_found` | `/-reply1-protection` | PASSED | 0.154 | The checker notices each of seven faults. |
| 88 | test_check_site.py | `test_each_fault_is_found` | `/openapi.json-reply2-documentation` | PASSED | 0.140 | The checker notices each of seven faults. |
| 89 | test_check_site.py | `test_each_fault_is_found` | `/static/app.js-reply3-script` | PASSED | 0.141 | The checker notices each of seven faults. |
| 90 | test_check_site.py | `test_each_fault_is_found` | `/api/debates-reply4-broken request` | PASSED | 0.171 | The checker notices each of seven faults. |
| 91 | test_check_site.py | `test_each_fault_is_found` | `/api/debates/no-such-debate-reply5-storage` | PASSED | 0.170 | The checker notices each of seven faults. |
| 92 | test_check_site.py | `test_each_fault_is_found` | `/api/status-reply6-status` | PASSED | 0.173 | The checker notices each of seven faults. |
| 93 | test_check_site.py | `test_a_sleeping_site_is_waited_for` | - | PASSED | 0.207 | The checker waits for a site that is waking up. |
| 94 | test_check_site.py | `test_a_whole_debate_is_followed_to_its_report` | - | PASSED | 0.609 | With --debate, it follows one debate to its report. |
| 95 | test_check_site.py | `test_links_that_were_never_checked_are_not_called_support` | - | PASSED | 0.580 | The checker for the live site counts only links that were checked. |
| 96 | test_check_site.py | `test_a_failed_debate_and_a_refused_one_are_reported` | - | PASSED | 0.330 | A failed or refused debate is reported with its reason. |
| 97 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `http://example.com` | PASSED | 0.004 | The checker insists on an encrypted address. |
| 98 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `example.com` | PASSED | 0.003 | The checker insists on an encrypted address. |
| 99 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `ftp://example.com` | PASSED | 0.004 | The checker insists on an encrypted address. |
| 100 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `http://localhost.example.com` | PASSED | 0.004 | The checker insists on an encrypted address. |
| 101 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `http://127.0.0.1@example.com` | PASSED | 0.004 | The checker insists on an encrypted address. |
| 102 | test_check_site.py | `test_a_start_without_an_answer_does_not_invite_a_second_try` | - | PASSED | 0.084 | The checker warns that a debate may be running if the site answers too late. |
| 103 | test_cli.py | `test_out_creates_missing_parent_folders` | - | PASSED | 0.289 | --out creates missing folders and writes the report. |
| 104 | test_cli.py | `test_calls_shown_match_the_requests_really_sent` | - | PASSED | 1.038 | The number of model calls shown equals the requests really sent: 19 for the busiest one-round quick debate. |
| 105 | test_cli.py | `test_failed_run_is_explained_in_one_line` | - | PASSED | 0.570 | A run that fails part-way ends with one readable line, not a page of code errors. |
| 106 | test_cli.py | `test_debug_setting_adds_the_full_error` | - | PASSED | 0.329 | DEBATE_DEBUG=1 adds the full technical error. |
| 107 | test_cli.py | `test_missing_key_names_the_setting` | - | PASSED | 0.005 | Without a key, the message names the setting to fill in. |
| 108 | test_cli.py | `test_a_key_is_never_printed` | `0- ` | PASSED | 0.394 | A key never appears in an error, with or without the full technical error, and stray spaces after it are removed. |
| 109 | test_cli.py | `test_a_key_is_never_printed` | `0-\r` | PASSED | 0.388 | A key never appears in an error, with or without the full technical error, and stray spaces after it are removed. |
| 110 | test_cli.py | `test_a_key_is_never_printed` | `1- ` | PASSED | 0.402 | A key never appears in an error, with or without the full technical error, and stray spaces after it are removed. |
| 111 | test_cli.py | `test_a_key_is_never_printed` | `1-\r` | PASSED | 0.420 | A key never appears in an error, with or without the full technical error, and stray spaces after it are removed. |
| 112 | test_cli.py | `test_a_wrong_key_names_the_setting` | - | PASSED | 0.264 | A rejected key gives a message naming the setting to check. |
| 113 | test_cli.py | `test_a_researcher_with_nothing_to_say_stops_the_debate` | - | PASSED | 0.480 | If a researcher returns nothing, the run stops with a clear message instead of debating nothing. |
| 114 | test_cli.py | `test_a_missing_rebuttal_is_shown_in_the_report` | - | PASSED | 0.541 | An empty rebuttal is stated in the report, not left blank. |
| 115 | test_factcheck.py | `test_both_sides_get_the_same_fact_checks` | - | PASSED | 0.250 | PRO and CON receive exactly the same fact-checks; the report lists links, not copies of the pages. |
| 116 | test_factcheck.py | `test_only_claims_are_looked_up` | `decision` | PASSED | 0.227 | Decisions and open questions are not looked up. |
| 117 | test_factcheck.py | `test_only_claims_are_looked_up` | `open` | PASSED | 0.209 | Decisions and open questions are not looked up. |
| 118 | test_factcheck.py | `test_a_fact_check_page_that_was_read_counts_as_verified` | - | PASSED | 0.228 | A page our code opened is a verified source; one only seen in results is not. |
| 119 | test_factcheck.py | `test_fact_check_text_is_wrapped_as_untrusted` | - | PASSED | 0.253 | Fact-check text is marked as data, and cannot fake the closing marker. |
| 120 | test_factcheck.py | `test_a_failed_lookup_does_not_stop_the_debate` | - | PASSED | 0.238 | If the lookup fails, the debate goes on and the report says none was found. |
| 121 | test_factcheck.py | `test_an_edited_proposition_is_the_one_looked_up` | - | PASSED | 0.359 | After human review the edited claim is looked up; after an abort nothing is. |
| 122 | test_factcheck.py | `test_old_fact_checks_do_not_leak_into_the_next_debate` | - | PASSED | 0.382 | A second debate on the same thread starts without the first one's fact-checks. |
| 123 | test_factcheck.py | `test_fact_check_lookup_uses_no_model_calls` | - | PASSED | 0.461 | The lookup changes neither the number of model calls nor the tool budget. |
| 124 | test_factcheck.py | `test_reads_two_different_sites_and_skips_pages_that_fail` | - | PASSED | 0.002 | Two pages from different sites are read, and one that fails is replaced by the next. |
| 125 | test_factcheck.py | `test_the_judge_sees_the_fact_checks_too` | - | PASSED | 0.234 | The judge gets the fact-checks too, marked as untrusted. |
| 126 | test_factcheck.py | `test_a_normal_debate_really_looks_the_claim_up` | - | PASSED | 0.121 | Without test tools, the real lookup is connected. |
| 127 | test_factcheck.py | `test_ordinary_news_is_not_called_a_fact_check` | - | PASSED | 0.003 | Reuters and AP pages count only if they are fact-checks. |
| 128 | test_graph.py | `test_tool_agent_calls_tools_and_collects_urls` | - | PASSED | 0.035 | The agent really calls the web_search tool, and the URLs it returned are recorded. |
| 129 | test_graph.py | `test_tool_budget_forces_final_answer` | - | PASSED | 0.030 | With a budget of 2, exactly 2 tools run, then the agent is forced to write a final answer (no endless loop). |
| 130 | test_graph.py | `test_full_debate_pro_wins` | - | PASSED | 0.248 | Whole pipeline end to end: parallel research, lists sorted by strength, made-up URLs stripped, 2 rounds give 4 rebuttal turns, the gate says continue then stop, the judge rules on all 6 points, and the code tally agrees PRO wins. |
| 131 | test_graph.py | `test_con_can_win` | - | PASSED | 0.230 | The pipeline is symmetric: CON can win too, and when the gate stops after round 1 there are only 2 turns. |
| 132 | test_graph.py | `test_max_rounds_is_a_hard_cap` | - | PASSED | 0.257 | Even if the moderator always says continue, the round cap in code stops it at 2 rounds (4 turns). |
| 133 | test_graph.py | `test_pros_only_mode_has_no_debate_or_judge` | - | PASSED | 0.143 | --mode pros produces only the PRO list: no CON points, no rebuttals, no verdict. |
| 134 | test_graph.py | `test_cons_only_mode` | - | PASSED | 0.165 | --mode cons produces only the CON list: no PRO points, no verdict. |
| 135 | test_graph.py | `test_human_review_edit_resumes_with_new_proposition` | - | PASSED | 0.218 | The graph pauses for review, the edited proposition replaces the original, and the run finishes with a verdict. |
| 136 | test_graph.py | `test_human_review_abort_stops_before_research` | - | PASSED | 0.116 | If the human aborts, nothing is researched and no verdict is produced. |
| 137 | test_graph.py | `test_tally_weights_and_tie` | - | PASSED | 0.002 | Tally maths: weakened points count half, weights matter, equal scores and empty rulings give a tie. |
| 138 | test_graph.py | `test_report_contains_expected_sections` | - | PASSED | 0.184 | The Markdown report contains the verdict, majority count, both lists, rulings, transcript and claim rating. |
| 139 | test_hosting.py | `test_every_package_has_an_exact_version_at_the_host` | - | PASSED | 0.003 | The host installs exactly the versions that were tested. |
| 140 | test_hosting.py | `test_the_host_runs_the_site_on_the_free_plan` | - | PASSED | 0.007 | The Render file starts the site on the free plan and only takes tested versions. |
| 141 | test_hosting.py | `test_secrets_are_asked_for_and_never_written_down` | - | PASSED | 0.008 | The Render file asks for the four secrets and holds none of them. |
| 142 | test_hosting.py | `test_the_automatic_tests_use_the_same_versions_and_no_secrets` | - | PASSED | 0.016 | The tests at GitHub use the same versions, a real Postgres and no secrets. |
| 143 | test_hosting.py | `test_the_image_is_built_and_tried_with_every_push` | - | PASSED | 0.010 | GitHub builds the image and starts the site in it, within the free plan's memory. |
| 144 | test_hosting.py | `test_the_image_holds_the_site_and_no_secret` | - | PASSED | 0.003 | The image holds only the site's own two folders, runs without admin rights and has no key in it. |
| 145 | test_jobs.py | `test_a_finished_debate_is_saved_completely` | `sqlite` | PASSED | 0.407 | Points, rulings, rebuttals, sources, fact-checks and steps are all saved, but not other sites' text. |
| 146 | test_jobs.py | `test_a_one_sided_chart_is_saved_without_a_verdict` | `sqlite` | PASSED | 0.284 | Pros-only runs are saved without a verdict. |
| 147 | test_jobs.py | `test_only_one_debate_runs_at_a_time` | `sqlite` | PASSED | 0.186 | A second start is refused and reserves nothing. |
| 148 | test_jobs.py | `test_a_debate_starts_only_if_enough_calls_are_left` | `sqlite-both-34` | PASSED | 0.088 | Both our count and the AI service's own count must cover the debate. |
| 149 | test_jobs.py | `test_a_debate_starts_only_if_enough_calls_are_left` | `sqlite-pros-21` | PASSED | 0.112 | Both our count and the AI service's own count must cover the debate. |
| 150 | test_jobs.py | `test_a_visitors_own_ai_is_used_and_costs_the_site_nothing` | `sqlite` | PASSED | 0.081 | A visitor's model, key and roles are used, and the key is hidden in errors. |
| 151 | test_jobs.py | `test_the_key_is_nowhere_in_the_database_or_log` | `sqlite` | PASSED | 0.100 | A visitor's key is in no database file and no log line. |
| 152 | test_jobs.py | `test_a_site_error_is_explained_simply_and_logged_for_the_owner` | `sqlite` | PASSED | 0.105 | Visitors get a plain message; the owner's log has the detail. |
| 153 | test_jobs.py | `test_a_debate_that_takes_too_long_is_stopped` | `sqlite` | PASSED | 0.300 | The time limit ends a debate with a clear message. |
| 154 | test_jobs.py | `test_shutting_down_stops_the_debate_and_calls_it_interrupted` | `sqlite` | PASSED | 0.111 | When the host stops the site, the debate is marked interrupted. |
| 155 | test_jobs.py | `test_a_debate_survives_a_short_database_failure` | `sqlite` | PASSED | 0.361 | If the database fails for a moment, the debate still finishes and is saved. |
| 156 | test_jobs.py | `test_a_debate_that_could_not_be_saved_is_cleaned_up_by_the_next_start` | `sqlite` | PASSED | 0.229 | A debate that could not be saved is closed and its calls returned; the double error shows no key. |
| 157 | test_jobs.py | `test_nothing_is_reserved_if_cleaning_up_fails` | `sqlite` | PASSED | 0.046 | A database error at the start reserves no calls. |
| 158 | test_jobs.py | `test_many_starts_at_the_same_moment_start_one_debate` | `sqlite` | PASSED | 0.152 | Eight starts in the same moment give one debate. |
| 159 | test_jobs.py | `test_a_debate_reports_while_it_works_so_no_other_copy_ends_it` | `sqlite` | PASSED | 2.623 | A long step without progress does not look like a crash, and no second debate starts. |
| 160 | test_jobs.py | `test_reporting_survives_a_database_failure` | `sqlite` | PASSED | 2.628 | Signs of life go on after a short database failure. |
| 161 | test_jobs.py | `test_an_idle_page_does_not_keep_the_database_awake` | `sqlite` | PASSED | 0.132 | Open pages do not keep the free database running. |
| 162 | test_jobs.py | `test_a_slow_database_does_not_hold_up_every_page` | `sqlite` | PASSED | 0.087 | Only one page waits for a slow database; the others get the last answer. |
| 163 | test_jobs.py | `test_a_failing_database_is_not_asked_by_every_page` | `sqlite` | PASSED | 0.069 | After a failure, the database is left alone for 15 seconds. |
| 164 | test_jobs.py | `test_shutting_down_counts_the_calls_made_since_the_last_sign_of_life` | `sqlite` | PASSED | 0.133 | Calls made just before a stop are counted. |
| 165 | test_jobs.py | `test_shutting_down_without_a_database_is_quiet` | `sqlite` | PASSED | 0.010 | The site can stop while the database is away. |
| 166 | test_jobs.py | `test_new_debates_switch_to_the_backup_when_the_free_calls_run_out` | `sqlite` | PASSED | 0.212 | With too few free calls left, a new debate uses the backup model by itself. |
| 167 | test_jobs.py | `test_the_backup_takes_none_of_the_main_models_calls` | `sqlite` | PASSED | 0.110 | A debate on the backup reserves nothing from the main model's day. |
| 168 | test_jobs.py | `test_a_used_up_backup_is_left_alone_for_an_hour` | `sqlite` | PASSED | 0.115 | When the backup runs out too, visitors are told to use their own key, and it is tried again an hour later. |
| 169 | test_jobs.py | `test_a_visitors_used_up_key_does_not_end_the_backup` | `sqlite` | PASSED | 0.103 | A visitor's used-up key does not affect the site's backup. |
| 170 | test_judge.py | `test_complete_verdict_is_not_retried_and_has_no_warning` | - | PASSED | 0.288 | A verdict covering every point is accepted at once, with no warning. |
| 171 | test_judge.py | `test_skipped_point_is_retried_once_with_the_missing_title` | - | PASSED | 0.255 | If the judge skips a point it is asked once more, with the missing title listed. |
| 172 | test_judge.py | `test_still_missing_after_retry_marks_verdict_incomplete_and_warns` | - | PASSED | 0.226 | If the point is still missing, the verdict is marked incomplete and the report warns. |
| 173 | test_judge.py | `test_invented_title_is_not_counted_and_is_flagged` | - | PASSED | 0.234 | A ruling on a point that does not exist is left out of the tally and flagged. |
| 174 | test_judge.py | `test_invented_title_does_not_hide_a_skipped_point` | - | PASSED | 0.201 | An invented ruling cannot stand in for a skipped point. |
| 175 | test_judge.py | `test_a_worse_retry_does_not_replace_the_first_verdict` | - | PASSED | 0.254 | If the retry is worse, the first verdict is kept. |
| 176 | test_judge.py | `test_matching_ignores_case_numbering_and_strength_suffix_but_not_side` | - | PASSED | 0.002 | Titles match despite small copying differences, but a ruling on the wrong side does not count. |
| 177 | test_judge.py | `test_duplicate_rulings_count_once` | - | PASSED | 0.002 | Ruling twice on one point cannot inflate a side's score. |
| 178 | test_judge.py | `test_two_points_with_the_same_title_need_two_rulings` | - | PASSED | 0.002 | Two points sharing a title each need their own ruling. |
| 179 | test_judge.py | `test_judge_model_cannot_mark_its_own_coverage` | - | PASSED | 0.006 | The coverage field is hidden from the judge model. |
| 180 | test_judge.py | `test_title_copied_with_its_detail_still_matches` | - | PASSED | 0.002 | A ruling titled 'title: detail' still matches its point (seen with a real model), but a different title does not. |
| 181 | test_judge.py | `test_the_report_shows_the_original_titles` | - | PASSED | 0.002 | Rulings are shown once, with the point's own title, even if the judge copied extra text or ruled twice (seen with a real model). |
| 182 | test_judge.py | `test_a_side_with_no_evidence_lists_no_points` | - | PASSED | 0.274 | A side may have no points at all; the debate, verdict and report still work. |
| 183 | test_openrouter.py | `test_openrouter_has_no_hidden_retries_and_a_time_limit` | - | PASSED | 0.152 | Hidden retries are off, a silent call gives up after two minutes, and all models share one speed limit. |
| 184 | test_openrouter.py | `test_a_refused_request_is_sent_once` | `429` | PASSED | 0.153 | A 'too many requests' or server error stops at once instead of using up more of the daily calls. |
| 185 | test_openrouter.py | `test_a_refused_request_is_sent_once` | `500` | PASSED | 0.153 | A 'too many requests' or server error stops at once instead of using up more of the daily calls. |
| 186 | test_openrouter.py | `test_a_refused_request_is_sent_once` | `503` | PASSED | 0.154 | A 'too many requests' or server error stops at once instead of using up more of the daily calls. |
| 187 | test_openrouter.py | `test_answer_format_can_be_chosen` | `function_calling-reply0-tool_choice-response_format` | PASSED | 0.169 | Both ways of asking for structured answers work with the real OpenRouter client (fake API on this machine). |
| 188 | test_openrouter.py | `test_answer_format_can_be_chosen` | `json_schema-reply1-response_format-tool_choice` | PASSED | 0.152 | Both ways of asking for structured answers work with the real OpenRouter client (fake API on this machine). |
| 189 | test_openrouter.py | `test_unknown_answer_format_is_refused` | - | PASSED | 0.003 | A mistyped answer format is refused with a message naming the setting. |
| 190 | test_openrouter.py | `test_unusable_reply_is_sent_back_and_the_agent_carries_on` | `bad0` | PASSED | 0.274 | An empty reply or a broken tool request is sent back, and the agent then does its research. |
| 191 | test_openrouter.py | `test_unusable_reply_is_sent_back_and_the_agent_carries_on` | `bad1` | PASSED | 0.280 | An empty reply or a broken tool request is sent back, and the agent then does its research. |
| 192 | test_openrouter.py | `test_unusable_reply_is_sent_back_and_the_agent_carries_on` | `bad2` | PASSED | 0.274 | An empty reply or a broken tool request is sent back, and the agent then does its research. |
| 193 | test_openrouter.py | `test_unusable_replies_use_up_the_budget_instead_of_looping` | - | PASSED | 0.230 | A model that keeps sending broken requests runs out of budget and must answer in text. |
| 194 | test_openrouter.py | `test_an_error_inside_a_normal_reply_is_reported` | `body0` | PASSED | 0.155 | An error hidden in a reply that looks successful is shown as an error. |
| 195 | test_openrouter.py | `test_an_error_inside_a_normal_reply_is_reported` | `body1` | PASSED | 0.151 | An error hidden in a reply that looks successful is shown as an error. |
| 196 | test_openrouter.py | `test_an_error_inside_a_normal_reply_is_reported` | `body2` | PASSED | 0.152 | An error hidden in a reply that looks successful is shown as an error. |
| 197 | test_openrouter.py | `test_a_reply_that_trickles_in_forever_is_cut_off` | - | PASSED | 0.670 | A reply that arrives a byte at a time is cut off at a time limit. |
| 198 | test_openrouter.py | `test_tests_cannot_see_the_owners_settings` | - | PASSED | 0.002 | Keys, provider addresses and tracing settings are cleared before any test runs. |
| 199 | test_openrouter.py | `test_a_crowded_free_model_is_explained` | - | PASSED | 0.162 | When a free model is overloaded, the message includes the provider's own explanation. |
| 200 | test_openrouter.py | `test_the_default_model_is_free_and_uses_the_format_it_passed_with` | - | PASSED | 0.228 | With no settings, the free default model is used with the answer format it passed our checks with; the owner's choice wins. |
| 201 | test_openrouter.py | `test_the_format_follows_the_model_that_answers_not_the_main_setting` | - | PASSED | 0.114 | A different moderator model does not inherit the main model's answer format. |
| 202 | test_openrouter.py | `test_a_missing_openrouter_key_is_named` | - | PASSED | 0.002 | Without a key, the error names the missing setting. |
| 203 | test_pages.py | `test_the_page_has_its_files` | - | PASSED | 0.002 | The page consists of four files and no packages. |
| 204 | test_pages.py | `test_nothing_is_loaded_from_outside` | `app.js` | PASSED | 0.006 | No outside fonts, scripts or trackers. |
| 205 | test_pages.py | `test_nothing_is_loaded_from_outside` | `index.html` | PASSED | 0.004 | No outside fonts, scripts or trackers. |
| 206 | test_pages.py | `test_nothing_is_loaded_from_outside` | `render.js` | PASSED | 0.004 | No outside fonts, scripts or trackers. |
| 207 | test_pages.py | `test_nothing_is_loaded_from_outside` | `style.css` | PASSED | 0.004 | No outside fonts, scripts or trackers. |
| 208 | test_pages.py | `test_text_can_never_become_code` | `app.js` | PASSED | 0.005 | The page's code has no way of turning text into HTML or code. |
| 209 | test_pages.py | `test_text_can_never_become_code` | `index.html` | PASSED | 0.003 | The page's code has no way of turning text into HTML or code. |
| 210 | test_pages.py | `test_text_can_never_become_code` | `render.js` | PASSED | 0.003 | The page's code has no way of turning text into HTML or code. |
| 211 | test_pages.py | `test_text_can_never_become_code` | `style.css` | PASSED | 0.003 | The page's code has no way of turning text into HTML or code. |
| 212 | test_pages.py | `test_the_page_is_labelled_for_phones_and_screen_readers` | - | PASSED | 0.003 | Language, screen width, menu label and announcements are set. |
| 213 | test_pages.py | `test_conditional_parts_never_print_false` | - | PASSED | 0.003 | A bug found in the browser: the word "false" appeared on the live page. |
| 214 | test_pages.py | `test_files_are_served_with_their_type` | `app.js-text/javascript` | PASSED | 0.206 | Scripts and styles are served with the right type, on Windows too. |
| 215 | test_pages.py | `test_files_are_served_with_their_type` | `style.css-text/css` | PASSED | 0.174 | Scripts and styles are served with the right type, on Windows too. |
| 216 | test_pages.py | `test_the_demo_site_runs_a_whole_debate_without_any_ai` | - | PASSED | 0.783 | The demo site runs a whole debate through the real server with a pretend AI. |
| 217 | test_pages.py | `test_the_pages_ask_for_no_code` | - | PASSED | 0.003 | Nobody needs an invite code. |
| 218 | test_pages.py | `test_visitors_read_trial_and_never_debate` | - | PASSED | 0.005 | The website and its messages say trial everywhere. |
| 219 | test_pages.py | `test_the_guide_explains_every_label_and_the_limits` | - | PASSED | 0.003 | The guide explains each label, the ratings, own keys and the limits. |
| 220 | test_pages.py | `test_old_links_to_the_about_page_open_the_guide` | - | PASSED | 0.002 | Old links to the About page open the guide. |
| 221 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `openrouter` | PASSED | 0.193 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 222 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `groq` | PASSED | 0.718 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 223 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `google_genai` | PASSED | 0.275 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 224 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `anthropic` | PASSED | 0.215 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 225 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `openai` | PASSED | 3.679 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 226 | test_providers.py | `test_no_source_retries_behind_our_back` | `openrouter-429` | PASSED | 0.154 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 227 | test_providers.py | `test_no_source_retries_behind_our_back` | `openrouter-503` | PASSED | 0.152 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 228 | test_providers.py | `test_no_source_retries_behind_our_back` | `groq-429` | PASSED | 0.152 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 229 | test_providers.py | `test_no_source_retries_behind_our_back` | `groq-503` | PASSED | 0.153 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 230 | test_providers.py | `test_no_source_retries_behind_our_back` | `google_genai-429` | PASSED | 0.121 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 231 | test_providers.py | `test_no_source_retries_behind_our_back` | `google_genai-503` | PASSED | 0.137 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 232 | test_providers.py | `test_no_source_retries_behind_our_back` | `anthropic-429` | PASSED | 0.077 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 233 | test_providers.py | `test_no_source_retries_behind_our_back` | `anthropic-503` | PASSED | 0.075 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 234 | test_providers.py | `test_no_source_retries_behind_our_back` | `openai-429` | PASSED | 0.076 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 235 | test_providers.py | `test_no_source_retries_behind_our_back` | `openai-503` | PASSED | 0.076 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 236 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `openrouter` | PASSED | 0.153 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 237 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `groq` | PASSED | 0.167 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 238 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `google_genai` | PASSED | 0.122 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 239 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `anthropic` | PASSED | 0.076 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 240 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `openai` | PASSED | 0.074 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 241 | test_providers.py | `test_a_missing_key_names_the_setting` | `openrouter` | PASSED | 0.004 | Without a key, the error names the setting to fill in. |
| 242 | test_providers.py | `test_a_missing_key_names_the_setting` | `groq` | PASSED | 0.004 | Without a key, the error names the setting to fill in. |
| 243 | test_providers.py | `test_a_missing_key_names_the_setting` | `google_genai` | PASSED | 0.002 | Without a key, the error names the setting to fill in. |
| 244 | test_providers.py | `test_a_missing_key_names_the_setting` | `anthropic` | PASSED | 0.003 | Without a key, the error names the setting to fill in. |
| 245 | test_providers.py | `test_a_missing_key_names_the_setting` | `openai` | PASSED | 0.004 | Without a key, the error names the setting to fill in. |
| 246 | test_providers.py | `test_an_unknown_source_lists_the_known_ones` | `nowhere:model` | PASSED | 0.004 | A mistyped source or a missing model name gives the list of sources. |
| 247 | test_providers.py | `test_an_unknown_source_lists_the_known_ones` | `some-model` | PASSED | 0.002 | A mistyped source or a missing model name gives the list of sources. |
| 248 | test_providers.py | `test_an_unknown_source_lists_the_known_ones` | `openrouter:` | PASSED | 0.002 | A mistyped source or a missing model name gives the list of sources. |
| 249 | test_providers.py | `test_only_a_tested_source_says_so` | - | PASSED | 0.003 | Only a source that has really been run is marked as tested. |
| 250 | test_providers.py | `test_a_callers_key_is_not_in_state_or_checkpoints` | - | PASSED | 0.811 | A caller's key is never stored with the debate. |
| 251 | test_providers.py | `test_two_runs_with_different_keys_do_not_mix` | - | PASSED | 2.009 | Two debates at the same time each use only their own key. |
| 252 | test_providers.py | `test_a_callers_run_never_falls_back_to_the_owners_models` | - | PASSED | 0.447 | A caller's debate never uses the owner's key, moderator or backup model. |
| 253 | test_providers.py | `test_a_caller_must_bring_both_a_model_and_a_key` | `half0` | PASSED | 0.121 | A model without a key, or a key without a model, is refused before anything is sent. |
| 254 | test_providers.py | `test_a_caller_must_bring_both_a_model_and_a_key` | `half1` | PASSED | 0.122 | A model without a key, or a key without a model, is refused before anything is sent. |
| 255 | test_providers.py | `test_a_lost_connection_is_tried_again` | `openrouter` | PASSED | 5.564 | With each source, a refused connection counts as worth another try. |
| 256 | test_providers.py | `test_a_lost_connection_is_tried_again` | `groq` | PASSED | 2.157 | With each source, a refused connection counts as worth another try. |
| 257 | test_providers.py | `test_a_lost_connection_is_tried_again` | `google_genai` | PASSED | 2.112 | With each source, a refused connection counts as worth another try. |
| 258 | test_providers.py | `test_a_lost_connection_is_tried_again` | `anthropic` | PASSED | 2.067 | With each source, a refused connection counts as worth another try. |
| 259 | test_providers.py | `test_a_lost_connection_is_tried_again` | `openai` | PASSED | 2.076 | With each source, a refused connection counts as worth another try. |
| 260 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `openrouter` | PASSED | 0.185 | With each source, the "Overloaded" status 529 counts as busy. |
| 261 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `groq` | PASSED | 0.153 | With each source, the "Overloaded" status 529 counts as busy. |
| 262 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `google_genai` | PASSED | 0.122 | With each source, the "Overloaded" status 529 counts as busy. |
| 263 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `anthropic` | PASSED | 0.077 | With each source, the "Overloaded" status 529 counts as busy. |
| 264 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `openai` | PASSED | 0.075 | With each source, the "Overloaded" status 529 counts as busy. |
| 265 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `openrouter` | PASSED | 0.168 | With each source, the waiting time in the reply is used. |
| 266 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `groq` | PASSED | 0.157 | With each source, the waiting time in the reply is used. |
| 267 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `google_genai` | PASSED | 0.122 | With each source, the waiting time in the reply is used. |
| 268 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `anthropic` | PASSED | 0.074 | With each source, the waiting time in the reply is used. |
| 269 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `openai` | PASSED | 0.085 | With each source, the waiting time in the reply is used. |
| 270 | test_providers.py | `test_geminis_requested_wait_is_read_from_its_message` | - | PASSED | 0.110 | Gemini's waiting time is read from its message. |
| 271 | test_providers.py | `test_a_used_up_allowance_is_not_tried_again` | `google_genai-GenerateRequestsPerDayPerProjectPerModel-FreeTier` | PASSED | 0.199 | A used-up daily limit (Gemini) or credit (ChatGPT) is not retried. |
| 272 | test_providers.py | `test_a_used_up_allowance_is_not_tried_again` | `openai-insufficient_quota` | PASSED | 0.092 | A used-up daily limit (Gemini) or credit (ChatGPT) is not retried. |
| 273 | test_providers.py | `test_a_wrong_key_names_the_real_setting` | `openrouter` | PASSED | 0.136 | A refused key names the right setting, and only for the owner's own key. |
| 274 | test_providers.py | `test_a_wrong_key_names_the_real_setting` | `groq` | PASSED | 0.135 | A refused key names the right setting, and only for the owner's own key. |
| 275 | test_providers.py | `test_a_wrong_key_names_the_real_setting` | `anthropic` | PASSED | 0.075 | A refused key names the right setting, and only for the owner's own key. |
| 276 | test_providers.py | `test_a_wrong_key_names_the_real_setting` | `openai` | PASSED | 0.077 | A refused key names the right setting, and only for the owner's own key. |
| 277 | test_roles.py | `test_one_model_plays_every_role_by_default` | - | PASSED | 0.836 | With no settings, one model does everything. |
| 278 | test_roles.py | `test_each_role_can_have_its_own_model` | - | PASSED | 1.101 | PRO, CON, judge and moderator each use the model set for them, in every request. |
| 279 | test_roles.py | `test_roles_that_are_not_set_use_the_main_model` | - | PASSED | 0.942 | Setting only the judge leaves the others on the main model. |
| 280 | test_roles.py | `test_a_caller_can_choose_roles_and_never_gets_the_owners` | - | PASSED | 1.034 | A caller's own role models are used with the caller's key; the owner's are ignored. |
| 281 | test_roles.py | `test_a_wrong_role_choice_is_refused_before_anything_is_sent` | `roles0-same source` | PASSED | 0.123 | An unknown role, or a model from another source than the key, is refused. |
| 282 | test_roles.py | `test_a_wrong_role_choice_is_refused_before_anything_is_sent` | `roles1-pro, con, judge, moderator` | PASSED | 0.123 | An unknown role, or a model from another source than the key, is refused. |
| 283 | test_roles.py | `test_roles_without_the_callers_own_model_are_refused` | - | PASSED | 0.122 | A caller cannot choose role models on the owner's key. |
| 284 | test_roles.py | `test_all_models_of_one_debate_share_one_speed_limit` | - | PASSED | 0.773 | Several models in one debate still keep to one calls-per-minute limit. |
| 285 | test_roles.py | `test_the_backup_plays_every_role` | - | PASSED | 1.447 | When the backup steps in, it replaces every model. |
| 286 | test_roles.py | `test_a_hosted_debate_uses_the_role_settings_too` | - | PASSED | 0.288 | The LangGraph server follows the same settings. |
| 287 | test_runner.py | `test_worst_case_matches_a_real_run` | `quick-both-1-28` | PASSED | 1.074 | The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart. |
| 288 | test_runner.py | `test_worst_case_matches_a_real_run` | `quick-both-2-34` | PASSED | 1.182 | The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart. |
| 289 | test_runner.py | `test_worst_case_matches_a_real_run` | `quick-pros-1-15` | PASSED | 0.623 | The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart. |
| 290 | test_runner.py | `test_worst_case_matches_a_real_run` | `standard-cons-1-27` | PASSED | 1.030 | The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart. |
| 291 | test_runner.py | `test_every_depth_has_a_worst_case` | - | PASSED | 0.002 | The limits for one round are 28, 44 and 76 calls (quick, standard, deep). |
| 292 | test_runner.py | `test_the_call_over_the_limit_is_never_sent` | - | PASSED | 0.387 | At the limit the next request is stopped before it leaves, even with both sides running. |
| 293 | test_runner.py | `test_a_busy_model_is_retried_and_recovers` | `429` | PASSED | 0.703 | A busy service is tried again after 5 and 15 seconds, and every try is counted. |
| 294 | test_runner.py | `test_a_busy_model_is_retried_and_recovers` | `503` | PASSED | 0.704 | A busy service is tried again after 5 and 15 seconds, and every try is counted. |
| 295 | test_runner.py | `test_it_gives_up_after_two_retries` | - | PASSED | 0.310 | Three tries at most. |
| 296 | test_runner.py | `test_errors_that_waiting_cannot_fix_are_not_retried` | `401-bad key` | PASSED | 0.308 | A wrong key, a bad request or a used-up daily allowance stops at once. |
| 297 | test_runner.py | `test_errors_that_waiting_cannot_fix_are_not_retried` | `400-bad request` | PASSED | 0.294 | A wrong key, a bad request or a used-up daily allowance stops at once. |
| 298 | test_runner.py | `test_errors_that_waiting_cannot_fix_are_not_retried` | `429-Rate limit exceeded: free-models-per-day` | PASSED | 0.280 | A wrong key, a bad request or a used-up daily allowance stops at once. |
| 299 | test_runner.py | `test_the_waiting_time_the_service_asks_for_is_respected` | `2-waited0` | PASSED | 0.326 | The service's own waiting time is used, unless it is over a minute. |
| 300 | test_runner.py | `test_the_waiting_time_the_service_asks_for_is_respected` | `60-waited1` | PASSED | 0.374 | The service's own waiting time is used, unless it is over a minute. |
| 301 | test_runner.py | `test_the_waiting_time_the_service_asks_for_is_respected` | `61-waited2` | PASSED | 0.385 | The service's own waiting time is used, unless it is over a minute. |
| 302 | test_runner.py | `test_the_waiting_time_the_service_asks_for_is_respected` | `soon-waited3` | PASSED | 0.481 | The service's own waiting time is used, unless it is over a minute. |
| 303 | test_runner.py | `test_a_timeout_is_not_retried` | - | PASSED | 0.002 | A call that already took two minutes is not repeated. |
| 304 | test_runner.py | `test_the_backup_takes_over_when_the_main_model_is_busy_at_the_start` | - | PASSED | 1.103 | If the main model is too busy to start, the backup runs the debate and the user is told. |
| 305 | test_runner.py | `test_the_backup_takes_over_when_the_main_model_is_used_up` | - | PASSED | 0.858 | If the main model's free calls run out at the start, the backup runs the debate. |
| 306 | test_runner.py | `test_the_backup_can_be_asked_for_at_once` | - | PASSED | 0.311 | The website can start a debate directly on the backup, without one call to the main model. |
| 307 | test_runner.py | `test_a_failure_halfway_does_not_restart_on_the_backup` | - | PASSED | 0.417 | A debate that already started is never restarted on another model. |
| 308 | test_runner.py | `test_a_wrong_key_does_not_switch_models` | - | PASSED | 0.293 | Only a busy model triggers the backup, not a wrong key. |
| 309 | test_runner.py | `test_an_odd_requested_wait_is_ignored` | `-1` | PASSED | 0.667 | A negative or meaningless waiting time falls back to our own. |
| 310 | test_runner.py | `test_an_odd_requested_wait_is_ignored` | `nan` | PASSED | 0.716 | A negative or meaningless waiting time falls back to our own. |
| 311 | test_runner.py | `test_an_odd_requested_wait_is_ignored` | `soon` | PASSED | 0.734 | A negative or meaningless waiting time falls back to our own. |
| 312 | test_runner.py | `test_there_is_always_one_round_and_room_for_it` | `0` | PASSED | 0.810 | Asking for 0 or fewer rounds runs one, with a call limit to match. |
| 313 | test_runner.py | `test_there_is_always_one_round_and_room_for_it` | `-1` | PASSED | 1.055 | Asking for 0 or fewer rounds runs one, with a call limit to match. |
| 314 | test_runner.py | `test_recovered_retries_do_not_use_up_the_debate` | - | PASSED | 1.849 | A run that needs every call still finishes after six busy replies; a seventh stops it. |
| 315 | test_score_claims.py | `test_every_rating_is_scored_by_the_fixed_rule` | `false-right0-unsure0-wrong0` | PASSED | 0.003 | Each rating counts as right, unsure or wrong by one fixed rule. |
| 316 | test_score_claims.py | `test_every_rating_is_scored_by_the_fixed_rule` | `true-right1-unsure1-wrong1` | PASSED | 0.004 | Each rating counts as right, unsure or wrong by one fixed rule. |
| 317 | test_score_claims.py | `test_every_rating_is_scored_by_the_fixed_rule` | `mixed-right2-unsure2-wrong2` | PASSED | 0.003 | Each rating counts as right, unsure or wrong by one fixed rule. |
| 318 | test_score_claims.py | `test_the_claims_file_is_balanced_and_sourced` | - | PASSED | 0.003 | Four false, four true and two mixed claims, each with a published source. |
| 319 | test_score_claims.py | `test_finished_claims_are_kept_and_not_asked_again` | - | PASSED | 0.040 | A stopped test goes on where it was, and no finished claim is asked again. |
| 320 | test_score_claims.py | `test_a_failure_is_recorded_without_its_details` | - | PASSED | 0.025 | Failures are recorded without texts that could hold a key. |
| 321 | test_score_claims.py | `test_results_of_changed_claims_are_never_mixed` | - | PASSED | 0.027 | After a claim or an answer changes, old results are refused. |
| 322 | test_score_claims.py | `test_a_debate_on_another_model_is_refused` | - | PASSED | 0.012 | A debate that ran on another model does not count. |
| 323 | test_score_claims.py | `test_the_run_stops_when_its_search_credits_are_spent` | - | PASSED | 0.016 | The test stops at its limit of search credits. |
| 324 | test_score_claims.py | `test_the_details_say_whether_the_answers_own_page_was_used` | - | PASSED | 0.003 | The result says whether the page with the published answer was used. |
| 325 | test_score_claims.py | `test_a_claim_taken_for_a_question_has_no_rating` | - | PASSED | 0.001 | A claim treated as an open question has no rating. |
| 326 | test_score_claims.py | `test_the_summary_counts_instead_of_giving_percentages` | - | PASSED | 0.027 | The summary counts claims, with and without research. |
| 327 | test_server.py | `test_langgraph_json_points_at_real_factories` | - | PASSED | 0.002 | Both graphs named in langgraph.json exist and can be called. |
| 328 | test_server.py | `test_langgraph_json_allows_the_same_state_types_as_the_cli` | - | PASSED | 0.001 | The server config and the CLI allow the same stored types. |
| 329 | test_server.py | `test_langgraph_json_contains_no_secrets` | - | PASSED | 0.002 | langgraph.json carries no environment values. |
| 330 | test_server.py | `test_hosted_debate_runs_from_a_question_alone` | - | PASSED | 0.250 | A hosted run needs only a question, and the graph brings no checkpointer of its own. |
| 331 | test_server.py | `test_hosted_callers_cannot_exceed_the_round_limit` | `1000` | PASSED | 0.221 | Callers cannot raise the round cap, whatever they send. |
| 332 | test_server.py | `test_hosted_callers_cannot_exceed_the_round_limit` | `0` | PASSED | 0.228 | Callers cannot raise the round cap, whatever they send. |
| 333 | test_server.py | `test_hosted_callers_cannot_exceed_the_round_limit` | `None` | PASSED | 0.231 | Callers cannot raise the round cap, whatever they send. |
| 334 | test_server.py | `test_hosted_callers_cannot_exceed_the_round_limit` | `-5` | PASSED | 0.207 | Callers cannot raise the round cap, whatever they send. |
| 335 | test_server.py | `test_hosted_callers_can_only_set_the_public_inputs` | - | PASSED | 0.198 | Callers cannot inject internal state; only question, mode and max_rounds are accepted. |
| 336 | test_server.py | `test_hosted_review_pauses_and_resumes` | - | PASSED | 0.192 | The review graph pauses, accepts an edited proposition and finishes. |
| 337 | test_server.py | `test_second_debate_on_the_same_thread_starts_clean` | - | PASSED | 0.364 | A second question on one thread does not inherit the first debate. |
| 338 | test_server.py | `test_one_sided_run_does_not_keep_an_old_verdict` | - | PASSED | 0.282 | A one-sided run after a full debate does not keep the old verdict. |
| 339 | test_server.py | `test_depth_comes_from_the_environment` | - | PASSED | 0.002 | Hosted depth comes from DEBATE_DEPTH and defaults to standard. |
| 340 | test_server.py | `test_question_only_run_uses_the_cli_defaults` | - | PASSED | 0.607 | With only a question, the CLI and the server use the same depth and rounds and produce the same result. |
| 341 | test_server.py | `test_hosted_abort_ends_without_research` | - | PASSED | 0.150 | Aborting a hosted review ends the run before any research. |
| 342 | test_server.py | `test_cli_graph_keeps_its_own_checkpointer` | - | PASSED | 0.132 | The CLI graph still has its in-memory checkpointer. |
| 343 | test_source_links.py | `test_links_survive_a_report_that_only_names_its_sources` | - | PASSED | 0.262 | If the researcher names a source without its address, the point still gets the link of the opened page. |
| 344 | test_source_links.py | `test_the_instruction_allows_the_list_of_opened_pages` | - | PASSED | 0.002 | The instruction no longer forbids using the program's own list of opened pages. |
| 345 | test_source_links.py | `test_a_page_record_says_how_the_page_begins` | - | PASSED | 0.004 | The record of an opened page includes its beginning, to recognise it by. |
| 346 | test_source_links.py | `test_a_result_without_any_read_page_says_so` | `both` | PASSED | 0.524 | A result where no point has an opened page carries a clear warning, and a log line. |
| 347 | test_source_links.py | `test_a_result_without_any_read_page_says_so` | `pros` | PASSED | 0.301 | A result where no point has an opened page carries a clear warning, and a log line. |
| 348 | test_source_links.py | `test_forgotten_links_are_asked_for_once_more` | - | PASSED | 0.249 | If no point links to an opened page, the model is asked once more, and only once. |
| 349 | test_source_links.py | `test_a_worse_second_answer_does_not_replace_the_first` | `fewer` | PASSED | 0.273 | An unusable or shorter second answer does not lose the first list. |
| 350 | test_source_links.py | `test_a_worse_second_answer_does_not_replace_the_first` | `broken` | PASSED | 0.272 | An unusable or shorter second answer does not lose the first list. |
| 351 | test_source_links.py | `test_a_supported_link_reaches_the_judge_with_its_passage` | - | PASSED | 0.193 | The judge sees each supporting passage, marked as untrusted text. |
| 352 | test_source_links.py | `test_a_related_page_is_not_a_verified_source_for_the_judge` | - | PASSED | 0.243 | The judge is told that a related page proves nothing. |
| 353 | test_source_links.py | `test_a_page_that_does_not_fit_loses_its_link` | - | PASSED | 0.226 | A page that does not fit disappears from the debate. |
| 354 | test_source_links.py | `test_a_failed_check_does_not_end_the_debate` | `error0` | PASSED | 0.230 | If the check fails, the debate goes on and the links say so. |
| 355 | test_source_links.py | `test_a_failed_check_does_not_end_the_debate` | `error1` | PASSED | 0.244 | If the check fails, the debate goes on and the links say so. |
| 356 | test_source_links.py | `test_a_stopped_debate_stops_in_the_check_too` | - | PASSED | 0.205 | A stopped debate also stops during the check. |
| 357 | test_source_links.py | `test_the_checker_sees_only_the_cited_pages_marked_as_untrusted` | - | PASSED | 0.286 | The checker gets only the pages that are cited, marked as untrusted. |
| 358 | test_source_links.py | `test_the_report_shows_what_was_found` | `direct-shown0` | PASSED | 0.270 | The report shows passages, related pages and unchecked links. |
| 359 | test_source_links.py | `test_the_report_shows_what_was_found` | `related-unverified<br>related page: [1](https://example.com/a)` | PASSED | 0.218 | The report shows passages, related pages and unchecked links. |
| 360 | test_source_links.py | `test_the_report_shows_what_was_found` | `none-\| unverified \|` | PASSED | 0.228 | The report shows passages, related pages and unchecked links. |
| 361 | test_source_links.py | `test_the_report_shows_what_was_found` | `answer3-[1](https://example.com/a) (read, not checked)` | PASSED | 0.259 | The report shows passages, related pages and unchecked links. |
| 362 | test_source_links.py | `test_without_links_nothing_is_checked` | - | PASSED | 0.263 | No call is spent when there is nothing to check. |
| 363 | test_source_links.py | `test_a_page_cannot_pretend_to_be_another_page` | - | PASSED | 0.003 | A page cannot pretend to contain other pages. |
| 364 | test_source_links.py | `test_a_page_cited_twice_is_listed_once` | - | PASSED | 0.280 | The same address in other spellings is one source. |
| 365 | test_source_links.py | `test_addresses_that_differ_only_in_capitals_are_different_pages` | - | PASSED | 0.001 | Two addresses that differ only in capital letters are not mixed up. |
| 366 | test_source_links.py | `test_a_page_cannot_put_a_live_link_into_the_report` | - | PASSED | 0.003 | Text from a page cannot become a link in the report. |
| 367 | test_sources.py | `test_fetched_url_is_verified` | - | PASSED | 0.031 | A page that fetch_page really read counts as verified. |
| 368 | test_sources.py | `test_url_only_in_search_results_is_not_verified` | - | PASSED | 0.044 | A URL that only appeared in search results is listed as search-only. |
| 369 | test_sources.py | `test_link_inside_a_fetched_page_counts_as_neither` | - | PASSED | 0.038 | A link inside a fetched page is neither verified nor search-only. |
| 370 | test_sources.py | `test_invented_url_whose_fetch_fails_counts_as_neither` | - | PASSED | 0.035 | An invented URL whose fetch fails is dropped, and the failed call is not credited. |
| 371 | test_sources.py | `test_search_result_whose_fetch_fails_stays_search_only` | - | PASSED | 0.050 | A search result that could not be opened stays search-only. |
| 372 | test_sources.py | `test_unknown_tool_and_tool_without_a_record_count_for_nothing` | - | PASSED | 0.044 | Tools that do not exist or report no success record prove nothing. |
| 373 | test_sources.py | `test_model_cannot_set_search_only_urls_itself` | - | PASSED | 0.005 | The search-only field is hidden from the model and overwritten by code. |
| 374 | test_sources.py | `test_judge_and_report_show_the_two_levels_separately` | - | PASSED | 0.277 | The judge's brief and the report both label verified and search-only sources. |
| 375 | test_sources.py | `test_point_without_sources_is_labelled_for_the_judge` | - | PASSED | 0.002 | A point with no source is marked NO VERIFIED SOURCE for the judge. |
| 376 | test_sources.py | `test_real_fetch_page_reports_success_and_failure` | - | PASSED | 0.007 | The real fetch_page tool records success only when it got readable text (HTTP layer replaced). |
| 377 | test_sources.py | `test_real_fetch_page_reports_blocked_url_as_failure` | - | PASSED | 0.004 | A blocked private address is recorded as a failed fetch. |
| 378 | test_sources.py | `test_real_web_search_reports_result_urls_only` | `results0-expected0` | PASSED | 0.013 | The real web_search tool records result URLs only, not URLs inside snippets (search library replaced). |
| 379 | test_sources.py | `test_real_web_search_reports_result_urls_only` | `results1-expected1` | PASSED | 0.005 | The real web_search tool records result URLs only, not URLs inside snippets (search library replaced). |
| 380 | test_sources.py | `test_real_web_search_reports_result_urls_only` | `None-expected2` | PASSED | 0.005 | The real web_search tool records result URLs only, not URLs inside snippets (search library replaced). |
| 381 | test_sources.py | `test_real_calculator_reports_success_and_failure` | - | PASSED | 0.004 | The calculator records success or failure correctly. |
| 382 | test_store.py | `test_calls_are_reserved_and_the_unused_ones_come_back` | `sqlite` | PASSED | 0.132 | A debate reserves its worst case and gives back what it did not use. |
| 383 | test_store.py | `test_two_starts_in_the_same_moment_cannot_pass_the_limit` | `sqlite` | PASSED | 0.215 | Eight starts at once cannot reserve more calls than are left. |
| 384 | test_store.py | `test_a_debate_is_only_settled_once` | `sqlite` | PASSED | 0.102 | Finishing twice does not give calls back twice. |
| 385 | test_store.py | `test_a_new_day_starts_full_and_late_refunds_go_to_the_old_day` | `sqlite` | PASSED | 0.097 | The allowance resets at midnight UTC, and a late refund does not inflate the new day. |
| 386 | test_store.py | `test_debates_on_a_visitors_key_reserve_nothing` | `sqlite` | PASSED | 0.087 | A visitor's own key never uses the site's allowance. |
| 387 | test_store.py | `test_steps_are_kept_in_order` | `sqlite` | PASSED | 0.111 | Progress is saved step by step. |
| 388 | test_store.py | `test_a_debate_that_reports_is_left_alone_by_another_copy_of_the_site` | `sqlite` | PASSED | 0.208 | During an update, the new copy of the site leaves the old copy's debate alone. |
| 389 | test_store.py | `test_reading_a_debate_that_went_silent_calls_it_interrupted` | `sqlite` | PASSED | 0.103 | After a crash, the waiting visitor is told, and the unused calls return. |
| 390 | test_store.py | `test_a_copy_ends_its_own_debate_at_once` | `sqlite` | PASSED | 0.126 | A site that stops ends only its own debate. |
| 391 | test_store.py | `test_a_late_result_replaces_interrupted_and_counts_its_calls_once` | `sqlite` | PASSED | 0.173 | A finished debate is kept even if a database failure made it look dead. |
| 392 | test_store.py | `test_a_restart_marks_running_debates_and_returns_their_unused_calls` | `sqlite` | PASSED | 0.172 | After a restart, a half-done debate is "interrupted" and its unused calls return. |
| 393 | test_store.py | `test_old_debates_are_deleted` | `sqlite` | PASSED | 0.126 | Debates are deleted after 30 days. |
| 394 | test_store.py | `test_ids_cannot_be_guessed` | `sqlite` | PASSED | 0.845 | Private links are long and random. |
| 395 | test_store.py | `test_a_hosted_postgres_address_is_understood` | - | PASSED | 0.002 | A host's Postgres address is turned into the form our library needs. Postgres itself is not tested here. |
| 396 | test_store.py | `test_database_errors_do_not_repeat_what_was_being_saved` | `sqlite` | PASSED | 0.066 | A database error does not contain the topic. |
| 397 | test_store.py | `test_a_character_postgres_refuses_is_removed` | `sqlite` | PASSED | 0.113 | The NUL character, which Postgres refuses, is removed from everything saved. |
| 398 | test_store.py | `test_a_silent_postgres_is_given_up_on_quickly` | - | PASSED | 0.003 | The site waits at most 5 seconds for a database connection. |
| 399 | test_store.py | `test_a_result_is_kept_when_the_debate_is_ended_in_the_same_moment` | `sqlite` | PASSED | 0.133 | A result is saved even if another request ends the debate in the same moment. |
| 400 | test_store.py | `test_a_database_that_was_away_at_the_start_is_used_when_it_returns` | - | PASSED | 0.051 | A database that comes back is used without a restart. |
| 401 | test_structured.py | `test_claude_gets_a_json_schema_and_no_forced_tool` | - | PASSED | 0.086 | The real Anthropic client sends a JSON schema, not a forced tool call (fake API on this machine). |
| 402 | test_structured.py | `test_out_of_range_score_is_retried_once_with_the_reason` | - | PASSED | 0.091 | A reply that breaks the schema, such as a score of 11, is retried once with the reason. |
| 403 | test_structured.py | `test_second_bad_reply_raises_instead_of_looping` | - | PASSED | 0.090 | A second bad reply stops with an error instead of looping. |
| 404 | test_structured.py | `test_other_providers_keep_their_own_default_method` | - | PASSED | 0.004 | Non-Anthropic models keep LangChain's default method. |
| 405 | test_structured.py | `test_missing_reply_counts_as_a_bad_reply` | - | PASSED | 0.007 | An empty reply is treated as a bad reply and retried once. |
| 406 | test_support.py | `test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence` | `A study of 1,200 people found no harm-A study of 1,200 people found no harm at all.` | PASSED | 0.005 | A found passage is shown in the page's own words, as a whole sentence, so that nothing is twisted. |
| 407 | test_support.py | `test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence` | `claims warning  AGAINST "eating" banana with milk-claims warning against \u201ceating\u201d banana with milk.` | PASSED | 0.004 | A found passage is shown in the page's own words, as a whole sentence, so that nothing is twisted. |
| 408 | test_support.py | `test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence` | `the mixture is a cause of poisoning-It is not true that the mixture is a cause of poisoning.` | PASSED | 0.004 | A found passage is shown in the page's own words, as a whole sentence, so that nothing is twisted. |
| 409 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `A study of 1,300 people found no harm` | PASSED | 0.003 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 410 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `the mixture is the cause of poisoning` | PASSED | 0.003 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 411 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `effective against the common flu virus` | PASSED | 0.003 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 412 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `` | PASSED | 0.003 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 413 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `...` | PASSED | 0.002 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 414 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `no harm` | PASSED | 0.003 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 415 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `A study of 1,200 people ... is a cause of poisoning` | PASSED | 0.003 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 416 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `passage7` | PASSED | 0.004 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 417 | test_support.py | `test_languages_without_spaces_work` | - | PASSED | 0.003 | Chinese and Hindi passages are found too, and one changed vowel sign is noticed. |
| 418 | test_support.py | `test_a_page_without_sentences_is_not_copied_whole` | - | PASSED | 0.013 | A page without full stops is not copied whole. |
| 419 | test_support.py | `test_a_supported_link_stays_with_its_passage` | - | PASSED | 0.004 | A supporting page keeps its link, with the passage. |
| 420 | test_support.py | `test_a_related_page_is_kept_apart` | - | PASSED | 0.003 | A page about something similar is listed apart. |
| 421 | test_support.py | `test_a_link_without_a_real_passage_is_removed` | `check0` | PASSED | 0.002 | A link without a passage that is really on that page is removed. |
| 422 | test_support.py | `test_a_link_without_a_real_passage_is_removed` | `check1` | PASSED | 0.002 | A link without a passage that is really on that page is removed. |
| 423 | test_support.py | `test_a_link_without_a_real_passage_is_removed` | `check2` | PASSED | 0.002 | A link without a passage that is really on that page is removed. |
| 424 | test_support.py | `test_a_link_without_a_real_passage_is_removed` | `check3` | PASSED | 0.003 | A link without a passage that is really on that page is removed. |
| 425 | test_support.py | `test_a_skipped_link_stays_unchecked_and_odd_numbers_are_ignored` | - | PASSED | 0.002 | A link the checker forgot counts as not checked, and invented numbers are ignored. |
| 426 | test_support.py | `test_a_page_the_point_did_not_cite_is_not_added` | - | PASSED | 0.002 | The checker cannot add links. |
| 427 | test_support.py | `test_the_model_cannot_claim_support_itself` | - | PASSED | 0.024 | The field for passages is hidden from the model that writes the points. |
| 428 | test_support.py | `test_the_page_a_model_read_is_kept_for_the_check` | - | PASSED | 0.004 | The check uses exactly the text the model saw. |
| 429 | test_support.py | `test_an_abbreviation_does_not_cut_a_denial_away` | `Intro. It is not true, according to Dr. Smith, that bananas with milk cause fatal poisoning. End.` | PASSED | 0.003 | "It is not true, according to Dr. Smith, that ..." keeps its beginning. |
| 430 | test_support.py | `test_an_abbreviation_does_not_cut_a_denial_away` | `page1` | PASSED | 0.002 | "It is not true, according to Dr. Smith, that ..." keeps its beginning. |
| 431 | test_support.py | `test_an_abbreviation_does_not_cut_a_denial_away` | `page2` | PASSED | 0.003 | "It is not true, according to Dr. Smith, that ..." keeps its beginning. |
| 432 | test_support.py | `test_an_abbreviation_does_not_cut_a_denial_away` | `Intro. It is false (see approx. five studies) that bananas with milk cause fatal poisoning. End.` | PASSED | 0.003 | "It is not true, according to Dr. Smith, that ..." keeps its beginning. |
| 433 | test_support.py | `test_a_passage_that_had_to_be_cut_says_so` | - | PASSED | 0.006 | Three dots show where a very long sentence was cut. |
| 434 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `It was tested and found to be safe-It was tested [1] and found [23] to be safe.` | PASSED | 0.003 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 435 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `The study found no harm in people-The [study](https://x.example/abc_(d)?e=1) found **no harm** in people.` | PASSED | 0.004 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 436 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `Die Lebensmittel sind nicht giftig-Die Lebens\xadmittel sind nicht\u200b giftig.` | PASSED | 0.003 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 437 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d-\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0651\u0650\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d` | PASSED | 0.002 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 438 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `about 1200 people were asked today-about 1,200 people were asked today` | PASSED | 0.004 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 439 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2-\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2\u3002` | PASSED | 0.003 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 440 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `It is not a hoax.-It is not a hoax.` | PASSED | 0.003 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 441 | test_support.py | `test_other_numbers_and_scattered_words_do_not_count` | `It fell by 3-5 percent in total-It fell by 3.5 percent in total` | PASSED | 0.004 | 3-5 is not 3.5, 5 is not -5, and words far apart are not a passage. |
| 442 | test_support.py | `test_other_numbers_and_scattered_words_do_not_count` | `prices changed by 5 percent last year-prices changed by -5 percent last year` | PASSED | 0.003 | 3-5 is not 3.5, 5 is not -5, and words far apart are not a passage. |
| 443 | test_support.py | `test_other_numbers_and_scattered_words_do_not_count` | `prices changed by 35 percent last year-prices changed by 3.5 percent last year` | PASSED | 0.003 | 3-5 is not 3.5, 5 is not -5, and words far apart are not a passage. |
| 444 | test_support.py | `test_other_numbers_and_scattered_words_do_not_count` | `bananas with milk are perfectly safe-page3` | PASSED | 0.004 | 3-5 is not 3.5, 5 is not -5, and words far apart are not a passage. |
| 445 | test_support.py | `test_a_second_answer_with_a_real_passage_counts` | `first0` | PASSED | 0.004 | If the checker answers twice about a link, the answer with a real passage counts. |
| 446 | test_support.py | `test_a_second_answer_with_a_real_passage_counts` | `first1` | PASSED | 0.003 | If the checker answers twice about a link, the answer with a real passage counts. |
| 447 | test_support.py | `test_a_missing_passage_may_be_null` | - | PASSED | 0.002 | "No passage" may be written as an empty value. |
| 448 | test_tools.py | `test_calculator_basic` | - | PASSED | 0.004 | Correct arithmetic and output format for (1200 * 0.18) / 12. |
| 449 | test_tools.py | `test_calculator_rejects_unsafe` | `__import__('os').system('id')` | PASSED | 0.003 | Malicious or invalid input is rejected with an error message instead of being executed. |
| 450 | test_tools.py | `test_calculator_rejects_unsafe` | `open('x')` | PASSED | 0.003 | Malicious or invalid input is rejected with an error message instead of being executed. |
| 451 | test_tools.py | `test_calculator_rejects_unsafe` | `2 ** 100000` | PASSED | 0.004 | Malicious or invalid input is rejected with an error message instead of being executed. |
| 452 | test_tools.py | `test_calculator_rejects_unsafe` | `a + 1` | PASSED | 0.004 | Malicious or invalid input is rejected with an error message instead of being executed. |
| 453 | test_tools.py | `test_calculator_result_too_large_to_format_is_an_error_not_a_crash` | - | PASSED | 0.002 | (10**100)**4 returns an error string instead of crashing the run. |
| 454 | test_tools.py | `test_calculator_refuses_huge_results_before_computing_them` | `(10**100)**100` | PASSED | 0.003 | Results too big to compute safely are refused up front, so a nested power cannot hang the run. |
| 455 | test_tools.py | `test_calculator_refuses_huge_results_before_computing_them` | `(10**100)**30 * (10**100)**30` | PASSED | 0.003 | Results too big to compute safely are refused up front, so a nested power cannot hang the run. |
| 456 | test_tools.py | `test_calculator_refuses_huge_results_before_computing_them` | `((((10**100)**100)**100)**100)**100` | PASSED | 0.004 | Results too big to compute safely are refused up front, so a nested power cannot hang the run. |
| 457 | test_tools.py | `test_calculator_refuses_huge_results_before_computing_them` | `(-(10**100))**100` | PASSED | 0.004 | Results too big to compute safely are refused up front, so a nested power cannot hang the run. |
| 458 | test_tools.py | `test_calculator_still_allows_large_intermediate_values` | - | PASSED | 0.003 | The size limit does not break ordinary arithmetic, fractions or growth rates. |
| 459 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `file:///etc/passwd` | PASSED | 0.003 | Unsafe URLs are refused before any request is made. |
| 460 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `ftp://example.com/x` | PASSED | 0.002 | Unsafe URLs are refused before any request is made. |
| 461 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `http://127.0.0.1:8000/` | PASSED | 0.003 | Unsafe URLs are refused before any request is made. |
| 462 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `http://localhost/admin` | PASSED | 0.006 | Unsafe URLs are refused before any request is made. |
| 463 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `http://169.254.169.254/latest/meta-data` | PASSED | 0.002 | Unsafe URLs are refused before any request is made. |
| 464 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `not a url` | PASSED | 0.003 | Unsafe URLs are refused before any request is made. |
| 465 | test_tools.py | `test_fetch_page_malformed_url_is_an_error_not_a_crash` | `http://example.com:99999/` | PASSED | 0.003 | Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising. |
| 466 | test_tools.py | `test_fetch_page_malformed_url_is_an_error_not_a_crash` | `http://127.0.0.1:99999/` | PASSED | 0.004 | Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising. |
| 467 | test_tools.py | `test_fetch_page_malformed_url_is_an_error_not_a_crash` | `http://[bad/` | PASSED | 0.004 | Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising. |
| 468 | test_tools.py | `test_fetch_page_malformed_url_is_an_error_not_a_crash` | `http://aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.com/` | PASSED | 0.004 | Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising. |
| 469 | test_tools.py | `test_html_to_text_strips_scripts_and_nav` | - | PASSED | 0.002 | Script and navigation text is removed from a page; the real title and body text are kept. |
| 470 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `openrouter` | PASSED | 0.146 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 471 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `groq` | PASSED | 0.154 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 472 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `google_genai` | PASSED | 0.123 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 473 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `anthropic` | PASSED | 0.079 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 474 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `openai` | PASSED | 0.074 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 475 | test_visitors.py | `test_a_visitors_answer_format_is_theirs` | - | PASSED | 0.230 | The owner's answer-format setting is not used for a visitor's model. |
| 476 | test_visitors.py | `test_when_one_side_fails_the_other_stops_too` | - | PASSED | 0.947 | When PRO is refused for good, CON stops, and the real reason is shown. |
| 477 | test_visitors.py | `test_a_stopped_debate_makes_no_more_calls` | - | PASSED | 0.372 | After a stop signal, no further request is sent. |
| 478 | test_visitors.py | `test_a_wait_ends_as_soon_as_the_debate_is_stopped` | - | PASSED | 0.215 | Waiting for a busy model ends at once when the debate is stopped. |
| 479 | test_visitors.py | `test_text_from_outside_cannot_break_the_report` | - | PASSED | 0.004 | HTML in titles and unusual links cannot break or hide parts of the report. |
| 480 | test_web.py | `test_tavily_is_used_when_a_key_is_set` | - | PASSED | 0.115 | With a key, Tavily is asked, at its cheapest setting, and the backup is not. |
| 481 | test_web.py | `test_sites_limit_the_search` | - | PASSED | 0.105 | A search can be limited to chosen sites; look-alike addresses are dropped. |
| 482 | test_web.py | `test_a_refused_key_falls_back` | `reply0` | PASSED | 0.154 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 483 | test_web.py | `test_a_refused_key_falls_back` | `reply1` | PASSED | 0.183 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 484 | test_web.py | `test_a_refused_key_falls_back` | `reply2` | PASSED | 0.168 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 485 | test_web.py | `test_a_refused_key_falls_back` | `reply3` | PASSED | 0.156 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 486 | test_web.py | `test_a_refused_key_falls_back` | `reply4` | PASSED | 0.168 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 487 | test_web.py | `test_a_refused_key_falls_back` | `reply5` | PASSED | 0.171 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 488 | test_web.py | `test_a_refused_key_falls_back` | `reply6` | PASSED | 0.154 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 489 | test_web.py | `test_a_refused_key_falls_back` | `reply7` | PASSED | 0.168 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 490 | test_web.py | `test_nothing_found_is_not_a_failure` | - | PASSED | 0.005 | Finding nothing is reported as 'no results', not as an error. |
| 491 | test_web.py | `test_both_engines_failing_is_a_normal_tool_error` | - | PASSED | 0.116 | If both searches fail, the agent gets an error message without any key in it, and the debate goes on. |
| 492 | test_web.py | `test_connects_only_to_the_address_that_was_checked` | - | PASSED | 0.123 | A site that passes the check and then switches to a private address is refused at the moment of connecting. |
| 493 | test_web.py | `test_a_redirect_to_a_private_address_is_refused` | - | PASSED | 0.138 | A public page cannot redirect the reader to a private address. |
| 494 | test_web.py | `test_proxy_settings_cannot_bypass_the_check` | - | PASSED | 0.060 | Proxy settings on the computer are ignored, because a proxy would do its own unchecked lookup. |
| 495 | test_web.py | `test_a_page_is_read_directly_when_possible` | - | PASSED | 0.154 | A normal page is read directly, without using Tavily credits. |
| 496 | test_web.py | `test_a_page_that_refuses_us_is_read_by_the_second_reader` | `page0` | PASSED | 0.336 | A page that blocks our reader, or has no text without JavaScript, is read through Tavily if its key is set. |
| 497 | test_web.py | `test_a_page_that_refuses_us_is_read_by_the_second_reader` | `page1` | PASSED | 0.293 | A page that blocks our reader, or has no text without JavaScript, is read through Tavily if its key is set. |
| 498 | test_web.py | `test_login_and_payment_pages_are_not_worked_around` | `401` | PASSED | 0.156 | Pages that ask for a login or payment are left alone. |
| 499 | test_web.py | `test_login_and_payment_pages_are_not_worked_around` | `402` | PASSED | 0.153 | Pages that ask for a login or payment are left alone. |
| 500 | test_web.py | `test_a_failed_second_reader_is_a_normal_tool_error` | `reply0` | PASSED | 0.214 | If the second reader fails too, the agent gets the page's own error, without any key. |
| 501 | test_web.py | `test_a_failed_second_reader_is_a_normal_tool_error` | `reply1` | PASSED | 0.216 | If the second reader fails too, the agent gets the page's own error, without any key. |
| 502 | test_web.py | `test_a_failed_second_reader_is_a_normal_tool_error` | `reply2` | PASSED | 0.216 | If the second reader fails too, the agent gets the page's own error, without any key. |
| 503 | test_web.py | `test_a_failed_second_reader_is_a_normal_tool_error` | `reply3` | PASSED | 0.260 | If the second reader fails too, the agent gets the page's own error, without any key. |
| 504 | test_web.py | `test_a_file_that_is_not_text_goes_to_the_second_reader` | - | PASSED | 0.304 | A PDF is not read as junk text; the second reader gets it. |
| 505 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `64:ff9b::a00:1-False` | PASSED | 0.003 | Old and translated IPv6 forms of private addresses are refused. |
| 506 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `64:ff9b::808:808-True` | PASSED | 0.003 | Old and translated IPv6 forms of private addresses are refused. |
| 507 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `fec0::1-False` | PASSED | 0.003 | Old and translated IPv6 forms of private addresses are refused. |
| 508 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `::127.0.0.1-False` | PASSED | 0.003 | Old and translated IPv6 forms of private addresses are refused. |
| 509 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `2606:4700::1111-True` | PASSED | 0.003 | Old and translated IPv6 forms of private addresses are refused. |

## 5. Raw pytest output

Local folder paths are shortened and the line naming the temporary results file is removed; nothing else is changed.

```text
============================= test session starts =============================
platform win32 -- Python 3.13.18, pytest-9.2.0, pluggy-1.7.0 -- python
rootdir: courtroom
plugins: anyio-4.16.0, langsmith-0.18.3
collecting ... collected 509 items

tests/test_api.py::test_anyone_can_start_a_debate PASSED                 [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes0] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes1] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes2] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes3] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes4] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes5] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes6] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes7] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes8] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes9] PASSED [  2%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes10] PASSED [  2%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes11] PASSED [  2%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes12] PASSED [  2%]
tests/test_api.py::test_a_visitors_ai_reaches_the_debate PASSED          [  2%]
tests/test_api.py::test_an_instagram_link_asks_for_the_text[https://www.instagram.com/p/abc/] PASSED [  3%]
tests/test_api.py::test_an_instagram_link_asks_for_the_text[instagram.com/reel/xyz] PASSED [  3%]
tests/test_api.py::test_an_instagram_link_asks_for_the_text[ https://instagr.am/p/1 ] PASSED [  3%]
tests/test_api.py::test_busy_and_used_up_are_explained[error0-409-One trial is running] PASSED [  3%]
tests/test_api.py::test_busy_and_used_up_are_explained[error1-429-used up] PASSED [  3%]
tests/test_api.py::test_an_unknown_debate_is_not_found PASSED            [  4%]
tests/test_api.py::test_the_report_can_be_downloaded_when_it_is_ready PASSED [  4%]
tests/test_api.py::test_status_says_whether_free_debates_are_open PASSED [  4%]
tests/test_api.py::test_a_full_debate_that_does_not_fit_suggests_a_one_sided_one PASSED [  4%]
tests/test_api.py::test_sources_are_listed_with_what_was_really_tested PASSED [  4%]
tests/test_api.py::test_the_model_check_uses_only_the_visitors_key PASSED [  5%]
tests/test_api.py::test_large_requests_are_refused[9000-422] PASSED      [  5%]
tests/test_api.py::test_large_requests_are_refused[11000-413] PASSED     [  5%]
tests/test_api.py::test_a_large_request_without_a_stated_size_is_refused_too PASSED [  5%]
tests/test_api.py::test_every_reply_has_the_security_headers PASSED      [  5%]
tests/test_api.py::test_the_documentation_pages_are_off PASSED           [  6%]
tests/test_api.py::test_neither_key_nor_topic_is_logged PASSED           [  6%]
tests/test_api.py::test_health PASSED                                    [  6%]
tests/test_api.py::test_a_database_failure_is_explained PASSED           [  6%]
tests/test_api.py::test_a_host_may_check_with_head[/] PASSED             [  6%]
tests/test_api.py::test_a_host_may_check_with_head[/health] PASSED       [  7%]
tests/test_api.py::test_openrouters_own_count_is_asked_for_free_models_only[data0-7] PASSED [  7%]
tests/test_api.py::test_openrouters_own_count_is_asked_for_free_models_only[data1-None] PASSED [  7%]
tests/test_api.py::test_an_unexpected_error_has_our_message_and_headers PASSED [  7%]
tests/test_api.py::test_a_hosted_site_starts_with_all_its_settings PASSED [  7%]
tests/test_api.py::test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value[DATABASE_URL-] PASSED [  8%]
tests/test_api.py::test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value[DATABASE_URL-sqlite:///PRIVATE.db] PASSED [  8%]
tests/test_api.py::test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value[DATABASE_URL-psql 'postgresql://u:PRIVATE@h/d'] PASSED [  8%]
tests/test_api.py::test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value[OPENROUTER_API_KEY-] PASSED [  8%]
tests/test_api.py::test_an_unreadable_database_address_is_explained_without_showing_it PASSED [  8%]
tests/test_api.py::test_a_refused_database_password_stops_the_start PASSED [  9%]
tests/test_api.py::test_without_its_database_the_site_still_opens_and_says_so PASSED [  9%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[1,000-DAILY_CALL_LIMIT] PASSED [  9%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[1,000-PORT] PASSED [  9%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[PRIVATE-DAILY_CALL_LIMIT] PASSED [  9%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[PRIVATE-PORT] PASSED [ 10%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[-5-DAILY_CALL_LIMIT] PASSED [ 10%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[-5-PORT] PASSED [ 10%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[0-DAILY_CALL_LIMIT] PASSED [ 10%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[0-PORT] PASSED [ 10%]
tests/test_api.py::test_no_address_a_debate_visits_is_logged PASSED      [ 11%]
tests/test_api.py::test_on_a_computer_the_site_needs_no_settings PASSED  [ 11%]
tests/test_api.py::test_a_backup_model_is_checked_at_the_start_and_used PASSED [ 11%]
tests/test_api.py::test_the_website_never_sends_traces PASSED            [ 11%]
tests/test_budget.py::test_batch_over_budget_runs_only_the_calls_that_fit PASSED [ 11%]
tests/test_budget.py::test_batch_within_budget_runs_everything PASSED    [ 11%]
tests/test_budget.py::test_zero_budget_runs_and_lists_nothing PASSED     [ 12%]
tests/test_budget.py::test_failed_calls_use_up_budget PASSED             [ 12%]
tests/test_budget.py::test_finalize_request_contains_no_tool_blocks PASSED [ 12%]
tests/test_budget.py::test_plain_text_history_flattens_content_blocks_and_alternates_roles PASSED [ 12%]
tests/test_budget.py::test_page_text_cannot_close_the_untrusted_wrapper PASSED [ 12%]
tests/test_budget.py::test_report_never_credits_a_tool_that_did_not_run PASSED [ 13%]
tests/test_budget.py::test_searches_cannot_use_the_budget_kept_for_reading PASSED [ 13%]
tests/test_budget.py::test_a_model_that_only_searches_still_stops_on_time PASSED [ 13%]
tests/test_budget.py::test_half_the_budget_is_for_searching[1-1] PASSED  [ 13%]
tests/test_budget.py::test_half_the_budget_is_for_searching[3-2] PASSED  [ 13%]
tests/test_budget.py::test_half_the_budget_is_for_searching[4-2] PASSED  [ 14%]
tests/test_budget.py::test_half_the_budget_is_for_searching[10-5] PASSED [ 14%]
tests/test_budget.py::test_half_the_budget_is_for_searching[24-12] PASSED [ 14%]
tests/test_budget.py::test_researchers_are_told_their_budget PASSED      [ 14%]
tests/test_budget.py::test_turns_and_tool_uses_are_limited_separately[1-4-5] PASSED [ 14%]
tests/test_budget.py::test_turns_and_tool_uses_are_limited_separately[4-8-3] PASSED [ 15%]
tests/test_budget.py::test_turns_and_tool_uses_are_limited_separately[3-8-4] PASSED [ 15%]
tests/test_budget.py::test_an_empty_final_answer_is_not_replaced_by_earlier_chatter PASSED [ 15%]
tests/test_check_model.py::test_working_model_passes_every_check PASSED  [ 15%]
tests/test_check_model.py::test_failures_are_reported_without_stopping PASSED [ 15%]
tests/test_check_model.py::test_answer_without_using_the_tool_fails_the_tool_check PASSED [ 16%]
tests/test_check_model.py::test_verdict_that_skips_a_point_fails PASSED  [ 16%]
tests/test_check_model.py::test_a_model_that_cannot_be_created_does_not_stop_the_next PASSED [ 16%]
tests/test_check_site.py::test_a_healthy_site_passes_without_starting_a_debate PASSED [ 16%]
tests/test_check_site.py::test_each_fault_is_found[/health-reply0-answer] PASSED [ 16%]
tests/test_check_site.py::test_each_fault_is_found[/-reply1-protection] PASSED [ 17%]
tests/test_check_site.py::test_each_fault_is_found[/openapi.json-reply2-documentation] PASSED [ 17%]
tests/test_check_site.py::test_each_fault_is_found[/static/app.js-reply3-script] PASSED [ 17%]
tests/test_check_site.py::test_each_fault_is_found[/api/debates-reply4-broken request] PASSED [ 17%]
tests/test_check_site.py::test_each_fault_is_found[/api/debates/no-such-debate-reply5-storage] PASSED [ 17%]
tests/test_check_site.py::test_each_fault_is_found[/api/status-reply6-status] PASSED [ 18%]
tests/test_check_site.py::test_a_sleeping_site_is_waited_for PASSED      [ 18%]
tests/test_check_site.py::test_a_whole_debate_is_followed_to_its_report PASSED [ 18%]
tests/test_check_site.py::test_links_that_were_never_checked_are_not_called_support PASSED [ 18%]
tests/test_check_site.py::test_a_failed_debate_and_a_refused_one_are_reported PASSED [ 18%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[http://example.com] PASSED [ 19%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[example.com] PASSED [ 19%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[ftp://example.com] PASSED [ 19%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[http://localhost.example.com] PASSED [ 19%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[http://127.0.0.1@example.com] PASSED [ 19%]
tests/test_check_site.py::test_a_start_without_an_answer_does_not_invite_a_second_try PASSED [ 20%]
tests/test_cli.py::test_out_creates_missing_parent_folders PASSED        [ 20%]
tests/test_cli.py::test_calls_shown_match_the_requests_really_sent PASSED [ 20%]
tests/test_cli.py::test_failed_run_is_explained_in_one_line PASSED       [ 20%]
tests/test_cli.py::test_debug_setting_adds_the_full_error PASSED         [ 20%]
tests/test_cli.py::test_missing_key_names_the_setting PASSED             [ 21%]
tests/test_cli.py::test_a_key_is_never_printed[0- ] PASSED               [ 21%]
tests/test_cli.py::test_a_key_is_never_printed[0-\r] PASSED              [ 21%]
tests/test_cli.py::test_a_key_is_never_printed[1- ] PASSED               [ 21%]
tests/test_cli.py::test_a_key_is_never_printed[1-\r] PASSED              [ 21%]
tests/test_cli.py::test_a_wrong_key_names_the_setting PASSED             [ 22%]
tests/test_cli.py::test_a_researcher_with_nothing_to_say_stops_the_debate PASSED [ 22%]
tests/test_cli.py::test_a_missing_rebuttal_is_shown_in_the_report PASSED [ 22%]
tests/test_factcheck.py::test_both_sides_get_the_same_fact_checks PASSED [ 22%]
tests/test_factcheck.py::test_only_claims_are_looked_up[decision] PASSED [ 22%]
tests/test_factcheck.py::test_only_claims_are_looked_up[open] PASSED     [ 22%]
tests/test_factcheck.py::test_a_fact_check_page_that_was_read_counts_as_verified PASSED [ 23%]
tests/test_factcheck.py::test_fact_check_text_is_wrapped_as_untrusted PASSED [ 23%]
tests/test_factcheck.py::test_a_failed_lookup_does_not_stop_the_debate PASSED [ 23%]
tests/test_factcheck.py::test_an_edited_proposition_is_the_one_looked_up PASSED [ 23%]
tests/test_factcheck.py::test_old_fact_checks_do_not_leak_into_the_next_debate PASSED [ 23%]
tests/test_factcheck.py::test_fact_check_lookup_uses_no_model_calls PASSED [ 24%]
tests/test_factcheck.py::test_reads_two_different_sites_and_skips_pages_that_fail PASSED [ 24%]
tests/test_factcheck.py::test_the_judge_sees_the_fact_checks_too PASSED  [ 24%]
tests/test_factcheck.py::test_a_normal_debate_really_looks_the_claim_up PASSED [ 24%]
tests/test_factcheck.py::test_ordinary_news_is_not_called_a_fact_check PASSED [ 24%]
tests/test_graph.py::test_tool_agent_calls_tools_and_collects_urls PASSED [ 25%]
tests/test_graph.py::test_tool_budget_forces_final_answer PASSED         [ 25%]
tests/test_graph.py::test_full_debate_pro_wins PASSED                    [ 25%]
tests/test_graph.py::test_con_can_win PASSED                             [ 25%]
tests/test_graph.py::test_max_rounds_is_a_hard_cap PASSED                [ 25%]
tests/test_graph.py::test_pros_only_mode_has_no_debate_or_judge PASSED   [ 26%]
tests/test_graph.py::test_cons_only_mode PASSED                          [ 26%]
tests/test_graph.py::test_human_review_edit_resumes_with_new_proposition PASSED [ 26%]
tests/test_graph.py::test_human_review_abort_stops_before_research PASSED [ 26%]
tests/test_graph.py::test_tally_weights_and_tie PASSED                   [ 26%]
tests/test_graph.py::test_report_contains_expected_sections PASSED       [ 27%]
tests/test_hosting.py::test_every_package_has_an_exact_version_at_the_host PASSED [ 27%]
tests/test_hosting.py::test_the_host_runs_the_site_on_the_free_plan PASSED [ 27%]
tests/test_hosting.py::test_secrets_are_asked_for_and_never_written_down PASSED [ 27%]
tests/test_hosting.py::test_the_automatic_tests_use_the_same_versions_and_no_secrets PASSED [ 27%]
tests/test_hosting.py::test_the_image_is_built_and_tried_with_every_push PASSED [ 28%]
tests/test_hosting.py::test_the_image_holds_the_site_and_no_secret PASSED [ 28%]
tests/test_jobs.py::test_a_finished_debate_is_saved_completely[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_a_one_sided_chart_is_saved_without_a_verdict[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_only_one_debate_runs_at_a_time[sqlite] PASSED   [ 28%]
tests/test_jobs.py::test_a_debate_starts_only_if_enough_calls_are_left[sqlite-both-34] PASSED [ 29%]
tests/test_jobs.py::test_a_debate_starts_only_if_enough_calls_are_left[sqlite-pros-21] PASSED [ 29%]
tests/test_jobs.py::test_a_visitors_own_ai_is_used_and_costs_the_site_nothing[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_the_key_is_nowhere_in_the_database_or_log[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_a_site_error_is_explained_simply_and_logged_for_the_owner[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_a_debate_that_takes_too_long_is_stopped[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_shutting_down_stops_the_debate_and_calls_it_interrupted[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_a_debate_survives_a_short_database_failure[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_a_debate_that_could_not_be_saved_is_cleaned_up_by_the_next_start[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_nothing_is_reserved_if_cleaning_up_fails[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_many_starts_at_the_same_moment_start_one_debate[sqlite] PASSED [ 31%]
tests/test_jobs.py::test_a_debate_reports_while_it_works_so_no_other_copy_ends_it[sqlite] PASSED [ 31%]
tests/test_jobs.py::test_reporting_survives_a_database_failure[sqlite] PASSED [ 31%]
tests/test_jobs.py::test_an_idle_page_does_not_keep_the_database_awake[sqlite] PASSED [ 31%]
tests/test_jobs.py::test_a_slow_database_does_not_hold_up_every_page[sqlite] PASSED [ 31%]
tests/test_jobs.py::test_a_failing_database_is_not_asked_by_every_page[sqlite] PASSED [ 32%]
tests/test_jobs.py::test_shutting_down_counts_the_calls_made_since_the_last_sign_of_life[sqlite] PASSED [ 32%]
tests/test_jobs.py::test_shutting_down_without_a_database_is_quiet[sqlite] PASSED [ 32%]
tests/test_jobs.py::test_new_debates_switch_to_the_backup_when_the_free_calls_run_out[sqlite] PASSED [ 32%]
tests/test_jobs.py::test_the_backup_takes_none_of_the_main_models_calls[sqlite] PASSED [ 32%]
tests/test_jobs.py::test_a_used_up_backup_is_left_alone_for_an_hour[sqlite] PASSED [ 33%]
tests/test_jobs.py::test_a_visitors_used_up_key_does_not_end_the_backup[sqlite] PASSED [ 33%]
tests/test_judge.py::test_complete_verdict_is_not_retried_and_has_no_warning PASSED [ 33%]
tests/test_judge.py::test_skipped_point_is_retried_once_with_the_missing_title PASSED [ 33%]
tests/test_judge.py::test_still_missing_after_retry_marks_verdict_incomplete_and_warns PASSED [ 33%]
tests/test_judge.py::test_invented_title_is_not_counted_and_is_flagged PASSED [ 33%]
tests/test_judge.py::test_invented_title_does_not_hide_a_skipped_point PASSED [ 34%]
tests/test_judge.py::test_a_worse_retry_does_not_replace_the_first_verdict PASSED [ 34%]
tests/test_judge.py::test_matching_ignores_case_numbering_and_strength_suffix_but_not_side PASSED [ 34%]
tests/test_judge.py::test_duplicate_rulings_count_once PASSED            [ 34%]
tests/test_judge.py::test_two_points_with_the_same_title_need_two_rulings PASSED [ 34%]
tests/test_judge.py::test_judge_model_cannot_mark_its_own_coverage PASSED [ 35%]
tests/test_judge.py::test_title_copied_with_its_detail_still_matches PASSED [ 35%]
tests/test_judge.py::test_the_report_shows_the_original_titles PASSED    [ 35%]
tests/test_judge.py::test_a_side_with_no_evidence_lists_no_points PASSED [ 35%]
tests/test_openrouter.py::test_openrouter_has_no_hidden_retries_and_a_time_limit PASSED [ 35%]
tests/test_openrouter.py::test_a_refused_request_is_sent_once[429] PASSED [ 36%]
tests/test_openrouter.py::test_a_refused_request_is_sent_once[500] PASSED [ 36%]
tests/test_openrouter.py::test_a_refused_request_is_sent_once[503] PASSED [ 36%]
tests/test_openrouter.py::test_answer_format_can_be_chosen[function_calling-reply0-tool_choice-response_format] PASSED [ 36%]
tests/test_openrouter.py::test_answer_format_can_be_chosen[json_schema-reply1-response_format-tool_choice] PASSED [ 36%]
tests/test_openrouter.py::test_unknown_answer_format_is_refused PASSED   [ 37%]
tests/test_openrouter.py::test_unusable_reply_is_sent_back_and_the_agent_carries_on[bad0] PASSED [ 37%]
tests/test_openrouter.py::test_unusable_reply_is_sent_back_and_the_agent_carries_on[bad1] PASSED [ 37%]
tests/test_openrouter.py::test_unusable_reply_is_sent_back_and_the_agent_carries_on[bad2] PASSED [ 37%]
tests/test_openrouter.py::test_unusable_replies_use_up_the_budget_instead_of_looping PASSED [ 37%]
tests/test_openrouter.py::test_an_error_inside_a_normal_reply_is_reported[body0] PASSED [ 38%]
tests/test_openrouter.py::test_an_error_inside_a_normal_reply_is_reported[body1] PASSED [ 38%]
tests/test_openrouter.py::test_an_error_inside_a_normal_reply_is_reported[body2] PASSED [ 38%]
tests/test_openrouter.py::test_a_reply_that_trickles_in_forever_is_cut_off PASSED [ 38%]
tests/test_openrouter.py::test_tests_cannot_see_the_owners_settings PASSED [ 38%]
tests/test_openrouter.py::test_a_crowded_free_model_is_explained PASSED  [ 39%]
tests/test_openrouter.py::test_the_default_model_is_free_and_uses_the_format_it_passed_with PASSED [ 39%]
tests/test_openrouter.py::test_the_format_follows_the_model_that_answers_not_the_main_setting PASSED [ 39%]
tests/test_openrouter.py::test_a_missing_openrouter_key_is_named PASSED  [ 39%]
tests/test_pages.py::test_the_page_has_its_files PASSED                  [ 39%]
tests/test_pages.py::test_nothing_is_loaded_from_outside[app.js] PASSED  [ 40%]
tests/test_pages.py::test_nothing_is_loaded_from_outside[index.html] PASSED [ 40%]
tests/test_pages.py::test_nothing_is_loaded_from_outside[render.js] PASSED [ 40%]
tests/test_pages.py::test_nothing_is_loaded_from_outside[style.css] PASSED [ 40%]
tests/test_pages.py::test_text_can_never_become_code[app.js] PASSED      [ 40%]
tests/test_pages.py::test_text_can_never_become_code[index.html] PASSED  [ 41%]
tests/test_pages.py::test_text_can_never_become_code[render.js] PASSED   [ 41%]
tests/test_pages.py::test_text_can_never_become_code[style.css] PASSED   [ 41%]
tests/test_pages.py::test_the_page_is_labelled_for_phones_and_screen_readers PASSED [ 41%]
tests/test_pages.py::test_conditional_parts_never_print_false PASSED     [ 41%]
tests/test_pages.py::test_files_are_served_with_their_type[app.js-text/javascript] PASSED [ 42%]
tests/test_pages.py::test_files_are_served_with_their_type[style.css-text/css] PASSED [ 42%]
tests/test_pages.py::test_the_demo_site_runs_a_whole_debate_without_any_ai PASSED [ 42%]
tests/test_pages.py::test_the_pages_ask_for_no_code PASSED               [ 42%]
tests/test_pages.py::test_visitors_read_trial_and_never_debate PASSED    [ 42%]
tests/test_pages.py::test_the_guide_explains_every_label_and_the_limits PASSED [ 43%]
tests/test_pages.py::test_old_links_to_the_about_page_open_the_guide PASSED [ 43%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[openrouter] PASSED [ 43%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[groq] PASSED [ 43%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[google_genai] PASSED [ 43%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[anthropic] PASSED [ 44%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[openai] PASSED [ 44%]
tests/test_providers.py::test_no_source_retries_behind_our_back[openrouter-429] PASSED [ 44%]
tests/test_providers.py::test_no_source_retries_behind_our_back[openrouter-503] PASSED [ 44%]
tests/test_providers.py::test_no_source_retries_behind_our_back[groq-429] PASSED [ 44%]
tests/test_providers.py::test_no_source_retries_behind_our_back[groq-503] PASSED [ 44%]
tests/test_providers.py::test_no_source_retries_behind_our_back[google_genai-429] PASSED [ 45%]
tests/test_providers.py::test_no_source_retries_behind_our_back[google_genai-503] PASSED [ 45%]
tests/test_providers.py::test_no_source_retries_behind_our_back[anthropic-429] PASSED [ 45%]
tests/test_providers.py::test_no_source_retries_behind_our_back[anthropic-503] PASSED [ 45%]
tests/test_providers.py::test_no_source_retries_behind_our_back[openai-429] PASSED [ 45%]
tests/test_providers.py::test_no_source_retries_behind_our_back[openai-503] PASSED [ 46%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[openrouter] PASSED [ 46%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[groq] PASSED [ 46%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[google_genai] PASSED [ 46%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[anthropic] PASSED [ 46%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[openai] PASSED [ 47%]
tests/test_providers.py::test_a_missing_key_names_the_setting[openrouter] PASSED [ 47%]
tests/test_providers.py::test_a_missing_key_names_the_setting[groq] PASSED [ 47%]
tests/test_providers.py::test_a_missing_key_names_the_setting[google_genai] PASSED [ 47%]
tests/test_providers.py::test_a_missing_key_names_the_setting[anthropic] PASSED [ 47%]
tests/test_providers.py::test_a_missing_key_names_the_setting[openai] PASSED [ 48%]
tests/test_providers.py::test_an_unknown_source_lists_the_known_ones[nowhere:model] PASSED [ 48%]
tests/test_providers.py::test_an_unknown_source_lists_the_known_ones[some-model] PASSED [ 48%]
tests/test_providers.py::test_an_unknown_source_lists_the_known_ones[openrouter:] PASSED [ 48%]
tests/test_providers.py::test_only_a_tested_source_says_so PASSED        [ 48%]
tests/test_providers.py::test_a_callers_key_is_not_in_state_or_checkpoints PASSED [ 49%]
tests/test_providers.py::test_two_runs_with_different_keys_do_not_mix PASSED [ 49%]
tests/test_providers.py::test_a_callers_run_never_falls_back_to_the_owners_models PASSED [ 49%]
tests/test_providers.py::test_a_caller_must_bring_both_a_model_and_a_key[half0] PASSED [ 49%]
tests/test_providers.py::test_a_caller_must_bring_both_a_model_and_a_key[half1] PASSED [ 49%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[openrouter] PASSED [ 50%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[groq] PASSED [ 50%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[google_genai] PASSED [ 50%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[anthropic] PASSED [ 50%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[openai] PASSED [ 50%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[openrouter] PASSED [ 51%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[groq] PASSED [ 51%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[google_genai] PASSED [ 51%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[anthropic] PASSED [ 51%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[openai] PASSED [ 51%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[openrouter] PASSED [ 52%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[groq] PASSED [ 52%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[google_genai] PASSED [ 52%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[anthropic] PASSED [ 52%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[openai] PASSED [ 52%]
tests/test_providers.py::test_geminis_requested_wait_is_read_from_its_message PASSED [ 53%]
tests/test_providers.py::test_a_used_up_allowance_is_not_tried_again[google_genai-GenerateRequestsPerDayPerProjectPerModel-FreeTier] PASSED [ 53%]
tests/test_providers.py::test_a_used_up_allowance_is_not_tried_again[openai-insufficient_quota] PASSED [ 53%]
tests/test_providers.py::test_a_wrong_key_names_the_real_setting[openrouter] PASSED [ 53%]
tests/test_providers.py::test_a_wrong_key_names_the_real_setting[groq] PASSED [ 53%]
tests/test_providers.py::test_a_wrong_key_names_the_real_setting[anthropic] PASSED [ 54%]
tests/test_providers.py::test_a_wrong_key_names_the_real_setting[openai] PASSED [ 54%]
tests/test_roles.py::test_one_model_plays_every_role_by_default PASSED   [ 54%]
tests/test_roles.py::test_each_role_can_have_its_own_model PASSED        [ 54%]
tests/test_roles.py::test_roles_that_are_not_set_use_the_main_model PASSED [ 54%]
tests/test_roles.py::test_a_caller_can_choose_roles_and_never_gets_the_owners PASSED [ 55%]
tests/test_roles.py::test_a_wrong_role_choice_is_refused_before_anything_is_sent[roles0-same source] PASSED [ 55%]
tests/test_roles.py::test_a_wrong_role_choice_is_refused_before_anything_is_sent[roles1-pro, con, judge, moderator] PASSED [ 55%]
tests/test_roles.py::test_roles_without_the_callers_own_model_are_refused PASSED [ 55%]
tests/test_roles.py::test_all_models_of_one_debate_share_one_speed_limit PASSED [ 55%]
tests/test_roles.py::test_the_backup_plays_every_role PASSED             [ 55%]
tests/test_roles.py::test_a_hosted_debate_uses_the_role_settings_too PASSED [ 56%]
tests/test_runner.py::test_worst_case_matches_a_real_run[quick-both-1-28] PASSED [ 56%]
tests/test_runner.py::test_worst_case_matches_a_real_run[quick-both-2-34] PASSED [ 56%]
tests/test_runner.py::test_worst_case_matches_a_real_run[quick-pros-1-15] PASSED [ 56%]
tests/test_runner.py::test_worst_case_matches_a_real_run[standard-cons-1-27] PASSED [ 56%]
tests/test_runner.py::test_every_depth_has_a_worst_case PASSED           [ 57%]
tests/test_runner.py::test_the_call_over_the_limit_is_never_sent PASSED  [ 57%]
tests/test_runner.py::test_a_busy_model_is_retried_and_recovers[429] PASSED [ 57%]
tests/test_runner.py::test_a_busy_model_is_retried_and_recovers[503] PASSED [ 57%]
tests/test_runner.py::test_it_gives_up_after_two_retries PASSED          [ 57%]
tests/test_runner.py::test_errors_that_waiting_cannot_fix_are_not_retried[401-bad key] PASSED [ 58%]
tests/test_runner.py::test_errors_that_waiting_cannot_fix_are_not_retried[400-bad request] PASSED [ 58%]
tests/test_runner.py::test_errors_that_waiting_cannot_fix_are_not_retried[429-Rate limit exceeded: free-models-per-day] PASSED [ 58%]
tests/test_runner.py::test_the_waiting_time_the_service_asks_for_is_respected[2-waited0] PASSED [ 58%]
tests/test_runner.py::test_the_waiting_time_the_service_asks_for_is_respected[60-waited1] PASSED [ 58%]
tests/test_runner.py::test_the_waiting_time_the_service_asks_for_is_respected[61-waited2] PASSED [ 59%]
tests/test_runner.py::test_the_waiting_time_the_service_asks_for_is_respected[soon-waited3] PASSED [ 59%]
tests/test_runner.py::test_a_timeout_is_not_retried PASSED               [ 59%]
tests/test_runner.py::test_the_backup_takes_over_when_the_main_model_is_busy_at_the_start PASSED [ 59%]
tests/test_runner.py::test_the_backup_takes_over_when_the_main_model_is_used_up PASSED [ 59%]
tests/test_runner.py::test_the_backup_can_be_asked_for_at_once PASSED    [ 60%]
tests/test_runner.py::test_a_failure_halfway_does_not_restart_on_the_backup PASSED [ 60%]
tests/test_runner.py::test_a_wrong_key_does_not_switch_models PASSED     [ 60%]
tests/test_runner.py::test_an_odd_requested_wait_is_ignored[-1] PASSED   [ 60%]
tests/test_runner.py::test_an_odd_requested_wait_is_ignored[nan] PASSED  [ 60%]
tests/test_runner.py::test_an_odd_requested_wait_is_ignored[soon] PASSED [ 61%]
tests/test_runner.py::test_there_is_always_one_round_and_room_for_it[0] PASSED [ 61%]
tests/test_runner.py::test_there_is_always_one_round_and_room_for_it[-1] PASSED [ 61%]
tests/test_runner.py::test_recovered_retries_do_not_use_up_the_debate PASSED [ 61%]
tests/test_score_claims.py::test_every_rating_is_scored_by_the_fixed_rule[false-right0-unsure0-wrong0] PASSED [ 61%]
tests/test_score_claims.py::test_every_rating_is_scored_by_the_fixed_rule[true-right1-unsure1-wrong1] PASSED [ 62%]
tests/test_score_claims.py::test_every_rating_is_scored_by_the_fixed_rule[mixed-right2-unsure2-wrong2] PASSED [ 62%]
tests/test_score_claims.py::test_the_claims_file_is_balanced_and_sourced PASSED [ 62%]
tests/test_score_claims.py::test_finished_claims_are_kept_and_not_asked_again PASSED [ 62%]
tests/test_score_claims.py::test_a_failure_is_recorded_without_its_details PASSED [ 62%]
tests/test_score_claims.py::test_results_of_changed_claims_are_never_mixed PASSED [ 63%]
tests/test_score_claims.py::test_a_debate_on_another_model_is_refused PASSED [ 63%]
tests/test_score_claims.py::test_the_run_stops_when_its_search_credits_are_spent PASSED [ 63%]
tests/test_score_claims.py::test_the_details_say_whether_the_answers_own_page_was_used PASSED [ 63%]
tests/test_score_claims.py::test_a_claim_taken_for_a_question_has_no_rating PASSED [ 63%]
tests/test_score_claims.py::test_the_summary_counts_instead_of_giving_percentages PASSED [ 64%]
tests/test_server.py::test_langgraph_json_points_at_real_factories PASSED [ 64%]
tests/test_server.py::test_langgraph_json_allows_the_same_state_types_as_the_cli PASSED [ 64%]
tests/test_server.py::test_langgraph_json_contains_no_secrets PASSED     [ 64%]
tests/test_server.py::test_hosted_debate_runs_from_a_question_alone PASSED [ 64%]
tests/test_server.py::test_hosted_callers_cannot_exceed_the_round_limit[1000] PASSED [ 65%]
tests/test_server.py::test_hosted_callers_cannot_exceed_the_round_limit[0] PASSED [ 65%]
tests/test_server.py::test_hosted_callers_cannot_exceed_the_round_limit[None] PASSED [ 65%]
tests/test_server.py::test_hosted_callers_cannot_exceed_the_round_limit[-5] PASSED [ 65%]
tests/test_server.py::test_hosted_callers_can_only_set_the_public_inputs PASSED [ 65%]
tests/test_server.py::test_hosted_review_pauses_and_resumes PASSED       [ 66%]
tests/test_server.py::test_second_debate_on_the_same_thread_starts_clean PASSED [ 66%]
tests/test_server.py::test_one_sided_run_does_not_keep_an_old_verdict PASSED [ 66%]
tests/test_server.py::test_depth_comes_from_the_environment PASSED       [ 66%]
tests/test_server.py::test_question_only_run_uses_the_cli_defaults PASSED [ 66%]
tests/test_server.py::test_hosted_abort_ends_without_research PASSED     [ 66%]
tests/test_server.py::test_cli_graph_keeps_its_own_checkpointer PASSED   [ 67%]
tests/test_source_links.py::test_links_survive_a_report_that_only_names_its_sources PASSED [ 67%]
tests/test_source_links.py::test_the_instruction_allows_the_list_of_opened_pages PASSED [ 67%]
tests/test_source_links.py::test_a_page_record_says_how_the_page_begins PASSED [ 67%]
tests/test_source_links.py::test_a_result_without_any_read_page_says_so[both] PASSED [ 67%]
tests/test_source_links.py::test_a_result_without_any_read_page_says_so[pros] PASSED [ 68%]
tests/test_source_links.py::test_forgotten_links_are_asked_for_once_more PASSED [ 68%]
tests/test_source_links.py::test_a_worse_second_answer_does_not_replace_the_first[fewer] PASSED [ 68%]
tests/test_source_links.py::test_a_worse_second_answer_does_not_replace_the_first[broken] PASSED [ 68%]
tests/test_source_links.py::test_a_supported_link_reaches_the_judge_with_its_passage PASSED [ 68%]
tests/test_source_links.py::test_a_related_page_is_not_a_verified_source_for_the_judge PASSED [ 69%]
tests/test_source_links.py::test_a_page_that_does_not_fit_loses_its_link PASSED [ 69%]
tests/test_source_links.py::test_a_failed_check_does_not_end_the_debate[error0] PASSED [ 69%]
tests/test_source_links.py::test_a_failed_check_does_not_end_the_debate[error1] PASSED [ 69%]
tests/test_source_links.py::test_a_stopped_debate_stops_in_the_check_too PASSED [ 69%]
tests/test_source_links.py::test_the_checker_sees_only_the_cited_pages_marked_as_untrusted PASSED [ 70%]
tests/test_source_links.py::test_the_report_shows_what_was_found[direct-shown0] PASSED [ 70%]
tests/test_source_links.py::test_the_report_shows_what_was_found[related-unverified<br>related page: [1](https://example.com/a)] PASSED [ 70%]
tests/test_source_links.py::test_the_report_shows_what_was_found[none-| unverified |] PASSED [ 70%]
tests/test_source_links.py::test_the_report_shows_what_was_found[answer3-[1](https://example.com/a) (read, not checked)] PASSED [ 70%]
tests/test_source_links.py::test_without_links_nothing_is_checked PASSED [ 71%]
tests/test_source_links.py::test_a_page_cannot_pretend_to_be_another_page PASSED [ 71%]
tests/test_source_links.py::test_a_page_cited_twice_is_listed_once PASSED [ 71%]
tests/test_source_links.py::test_addresses_that_differ_only_in_capitals_are_different_pages PASSED [ 71%]
tests/test_source_links.py::test_a_page_cannot_put_a_live_link_into_the_report PASSED [ 71%]
tests/test_sources.py::test_fetched_url_is_verified PASSED               [ 72%]
tests/test_sources.py::test_url_only_in_search_results_is_not_verified PASSED [ 72%]
tests/test_sources.py::test_link_inside_a_fetched_page_counts_as_neither PASSED [ 72%]
tests/test_sources.py::test_invented_url_whose_fetch_fails_counts_as_neither PASSED [ 72%]
tests/test_sources.py::test_search_result_whose_fetch_fails_stays_search_only PASSED [ 72%]
tests/test_sources.py::test_unknown_tool_and_tool_without_a_record_count_for_nothing PASSED [ 73%]
tests/test_sources.py::test_model_cannot_set_search_only_urls_itself PASSED [ 73%]
tests/test_sources.py::test_judge_and_report_show_the_two_levels_separately PASSED [ 73%]
tests/test_sources.py::test_point_without_sources_is_labelled_for_the_judge PASSED [ 73%]
tests/test_sources.py::test_real_fetch_page_reports_success_and_failure PASSED [ 73%]
tests/test_sources.py::test_real_fetch_page_reports_blocked_url_as_failure PASSED [ 74%]
tests/test_sources.py::test_real_web_search_reports_result_urls_only[results0-expected0] PASSED [ 74%]
tests/test_sources.py::test_real_web_search_reports_result_urls_only[results1-expected1] PASSED [ 74%]
tests/test_sources.py::test_real_web_search_reports_result_urls_only[None-expected2] PASSED [ 74%]
tests/test_sources.py::test_real_calculator_reports_success_and_failure PASSED [ 74%]
tests/test_store.py::test_calls_are_reserved_and_the_unused_ones_come_back[sqlite] PASSED [ 75%]
tests/test_store.py::test_two_starts_in_the_same_moment_cannot_pass_the_limit[sqlite] PASSED [ 75%]
tests/test_store.py::test_a_debate_is_only_settled_once[sqlite] PASSED   [ 75%]
tests/test_store.py::test_a_new_day_starts_full_and_late_refunds_go_to_the_old_day[sqlite] PASSED [ 75%]
tests/test_store.py::test_debates_on_a_visitors_key_reserve_nothing[sqlite] PASSED [ 75%]
tests/test_store.py::test_steps_are_kept_in_order[sqlite] PASSED         [ 76%]
tests/test_store.py::test_a_debate_that_reports_is_left_alone_by_another_copy_of_the_site[sqlite] PASSED [ 76%]
tests/test_store.py::test_reading_a_debate_that_went_silent_calls_it_interrupted[sqlite] PASSED [ 76%]
tests/test_store.py::test_a_copy_ends_its_own_debate_at_once[sqlite] PASSED [ 76%]
tests/test_store.py::test_a_late_result_replaces_interrupted_and_counts_its_calls_once[sqlite] PASSED [ 76%]
tests/test_store.py::test_a_restart_marks_running_debates_and_returns_their_unused_calls[sqlite] PASSED [ 77%]
tests/test_store.py::test_old_debates_are_deleted[sqlite] PASSED         [ 77%]
tests/test_store.py::test_ids_cannot_be_guessed[sqlite] PASSED           [ 77%]
tests/test_store.py::test_a_hosted_postgres_address_is_understood PASSED [ 77%]
tests/test_store.py::test_database_errors_do_not_repeat_what_was_being_saved[sqlite] PASSED [ 77%]
tests/test_store.py::test_a_character_postgres_refuses_is_removed[sqlite] PASSED [ 77%]
tests/test_store.py::test_a_silent_postgres_is_given_up_on_quickly PASSED [ 78%]
tests/test_store.py::test_a_result_is_kept_when_the_debate_is_ended_in_the_same_moment[sqlite] PASSED [ 78%]
tests/test_store.py::test_a_database_that_was_away_at_the_start_is_used_when_it_returns PASSED [ 78%]
tests/test_structured.py::test_claude_gets_a_json_schema_and_no_forced_tool PASSED [ 78%]
tests/test_structured.py::test_out_of_range_score_is_retried_once_with_the_reason PASSED [ 78%]
tests/test_structured.py::test_second_bad_reply_raises_instead_of_looping PASSED [ 79%]
tests/test_structured.py::test_other_providers_keep_their_own_default_method PASSED [ 79%]
tests/test_structured.py::test_missing_reply_counts_as_a_bad_reply PASSED [ 79%]
tests/test_support.py::test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence[A study of 1,200 people found no harm-A study of 1,200 people found no harm at all.] PASSED [ 79%]
tests/test_support.py::test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence[claims warning  AGAINST "eating" banana with milk-claims warning against \u201ceating\u201d banana with milk.] PASSED [ 79%]
tests/test_support.py::test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence[the mixture is a cause of poisoning-It is not true that the mixture is a cause of poisoning.] PASSED [ 80%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[A study of 1,300 people found no harm] PASSED [ 80%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[the mixture is the cause of poisoning] PASSED [ 80%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[effective against the common flu virus] PASSED [ 80%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[] PASSED [ 80%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[...] PASSED [ 81%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[no harm] PASSED [ 81%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[A study of 1,200 people ... is a cause of poisoning] PASSED [ 81%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[passage7] PASSED [ 81%]
tests/test_support.py::test_languages_without_spaces_work PASSED         [ 81%]
tests/test_support.py::test_a_page_without_sentences_is_not_copied_whole PASSED [ 82%]
tests/test_support.py::test_a_supported_link_stays_with_its_passage PASSED [ 82%]
tests/test_support.py::test_a_related_page_is_kept_apart PASSED          [ 82%]
tests/test_support.py::test_a_link_without_a_real_passage_is_removed[check0] PASSED [ 82%]
tests/test_support.py::test_a_link_without_a_real_passage_is_removed[check1] PASSED [ 82%]
tests/test_support.py::test_a_link_without_a_real_passage_is_removed[check2] PASSED [ 83%]
tests/test_support.py::test_a_link_without_a_real_passage_is_removed[check3] PASSED [ 83%]
tests/test_support.py::test_a_skipped_link_stays_unchecked_and_odd_numbers_are_ignored PASSED [ 83%]
tests/test_support.py::test_a_page_the_point_did_not_cite_is_not_added PASSED [ 83%]
tests/test_support.py::test_the_model_cannot_claim_support_itself PASSED [ 83%]
tests/test_support.py::test_the_page_a_model_read_is_kept_for_the_check PASSED [ 84%]
tests/test_support.py::test_an_abbreviation_does_not_cut_a_denial_away[Intro. It is not true, according to Dr. Smith, that bananas with milk cause fatal poisoning. End.] PASSED [ 84%]
tests/test_support.py::test_an_abbreviation_does_not_cut_a_denial_away[page1] PASSED [ 84%]
tests/test_support.py::test_an_abbreviation_does_not_cut_a_denial_away[page2] PASSED [ 84%]
tests/test_support.py::test_an_abbreviation_does_not_cut_a_denial_away[Intro. It is false (see approx. five studies) that bananas with milk cause fatal poisoning. End.] PASSED [ 84%]
tests/test_support.py::test_a_passage_that_had_to_be_cut_says_so PASSED  [ 85%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[It was tested and found to be safe-It was tested [1] and found [23] to be safe.] PASSED [ 85%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[The study found no harm in people-The [study](https://x.example/abc_(d)?e=1) found **no harm** in people.] PASSED [ 85%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[Die Lebensmittel sind nicht giftig-Die Lebens\xadmittel sind nicht\u200b giftig.] PASSED [ 85%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d-\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0651\u0650\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d] PASSED [ 85%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[about 1200 people were asked today-about 1,200 people were asked today] PASSED [ 86%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2-\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2\u3002] PASSED [ 86%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[It is not a hoax.-It is not a hoax.] PASSED [ 86%]
tests/test_support.py::test_other_numbers_and_scattered_words_do_not_count[It fell by 3-5 percent in total-It fell by 3.5 percent in total] PASSED [ 86%]
tests/test_support.py::test_other_numbers_and_scattered_words_do_not_count[prices changed by 5 percent last year-prices changed by -5 percent last year] PASSED [ 86%]
tests/test_support.py::test_other_numbers_and_scattered_words_do_not_count[prices changed by 35 percent last year-prices changed by 3.5 percent last year] PASSED [ 87%]
tests/test_support.py::test_other_numbers_and_scattered_words_do_not_count[bananas with milk are perfectly safe-page3] PASSED [ 87%]
tests/test_support.py::test_a_second_answer_with_a_real_passage_counts[first0] PASSED [ 87%]
tests/test_support.py::test_a_second_answer_with_a_real_passage_counts[first1] PASSED [ 87%]
tests/test_support.py::test_a_missing_passage_may_be_null PASSED         [ 87%]
tests/test_tools.py::test_calculator_basic PASSED                        [ 88%]
tests/test_tools.py::test_calculator_rejects_unsafe[__import__('os').system('id')] PASSED [ 88%]
tests/test_tools.py::test_calculator_rejects_unsafe[open('x')] PASSED    [ 88%]
tests/test_tools.py::test_calculator_rejects_unsafe[2 ** 100000] PASSED  [ 88%]
tests/test_tools.py::test_calculator_rejects_unsafe[a + 1] PASSED        [ 88%]
tests/test_tools.py::test_calculator_result_too_large_to_format_is_an_error_not_a_crash PASSED [ 88%]
tests/test_tools.py::test_calculator_refuses_huge_results_before_computing_them[(10**100)**100] PASSED [ 89%]
tests/test_tools.py::test_calculator_refuses_huge_results_before_computing_them[(10**100)**30 * (10**100)**30] PASSED [ 89%]
tests/test_tools.py::test_calculator_refuses_huge_results_before_computing_them[((((10**100)**100)**100)**100)**100] PASSED [ 89%]
tests/test_tools.py::test_calculator_refuses_huge_results_before_computing_them[(-(10**100))**100] PASSED [ 89%]
tests/test_tools.py::test_calculator_still_allows_large_intermediate_values PASSED [ 89%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[file:///etc/passwd] PASSED [ 90%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[ftp://example.com/x] PASSED [ 90%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[http://127.0.0.1:8000/] PASSED [ 90%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[http://localhost/admin] PASSED [ 90%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[http://169.254.169.254/latest/meta-data] PASSED [ 90%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[not a url] PASSED [ 91%]
tests/test_tools.py::test_fetch_page_malformed_url_is_an_error_not_a_crash[http://example.com:99999/] PASSED [ 91%]
tests/test_tools.py::test_fetch_page_malformed_url_is_an_error_not_a_crash[http://127.0.0.1:99999/] PASSED [ 91%]
tests/test_tools.py::test_fetch_page_malformed_url_is_an_error_not_a_crash[http://[bad/] PASSED [ 91%]
tests/test_tools.py::test_fetch_page_malformed_url_is_an_error_not_a_crash[http://aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.com/] PASSED [ 91%]
tests/test_tools.py::test_html_to_text_strips_scripts_and_nav PASSED     [ 92%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[openrouter] PASSED [ 92%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[groq] PASSED [ 92%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[google_genai] PASSED [ 92%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[anthropic] PASSED [ 92%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[openai] PASSED [ 93%]
tests/test_visitors.py::test_a_visitors_answer_format_is_theirs PASSED   [ 93%]
tests/test_visitors.py::test_when_one_side_fails_the_other_stops_too PASSED [ 93%]
tests/test_visitors.py::test_a_stopped_debate_makes_no_more_calls PASSED [ 93%]
tests/test_visitors.py::test_a_wait_ends_as_soon_as_the_debate_is_stopped PASSED [ 93%]
tests/test_visitors.py::test_text_from_outside_cannot_break_the_report PASSED [ 94%]
tests/test_web.py::test_tavily_is_used_when_a_key_is_set PASSED          [ 94%]
tests/test_web.py::test_sites_limit_the_search PASSED                    [ 94%]
tests/test_web.py::test_a_refused_key_falls_back[reply0] PASSED          [ 94%]
tests/test_web.py::test_a_refused_key_falls_back[reply1] PASSED          [ 94%]
tests/test_web.py::test_a_refused_key_falls_back[reply2] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply3] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply4] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply5] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply6] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply7] PASSED          [ 96%]
tests/test_web.py::test_nothing_found_is_not_a_failure PASSED            [ 96%]
tests/test_web.py::test_both_engines_failing_is_a_normal_tool_error PASSED [ 96%]
tests/test_web.py::test_connects_only_to_the_address_that_was_checked PASSED [ 96%]
tests/test_web.py::test_a_redirect_to_a_private_address_is_refused PASSED [ 96%]
tests/test_web.py::test_proxy_settings_cannot_bypass_the_check PASSED    [ 97%]
tests/test_web.py::test_a_page_is_read_directly_when_possible PASSED     [ 97%]
tests/test_web.py::test_a_page_that_refuses_us_is_read_by_the_second_reader[page0] PASSED [ 97%]
tests/test_web.py::test_a_page_that_refuses_us_is_read_by_the_second_reader[page1] PASSED [ 97%]
tests/test_web.py::test_login_and_payment_pages_are_not_worked_around[401] PASSED [ 97%]
tests/test_web.py::test_login_and_payment_pages_are_not_worked_around[402] PASSED [ 98%]
tests/test_web.py::test_a_failed_second_reader_is_a_normal_tool_error[reply0] PASSED [ 98%]
tests/test_web.py::test_a_failed_second_reader_is_a_normal_tool_error[reply1] PASSED [ 98%]
tests/test_web.py::test_a_failed_second_reader_is_a_normal_tool_error[reply2] PASSED [ 98%]
tests/test_web.py::test_a_failed_second_reader_is_a_normal_tool_error[reply3] PASSED [ 98%]
tests/test_web.py::test_a_file_that_is_not_text_goes_to_the_second_reader PASSED [ 99%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[64:ff9b::a00:1-False] PASSED [ 99%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[64:ff9b::808:808-True] PASSED [ 99%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[fec0::1-False] PASSED [ 99%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[::127.0.0.1-False] PASSED [ 99%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[2606:4700::1111-True] PASSED [100%]

============================== warnings summary ===============================
tests\test_budget.py:138
  courtroom\tests\test_budget.py:138: UserWarning: Field name "batch" in "PageByPage" shadows an attribute in parent "AlwaysToolsModel"
    class PageByPage(AlwaysToolsModel):

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
============================ slowest 10 durations =============================
11.44s call     tests/test_api.py::test_no_address_a_debate_visits_is_logged
8.26s call     tests/test_api.py::test_without_its_database_the_site_still_opens_and_says_so
5.56s call     tests/test_providers.py::test_a_lost_connection_is_tried_again[openrouter]
3.62s call     tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[openai]
3.49s call     tests/test_api.py::test_a_backup_model_is_checked_at_the_start_and_used
2.94s call     tests/test_api.py::test_a_hosted_site_starts_with_all_its_settings
2.61s call     tests/test_jobs.py::test_a_debate_reports_while_it_works_so_no_other_copy_ends_it[sqlite]
2.60s call     tests/test_jobs.py::test_reporting_survives_a_database_failure[sqlite]
2.16s call     tests/test_providers.py::test_a_lost_connection_is_tried_again[groq]
2.11s call     tests/test_providers.py::test_a_lost_connection_is_tried_again[google_genai]
================= 509 passed, 1 warning in 155.46s (0:02:35) ==================
```

## 6. How to reproduce

```bash
pip install -r requirements.txt
python -m pytest -v                    # run the tests
python scripts/make_test_report.py     # run them and rewrite this file
```
