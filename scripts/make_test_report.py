"""Run the test suite and write docs/TEST_REPORT.md from pytest's own results file.

    python scripts/make_test_report.py

Every count, result, time and version comes from the run. Only the "what it proves" sentences below
are written by hand; the script stops if a test has none, or if one no longer matches a test.
"""

from __future__ import annotations

import platform
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "docs" / "TEST_REPORT.md"
PACKAGES = ["ddgs", "fastapi", "httpcore", "httpx", "langchain", "langchain-anthropic", "langchain-core", "langchain-google-genai",
            "langchain-groq", "langchain-openai",
            "langchain-openrouter", "langgraph",
            "pydantic", "pytest", "python-dotenv", "sqlalchemy", "uvicorn"]

AGENT, DEBATE, ONE_SIDED, HUMAN = "Tool-calling agent loop", "Full debate flow", "One-sided modes", "Human-in-the-loop"
TALLY, CALC, URL, HTML = "Majority tally and report", "Safe calculator", "SSRF / URL guard", "HTML text extraction"
SOURCES, BUDGET, JUDGE = "Source evidence", "Tool budget and final answer", "Judge coverage"
STRUCTURED, SERVER, CLI = "Structured output", "Server entry point", "CLI"
OPENROUTER, MODEL_CHECK, WEB = "OpenRouter", "Model check script", "Search and page reading"
SUPPORT = "Pages that support their points"
SCORE = "The accuracy test"
FACTS, RUNNER = "Published fact-checks", "Call limit, retries and backup model"
PROVIDERS, ROLES = "Choice of AI source and key", "A model for each agent"
VISITORS = "Safe for visitors"
SAVED, JOBS, API = "Saved debates and daily allowance", "Background debates", "Web API"
HOSTING = "Going online"
PAGES = "Website pages"

# test function -> (area, what it proves)
TESTS = {
    "test_tool_agent_calls_tools_and_collects_urls": (AGENT, "The agent really calls the web_search tool, and the URLs it returned are recorded."),
    "test_tool_budget_forces_final_answer": (AGENT, "With a budget of 2, exactly 2 tools run, then the agent is forced to write a final answer (no endless loop)."),
    "test_full_debate_pro_wins": (DEBATE, "Whole pipeline end to end: parallel research, lists sorted by strength, made-up URLs stripped, 2 rounds give 4 rebuttal turns, the gate says continue then stop, the judge rules on all 6 points, and the code tally agrees PRO wins."),
    "test_con_can_win": (DEBATE, "The pipeline is symmetric: CON can win too, and when the gate stops after round 1 there are only 2 turns."),
    "test_max_rounds_is_a_hard_cap": (DEBATE, "Even if the moderator always says continue, the round cap in code stops it at 2 rounds (4 turns)."),
    "test_pros_only_mode_has_no_debate_or_judge": (ONE_SIDED, "--mode pros produces only the PRO list: no CON points, no rebuttals, no verdict."),
    "test_cons_only_mode": (ONE_SIDED, "--mode cons produces only the CON list: no PRO points, no verdict."),
    "test_human_review_edit_resumes_with_new_proposition": (HUMAN, "The graph pauses for review, the edited proposition replaces the original, and the run finishes with a verdict."),
    "test_human_review_abort_stops_before_research": (HUMAN, "If the human aborts, nothing is researched and no verdict is produced."),
    "test_tally_weights_and_tie": (TALLY, "Tally maths: weakened points count half, weights matter, equal scores and empty rulings give a tie."),
    "test_report_contains_expected_sections": (TALLY, "The Markdown report contains the verdict, majority count, both lists, rulings, transcript and claim rating."),
    "test_calculator_basic": (CALC, "Correct arithmetic and output format for (1200 * 0.18) / 12."),
    "test_calculator_rejects_unsafe": (CALC, "Malicious or invalid input is rejected with an error message instead of being executed."),
    "test_calculator_result_too_large_to_format_is_an_error_not_a_crash": (CALC, "(10**100)**4 returns an error string instead of crashing the run."),
    "test_calculator_refuses_huge_results_before_computing_them": (CALC, "Results too big to compute safely are refused up front, so a nested power cannot hang the run."),
    "test_calculator_still_allows_large_intermediate_values": (CALC, "The size limit does not break ordinary arithmetic, fractions or growth rates."),
    "test_fetch_guard_blocks_unsafe_urls": (URL, "Unsafe URLs are refused before any request is made."),
    "test_fetch_page_malformed_url_is_an_error_not_a_crash": (URL, "Bad ports and malformed URLs return 'Cannot fetch: ...' instead of raising."),
    "test_html_to_text_strips_scripts_and_nav": (HTML, "Script and navigation text is removed from a page; the real title and body text are kept."),
    "test_fetched_url_is_verified": (SOURCES, "A page that fetch_page really read counts as verified."),
    "test_url_only_in_search_results_is_not_verified": (SOURCES, "A URL that only appeared in search results is listed as search-only."),
    "test_link_inside_a_fetched_page_counts_as_neither": (SOURCES, "A link inside a fetched page is neither verified nor search-only."),
    "test_invented_url_whose_fetch_fails_counts_as_neither": (SOURCES, "An invented URL whose fetch fails is dropped, and the failed call is not credited."),
    "test_search_result_whose_fetch_fails_stays_search_only": (SOURCES, "A search result that could not be opened stays search-only."),
    "test_unknown_tool_and_tool_without_a_record_count_for_nothing": (SOURCES, "Tools that do not exist or report no success record prove nothing."),
    "test_model_cannot_set_search_only_urls_itself": (SOURCES, "The search-only field is hidden from the model and overwritten by code."),
    "test_judge_and_report_show_the_two_levels_separately": (SOURCES, "The judge's brief and the report both label verified and search-only sources."),
    "test_point_without_sources_is_labelled_for_the_judge": (SOURCES, "A point with no source is marked NO VERIFIED SOURCE for the judge."),
    "test_real_fetch_page_reports_success_and_failure": (SOURCES, "The real fetch_page tool records success only when it got readable text (HTTP layer replaced)."),
    "test_real_fetch_page_reports_blocked_url_as_failure": (SOURCES, "A blocked private address is recorded as a failed fetch."),
    "test_real_web_search_reports_result_urls_only": (SOURCES, "The real web_search tool records result URLs only, not URLs inside snippets (search library replaced)."),
    "test_real_calculator_reports_success_and_failure": (SOURCES, "The calculator records success or failure correctly."),
    "test_batch_over_budget_runs_only_the_calls_that_fit": (BUDGET, "Two calls with a budget of 1: exactly one runs, and only that one is credited."),
    "test_batch_within_budget_runs_everything": (BUDGET, "A batch that fits the budget runs in full."),
    "test_zero_budget_runs_and_lists_nothing": (BUDGET, "With a budget of 0 no tool runs or is listed, and the agent still answers."),
    "test_failed_calls_use_up_budget": (BUDGET, "Failed calls count against the budget, so the cap stays hard."),
    "test_finalize_request_contains_no_tool_blocks": (BUDGET, "The forced final-answer request is plain text with no tool calls or tool messages."),
    "test_plain_text_history_flattens_content_blocks_and_alternates_roles": (BUDGET, "Provider-specific content blocks become text, and human and AI turns alternate."),
    "test_page_text_cannot_close_the_untrusted_wrapper": (BUDGET, "A web page cannot fake the marker that ends untrusted content."),
    "test_report_never_credits_a_tool_that_did_not_run": (BUDGET, "The report's 'fact-checked with' line never names a skipped tool."),
    "test_complete_verdict_is_not_retried_and_has_no_warning": (JUDGE, "A verdict covering every point is accepted at once, with no warning."),
    "test_searches_cannot_use_the_budget_kept_for_reading": (BUDGET, "At most half the tool budget goes on searches, so pages get read (a real model once spent it all on searching)."),
    "test_a_model_that_only_searches_still_stops_on_time": (BUDGET, "A model that keeps asking for refused searches still stops within its budget."),
    "test_turns_and_tool_uses_are_limited_separately": (BUDGET, "Several pages can be read in one AI call, and asking one page at a time cannot buy more calls."),
    "test_the_report_shows_the_original_titles": (JUDGE, "Rulings are shown once, with the point's own title, even if the judge copied extra text or ruled twice (seen with a real model)."),
    "test_a_side_with_no_evidence_lists_no_points": (JUDGE, "A side may have no points at all; the debate, verdict and report still work."),
    "test_half_the_budget_is_for_searching": (BUDGET, "The search share is half of the budget, rounded up."),
    "test_researchers_are_told_their_budget": (BUDGET, "Researchers are told how many tool uses and searches they have."),
    "test_skipped_point_is_retried_once_with_the_missing_title": (JUDGE, "If the judge skips a point it is asked once more, with the missing title listed."),
    "test_still_missing_after_retry_marks_verdict_incomplete_and_warns": (JUDGE, "If the point is still missing, the verdict is marked incomplete and the report warns."),
    "test_invented_title_is_not_counted_and_is_flagged": (JUDGE, "A ruling on a point that does not exist is left out of the tally and flagged."),
    "test_invented_title_does_not_hide_a_skipped_point": (JUDGE, "An invented ruling cannot stand in for a skipped point."),
    "test_a_worse_retry_does_not_replace_the_first_verdict": (JUDGE, "If the retry is worse, the first verdict is kept."),
    "test_matching_ignores_case_numbering_and_strength_suffix_but_not_side": (JUDGE, "Titles match despite small copying differences, but a ruling on the wrong side does not count."),
    "test_title_copied_with_its_detail_still_matches": (JUDGE, "A ruling titled 'title: detail' still matches its point (seen with a real model), but a different title does not."),
    "test_duplicate_rulings_count_once": (JUDGE, "Ruling twice on one point cannot inflate a side's score."),
    "test_two_points_with_the_same_title_need_two_rulings": (JUDGE, "Two points sharing a title each need their own ruling."),
    "test_judge_model_cannot_mark_its_own_coverage": (JUDGE, "The coverage field is hidden from the judge model."),
    "test_claude_gets_a_json_schema_and_no_forced_tool": (STRUCTURED, "The real Anthropic client sends a JSON schema, not a forced tool call (fake API on this machine)."),
    "test_out_of_range_score_is_retried_once_with_the_reason": (STRUCTURED, "A reply that breaks the schema, such as a score of 11, is retried once with the reason."),
    "test_second_bad_reply_raises_instead_of_looping": (STRUCTURED, "A second bad reply stops with an error instead of looping."),
    "test_other_providers_keep_their_own_default_method": (STRUCTURED, "Non-Anthropic models keep LangChain's default method."),
    "test_missing_reply_counts_as_a_bad_reply": (STRUCTURED, "An empty reply is treated as a bad reply and retried once."),
    "test_langgraph_json_points_at_real_factories": (SERVER, "Both graphs named in langgraph.json exist and can be called."),
    "test_langgraph_json_allows_the_same_state_types_as_the_cli": (SERVER, "The server config and the CLI allow the same stored types."),
    "test_langgraph_json_contains_no_secrets": (SERVER, "langgraph.json carries no environment values."),
    "test_hosted_debate_runs_from_a_question_alone": (SERVER, "A hosted run needs only a question, and the graph brings no checkpointer of its own."),
    "test_hosted_callers_cannot_exceed_the_round_limit": (SERVER, "Callers cannot raise the round cap, whatever they send."),
    "test_hosted_callers_can_only_set_the_public_inputs": (SERVER, "Callers cannot inject internal state; only question, mode and max_rounds are accepted."),
    "test_hosted_review_pauses_and_resumes": (SERVER, "The review graph pauses, accepts an edited proposition and finishes."),
    "test_hosted_abort_ends_without_research": (SERVER, "Aborting a hosted review ends the run before any research."),
    "test_second_debate_on_the_same_thread_starts_clean": (SERVER, "A second question on one thread does not inherit the first debate."),
    "test_one_sided_run_does_not_keep_an_old_verdict": (SERVER, "A one-sided run after a full debate does not keep the old verdict."),
    "test_depth_comes_from_the_environment": (SERVER, "Hosted depth comes from DEBATE_DEPTH and defaults to standard."),
    "test_question_only_run_uses_the_cli_defaults": (SERVER, "With only a question, the CLI and the server use the same depth and rounds and produce the same result."),
    "test_cli_graph_keeps_its_own_checkpointer": (SERVER, "The CLI graph still has its in-memory checkpointer."),
    "test_out_creates_missing_parent_folders": (CLI, "--out creates missing folders and writes the report."),
    "test_openrouter_has_no_hidden_retries_and_a_time_limit": (OPENROUTER, "Hidden retries are off, a silent call gives up after two minutes, and all models share one speed limit."),
    "test_a_refused_request_is_sent_once": (OPENROUTER, "A 'too many requests' or server error stops at once instead of using up more of the daily calls."),
    "test_answer_format_can_be_chosen": (OPENROUTER, "Both ways of asking for structured answers work with the real OpenRouter client (fake API on this machine)."),
    "test_unknown_answer_format_is_refused": (OPENROUTER, "A mistyped answer format is refused with a message naming the setting."),
    "test_unusable_reply_is_sent_back_and_the_agent_carries_on": (OPENROUTER, "An empty reply or a broken tool request is sent back, and the agent then does its research."),
    "test_unusable_replies_use_up_the_budget_instead_of_looping": (OPENROUTER, "A model that keeps sending broken requests runs out of budget and must answer in text."),
    "test_an_error_inside_a_normal_reply_is_reported": (OPENROUTER, "An error hidden in a reply that looks successful is shown as an error."),
    "test_a_reply_that_trickles_in_forever_is_cut_off": (OPENROUTER, "A reply that arrives a byte at a time is cut off at a time limit."),
    "test_the_default_model_is_free_and_uses_the_format_it_passed_with": (OPENROUTER, "With no settings, the free default model is used with the answer format it passed our checks with; the owner's choice wins."),
    "test_the_format_follows_the_model_that_answers_not_the_main_setting": (OPENROUTER, "A different moderator model does not inherit the main model's answer format."),
    "test_a_missing_openrouter_key_is_named": (OPENROUTER, "Without a key, the error names the missing setting."),
    "test_a_crowded_free_model_is_explained": (OPENROUTER, "When a free model is overloaded, the message includes the provider's own explanation."),
    "test_tavily_is_used_when_a_key_is_set": (WEB, "With a key, Tavily is asked, at its cheapest setting, and the backup is not."),
    "test_sites_limit_the_search": (WEB, "A search can be limited to chosen sites; look-alike addresses are dropped."),
    "test_a_refused_key_falls_back": (WEB, "A wrong key, used-up credits, a server error or a broken reply switches to the backup search and says so once."),
    "test_nothing_found_is_not_a_failure": (WEB, "Finding nothing is reported as 'no results', not as an error."),
    "test_both_engines_failing_is_a_normal_tool_error": (WEB, "If both searches fail, the agent gets an error message without any key in it, and the debate goes on."),
    "test_connects_only_to_the_address_that_was_checked": (URL, "A site that passes the check and then switches to a private address is refused at the moment of connecting."),
    "test_a_redirect_to_a_private_address_is_refused": (URL, "A public page cannot redirect the reader to a private address."),
    "test_proxy_settings_cannot_bypass_the_check": (URL, "Proxy settings on the computer are ignored, because a proxy would do its own unchecked lookup."),
    "test_a_page_is_read_directly_when_possible": (WEB, "A normal page is read directly, without using Tavily credits."),
    "test_a_page_that_refuses_us_is_read_by_the_second_reader": (WEB, "A page that blocks our reader, or has no text without JavaScript, is read through Tavily if its key is set."),
    "test_login_and_payment_pages_are_not_worked_around": (WEB, "Pages that ask for a login or payment are left alone."),
    "test_a_failed_second_reader_is_a_normal_tool_error": (WEB, "If the second reader fails too, the agent gets the page's own error, without any key."),
    "test_both_sides_get_the_same_fact_checks": (FACTS, "PRO and CON receive exactly the same fact-checks; the report lists links, not copies of the pages."),
    "test_only_claims_are_looked_up": (FACTS, "Decisions and open questions are not looked up."),
    "test_a_fact_check_page_that_was_read_counts_as_verified": (FACTS, "A page our code opened is a verified source; one only seen in results is not."),
    "test_fact_check_text_is_wrapped_as_untrusted": (FACTS, "Fact-check text is marked as data, and cannot fake the closing marker."),
    "test_a_failed_lookup_does_not_stop_the_debate": (FACTS, "If the lookup fails, the debate goes on and the report says none was found."),
    "test_an_edited_proposition_is_the_one_looked_up": (FACTS, "After human review the edited claim is looked up; after an abort nothing is."),
    "test_old_fact_checks_do_not_leak_into_the_next_debate": (FACTS, "A second debate on the same thread starts without the first one's fact-checks."),
    "test_fact_check_lookup_uses_no_model_calls": (FACTS, "The lookup changes neither the number of model calls nor the tool budget."),
    "test_reads_two_different_sites_and_skips_pages_that_fail": (FACTS, "Two pages from different sites are read, and one that fails is replaced by the next."),
    "test_worst_case_matches_a_real_run": (RUNNER, "The calculated worst case equals the most calls a run can really make without retries: 28 for a quick debate, 15 for a quick one-sided chart."),
    "test_every_depth_has_a_worst_case": (RUNNER, "The limits for one round are 28, 44 and 76 calls (quick, standard, deep)."),
    "test_the_call_over_the_limit_is_never_sent": (RUNNER, "At the limit the next request is stopped before it leaves, even with both sides running."),
    "test_a_busy_model_is_retried_and_recovers": (RUNNER, "A busy service is tried again after 5 and 15 seconds, and every try is counted."),
    "test_it_gives_up_after_two_retries": (RUNNER, "Three tries at most."),
    "test_errors_that_waiting_cannot_fix_are_not_retried": (RUNNER, "A wrong key, a bad request or a used-up daily allowance stops at once."),
    "test_the_waiting_time_the_service_asks_for_is_respected": (RUNNER, "The service's own waiting time is used, unless it is over a minute."),
    "test_a_timeout_is_not_retried": (RUNNER, "A call that already took two minutes is not repeated."),
    "test_the_backup_takes_over_when_the_main_model_is_busy_at_the_start": (RUNNER, "If the main model is too busy to start, the backup runs the debate and the user is told."),
    "test_a_passage_is_shown_in_the_pages_own_words_and_whole_sentence": (SUPPORT, "A found passage is shown in the page's own words, as a whole sentence, so that nothing is twisted."),
    "test_a_changed_short_or_joined_passage_does_not_count": (SUPPORT, "One changed word or number, a very short passage, or two parts joined together do not count."),
    "test_languages_without_spaces_work": (SUPPORT, "Chinese and Hindi passages are found too, and one changed vowel sign is noticed."),
    "test_visitors_read_trial_and_never_debate": (PAGES, "The website and its messages say trial everywhere."),
    "test_the_guide_explains_every_label_and_the_limits": (PAGES, "The guide explains each label, the ratings, own keys and the limits."),
    "test_old_links_to_the_about_page_open_the_guide": (PAGES, "Old links to the About page open the guide."),
    "test_every_rating_is_scored_by_the_fixed_rule": (SCORE, "Each rating counts as right, unsure or wrong by one fixed rule."),
    "test_the_claims_file_is_balanced_and_sourced": (SCORE, "Four false, four true and two mixed claims, each with a published source."),
    "test_finished_claims_are_kept_and_not_asked_again": (SCORE, "A stopped test goes on where it was, and no finished claim is asked again."),
    "test_a_failure_is_recorded_without_its_details": (SCORE, "Failures are recorded without texts that could hold a key."),
    "test_results_of_changed_claims_are_never_mixed": (SCORE, "After a claim or an answer changes, old results are refused."),
    "test_a_debate_on_another_model_is_refused": (SCORE, "A debate that ran on another model does not count."),
    "test_the_run_stops_when_its_search_credits_are_spent": (SCORE, "The test stops at its limit of search credits."),
    "test_the_details_say_whether_the_answers_own_page_was_used": (SCORE, "The result says whether the page with the published answer was used."),
    "test_a_claim_taken_for_a_question_has_no_rating": (SCORE, "A claim treated as an open question has no rating."),
    "test_a_result_says_how_many_points_have_a_page_and_where_it_came_from": (SCORE, "Each saved result says how many points have a supporting page and how it was found."),
    "test_supported_points_are_added_up_also_for_older_results": (SCORE, "The number of supported points can be compared with the first test."),
    "test_only_so_many_claims_are_run_at_once": (SCORE, "A run can stop after a few claims and go on another day."),
    "test_the_folder_name_stays_inside_the_results": (SCORE, "A results folder cannot be placed somewhere else."),
    "test_the_summary_counts_instead_of_giving_percentages": (SCORE, "The summary counts claims, with and without research."),
    "test_an_abbreviation_does_not_cut_a_denial_away": (SUPPORT, "\"It is not true, according to Dr. Smith, that ...\" keeps its beginning."),
    "test_a_passage_that_had_to_be_cut_says_so": (SUPPORT, "Three dots show where a very long sentence was cut."),
    "test_marks_a_reader_does_not_see_do_not_matter": (SUPPORT, "Footnote numbers, link addresses, hidden hyphens and Arabic vowel marks do not hide a true passage."),
    "test_other_numbers_and_scattered_words_do_not_count": (SUPPORT, "3-5 is not 3.5, 5 is not -5, and words far apart are not a passage."),
    "test_a_second_answer_with_a_real_passage_counts": (SUPPORT, "If the checker answers twice about a link, the answer with a real passage counts."),
    "test_a_missing_passage_may_be_null": (SUPPORT, "\"No passage\" may be written as an empty value."),
    "test_a_page_cannot_pretend_to_be_another_page": (SUPPORT, "A page cannot pretend to contain other pages."),
    "test_a_page_cited_twice_is_listed_once": (SUPPORT, "The same address in other spellings is one source."),
    "test_addresses_that_differ_only_in_capitals_are_different_pages": (SUPPORT, "Two addresses that differ only in capital letters are not mixed up."),
    "test_a_page_cannot_put_a_live_link_into_the_report": (SUPPORT, "Text from a page cannot become a link in the report."),
    "test_links_that_were_never_checked_are_not_called_support": (SUPPORT, "The checker for the live site counts only links that were checked."),
    "test_a_page_without_sentences_is_not_copied_whole": (SUPPORT, "A page without full stops is not copied whole."),
    "test_a_supported_link_stays_with_its_passage": (SUPPORT, "A supporting page keeps its link, with the passage."),
    "test_a_related_page_is_kept_apart": (SUPPORT, "A page about something similar is listed apart."),
    "test_a_link_without_a_real_passage_is_removed": (SUPPORT, "A link without a passage that is really on that page is removed."),
    "test_a_skipped_link_stays_unchecked_and_odd_numbers_are_ignored": (SUPPORT, "A link the checker forgot counts as not checked, and invented numbers are ignored."),
    'test_a_point_shows_the_sentence_it_relies_on': (SUPPORT, 'A point about a pasted text shows the sentence of that text it relies on.'),
    'test_an_invented_or_unfitting_quote_is_dropped': (SUPPORT, 'A quote that is not in the text word for word, or does not fit, is dropped.'),
    'test_a_pasted_rumour_never_supports_itself': (SUPPORT, 'A pasted claim is never quoted as support for itself.'),
    'test_a_short_topic_sends_the_same_check': (SUPPORT, 'A topic of up to 300 characters is never quoted.'),
    'test_the_text_is_checked_even_if_no_page_supports_anything': (SUPPORT, 'Quotes from the text are found even if no page supports a point.'),
    'test_a_quote_is_never_a_verified_source': (SUPPORT, 'A quote from the pasted text never counts as a web source.'),
    'test_quotes_need_no_extra_call': (SUPPORT, 'Quotes need no extra AI call.'),
    'test_the_judge_sees_the_quote_as_unchecked': (SUPPORT, 'The judge is told that nobody checked the quote, and what it is worth.'),
    'test_the_judge_rule_appears_only_with_quotes': (SUPPORT, 'Without quotes, the judge gets the same instructions as before.'),
    'test_the_model_cannot_write_a_quote_itself': (SUPPORT, 'The AI cannot write a quote itself; only the program fills it in.'),
    'test_support_invented_by_the_model_is_cleared_even_without_any_page': (SUPPORT, 'Support that the AI made up is cleared even if no page was opened.'),
    'test_a_quote_stops_at_its_own_bullet': (SUPPORT, 'A quote from a list stops at its own bullet.'),
    'test_a_sentence_broken_over_two_lines_stays_whole': (SUPPORT, 'A sentence broken over two lines is quoted whole, so its meaning cannot turn around.'),
    'test_the_report_shows_the_quote_and_still_warns': (SUPPORT, 'The report shows the quotes and still warns that no web page supports the points.'),
    'test_the_report_cannot_be_forged_by_the_pasted_text': (SUPPORT, 'A pasted text cannot add its own headings to the report.'),
    'test_the_site_gives_the_quote_to_the_page': (SUPPORT, 'The website receives the quote with its point.'),
    'test_a_long_topic_keeps_its_lines': (SUPPORT, 'The site keeps the lines and bullets of a longer text.'),
    "test_a_cited_page_that_nobody_opened_is_opened_and_checked": (SUPPORT, "The program opens a page that a point cites but the AI never read, and checks it."),
    "test_an_opened_page_that_says_something_else_gives_no_support": (SUPPORT, "A page the program opened gives no support if it says something else."),
    "test_a_page_that_fails_changes_nothing": (SUPPORT, "A page that cannot be opened does not end the trial."),
    "test_a_page_that_takes_too_long_is_left_out": (SUPPORT, "A slow page is left out after a fixed time."),
    "test_at_most_four_pages_are_opened_for_a_side_strongest_points_first": (SUPPORT, "At most four extra pages are opened for a side, for its strongest points first."),
    "test_a_point_that_has_an_opened_page_needs_no_other": (SUPPORT, "A point whose page was already read needs no extra page."),
    "test_only_what_the_check_can_use_is_kept": (SUPPORT, "Extra pages are cut at the same length, and empty ones do not count."),
    "test_an_opened_page_moves_to_the_read_ones": (SUPPORT, "An extra page counts as read once it was opened."),
    "test_a_private_address_is_refused_before_any_reader_sees_it": (SUPPORT, "The program itself cannot be led to a private address either."),
    "test_opening_pages_uses_no_ai_call": (SUPPORT, "Opening extra pages uses no AI call."),
    "test_the_worst_case_number_of_calls_is_unchanged": (SUPPORT, "A quick trial still needs at most 28 calls, plus 6 spare ones."),
    "test_an_uncited_page_is_added_only_with_a_real_direct_passage": (SUPPORT, "A read page that the point did not name is added only with a real passage that directly supports it."),
    "test_an_uncited_related_page_is_not_added": (SUPPORT, "A page that was not named and is only related is not added."),
    "test_an_uncited_page_is_added_once": (SUPPORT, "The same page is not added twice."),
    "test_a_point_without_any_link_can_still_find_its_page": (SUPPORT, "A point without a link can still find its page among those that were read."),
    "test_without_pages_nothing_is_checked": (SUPPORT, "If no page was read, no AI call is spent on checking."),
    "test_at_most_eight_pages_are_checked_cited_ones_first": (SUPPORT, "At most eight pages are checked for a side, the named ones first."),
    "test_the_checker_sees_cited_pages_first_and_all_marked_as_untrusted": (SUPPORT, "The checker sees the named pages first, all marked as untrusted text."),
    "test_the_model_cannot_claim_support_itself": (SUPPORT, "The field for passages is hidden from the model that writes the points."),
    "test_the_page_a_model_read_is_kept_for_the_check": (SUPPORT, "The check uses exactly the text the model saw."),
    "test_a_supported_link_reaches_the_judge_with_its_passage": (SUPPORT, "The judge sees each supporting passage, marked as untrusted text."),
    "test_a_related_page_is_not_a_verified_source_for_the_judge": (SUPPORT, "The judge is told that a related page proves nothing."),
    "test_a_page_that_does_not_fit_loses_its_link": (SUPPORT, "A page that does not fit disappears from the debate."),
    "test_a_failed_check_does_not_end_the_debate": (SUPPORT, "If the check fails, the debate goes on and the links say so."),
    "test_a_stopped_debate_stops_in_the_check_too": (SUPPORT, "A stopped debate also stops during the check."),
    "test_the_report_shows_what_was_found": (SUPPORT, "The report shows passages, related pages and unchecked links."),
    "test_the_backup_takes_over_when_the_main_model_is_used_up": (RUNNER, "If the main model's free calls run out at the start, the backup runs the debate."),
    "test_the_backup_can_be_asked_for_at_once": (RUNNER, "The website can start a debate directly on the backup, without one call to the main model."),
    "test_new_debates_switch_to_the_backup_when_the_free_calls_run_out": (JOBS, "With too few free calls left, a new debate uses the backup model by itself."),
    "test_the_backup_takes_none_of_the_main_models_calls": (JOBS, "A debate on the backup reserves nothing from the main model's day."),
    "test_a_used_up_backup_is_left_alone_for_an_hour": (JOBS, "When the backup runs out too, visitors are told to use their own key, and it is tried again an hour later."),
    "test_a_visitors_used_up_key_does_not_end_the_backup": (JOBS, "A visitor's used-up key does not affect the site's backup."),
    "test_a_backup_model_is_checked_at_the_start_and_used": (API, "A backup model without its key stops the start, and the message names the key."),
    "test_the_backup_finishes_a_debate_whose_judge_is_too_slow": (RUNNER, "If the judge's reply takes too long, the backup only judges. Nothing that was finished is done again."),
    "test_the_backup_takes_over_when_a_researcher_fails": (RUNNER, "If a researcher's model is busy or used up, the backup goes on from there."),
    "test_the_side_that_finished_keeps_its_points": (RUNNER, "A side that had finished is neither repeated nor reported twice after the switch."),
    "test_the_backup_takes_over_when_the_first_reply_is_too_slow": (RUNNER, "A timeout in the first step also moves the debate to the backup."),
    "test_no_switch_once_the_debate_was_stopped": (RUNNER, "When the debate's time is up, the backup does not start."),
    "test_a_visitors_slow_model_never_moves_to_the_owners_backup": (RUNNER, "A debate on a visitor's own key never uses the owner's backup, even after a timeout."),
    "test_a_failed_side_stops_the_other_but_not_the_debate": (RUNNER, "A failing side ends the other one, keeps the real reason, and leaves the debate able to go on."),
    "test_a_wrong_key_halfway_does_not_switch_models": (RUNNER, "A refused key in the middle ends the debate; it does not start the backup."),
    "test_a_trial_that_the_backup_finished_is_saved_once_and_says_so": (JOBS, "The website saves each step once and names both models."),
    "test_a_wrong_key_does_not_switch_models": (RUNNER, "Only a busy model triggers the backup, not a wrong key."),
    "test_every_source_sends_the_callers_key_and_not_the_owners": (PROVIDERS, "With each of the five sources, a caller's key is sent and the owner's is not."),
    "test_no_source_retries_behind_our_back": (PROVIDERS, "Each source's own hidden retries are off, and a busy reply is recognised so that our counted retries apply."),
    "test_a_callers_key_is_hidden_in_errors": (PROVIDERS, "If a service repeats the key in its error, it is replaced by [hidden]."),
    "test_a_missing_key_names_the_setting": (PROVIDERS, "Without a key, the error names the setting to fill in."),
    "test_an_unknown_source_lists_the_known_ones": (PROVIDERS, "A mistyped source or a missing model name gives the list of sources."),
    "test_only_a_tested_source_says_so": (PROVIDERS, "Only a source that has really been run is marked as tested."),
    "test_a_callers_key_is_not_in_state_or_checkpoints": (PROVIDERS, "A caller's key is never stored with the debate."),
    "test_two_runs_with_different_keys_do_not_mix": (PROVIDERS, "Two debates at the same time each use only their own key."),
    "test_a_callers_run_never_falls_back_to_the_owners_models": (PROVIDERS, "A caller's debate never uses the owner's key, moderator or backup model."),
    "test_a_caller_must_bring_both_a_model_and_a_key": (PROVIDERS, "A model without a key, or a key without a model, is refused before anything is sent."),
    "test_a_lost_connection_is_tried_again": (PROVIDERS, "With each source, a refused connection counts as worth another try."),
    "test_an_overloaded_service_is_tried_again": (PROVIDERS, "With each source, the \"Overloaded\" status 529 counts as busy."),
    "test_the_requested_wait_is_found_for_every_source": (PROVIDERS, "With each source, the waiting time in the reply is used."),
    "test_geminis_requested_wait_is_read_from_its_message": (PROVIDERS, "Gemini's waiting time is read from its message."),
    "test_a_used_up_allowance_is_not_tried_again": (PROVIDERS, "A used-up daily limit (Gemini) or credit (ChatGPT) is not retried."),
    "test_a_wrong_key_names_the_real_setting": (PROVIDERS, "A refused key names the right setting, and only for the owner's own key."),
    "test_recovered_retries_do_not_use_up_the_debate": (RUNNER, "A run that needs every call still finishes after six busy replies; a seventh stops it."),
    "test_an_odd_requested_wait_is_ignored": (RUNNER, "A negative or meaningless waiting time falls back to our own."),
    "test_there_is_always_one_round_and_room_for_it": (RUNNER, "Asking for 0 or fewer rounds runs one, with a call limit to match."),
    "test_the_judge_sees_the_fact_checks_too": (FACTS, "The judge gets the fact-checks too, marked as untrusted."),
    "test_a_normal_debate_really_looks_the_claim_up": (FACTS, "Without test tools, the real lookup is connected."),
    "test_ordinary_news_is_not_called_a_fact_check": (FACTS, "Reuters and AP pages count only if they are fact-checks."),
    "test_a_file_that_is_not_text_goes_to_the_second_reader": (WEB, "A PDF is not read as junk text; the second reader gets it."),
    "test_private_addresses_in_unusual_forms_are_refused": (WEB, "Old and translated IPv6 forms of private addresses are refused."),
    "test_an_empty_final_answer_is_not_replaced_by_earlier_chatter": (BUDGET, "An empty final answer stays empty."),
    "test_one_model_plays_every_role_by_default": (ROLES, "With no settings, one model does everything."),
    "test_each_role_can_have_its_own_model": (ROLES, "PRO, CON, judge and moderator each use the model set for them, in every request."),
    "test_roles_that_are_not_set_use_the_main_model": (ROLES, "Setting only the judge leaves the others on the main model."),
    "test_a_caller_can_choose_roles_and_never_gets_the_owners": (ROLES, "A caller's own role models are used with the caller's key; the owner's are ignored."),
    "test_a_wrong_role_choice_is_refused_before_anything_is_sent": (ROLES, "An unknown role, or a model from another source than the key, is refused."),
    "test_roles_without_the_callers_own_model_are_refused": (ROLES, "A caller cannot choose role models on the owner's key."),
    "test_all_models_of_one_debate_share_one_speed_limit": (ROLES, "Several models in one debate still keep to one calls-per-minute limit."),
    "test_the_backup_plays_every_role": (ROLES, "When the backup steps in, it replaces every model."),
    "test_a_hosted_debate_uses_the_role_settings_too": (ROLES, "The LangGraph server follows the same settings."),
    "test_a_visitors_calls_ignore_the_owners_address_and_organisation": (VISITORS, "With each source, a visitor's calls go to the official address, without the owner's organisation."),
    "test_a_visitors_answer_format_is_theirs": (VISITORS, "The owner's answer-format setting is not used for a visitor's model."),
    "test_when_one_side_fails_the_other_stops_too": (VISITORS, "When PRO is refused for good, CON stops, and the real reason is shown."),
    "test_a_stopped_debate_makes_no_more_calls": (VISITORS, "After a stop signal, no further request is sent."),
    "test_a_wait_ends_as_soon_as_the_debate_is_stopped": (VISITORS, "Waiting for a busy model ends at once when the debate is stopped."),
    "test_text_from_outside_cannot_break_the_report": (VISITORS, "HTML in titles and unusual links cannot break or hide parts of the report."),
    'test_calls_are_reserved_and_the_unused_ones_come_back': (SAVED, 'A debate reserves its worst case and gives back what it did not use.'),
    'test_two_starts_in_the_same_moment_cannot_pass_the_limit': (SAVED, 'Eight starts at once cannot reserve more calls than are left.'),
    'test_a_debate_is_only_settled_once': (SAVED, 'Finishing twice does not give calls back twice.'),
    'test_a_new_day_starts_full_and_late_refunds_go_to_the_old_day': (SAVED, 'The allowance resets at midnight UTC, and a late refund does not inflate the new day.'),
    'test_debates_on_a_visitors_key_reserve_nothing': (SAVED, "A visitor's own key never uses the site's allowance."),
    'test_steps_are_kept_in_order': (SAVED, 'Progress is saved step by step.'),
    'test_a_restart_marks_running_debates_and_returns_their_unused_calls': (SAVED, 'After a restart, a half-done debate is "interrupted" and its unused calls return.'),
    'test_old_debates_are_deleted': (SAVED, 'Debates are deleted after 30 days.'),
    'test_ids_cannot_be_guessed': (SAVED, 'Private links are long and random.'),
    'test_a_hosted_postgres_address_is_understood': (SAVED, "A host's Postgres address is turned into the form our library needs. Postgres itself is not tested here."),
    'test_a_finished_debate_is_saved_completely': (JOBS, "Points, rulings, rebuttals, sources, fact-checks and steps are all saved, but not other sites' text."),
    'test_a_one_sided_chart_is_saved_without_a_verdict': (JOBS, 'Pros-only runs are saved without a verdict.'),
    "test_a_burst_is_allowed_but_never_more_than_the_minute_holds": (RUNNER, "One trial's calls go out at once, but no minute ever holds more than 14."),
    "test_many_threads_share_the_minute": (RUNNER, "Fifty calls from eight threads in the same moment: exactly 14 may go."),
    "test_all_debates_on_the_owners_gemini_key_share_one_speed_limit": (RUNNER, "All trials on the site's Gemini key wait for each other; a visitor's key has its own limit."),
    "test_three_run_at_once_and_the_rest_wait_in_order": (JOBS, "Three trials run, the others get a number and start in order. Those in line reserve no calls."),
    "test_nobody_overtakes_the_line": (JOBS, "With one place, trials run in the order they were started."),
    "test_a_smaller_trial_does_not_take_the_calls_someone_waits_for": (JOBS, "A Pros-only trial cannot use up the free calls that an earlier full trial waits for."),
    "test_a_full_line_turns_people_away": (JOBS, "When the line is full, a new trial is refused."),
    "test_the_line_and_its_keys_are_only_in_memory": (JOBS, "A waiting trial still uses the visitor's key, and that key is never in the database or the log."),
    "test_shutting_down_ends_the_line_too": (JOBS, "A restart marks running and waiting trials as interrupted and gives all calls back."),
    "test_someone_in_line_waits_for_calls_that_may_come_back": (JOBS, "If running trials hold the last free calls, the next one waits for what they give back."),
    "test_someone_in_line_is_told_when_the_calls_are_gone": (JOBS, "If the free calls run out while someone waits, the page says so."),
    "test_a_visitors_own_key_need_not_wait_for_the_sites_calls": (JOBS, "A trial on a visitor's key passes one that waits for the site's calls."),
    "test_the_line_survives_a_database_failure": (JOBS, "If the database fails when a turn comes, it is tried again."),
    "test_an_unexpected_error_does_not_block_the_line": (JOBS, "One unexpected error does not stop everybody behind it."),
    "test_an_ended_trial_that_could_not_be_saved_frees_its_place": (JOBS, "A trial whose end could not be saved does not keep its place."),
    "test_a_waiting_trial_reports_that_it_is_alive": (JOBS, "Another copy of the site does not end a trial that waits for long."),
    "test_the_places_count_for_all_copies_of_the_site": (JOBS, "During an update, two copies of the site share the three places."),
    "test_the_status_says_when_new_trials_must_wait": (JOBS, "The page knows when all places are taken and how many wait."),
    "test_a_waiting_debate_reserves_its_calls_when_it_begins": (SAVED, "Calls are reserved, once, when the turn comes."),
    "test_a_waiting_debate_that_went_silent_is_interrupted": (SAVED, "A waiting trial is marked interrupted if the site crashed."),
    "test_a_waiting_trial_says_its_place": (API, "The page gets the number in line."),
    "test_the_site_is_open_while_running_trials_may_give_calls_back": (API, "The site does not say \"used up\" while running trials may give calls back."),
    'test_a_debate_starts_only_if_enough_calls_are_left': (JOBS, "Both our count and the AI service's own count must cover the debate."),
    'test_a_visitors_own_ai_is_used_and_costs_the_site_nothing': (JOBS, "A visitor's model, key and roles are used, and the key is hidden in errors."),
    'test_the_key_is_nowhere_in_the_database_or_log': (JOBS, "A visitor's key is in no database file and no log line."),
    'test_a_site_error_is_explained_simply_and_logged_for_the_owner': (JOBS, "Visitors get a plain message; the owner's log has the detail."),
    'test_a_debate_that_takes_too_long_is_stopped': (JOBS, 'The time limit ends a debate with a clear message.'),
    'test_shutting_down_stops_the_debate_and_calls_it_interrupted': (JOBS, 'When the host stops the site, the debate is marked interrupted.'),
    'test_anyone_can_start_a_debate': (API, 'A debate starts without any code and can then be read.'),
    'test_a_long_text_reaches_both_sides_and_the_judge': (API, 'A longer text goes in full to both researchers, both debaters and the judge.'),
    'test_a_long_text_is_marked_and_cannot_close_its_own_mark': (API, 'A pasted text is marked as untrusted and cannot end its own mark.'),
    'test_a_long_text_is_framed_by_its_main_question': (API, 'The moderator is told to find the one question in a long text.'),
    'test_a_short_topic_changes_no_request': (API, 'A topic of up to 300 characters is handled exactly as before.'),
    'test_no_more_than_the_limit_is_ever_passed_on': (API, 'Text beyond 2,000 characters is cut off by code, also outside the website.'),
    'test_the_page_and_the_site_agree_on_the_limit': (API, 'The page and the site use the same limit, and the page never cuts a text silently.'),
    'test_a_long_topic_is_accepted_whole': (API, 'The site accepts a topic of almost 2,000 characters without changing it.'),
    'test_bad_input_is_refused_without_repeating_it': (API, 'Wrong or extra fields, such as a deeper setting, are refused, and the reply never repeats a key.'),
    'test_a_visitors_ai_reaches_the_debate': (API, "The visitor's source, model, key and roles arrive unchanged."),
    'test_an_instagram_link_asks_for_the_text': (API, "A bare Instagram link is answered with a request for the post's text."),
    "test_a_healthy_site_passes_without_starting_a_debate": (HOSTING, "The live-site checker passes a healthy site and uses no AI calls."),
    "test_each_fault_is_found": (HOSTING, "The checker notices each of seven faults."),
    "test_a_sleeping_site_is_waited_for": (HOSTING, "The checker waits for a site that is waking up."),
    "test_a_whole_debate_is_followed_to_its_report": (HOSTING, "With --debate, it follows one debate to its report."),
    "test_a_failed_debate_and_a_refused_one_are_reported": (HOSTING, "A failed or refused debate is reported with its reason."),
    "test_an_address_without_encryption_is_refused": (HOSTING, "The checker insists on an encrypted address."),
    "test_every_package_has_an_exact_version_at_the_host": (HOSTING, "The host installs exactly the versions that were tested."),
    "test_the_host_runs_the_site_on_the_free_plan": (HOSTING, "The Render file starts the site on the free plan and only takes tested versions."),
    "test_the_image_holds_the_site_and_no_secret": (HOSTING, "The image holds only the site's own two folders, runs without admin rights and has no key in it."),
    "test_the_image_is_built_and_tried_with_every_push": (HOSTING, "GitHub builds the image and starts the site in it, within the free plan's memory."),
    "test_secrets_are_asked_for_and_never_written_down": (HOSTING, "The Render file asks for the four secrets and holds none of them."),
    "test_the_automatic_tests_use_the_same_versions_and_no_secrets": (HOSTING, "The tests at GitHub use the same versions, a real Postgres and no secrets."),
    "test_a_full_debate_that_does_not_fit_suggests_a_one_sided_one": (API, "With 21 to 33 calls left, the site says that a one-sided debate still fits."),
    "test_an_unexpected_error_has_our_message_and_headers": (API, "A bug in our code gives a plain message with the security headers, and logs no key."),
    "test_a_hosted_site_starts_with_all_its_settings": (API, "With every setting in place, the hosted site starts on the host's port."),
    "test_a_hosted_site_names_the_setting_that_is_wrong_and_never_its_value": (API, "A missing or weak setting stops the start, and the message never shows its value."),
    "test_an_unreadable_database_address_is_explained_without_showing_it": (API, "A malformed database address stops the start, without being shown."),
    "test_a_refused_database_password_stops_the_start": (API, "A wrong database password stops the start with a clear reason."),
    "test_without_its_database_the_site_still_opens_and_says_so": (API, "If the database is away, the pages still open and explain it."),
    "test_a_setting_that_is_not_a_number_is_named": (API, "A number setting with other text in it is named, and its value is not shown."),
    "test_no_address_a_debate_visits_is_logged": (API, "Search addresses, which hold visitors' topics, never reach the log."),
    "test_a_result_is_kept_when_the_debate_is_ended_in_the_same_moment": (SAVED, "A result is saved even if another request ends the debate in the same moment."),
    "test_a_database_that_was_away_at_the_start_is_used_when_it_returns": (SAVED, "A database that comes back is used without a restart."),
    "test_a_slow_database_does_not_hold_up_every_page": (JOBS, "Only one page waits for a slow database; the others get the last answer."),
    "test_a_failing_database_is_not_asked_by_every_page": (JOBS, "After a failure, the database is left alone for 15 seconds."),
    "test_shutting_down_counts_the_calls_made_since_the_last_sign_of_life": (JOBS, "Calls made just before a stop are counted."),
    "test_shutting_down_without_a_database_is_quiet": (JOBS, "The site can stop while the database is away."),
    "test_a_start_without_an_answer_does_not_invite_a_second_try": (HOSTING, "The checker warns that a debate may be running if the site answers too late."),
    "test_on_a_computer_the_site_needs_no_settings": (API, "At home, the site starts without any website settings."),
    "test_the_website_never_sends_traces": (API, "Visitors' topics never go to LangSmith, whatever the settings say."),
    "test_a_debate_that_reports_is_left_alone_by_another_copy_of_the_site": (SAVED, "During an update, the new copy of the site leaves the old copy's debate alone."),
    "test_reading_a_debate_that_went_silent_calls_it_interrupted": (SAVED, "After a crash, the waiting visitor is told, and the unused calls return."),
    "test_a_copy_ends_its_own_debate_at_once": (SAVED, "A site that stops ends only its own debate."),
    "test_a_late_result_replaces_interrupted_and_counts_its_calls_once": (SAVED, "A finished debate is kept even if a database failure made it look dead."),
    "test_a_debate_reports_while_it_works_so_no_other_copy_ends_it": (JOBS, "A long step without progress does not look like a crash, and no second debate starts."),
    "test_reporting_survives_a_database_failure": (JOBS, "Signs of life go on after a short database failure."),
    "test_an_idle_page_does_not_keep_the_database_awake": (JOBS, "Open pages do not keep the free database running."),
    'test_busy_and_used_up_are_explained': (API, 'A busy site and a used-up day each have their own message.'),
    'test_an_unknown_debate_is_not_found': (API, 'Unknown links give "not found".'),
    'test_the_report_can_be_downloaded_when_it_is_ready': (API, 'The report downloads as a Markdown file once finished.'),
    'test_status_says_whether_free_debates_are_open': (API, 'The page can tell whether free debates are open and when they reset.'),
    'test_sources_are_listed_with_what_was_really_tested': (API, 'Sources we have not really run are marked "not tested".'),
    'test_the_model_check_uses_only_the_visitors_key': (API, "The connection test uses the visitor's own key, never the owner's."),
    'test_large_requests_are_refused': (API, 'Requests over 10 KB are refused.'),
    'test_a_large_request_without_a_stated_size_is_refused_too': (API, 'The size limit also holds when the size is not announced.'),
    'test_every_reply_has_the_security_headers': (API, 'Every reply, errors included, tells the browser to run only our own files.'),
    'test_the_documentation_pages_are_off': (API, 'The automatic API pages are not public.'),
    'test_neither_key_nor_topic_is_logged': (API, 'Keys and topics do not appear in logs.'),
    'test_the_pages_ask_for_no_code': (PAGES, 'Nobody needs an invite code.'),
    'test_health': (API, 'The host can check that the site is alive.'),
    'test_the_page_has_its_files': (PAGES, 'The page consists of four files and no packages.'),
    'test_nothing_is_loaded_from_outside': (PAGES, 'No outside fonts, scripts or trackers.'),
    'test_text_can_never_become_code': (PAGES, "The page's code has no way of turning text into HTML or code."),
    'test_the_page_is_labelled_for_phones_and_screen_readers': (PAGES, 'Language, screen width, menu label and announcements are set.'),
    'test_conditional_parts_never_print_false': (PAGES, 'A bug found in the browser: the word "false" appeared on the live page.'),
    'test_files_are_served_with_their_type': (PAGES, 'Scripts and styles are served with the right type, on Windows too.'),
    'test_the_demo_site_runs_a_whole_debate_without_any_ai': (PAGES, 'The demo site runs a whole debate through the real server with a pretend AI.'),
    'test_database_errors_do_not_repeat_what_was_being_saved': (SAVED, 'A database error does not contain the topic.'),
    'test_a_character_postgres_refuses_is_removed': (SAVED, 'The NUL character, which Postgres refuses, is removed from everything saved.'),
    'test_a_silent_postgres_is_given_up_on_quickly': (SAVED, 'The site waits at most 5 seconds for a database connection.'),
    'test_a_debate_survives_a_short_database_failure': (JOBS, 'If the database fails for a moment, the debate still finishes and is saved.'),
    'test_a_debate_that_could_not_be_saved_is_cleaned_up_by_the_next_start': (JOBS, 'A debate that could not be saved is closed and its calls returned; the double error shows no key.'),
    'test_nothing_is_reserved_if_cleaning_up_fails': (JOBS, 'A database error at the start reserves no calls.'),
    'test_many_starts_at_the_same_moment_start_only_three': (JOBS, 'Eight starts in the same moment, without a line, give exactly three trials.'),
    'test_a_database_failure_is_explained': (API, 'If the storage fails, the visitor gets a clear message.'),
    'test_a_host_may_check_with_head': (API, 'A host\'s short "are you alive" check works.'),
    'test_openrouters_own_count_is_asked_for_free_models_only': (API, "OpenRouter's own remaining count is used for free models, and asked rarely."),
    "test_links_survive_a_report_that_only_names_its_sources": (SOURCES, "If the researcher names a source without its address, the point still gets the link of the opened page."),
    "test_the_instruction_allows_the_list_of_opened_pages": (SOURCES, "The instruction no longer forbids using the program's own list of opened pages."),
    "test_a_page_record_says_how_the_page_begins": (SOURCES, "The record of an opened page includes its beginning, to recognise it by."),
    "test_a_result_without_any_read_page_says_so": (SOURCES, "A result where no point has an opened page carries a clear warning, and a log line."),
    "test_forgotten_links_are_asked_for_once_more": (SOURCES, "If no point links to an opened page, the model is asked once more, and only once."),
    "test_a_worse_second_answer_does_not_replace_the_first": (SOURCES, "An unusable or shorter second answer does not lose the first list."),
    "test_tests_cannot_see_the_owners_settings": (OPENROUTER, "Keys, provider addresses and tracing settings are cleared before any test runs."),
    "test_a_key_is_never_printed": (CLI, "A key never appears in an error, with or without the full technical error, and stray spaces after it are removed."),
    "test_a_wrong_key_names_the_setting": (CLI, "A rejected key gives a message naming the setting to check."),
    "test_a_researcher_with_nothing_to_say_stops_the_debate": (CLI, "If a researcher returns nothing, the run stops with a clear message instead of debating nothing."),
    "test_a_missing_rebuttal_is_shown_in_the_report": (CLI, "An empty rebuttal is stated in the report, not left blank."),
    "test_calls_shown_match_the_requests_really_sent": (CLI, "The number of model calls shown equals the requests really sent: 19 for the busiest one-round quick debate."),
    "test_failed_run_is_explained_in_one_line": (CLI, "A run that fails part-way ends with one readable line, not a page of code errors."),
    "test_debug_setting_adds_the_full_error": (CLI, "DEBATE_DEBUG=1 adds the full technical error."),
    "test_missing_key_names_the_setting": (CLI, "Without a key, the message names the setting to fill in."),
    "test_working_model_passes_every_check": (MODEL_CHECK, "A model that uses the tool and fills the verdict both ways passes, in 4 calls."),
    "test_failures_are_reported_without_stopping": (MODEL_CHECK, "If every call fails, all three checks are reported as failed, in at most 6 calls."),
    "test_answer_without_using_the_tool_fails_the_tool_check": (MODEL_CHECK, "A right answer without using the tool does not count."),
    "test_verdict_that_skips_a_point_fails": (MODEL_CHECK, "A verdict that skips a point does not count."),
    "test_a_model_that_cannot_be_created_does_not_stop_the_next": (MODEL_CHECK, "A model that is gone or not set up is reported, and the next one is still checked."),
    "test_the_examples_are_complete_real_trials": (API, "The saved example is a whole finished trial: every point has a ruling and every link its passage."),
    "test_three_connection_tests_can_run_at_once": (API, "Three visitors can test their key at once; a fourth is asked to wait a moment."),
    "test_a_report_path_that_cannot_work_is_refused_before_any_call": (CLI, "A report path that cannot be written is refused before any AI call is spent."),
    "test_a_failed_run_leaves_the_old_report_alone": (CLI, "A run that fails does not touch an older report with the same name."),
    "test_a_report_that_cannot_be_written_is_printed": (CLI, "If the report cannot be saved at the end, it is printed instead of lost."),
    "test_any_language_can_be_printed_to_a_file": (CLI, "Output in any language can be sent to a file on Windows without a crash."),
    "test_an_edited_proposition_is_also_what_both_sides_search_for": (HUMAN, "After a person edits the statement, both sides search for the new one, not the old one."),
    "test_the_moderator_must_keep_the_meaning": (DEBATE, "The moderator is told to keep the meaning of the topic and never turn it around."),
    "test_nobody_waits_for_calls_that_cannot_come_back": (JOBS, "A visitor waits for free calls only if a running trial can still give some back."),
    "test_a_line_for_free_calls_does_not_block_a_visitors_own_key": (JOBS, "A visitor with their own key starts at once if a place is free, even while others wait for free calls."),
    "test_the_providers_number_does_not_know_what_we_have_promised": (JOBS, "Calls promised to running trials are taken off the number that the AI service reports."),
    "test_shutdown_does_not_queue_behind_a_slow_database": (JOBS, "Shutting down is quick even if starts are waiting for a slow database, and none of them starts."),
    "test_a_place_in_line_survives_a_long_database_failure": (JOBS, "Trials in line and running trials are kept when the database is away for minutes."),
    "test_a_start_whose_confirmation_got_lost_still_runs": (JOBS, "If the database's answer to a start is lost, the trial still runs and its calls are reserved once."),
    "test_a_backup_that_runs_out_in_the_middle_is_paused_too": (JOBS, "A backup that is used up in the middle of a trial is paused too, and the message names the right reason."),
    "test_old_debates_are_deleted_while_nobody_starts_one": (JOBS, "Old trials are deleted even if nobody starts a new one."),
    "test_a_ruling_goes_to_the_longest_title_it_starts_with": (JUDGE, "If one title begins with another, a ruling goes to the point it really names."),
    "test_a_tie_has_no_winner_and_only_claims_get_a_rating": (JUDGE, "The report calls a tie a tie, and only claims get a true or false rating."),
    "test_the_judge_and_the_others_do_not_obey_text_from_the_agents": (JUDGE, "Text written by one agent is marked as data for the others, so it cannot give the judge orders."),
    "test_a_small_compressed_page_cannot_fill_the_memory": (WEB, "A tiny compressed page that unpacks to a huge one is cut at 2 MB."),
    "test_an_ordinary_compressed_page_is_read": (WEB, "Normal compressed pages still work."),
    "test_a_long_page_is_cut_while_it_is_downloaded": (WEB, "A long page is cut during the download, not afterwards."),
    "test_a_page_that_never_ends_is_given_up": (WEB, "A page that sends its text endlessly slowly is given up in time."),
    "test_slow_headers_and_redirects_share_the_same_time": (WEB, "Slow headers and redirects count towards the same time limit."),
    "test_streams_and_office_files_are_not_text_pages": (WEB, "Video streams and office files are not read as text."),
    "test_other_text_types_are_read": (WEB, "Plain text, JSON and similar pages are read."),
    "test_a_page_cannot_choose_a_slow_encoding": (WEB, "A page cannot name an unusual text encoding to slow the program down."),
    "test_common_old_encodings_still_work": (WEB, "Pages in common older encodings are still readable."),
    "test_a_failed_page_cannot_talk_to_the_model": (WEB, "A failed page's own words never reach the model as an error message."),
    "test_no_run_of_signs_gives_back_the_closing_marker": (WEB, "No mix of signs in a page can rebuild the marker that ends untrusted text."),
    "test_the_page_shows_which_statement_was_judged": (PAGES, "The page shows the statement that was really judged, during the trial and with the result."),
    "test_every_request_has_a_time_limit": (PAGES, "A request that hangs is given up, so the page goes on asking."),
    "test_no_credit_left_counts_as_used_up_so_the_backup_can_take_over": (PROVIDERS, "An account without credit counts as used up, so the backup model takes over."),
    "test_a_failed_backup_says_why_the_main_model_was_left": (RUNNER, "If the backup fails too, the error still says why the main model was left."),
    "test_a_reused_call_id_does_not_turn_a_search_result_into_a_read_page": (SOURCES, "A model that repeats a call number cannot make a search result look like an opened page."),
    "test_a_waiting_debate_comes_back_if_its_copy_of_the_site_still_has_it": (SAVED, "A waiting trial that another copy of the site gave up comes back if its own copy still has it."),
    "test_a_copy_does_not_give_up_its_own_debates": (SAVED, "A copy of the site never ends its own trials for being silent."),
    "test_nobody_can_read_a_debate_after_its_30_days": (SAVED, "A trial cannot be read after 30 days, even if it is not deleted yet."),
    "test_calculator_does_not_round_away_digits": (CALC, "The calculator shows the digits it has instead of rounding them away."),
    "test_calculator_refuses_results_that_are_no_ordinary_number": (CALC, "Infinite and complex results are refused with a message."),
    "test_waiting_for_the_speed_limit_ends_when_the_debate_is_stopped": (VISITORS, "A stopped trial does not go on waiting for the speed limit."),
    "test_a_stopped_debate_opens_no_more_pages": (VISITORS, "A stopped trial opens no more pages and searches no more."),
    "test_a_new_major_version_of_a_package_is_not_taken_by_itself": (HOSTING, "Every package has an upper limit, so a new major version cannot break a fresh install."),
    "test_every_imported_package_is_named": (HOSTING, "Packages that the code uses directly are listed, not left to come along with others."),
    "test_the_readme_install_is_tried_on_the_oldest_and_newest_python": (HOSTING, "GitHub follows the README's install steps on Python 3.12 and 3.14."),
    "test_forms_and_unclosed_menus_do_not_hide_the_page": (WEB, "A page inside a form, or after a menu that was never closed, is read in full."),
    "test_the_headline_of_an_article_is_kept_and_the_sites_own_header_is_not": (WEB, "An article's headline is kept; the site's own header and footer are not."),
    "test_a_page_with_only_a_title_is_given_to_the_second_reader": (WEB, "A page with almost no text is tried with the second reader, and a short page is better than none."),
    "test_a_failed_second_try_keeps_the_first_verdict": (JUDGE, "If asking the judge again fails, the first verdict is kept with its warning."),
    "test_a_stopped_debate_does_not_go_on_with_the_first_verdict": (JUDGE, "A stopped trial stays stopped."),
    "test_a_winner_that_does_not_fit_the_rating_is_pointed_out": (JUDGE, "The report says so if the winner and the claim's rating do not fit together."),
    "test_an_agents_text_cannot_make_a_heading_or_swallow_the_report": (JUDGE, "Text from an agent cannot add a false heading or a code block to the report."),
    "test_a_failed_second_try_for_links_keeps_the_points": (SOURCES, "If asking for forgotten links again fails, the list of points is kept."),
    "test_the_same_page_is_known_by_other_spellings_and_another_page_is_not": (SOURCES, "http or https, www and a place on the page do not matter; capitals in a path do. The address really opened is shown."),
    "test_a_sentence_cut_by_the_page_limit_is_shown_as_cut": (SUPPORT, "A quote that the page limit cut short ends with a sign that shows it."),
    "test_a_cut_text_ends_with_a_whole_word_and_a_sign": (SUPPORT, "Long texts are cut between words."),
    "test_a_percent_sign_is_not_silently_a_remainder": (CALC, "50% + 10 is refused with an explanation instead of giving a wrong number."),
    "test_yes_and_no_are_answers_and_not_topics": (CLI, "At the review pause, yes and no are answers and not a new topic."),
    "test_a_wrong_number_of_rounds_is_refused": (CLI, "A wrong number of rounds is refused with the name of the setting."),
    "test_a_blank_number_of_rounds_means_the_default": (CLI, "A blank setting means the default of two rounds."),
    "test_ctrl_c_stops_both_sides_at_once": (CLI, "Ctrl+C ends the run at once, and no further AI call is sent."),
    "test_a_reply_that_does_not_fit_the_form_is_not_logged": (JOBS, "A broken AI reply, which holds the visitor's topic, is not written to the log."),
    "test_a_partly_hidden_key_is_hidden_completely": (PROVIDERS, "If a service repeats part of a key in its error, that part is hidden too."),
    "test_a_reply_that_breaks_off_is_a_lost_connection_and_not_an_empty_answer": (PAGES, "A reply that breaks off counts as a lost connection, and the page goes on asking."),
    "test_answers_that_come_late_do_not_act_on_another_page": (PAGES, "A late answer cannot bring back a deleted key or pull the visitor to another page."),
    "test_a_verdict_that_contradicts_itself_is_pointed_out": (PAGES, "The page says so if the winner and the rating do not fit together."),
}


def run_pytest() -> tuple[list[ET.Element], str, float]:
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp) / "junit.xml"
        command = [sys.executable, "-m", "pytest", "-v", "--durations=10", "-p", "no:cacheprovider", f"--junitxml={xml}"]
        run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if not xml.exists():
            sys.exit(run.stdout + run.stderr)
        suite = ET.parse(xml).getroot().find("testsuite")
    # Personal folder names do not belong in a document that may be published.
    raw = run.stdout.replace(sys.executable, "python").replace(str(ROOT), "courtroom")
    raw = "\n".join(line for line in raw.splitlines() if "generated xml file" not in line)
    return list(suite.iter("testcase")), raw.strip(), float(suite.get("time"))


def result_of(case: ET.Element) -> str:
    for tag, label in (("failure", "FAILED"), ("error", "ERROR"), ("skipped", "SKIPPED")):
        if case.find(tag) is not None:
            return label
    return "PASSED"


def code_version() -> str:
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()

    dirty = [line for line in git("status", "--porcelain").splitlines() if REPORT.name not in line]
    return f"commit `{git('rev-parse', '--short', 'HEAD') or 'unknown'}`" + (" plus uncommitted changes" if dirty else "")


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def build(cases: list[ET.Element], raw: str, seconds: float) -> str:
    rows, areas, passed_areas, files, results = [], Counter(), Counter(), Counter(), Counter()
    for i, case in enumerate(cases, 1):
        name, _, param = case.get("name").partition("[")
        area, proves = TESTS[name]
        file, result = case.get("classname").split(".")[-1] + ".py", result_of(case)
        areas[area] += 1
        passed_areas[area] += result == "PASSED"
        files[file] += 1
        results[result] += 1
        shown = f"`{cell(param[:-1])}`" if param else "-"
        rows.append(f"| {i} | {file} | `{name}` | {shown} | {result} | {float(case.get('time')):.3f} | {proves} |")
    total, failed = len(cases), results["FAILED"] + results["ERROR"]
    area_rows = "\n".join(f"| {a} | {n} | {passed_areas[a]} |" for a, n in areas.items())
    file_rows = "\n".join(f"- `tests/{f}`: {n} test{'' if n == 1 else 's'}" for f, n in files.items())
    packages = "\n".join(f"{p} {version(p)}" for p in PACKAGES)
    return f"""# Courtroom: Test Report

**Result: {results['PASSED']} passed, {failed} failed, {results['SKIPPED']} skipped, out of {total} tests** (suite time {seconds:.2f} s)

Run on {datetime.now():%d %b %Y} from {code_version()}. This file is written by `python scripts/make_test_report.py`, which runs pytest and reads its results file. Do not edit it by hand.

## 1. Read this first: what these tests do and do not prove

These tests use a **fake (scripted) chat model** and fake search tools, so no API key or internet is needed. The fake model still makes real tool calls and returns real structured objects, so the **real LangGraph pipeline** runs: routing, parallel branches, loops, reducers, interrupt/resume, tally and report. The structured-output tests use the real Anthropic client against a fake API on the same machine.

- **They prove:** the orchestration and safety code works as designed (control flow, round and tool limits, source checking, judge coverage, human pause/resume, tally maths, SSRF and calculator guards, server entry point).
- **They do not prove:** that a real LLM gives good arguments, that live web search or Firecrawl works, that the project works on LangSmith hosting, or that verdicts are correct. For that, see the small test in ACCURACY_TEST.md.

## 2. Summary

| Area | Tests | Passed |
|---|---|---|
{area_rows}
| **Total** | **{total}** | **{results['PASSED']}** |

{file_rows}

## 3. Environment

```
Python {platform.python_version()} on {platform.system()}
{packages}
```

## 4. Every test, one by one

| # | File | Test | Case | Result | Time (s) | What it proves |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

## 5. Raw pytest output

Local folder paths are shortened and the line naming the temporary results file is removed; nothing else is changed.

```text
{raw}
```

## 6. How to reproduce

```bash
pip install -r requirements.txt
python -m pytest -v                    # run the tests
python scripts/make_test_report.py     # run them and rewrite this file
```
"""


def main() -> int:
    cases, raw, seconds = run_pytest()
    names = {re.sub(r"\[.*", "", case.get("name"), flags=re.S) for case in cases}
    if names != set(TESTS):
        sys.exit(f"Update TESTS in this script.\nNo description: {sorted(names - set(TESTS))}\nNo such test: {sorted(set(TESTS) - names)}")
    REPORT.write_text(build(cases, raw, seconds), encoding="utf-8", newline="\n")
    failed = [case.get("name") for case in cases if result_of(case) in ("FAILED", "ERROR")]
    print(f"{len(cases)} tests, {len(failed)} failed. Wrote {REPORT.relative_to(ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
