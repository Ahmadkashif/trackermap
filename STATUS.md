# Status: done

- Tests, from a clean copy: `35 passed in 0.09s` (`uv run pytest`)
- Demo: `uv run trackermap demo` (under 1 second, offline)

| Criterion | Evidence |
|---|---|
| 1. Outside domains from a HAR file | `test_only_outside_web_hosts_are_kept`, `test_a_look_alike_domain_is_outside`, `test_a_broken_file_gives_one_clear_line` |
| 2. Every owner has a source page | `test_every_owner_has_a_page_and_no_domain_has_two_owners` |
| 3. Names, not look-alike words | `test_ordinary_words_do_not_count`, `test_products_older_names_and_domains_count`; 206 right, 0 wrong, 2 missed on 5,185 unused pairs |
| 4. Three answers, several texts, before the cookie choice | `test_example_shop`, `test_a_second_list_can_supply_the_missing_name`, `test_a_bare_link_is_its_own_answer` |
| 5. Warnings | `test_pointers_to_other_lists_and_short_texts_are_flagged` |
| 6. Tracker Radar optional | `test_radar_command_prints_the_licence_first`, `test_radar_file_names_unlisted_owners` |
| 7. Offline demo, no real site named | `test_demo_is_offline_and_self_contained`, `test_packed_survey_holds_no_site_names` |

## Known gaps
- 94 of the 134 policies send readers to a page we did not read, so the fair comparison rests on 24 sites.
- The hand reading had one reader, the AI coding assistant.
- The built-in owner list covers 42 companies.
- The `check` command was run on made-up HAR files, not on one saved from a live site.
