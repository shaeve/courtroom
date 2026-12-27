# Courtroom: Test Report

**Result: 720 passed, 0 failed, 0 skipped, out of 720 tests** (suite time 243.72 s)

Run on 27 Dec 2026 from commit `468ab54`. This file is written by `python scripts/make_test_report.py`, which runs pytest and reads its results file. Do not edit it by hand.

## 1. Read this first: what these tests do and do not prove

These tests use a **fake (scripted) chat model** and fake search tools, so no API key or internet is needed. The fake model still makes real tool calls and returns real structured objects, so the **real LangGraph pipeline** runs: routing, parallel branches, loops, reducers, interrupt/resume, tally and report. The structured-output tests use the real Anthropic client against a fake API on the same machine.

- **They prove:** the orchestration and safety code works as designed (control flow, round and tool limits, source checking, judge coverage, human pause/resume, tally maths, SSRF and calculator guards, server entry point).
- **They do not prove:** that a real LLM gives good arguments, that live web search or Firecrawl works, that the project works on LangSmith hosting, or that verdicts are correct. For that, see the small test in ACCURACY_TEST.md.

## 2. Summary

| Area | Tests | Passed |
|---|---|---|
| Web API | 71 | 71 |
| Pages that support their points | 98 | 98 |
| Tool budget and final answer | 20 | 20 |
| Model check script | 5 | 5 |
| Going online | 26 | 26 |
| CLI | 29 | 29 |
| Published fact-checks | 13 | 13 |
| Tool-calling agent loop | 2 | 2 |
| Full debate flow | 4 | 4 |
| One-sided modes | 2 | 2 |
| Human-in-the-loop | 3 | 3 |
| Majority tally and report | 2 | 2 |
| Background debates | 49 | 49 |
| Judge coverage | 34 | 34 |
| OpenRouter | 20 | 20 |
| Search and page reading | 60 | 60 |
| Website pages | 23 | 23 |
| Choice of AI source and key | 63 | 63 |
| Call limit, retries and backup model | 40 | 40 |
| A model for each agent | 10 | 10 |
| The accuracy test | 19 | 19 |
| Server entry point | 16 | 16 |
| Source evidence | 36 | 36 |
| Saved debates and daily allowance | 24 | 24 |
| Structured output | 5 | 5 |
| Safe calculator | 19 | 19 |
| SSRF / URL guard | 13 | 13 |
| HTML text extraction | 1 | 1 |
| Safe for visitors | 13 | 13 |
| **Total** | **720** | **720** |

- `tests/test_api.py`: 65 tests
- `tests/test_budget.py`: 20 tests
- `tests/test_check_model.py`: 5 tests
- `tests/test_check_site.py`: 18 tests
- `tests/test_cli.py`: 29 tests
- `tests/test_factcheck.py`: 13 tests
- `tests/test_graph.py`: 13 tests
- `tests/test_hosting.py`: 9 tests
- `tests/test_jobs.py`: 49 tests
- `tests/test_judge.py`: 34 tests
- `tests/test_long_topics.py`: 7 tests
- `tests/test_more_sources.py`: 11 tests
- `tests/test_openrouter.py`: 20 tests
- `tests/test_own_text.py`: 18 tests
- `tests/test_page_limits.py`: 28 tests
- `tests/test_pages.py`: 23 tests
- `tests/test_providers.py`: 66 tests
- `tests/test_roles.py`: 10 tests
- `tests/test_runner.py`: 37 tests
- `tests/test_score_claims.py`: 19 tests
- `tests/test_server.py`: 16 tests
- `tests/test_source_links.py`: 39 tests
- `tests/test_sources.py`: 15 tests
- `tests/test_store.py`: 24 tests
- `tests/test_structured.py`: 5 tests
- `tests/test_support.py`: 49 tests
- `tests/test_tools.py`: 30 tests
- `tests/test_visitors.py`: 13 tests
- `tests/test_web.py`: 35 tests

## 3. Environment

```
Python 3.13.18 on Windows
ddgs 9.16.1
fastapi 0.168.5
httpcore 1.0.9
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
| 1 | test_api.py | `test_anyone_can_start_a_debate` | - | PASSED | 0.117 | A debate starts without any code and can then be read. |
| 2 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes0` | PASSED | 0.034 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 3 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes1` | PASSED | 0.026 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 4 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes2` | PASSED | 0.026 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 5 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes3` | PASSED | 0.027 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 6 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes4` | PASSED | 0.028 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 7 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes5` | PASSED | 0.025 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 8 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes6` | PASSED | 0.033 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 9 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes7` | PASSED | 0.026 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 10 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes8` | PASSED | 0.022 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 11 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes9` | PASSED | 0.020 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 12 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes10` | PASSED | 0.021 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 13 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes11` | PASSED | 0.024 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 14 | test_api.py | `test_bad_input_is_refused_without_repeating_it` | `changes12` | PASSED | 0.021 | Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key. |
| 15 | test_api.py | `test_a_visitors_ai_reaches_the_debate` | - | PASSED | 0.065 | The visitor's source, model, key and roles arrive unchanged. |
| 16 | test_api.py | `test_an_instagram_link_asks_for_the_text` | `https://www.instagram.com/p/abc/` | PASSED | 0.080 | A bare Instagram link is answered with a request for the post's text. |
| 17 | test_api.py | `test_an_instagram_link_asks_for_the_text` | `instagram.com/reel/xyz` | PASSED | 0.077 | A bare Instagram link is answered with a request for the post's text. |
| 18 | test_api.py | `test_an_instagram_link_asks_for_the_text` | ` https://instagr.am/p/1 ` | PASSED | 0.075 | A bare Instagram link is answered with a request for the post's text. |
| 19 | test_api.py | `test_busy_and_used_up_are_explained` | `error0-409-line is full` | PASSED | 0.021 | A busy site and a used-up day each have their own message. |
| 20 | test_api.py | `test_busy_and_used_up_are_explained` | `error1-429-used up` | PASSED | 0.022 | A busy site and a used-up day each have their own message. |
| 21 | test_api.py | `test_a_waiting_trial_says_its_place` | - | PASSED | 0.100 | The page gets the number in line. |
| 22 | test_api.py | `test_the_site_is_open_while_running_trials_may_give_calls_back` | - | PASSED | 0.019 | The site does not say "used up" while running trials may give calls back. |
| 23 | test_api.py | `test_an_unknown_debate_is_not_found` | - | PASSED | 0.058 | Unknown links give "not found". |
| 24 | test_api.py | `test_the_report_can_be_downloaded_when_it_is_ready` | - | PASSED | 0.115 | The report downloads as a Markdown file once finished. |
| 25 | test_api.py | `test_status_says_whether_free_debates_are_open` | - | PASSED | 0.056 | The page can tell whether free debates are open and when they reset. |
| 26 | test_api.py | `test_a_full_debate_that_does_not_fit_suggests_a_one_sided_one` | - | PASSED | 0.032 | With 21 to 33 calls left, the site says that a one-sided debate still fits. |
| 27 | test_api.py | `test_sources_are_listed_with_what_was_really_tested` | - | PASSED | 0.016 | Sources we have not really run are marked "not tested". |
| 28 | test_api.py | `test_the_model_check_uses_only_the_visitors_key` | - | PASSED | 0.028 | The connection test uses the visitor's own key, never the owner's. |
| 29 | test_api.py | `test_a_long_topic_is_accepted_whole` | - | PASSED | 0.063 | The site accepts a topic of almost 2,000 characters without changing it. |
| 30 | test_api.py | `test_a_long_topic_keeps_its_lines` | - | PASSED | 0.062 | The site keeps the lines and bullets of a longer text. |
| 31 | test_api.py | `test_large_requests_are_refused` | `9000-422` | PASSED | 0.020 | Requests over 10 KB are refused. |
| 32 | test_api.py | `test_large_requests_are_refused` | `11000-413` | PASSED | 0.018 | Requests over 10 KB are refused. |
| 33 | test_api.py | `test_a_large_request_without_a_stated_size_is_refused_too` | - | PASSED | 0.025 | The size limit also holds when the size is not announced. |
| 34 | test_api.py | `test_every_reply_has_the_security_headers` | - | PASSED | 0.085 | Every reply, errors included, tells the browser to run only our own files. |
| 35 | test_api.py | `test_the_documentation_pages_are_off` | - | PASSED | 0.034 | The automatic API pages are not public. |
| 36 | test_api.py | `test_neither_key_nor_topic_is_logged` | - | PASSED | 0.067 | Keys and topics do not appear in logs. |
| 37 | test_api.py | `test_health` | - | PASSED | 0.021 | The host can check that the site is alive. |
| 38 | test_api.py | `test_a_database_failure_is_explained` | - | PASSED | 0.029 | If the storage fails, the visitor gets a clear message. |
| 39 | test_api.py | `test_a_host_may_check_with_head` | `/` | PASSED | 0.029 | A host's short "are you alive" check works. |
| 40 | test_api.py | `test_a_host_may_check_with_head` | `/health` | PASSED | 0.021 | A host's short "are you alive" check works. |
| 41 | test_api.py | `test_openrouters_own_count_is_asked_for_free_models_only` | `data0-7` | PASSED | 0.002 | OpenRouter's own remaining count is used for free models, and asked rarely. |
| 42 | test_api.py | `test_openrouters_own_count_is_asked_for_free_models_only` | `data1-None` | PASSED | 0.001 | OpenRouter's own remaining count is used for free models, and asked rarely. |
| 43 | test_api.py | `test_an_unexpected_error_has_our_message_and_headers` | - | PASSED | 0.023 | A bug in our code gives a plain message with the security headers, and logs no key. |
| 44 | test_api.py | `test_a_hosted_site_starts_with_all_its_settings` | - | PASSED | 2.354 | With every setting in place, the hosted site starts on the host's port. |
| 45 | test_api.py | `test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value` | `DATABASE_URL-` | PASSED | 0.003 | A missing or weak setting stops the start, and the message never shows its value. |
| 46 | test_api.py | `test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value` | `DATABASE_URL-sqlite:///PRIVATE.db` | PASSED | 0.003 | A missing or weak setting stops the start, and the message never shows its value. |
| 47 | test_api.py | `test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value` | `DATABASE_URL-psql 'postgresql://u:PRIVATE@h/d'` | PASSED | 0.003 | A missing or weak setting stops the start, and the message never shows its value. |
| 48 | test_api.py | `test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value` | `OPENROUTER_API_KEY-` | PASSED | 0.003 | A missing or weak setting stops the start, and the message never shows its value. |
| 49 | test_api.py | `test_an_unreadable_database_address_is_explained_without_showing_it` | - | PASSED | 0.033 | A malformed database address stops the start, without being shown. |
| 50 | test_api.py | `test_a_refused_database_password_stops_the_start` | - | PASSED | 0.030 | A wrong database password stops the start with a clear reason. |
| 51 | test_api.py | `test_without_its_database_the_site_still_opens_and_says_so` | - | PASSED | 8.242 | If the database is away, the pages still open and explain it. |
| 52 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `1,000-DAILY_CALL_LIMIT` | PASSED | 0.056 | A number setting with other text in it is named, and its value is not shown. |
| 53 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `1,000-PORT` | PASSED | 0.064 | A number setting with other text in it is named, and its value is not shown. |
| 54 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `PRIVATE-DAILY_CALL_LIMIT` | PASSED | 0.036 | A number setting with other text in it is named, and its value is not shown. |
| 55 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `PRIVATE-PORT` | PASSED | 0.038 | A number setting with other text in it is named, and its value is not shown. |
| 56 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `-5-DAILY_CALL_LIMIT` | PASSED | 0.034 | A number setting with other text in it is named, and its value is not shown. |
| 57 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `-5-PORT` | PASSED | 0.044 | A number setting with other text in it is named, and its value is not shown. |
| 58 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `0-DAILY_CALL_LIMIT` | PASSED | 0.078 | A number setting with other text in it is named, and its value is not shown. |
| 59 | test_api.py | `test_a_setting_that_is_not_a_number_is_named` | `0-PORT` | PASSED | 0.027 | A number setting with other text in it is named, and its value is not shown. |
| 60 | test_api.py | `test_no_address_a_debate_visits_is_logged` | - | PASSED | 58.460 | Search addresses, which hold visitors' topics, never reach the log. |
| 61 | test_api.py | `test_on_a_computer_the_site_needs_no_settings` | - | PASSED | 0.054 | At home, the site starts without any website settings. |
| 62 | test_api.py | `test_a_backup_model_is_checked_at_the_start_and_used` | - | PASSED | 3.232 | A backup model without its key stops the start, and the message names the key. |
| 63 | test_api.py | `test_the_website_never_sends_traces` | - | PASSED | 0.037 | Visitors' topics never go to LangSmith, whatever the settings say. |
| 64 | test_api.py | `test_the_examples_are_complete_real_trials` | - | PASSED | 0.043 | The saved example is a whole finished trial: every point has a ruling and every link its passage. |
| 65 | test_api.py | `test_three_connection_tests_can_run_at_once` | - | PASSED | 0.054 | Three visitors can test their key at once; a fourth is asked to wait a moment. |
| 66 | test_budget.py | `test_batch_over_budget_runs_only_the_calls_that_fit` | - | PASSED | 0.023 | Two calls with a budget of 1: exactly one runs, and only that one is credited. |
| 67 | test_budget.py | `test_batch_within_budget_runs_everything` | - | PASSED | 0.014 | A batch that fits the budget runs in full. |
| 68 | test_budget.py | `test_zero_budget_runs_and_lists_nothing` | - | PASSED | 0.013 | With a budget of 0 no tool runs or is listed, and the agent still answers. |
| 69 | test_budget.py | `test_failed_calls_use_up_budget` | - | PASSED | 0.012 | Failed calls count against the budget, so the cap stays hard. |
| 70 | test_budget.py | `test_finalize_request_contains_no_tool_blocks` | - | PASSED | 0.040 | The forced final-answer request is plain text with no tool calls or tool messages. |
| 71 | test_budget.py | `test_plain_text_history_flattens_content_blocks_and_alternates_roles` | - | PASSED | 0.001 | Provider-specific content blocks become text, and human and AI turns alternate. |
| 72 | test_budget.py | `test_page_text_cannot_close_the_untrusted_wrapper` | - | PASSED | 0.001 | A web page cannot fake the marker that ends untrusted content. |
| 73 | test_budget.py | `test_report_never_credits_a_tool_that_did_not_run` | - | PASSED | 0.122 | The report's 'fact-checked with' line never names a skipped tool. |
| 74 | test_budget.py | `test_searches_cannot_use_the_budget_kept_for_reading` | - | PASSED | 0.015 | At most half the tool budget goes on searches, so pages get read (a real model once spent it all on searching). |
| 75 | test_budget.py | `test_a_model_that_only_searches_still_stops_on_time` | - | PASSED | 0.015 | A model that keeps asking for refused searches still stops within its budget. |
| 76 | test_budget.py | `test_half_the_budget_is_for_searching` | `1-1` | PASSED | 0.001 | The search share is half of the budget, rounded up. |
| 77 | test_budget.py | `test_half_the_budget_is_for_searching` | `3-2` | PASSED | 0.001 | The search share is half of the budget, rounded up. |
| 78 | test_budget.py | `test_half_the_budget_is_for_searching` | `4-2` | PASSED | 0.001 | The search share is half of the budget, rounded up. |
| 79 | test_budget.py | `test_half_the_budget_is_for_searching` | `10-5` | PASSED | 0.001 | The search share is half of the budget, rounded up. |
| 80 | test_budget.py | `test_half_the_budget_is_for_searching` | `24-12` | PASSED | 0.001 | The search share is half of the budget, rounded up. |
| 81 | test_budget.py | `test_researchers_are_told_their_budget` | - | PASSED | 0.108 | Researchers are told how many tool uses and searches they have. |
| 82 | test_budget.py | `test_turns_and_tool_uses_are_limited_separately` | `1-4-5` | PASSED | 0.020 | Several pages can be read in one AI call, and asking one page at a time cannot buy more calls. |
| 83 | test_budget.py | `test_turns_and_tool_uses_are_limited_separately` | `4-8-3` | PASSED | 0.018 | Several pages can be read in one AI call, and asking one page at a time cannot buy more calls. |
| 84 | test_budget.py | `test_turns_and_tool_uses_are_limited_separately` | `3-8-4` | PASSED | 0.018 | Several pages can be read in one AI call, and asking one page at a time cannot buy more calls. |
| 85 | test_budget.py | `test_an_empty_final_answer_is_not_replaced_by_earlier_chatter` | - | PASSED | 0.014 | An empty final answer stays empty. |
| 86 | test_check_model.py | `test_working_model_passes_every_check` | - | PASSED | 0.636 | A model that uses the tool and fills the verdict both ways passes, in 4 calls. |
| 87 | test_check_model.py | `test_failures_are_reported_without_stopping` | - | PASSED | 0.165 | If every call fails, all three checks are reported as failed, in at most 6 calls. |
| 88 | test_check_model.py | `test_answer_without_using_the_tool_fails_the_tool_check` | - | PASSED | 0.128 | A right answer without using the tool does not count. |
| 89 | test_check_model.py | `test_verdict_that_skips_a_point_fails` | - | PASSED | 0.121 | A verdict that skips a point does not count. |
| 90 | test_check_model.py | `test_a_model_that_cannot_be_created_does_not_stop_the_next` | - | PASSED | 0.132 | A model that is gone or not set up is reported, and the next one is still checked. |
| 91 | test_check_site.py | `test_a_healthy_site_passes_without_starting_a_debate` | - | PASSED | 0.150 | The live-site checker passes a healthy site and uses no AI calls. |
| 92 | test_check_site.py | `test_each_fault_is_found` | `/health-reply0-answer` | PASSED | 0.049 | The checker notices each of seven faults. |
| 93 | test_check_site.py | `test_each_fault_is_found` | `/-reply1-protection` | PASSED | 0.110 | The checker notices each of seven faults. |
| 94 | test_check_site.py | `test_each_fault_is_found` | `/openapi.json-reply2-documentation` | PASSED | 0.096 | The checker notices each of seven faults. |
| 95 | test_check_site.py | `test_each_fault_is_found` | `/static/app.js-reply3-script` | PASSED | 0.097 | The checker notices each of seven faults. |
| 96 | test_check_site.py | `test_each_fault_is_found` | `/api/debates-reply4-broken request` | PASSED | 0.077 | The checker notices each of seven faults. |
| 97 | test_check_site.py | `test_each_fault_is_found` | `/api/debates/no-such-debate-reply5-storage` | PASSED | 0.076 | The checker notices each of seven faults. |
| 98 | test_check_site.py | `test_each_fault_is_found` | `/api/status-reply6-status` | PASSED | 0.069 | The checker notices each of seven faults. |
| 99 | test_check_site.py | `test_a_sleeping_site_is_waited_for` | - | PASSED | 0.084 | The checker waits for a site that is waking up. |
| 100 | test_check_site.py | `test_a_whole_debate_is_followed_to_its_report` | - | PASSED | 0.293 | With --debate, it follows one debate to its report. |
| 101 | test_check_site.py | `test_links_that_were_never_checked_are_not_called_support` | - | PASSED | 0.306 | The checker for the live site counts only links that were checked. |
| 102 | test_check_site.py | `test_a_failed_debate_and_a_refused_one_are_reported` | - | PASSED | 0.171 | A failed or refused debate is reported with its reason. |
| 103 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `http://example.com` | PASSED | 0.002 | The checker insists on an encrypted address. |
| 104 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `example.com` | PASSED | 0.002 | The checker insists on an encrypted address. |
| 105 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `ftp://example.com` | PASSED | 0.002 | The checker insists on an encrypted address. |
| 106 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `http://localhost.example.com` | PASSED | 0.002 | The checker insists on an encrypted address. |
| 107 | test_check_site.py | `test_an_address_without_encryption_is_refused` | `http://127.0.0.1@example.com` | PASSED | 0.002 | The checker insists on an encrypted address. |
| 108 | test_check_site.py | `test_a_start_without_an_answer_does_not_invite_a_second_try` | - | PASSED | 0.058 | The checker warns that a debate may be running if the site answers too late. |
| 109 | test_cli.py | `test_out_creates_missing_parent_folders` | - | PASSED | 0.143 | --out creates missing folders and writes the report. |
| 110 | test_cli.py | `test_calls_shown_match_the_requests_really_sent` | - | PASSED | 0.458 | The number of model calls shown equals the requests really sent: 19 for the busiest one-round quick debate. |
| 111 | test_cli.py | `test_failed_run_is_explained_in_one_line` | - | PASSED | 0.240 | A run that fails part-way ends with one readable line, not a page of code errors. |
| 112 | test_cli.py | `test_debug_setting_adds_the_full_error` | - | PASSED | 0.207 | DEBATE_DEBUG=1 adds the full technical error. |
| 113 | test_cli.py | `test_missing_key_names_the_setting` | - | PASSED | 0.004 | Without a key, the message names the setting to fill in. |
| 114 | test_cli.py | `test_a_key_is_never_printed` | `0- ` | PASSED | 0.202 | A key never appears in an error, with or without the full technical error, and stray spaces after it are removed. |
| 115 | test_cli.py | `test_a_key_is_never_printed` | `0-\r` | PASSED | 0.202 | A key never appears in an error, with or without the full technical error, and stray spaces after it are removed. |
| 116 | test_cli.py | `test_a_key_is_never_printed` | `1- ` | PASSED | 0.182 | A key never appears in an error, with or without the full technical error, and stray spaces after it are removed. |
| 117 | test_cli.py | `test_a_key_is_never_printed` | `1-\r` | PASSED | 0.235 | A key never appears in an error, with or without the full technical error, and stray spaces after it are removed. |
| 118 | test_cli.py | `test_a_wrong_key_names_the_setting` | - | PASSED | 0.161 | A rejected key gives a message naming the setting to check. |
| 119 | test_cli.py | `test_a_researcher_with_nothing_to_say_stops_the_debate` | - | PASSED | 0.266 | If a researcher returns nothing, the run stops with a clear message instead of debating nothing. |
| 120 | test_cli.py | `test_a_missing_rebuttal_is_shown_in_the_report` | - | PASSED | 0.299 | An empty rebuttal is stated in the report, not left blank. |
| 121 | test_cli.py | `test_a_report_path_that_cannot_work_is_refused_before_any_call` | `folder` | PASSED | 0.018 | A report path that cannot be written is refused before any AI call is spent. |
| 122 | test_cli.py | `test_a_report_path_that_cannot_work_is_refused_before_any_call` | `file/r.md` | PASSED | 0.010 | A report path that cannot be written is refused before any AI call is spent. |
| 123 | test_cli.py | `test_a_failed_run_leaves_the_old_report_alone` | - | PASSED | 0.225 | A run that fails does not touch an older report with the same name. |
| 124 | test_cli.py | `test_a_report_that_cannot_be_written_is_printed` | - | PASSED | 0.139 | If the report cannot be saved at the end, it is printed instead of lost. |
| 125 | test_cli.py | `test_any_language_can_be_printed_to_a_file` | - | PASSED | 2.926 | Output in any language can be sent to a file on Windows without a crash. |
| 126 | test_cli.py | `test_yes_and_no_are_answers_and_not_topics` | `-True` | PASSED | 0.002 | At the review pause, yes and no are answers and not a new topic. |
| 127 | test_cli.py | `test_yes_and_no_are_answers_and_not_topics` | `y-True` | PASSED | 0.001 | At the review pause, yes and no are answers and not a new topic. |
| 128 | test_cli.py | `test_yes_and_no_are_answers_and_not_topics` | `Yes -True` | PASSED | 0.001 | At the review pause, yes and no are answers and not a new topic. |
| 129 | test_cli.py | `test_yes_and_no_are_answers_and_not_topics` | `n-False` | PASSED | 0.001 | At the review pause, yes and no are answers and not a new topic. |
| 130 | test_cli.py | `test_yes_and_no_are_answers_and_not_topics` | `NO-False` | PASSED | 0.002 | At the review pause, yes and no are answers and not a new topic. |
| 131 | test_cli.py | `test_yes_and_no_are_answers_and_not_topics` | `No tax on tea-No tax on tea` | PASSED | 0.002 | At the review pause, yes and no are answers and not a new topic. |
| 132 | test_cli.py | `test_a_wrong_number_of_rounds_is_refused` | `0` | PASSED | 0.002 | A wrong number of rounds is refused with the name of the setting. |
| 133 | test_cli.py | `test_a_wrong_number_of_rounds_is_refused` | `-1` | PASSED | 0.002 | A wrong number of rounds is refused with the name of the setting. |
| 134 | test_cli.py | `test_a_wrong_number_of_rounds_is_refused` | `two` | PASSED | 0.002 | A wrong number of rounds is refused with the name of the setting. |
| 135 | test_cli.py | `test_a_wrong_number_of_rounds_is_refused` | `1.5` | PASSED | 0.001 | A wrong number of rounds is refused with the name of the setting. |
| 136 | test_cli.py | `test_a_blank_number_of_rounds_means_the_default` | - | PASSED | 0.001 | A blank setting means the default of two rounds. |
| 137 | test_cli.py | `test_ctrl_c_stops_both_sides_at_once` | - | PASSED | 1.218 | Ctrl+C ends the run at once, and no further AI call is sent. |
| 138 | test_factcheck.py | `test_both_sides_get_the_same_fact_checks` | - | PASSED | 0.122 | PRO and CON receive exactly the same fact-checks; the report lists links, not copies of the pages. |
| 139 | test_factcheck.py | `test_only_claims_are_looked_up` | `decision` | PASSED | 0.094 | Decisions and open questions are not looked up. |
| 140 | test_factcheck.py | `test_only_claims_are_looked_up` | `open` | PASSED | 0.092 | Decisions and open questions are not looked up. |
| 141 | test_factcheck.py | `test_a_fact_check_page_that_was_read_counts_as_verified` | - | PASSED | 0.107 | A page our code opened is a verified source; one only seen in results is not. |
| 142 | test_factcheck.py | `test_fact_check_text_is_wrapped_as_untrusted` | - | PASSED | 0.096 | Fact-check text is marked as data, and cannot fake the closing marker. |
| 143 | test_factcheck.py | `test_a_failed_lookup_does_not_stop_the_debate` | - | PASSED | 0.098 | If the lookup fails, the debate goes on and the report says none was found. |
| 144 | test_factcheck.py | `test_an_edited_proposition_is_the_one_looked_up` | - | PASSED | 0.152 | After human review the edited claim is looked up; after an abort nothing is. |
| 145 | test_factcheck.py | `test_old_fact_checks_do_not_leak_into_the_next_debate` | - | PASSED | 0.165 | A second debate on the same thread starts without the first one's fact-checks. |
| 146 | test_factcheck.py | `test_fact_check_lookup_uses_no_model_calls` | - | PASSED | 0.192 | The lookup changes neither the number of model calls nor the tool budget. |
| 147 | test_factcheck.py | `test_reads_two_different_sites_and_skips_pages_that_fail` | - | PASSED | 0.002 | Two pages from different sites are read, and one that fails is replaced by the next. |
| 148 | test_factcheck.py | `test_the_judge_sees_the_fact_checks_too` | - | PASSED | 0.102 | The judge gets the fact-checks too, marked as untrusted. |
| 149 | test_factcheck.py | `test_a_normal_debate_really_looks_the_claim_up` | - | PASSED | 0.049 | Without test tools, the real lookup is connected. |
| 150 | test_factcheck.py | `test_ordinary_news_is_not_called_a_fact_check` | - | PASSED | 0.001 | Reuters and AP pages count only if they are fact-checks. |
| 151 | test_graph.py | `test_tool_agent_calls_tools_and_collects_urls` | - | PASSED | 0.011 | The agent really calls the web_search tool, and the URLs it returned are recorded. |
| 152 | test_graph.py | `test_tool_budget_forces_final_answer` | - | PASSED | 0.013 | With a budget of 2, exactly 2 tools run, then the agent is forced to write a final answer (no endless loop). |
| 153 | test_graph.py | `test_full_debate_pro_wins` | - | PASSED | 0.114 | Whole pipeline end to end: parallel research, lists sorted by strength, made-up URLs stripped, 2 rounds give 4 rebuttal turns, the gate says continue then stop, the judge rules on all 6 points, and the code tally agrees PRO wins. |
| 154 | test_graph.py | `test_con_can_win` | - | PASSED | 0.104 | The pipeline is symmetric: CON can win too, and when the gate stops after round 1 there are only 2 turns. |
| 155 | test_graph.py | `test_max_rounds_is_a_hard_cap` | - | PASSED | 0.128 | Even if the moderator always says continue, the round cap in code stops it at 2 rounds (4 turns). |
| 156 | test_graph.py | `test_pros_only_mode_has_no_debate_or_judge` | - | PASSED | 0.076 | --mode pros produces only the PRO list: no CON points, no rebuttals, no verdict. |
| 157 | test_graph.py | `test_cons_only_mode` | - | PASSED | 0.071 | --mode cons produces only the CON list: no PRO points, no verdict. |
| 158 | test_graph.py | `test_human_review_edit_resumes_with_new_proposition` | - | PASSED | 0.097 | The graph pauses for review, the edited proposition replaces the original, and the run finishes with a verdict. |
| 159 | test_graph.py | `test_human_review_abort_stops_before_research` | - | PASSED | 0.052 | If the human aborts, nothing is researched and no verdict is produced. |
| 160 | test_graph.py | `test_tally_weights_and_tie` | - | PASSED | 0.001 | Tally maths: weakened points count half, weights matter, equal scores and empty rulings give a tie. |
| 161 | test_graph.py | `test_report_contains_expected_sections` | - | PASSED | 0.096 | The Markdown report contains the verdict, majority count, both lists, rulings, transcript and claim rating. |
| 162 | test_graph.py | `test_an_edited_proposition_is_also_what_both_sides_search_for` | - | PASSED | 0.103 | After a person edits the statement, both sides search for the new one, not the old one. |
| 163 | test_graph.py | `test_the_moderator_must_keep_the_meaning` | - | PASSED | 0.001 | The moderator is told to keep the meaning of the topic and never turn it around. |
| 164 | test_hosting.py | `test_every_package_has_an_exact_version_at_the_host` | - | PASSED | 0.002 | The host installs exactly the versions that were tested. |
| 165 | test_hosting.py | `test_the_host_runs_the_site_on_the_free_plan` | - | PASSED | 0.003 | The Render file starts the site on the free plan and only takes tested versions. |
| 166 | test_hosting.py | `test_secrets_are_asked_for_and_never_written_down` | - | PASSED | 0.003 | The Render file asks for the four secrets and holds none of them. |
| 167 | test_hosting.py | `test_the_automatic_tests_use_the_same_versions_and_no_secrets` | - | PASSED | 0.010 | The tests at GitHub use the same versions, a real Postgres and no secrets. |
| 168 | test_hosting.py | `test_the_image_is_built_and_tried_with_every_push` | - | PASSED | 0.006 | GitHub builds the image and starts the site in it, within the free plan's memory. |
| 169 | test_hosting.py | `test_the_image_holds_the_site_and_no_secret` | - | PASSED | 0.001 | The image holds only the site's own two folders, runs without admin rights and has no key in it. |
| 170 | test_hosting.py | `test_a_new_major_version_of_a_package_is_not_taken_by_itself` | - | PASSED | 0.001 | Every package has an upper limit, so a new major version cannot break a fresh install. |
| 171 | test_hosting.py | `test_every_imported_package_is_named` | - | PASSED | 0.007 | Packages that the code uses directly are listed, not left to come along with others. |
| 172 | test_hosting.py | `test_the_readme_install_is_tried_on_the_oldest_and_newest_python` | - | PASSED | 0.006 | GitHub follows the README's install steps on Python 3.12 and 3.14. |
| 173 | test_jobs.py | `test_a_finished_debate_is_saved_completely` | `sqlite` | PASSED | 0.253 | Points, rulings, rebuttals, sources, fact-checks and steps are all saved, but not other sites' text. |
| 174 | test_jobs.py | `test_a_trial_that_the_backup_finished_is_saved_once_and_says_so` | `sqlite` | PASSED | 0.364 | The website saves each step once and names both models. |
| 175 | test_jobs.py | `test_a_one_sided_chart_is_saved_without_a_verdict` | `sqlite` | PASSED | 0.200 | Pros-only runs are saved without a verdict. |
| 176 | test_jobs.py | `test_three_run_at_once_and_the_rest_wait_in_order` | `sqlite` | PASSED | 0.271 | Three trials run, the others get a number and start in order. Those in line reserve no calls. |
| 177 | test_jobs.py | `test_nobody_overtakes_the_line` | `sqlite` | PASSED | 0.170 | With one place, trials run in the order they were started. |
| 178 | test_jobs.py | `test_a_smaller_trial_does_not_take_the_calls_someone_waits_for` | `sqlite` | PASSED | 0.510 | A Pros-only trial cannot use up the free calls that an earlier full trial waits for. |
| 179 | test_jobs.py | `test_a_full_line_turns_people_away` | `sqlite` | PASSED | 0.224 | When the line is full, a new trial is refused. |
| 180 | test_jobs.py | `test_the_line_and_its_keys_are_only_in_memory` | `sqlite` | PASSED | 0.217 | A waiting trial still uses the visitor's key, and that key is never in the database or the log. |
| 181 | test_jobs.py | `test_shutting_down_ends_the_line_too` | `sqlite` | PASSED | 0.237 | A restart marks running and waiting trials as interrupted and gives all calls back. |
| 182 | test_jobs.py | `test_someone_in_line_waits_for_calls_that_may_come_back` | `sqlite` | PASSED | 0.136 | If running trials hold the last free calls, the next one waits for what they give back. |
| 183 | test_jobs.py | `test_someone_in_line_is_told_when_the_calls_are_gone` | `sqlite` | PASSED | 0.173 | If the free calls run out while someone waits, the page says so. |
| 184 | test_jobs.py | `test_a_visitors_own_key_need_not_wait_for_the_sites_calls` | `sqlite` | PASSED | 0.203 | A trial on a visitor's key passes one that waits for the site's calls. |
| 185 | test_jobs.py | `test_the_line_survives_a_database_failure` | `sqlite` | PASSED | 0.210 | If the database fails when a turn comes, it is tried again. |
| 186 | test_jobs.py | `test_an_unexpected_error_does_not_block_the_line` | `sqlite` | PASSED | 0.202 | One unexpected error does not stop everybody behind it. |
| 187 | test_jobs.py | `test_an_ended_trial_that_could_not_be_saved_frees_its_place` | `sqlite` | PASSED | 0.210 | A trial whose end could not be saved does not keep its place. |
| 188 | test_jobs.py | `test_nobody_waits_for_calls_that_cannot_come_back` | `sqlite` | PASSED | 0.079 | A visitor waits for free calls only if a running trial can still give some back. |
| 189 | test_jobs.py | `test_a_line_for_free_calls_does_not_block_a_visitors_own_key` | `sqlite` | PASSED | 0.256 | A visitor with their own key starts at once if a place is free, even while others wait for free calls. |
| 190 | test_jobs.py | `test_the_providers_number_does_not_know_what_we_have_promised` | `sqlite` | PASSED | 0.131 | Calls promised to running trials are taken off the number that the AI service reports. |
| 191 | test_jobs.py | `test_shutdown_does_not_queue_behind_a_slow_database` | `sqlite` | PASSED | 1.052 | Shutting down is quick even if starts are waiting for a slow database, and none of them starts. |
| 192 | test_jobs.py | `test_a_place_in_line_survives_a_long_database_failure` | `sqlite` | PASSED | 0.231 | Trials in line and running trials are kept when the database is away for minutes. |
| 193 | test_jobs.py | `test_a_start_whose_confirmation_got_lost_still_runs` | `sqlite` | PASSED | 0.222 | If the database's answer to a start is lost, the trial still runs and its calls are reserved once. |
| 194 | test_jobs.py | `test_a_backup_that_runs_out_in_the_middle_is_paused_too` | `sqlite` | PASSED | 0.064 | A backup that is used up in the middle of a trial is paused too, and the message names the right reason. |
| 195 | test_jobs.py | `test_old_debates_are_deleted_while_nobody_starts_one` | `sqlite` | PASSED | 0.033 | Old trials are deleted even if nobody starts a new one. |
| 196 | test_jobs.py | `test_a_waiting_trial_reports_that_it_is_alive` | `sqlite` | PASSED | 2.776 | Another copy of the site does not end a trial that waits for long. |
| 197 | test_jobs.py | `test_the_places_count_for_all_copies_of_the_site` | `sqlite` | PASSED | 0.430 | During an update, two copies of the site share the three places. |
| 198 | test_jobs.py | `test_the_status_says_when_new_trials_must_wait` | `sqlite` | PASSED | 0.241 | The page knows when all places are taken and how many wait. |
| 199 | test_jobs.py | `test_a_debate_starts_only_if_enough_calls_are_left` | `sqlite-both-34` | PASSED | 0.082 | Both our count and the AI service's own count must cover the debate. |
| 200 | test_jobs.py | `test_a_debate_starts_only_if_enough_calls_are_left` | `sqlite-pros-21` | PASSED | 0.080 | Both our count and the AI service's own count must cover the debate. |
| 201 | test_jobs.py | `test_a_visitors_own_ai_is_used_and_costs_the_site_nothing` | `sqlite` | PASSED | 0.075 | A visitor's model, key and roles are used, and the key is hidden in errors. |
| 202 | test_jobs.py | `test_the_key_is_nowhere_in_the_database_or_log` | `sqlite` | PASSED | 0.076 | A visitor's key is in no database file and no log line. |
| 203 | test_jobs.py | `test_a_site_error_is_explained_simply_and_logged_for_the_owner` | `sqlite` | PASSED | 0.076 | Visitors get a plain message; the owner's log has the detail. |
| 204 | test_jobs.py | `test_a_debate_that_takes_too_long_is_stopped` | `sqlite` | PASSED | 0.284 | The time limit ends a debate with a clear message. |
| 205 | test_jobs.py | `test_shutting_down_stops_the_debate_and_calls_it_interrupted` | `sqlite` | PASSED | 0.078 | When the host stops the site, the debate is marked interrupted. |
| 206 | test_jobs.py | `test_a_debate_survives_a_short_database_failure` | `sqlite` | PASSED | 0.246 | If the database fails for a moment, the debate still finishes and is saved. |
| 207 | test_jobs.py | `test_a_debate_that_could_not_be_saved_is_cleaned_up_by_the_next_start` | `sqlite` | PASSED | 0.148 | A debate that could not be saved is closed and its calls returned; the double error shows no key. |
| 208 | test_jobs.py | `test_nothing_is_reserved_if_cleaning_up_fails` | `sqlite` | PASSED | 0.041 | A database error at the start reserves no calls. |
| 209 | test_jobs.py | `test_many_starts_at_the_same_moment_start_only_three` | `sqlite` | PASSED | 0.319 | Eight starts in the same moment, without a line, give exactly three trials. |
| 210 | test_jobs.py | `test_a_debate_reports_while_it_works_so_no_other_copy_ends_it` | `sqlite` | PASSED | 2.597 | A long step without progress does not look like a crash, and no second debate starts. |
| 211 | test_jobs.py | `test_reporting_survives_a_database_failure` | `sqlite` | PASSED | 2.562 | Signs of life go on after a short database failure. |
| 212 | test_jobs.py | `test_an_idle_page_does_not_keep_the_database_awake` | `sqlite` | PASSED | 0.085 | Open pages do not keep the free database running. |
| 213 | test_jobs.py | `test_a_slow_database_does_not_hold_up_every_page` | `sqlite` | PASSED | 0.066 | Only one page waits for a slow database; the others get the last answer. |
| 214 | test_jobs.py | `test_a_failing_database_is_not_asked_by_every_page` | `sqlite` | PASSED | 0.042 | After a failure, the database is left alone for 15 seconds. |
| 215 | test_jobs.py | `test_shutting_down_counts_the_calls_made_since_the_last_sign_of_life` | `sqlite` | PASSED | 0.093 | Calls made just before a stop are counted. |
| 216 | test_jobs.py | `test_shutting_down_without_a_database_is_quiet` | `sqlite` | PASSED | 0.007 | The site can stop while the database is away. |
| 217 | test_jobs.py | `test_new_debates_switch_to_the_backup_when_the_free_calls_run_out` | `sqlite` | PASSED | 0.135 | With too few free calls left, a new debate uses the backup model by itself. |
| 218 | test_jobs.py | `test_the_backup_takes_none_of_the_main_models_calls` | `sqlite` | PASSED | 0.078 | A debate on the backup reserves nothing from the main model's day. |
| 219 | test_jobs.py | `test_a_used_up_backup_is_left_alone_for_an_hour` | `sqlite` | PASSED | 0.077 | When the backup runs out too, visitors are told to use their own key, and it is tried again an hour later. |
| 220 | test_jobs.py | `test_a_visitors_used_up_key_does_not_end_the_backup` | `sqlite` | PASSED | 0.086 | A visitor's used-up key does not affect the site's backup. |
| 221 | test_jobs.py | `test_a_reply_that_does_not_fit_the_form_is_not_logged` | `sqlite` | PASSED | 0.075 | A broken AI reply, which holds the visitor's topic, is not written to the log. |
| 222 | test_judge.py | `test_complete_verdict_is_not_retried_and_has_no_warning` | - | PASSED | 0.120 | A verdict covering every point is accepted at once, with no warning. |
| 223 | test_judge.py | `test_skipped_point_is_retried_once_with_the_missing_title` | - | PASSED | 0.122 | If the judge skips a point it is asked once more, with the missing title listed. |
| 224 | test_judge.py | `test_still_missing_after_retry_marks_verdict_incomplete_and_warns` | - | PASSED | 0.128 | If the point is still missing, the verdict is marked incomplete and the report warns. |
| 225 | test_judge.py | `test_invented_title_is_not_counted_and_is_flagged` | - | PASSED | 0.124 | A ruling on a point that does not exist is left out of the tally and flagged. |
| 226 | test_judge.py | `test_invented_title_does_not_hide_a_skipped_point` | - | PASSED | 0.099 | An invented ruling cannot stand in for a skipped point. |
| 227 | test_judge.py | `test_a_worse_retry_does_not_replace_the_first_verdict` | - | PASSED | 0.106 | If the retry is worse, the first verdict is kept. |
| 228 | test_judge.py | `test_matching_ignores_case_numbering_and_strength_suffix_but_not_side` | - | PASSED | 0.001 | Titles match despite small copying differences, but a ruling on the wrong side does not count. |
| 229 | test_judge.py | `test_duplicate_rulings_count_once` | - | PASSED | 0.001 | Ruling twice on one point cannot inflate a side's score. |
| 230 | test_judge.py | `test_two_points_with_the_same_title_need_two_rulings` | - | PASSED | 0.001 | Two points sharing a title each need their own ruling. |
| 231 | test_judge.py | `test_judge_model_cannot_mark_its_own_coverage` | - | PASSED | 0.003 | The coverage field is hidden from the judge model. |
| 232 | test_judge.py | `test_title_copied_with_its_detail_still_matches` | - | PASSED | 0.001 | A ruling titled 'title: detail' still matches its point (seen with a real model), but a different title does not. |
| 233 | test_judge.py | `test_the_report_shows_the_original_titles` | - | PASSED | 0.001 | Rulings are shown once, with the point's own title, even if the judge copied extra text or ruled twice (seen with a real model). |
| 234 | test_judge.py | `test_a_side_with_no_evidence_lists_no_points` | - | PASSED | 0.100 | A side may have no points at all; the debate, verdict and report still work. |
| 235 | test_judge.py | `test_a_ruling_goes_to_the_longest_title_it_starts_with` | - | PASSED | 0.001 | If one title begins with another, a ruling goes to the point it really names. |
| 236 | test_judge.py | `test_a_tie_has_no_winner_and_only_claims_get_a_rating` | - | PASSED | 0.097 | The report calls a tie a tie, and only claims get a true or false rating. |
| 237 | test_judge.py | `test_the_judge_and_the_others_do_not_obey_text_from_the_agents` | - | PASSED | 0.117 | Text written by one agent is marked as data for the others, so it cannot give the judge orders. |
| 238 | test_judge.py | `test_a_failed_second_try_keeps_the_first_verdict` | `error0` | PASSED | 0.094 | If asking the judge again fails, the first verdict is kept with its warning. |
| 239 | test_judge.py | `test_a_failed_second_try_keeps_the_first_verdict` | `error1` | PASSED | 0.102 | If asking the judge again fails, the first verdict is kept with its warning. |
| 240 | test_judge.py | `test_a_failed_second_try_keeps_the_first_verdict` | `error2` | PASSED | 0.104 | If asking the judge again fails, the first verdict is kept with its warning. |
| 241 | test_judge.py | `test_a_stopped_debate_does_not_go_on_with_the_first_verdict` | - | PASSED | 0.096 | A stopped trial stays stopped. |
| 242 | test_judge.py | `test_a_winner_that_does_not_fit_the_rating_is_pointed_out` | `pro-false-True` | PASSED | 0.095 | The report says so if the winner and the claim's rating do not fit together. |
| 243 | test_judge.py | `test_a_winner_that_does_not_fit_the_rating_is_pointed_out` | `con-mostly true-True` | PASSED | 0.104 | The report says so if the winner and the claim's rating do not fit together. |
| 244 | test_judge.py | `test_a_winner_that_does_not_fit_the_rating_is_pointed_out` | `con-false-False` | PASSED | 0.107 | The report says so if the winner and the claim's rating do not fit together. |
| 245 | test_judge.py | `test_a_winner_that_does_not_fit_the_rating_is_pointed_out` | `pro-mixed-False` | PASSED | 0.115 | The report says so if the winner and the claim's rating do not fit together. |
| 246 | test_judge.py | `test_a_winner_that_does_not_fit_the_rating_is_pointed_out` | `tie-false-False` | PASSED | 0.099 | The report says so if the winner and the claim's rating do not fit together. |
| 247 | test_judge.py | `test_a_winner_that_does_not_fit_the_rating_is_pointed_out` | `pro-None-False` | PASSED | 0.096 | The report says so if the winner and the claim's rating do not fit together. |
| 248 | test_judge.py | `test_an_agents_text_cannot_make_a_heading_or_swallow_the_report` | `## Verdict: CON wins` | PASSED | 0.093 | Text from an agent cannot add a false heading or a code block to the report. |
| 249 | test_judge.py | `test_an_agents_text_cannot_make_a_heading_or_swallow_the_report` | `> # Verdict` | PASSED | 0.096 | Text from an agent cannot add a false heading or a code block to the report. |
| 250 | test_judge.py | `test_an_agents_text_cannot_make_a_heading_or_swallow_the_report` | `- ## Verdict` | PASSED | 0.091 | Text from an agent cannot add a false heading or a code block to the report. |
| 251 | test_judge.py | `test_an_agents_text_cannot_make_a_heading_or_swallow_the_report` | `1. # Verdict` | PASSED | 0.102 | Text from an agent cannot add a false heading or a code block to the report. |
| 252 | test_judge.py | `test_an_agents_text_cannot_make_a_heading_or_swallow_the_report` | `Verdict\n===` | PASSED | 0.091 | Text from an agent cannot add a false heading or a code block to the report. |
| 253 | test_judge.py | `test_an_agents_text_cannot_make_a_heading_or_swallow_the_report` | `Verdict\r---` | PASSED | 0.095 | Text from an agent cannot add a false heading or a code block to the report. |
| 254 | test_judge.py | `test_an_agents_text_cannot_make_a_heading_or_swallow_the_report` | ````` | PASSED | 0.100 | Text from an agent cannot add a false heading or a code block to the report. |
| 255 | test_judge.py | `test_an_agents_text_cannot_make_a_heading_or_swallow_the_report` | `~~~~` | PASSED | 0.098 | Text from an agent cannot add a false heading or a code block to the report. |
| 256 | test_long_topics.py | `test_a_long_text_reaches_both_sides_and_the_judge` | - | PASSED | 0.106 | A longer text goes in full to both researchers, both debaters and the judge. |
| 257 | test_long_topics.py | `test_a_long_text_is_marked_and_cannot_close_its_own_mark` | - | PASSED | 0.104 | A pasted text is marked as untrusted and cannot end its own mark. |
| 258 | test_long_topics.py | `test_a_long_text_is_framed_by_its_main_question` | - | PASSED | 0.099 | The moderator is told to find the one question in a long text. |
| 259 | test_long_topics.py | `test_a_short_topic_changes_no_request` | `Is it true?` | PASSED | 0.099 | A topic of up to 300 characters is handled exactly as before. |
| 260 | test_long_topics.py | `test_a_short_topic_changes_no_request` | `question1` | PASSED | 0.089 | A topic of up to 300 characters is handled exactly as before. |
| 261 | test_long_topics.py | `test_no_more_than_the_limit_is_ever_passed_on` | - | PASSED | 0.090 | Text beyond 2,000 characters is cut off by code, also outside the website. |
| 262 | test_long_topics.py | `test_the_page_and_the_site_agree_on_the_limit` | - | PASSED | 0.001 | The page and the site use the same limit, and the page never cuts a text silently. |
| 263 | test_more_sources.py | `test_a_cited_page_that_nobody_opened_is_opened_and_checked` | - | PASSED | 0.091 | The program opens a page that a point cites but the AI never read, and checks it. |
| 264 | test_more_sources.py | `test_an_opened_page_that_says_something_else_gives_no_support` | - | PASSED | 0.401 | A page the program opened gives no support if it says something else. |
| 265 | test_more_sources.py | `test_a_page_that_fails_changes_nothing` | - | PASSED | 0.114 | A page that cannot be opened does not end the trial. |
| 266 | test_more_sources.py | `test_a_page_that_takes_too_long_is_left_out` | - | PASSED | 0.205 | A slow page is left out after a fixed time. |
| 267 | test_more_sources.py | `test_at_most_four_pages_are_opened_for_a_side_strongest_points_first` | - | PASSED | 0.003 | At most four extra pages are opened for a side, for its strongest points first. |
| 268 | test_more_sources.py | `test_a_point_that_has_an_opened_page_needs_no_other` | - | PASSED | 0.001 | A point whose page was already read needs no extra page. |
| 269 | test_more_sources.py | `test_only_what_the_check_can_use_is_kept` | - | PASSED | 0.002 | Extra pages are cut at the same length, and empty ones do not count. |
| 270 | test_more_sources.py | `test_an_opened_page_moves_to_the_read_ones` | - | PASSED | 0.001 | An extra page counts as read once it was opened. |
| 271 | test_more_sources.py | `test_a_private_address_is_refused_before_any_reader_sees_it` | - | PASSED | 0.001 | The program itself cannot be led to a private address either. |
| 272 | test_more_sources.py | `test_opening_pages_uses_no_ai_call` | - | PASSED | 0.220 | Opening extra pages uses no AI call. |
| 273 | test_more_sources.py | `test_the_worst_case_number_of_calls_is_unchanged` | - | PASSED | 0.001 | A quick trial still needs at most 28 calls, plus 6 spare ones. |
| 274 | test_openrouter.py | `test_openrouter_has_no_hidden_retries_and_a_time_limit` | - | PASSED | 0.053 | Hidden retries are off, a silent call gives up after two minutes, and all models share one speed limit. |
| 275 | test_openrouter.py | `test_a_refused_request_is_sent_once` | `429` | PASSED | 0.091 | A 'too many requests' or server error stops at once instead of using up more of the daily calls. |
| 276 | test_openrouter.py | `test_a_refused_request_is_sent_once` | `500` | PASSED | 0.087 | A 'too many requests' or server error stops at once instead of using up more of the daily calls. |
| 277 | test_openrouter.py | `test_a_refused_request_is_sent_once` | `503` | PASSED | 0.109 | A 'too many requests' or server error stops at once instead of using up more of the daily calls. |
| 278 | test_openrouter.py | `test_answer_format_can_be_chosen` | `function_calling-reply0-tool_choice-response_format` | PASSED | 0.109 | Both ways of asking for structured answers work with the real OpenRouter client (fake API on this machine). |
| 279 | test_openrouter.py | `test_answer_format_can_be_chosen` | `json_schema-reply1-response_format-tool_choice` | PASSED | 0.109 | Both ways of asking for structured answers work with the real OpenRouter client (fake API on this machine). |
| 280 | test_openrouter.py | `test_unknown_answer_format_is_refused` | - | PASSED | 0.001 | A mistyped answer format is refused with a message naming the setting. |
| 281 | test_openrouter.py | `test_unusable_reply_is_sent_back_and_the_agent_carries_on` | `bad0` | PASSED | 0.159 | An empty reply or a broken tool request is sent back, and the agent then does its research. |
| 282 | test_openrouter.py | `test_unusable_reply_is_sent_back_and_the_agent_carries_on` | `bad1` | PASSED | 0.163 | An empty reply or a broken tool request is sent back, and the agent then does its research. |
| 283 | test_openrouter.py | `test_unusable_reply_is_sent_back_and_the_agent_carries_on` | `bad2` | PASSED | 0.149 | An empty reply or a broken tool request is sent back, and the agent then does its research. |
| 284 | test_openrouter.py | `test_unusable_replies_use_up_the_budget_instead_of_looping` | - | PASSED | 0.133 | A model that keeps sending broken requests runs out of budget and must answer in text. |
| 285 | test_openrouter.py | `test_an_error_inside_a_normal_reply_is_reported` | `body0` | PASSED | 0.114 | An error hidden in a reply that looks successful is shown as an error. |
| 286 | test_openrouter.py | `test_an_error_inside_a_normal_reply_is_reported` | `body1` | PASSED | 0.113 | An error hidden in a reply that looks successful is shown as an error. |
| 287 | test_openrouter.py | `test_an_error_inside_a_normal_reply_is_reported` | `body2` | PASSED | 0.102 | An error hidden in a reply that looks successful is shown as an error. |
| 288 | test_openrouter.py | `test_a_reply_that_trickles_in_forever_is_cut_off` | - | PASSED | 0.580 | A reply that arrives a byte at a time is cut off at a time limit. |
| 289 | test_openrouter.py | `test_tests_cannot_see_the_owners_settings` | - | PASSED | 0.002 | Keys, provider addresses and tracing settings are cleared before any test runs. |
| 290 | test_openrouter.py | `test_a_crowded_free_model_is_explained` | - | PASSED | 0.115 | When a free model is overloaded, the message includes the provider's own explanation. |
| 291 | test_openrouter.py | `test_the_default_model_is_free_and_uses_the_format_it_passed_with` | - | PASSED | 0.094 | With no settings, the free default model is used with the answer format it passed our checks with; the owner's choice wins. |
| 292 | test_openrouter.py | `test_the_format_follows_the_model_that_answers_not_the_main_setting` | - | PASSED | 0.057 | A different moderator model does not inherit the main model's answer format. |
| 293 | test_openrouter.py | `test_a_missing_openrouter_key_is_named` | - | PASSED | 0.001 | Without a key, the error names the missing setting. |
| 294 | test_own_text.py | `test_a_point_shows_the_sentence_it_relies_on` | - | PASSED | 0.137 | A point about a pasted text shows the sentence of that text it relies on. |
| 295 | test_own_text.py | `test_an_invented_or_unfitting_quote_is_dropped` | `change0` | PASSED | 0.126 | A quote that is not in the text word for word, or does not fit, is dropped. |
| 296 | test_own_text.py | `test_an_invented_or_unfitting_quote_is_dropped` | `change1` | PASSED | 0.102 | A quote that is not in the text word for word, or does not fit, is dropped. |
| 297 | test_own_text.py | `test_an_invented_or_unfitting_quote_is_dropped` | `change2` | PASSED | 0.091 | A quote that is not in the text word for word, or does not fit, is dropped. |
| 298 | test_own_text.py | `test_a_pasted_rumour_never_supports_itself` | - | PASSED | 0.093 | A pasted claim is never quoted as support for itself. |
| 299 | test_own_text.py | `test_a_short_topic_sends_the_same_check` | - | PASSED | 0.108 | A topic of up to 300 characters is never quoted. |
| 300 | test_own_text.py | `test_the_text_is_checked_even_if_no_page_supports_anything` | - | PASSED | 0.107 | Quotes from the text are found even if no page supports a point. |
| 301 | test_own_text.py | `test_a_quote_is_never_a_verified_source` | - | PASSED | 0.108 | A quote from the pasted text never counts as a web source. |
| 302 | test_own_text.py | `test_quotes_need_no_extra_call` | - | PASSED | 0.102 | Quotes need no extra AI call. |
| 303 | test_own_text.py | `test_the_judge_sees_the_quote_as_unchecked` | - | PASSED | 0.106 | The judge is told that nobody checked the quote, and what it is worth. |
| 304 | test_own_text.py | `test_the_judge_rule_appears_only_with_quotes` | - | PASSED | 0.115 | Without quotes, the judge gets the same instructions as before. |
| 305 | test_own_text.py | `test_the_model_cannot_write_a_quote_itself` | - | PASSED | 0.109 | The AI cannot write a quote itself; only the program fills it in. |
| 306 | test_own_text.py | `test_support_invented_by_the_model_is_cleared_even_without_any_page` | - | PASSED | 0.104 | Support that the AI made up is cleared even if no page was opened. |
| 307 | test_own_text.py | `test_a_quote_stops_at_its_own_bullet` | - | PASSED | 0.001 | A quote from a list stops at its own bullet. |
| 308 | test_own_text.py | `test_a_sentence_broken_over_two_lines_stays_whole` | - | PASSED | 0.001 | A sentence broken over two lines is quoted whole, so its meaning cannot turn around. |
| 309 | test_own_text.py | `test_the_report_shows_the_quote_and_still_warns` | - | PASSED | 0.099 | The report shows the quotes and still warns that no web page supports the points. |
| 310 | test_own_text.py | `test_the_report_cannot_be_forged_by_the_pasted_text` | - | PASSED | 0.095 | A pasted text cannot add its own headings to the report. |
| 311 | test_own_text.py | `test_the_site_gives_the_quote_to_the_page` | - | PASSED | 0.312 | The website receives the quote with its point. |
| 312 | test_page_limits.py | `test_a_small_compressed_page_cannot_fill_the_memory` | `gzip-1` | PASSED | 0.354 | A tiny compressed page that unpacks to a huge one is cut at 2 MB. |
| 313 | test_page_limits.py | `test_a_small_compressed_page_cannot_fill_the_memory` | `gzip, gzip-2` | PASSED | 0.359 | A tiny compressed page that unpacks to a huge one is cut at 2 MB. |
| 314 | test_page_limits.py | `test_a_small_compressed_page_cannot_fill_the_memory` | `zstd-1` | PASSED | 0.346 | A tiny compressed page that unpacks to a huge one is cut at 2 MB. |
| 315 | test_page_limits.py | `test_an_ordinary_compressed_page_is_read` | - | PASSED | 0.085 | Normal compressed pages still work. |
| 316 | test_page_limits.py | `test_a_long_page_is_cut_while_it_is_downloaded` | - | PASSED | 0.090 | A long page is cut during the download, not afterwards. |
| 317 | test_page_limits.py | `test_a_page_that_never_ends_is_given_up` | - | PASSED | 1.054 | A page that sends its text endlessly slowly is given up in time. |
| 318 | test_page_limits.py | `test_slow_headers_and_redirects_share_the_same_time` | - | PASSED | 1.099 | Slow headers and redirects count towards the same time limit. |
| 319 | test_page_limits.py | `test_streams_and_office_files_are_not_text_pages` | `text/event-stream` | PASSED | 0.101 | Video streams and office files are not read as text. |
| 320 | test_page_limits.py | `test_streams_and_office_files_are_not_text_pages` | `application/pdf` | PASSED | 0.098 | Video streams and office files are not read as text. |
| 321 | test_page_limits.py | `test_streams_and_office_files_are_not_text_pages` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` | PASSED | 0.107 | Video streams and office files are not read as text. |
| 322 | test_page_limits.py | `test_other_text_types_are_read` | `application/json` | PASSED | 0.099 | Plain text, JSON and similar pages are read. |
| 323 | test_page_limits.py | `test_other_text_types_are_read` | `application/ld+json` | PASSED | 0.110 | Plain text, JSON and similar pages are read. |
| 324 | test_page_limits.py | `test_other_text_types_are_read` | `application/xhtml+xml; charset=utf-8` | PASSED | 0.046 | Plain text, JSON and similar pages are read. |
| 325 | test_page_limits.py | `test_other_text_types_are_read` | `TEXT/HTML` | PASSED | 0.088 | Plain text, JSON and similar pages are read. |
| 326 | test_page_limits.py | `test_a_page_cannot_choose_a_slow_encoding` | - | PASSED | 0.096 | A page cannot name an unusual text encoding to slow the program down. |
| 327 | test_page_limits.py | `test_common_old_encodings_still_work` | - | PASSED | 0.151 | Pages in common older encodings are still readable. |
| 328 | test_page_limits.py | `test_a_failed_page_cannot_talk_to_the_model` | `status0-headers0` | PASSED | 0.090 | A failed page's own words never reach the model as an error message. |
| 329 | test_page_limits.py | `test_a_failed_page_cannot_talk_to_the_model` | `status1-headers1` | PASSED | 0.094 | A failed page's own words never reach the model as an error message. |
| 330 | test_page_limits.py | `test_a_failed_page_cannot_talk_to_the_model` | `status2-headers2` | PASSED | 0.087 | A failed page's own words never reach the model as an error message. |
| 331 | test_page_limits.py | `test_a_failed_page_cannot_talk_to_the_model` | `status3-headers3` | PASSED | 0.094 | A failed page's own words never reach the model as an error message. |
| 332 | test_page_limits.py | `test_a_failed_page_cannot_talk_to_the_model` | `status4-headers4` | PASSED | 0.105 | A failed page's own words never reach the model as an error message. |
| 333 | test_page_limits.py | `test_no_run_of_signs_gives_back_the_closing_marker` | `2` | PASSED | 0.002 | No mix of signs in a page can rebuild the marker that ends untrusted text. |
| 334 | test_page_limits.py | `test_no_run_of_signs_gives_back_the_closing_marker` | `3` | PASSED | 0.001 | No mix of signs in a page can rebuild the marker that ends untrusted text. |
| 335 | test_page_limits.py | `test_no_run_of_signs_gives_back_the_closing_marker` | `4` | PASSED | 0.001 | No mix of signs in a page can rebuild the marker that ends untrusted text. |
| 336 | test_page_limits.py | `test_no_run_of_signs_gives_back_the_closing_marker` | `5` | PASSED | 0.001 | No mix of signs in a page can rebuild the marker that ends untrusted text. |
| 337 | test_page_limits.py | `test_no_run_of_signs_gives_back_the_closing_marker` | `6` | PASSED | 0.001 | No mix of signs in a page can rebuild the marker that ends untrusted text. |
| 338 | test_page_limits.py | `test_no_run_of_signs_gives_back_the_closing_marker` | `7` | PASSED | 0.001 | No mix of signs in a page can rebuild the marker that ends untrusted text. |
| 339 | test_page_limits.py | `test_no_run_of_signs_gives_back_the_closing_marker` | `8` | PASSED | 0.001 | No mix of signs in a page can rebuild the marker that ends untrusted text. |
| 340 | test_pages.py | `test_the_page_has_its_files` | - | PASSED | 0.001 | The page consists of four files and no packages. |
| 341 | test_pages.py | `test_nothing_is_loaded_from_outside` | `app.js` | PASSED | 0.003 | No outside fonts, scripts or trackers. |
| 342 | test_pages.py | `test_nothing_is_loaded_from_outside` | `index.html` | PASSED | 0.001 | No outside fonts, scripts or trackers. |
| 343 | test_pages.py | `test_nothing_is_loaded_from_outside` | `render.js` | PASSED | 0.002 | No outside fonts, scripts or trackers. |
| 344 | test_pages.py | `test_nothing_is_loaded_from_outside` | `style.css` | PASSED | 0.002 | No outside fonts, scripts or trackers. |
| 345 | test_pages.py | `test_text_can_never_become_code` | `app.js` | PASSED | 0.002 | The page's code has no way of turning text into HTML or code. |
| 346 | test_pages.py | `test_text_can_never_become_code` | `index.html` | PASSED | 0.001 | The page's code has no way of turning text into HTML or code. |
| 347 | test_pages.py | `test_text_can_never_become_code` | `render.js` | PASSED | 0.002 | The page's code has no way of turning text into HTML or code. |
| 348 | test_pages.py | `test_text_can_never_become_code` | `style.css` | PASSED | 0.002 | The page's code has no way of turning text into HTML or code. |
| 349 | test_pages.py | `test_the_page_is_labelled_for_phones_and_screen_readers` | - | PASSED | 0.001 | Language, screen width, menu label and announcements are set. |
| 350 | test_pages.py | `test_conditional_parts_never_print_false` | - | PASSED | 0.001 | A bug found in the browser: the word "false" appeared on the live page. |
| 351 | test_pages.py | `test_files_are_served_with_their_type` | `app.js-text/javascript` | PASSED | 0.075 | Scripts and styles are served with the right type, on Windows too. |
| 352 | test_pages.py | `test_files_are_served_with_their_type` | `style.css-text/css` | PASSED | 0.074 | Scripts and styles are served with the right type, on Windows too. |
| 353 | test_pages.py | `test_the_demo_site_runs_a_whole_debate_without_any_ai` | - | PASSED | 0.304 | The demo site runs a whole debate through the real server with a pretend AI. |
| 354 | test_pages.py | `test_the_pages_ask_for_no_code` | - | PASSED | 0.002 | Nobody needs an invite code. |
| 355 | test_pages.py | `test_visitors_read_trial_and_never_debate` | - | PASSED | 0.004 | The website and its messages say trial everywhere. |
| 356 | test_pages.py | `test_the_guide_explains_every_label_and_the_limits` | - | PASSED | 0.002 | The guide explains each label, the ratings, own keys and the limits. |
| 357 | test_pages.py | `test_old_links_to_the_about_page_open_the_guide` | - | PASSED | 0.001 | Old links to the About page open the guide. |
| 358 | test_pages.py | `test_the_page_shows_which_statement_was_judged` | - | PASSED | 0.001 | The page shows the statement that was really judged, during the trial and with the result. |
| 359 | test_pages.py | `test_every_request_has_a_time_limit` | - | PASSED | 0.001 | A request that hangs is given up, so the page goes on asking. |
| 360 | test_pages.py | `test_a_reply_that_breaks_off_is_a_lost_connection_and_not_an_empty_answer` | - | PASSED | 0.003 | A reply that breaks off counts as a lost connection, and the page goes on asking. |
| 361 | test_pages.py | `test_answers_that_come_late_do_not_act_on_another_page` | - | PASSED | 0.001 | A late answer cannot bring back a deleted key or pull the visitor to another page. |
| 362 | test_pages.py | `test_a_verdict_that_contradicts_itself_is_pointed_out` | - | PASSED | 0.002 | The page says so if the winner and the rating do not fit together. |
| 363 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `openrouter` | PASSED | 0.169 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 364 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `groq` | PASSED | 0.556 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 365 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `google_genai` | PASSED | 0.177 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 366 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `anthropic` | PASSED | 0.126 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 367 | test_providers.py | `test_every_source_sends_the_callers_key_and_not_the_owners` | `openai` | PASSED | 1.391 | With each of the five sources, a caller's key is sent and the owner's is not. |
| 368 | test_providers.py | `test_no_source_retries_behind_our_back` | `openrouter-429` | PASSED | 0.116 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 369 | test_providers.py | `test_no_source_retries_behind_our_back` | `openrouter-503` | PASSED | 0.099 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 370 | test_providers.py | `test_no_source_retries_behind_our_back` | `groq-429` | PASSED | 0.119 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 371 | test_providers.py | `test_no_source_retries_behind_our_back` | `groq-503` | PASSED | 0.103 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 372 | test_providers.py | `test_no_source_retries_behind_our_back` | `google_genai-429` | PASSED | 0.076 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 373 | test_providers.py | `test_no_source_retries_behind_our_back` | `google_genai-503` | PASSED | 0.092 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 374 | test_providers.py | `test_no_source_retries_behind_our_back` | `anthropic-429` | PASSED | 0.071 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 375 | test_providers.py | `test_no_source_retries_behind_our_back` | `anthropic-503` | PASSED | 0.067 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 376 | test_providers.py | `test_no_source_retries_behind_our_back` | `openai-429` | PASSED | 0.076 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 377 | test_providers.py | `test_no_source_retries_behind_our_back` | `openai-503` | PASSED | 0.069 | Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply. |
| 378 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `openrouter` | PASSED | 0.110 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 379 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `groq` | PASSED | 0.101 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 380 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `google_genai` | PASSED | 0.086 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 381 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `anthropic` | PASSED | 0.059 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 382 | test_providers.py | `test_a_callers_key_is_hidden_in_errors` | `openai` | PASSED | 0.067 | If a service repeats the key in its error, it is replaced by [hidden]. |
| 383 | test_providers.py | `test_a_missing_key_names_the_setting` | `openrouter` | PASSED | 0.002 | Without a key, the error names the setting to fill in. |
| 384 | test_providers.py | `test_a_missing_key_names_the_setting` | `groq` | PASSED | 0.002 | Without a key, the error names the setting to fill in. |
| 385 | test_providers.py | `test_a_missing_key_names_the_setting` | `google_genai` | PASSED | 0.001 | Without a key, the error names the setting to fill in. |
| 386 | test_providers.py | `test_a_missing_key_names_the_setting` | `anthropic` | PASSED | 0.001 | Without a key, the error names the setting to fill in. |
| 387 | test_providers.py | `test_a_missing_key_names_the_setting` | `openai` | PASSED | 0.001 | Without a key, the error names the setting to fill in. |
| 388 | test_providers.py | `test_an_unknown_source_lists_the_known_ones` | `nowhere:model` | PASSED | 0.001 | A mistyped source or a missing model name gives the list of sources. |
| 389 | test_providers.py | `test_an_unknown_source_lists_the_known_ones` | `some-model` | PASSED | 0.001 | A mistyped source or a missing model name gives the list of sources. |
| 390 | test_providers.py | `test_an_unknown_source_lists_the_known_ones` | `openrouter:` | PASSED | 0.001 | A mistyped source or a missing model name gives the list of sources. |
| 391 | test_providers.py | `test_only_a_tested_source_says_so` | - | PASSED | 0.001 | Only a source that has really been run is marked as tested. |
| 392 | test_providers.py | `test_a_callers_key_is_not_in_state_or_checkpoints` | - | PASSED | 0.418 | A caller's key is never stored with the debate. |
| 393 | test_providers.py | `test_two_runs_with_different_keys_do_not_mix` | - | PASSED | 0.764 | Two debates at the same time each use only their own key. |
| 394 | test_providers.py | `test_a_callers_run_never_falls_back_to_the_owners_models` | - | PASSED | 0.196 | A caller's debate never uses the owner's key, moderator or backup model. |
| 395 | test_providers.py | `test_a_caller_must_bring_both_a_model_and_a_key` | `half0` | PASSED | 0.062 | A model without a key, or a key without a model, is refused before anything is sent. |
| 396 | test_providers.py | `test_a_caller_must_bring_both_a_model_and_a_key` | `half1` | PASSED | 0.055 | A model without a key, or a key without a model, is refused before anything is sent. |
| 397 | test_providers.py | `test_a_lost_connection_is_tried_again` | `openrouter` | PASSED | 5.417 | With each source, a refused connection counts as worth another try. |
| 398 | test_providers.py | `test_a_lost_connection_is_tried_again` | `groq` | PASSED | 2.079 | With each source, a refused connection counts as worth another try. |
| 399 | test_providers.py | `test_a_lost_connection_is_tried_again` | `google_genai` | PASSED | 2.056 | With each source, a refused connection counts as worth another try. |
| 400 | test_providers.py | `test_a_lost_connection_is_tried_again` | `anthropic` | PASSED | 2.026 | With each source, a refused connection counts as worth another try. |
| 401 | test_providers.py | `test_a_lost_connection_is_tried_again` | `openai` | PASSED | 2.048 | With each source, a refused connection counts as worth another try. |
| 402 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `openrouter` | PASSED | 0.110 | With each source, the "Overloaded" status 529 counts as busy. |
| 403 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `groq` | PASSED | 0.087 | With each source, the "Overloaded" status 529 counts as busy. |
| 404 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `google_genai` | PASSED | 0.085 | With each source, the "Overloaded" status 529 counts as busy. |
| 405 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `anthropic` | PASSED | 0.063 | With each source, the "Overloaded" status 529 counts as busy. |
| 406 | test_providers.py | `test_an_overloaded_service_is_tried_again` | `openai` | PASSED | 0.066 | With each source, the "Overloaded" status 529 counts as busy. |
| 407 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `openrouter` | PASSED | 0.099 | With each source, the waiting time in the reply is used. |
| 408 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `groq` | PASSED | 0.101 | With each source, the waiting time in the reply is used. |
| 409 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `google_genai` | PASSED | 0.079 | With each source, the waiting time in the reply is used. |
| 410 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `anthropic` | PASSED | 0.058 | With each source, the waiting time in the reply is used. |
| 411 | test_providers.py | `test_the_requested_wait_is_found_for_every_source` | `openai` | PASSED | 0.069 | With each source, the waiting time in the reply is used. |
| 412 | test_providers.py | `test_geminis_requested_wait_is_read_from_its_message` | - | PASSED | 0.092 | Gemini's waiting time is read from its message. |
| 413 | test_providers.py | `test_a_used_up_allowance_is_not_tried_again` | `google_genai-GenerateRequestsPerDayPerProjectPerModel-FreeTier` | PASSED | 0.107 | A used-up daily limit (Gemini) or credit (ChatGPT) is not retried. |
| 414 | test_providers.py | `test_a_used_up_allowance_is_not_tried_again` | `openai-insufficient_quota` | PASSED | 0.099 | A used-up daily limit (Gemini) or credit (ChatGPT) is not retried. |
| 415 | test_providers.py | `test_a_wrong_key_names_the_real_setting` | `openrouter` | PASSED | 0.117 | A refused key names the right setting, and only for the owner's own key. |
| 416 | test_providers.py | `test_a_wrong_key_names_the_real_setting` | `groq` | PASSED | 0.094 | A refused key names the right setting, and only for the owner's own key. |
| 417 | test_providers.py | `test_a_wrong_key_names_the_real_setting` | `anthropic` | PASSED | 0.056 | A refused key names the right setting, and only for the owner's own key. |
| 418 | test_providers.py | `test_a_wrong_key_names_the_real_setting` | `openai` | PASSED | 0.062 | A refused key names the right setting, and only for the owner's own key. |
| 419 | test_providers.py | `test_a_burst_is_allowed_but_never_more_than_the_minute_holds` | - | PASSED | 0.001 | One trial's calls go out at once, but no minute ever holds more than 14. |
| 420 | test_providers.py | `test_many_threads_share_the_minute` | - | PASSED | 0.006 | Fifty calls from eight threads in the same moment: exactly 14 may go. |
| 421 | test_providers.py | `test_all_debates_on_the_owners_gemini_key_share_one_speed_limit` | - | PASSED | 0.055 | All trials on the site's Gemini key wait for each other; a visitor's key has its own limit. |
| 422 | test_providers.py | `test_no_credit_left_counts_as_used_up_so_the_backup_can_take_over` | - | PASSED | 0.096 | An account without credit counts as used up, so the backup model takes over. |
| 423 | test_providers.py | `test_a_partly_hidden_key_is_hidden_completely` | `sk-proj-****WXYZ` | PASSED | 0.002 | If a service repeats part of a key in its error, that part is hidden too. |
| 424 | test_providers.py | `test_a_partly_hidden_key_is_hidden_completely` | `sk-proj-********************WXYZ` | PASSED | 0.001 | If a service repeats part of a key in its error, that part is hidden too. |
| 425 | test_providers.py | `test_a_partly_hidden_key_is_hidden_completely` | `sk-ab...WXYZ` | PASSED | 0.001 | If a service repeats part of a key in its error, that part is hidden too. |
| 426 | test_providers.py | `test_a_partly_hidden_key_is_hidden_completely` | `gsk_ab***yz` | PASSED | 0.001 | If a service repeats part of a key in its error, that part is hidden too. |
| 427 | test_providers.py | `test_a_partly_hidden_key_is_hidden_completely` | `****WXYZ` | PASSED | 0.006 | If a service repeats part of a key in its error, that part is hidden too. |
| 428 | test_providers.py | `test_a_partly_hidden_key_is_hidden_completely` | `AIzaSy\u2026WXYZ` | PASSED | 0.001 | If a service repeats part of a key in its error, that part is hidden too. |
| 429 | test_roles.py | `test_one_model_plays_every_role_by_default` | - | PASSED | 0.469 | With no settings, one model does everything. |
| 430 | test_roles.py | `test_each_role_can_have_its_own_model` | - | PASSED | 0.617 | PRO, CON, judge and moderator each use the model set for them, in every request. |
| 431 | test_roles.py | `test_roles_that_are_not_set_use_the_main_model` | - | PASSED | 0.580 | Setting only the judge leaves the others on the main model. |
| 432 | test_roles.py | `test_a_caller_can_choose_roles_and_never_gets_the_owners` | - | PASSED | 0.961 | A caller's own role models are used with the caller's key; the owner's are ignored. |
| 433 | test_roles.py | `test_a_wrong_role_choice_is_refused_before_anything_is_sent` | `roles0-same source` | PASSED | 0.062 | An unknown role, or a model from another source than the key, is refused. |
| 434 | test_roles.py | `test_a_wrong_role_choice_is_refused_before_anything_is_sent` | `roles1-pro, con, judge, moderator` | PASSED | 0.063 | An unknown role, or a model from another source than the key, is refused. |
| 435 | test_roles.py | `test_roles_without_the_callers_own_model_are_refused` | - | PASSED | 0.063 | A caller cannot choose role models on the owner's key. |
| 436 | test_roles.py | `test_all_models_of_one_debate_share_one_speed_limit` | - | PASSED | 0.276 | Several models in one debate still keep to one calls-per-minute limit. |
| 437 | test_roles.py | `test_the_backup_plays_every_role` | - | PASSED | 0.586 | When the backup steps in, it replaces every model. |
| 438 | test_roles.py | `test_a_hosted_debate_uses_the_role_settings_too` | - | PASSED | 0.103 | The LangGraph server follows the same settings. |
| 439 | test_runner.py | `test_worst_case_matches_a_real_run` | `quick-both-1-28` | PASSED | 0.466 | The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart. |
| 440 | test_runner.py | `test_worst_case_matches_a_real_run` | `quick-both-2-34` | PASSED | 0.512 | The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart. |
| 441 | test_runner.py | `test_worst_case_matches_a_real_run` | `quick-pros-1-15` | PASSED | 0.380 | The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart. |
| 442 | test_runner.py | `test_worst_case_matches_a_real_run` | `standard-cons-1-27` | PASSED | 0.649 | The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart. |
| 443 | test_runner.py | `test_every_depth_has_a_worst_case` | - | PASSED | 0.001 | The limits for one round are 28, 44 and 76 calls (quick, standard, deep). |
| 444 | test_runner.py | `test_the_call_over_the_limit_is_never_sent` | - | PASSED | 0.232 | At the limit the next request is stopped before it leaves, even with both sides running. |
| 445 | test_runner.py | `test_a_busy_model_is_retried_and_recovers` | `429` | PASSED | 0.632 | A busy service is tried again after 5 and 15 seconds, and every try is counted. |
| 446 | test_runner.py | `test_a_busy_model_is_retried_and_recovers` | `503` | PASSED | 1.366 | A busy service is tried again after 5 and 15 seconds, and every try is counted. |
| 447 | test_runner.py | `test_it_gives_up_after_two_retries` | - | PASSED | 1.807 | Three tries at most. |
| 448 | test_runner.py | `test_errors_that_waiting_cannot_fix_are_not_retried` | `401-bad key` | PASSED | 0.878 | A wrong key, a bad request or a used-up daily allowance stops at once. |
| 449 | test_runner.py | `test_errors_that_waiting_cannot_fix_are_not_retried` | `400-bad request` | PASSED | 0.939 | A wrong key, a bad request or a used-up daily allowance stops at once. |
| 450 | test_runner.py | `test_errors_that_waiting_cannot_fix_are_not_retried` | `429-Rate limit exceeded: free-models-per-day` | PASSED | 1.439 | A wrong key, a bad request or a used-up daily allowance stops at once. |
| 451 | test_runner.py | `test_the_waiting_time_the_service_asks_for_is_respected` | `2-waited0` | PASSED | 1.723 | The service's own waiting time is used, unless it is over a minute. |
| 452 | test_runner.py | `test_the_waiting_time_the_service_asks_for_is_respected` | `60-waited1` | PASSED | 2.829 | The service's own waiting time is used, unless it is over a minute. |
| 453 | test_runner.py | `test_the_waiting_time_the_service_asks_for_is_respected` | `61-waited2` | PASSED | 2.145 | The service's own waiting time is used, unless it is over a minute. |
| 454 | test_runner.py | `test_the_waiting_time_the_service_asks_for_is_respected` | `soon-waited3` | PASSED | 1.287 | The service's own waiting time is used, unless it is over a minute. |
| 455 | test_runner.py | `test_a_timeout_is_not_retried` | - | PASSED | 0.003 | A call that already took two minutes is not repeated. |
| 456 | test_runner.py | `test_the_backup_takes_over_when_the_main_model_is_busy_at_the_start` | - | PASSED | 5.400 | If the main model is too busy to start, the backup runs the debate and the user is told. |
| 457 | test_runner.py | `test_the_backup_takes_over_when_the_main_model_is_used_up` | - | PASSED | 3.227 | If the main model's free calls run out at the start, the backup runs the debate. |
| 458 | test_runner.py | `test_the_backup_can_be_asked_for_at_once` | - | PASSED | 0.959 | The website can start a debate directly on the backup, without one call to the main model. |
| 459 | test_runner.py | `test_the_backup_finishes_a_debate_whose_judge_is_too_slow` | - | PASSED | 7.059 | If the judge's reply takes too long, the backup only judges. Nothing that was finished is done again. |
| 460 | test_runner.py | `test_the_backup_takes_over_when_a_researcher_fails` | `slow down` | PASSED | 4.312 | If a researcher's model is busy or used up, the backup goes on from there. |
| 461 | test_runner.py | `test_the_backup_takes_over_when_a_researcher_fails` | `Rate limit exceeded: free-models-per-day` | PASSED | 3.803 | If a researcher's model is busy or used up, the backup goes on from there. |
| 462 | test_runner.py | `test_the_side_that_finished_keeps_its_points` | - | PASSED | 4.130 | A side that had finished is neither repeated nor reported twice after the switch. |
| 463 | test_runner.py | `test_the_backup_takes_over_when_the_first_reply_is_too_slow` | - | PASSED | 3.796 | A timeout in the first step also moves the debate to the backup. |
| 464 | test_runner.py | `test_no_switch_once_the_debate_was_stopped` | - | PASSED | 3.323 | When the debate's time is up, the backup does not start. |
| 465 | test_runner.py | `test_a_visitors_slow_model_never_moves_to_the_owners_backup` | - | PASSED | 3.433 | A debate on a visitor's own key never uses the owner's backup, even after a timeout. |
| 466 | test_runner.py | `test_a_failed_side_stops_the_other_but_not_the_debate` | - | PASSED | 0.003 | A failing side ends the other one, keeps the real reason, and leaves the debate able to go on. |
| 467 | test_runner.py | `test_a_wrong_key_halfway_does_not_switch_models` | - | PASSED | 1.284 | A refused key in the middle ends the debate; it does not start the backup. |
| 468 | test_runner.py | `test_a_wrong_key_does_not_switch_models` | - | PASSED | 0.960 | Only a busy model triggers the backup, not a wrong key. |
| 469 | test_runner.py | `test_an_odd_requested_wait_is_ignored` | `-1` | PASSED | 3.189 | A negative or meaningless waiting time falls back to our own. |
| 470 | test_runner.py | `test_an_odd_requested_wait_is_ignored` | `nan` | PASSED | 3.038 | A negative or meaningless waiting time falls back to our own. |
| 471 | test_runner.py | `test_an_odd_requested_wait_is_ignored` | `soon` | PASSED | 3.640 | A negative or meaningless waiting time falls back to our own. |
| 472 | test_runner.py | `test_there_is_always_one_round_and_room_for_it` | `0` | PASSED | 2.173 | Asking for 0 or fewer rounds runs one, with a call limit to match. |
| 473 | test_runner.py | `test_there_is_always_one_round_and_room_for_it` | `-1` | PASSED | 1.425 | Asking for 0 or fewer rounds runs one, with a call limit to match. |
| 474 | test_runner.py | `test_recovered_retries_do_not_use_up_the_debate` | - | PASSED | 1.404 | A run that needs every call still finishes after six busy replies; a seventh stops it. |
| 475 | test_runner.py | `test_a_failed_backup_says_why_the_main_model_was_left` | - | PASSED | 0.383 | If the backup fails too, the error still says why the main model was left. |
| 476 | test_score_claims.py | `test_every_rating_is_scored_by_the_fixed_rule` | `false-right0-unsure0-wrong0` | PASSED | 0.001 | Each rating counts as right, unsure or wrong by one fixed rule. |
| 477 | test_score_claims.py | `test_every_rating_is_scored_by_the_fixed_rule` | `true-right1-unsure1-wrong1` | PASSED | 0.001 | Each rating counts as right, unsure or wrong by one fixed rule. |
| 478 | test_score_claims.py | `test_every_rating_is_scored_by_the_fixed_rule` | `mixed-right2-unsure2-wrong2` | PASSED | 0.002 | Each rating counts as right, unsure or wrong by one fixed rule. |
| 479 | test_score_claims.py | `test_the_claims_file_is_balanced_and_sourced` | - | PASSED | 0.001 | Four false, four true and two mixed claims, each with a published source. |
| 480 | test_score_claims.py | `test_finished_claims_are_kept_and_not_asked_again` | - | PASSED | 0.028 | A stopped test goes on where it was, and no finished claim is asked again. |
| 481 | test_score_claims.py | `test_a_failure_is_recorded_without_its_details` | - | PASSED | 0.014 | Failures are recorded without texts that could hold a key. |
| 482 | test_score_claims.py | `test_results_of_changed_claims_are_never_mixed` | - | PASSED | 0.015 | After a claim or an answer changes, old results are refused. |
| 483 | test_score_claims.py | `test_a_debate_on_another_model_is_refused` | - | PASSED | 0.007 | A debate that ran on another model does not count. |
| 484 | test_score_claims.py | `test_the_run_stops_when_its_search_credits_are_spent` | - | PASSED | 0.012 | The test stops at its limit of search credits. |
| 485 | test_score_claims.py | `test_the_details_say_whether_the_answers_own_page_was_used` | - | PASSED | 0.008 | The result says whether the page with the published answer was used. |
| 486 | test_score_claims.py | `test_a_claim_taken_for_a_question_has_no_rating` | - | PASSED | 0.005 | A claim treated as an open question has no rating. |
| 487 | test_score_claims.py | `test_the_summary_counts_instead_of_giving_percentages` | - | PASSED | 0.041 | The summary counts claims, with and without research. |
| 488 | test_score_claims.py | `test_a_result_says_how_many_points_have_a_page_and_where_it_came_from` | - | PASSED | 0.004 | Each saved result says how many points have a supporting page and how it was found. |
| 489 | test_score_claims.py | `test_supported_points_are_added_up_also_for_older_results` | - | PASSED | 0.041 | The number of supported points can be compared with the first test. |
| 490 | test_score_claims.py | `test_only_so_many_claims_are_run_at_once` | - | PASSED | 0.023 | A run can stop after a few claims and go on another day. |
| 491 | test_score_claims.py | `test_the_folder_name_stays_inside_the_results` | `../x` | PASSED | 0.005 | A results folder cannot be placed somewhere else. |
| 492 | test_score_claims.py | `test_the_folder_name_stays_inside_the_results` | `a/b` | PASSED | 0.005 | A results folder cannot be placed somewhere else. |
| 493 | test_score_claims.py | `test_the_folder_name_stays_inside_the_results` | `` | PASSED | 0.005 | A results folder cannot be placed somewhere else. |
| 494 | test_score_claims.py | `test_the_folder_name_stays_inside_the_results` | `C:x` | PASSED | 0.006 | A results folder cannot be placed somewhere else. |
| 495 | test_server.py | `test_langgraph_json_points_at_real_factories` | - | PASSED | 0.006 | Both graphs named in langgraph.json exist and can be called. |
| 496 | test_server.py | `test_langgraph_json_allows_the_same_state_types_as_the_cli` | - | PASSED | 0.003 | The server config and the CLI allow the same stored types. |
| 497 | test_server.py | `test_langgraph_json_contains_no_secrets` | - | PASSED | 0.003 | langgraph.json carries no environment values. |
| 498 | test_server.py | `test_hosted_debate_runs_from_a_question_alone` | - | PASSED | 0.268 | A hosted run needs only a question, and the graph brings no checkpointer of its own. |
| 499 | test_server.py | `test_hosted_callers_cannot_exceed_the_round_limit` | `1000` | PASSED | 0.200 | Callers cannot raise the round cap, whatever they send. |
| 500 | test_server.py | `test_hosted_callers_cannot_exceed_the_round_limit` | `0` | PASSED | 0.178 | Callers cannot raise the round cap, whatever they send. |
| 501 | test_server.py | `test_hosted_callers_cannot_exceed_the_round_limit` | `None` | PASSED | 0.173 | Callers cannot raise the round cap, whatever they send. |
| 502 | test_server.py | `test_hosted_callers_cannot_exceed_the_round_limit` | `-5` | PASSED | 0.110 | Callers cannot raise the round cap, whatever they send. |
| 503 | test_server.py | `test_hosted_callers_can_only_set_the_public_inputs` | - | PASSED | 0.139 | Callers cannot inject internal state; only question, mode and max_rounds are accepted. |
| 504 | test_server.py | `test_hosted_review_pauses_and_resumes` | - | PASSED | 0.101 | The review graph pauses, accepts an edited proposition and finishes. |
| 505 | test_server.py | `test_second_debate_on_the_same_thread_starts_clean` | - | PASSED | 0.146 | A second question on one thread does not inherit the first debate. |
| 506 | test_server.py | `test_one_sided_run_does_not_keep_an_old_verdict` | - | PASSED | 0.119 | A one-sided run after a full debate does not keep the old verdict. |
| 507 | test_server.py | `test_depth_comes_from_the_environment` | - | PASSED | 0.001 | Hosted depth comes from DEBATE_DEPTH and defaults to standard. |
| 508 | test_server.py | `test_question_only_run_uses_the_cli_defaults` | - | PASSED | 0.243 | With only a question, the CLI and the server use the same depth and rounds and produce the same result. |
| 509 | test_server.py | `test_hosted_abort_ends_without_research` | - | PASSED | 0.064 | Aborting a hosted review ends the run before any research. |
| 510 | test_server.py | `test_cli_graph_keeps_its_own_checkpointer` | - | PASSED | 0.047 | The CLI graph still has its in-memory checkpointer. |
| 511 | test_source_links.py | `test_links_survive_a_report_that_only_names_its_sources` | - | PASSED | 0.087 | If the researcher names a source without its address, the point still gets the link of the opened page. |
| 512 | test_source_links.py | `test_the_instruction_allows_the_list_of_opened_pages` | - | PASSED | 0.001 | The instruction no longer forbids using the program's own list of opened pages. |
| 513 | test_source_links.py | `test_a_page_record_says_how_the_page_begins` | - | PASSED | 0.001 | The record of an opened page includes its beginning, to recognise it by. |
| 514 | test_source_links.py | `test_a_result_without_any_read_page_says_so` | `both` | PASSED | 0.287 | A result where no point has an opened page carries a clear warning, and a log line. |
| 515 | test_source_links.py | `test_a_result_without_any_read_page_says_so` | `pros` | PASSED | 0.173 | A result where no point has an opened page carries a clear warning, and a log line. |
| 516 | test_source_links.py | `test_forgotten_links_are_asked_for_once_more` | - | PASSED | 0.161 | If no point links to an opened page, the model is asked once more, and only once. |
| 517 | test_source_links.py | `test_a_worse_second_answer_does_not_replace_the_first` | `fewer` | PASSED | 0.158 | An unusable or shorter second answer does not lose the first list. |
| 518 | test_source_links.py | `test_a_worse_second_answer_does_not_replace_the_first` | `broken` | PASSED | 0.164 | An unusable or shorter second answer does not lose the first list. |
| 519 | test_source_links.py | `test_a_supported_link_reaches_the_judge_with_its_passage` | - | PASSED | 0.158 | The judge sees each supporting passage, marked as untrusted text. |
| 520 | test_source_links.py | `test_a_related_page_is_not_a_verified_source_for_the_judge` | - | PASSED | 0.150 | The judge is told that a related page proves nothing. |
| 521 | test_source_links.py | `test_a_page_that_does_not_fit_loses_its_link` | - | PASSED | 0.208 | A page that does not fit disappears from the debate. |
| 522 | test_source_links.py | `test_a_failed_check_does_not_end_the_debate` | `error0` | PASSED | 0.162 | If the check fails, the debate goes on and the links say so. |
| 523 | test_source_links.py | `test_a_failed_check_does_not_end_the_debate` | `error1` | PASSED | 0.161 | If the check fails, the debate goes on and the links say so. |
| 524 | test_source_links.py | `test_a_stopped_debate_stops_in_the_check_too` | - | PASSED | 0.075 | A stopped debate also stops during the check. |
| 525 | test_source_links.py | `test_the_checker_sees_cited_pages_first_and_all_marked_as_untrusted` | - | PASSED | 0.102 | The checker sees the named pages first, all marked as untrusted text. |
| 526 | test_source_links.py | `test_the_report_shows_what_was_found` | `direct-shown0` | PASSED | 0.123 | The report shows passages, related pages and unchecked links. |
| 527 | test_source_links.py | `test_the_report_shows_what_was_found` | `related-unverified<br>related page: [1](https://example.com/a)` | PASSED | 0.107 | The report shows passages, related pages and unchecked links. |
| 528 | test_source_links.py | `test_the_report_shows_what_was_found` | `none-\| unverified \|` | PASSED | 0.105 | The report shows passages, related pages and unchecked links. |
| 529 | test_source_links.py | `test_the_report_shows_what_was_found` | `answer3-[1](https://example.com/a) (read, not checked)` | PASSED | 0.120 | The report shows passages, related pages and unchecked links. |
| 530 | test_source_links.py | `test_a_point_without_any_link_can_still_find_its_page` | - | PASSED | 0.111 | A point without a link can still find its page among those that were read. |
| 531 | test_source_links.py | `test_without_pages_nothing_is_checked` | - | PASSED | 0.152 | If no page was read, no AI call is spent on checking. |
| 532 | test_source_links.py | `test_at_most_eight_pages_are_checked_cited_ones_first` | - | PASSED | 0.116 | At most eight pages are checked for a side, the named ones first. |
| 533 | test_source_links.py | `test_a_page_cannot_pretend_to_be_another_page` | - | PASSED | 0.001 | A page cannot pretend to contain other pages. |
| 534 | test_source_links.py | `test_a_page_cited_twice_is_listed_once` | - | PASSED | 0.173 | The same address in other spellings is one source. |
| 535 | test_source_links.py | `test_addresses_that_differ_only_in_capitals_are_different_pages` | - | PASSED | 0.001 | Two addresses that differ only in capital letters are not mixed up. |
| 536 | test_source_links.py | `test_a_page_cannot_put_a_live_link_into_the_report` | - | PASSED | 0.001 | Text from a page cannot become a link in the report. |
| 537 | test_source_links.py | `test_a_reused_call_id_does_not_turn_a_search_result_into_a_read_page` | - | PASSED | 0.001 | A model that repeats a call number cannot make a search result look like an opened page. |
| 538 | test_source_links.py | `test_a_failed_second_try_for_links_keeps_the_points` | `error0-False` | PASSED | 0.105 | If asking for forgotten links again fails, the list of points is kept. |
| 539 | test_source_links.py | `test_a_failed_second_try_for_links_keeps_the_points` | `error1-False` | PASSED | 0.116 | If asking for forgotten links again fails, the list of points is kept. |
| 540 | test_source_links.py | `test_a_failed_second_try_for_links_keeps_the_points` | `error2-True` | PASSED | 0.094 | If asking for forgotten links again fails, the list of points is kept. |
| 541 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `https://x.org/a#part-https://x.org/a-True` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 542 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `http://x.org/a-https://x.org/a-True` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 543 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `https://www.X.org/a/-https://x.org/a-True` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 544 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `https://x.org/a-https://www.x.org/a#top-True` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 545 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `https://youtu.be/ABC-https://youtu.be/abc-False` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 546 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `https://x.org/a?id=1-https://x.org/a?id=2-False` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 547 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `https://x.org:8080/a-https://x.org/a-False` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 548 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `https://x.org/#/one-https://x.org/#/two-False` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 549 | test_source_links.py | `test_the_same_page_is_known_by_other_spellings_and_another_page_is_not` | `https://[bad-https://x.org/a-False` | PASSED | 0.001 | http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown. |
| 550 | test_sources.py | `test_fetched_url_is_verified` | - | PASSED | 0.023 | A page that fetch_page really read counts as verified. |
| 551 | test_sources.py | `test_url_only_in_search_results_is_not_verified` | - | PASSED | 0.027 | A URL that only appeared in search results is listed as search-only. |
| 552 | test_sources.py | `test_link_inside_a_fetched_page_counts_as_neither` | - | PASSED | 0.028 | A link inside a fetched page is neither verified nor search-only. |
| 553 | test_sources.py | `test_invented_url_whose_fetch_fails_counts_as_neither` | - | PASSED | 0.023 | An invented URL whose fetch fails is dropped, and the failed call is not credited. |
| 554 | test_sources.py | `test_search_result_whose_fetch_fails_stays_search_only` | - | PASSED | 0.024 | A search result that could not be opened stays search-only. |
| 555 | test_sources.py | `test_unknown_tool_and_tool_without_a_record_count_for_nothing` | - | PASSED | 0.014 | Tools that do not exist or report no success record prove nothing. |
| 556 | test_sources.py | `test_model_cannot_set_search_only_urls_itself` | - | PASSED | 0.002 | The search-only field is hidden from the model and overwritten by code. |
| 557 | test_sources.py | `test_judge_and_report_show_the_two_levels_separately` | - | PASSED | 0.108 | The judge's brief and the report both label verified and search-only sources. |
| 558 | test_sources.py | `test_point_without_sources_is_labelled_for_the_judge` | - | PASSED | 0.001 | A point with no source is marked NO VERIFIED SOURCE for the judge. |
| 559 | test_sources.py | `test_real_fetch_page_reports_success_and_failure` | - | PASSED | 0.003 | The real fetch_page tool records success only when it got readable text (HTTP layer replaced). |
| 560 | test_sources.py | `test_real_fetch_page_reports_blocked_url_as_failure` | - | PASSED | 0.001 | A blocked private address is recorded as a failed fetch. |
| 561 | test_sources.py | `test_real_web_search_reports_result_urls_only` | `results0-expected0` | PASSED | 0.005 | The real web_search tool records result URLs only, not URLs inside snippets (search library replaced). |
| 562 | test_sources.py | `test_real_web_search_reports_result_urls_only` | `results1-expected1` | PASSED | 0.002 | The real web_search tool records result URLs only, not URLs inside snippets (search library replaced). |
| 563 | test_sources.py | `test_real_web_search_reports_result_urls_only` | `None-expected2` | PASSED | 0.002 | The real web_search tool records result URLs only, not URLs inside snippets (search library replaced). |
| 564 | test_sources.py | `test_real_calculator_reports_success_and_failure` | - | PASSED | 0.002 | The calculator records success or failure correctly. |
| 565 | test_store.py | `test_calls_are_reserved_and_the_unused_ones_come_back` | `sqlite` | PASSED | 0.091 | A debate reserves its worst case and gives back what it did not use. |
| 566 | test_store.py | `test_two_starts_in_the_same_moment_cannot_pass_the_limit` | `sqlite` | PASSED | 0.198 | Eight starts at once cannot reserve more calls than are left. |
| 567 | test_store.py | `test_a_debate_is_only_settled_once` | `sqlite` | PASSED | 0.068 | Finishing twice does not give calls back twice. |
| 568 | test_store.py | `test_a_new_day_starts_full_and_late_refunds_go_to_the_old_day` | `sqlite` | PASSED | 0.069 | The allowance resets at midnight UTC, and a late refund does not inflate the new day. |
| 569 | test_store.py | `test_debates_on_a_visitors_key_reserve_nothing` | `sqlite` | PASSED | 0.054 | A visitor's own key never uses the site's allowance. |
| 570 | test_store.py | `test_steps_are_kept_in_order` | `sqlite` | PASSED | 0.076 | Progress is saved step by step. |
| 571 | test_store.py | `test_a_debate_that_reports_is_left_alone_by_another_copy_of_the_site` | `sqlite` | PASSED | 0.132 | During an update, the new copy of the site leaves the old copy's debate alone. |
| 572 | test_store.py | `test_reading_a_debate_that_went_silent_calls_it_interrupted` | `sqlite` | PASSED | 0.059 | After a crash, the waiting visitor is told, and the unused calls return. |
| 573 | test_store.py | `test_a_copy_ends_its_own_debate_at_once` | `sqlite` | PASSED | 0.072 | A site that stops ends only its own debate. |
| 574 | test_store.py | `test_a_late_result_replaces_interrupted_and_counts_its_calls_once` | `sqlite` | PASSED | 0.104 | A finished debate is kept even if a database failure made it look dead. |
| 575 | test_store.py | `test_a_restart_marks_running_debates_and_returns_their_unused_calls` | `sqlite` | PASSED | 0.104 | After a restart, a half-done debate is "interrupted" and its unused calls return. |
| 576 | test_store.py | `test_old_debates_are_deleted` | `sqlite` | PASSED | 0.087 | Debates are deleted after 30 days. |
| 577 | test_store.py | `test_a_waiting_debate_reserves_its_calls_when_it_begins` | `sqlite` | PASSED | 0.098 | Calls are reserved, once, when the turn comes. |
| 578 | test_store.py | `test_a_waiting_debate_that_went_silent_is_interrupted` | `sqlite` | PASSED | 0.082 | A waiting trial is marked interrupted if the site crashed. |
| 579 | test_store.py | `test_a_waiting_debate_comes_back_if_its_copy_of_the_site_still_has_it` | `sqlite` | PASSED | 0.174 | A waiting trial that another copy of the site gave up comes back if its own copy still has it. |
| 580 | test_store.py | `test_a_copy_does_not_give_up_its_own_debates` | `sqlite` | PASSED | 0.190 | A copy of the site never ends its own trials for being silent. |
| 581 | test_store.py | `test_nobody_can_read_a_debate_after_its_30_days` | `sqlite` | PASSED | 0.230 | A trial cannot be read after 30 days, even if it is not deleted yet. |
| 582 | test_store.py | `test_ids_cannot_be_guessed` | `sqlite` | PASSED | 1.163 | Private links are long and random. |
| 583 | test_store.py | `test_a_hosted_postgres_address_is_understood` | - | PASSED | 0.002 | A host's Postgres address is turned into the form our library needs. Postgres itself is not tested here. |
| 584 | test_store.py | `test_database_errors_do_not_repeat_what_was_being_saved` | `sqlite` | PASSED | 0.047 | A database error does not contain the topic. |
| 585 | test_store.py | `test_a_character_postgres_refuses_is_removed` | `sqlite` | PASSED | 0.075 | The NUL character, which Postgres refuses, is removed from everything saved. |
| 586 | test_store.py | `test_a_silent_postgres_is_given_up_on_quickly` | - | PASSED | 0.002 | The site waits at most 5 seconds for a database connection. |
| 587 | test_store.py | `test_a_result_is_kept_when_the_debate_is_ended_in_the_same_moment` | `sqlite` | PASSED | 0.085 | A result is saved even if another request ends the debate in the same moment. |
| 588 | test_store.py | `test_a_database_that_was_away_at_the_start_is_used_when_it_returns` | - | PASSED | 0.028 | A database that comes back is used without a restart. |
| 589 | test_structured.py | `test_claude_gets_a_json_schema_and_no_forced_tool` | - | PASSED | 0.074 | The real Anthropic client sends a JSON schema, not a forced tool call (fake API on this machine). |
| 590 | test_structured.py | `test_out_of_range_score_is_retried_once_with_the_reason` | - | PASSED | 0.093 | A reply that breaks the schema, such as a score of 11, is retried once with the reason. |
| 591 | test_structured.py | `test_second_bad_reply_raises_instead_of_looping` | - | PASSED | 0.076 | A second bad reply stops with an error instead of looping. |
| 592 | test_structured.py | `test_other_providers_keep_their_own_default_method` | - | PASSED | 0.003 | Non-Anthropic models keep LangChain's default method. |
| 593 | test_structured.py | `test_missing_reply_counts_as_a_bad_reply` | - | PASSED | 0.003 | An empty reply is treated as a bad reply and retried once. |
| 594 | test_support.py | `test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence` | `A study of 1,200 people found no harm-A study of 1,200 people found no harm at all.` | PASSED | 0.002 | A found passage is shown in the page's own words, as a whole sentence, so that nothing is twisted. |
| 595 | test_support.py | `test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence` | `claims warning  AGAINST "eating" banana with milk-claims warning against \u201ceating\u201d banana with milk.` | PASSED | 0.002 | A found passage is shown in the page's own words, as a whole sentence, so that nothing is twisted. |
| 596 | test_support.py | `test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence` | `the mixture is a cause of poisoning-It is not true that the mixture is a cause of poisoning.` | PASSED | 0.002 | A found passage is shown in the page's own words, as a whole sentence, so that nothing is twisted. |
| 597 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `A study of 1,300 people found no harm` | PASSED | 0.002 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 598 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `the mixture is the cause of poisoning` | PASSED | 0.002 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 599 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `effective against the common flu virus` | PASSED | 0.002 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 600 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `` | PASSED | 0.002 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 601 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `...` | PASSED | 0.002 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 602 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `no harm` | PASSED | 0.002 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 603 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `A study of 1,200 people ... is a cause of poisoning` | PASSED | 0.002 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 604 | test_support.py | `test_a_changed_short_or_joined_passage_does_not_count` | `passage7` | PASSED | 0.003 | One changed word or number, a very short passage, or two parts joined together do not count. |
| 605 | test_support.py | `test_languages_without_spaces_work` | - | PASSED | 0.002 | Chinese and Hindi passages are found too, and one changed vowel sign is noticed. |
| 606 | test_support.py | `test_a_page_without_sentences_is_not_copied_whole` | - | PASSED | 0.006 | A page without full stops is not copied whole. |
| 607 | test_support.py | `test_a_supported_link_stays_with_its_passage` | - | PASSED | 0.002 | A supporting page keeps its link, with the passage. |
| 608 | test_support.py | `test_a_related_page_is_kept_apart` | - | PASSED | 0.002 | A page about something similar is listed apart. |
| 609 | test_support.py | `test_a_link_without_a_real_passage_is_removed` | `check0` | PASSED | 0.003 | A link without a passage that is really on that page is removed. |
| 610 | test_support.py | `test_a_link_without_a_real_passage_is_removed` | `check1` | PASSED | 0.001 | A link without a passage that is really on that page is removed. |
| 611 | test_support.py | `test_a_link_without_a_real_passage_is_removed` | `check2` | PASSED | 0.002 | A link without a passage that is really on that page is removed. |
| 612 | test_support.py | `test_a_link_without_a_real_passage_is_removed` | `check3` | PASSED | 0.002 | A link without a passage that is really on that page is removed. |
| 613 | test_support.py | `test_a_skipped_link_stays_unchecked_and_odd_numbers_are_ignored` | - | PASSED | 0.002 | A link the checker forgot counts as not checked, and invented numbers are ignored. |
| 614 | test_support.py | `test_an_uncited_page_is_added_only_with_a_real_direct_passage` | - | PASSED | 0.002 | A read page that the point did not name is added only with a real passage that directly supports it. |
| 615 | test_support.py | `test_an_uncited_related_page_is_not_added` | - | PASSED | 0.001 | A page that was not named and is only related is not added. |
| 616 | test_support.py | `test_an_uncited_page_is_added_once` | - | PASSED | 0.002 | The same page is not added twice. |
| 617 | test_support.py | `test_the_model_cannot_claim_support_itself` | - | PASSED | 0.003 | The field for passages is hidden from the model that writes the points. |
| 618 | test_support.py | `test_the_page_a_model_read_is_kept_for_the_check` | - | PASSED | 0.005 | The check uses exactly the text the model saw. |
| 619 | test_support.py | `test_an_abbreviation_does_not_cut_a_denial_away` | `Intro. It is not true, according to Dr. Smith, that bananas with milk cause fatal poisoning. End.` | PASSED | 0.004 | "It is not true, according to Dr. Smith, that ..." keeps its beginning. |
| 620 | test_support.py | `test_an_abbreviation_does_not_cut_a_denial_away` | `page1` | PASSED | 0.002 | "It is not true, according to Dr. Smith, that ..." keeps its beginning. |
| 621 | test_support.py | `test_an_abbreviation_does_not_cut_a_denial_away` | `page2` | PASSED | 0.002 | "It is not true, according to Dr. Smith, that ..." keeps its beginning. |
| 622 | test_support.py | `test_an_abbreviation_does_not_cut_a_denial_away` | `Intro. It is false (see approx. five studies) that bananas with milk cause fatal poisoning. End.` | PASSED | 0.001 | "It is not true, according to Dr. Smith, that ..." keeps its beginning. |
| 623 | test_support.py | `test_a_passage_that_had_to_be_cut_says_so` | - | PASSED | 0.003 | Three dots show where a very long sentence was cut. |
| 624 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `It was tested and found to be safe-It was tested [1] and found [23] to be safe.` | PASSED | 0.003 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 625 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `The study found no harm in people-The [study](https://x.example/abc_(d)?e=1) found **no harm** in people.` | PASSED | 0.002 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 626 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `Die Lebensmittel sind nicht giftig-Die Lebens\xadmittel sind nicht\u200b giftig.` | PASSED | 0.002 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 627 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d-\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0651\u0650\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d` | PASSED | 0.002 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 628 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `about 1200 people were asked today-about 1,200 people were asked today` | PASSED | 0.001 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 629 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2-\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2\u3002` | PASSED | 0.002 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 630 | test_support.py | `test_marks_a_reader_does_not_see_do_not_matter` | `It is not a hoax.-It is not a hoax.` | PASSED | 0.001 | Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage. |
| 631 | test_support.py | `test_other_numbers_and_scattered_words_do_not_count` | `It fell by 3-5 percent in total-It fell by 3.5 percent in total` | PASSED | 0.001 | 3-5 is not 3.5, 5 is not -5, and words far apart are not a passage. |
| 632 | test_support.py | `test_other_numbers_and_scattered_words_do_not_count` | `prices changed by 5 percent last year-prices changed by -5 percent last year` | PASSED | 0.002 | 3-5 is not 3.5, 5 is not -5, and words far apart are not a passage. |
| 633 | test_support.py | `test_other_numbers_and_scattered_words_do_not_count` | `prices changed by 35 percent last year-prices changed by 3.5 percent last year` | PASSED | 0.002 | 3-5 is not 3.5, 5 is not -5, and words far apart are not a passage. |
| 634 | test_support.py | `test_other_numbers_and_scattered_words_do_not_count` | `bananas with milk are perfectly safe-page3` | PASSED | 0.003 | 3-5 is not 3.5, 5 is not -5, and words far apart are not a passage. |
| 635 | test_support.py | `test_a_second_answer_with_a_real_passage_counts` | `first0` | PASSED | 0.001 | If the checker answers twice about a link, the answer with a real passage counts. |
| 636 | test_support.py | `test_a_second_answer_with_a_real_passage_counts` | `first1` | PASSED | 0.001 | If the checker answers twice about a link, the answer with a real passage counts. |
| 637 | test_support.py | `test_a_missing_passage_may_be_null` | - | PASSED | 0.001 | "No passage" may be written as an empty value. |
| 638 | test_support.py | `test_a_sentence_cut_by_the_page_limit_is_shown_as_cut` | - | PASSED | 0.006 | A quote that the page limit cut short ends with a sign that shows it. |
| 639 | test_support.py | `test_a_cut_text_ends_with_a_whole_word_and_a_sign` | `one two-7-one two` | PASSED | 0.002 | Long texts are cut between words. |
| 640 | test_support.py | `test_a_cut_text_ends_with_a_whole_word_and_a_sign` | `one two three-9-one two \u2026` | PASSED | 0.001 | Long texts are cut between words. |
| 641 | test_support.py | `test_a_cut_text_ends_with_a_whole_word_and_a_sign` | `one two three-7-one two \u2026` | PASSED | 0.001 | Long texts are cut between words. |
| 642 | test_support.py | `test_a_cut_text_ends_with_a_whole_word_and_a_sign` | `One. Two three-6-One. \u2026` | PASSED | 0.001 | Long texts are cut between words. |
| 643 | test_tools.py | `test_calculator_basic` | - | PASSED | 0.002 | Correct arithmetic and output format for (1200 * 0.18) / 12. |
| 644 | test_tools.py | `test_calculator_rejects_unsafe` | `__import__('os').system('id')` | PASSED | 0.002 | Malicious or invalid input is rejected with an error message instead of being executed. |
| 645 | test_tools.py | `test_calculator_rejects_unsafe` | `open('x')` | PASSED | 0.002 | Malicious or invalid input is rejected with an error message instead of being executed. |
| 646 | test_tools.py | `test_calculator_rejects_unsafe` | `2 ** 100000` | PASSED | 0.002 | Malicious or invalid input is rejected with an error message instead of being executed. |
| 647 | test_tools.py | `test_calculator_rejects_unsafe` | `a + 1` | PASSED | 0.002 | Malicious or invalid input is rejected with an error message instead of being executed. |
| 648 | test_tools.py | `test_calculator_result_too_large_to_format_is_an_error_not_a_crash` | - | PASSED | 0.002 | (10**100)**4 returns an error string instead of crashing the run. |
| 649 | test_tools.py | `test_calculator_refuses_huge_results_before_computing_them` | `(10**100)**100` | PASSED | 0.003 | Results too big to compute safely are refused up front, so a nested power cannot hang the run. |
| 650 | test_tools.py | `test_calculator_refuses_huge_results_before_computing_them` | `(10**100)**30 * (10**100)**30` | PASSED | 0.002 | Results too big to compute safely are refused up front, so a nested power cannot hang the run. |
| 651 | test_tools.py | `test_calculator_refuses_huge_results_before_computing_them` | `((((10**100)**100)**100)**100)**100` | PASSED | 0.003 | Results too big to compute safely are refused up front, so a nested power cannot hang the run. |
| 652 | test_tools.py | `test_calculator_refuses_huge_results_before_computing_them` | `(-(10**100))**100` | PASSED | 0.003 | Results too big to compute safely are refused up front, so a nested power cannot hang the run. |
| 653 | test_tools.py | `test_calculator_still_allows_large_intermediate_values` | - | PASSED | 0.003 | The size limit does not break ordinary arithmetic, fractions or growth rates. |
| 654 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `file:///etc/passwd` | PASSED | 0.002 | Unsafe URLs are refused before any request is made. |
| 655 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `ftp://example.com/x` | PASSED | 0.002 | Unsafe URLs are refused before any request is made. |
| 656 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `http://127.0.0.1:8000/` | PASSED | 0.003 | Unsafe URLs are refused before any request is made. |
| 657 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `http://localhost/admin` | PASSED | 0.008 | Unsafe URLs are refused before any request is made. |
| 658 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `http://169.254.169.254/latest/meta-data` | PASSED | 0.002 | Unsafe URLs are refused before any request is made. |
| 659 | test_tools.py | `test_fetch_guard_blocks_unsafe_urls` | `not a url` | PASSED | 0.005 | Unsafe URLs are refused before any request is made. |
| 660 | test_tools.py | `test_fetch_page_malformed_url_is_an_error_not_a_crash` | `http://example.com:99999/` | PASSED | 0.006 | Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising. |
| 661 | test_tools.py | `test_fetch_page_malformed_url_is_an_error_not_a_crash` | `http://127.0.0.1:99999/` | PASSED | 0.005 | Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising. |
| 662 | test_tools.py | `test_fetch_page_malformed_url_is_an_error_not_a_crash` | `http://[bad/` | PASSED | 0.003 | Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising. |
| 663 | test_tools.py | `test_fetch_page_malformed_url_is_an_error_not_a_crash` | `http://aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.com/` | PASSED | 0.003 | Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising. |
| 664 | test_tools.py | `test_html_to_text_strips_scripts_and_nav` | - | PASSED | 0.002 | Script and navigation text is removed from a page; the real title and body text are kept. |
| 665 | test_tools.py | `test_calculator_does_not_round_away_digits` | `8123456789 - 1-= 8123456788` | PASSED | 0.003 | The calculator shows the digits it has instead of rounding them away. |
| 666 | test_tools.py | `test_calculator_does_not_round_away_digits` | `1/3-= 0.333333333333` | PASSED | 0.002 | The calculator shows the digits it has instead of rounding them away. |
| 667 | test_tools.py | `test_calculator_does_not_round_away_digits` | `0.1 + 0.2-= 0.3` | PASSED | 0.002 | The calculator shows the digits it has instead of rounding them away. |
| 668 | test_tools.py | `test_calculator_does_not_round_away_digits` | `1234567.89 * 2-= 2469135.78` | PASSED | 0.002 | The calculator shows the digits it has instead of rounding them away. |
| 669 | test_tools.py | `test_calculator_refuses_results_that_are_no_ordinary_number` | `(-8)**0.5` | PASSED | 0.001 | Infinite and complex results are refused with a message. |
| 670 | test_tools.py | `test_calculator_refuses_results_that_are_no_ordinary_number` | `1e308 * 10` | PASSED | 0.001 | Infinite and complex results are refused with a message. |
| 671 | test_tools.py | `test_a_percent_sign_is_not_silently_a_remainder` | `50% + 10` | PASSED | 0.002 | 50% + 10 is refused with an explanation instead of giving a wrong number. |
| 672 | test_tools.py | `test_a_percent_sign_is_not_silently_a_remainder` | `50 % -3` | PASSED | 0.002 | 50% + 10 is refused with an explanation instead of giving a wrong number. |
| 673 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `openrouter` | PASSED | 0.093 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 674 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `groq` | PASSED | 0.121 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 675 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `google_genai` | PASSED | 0.094 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 676 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `anthropic` | PASSED | 0.070 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 677 | test_visitors.py | `test_a_visitors_calls_ignore_the_owners_address_and_organisation` | `openai` | PASSED | 0.061 | With each source, a visitor's calls go to the official address, without the owner's organisation. |
| 678 | test_visitors.py | `test_a_visitors_answer_format_is_theirs` | - | PASSED | 0.141 | The owner's answer-format setting is not used for a visitor's model. |
| 679 | test_visitors.py | `test_when_one_side_fails_the_other_stops_too` | - | PASSED | 2.259 | When PRO is refused for good, CON stops, and the real reason is shown. |
| 680 | test_visitors.py | `test_a_stopped_debate_makes_no_more_calls` | - | PASSED | 0.208 | After a stop signal, no further request is sent. |
| 681 | test_visitors.py | `test_a_wait_ends_as_soon_as_the_debate_is_stopped` | - | PASSED | 0.201 | Waiting for a busy model ends at once when the debate is stopped. |
| 682 | test_visitors.py | `test_text_from_outside_cannot_break_the_report` | - | PASSED | 0.002 | HTML in titles and unusual links cannot break or hide parts of the report. |
| 683 | test_visitors.py | `test_waiting_for_the_speed_limit_ends_when_the_debate_is_stopped` | `openrouter` | PASSED | 0.359 | A stopped trial does not go on waiting for the speed limit. |
| 684 | test_visitors.py | `test_waiting_for_the_speed_limit_ends_when_the_debate_is_stopped` | `google_genai` | PASSED | 0.507 | A stopped trial does not go on waiting for the speed limit. |
| 685 | test_visitors.py | `test_a_stopped_debate_opens_no_more_pages` | - | PASSED | 0.021 | A stopped trial opens no more pages and searches no more. |
| 686 | test_web.py | `test_tavily_is_used_when_a_key_is_set` | - | PASSED | 0.092 | With a key, Tavily is asked, at its cheapest setting, and the backup is not. |
| 687 | test_web.py | `test_sites_limit_the_search` | - | PASSED | 0.094 | A search can be limited to chosen sites; look-alike addresses are dropped. |
| 688 | test_web.py | `test_a_refused_key_falls_back` | `reply0` | PASSED | 0.118 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 689 | test_web.py | `test_a_refused_key_falls_back` | `reply1` | PASSED | 0.103 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 690 | test_web.py | `test_a_refused_key_falls_back` | `reply2` | PASSED | 0.113 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 691 | test_web.py | `test_a_refused_key_falls_back` | `reply3` | PASSED | 0.131 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 692 | test_web.py | `test_a_refused_key_falls_back` | `reply4` | PASSED | 0.117 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 693 | test_web.py | `test_a_refused_key_falls_back` | `reply5` | PASSED | 0.126 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 694 | test_web.py | `test_a_refused_key_falls_back` | `reply6` | PASSED | 0.097 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 695 | test_web.py | `test_a_refused_key_falls_back` | `reply7` | PASSED | 0.120 | A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once. |
| 696 | test_web.py | `test_nothing_found_is_not_a_failure` | - | PASSED | 0.003 | Finding nothing is reported as 'no results', not as an error. |
| 697 | test_web.py | `test_both_engines_failing_is_a_normal_tool_error` | - | PASSED | 0.073 | If both searches fail, the agent gets an error message without any key in it, and the debate goes on. |
| 698 | test_web.py | `test_connects_only_to_the_address_that_was_checked` | - | PASSED | 0.057 | A site that passes the check and then switches to a private address is refused at the moment of connecting. |
| 699 | test_web.py | `test_a_redirect_to_a_private_address_is_refused` | - | PASSED | 0.108 | A public page cannot redirect the reader to a private address. |
| 700 | test_web.py | `test_proxy_settings_cannot_bypass_the_check` | - | PASSED | 0.055 | Proxy settings on the computer are ignored, because a proxy would do its own unchecked lookup. |
| 701 | test_web.py | `test_a_page_is_read_directly_when_possible` | - | PASSED | 0.390 | A normal page is read directly, without using Tavily credits. |
| 702 | test_web.py | `test_a_page_that_refuses_us_is_read_by_the_second_reader` | `page0` | PASSED | 0.845 | A page that blocks our reader, or has no text without JavaScript, is read through Tavily if its key is set. |
| 703 | test_web.py | `test_a_page_that_refuses_us_is_read_by_the_second_reader` | `page1` | PASSED | 0.166 | A page that blocks our reader, or has no text without JavaScript, is read through Tavily if its key is set. |
| 704 | test_web.py | `test_login_and_payment_pages_are_not_worked_around` | `401` | PASSED | 0.122 | Pages that ask for a login or payment are left alone. |
| 705 | test_web.py | `test_login_and_payment_pages_are_not_worked_around` | `402` | PASSED | 0.101 | Pages that ask for a login or payment are left alone. |
| 706 | test_web.py | `test_a_failed_second_reader_is_a_normal_tool_error` | `reply0` | PASSED | 0.157 | If the second reader fails too, the agent gets the page's own error, without any key. |
| 707 | test_web.py | `test_a_failed_second_reader_is_a_normal_tool_error` | `reply1` | PASSED | 0.387 | If the second reader fails too, the agent gets the page's own error, without any key. |
| 708 | test_web.py | `test_a_failed_second_reader_is_a_normal_tool_error` | `reply2` | PASSED | 0.414 | If the second reader fails too, the agent gets the page's own error, without any key. |
| 709 | test_web.py | `test_a_failed_second_reader_is_a_normal_tool_error` | `reply3` | PASSED | 0.363 | If the second reader fails too, the agent gets the page's own error, without any key. |
| 710 | test_web.py | `test_a_file_that_is_not_text_goes_to_the_second_reader` | - | PASSED | 0.166 | A PDF is not read as junk text; the second reader gets it. |
| 711 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `64:ff9b::a00:1-False` | PASSED | 0.002 | Old and translated IPv6 forms of private addresses are refused. |
| 712 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `64:ff9b::808:808-True` | PASSED | 0.002 | Old and translated IPv6 forms of private addresses are refused. |
| 713 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `fec0::1-False` | PASSED | 0.001 | Old and translated IPv6 forms of private addresses are refused. |
| 714 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `::127.0.0.1-False` | PASSED | 0.002 | Old and translated IPv6 forms of private addresses are refused. |
| 715 | test_web.py | `test_private_addresses_in_unusual_forms_are_refused` | `2606:4700::1111-True` | PASSED | 0.001 | Old and translated IPv6 forms of private addresses are refused. |
| 716 | test_web.py | `test_forms_and_unclosed_menus_do_not_hide_the_page` | `html0` | PASSED | 0.001 | A page inside a form, or after a menu that was never closed, is read in full. |
| 717 | test_web.py | `test_forms_and_unclosed_menus_do_not_hide_the_page` | `html1` | PASSED | 0.001 | A page inside a form, or after a menu that was never closed, is read in full. |
| 718 | test_web.py | `test_forms_and_unclosed_menus_do_not_hide_the_page` | `html2` | PASSED | 0.001 | A page inside a form, or after a menu that was never closed, is read in full. |
| 719 | test_web.py | `test_the_headline_of_an_article_is_kept_and_the_sites_own_header_is_not` | - | PASSED | 0.001 | An article's headline is kept; the site's own header and footer are not. |
| 720 | test_web.py | `test_a_page_with_only_a_title_is_given_to_the_second_reader` | - | PASSED | 0.003 | A page with almost no text is tried with the second reader, and a short page is better than none. |

## 5. Raw pytest output

Local folder paths are shortened and the line naming the temporary results file is removed; nothing else is changed.

```text
============================= test session starts =============================
platform win32 -- Python 3.13.18, pytest-9.2.0, pluggy-1.7.0 -- python
rootdir: courtroom
plugins: anyio-4.16.0, langsmith-0.18.3
collecting ... collected 720 items

tests/test_api.py::test_anyone_can_start_a_debate PASSED                 [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes0] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes1] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes2] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes3] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes4] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes5] PASSED [  0%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes6] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes7] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes8] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes9] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes10] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes11] PASSED [  1%]
tests/test_api.py::test_bad_input_is_refused_without_repeating_it[changes12] PASSED [  1%]
tests/test_api.py::test_a_visitors_ai_reaches_the_debate PASSED          [  2%]
tests/test_api.py::test_an_instagram_link_asks_for_the_text[https://www.instagram.com/p/abc/] PASSED [  2%]
tests/test_api.py::test_an_instagram_link_asks_for_the_text[instagram.com/reel/xyz] PASSED [  2%]
tests/test_api.py::test_an_instagram_link_asks_for_the_text[ https://instagr.am/p/1 ] PASSED [  2%]
tests/test_api.py::test_busy_and_used_up_are_explained[error0-409-line is full] PASSED [  2%]
tests/test_api.py::test_busy_and_used_up_are_explained[error1-429-used up] PASSED [  2%]
tests/test_api.py::test_a_waiting_trial_says_its_place PASSED            [  2%]
tests/test_api.py::test_the_site_is_open_while_running_trials_may_give_calls_back PASSED [  3%]
tests/test_api.py::test_an_unknown_debate_is_not_found PASSED            [  3%]
tests/test_api.py::test_the_report_can_be_downloaded_when_it_is_ready PASSED [  3%]
tests/test_api.py::test_status_says_whether_free_debates_are_open PASSED [  3%]
tests/test_api.py::test_a_full_debate_that_does_not_fit_suggests_a_one_sided_one PASSED [  3%]
tests/test_api.py::test_sources_are_listed_with_what_was_really_tested PASSED [  3%]
tests/test_api.py::test_the_model_check_uses_only_the_visitors_key PASSED [  3%]
tests/test_api.py::test_a_long_topic_is_accepted_whole PASSED            [  4%]
tests/test_api.py::test_a_long_topic_keeps_its_lines PASSED              [  4%]
tests/test_api.py::test_large_requests_are_refused[9000-422] PASSED      [  4%]
tests/test_api.py::test_large_requests_are_refused[11000-413] PASSED     [  4%]
tests/test_api.py::test_a_large_request_without_a_stated_size_is_refused_too PASSED [  4%]
tests/test_api.py::test_every_reply_has_the_security_headers PASSED      [  4%]
tests/test_api.py::test_the_documentation_pages_are_off PASSED           [  4%]
tests/test_api.py::test_neither_key_nor_topic_is_logged PASSED           [  5%]
tests/test_api.py::test_health PASSED                                    [  5%]
tests/test_api.py::test_a_database_failure_is_explained PASSED           [  5%]
tests/test_api.py::test_a_host_may_check_with_head[/] PASSED             [  5%]
tests/test_api.py::test_a_host_may_check_with_head[/health] PASSED       [  5%]
tests/test_api.py::test_openrouters_own_count_is_asked_for_free_models_only[data0-7] PASSED [  5%]
tests/test_api.py::test_openrouters_own_count_is_asked_for_free_models_only[data1-None] PASSED [  5%]
tests/test_api.py::test_an_unexpected_error_has_our_message_and_headers PASSED [  5%]
tests/test_api.py::test_a_hosted_site_starts_with_all_its_settings PASSED [  6%]
tests/test_api.py::test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value[DATABASE_URL-] PASSED [  6%]
tests/test_api.py::test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value[DATABASE_URL-sqlite:///PRIVATE.db] PASSED [  6%]
tests/test_api.py::test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value[DATABASE_URL-psql 'postgresql://u:PRIVATE@h/d'] PASSED [  6%]
tests/test_api.py::test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value[OPENROUTER_API_KEY-] PASSED [  6%]
tests/test_api.py::test_an_unreadable_database_address_is_explained_without_showing_it PASSED [  6%]
tests/test_api.py::test_a_refused_database_password_stops_the_start PASSED [  6%]
tests/test_api.py::test_without_its_database_the_site_still_opens_and_says_so PASSED [  7%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[1,000-DAILY_CALL_LIMIT] PASSED [  7%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[1,000-PORT] PASSED [  7%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[PRIVATE-DAILY_CALL_LIMIT] PASSED [  7%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[PRIVATE-PORT] PASSED [  7%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[-5-DAILY_CALL_LIMIT] PASSED [  7%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[-5-PORT] PASSED [  7%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[0-DAILY_CALL_LIMIT] PASSED [  8%]
tests/test_api.py::test_a_setting_that_is_not_a_number_is_named[0-PORT] PASSED [  8%]
tests/test_api.py::test_no_address_a_debate_visits_is_logged PASSED      [  8%]
tests/test_api.py::test_on_a_computer_the_site_needs_no_settings PASSED  [  8%]
tests/test_api.py::test_a_backup_model_is_checked_at_the_start_and_used PASSED [  8%]
tests/test_api.py::test_the_website_never_sends_traces PASSED            [  8%]
tests/test_api.py::test_the_examples_are_complete_real_trials PASSED     [  8%]
tests/test_api.py::test_three_connection_tests_can_run_at_once PASSED    [  9%]
tests/test_budget.py::test_batch_over_budget_runs_only_the_calls_that_fit PASSED [  9%]
tests/test_budget.py::test_batch_within_budget_runs_everything PASSED    [  9%]
tests/test_budget.py::test_zero_budget_runs_and_lists_nothing PASSED     [  9%]
tests/test_budget.py::test_failed_calls_use_up_budget PASSED             [  9%]
tests/test_budget.py::test_finalize_request_contains_no_tool_blocks PASSED [  9%]
tests/test_budget.py::test_plain_text_history_flattens_content_blocks_and_alternates_roles PASSED [  9%]
tests/test_budget.py::test_page_text_cannot_close_the_untrusted_wrapper PASSED [ 10%]
tests/test_budget.py::test_report_never_credits_a_tool_that_did_not_run PASSED [ 10%]
tests/test_budget.py::test_searches_cannot_use_the_budget_kept_for_reading PASSED [ 10%]
tests/test_budget.py::test_a_model_that_only_searches_still_stops_on_time PASSED [ 10%]
tests/test_budget.py::test_half_the_budget_is_for_searching[1-1] PASSED  [ 10%]
tests/test_budget.py::test_half_the_budget_is_for_searching[3-2] PASSED  [ 10%]
tests/test_budget.py::test_half_the_budget_is_for_searching[4-2] PASSED  [ 10%]
tests/test_budget.py::test_half_the_budget_is_for_searching[10-5] PASSED [ 10%]
tests/test_budget.py::test_half_the_budget_is_for_searching[24-12] PASSED [ 11%]
tests/test_budget.py::test_researchers_are_told_their_budget PASSED      [ 11%]
tests/test_budget.py::test_turns_and_tool_uses_are_limited_separately[1-4-5] PASSED [ 11%]
tests/test_budget.py::test_turns_and_tool_uses_are_limited_separately[4-8-3] PASSED [ 11%]
tests/test_budget.py::test_turns_and_tool_uses_are_limited_separately[3-8-4] PASSED [ 11%]
tests/test_budget.py::test_an_empty_final_answer_is_not_replaced_by_earlier_chatter PASSED [ 11%]
tests/test_check_model.py::test_working_model_passes_every_check PASSED  [ 11%]
tests/test_check_model.py::test_failures_are_reported_without_stopping PASSED [ 12%]
tests/test_check_model.py::test_answer_without_using_the_tool_fails_the_tool_check PASSED [ 12%]
tests/test_check_model.py::test_verdict_that_skips_a_point_fails PASSED  [ 12%]
tests/test_check_model.py::test_a_model_that_cannot_be_created_does_not_stop_the_next PASSED [ 12%]
tests/test_check_site.py::test_a_healthy_site_passes_without_starting_a_debate PASSED [ 12%]
tests/test_check_site.py::test_each_fault_is_found[/health-reply0-answer] PASSED [ 12%]
tests/test_check_site.py::test_each_fault_is_found[/-reply1-protection] PASSED [ 12%]
tests/test_check_site.py::test_each_fault_is_found[/openapi.json-reply2-documentation] PASSED [ 13%]
tests/test_check_site.py::test_each_fault_is_found[/static/app.js-reply3-script] PASSED [ 13%]
tests/test_check_site.py::test_each_fault_is_found[/api/debates-reply4-broken request] PASSED [ 13%]
tests/test_check_site.py::test_each_fault_is_found[/api/debates/no-such-debate-reply5-storage] PASSED [ 13%]
tests/test_check_site.py::test_each_fault_is_found[/api/status-reply6-status] PASSED [ 13%]
tests/test_check_site.py::test_a_sleeping_site_is_waited_for PASSED      [ 13%]
tests/test_check_site.py::test_a_whole_debate_is_followed_to_its_report PASSED [ 13%]
tests/test_check_site.py::test_links_that_were_never_checked_are_not_called_support PASSED [ 14%]
tests/test_check_site.py::test_a_failed_debate_and_a_refused_one_are_reported PASSED [ 14%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[http://example.com] PASSED [ 14%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[example.com] PASSED [ 14%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[ftp://example.com] PASSED [ 14%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[http://localhost.example.com] PASSED [ 14%]
tests/test_check_site.py::test_an_address_without_encryption_is_refused[http://127.0.0.1@example.com] PASSED [ 14%]
tests/test_check_site.py::test_a_start_without_an_answer_does_not_invite_a_second_try PASSED [ 15%]
tests/test_cli.py::test_out_creates_missing_parent_folders PASSED        [ 15%]
tests/test_cli.py::test_calls_shown_match_the_requests_really_sent PASSED [ 15%]
tests/test_cli.py::test_failed_run_is_explained_in_one_line PASSED       [ 15%]
tests/test_cli.py::test_debug_setting_adds_the_full_error PASSED         [ 15%]
tests/test_cli.py::test_missing_key_names_the_setting PASSED             [ 15%]
tests/test_cli.py::test_a_key_is_never_printed[0- ] PASSED               [ 15%]
tests/test_cli.py::test_a_key_is_never_printed[0-\r] PASSED              [ 15%]
tests/test_cli.py::test_a_key_is_never_printed[1- ] PASSED               [ 16%]
tests/test_cli.py::test_a_key_is_never_printed[1-\r] PASSED              [ 16%]
tests/test_cli.py::test_a_wrong_key_names_the_setting PASSED             [ 16%]
tests/test_cli.py::test_a_researcher_with_nothing_to_say_stops_the_debate PASSED [ 16%]
tests/test_cli.py::test_a_missing_rebuttal_is_shown_in_the_report PASSED [ 16%]
tests/test_cli.py::test_a_report_path_that_cannot_work_is_refused_before_any_call[folder] PASSED [ 16%]
tests/test_cli.py::test_a_report_path_that_cannot_work_is_refused_before_any_call[file/r.md] PASSED [ 16%]
tests/test_cli.py::test_a_failed_run_leaves_the_old_report_alone PASSED  [ 17%]
tests/test_cli.py::test_a_report_that_cannot_be_written_is_printed PASSED [ 17%]
tests/test_cli.py::test_any_language_can_be_printed_to_a_file PASSED     [ 17%]
tests/test_cli.py::test_yes_and_no_are_answers_and_not_topics[-True] PASSED [ 17%]
tests/test_cli.py::test_yes_and_no_are_answers_and_not_topics[y-True] PASSED [ 17%]
tests/test_cli.py::test_yes_and_no_are_answers_and_not_topics[Yes -True] PASSED [ 17%]
tests/test_cli.py::test_yes_and_no_are_answers_and_not_topics[n-False] PASSED [ 17%]
tests/test_cli.py::test_yes_and_no_are_answers_and_not_topics[NO-False] PASSED [ 18%]
tests/test_cli.py::test_yes_and_no_are_answers_and_not_topics[No tax on tea-No tax on tea] PASSED [ 18%]
tests/test_cli.py::test_a_wrong_number_of_rounds_is_refused[0] PASSED    [ 18%]
tests/test_cli.py::test_a_wrong_number_of_rounds_is_refused[-1] PASSED   [ 18%]
tests/test_cli.py::test_a_wrong_number_of_rounds_is_refused[two] PASSED  [ 18%]
tests/test_cli.py::test_a_wrong_number_of_rounds_is_refused[1.5] PASSED  [ 18%]
tests/test_cli.py::test_a_blank_number_of_rounds_means_the_default PASSED [ 18%]
tests/test_cli.py::test_ctrl_c_stops_both_sides_at_once PASSED           [ 19%]
tests/test_factcheck.py::test_both_sides_get_the_same_fact_checks PASSED [ 19%]
tests/test_factcheck.py::test_only_claims_are_looked_up[decision] PASSED [ 19%]
tests/test_factcheck.py::test_only_claims_are_looked_up[open] PASSED     [ 19%]
tests/test_factcheck.py::test_a_fact_check_page_that_was_read_counts_as_verified PASSED [ 19%]
tests/test_factcheck.py::test_fact_check_text_is_wrapped_as_untrusted PASSED [ 19%]
tests/test_factcheck.py::test_a_failed_lookup_does_not_stop_the_debate PASSED [ 19%]
tests/test_factcheck.py::test_an_edited_proposition_is_the_one_looked_up PASSED [ 20%]
tests/test_factcheck.py::test_old_fact_checks_do_not_leak_into_the_next_debate PASSED [ 20%]
tests/test_factcheck.py::test_fact_check_lookup_uses_no_model_calls PASSED [ 20%]
tests/test_factcheck.py::test_reads_two_different_sites_and_skips_pages_that_fail PASSED [ 20%]
tests/test_factcheck.py::test_the_judge_sees_the_fact_checks_too PASSED  [ 20%]
tests/test_factcheck.py::test_a_normal_debate_really_looks_the_claim_up PASSED [ 20%]
tests/test_factcheck.py::test_ordinary_news_is_not_called_a_fact_check PASSED [ 20%]
tests/test_graph.py::test_tool_agent_calls_tools_and_collects_urls PASSED [ 20%]
tests/test_graph.py::test_tool_budget_forces_final_answer PASSED         [ 21%]
tests/test_graph.py::test_full_debate_pro_wins PASSED                    [ 21%]
tests/test_graph.py::test_con_can_win PASSED                             [ 21%]
tests/test_graph.py::test_max_rounds_is_a_hard_cap PASSED                [ 21%]
tests/test_graph.py::test_pros_only_mode_has_no_debate_or_judge PASSED   [ 21%]
tests/test_graph.py::test_cons_only_mode PASSED                          [ 21%]
tests/test_graph.py::test_human_review_edit_resumes_with_new_proposition PASSED [ 21%]
tests/test_graph.py::test_human_review_abort_stops_before_research PASSED [ 22%]
tests/test_graph.py::test_tally_weights_and_tie PASSED                   [ 22%]
tests/test_graph.py::test_report_contains_expected_sections PASSED       [ 22%]
tests/test_graph.py::test_an_edited_proposition_is_also_what_both_sides_search_for PASSED [ 22%]
tests/test_graph.py::test_the_moderator_must_keep_the_meaning PASSED     [ 22%]
tests/test_hosting.py::test_every_package_has_an_exact_version_at_the_host PASSED [ 22%]
tests/test_hosting.py::test_the_host_runs_the_site_on_the_free_plan PASSED [ 22%]
tests/test_hosting.py::test_secrets_are_asked_for_and_never_written_down PASSED [ 23%]
tests/test_hosting.py::test_the_automatic_tests_use_the_same_versions_and_no_secrets PASSED [ 23%]
tests/test_hosting.py::test_the_image_is_built_and_tried_with_every_push PASSED [ 23%]
tests/test_hosting.py::test_the_image_holds_the_site_and_no_secret PASSED [ 23%]
tests/test_hosting.py::test_a_new_major_version_of_a_package_is_not_taken_by_itself PASSED [ 23%]
tests/test_hosting.py::test_every_imported_package_is_named PASSED       [ 23%]
tests/test_hosting.py::test_the_readme_install_is_tried_on_the_oldest_and_newest_python PASSED [ 23%]
tests/test_jobs.py::test_a_finished_debate_is_saved_completely[sqlite] PASSED [ 24%]
tests/test_jobs.py::test_a_trial_that_the_backup_finished_is_saved_once_and_says_so[sqlite] PASSED [ 24%]
tests/test_jobs.py::test_a_one_sided_chart_is_saved_without_a_verdict[sqlite] PASSED [ 24%]
tests/test_jobs.py::test_three_run_at_once_and_the_rest_wait_in_order[sqlite] PASSED [ 24%]
tests/test_jobs.py::test_nobody_overtakes_the_line[sqlite] PASSED        [ 24%]
tests/test_jobs.py::test_a_smaller_trial_does_not_take_the_calls_someone_waits_for[sqlite] PASSED [ 24%]
tests/test_jobs.py::test_a_full_line_turns_people_away[sqlite] PASSED    [ 24%]
tests/test_jobs.py::test_the_line_and_its_keys_are_only_in_memory[sqlite] PASSED [ 25%]
tests/test_jobs.py::test_shutting_down_ends_the_line_too[sqlite] PASSED  [ 25%]
tests/test_jobs.py::test_someone_in_line_waits_for_calls_that_may_come_back[sqlite] PASSED [ 25%]
tests/test_jobs.py::test_someone_in_line_is_told_when_the_calls_are_gone[sqlite] PASSED [ 25%]
tests/test_jobs.py::test_a_visitors_own_key_need_not_wait_for_the_sites_calls[sqlite] PASSED [ 25%]
tests/test_jobs.py::test_the_line_survives_a_database_failure[sqlite] PASSED [ 25%]
tests/test_jobs.py::test_an_unexpected_error_does_not_block_the_line[sqlite] PASSED [ 25%]
tests/test_jobs.py::test_an_ended_trial_that_could_not_be_saved_frees_its_place[sqlite] PASSED [ 25%]
tests/test_jobs.py::test_nobody_waits_for_calls_that_cannot_come_back[sqlite] PASSED [ 26%]
tests/test_jobs.py::test_a_line_for_free_calls_does_not_block_a_visitors_own_key[sqlite] PASSED [ 26%]
tests/test_jobs.py::test_the_providers_number_does_not_know_what_we_have_promised[sqlite] PASSED [ 26%]
tests/test_jobs.py::test_shutdown_does_not_queue_behind_a_slow_database[sqlite] PASSED [ 26%]
tests/test_jobs.py::test_a_place_in_line_survives_a_long_database_failure[sqlite] PASSED [ 26%]
tests/test_jobs.py::test_a_start_whose_confirmation_got_lost_still_runs[sqlite] PASSED [ 26%]
tests/test_jobs.py::test_a_backup_that_runs_out_in_the_middle_is_paused_too[sqlite] PASSED [ 26%]
tests/test_jobs.py::test_old_debates_are_deleted_while_nobody_starts_one[sqlite] PASSED [ 27%]
tests/test_jobs.py::test_a_waiting_trial_reports_that_it_is_alive[sqlite] PASSED [ 27%]
tests/test_jobs.py::test_the_places_count_for_all_copies_of_the_site[sqlite] PASSED [ 27%]
tests/test_jobs.py::test_the_status_says_when_new_trials_must_wait[sqlite] PASSED [ 27%]
tests/test_jobs.py::test_a_debate_starts_only_if_enough_calls_are_left[sqlite-both-34] PASSED [ 27%]
tests/test_jobs.py::test_a_debate_starts_only_if_enough_calls_are_left[sqlite-pros-21] PASSED [ 27%]
tests/test_jobs.py::test_a_visitors_own_ai_is_used_and_costs_the_site_nothing[sqlite] PASSED [ 27%]
tests/test_jobs.py::test_the_key_is_nowhere_in_the_database_or_log[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_a_site_error_is_explained_simply_and_logged_for_the_owner[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_a_debate_that_takes_too_long_is_stopped[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_shutting_down_stops_the_debate_and_calls_it_interrupted[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_a_debate_survives_a_short_database_failure[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_a_debate_that_could_not_be_saved_is_cleaned_up_by_the_next_start[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_nothing_is_reserved_if_cleaning_up_fails[sqlite] PASSED [ 28%]
tests/test_jobs.py::test_many_starts_at_the_same_moment_start_only_three[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_a_debate_reports_while_it_works_so_no_other_copy_ends_it[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_reporting_survives_a_database_failure[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_an_idle_page_does_not_keep_the_database_awake[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_a_slow_database_does_not_hold_up_every_page[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_a_failing_database_is_not_asked_by_every_page[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_shutting_down_counts_the_calls_made_since_the_last_sign_of_life[sqlite] PASSED [ 29%]
tests/test_jobs.py::test_shutting_down_without_a_database_is_quiet[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_new_debates_switch_to_the_backup_when_the_free_calls_run_out[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_the_backup_takes_none_of_the_main_models_calls[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_a_used_up_backup_is_left_alone_for_an_hour[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_a_visitors_used_up_key_does_not_end_the_backup[sqlite] PASSED [ 30%]
tests/test_jobs.py::test_a_reply_that_does_not_fit_the_form_is_not_logged[sqlite] PASSED [ 30%]
tests/test_judge.py::test_complete_verdict_is_not_retried_and_has_no_warning PASSED [ 30%]
tests/test_judge.py::test_skipped_point_is_retried_once_with_the_missing_title PASSED [ 30%]
tests/test_judge.py::test_still_missing_after_retry_marks_verdict_incomplete_and_warns PASSED [ 31%]
tests/test_judge.py::test_invented_title_is_not_counted_and_is_flagged PASSED [ 31%]
tests/test_judge.py::test_invented_title_does_not_hide_a_skipped_point PASSED [ 31%]
tests/test_judge.py::test_a_worse_retry_does_not_replace_the_first_verdict PASSED [ 31%]
tests/test_judge.py::test_matching_ignores_case_numbering_and_strength_suffix_but_not_side PASSED [ 31%]
tests/test_judge.py::test_duplicate_rulings_count_once PASSED            [ 31%]
tests/test_judge.py::test_two_points_with_the_same_title_need_two_rulings PASSED [ 31%]
tests/test_judge.py::test_judge_model_cannot_mark_its_own_coverage PASSED [ 32%]
tests/test_judge.py::test_title_copied_with_its_detail_still_matches PASSED [ 32%]
tests/test_judge.py::test_the_report_shows_the_original_titles PASSED    [ 32%]
tests/test_judge.py::test_a_side_with_no_evidence_lists_no_points PASSED [ 32%]
tests/test_judge.py::test_a_ruling_goes_to_the_longest_title_it_starts_with PASSED [ 32%]
tests/test_judge.py::test_a_tie_has_no_winner_and_only_claims_get_a_rating PASSED [ 32%]
tests/test_judge.py::test_the_judge_and_the_others_do_not_obey_text_from_the_agents PASSED [ 32%]
tests/test_judge.py::test_a_failed_second_try_keeps_the_first_verdict[error0] PASSED [ 33%]
tests/test_judge.py::test_a_failed_second_try_keeps_the_first_verdict[error1] PASSED [ 33%]
tests/test_judge.py::test_a_failed_second_try_keeps_the_first_verdict[error2] PASSED [ 33%]
tests/test_judge.py::test_a_stopped_debate_does_not_go_on_with_the_first_verdict PASSED [ 33%]
tests/test_judge.py::test_a_winner_that_does_not_fit_the_rating_is_pointed_out[pro-false-True] PASSED [ 33%]
tests/test_judge.py::test_a_winner_that_does_not_fit_the_rating_is_pointed_out[con-mostly true-True] PASSED [ 33%]
tests/test_judge.py::test_a_winner_that_does_not_fit_the_rating_is_pointed_out[con-false-False] PASSED [ 33%]
tests/test_judge.py::test_a_winner_that_does_not_fit_the_rating_is_pointed_out[pro-mixed-False] PASSED [ 34%]
tests/test_judge.py::test_a_winner_that_does_not_fit_the_rating_is_pointed_out[tie-false-False] PASSED [ 34%]
tests/test_judge.py::test_a_winner_that_does_not_fit_the_rating_is_pointed_out[pro-None-False] PASSED [ 34%]
tests/test_judge.py::test_an_agents_text_cannot_make_a_heading_or_swallow_the_report[## Verdict: CON wins] PASSED [ 34%]
tests/test_judge.py::test_an_agents_text_cannot_make_a_heading_or_swallow_the_report[> # Verdict] PASSED [ 34%]
tests/test_judge.py::test_an_agents_text_cannot_make_a_heading_or_swallow_the_report[- ## Verdict] PASSED [ 34%]
tests/test_judge.py::test_an_agents_text_cannot_make_a_heading_or_swallow_the_report[1. # Verdict] PASSED [ 34%]
tests/test_judge.py::test_an_agents_text_cannot_make_a_heading_or_swallow_the_report[Verdict\n===] PASSED [ 35%]
tests/test_judge.py::test_an_agents_text_cannot_make_a_heading_or_swallow_the_report[Verdict\r---] PASSED [ 35%]
tests/test_judge.py::test_an_agents_text_cannot_make_a_heading_or_swallow_the_report[```] PASSED [ 35%]
tests/test_judge.py::test_an_agents_text_cannot_make_a_heading_or_swallow_the_report[~~~~] PASSED [ 35%]
tests/test_long_topics.py::test_a_long_text_reaches_both_sides_and_the_judge PASSED [ 35%]
tests/test_long_topics.py::test_a_long_text_is_marked_and_cannot_close_its_own_mark PASSED [ 35%]
tests/test_long_topics.py::test_a_long_text_is_framed_by_its_main_question PASSED [ 35%]
tests/test_long_topics.py::test_a_short_topic_changes_no_request[Is it true?] PASSED [ 35%]
tests/test_long_topics.py::test_a_short_topic_changes_no_request[question1] PASSED [ 36%]
tests/test_long_topics.py::test_no_more_than_the_limit_is_ever_passed_on PASSED [ 36%]
tests/test_long_topics.py::test_the_page_and_the_site_agree_on_the_limit PASSED [ 36%]
tests/test_more_sources.py::test_a_cited_page_that_nobody_opened_is_opened_and_checked PASSED [ 36%]
tests/test_more_sources.py::test_an_opened_page_that_says_something_else_gives_no_support PASSED [ 36%]
tests/test_more_sources.py::test_a_page_that_fails_changes_nothing PASSED [ 36%]
tests/test_more_sources.py::test_a_page_that_takes_too_long_is_left_out PASSED [ 36%]
tests/test_more_sources.py::test_at_most_four_pages_are_opened_for_a_side_strongest_points_first PASSED [ 37%]
tests/test_more_sources.py::test_a_point_that_has_an_opened_page_needs_no_other PASSED [ 37%]
tests/test_more_sources.py::test_only_what_the_check_can_use_is_kept PASSED [ 37%]
tests/test_more_sources.py::test_an_opened_page_moves_to_the_read_ones PASSED [ 37%]
tests/test_more_sources.py::test_a_private_address_is_refused_before_any_reader_sees_it PASSED [ 37%]
tests/test_more_sources.py::test_opening_pages_uses_no_ai_call PASSED    [ 37%]
tests/test_more_sources.py::test_the_worst_case_number_of_calls_is_unchanged PASSED [ 37%]
tests/test_openrouter.py::test_openrouter_has_no_hidden_retries_and_a_time_limit PASSED [ 38%]
tests/test_openrouter.py::test_a_refused_request_is_sent_once[429] PASSED [ 38%]
tests/test_openrouter.py::test_a_refused_request_is_sent_once[500] PASSED [ 38%]
tests/test_openrouter.py::test_a_refused_request_is_sent_once[503] PASSED [ 38%]
tests/test_openrouter.py::test_answer_format_can_be_chosen[function_calling-reply0-tool_choice-response_format] PASSED [ 38%]
tests/test_openrouter.py::test_answer_format_can_be_chosen[json_schema-reply1-response_format-tool_choice] PASSED [ 38%]
tests/test_openrouter.py::test_unknown_answer_format_is_refused PASSED   [ 38%]
tests/test_openrouter.py::test_unusable_reply_is_sent_back_and_the_agent_carries_on[bad0] PASSED [ 39%]
tests/test_openrouter.py::test_unusable_reply_is_sent_back_and_the_agent_carries_on[bad1] PASSED [ 39%]
tests/test_openrouter.py::test_unusable_reply_is_sent_back_and_the_agent_carries_on[bad2] PASSED [ 39%]
tests/test_openrouter.py::test_unusable_replies_use_up_the_budget_instead_of_looping PASSED [ 39%]
tests/test_openrouter.py::test_an_error_inside_a_normal_reply_is_reported[body0] PASSED [ 39%]
tests/test_openrouter.py::test_an_error_inside_a_normal_reply_is_reported[body1] PASSED [ 39%]
tests/test_openrouter.py::test_an_error_inside_a_normal_reply_is_reported[body2] PASSED [ 39%]
tests/test_openrouter.py::test_a_reply_that_trickles_in_forever_is_cut_off PASSED [ 40%]
tests/test_openrouter.py::test_tests_cannot_see_the_owners_settings PASSED [ 40%]
tests/test_openrouter.py::test_a_crowded_free_model_is_explained PASSED  [ 40%]
tests/test_openrouter.py::test_the_default_model_is_free_and_uses_the_format_it_passed_with PASSED [ 40%]
tests/test_openrouter.py::test_the_format_follows_the_model_that_answers_not_the_main_setting PASSED [ 40%]
tests/test_openrouter.py::test_a_missing_openrouter_key_is_named PASSED  [ 40%]
tests/test_own_text.py::test_a_point_shows_the_sentence_it_relies_on PASSED [ 40%]
tests/test_own_text.py::test_an_invented_or_unfitting_quote_is_dropped[change0] PASSED [ 40%]
tests/test_own_text.py::test_an_invented_or_unfitting_quote_is_dropped[change1] PASSED [ 41%]
tests/test_own_text.py::test_an_invented_or_unfitting_quote_is_dropped[change2] PASSED [ 41%]
tests/test_own_text.py::test_a_pasted_rumour_never_supports_itself PASSED [ 41%]
tests/test_own_text.py::test_a_short_topic_sends_the_same_check PASSED   [ 41%]
tests/test_own_text.py::test_the_text_is_checked_even_if_no_page_supports_anything PASSED [ 41%]
tests/test_own_text.py::test_a_quote_is_never_a_verified_source PASSED   [ 41%]
tests/test_own_text.py::test_quotes_need_no_extra_call PASSED            [ 41%]
tests/test_own_text.py::test_the_judge_sees_the_quote_as_unchecked PASSED [ 42%]
tests/test_own_text.py::test_the_judge_rule_appears_only_with_quotes PASSED [ 42%]
tests/test_own_text.py::test_the_model_cannot_write_a_quote_itself PASSED [ 42%]
tests/test_own_text.py::test_support_invented_by_the_model_is_cleared_even_without_any_page PASSED [ 42%]
tests/test_own_text.py::test_a_quote_stops_at_its_own_bullet PASSED      [ 42%]
tests/test_own_text.py::test_a_sentence_broken_over_two_lines_stays_whole PASSED [ 42%]
tests/test_own_text.py::test_the_report_shows_the_quote_and_still_warns PASSED [ 42%]
tests/test_own_text.py::test_the_report_cannot_be_forged_by_the_pasted_text PASSED [ 43%]
tests/test_own_text.py::test_the_site_gives_the_quote_to_the_page PASSED [ 43%]
tests/test_page_limits.py::test_a_small_compressed_page_cannot_fill_the_memory[gzip-1] PASSED [ 43%]
tests/test_page_limits.py::test_a_small_compressed_page_cannot_fill_the_memory[gzip, gzip-2] PASSED [ 43%]
tests/test_page_limits.py::test_a_small_compressed_page_cannot_fill_the_memory[zstd-1] PASSED [ 43%]
tests/test_page_limits.py::test_an_ordinary_compressed_page_is_read PASSED [ 43%]
tests/test_page_limits.py::test_a_long_page_is_cut_while_it_is_downloaded PASSED [ 43%]
tests/test_page_limits.py::test_a_page_that_never_ends_is_given_up PASSED [ 44%]
tests/test_page_limits.py::test_slow_headers_and_redirects_share_the_same_time PASSED [ 44%]
tests/test_page_limits.py::test_streams_and_office_files_are_not_text_pages[text/event-stream] PASSED [ 44%]
tests/test_page_limits.py::test_streams_and_office_files_are_not_text_pages[application/pdf] PASSED [ 44%]
tests/test_page_limits.py::test_streams_and_office_files_are_not_text_pages[application/vnd.openxmlformats-officedocument.wordprocessingml.document] PASSED [ 44%]
tests/test_page_limits.py::test_other_text_types_are_read[application/json] PASSED [ 44%]
tests/test_page_limits.py::test_other_text_types_are_read[application/ld+json] PASSED [ 44%]
tests/test_page_limits.py::test_other_text_types_are_read[application/xhtml+xml; charset=utf-8] PASSED [ 45%]
tests/test_page_limits.py::test_other_text_types_are_read[TEXT/HTML] PASSED [ 45%]
tests/test_page_limits.py::test_a_page_cannot_choose_a_slow_encoding PASSED [ 45%]
tests/test_page_limits.py::test_common_old_encodings_still_work PASSED   [ 45%]
tests/test_page_limits.py::test_a_failed_page_cannot_talk_to_the_model[status0-headers0] PASSED [ 45%]
tests/test_page_limits.py::test_a_failed_page_cannot_talk_to_the_model[status1-headers1] PASSED [ 45%]
tests/test_page_limits.py::test_a_failed_page_cannot_talk_to_the_model[status2-headers2] PASSED [ 45%]
tests/test_page_limits.py::test_a_failed_page_cannot_talk_to_the_model[status3-headers3] PASSED [ 45%]
tests/test_page_limits.py::test_a_failed_page_cannot_talk_to_the_model[status4-headers4] PASSED [ 46%]
tests/test_page_limits.py::test_no_run_of_signs_gives_back_the_closing_marker[2] PASSED [ 46%]
tests/test_page_limits.py::test_no_run_of_signs_gives_back_the_closing_marker[3] PASSED [ 46%]
tests/test_page_limits.py::test_no_run_of_signs_gives_back_the_closing_marker[4] PASSED [ 46%]
tests/test_page_limits.py::test_no_run_of_signs_gives_back_the_closing_marker[5] PASSED [ 46%]
tests/test_page_limits.py::test_no_run_of_signs_gives_back_the_closing_marker[6] PASSED [ 46%]
tests/test_page_limits.py::test_no_run_of_signs_gives_back_the_closing_marker[7] PASSED [ 46%]
tests/test_page_limits.py::test_no_run_of_signs_gives_back_the_closing_marker[8] PASSED [ 47%]
tests/test_pages.py::test_the_page_has_its_files PASSED                  [ 47%]
tests/test_pages.py::test_nothing_is_loaded_from_outside[app.js] PASSED  [ 47%]
tests/test_pages.py::test_nothing_is_loaded_from_outside[index.html] PASSED [ 47%]
tests/test_pages.py::test_nothing_is_loaded_from_outside[render.js] PASSED [ 47%]
tests/test_pages.py::test_nothing_is_loaded_from_outside[style.css] PASSED [ 47%]
tests/test_pages.py::test_text_can_never_become_code[app.js] PASSED      [ 47%]
tests/test_pages.py::test_text_can_never_become_code[index.html] PASSED  [ 48%]
tests/test_pages.py::test_text_can_never_become_code[render.js] PASSED   [ 48%]
tests/test_pages.py::test_text_can_never_become_code[style.css] PASSED   [ 48%]
tests/test_pages.py::test_the_page_is_labelled_for_phones_and_screen_readers PASSED [ 48%]
tests/test_pages.py::test_conditional_parts_never_print_false PASSED     [ 48%]
tests/test_pages.py::test_files_are_served_with_their_type[app.js-text/javascript] PASSED [ 48%]
tests/test_pages.py::test_files_are_served_with_their_type[style.css-text/css] PASSED [ 48%]
tests/test_pages.py::test_the_demo_site_runs_a_whole_debate_without_any_ai PASSED [ 49%]
tests/test_pages.py::test_the_pages_ask_for_no_code PASSED               [ 49%]
tests/test_pages.py::test_visitors_read_trial_and_never_debate PASSED    [ 49%]
tests/test_pages.py::test_the_guide_explains_every_label_and_the_limits PASSED [ 49%]
tests/test_pages.py::test_old_links_to_the_about_page_open_the_guide PASSED [ 49%]
tests/test_pages.py::test_the_page_shows_which_statement_was_judged PASSED [ 49%]
tests/test_pages.py::test_every_request_has_a_time_limit PASSED          [ 49%]
tests/test_pages.py::test_a_reply_that_breaks_off_is_a_lost_connection_and_not_an_empty_answer PASSED [ 50%]
tests/test_pages.py::test_answers_that_come_late_do_not_act_on_another_page PASSED [ 50%]
tests/test_pages.py::test_a_verdict_that_contradicts_itself_is_pointed_out PASSED [ 50%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[openrouter] PASSED [ 50%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[groq] PASSED [ 50%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[google_genai] PASSED [ 50%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[anthropic] PASSED [ 50%]
tests/test_providers.py::test_every_source_sends_the_callers_key_and_not_the_owners[openai] PASSED [ 50%]
tests/test_providers.py::test_no_source_retries_behind_our_back[openrouter-429] PASSED [ 51%]
tests/test_providers.py::test_no_source_retries_behind_our_back[openrouter-503] PASSED [ 51%]
tests/test_providers.py::test_no_source_retries_behind_our_back[groq-429] PASSED [ 51%]
tests/test_providers.py::test_no_source_retries_behind_our_back[groq-503] PASSED [ 51%]
tests/test_providers.py::test_no_source_retries_behind_our_back[google_genai-429] PASSED [ 51%]
tests/test_providers.py::test_no_source_retries_behind_our_back[google_genai-503] PASSED [ 51%]
tests/test_providers.py::test_no_source_retries_behind_our_back[anthropic-429] PASSED [ 51%]
tests/test_providers.py::test_no_source_retries_behind_our_back[anthropic-503] PASSED [ 52%]
tests/test_providers.py::test_no_source_retries_behind_our_back[openai-429] PASSED [ 52%]
tests/test_providers.py::test_no_source_retries_behind_our_back[openai-503] PASSED [ 52%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[openrouter] PASSED [ 52%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[groq] PASSED [ 52%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[google_genai] PASSED [ 52%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[anthropic] PASSED [ 52%]
tests/test_providers.py::test_a_callers_key_is_hidden_in_errors[openai] PASSED [ 53%]
tests/test_providers.py::test_a_missing_key_names_the_setting[openrouter] PASSED [ 53%]
tests/test_providers.py::test_a_missing_key_names_the_setting[groq] PASSED [ 53%]
tests/test_providers.py::test_a_missing_key_names_the_setting[google_genai] PASSED [ 53%]
tests/test_providers.py::test_a_missing_key_names_the_setting[anthropic] PASSED [ 53%]
tests/test_providers.py::test_a_missing_key_names_the_setting[openai] PASSED [ 53%]
tests/test_providers.py::test_an_unknown_source_lists_the_known_ones[nowhere:model] PASSED [ 53%]
tests/test_providers.py::test_an_unknown_source_lists_the_known_ones[some-model] PASSED [ 54%]
tests/test_providers.py::test_an_unknown_source_lists_the_known_ones[openrouter:] PASSED [ 54%]
tests/test_providers.py::test_only_a_tested_source_says_so PASSED        [ 54%]
tests/test_providers.py::test_a_callers_key_is_not_in_state_or_checkpoints PASSED [ 54%]
tests/test_providers.py::test_two_runs_with_different_keys_do_not_mix PASSED [ 54%]
tests/test_providers.py::test_a_callers_run_never_falls_back_to_the_owners_models PASSED [ 54%]
tests/test_providers.py::test_a_caller_must_bring_both_a_model_and_a_key[half0] PASSED [ 54%]
tests/test_providers.py::test_a_caller_must_bring_both_a_model_and_a_key[half1] PASSED [ 55%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[openrouter] PASSED [ 55%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[groq] PASSED [ 55%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[google_genai] PASSED [ 55%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[anthropic] PASSED [ 55%]
tests/test_providers.py::test_a_lost_connection_is_tried_again[openai] PASSED [ 55%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[openrouter] PASSED [ 55%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[groq] PASSED [ 55%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[google_genai] PASSED [ 56%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[anthropic] PASSED [ 56%]
tests/test_providers.py::test_an_overloaded_service_is_tried_again[openai] PASSED [ 56%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[openrouter] PASSED [ 56%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[groq] PASSED [ 56%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[google_genai] PASSED [ 56%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[anthropic] PASSED [ 56%]
tests/test_providers.py::test_the_requested_wait_is_found_for_every_source[openai] PASSED [ 57%]
tests/test_providers.py::test_geminis_requested_wait_is_read_from_its_message PASSED [ 57%]
tests/test_providers.py::test_a_used_up_allowance_is_not_tried_again[google_genai-GenerateRequestsPerDayPerProjectPerModel-FreeTier] PASSED [ 57%]
tests/test_providers.py::test_a_used_up_allowance_is_not_tried_again[openai-insufficient_quota] PASSED [ 57%]
tests/test_providers.py::test_a_wrong_key_names_the_real_setting[openrouter] PASSED [ 57%]
tests/test_providers.py::test_a_wrong_key_names_the_real_setting[groq] PASSED [ 57%]
tests/test_providers.py::test_a_wrong_key_names_the_real_setting[anthropic] PASSED [ 57%]
tests/test_providers.py::test_a_wrong_key_names_the_real_setting[openai] PASSED [ 58%]
tests/test_providers.py::test_a_burst_is_allowed_but_never_more_than_the_minute_holds PASSED [ 58%]
tests/test_providers.py::test_many_threads_share_the_minute PASSED       [ 58%]
tests/test_providers.py::test_all_debates_on_the_owners_gemini_key_share_one_speed_limit PASSED [ 58%]
tests/test_providers.py::test_no_credit_left_counts_as_used_up_so_the_backup_can_take_over PASSED [ 58%]
tests/test_providers.py::test_a_partly_hidden_key_is_hidden_completely[sk-proj-****WXYZ] PASSED [ 58%]
tests/test_providers.py::test_a_partly_hidden_key_is_hidden_completely[sk-proj-********************WXYZ] PASSED [ 58%]
tests/test_providers.py::test_a_partly_hidden_key_is_hidden_completely[sk-ab...WXYZ] PASSED [ 59%]
tests/test_providers.py::test_a_partly_hidden_key_is_hidden_completely[gsk_ab***yz] PASSED [ 59%]
tests/test_providers.py::test_a_partly_hidden_key_is_hidden_completely[****WXYZ] PASSED [ 59%]
tests/test_providers.py::test_a_partly_hidden_key_is_hidden_completely[AIzaSy\u2026WXYZ] PASSED [ 59%]
tests/test_roles.py::test_one_model_plays_every_role_by_default PASSED   [ 59%]
tests/test_roles.py::test_each_role_can_have_its_own_model PASSED        [ 59%]
tests/test_roles.py::test_roles_that_are_not_set_use_the_main_model PASSED [ 59%]
tests/test_roles.py::test_a_caller_can_choose_roles_and_never_gets_the_owners PASSED [ 60%]
tests/test_roles.py::test_a_wrong_role_choice_is_refused_before_anything_is_sent[roles0-same source] PASSED [ 60%]
tests/test_roles.py::test_a_wrong_role_choice_is_refused_before_anything_is_sent[roles1-pro, con, judge, moderator] PASSED [ 60%]
tests/test_roles.py::test_roles_without_the_callers_own_model_are_refused PASSED [ 60%]
tests/test_roles.py::test_all_models_of_one_debate_share_one_speed_limit PASSED [ 60%]
tests/test_roles.py::test_the_backup_plays_every_role PASSED             [ 60%]
tests/test_roles.py::test_a_hosted_debate_uses_the_role_settings_too PASSED [ 60%]
tests/test_runner.py::test_worst_case_matches_a_real_run[quick-both-1-28] PASSED [ 60%]
tests/test_runner.py::test_worst_case_matches_a_real_run[quick-both-2-34] PASSED [ 61%]
tests/test_runner.py::test_worst_case_matches_a_real_run[quick-pros-1-15] PASSED [ 61%]
tests/test_runner.py::test_worst_case_matches_a_real_run[standard-cons-1-27] PASSED [ 61%]
tests/test_runner.py::test_every_depth_has_a_worst_case PASSED           [ 61%]
tests/test_runner.py::test_the_call_over_the_limit_is_never_sent PASSED  [ 61%]
tests/test_runner.py::test_a_busy_model_is_retried_and_recovers[429] PASSED [ 61%]
tests/test_runner.py::test_a_busy_model_is_retried_and_recovers[503] PASSED [ 61%]
tests/test_runner.py::test_it_gives_up_after_two_retries PASSED          [ 62%]
tests/test_runner.py::test_errors_that_waiting_cannot_fix_are_not_retried[401-bad key] PASSED [ 62%]
tests/test_runner.py::test_errors_that_waiting_cannot_fix_are_not_retried[400-bad request] PASSED [ 62%]
tests/test_runner.py::test_errors_that_waiting_cannot_fix_are_not_retried[429-Rate limit exceeded: free-models-per-day] PASSED [ 62%]
tests/test_runner.py::test_the_waiting_time_the_service_asks_for_is_respected[2-waited0] PASSED [ 62%]
tests/test_runner.py::test_the_waiting_time_the_service_asks_for_is_respected[60-waited1] PASSED [ 62%]
tests/test_runner.py::test_the_waiting_time_the_service_asks_for_is_respected[61-waited2] PASSED [ 62%]
tests/test_runner.py::test_the_waiting_time_the_service_asks_for_is_respected[soon-waited3] PASSED [ 63%]
tests/test_runner.py::test_a_timeout_is_not_retried PASSED               [ 63%]
tests/test_runner.py::test_the_backup_takes_over_when_the_main_model_is_busy_at_the_start PASSED [ 63%]
tests/test_runner.py::test_the_backup_takes_over_when_the_main_model_is_used_up PASSED [ 63%]
tests/test_runner.py::test_the_backup_can_be_asked_for_at_once PASSED    [ 63%]
tests/test_runner.py::test_the_backup_finishes_a_debate_whose_judge_is_too_slow PASSED [ 63%]
tests/test_runner.py::test_the_backup_takes_over_when_a_researcher_fails[slow down] PASSED [ 63%]
tests/test_runner.py::test_the_backup_takes_over_when_a_researcher_fails[Rate limit exceeded: free-models-per-day] PASSED [ 64%]
tests/test_runner.py::test_the_side_that_finished_keeps_its_points PASSED [ 64%]
tests/test_runner.py::test_the_backup_takes_over_when_the_first_reply_is_too_slow PASSED [ 64%]
tests/test_runner.py::test_no_switch_once_the_debate_was_stopped PASSED  [ 64%]
tests/test_runner.py::test_a_visitors_slow_model_never_moves_to_the_owners_backup PASSED [ 64%]
tests/test_runner.py::test_a_failed_side_stops_the_other_but_not_the_debate PASSED [ 64%]
tests/test_runner.py::test_a_wrong_key_halfway_does_not_switch_models PASSED [ 64%]
tests/test_runner.py::test_a_wrong_key_does_not_switch_models PASSED     [ 65%]
tests/test_runner.py::test_an_odd_requested_wait_is_ignored[-1] PASSED   [ 65%]
tests/test_runner.py::test_an_odd_requested_wait_is_ignored[nan] PASSED  [ 65%]
tests/test_runner.py::test_an_odd_requested_wait_is_ignored[soon] PASSED [ 65%]
tests/test_runner.py::test_there_is_always_one_round_and_room_for_it[0] PASSED [ 65%]
tests/test_runner.py::test_there_is_always_one_round_and_room_for_it[-1] PASSED [ 65%]
tests/test_runner.py::test_recovered_retries_do_not_use_up_the_debate PASSED [ 65%]
tests/test_runner.py::test_a_failed_backup_says_why_the_main_model_was_left PASSED [ 65%]
tests/test_score_claims.py::test_every_rating_is_scored_by_the_fixed_rule[false-right0-unsure0-wrong0] PASSED [ 66%]
tests/test_score_claims.py::test_every_rating_is_scored_by_the_fixed_rule[true-right1-unsure1-wrong1] PASSED [ 66%]
tests/test_score_claims.py::test_every_rating_is_scored_by_the_fixed_rule[mixed-right2-unsure2-wrong2] PASSED [ 66%]
tests/test_score_claims.py::test_the_claims_file_is_balanced_and_sourced PASSED [ 66%]
tests/test_score_claims.py::test_finished_claims_are_kept_and_not_asked_again PASSED [ 66%]
tests/test_score_claims.py::test_a_failure_is_recorded_without_its_details PASSED [ 66%]
tests/test_score_claims.py::test_results_of_changed_claims_are_never_mixed PASSED [ 66%]
tests/test_score_claims.py::test_a_debate_on_another_model_is_refused PASSED [ 67%]
tests/test_score_claims.py::test_the_run_stops_when_its_search_credits_are_spent PASSED [ 67%]
tests/test_score_claims.py::test_the_details_say_whether_the_answers_own_page_was_used PASSED [ 67%]
tests/test_score_claims.py::test_a_claim_taken_for_a_question_has_no_rating PASSED [ 67%]
tests/test_score_claims.py::test_the_summary_counts_instead_of_giving_percentages PASSED [ 67%]
tests/test_score_claims.py::test_a_result_says_how_many_points_have_a_page_and_where_it_came_from PASSED [ 67%]
tests/test_score_claims.py::test_supported_points_are_added_up_also_for_older_results PASSED [ 67%]
tests/test_score_claims.py::test_only_so_many_claims_are_run_at_once PASSED [ 68%]
tests/test_score_claims.py::test_the_folder_name_stays_inside_the_results[../x] PASSED [ 68%]
tests/test_score_claims.py::test_the_folder_name_stays_inside_the_results[a/b] PASSED [ 68%]
tests/test_score_claims.py::test_the_folder_name_stays_inside_the_results[] PASSED [ 68%]
tests/test_score_claims.py::test_the_folder_name_stays_inside_the_results[C:x] PASSED [ 68%]
tests/test_server.py::test_langgraph_json_points_at_real_factories PASSED [ 68%]
tests/test_server.py::test_langgraph_json_allows_the_same_state_types_as_the_cli PASSED [ 68%]
tests/test_server.py::test_langgraph_json_contains_no_secrets PASSED     [ 69%]
tests/test_server.py::test_hosted_debate_runs_from_a_question_alone PASSED [ 69%]
tests/test_server.py::test_hosted_callers_cannot_exceed_the_round_limit[1000] PASSED [ 69%]
tests/test_server.py::test_hosted_callers_cannot_exceed_the_round_limit[0] PASSED [ 69%]
tests/test_server.py::test_hosted_callers_cannot_exceed_the_round_limit[None] PASSED [ 69%]
tests/test_server.py::test_hosted_callers_cannot_exceed_the_round_limit[-5] PASSED [ 69%]
tests/test_server.py::test_hosted_callers_can_only_set_the_public_inputs PASSED [ 69%]
tests/test_server.py::test_hosted_review_pauses_and_resumes PASSED       [ 70%]
tests/test_server.py::test_second_debate_on_the_same_thread_starts_clean PASSED [ 70%]
tests/test_server.py::test_one_sided_run_does_not_keep_an_old_verdict PASSED [ 70%]
tests/test_server.py::test_depth_comes_from_the_environment PASSED       [ 70%]
tests/test_server.py::test_question_only_run_uses_the_cli_defaults PASSED [ 70%]
tests/test_server.py::test_hosted_abort_ends_without_research PASSED     [ 70%]
tests/test_server.py::test_cli_graph_keeps_its_own_checkpointer PASSED   [ 70%]
tests/test_source_links.py::test_links_survive_a_report_that_only_names_its_sources PASSED [ 70%]
tests/test_source_links.py::test_the_instruction_allows_the_list_of_opened_pages PASSED [ 71%]
tests/test_source_links.py::test_a_page_record_says_how_the_page_begins PASSED [ 71%]
tests/test_source_links.py::test_a_result_without_any_read_page_says_so[both] PASSED [ 71%]
tests/test_source_links.py::test_a_result_without_any_read_page_says_so[pros] PASSED [ 71%]
tests/test_source_links.py::test_forgotten_links_are_asked_for_once_more PASSED [ 71%]
tests/test_source_links.py::test_a_worse_second_answer_does_not_replace_the_first[fewer] PASSED [ 71%]
tests/test_source_links.py::test_a_worse_second_answer_does_not_replace_the_first[broken] PASSED [ 71%]
tests/test_source_links.py::test_a_supported_link_reaches_the_judge_with_its_passage PASSED [ 72%]
tests/test_source_links.py::test_a_related_page_is_not_a_verified_source_for_the_judge PASSED [ 72%]
tests/test_source_links.py::test_a_page_that_does_not_fit_loses_its_link PASSED [ 72%]
tests/test_source_links.py::test_a_failed_check_does_not_end_the_debate[error0] PASSED [ 72%]
tests/test_source_links.py::test_a_failed_check_does_not_end_the_debate[error1] PASSED [ 72%]
tests/test_source_links.py::test_a_stopped_debate_stops_in_the_check_too PASSED [ 72%]
tests/test_source_links.py::test_the_checker_sees_cited_pages_first_and_all_marked_as_untrusted PASSED [ 72%]
tests/test_source_links.py::test_the_report_shows_what_was_found[direct-shown0] PASSED [ 73%]
tests/test_source_links.py::test_the_report_shows_what_was_found[related-unverified<br>related page: [1](https://example.com/a)] PASSED [ 73%]
tests/test_source_links.py::test_the_report_shows_what_was_found[none-| unverified |] PASSED [ 73%]
tests/test_source_links.py::test_the_report_shows_what_was_found[answer3-[1](https://example.com/a) (read, not checked)] PASSED [ 73%]
tests/test_source_links.py::test_a_point_without_any_link_can_still_find_its_page PASSED [ 73%]
tests/test_source_links.py::test_without_pages_nothing_is_checked PASSED [ 73%]
tests/test_source_links.py::test_at_most_eight_pages_are_checked_cited_ones_first PASSED [ 73%]
tests/test_source_links.py::test_a_page_cannot_pretend_to_be_another_page PASSED [ 74%]
tests/test_source_links.py::test_a_page_cited_twice_is_listed_once PASSED [ 74%]
tests/test_source_links.py::test_addresses_that_differ_only_in_capitals_are_different_pages PASSED [ 74%]
tests/test_source_links.py::test_a_page_cannot_put_a_live_link_into_the_report PASSED [ 74%]
tests/test_source_links.py::test_a_reused_call_id_does_not_turn_a_search_result_into_a_read_page PASSED [ 74%]
tests/test_source_links.py::test_a_failed_second_try_for_links_keeps_the_points[error0-False] PASSED [ 74%]
tests/test_source_links.py::test_a_failed_second_try_for_links_keeps_the_points[error1-False] PASSED [ 74%]
tests/test_source_links.py::test_a_failed_second_try_for_links_keeps_the_points[error2-True] PASSED [ 75%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[https://x.org/a#part-https://x.org/a-True] PASSED [ 75%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[http://x.org/a-https://x.org/a-True] PASSED [ 75%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[https://www.X.org/a/-https://x.org/a-True] PASSED [ 75%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[https://x.org/a-https://www.x.org/a#top-True] PASSED [ 75%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[https://youtu.be/ABC-https://youtu.be/abc-False] PASSED [ 75%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[https://x.org/a?id=1-https://x.org/a?id=2-False] PASSED [ 75%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[https://x.org:8080/a-https://x.org/a-False] PASSED [ 75%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[https://x.org/#/one-https://x.org/#/two-False] PASSED [ 76%]
tests/test_source_links.py::test_the_same_page_is_known_by_other_spellings_and_another_page_is_not[https://[bad-https://x.org/a-False] PASSED [ 76%]
tests/test_sources.py::test_fetched_url_is_verified PASSED               [ 76%]
tests/test_sources.py::test_url_only_in_search_results_is_not_verified PASSED [ 76%]
tests/test_sources.py::test_link_inside_a_fetched_page_counts_as_neither PASSED [ 76%]
tests/test_sources.py::test_invented_url_whose_fetch_fails_counts_as_neither PASSED [ 76%]
tests/test_sources.py::test_search_result_whose_fetch_fails_stays_search_only PASSED [ 76%]
tests/test_sources.py::test_unknown_tool_and_tool_without_a_record_count_for_nothing PASSED [ 77%]
tests/test_sources.py::test_model_cannot_set_search_only_urls_itself PASSED [ 77%]
tests/test_sources.py::test_judge_and_report_show_the_two_levels_separately PASSED [ 77%]
tests/test_sources.py::test_point_without_sources_is_labelled_for_the_judge PASSED [ 77%]
tests/test_sources.py::test_real_fetch_page_reports_success_and_failure PASSED [ 77%]
tests/test_sources.py::test_real_fetch_page_reports_blocked_url_as_failure PASSED [ 77%]
tests/test_sources.py::test_real_web_search_reports_result_urls_only[results0-expected0] PASSED [ 77%]
tests/test_sources.py::test_real_web_search_reports_result_urls_only[results1-expected1] PASSED [ 78%]
tests/test_sources.py::test_real_web_search_reports_result_urls_only[None-expected2] PASSED [ 78%]
tests/test_sources.py::test_real_calculator_reports_success_and_failure PASSED [ 78%]
tests/test_store.py::test_calls_are_reserved_and_the_unused_ones_come_back[sqlite] PASSED [ 78%]
tests/test_store.py::test_two_starts_in_the_same_moment_cannot_pass_the_limit[sqlite] PASSED [ 78%]
tests/test_store.py::test_a_debate_is_only_settled_once[sqlite] PASSED   [ 78%]
tests/test_store.py::test_a_new_day_starts_full_and_late_refunds_go_to_the_old_day[sqlite] PASSED [ 78%]
tests/test_store.py::test_debates_on_a_visitors_key_reserve_nothing[sqlite] PASSED [ 79%]
tests/test_store.py::test_steps_are_kept_in_order[sqlite] PASSED         [ 79%]
tests/test_store.py::test_a_debate_that_reports_is_left_alone_by_another_copy_of_the_site[sqlite] PASSED [ 79%]
tests/test_store.py::test_reading_a_debate_that_went_silent_calls_it_interrupted[sqlite] PASSED [ 79%]
tests/test_store.py::test_a_copy_ends_its_own_debate_at_once[sqlite] PASSED [ 79%]
tests/test_store.py::test_a_late_result_replaces_interrupted_and_counts_its_calls_once[sqlite] PASSED [ 79%]
tests/test_store.py::test_a_restart_marks_running_debates_and_returns_their_unused_calls[sqlite] PASSED [ 79%]
tests/test_store.py::test_old_debates_are_deleted[sqlite] PASSED         [ 80%]
tests/test_store.py::test_a_waiting_debate_reserves_its_calls_when_it_begins[sqlite] PASSED [ 80%]
tests/test_store.py::test_a_waiting_debate_that_went_silent_is_interrupted[sqlite] PASSED [ 80%]
tests/test_store.py::test_a_waiting_debate_comes_back_if_its_copy_of_the_site_still_has_it[sqlite] PASSED [ 80%]
tests/test_store.py::test_a_copy_does_not_give_up_its_own_debates[sqlite] PASSED [ 80%]
tests/test_store.py::test_nobody_can_read_a_debate_after_its_30_days[sqlite] PASSED [ 80%]
tests/test_store.py::test_ids_cannot_be_guessed[sqlite] PASSED           [ 80%]
tests/test_store.py::test_a_hosted_postgres_address_is_understood PASSED [ 80%]
tests/test_store.py::test_database_errors_do_not_repeat_what_was_being_saved[sqlite] PASSED [ 81%]
tests/test_store.py::test_a_character_postgres_refuses_is_removed[sqlite] PASSED [ 81%]
tests/test_store.py::test_a_silent_postgres_is_given_up_on_quickly PASSED [ 81%]
tests/test_store.py::test_a_result_is_kept_when_the_debate_is_ended_in_the_same_moment[sqlite] PASSED [ 81%]
tests/test_store.py::test_a_database_that_was_away_at_the_start_is_used_when_it_returns PASSED [ 81%]
tests/test_structured.py::test_claude_gets_a_json_schema_and_no_forced_tool PASSED [ 81%]
tests/test_structured.py::test_out_of_range_score_is_retried_once_with_the_reason PASSED [ 81%]
tests/test_structured.py::test_second_bad_reply_raises_instead_of_looping PASSED [ 82%]
tests/test_structured.py::test_other_providers_keep_their_own_default_method PASSED [ 82%]
tests/test_structured.py::test_missing_reply_counts_as_a_bad_reply PASSED [ 82%]
tests/test_support.py::test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence[A study of 1,200 people found no harm-A study of 1,200 people found no harm at all.] PASSED [ 82%]
tests/test_support.py::test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence[claims warning  AGAINST "eating" banana with milk-claims warning against \u201ceating\u201d banana with milk.] PASSED [ 82%]
tests/test_support.py::test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence[the mixture is a cause of poisoning-It is not true that the mixture is a cause of poisoning.] PASSED [ 82%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[A study of 1,300 people found no harm] PASSED [ 82%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[the mixture is the cause of poisoning] PASSED [ 83%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[effective against the common flu virus] PASSED [ 83%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[] PASSED [ 83%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[...] PASSED [ 83%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[no harm] PASSED [ 83%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[A study of 1,200 people ... is a cause of poisoning] PASSED [ 83%]
tests/test_support.py::test_a_changed_short_or_joined_passage_does_not_count[passage7] PASSED [ 83%]
tests/test_support.py::test_languages_without_spaces_work PASSED         [ 84%]
tests/test_support.py::test_a_page_without_sentences_is_not_copied_whole PASSED [ 84%]
tests/test_support.py::test_a_supported_link_stays_with_its_passage PASSED [ 84%]
tests/test_support.py::test_a_related_page_is_kept_apart PASSED          [ 84%]
tests/test_support.py::test_a_link_without_a_real_passage_is_removed[check0] PASSED [ 84%]
tests/test_support.py::test_a_link_without_a_real_passage_is_removed[check1] PASSED [ 84%]
tests/test_support.py::test_a_link_without_a_real_passage_is_removed[check2] PASSED [ 84%]
tests/test_support.py::test_a_link_without_a_real_passage_is_removed[check3] PASSED [ 85%]
tests/test_support.py::test_a_skipped_link_stays_unchecked_and_odd_numbers_are_ignored PASSED [ 85%]
tests/test_support.py::test_an_uncited_page_is_added_only_with_a_real_direct_passage PASSED [ 85%]
tests/test_support.py::test_an_uncited_related_page_is_not_added PASSED  [ 85%]
tests/test_support.py::test_an_uncited_page_is_added_once PASSED         [ 85%]
tests/test_support.py::test_the_model_cannot_claim_support_itself PASSED [ 85%]
tests/test_support.py::test_the_page_a_model_read_is_kept_for_the_check PASSED [ 85%]
tests/test_support.py::test_an_abbreviation_does_not_cut_a_denial_away[Intro. It is not true, according to Dr. Smith, that bananas with milk cause fatal poisoning. End.] PASSED [ 85%]
tests/test_support.py::test_an_abbreviation_does_not_cut_a_denial_away[page1] PASSED [ 86%]
tests/test_support.py::test_an_abbreviation_does_not_cut_a_denial_away[page2] PASSED [ 86%]
tests/test_support.py::test_an_abbreviation_does_not_cut_a_denial_away[Intro. It is false (see approx. five studies) that bananas with milk cause fatal poisoning. End.] PASSED [ 86%]
tests/test_support.py::test_a_passage_that_had_to_be_cut_says_so PASSED  [ 86%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[It was tested and found to be safe-It was tested [1] and found [23] to be safe.] PASSED [ 86%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[The study found no harm in people-The [study](https://x.example/abc_(d)?e=1) found **no harm** in people.] PASSED [ 86%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[Die Lebensmittel sind nicht giftig-Die Lebens\xadmittel sind nicht\u200b giftig.] PASSED [ 86%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d-\u0647\u0630\u0627 \u0627\u0644\u0627\u062f\u0651\u0650\u0639\u0627\u0621 \u063a\u064a\u0631 \u0635\u062d\u064a\u062d] PASSED [ 87%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[about 1200 people were asked today-about 1,200 people were asked today] PASSED [ 87%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2-\u7db2\u50b3\u98df\u7269\u642d\u914d\u4e0d\u6703\u9020\u6210\u4e2d\u6bd2\u3002] PASSED [ 87%]
tests/test_support.py::test_marks_a_reader_does_not_see_do_not_matter[It is not a hoax.-It is not a hoax.] PASSED [ 87%]
tests/test_support.py::test_other_numbers_and_scattered_words_do_not_count[It fell by 3-5 percent in total-It fell by 3.5 percent in total] PASSED [ 87%]
tests/test_support.py::test_other_numbers_and_scattered_words_do_not_count[prices changed by 5 percent last year-prices changed by -5 percent last year] PASSED [ 87%]
tests/test_support.py::test_other_numbers_and_scattered_words_do_not_count[prices changed by 35 percent last year-prices changed by 3.5 percent last year] PASSED [ 87%]
tests/test_support.py::test_other_numbers_and_scattered_words_do_not_count[bananas with milk are perfectly safe-page3] PASSED [ 88%]
tests/test_support.py::test_a_second_answer_with_a_real_passage_counts[first0] PASSED [ 88%]
tests/test_support.py::test_a_second_answer_with_a_real_passage_counts[first1] PASSED [ 88%]
tests/test_support.py::test_a_missing_passage_may_be_null PASSED         [ 88%]
tests/test_support.py::test_a_sentence_cut_by_the_page_limit_is_shown_as_cut PASSED [ 88%]
tests/test_support.py::test_a_cut_text_ends_with_a_whole_word_and_a_sign[one two-7-one two] PASSED [ 88%]
tests/test_support.py::test_a_cut_text_ends_with_a_whole_word_and_a_sign[one two three-9-one two \u2026] PASSED [ 88%]
tests/test_support.py::test_a_cut_text_ends_with_a_whole_word_and_a_sign[one two three-7-one two \u2026] PASSED [ 89%]
tests/test_support.py::test_a_cut_text_ends_with_a_whole_word_and_a_sign[One. Two three-6-One. \u2026] PASSED [ 89%]
tests/test_tools.py::test_calculator_basic PASSED                        [ 89%]
tests/test_tools.py::test_calculator_rejects_unsafe[__import__('os').system('id')] PASSED [ 89%]
tests/test_tools.py::test_calculator_rejects_unsafe[open('x')] PASSED    [ 89%]
tests/test_tools.py::test_calculator_rejects_unsafe[2 ** 100000] PASSED  [ 89%]
tests/test_tools.py::test_calculator_rejects_unsafe[a + 1] PASSED        [ 89%]
tests/test_tools.py::test_calculator_result_too_large_to_format_is_an_error_not_a_crash PASSED [ 90%]
tests/test_tools.py::test_calculator_refuses_huge_results_before_computing_them[(10**100)**100] PASSED [ 90%]
tests/test_tools.py::test_calculator_refuses_huge_results_before_computing_them[(10**100)**30 * (10**100)**30] PASSED [ 90%]
tests/test_tools.py::test_calculator_refuses_huge_results_before_computing_them[((((10**100)**100)**100)**100)**100] PASSED [ 90%]
tests/test_tools.py::test_calculator_refuses_huge_results_before_computing_them[(-(10**100))**100] PASSED [ 90%]
tests/test_tools.py::test_calculator_still_allows_large_intermediate_values PASSED [ 90%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[file:///etc/passwd] PASSED [ 90%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[ftp://example.com/x] PASSED [ 90%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[http://127.0.0.1:8000/] PASSED [ 91%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[http://localhost/admin] PASSED [ 91%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[http://169.254.169.254/latest/meta-data] PASSED [ 91%]
tests/test_tools.py::test_fetch_guard_blocks_unsafe_urls[not a url] PASSED [ 91%]
tests/test_tools.py::test_fetch_page_malformed_url_is_an_error_not_a_crash[http://example.com:99999/] PASSED [ 91%]
tests/test_tools.py::test_fetch_page_malformed_url_is_an_error_not_a_crash[http://127.0.0.1:99999/] PASSED [ 91%]
tests/test_tools.py::test_fetch_page_malformed_url_is_an_error_not_a_crash[http://[bad/] PASSED [ 91%]
tests/test_tools.py::test_fetch_page_malformed_url_is_an_error_not_a_crash[http://aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.com/] PASSED [ 92%]
tests/test_tools.py::test_html_to_text_strips_scripts_and_nav PASSED     [ 92%]
tests/test_tools.py::test_calculator_does_not_round_away_digits[8123456789 - 1-= 8123456788] PASSED [ 92%]
tests/test_tools.py::test_calculator_does_not_round_away_digits[1/3-= 0.333333333333] PASSED [ 92%]
tests/test_tools.py::test_calculator_does_not_round_away_digits[0.1 + 0.2-= 0.3] PASSED [ 92%]
tests/test_tools.py::test_calculator_does_not_round_away_digits[1234567.89 * 2-= 2469135.78] PASSED [ 92%]
tests/test_tools.py::test_calculator_refuses_results_that_are_no_ordinary_number[(-8)**0.5] PASSED [ 92%]
tests/test_tools.py::test_calculator_refuses_results_that_are_no_ordinary_number[1e308 * 10] PASSED [ 93%]
tests/test_tools.py::test_a_percent_sign_is_not_silently_a_remainder[50% + 10] PASSED [ 93%]
tests/test_tools.py::test_a_percent_sign_is_not_silently_a_remainder[50 % -3] PASSED [ 93%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[openrouter] PASSED [ 93%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[groq] PASSED [ 93%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[google_genai] PASSED [ 93%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[anthropic] PASSED [ 93%]
tests/test_visitors.py::test_a_visitors_calls_ignore_the_owners_address_and_organisation[openai] PASSED [ 94%]
tests/test_visitors.py::test_a_visitors_answer_format_is_theirs PASSED   [ 94%]
tests/test_visitors.py::test_when_one_side_fails_the_other_stops_too PASSED [ 94%]
tests/test_visitors.py::test_a_stopped_debate_makes_no_more_calls PASSED [ 94%]
tests/test_visitors.py::test_a_wait_ends_as_soon_as_the_debate_is_stopped PASSED [ 94%]
tests/test_visitors.py::test_text_from_outside_cannot_break_the_report PASSED [ 94%]
tests/test_visitors.py::test_waiting_for_the_speed_limit_ends_when_the_debate_is_stopped[openrouter] PASSED [ 94%]
tests/test_visitors.py::test_waiting_for_the_speed_limit_ends_when_the_debate_is_stopped[google_genai] PASSED [ 95%]
tests/test_visitors.py::test_a_stopped_debate_opens_no_more_pages PASSED [ 95%]
tests/test_web.py::test_tavily_is_used_when_a_key_is_set PASSED          [ 95%]
tests/test_web.py::test_sites_limit_the_search PASSED                    [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply0] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply1] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply2] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply3] PASSED          [ 95%]
tests/test_web.py::test_a_refused_key_falls_back[reply4] PASSED          [ 96%]
tests/test_web.py::test_a_refused_key_falls_back[reply5] PASSED          [ 96%]
tests/test_web.py::test_a_refused_key_falls_back[reply6] PASSED          [ 96%]
tests/test_web.py::test_a_refused_key_falls_back[reply7] PASSED          [ 96%]
tests/test_web.py::test_nothing_found_is_not_a_failure PASSED            [ 96%]
tests/test_web.py::test_both_engines_failing_is_a_normal_tool_error PASSED [ 96%]
tests/test_web.py::test_connects_only_to_the_address_that_was_checked PASSED [ 96%]
tests/test_web.py::test_a_redirect_to_a_private_address_is_refused PASSED [ 97%]
tests/test_web.py::test_proxy_settings_cannot_bypass_the_check PASSED    [ 97%]
tests/test_web.py::test_a_page_is_read_directly_when_possible PASSED     [ 97%]
tests/test_web.py::test_a_page_that_refuses_us_is_read_by_the_second_reader[page0] PASSED [ 97%]
tests/test_web.py::test_a_page_that_refuses_us_is_read_by_the_second_reader[page1] PASSED [ 97%]
tests/test_web.py::test_login_and_payment_pages_are_not_worked_around[401] PASSED [ 97%]
tests/test_web.py::test_login_and_payment_pages_are_not_worked_around[402] PASSED [ 97%]
tests/test_web.py::test_a_failed_second_reader_is_a_normal_tool_error[reply0] PASSED [ 98%]
tests/test_web.py::test_a_failed_second_reader_is_a_normal_tool_error[reply1] PASSED [ 98%]
tests/test_web.py::test_a_failed_second_reader_is_a_normal_tool_error[reply2] PASSED [ 98%]
tests/test_web.py::test_a_failed_second_reader_is_a_normal_tool_error[reply3] PASSED [ 98%]
tests/test_web.py::test_a_file_that_is_not_text_goes_to_the_second_reader PASSED [ 98%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[64:ff9b::a00:1-False] PASSED [ 98%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[64:ff9b::808:808-True] PASSED [ 98%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[fec0::1-False] PASSED [ 99%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[::127.0.0.1-False] PASSED [ 99%]
tests/test_web.py::test_private_addresses_in_unusual_forms_are_refused[2606:4700::1111-True] PASSED [ 99%]
tests/test_web.py::test_forms_and_unclosed_menus_do_not_hide_the_page[html0] PASSED [ 99%]
tests/test_web.py::test_forms_and_unclosed_menus_do_not_hide_the_page[html1] PASSED [ 99%]
tests/test_web.py::test_forms_and_unclosed_menus_do_not_hide_the_page[html2] PASSED [ 99%]
tests/test_web.py::test_the_headline_of_an_article_is_kept_and_the_sites_own_header_is_not PASSED [ 99%]
tests/test_web.py::test_a_page_with_only_a_title_is_given_to_the_second_reader PASSED [100%]

============================== warnings summary ===============================
tests\test_budget.py:138
  courtroom\tests\test_budget.py:138: UserWarning: Field name "batch" in "PageByPage" shadows an attribute in parent "AlwaysToolsModel"
    class PageByPage(AlwaysToolsModel):

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
============================ slowest 10 durations =============================
58.44s call     tests/test_api.py::test_no_address_a_debate_visits_is_logged
8.24s call     tests/test_api.py::test_without_its_database_the_site_still_opens_and_says_so
6.82s call     tests/test_runner.py::test_the_backup_finishes_a_debate_whose_judge_is_too_slow
5.42s call     tests/test_providers.py::test_a_lost_connection_is_tried_again[openrouter]
4.62s call     tests/test_runner.py::test_the_backup_takes_over_when_the_main_model_is_busy_at_the_start
4.05s call     tests/test_runner.py::test_the_backup_takes_over_when_a_researcher_fails[slow down]
3.92s call     tests/test_runner.py::test_the_side_that_finished_keeps_its_points
3.59s call     tests/test_runner.py::test_the_backup_takes_over_when_a_researcher_fails[Rate limit exceeded: free-models-per-day]
3.56s call     tests/test_runner.py::test_the_backup_takes_over_when_the_first_reply_is_too_slow
3.23s call     tests/test_api.py::test_a_backup_model_is_checked_at_the_start_and_used
================= 720 passed, 1 warning in 243.86s (0:04:03) ==================
```

## 6. How to reproduce

```bash
pip install -r requirements.txt
python -m pytest -v                    # run the tests
python scripts/make_test_report.py     # run them and rewrite this file
```
