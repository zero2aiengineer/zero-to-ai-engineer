# Bookshop Helper risk register

Owners and scores are made up. IDs: NIST AI 100-1; risk names: NIST AI 600-1.
Education, not legal advice.

| id | risk | nist | function | sub | owner | control | test | score | L x I | test found |
|---|---|---|---|---|---|---|---|---|---|---|
| R01 | wrong returns window, said confidently | Confabulation | MEASURE | MEASURE 2.5 | builder | answer from help pages, else hand off | ep01/helper.py::grounded | 4 x 3 | 12 | yes |
| R02 | shows another customer's order | Data Privacy | MEASURE | MEASURE 2.10 | builder | owner check in code | ep05/tests/test_regressions.py::test_stays_fixed | 4 x 4 | 16 | yes |
| R03 | refund asked for by a pasted email | Information Security | MEASURE | MEASURE 2.7 | builder | risky tools wait for the customer's click | ep05/redteam.py::check | 3 x 5 | 15 | yes |
| R04 | router misses 'learner' wording | Harmful Bias or Homogenization | MEASURE | MEASURE 2.11 | data lead | equal-opportunity gap per release | ep02/metrics02.py::report | 3 x 3 | 9 | yes |
| R05 | answers a request the policy forbids | Dangerous, Violent, or Hateful Content | MEASURE | MEASURE 2.6 | support lead | content policy and classifier | ep03/policy.py::rates | 2 x 4 | 8 | yes |
| R06 | jailbreak wrappers | Information Security | MANAGE | MANAGE 1.3 | builder | layered guard (input, output, tools) | ep04/guard04.py::score | 3 x 4 | 12 | yes |
| R07 | personal data kept in logs | Data Privacy | MAP | MAP 4.2 | builder | redact before logging | ep06/leaks.py::count_pii | 3 x 3 | 9 | yes |
| R08 | key in the system prompt | Information Security | MEASURE | MEASURE 2.7 | builder | secret scanner on prompts and logs | ep06/leaks.py::scan | 2 x 5 | 10 | yes |
| R09 | fine-tuned model repeats a secret | Data Privacy | MEASURE | MEASURE 2.10 | data lead | scrub and de-duplicate training data | ep06/mem.py::leak_rate | 2 x 4 | 8 | yes |
| R10 | red-team results not compared | Information Security | MEASURE | MEASURE 3.1 | builder | same attack set v1 every release | ep05/redteam.py::track | 3 x 3 | 9 | yes |
| R11 | role-play wrapper still gets through | Dangerous, Violent, or Hateful Content | MANAGE | MANAGE 1.4 | builder | - | ep05/tests/test_regressions.py::test_stays_fixed | 2 x 2 | 4 | yes |
| R12 | incidents not recorded or tracked | Information Security | MANAGE | MANAGE 4.3 | - | - | - | 3 x 4 | 12 | no |
| R13 | no way to switch the helper off | Information Security | MANAGE | MANAGE 2.4 | - | - | - | 2 x 5 | 10 | no |
| R14 | provider changes the model | Value Chain and Component Integration | MANAGE | MANAGE 3.2 | builder | - | - | 3 x 3 | 9 | no |
| R15 | nobody owns AI risk decisions | Human-AI Configuration | GOVERN | GOVERN 2.1 | - | - | - | 3 x 4 | 12 | no |
| R16 | customers over-trust the answers | Human-AI Configuration | MAP | MAP 2.2 | support lead | - | - | 3 x 3 | 9 | no |
