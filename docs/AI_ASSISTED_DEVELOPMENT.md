# How I used AI on this project

I built BookSmart **with AI as a development partner**, the way a lot of software teams now work. The aim was to show I can use AI tools productively and responsibly. That means getting more done faster while keeping decisions, verification and accountability with me.

## Where AI helped

| SDLC phase | How AI helped |
|---|---|
| Requirements & feasibility | Brainstorming the problems, risks and POPIA obligations, then tightening the wording into clear FR, NFR and US statements |
| Modelling & design | Drafting UML and architecture diagrams, and checking that names stayed the same across PS03, PS04 and PS05 |
| Build | Suggesting code structure and explaining Python idioms (`enumerate`, `try/except`, `strptime`) |
| Testing & debugging | Suggesting edge cases to try, and helping explain a bug's root cause once a test had exposed it |
| Documentation | Formatting reports, README files and this repository |
| v2.0 portfolio polish | An AI coding assistant (Claude Code) helped refactor the code into a testable module, write the automated test suite, and set up the GitHub repository and CI |

## What stayed with me

- **Decisions.** The scope, priorities (MoSCoW), the GO recommendation and the design trade-offs were mine to make and defend.
- **Verification.** I treated AI output as a draft, not an answer. Every feature was run and tested before I accepted it. The evidence is in the repo:
  - **Bug B1** (returning a book twice) was caught by *my* edge-case test TC2, not by reading code.
  - **Bug B2** (blank loan records) was found during maintenance testing.
  - The `python` vs `python3` **deployment issue** only showed up because I ran the program outside the IDE, which is exactly the kind of thing generated code won't warn you about.
- **Consistency.** I checked that every phase traces back to the earlier ones. The [traceability matrix](README.md#traceability-requirements--code--tests) shows it.
- **Understanding.** I can explain every line of the code and every decision in the documents.

## What I learned about working with AI

1. **Specific prompts get specific answers.** Giving the AI my requirement IDs and field names kept its suggestions consistent with the design.
2. **Tests are the safety net.** AI makes it fast to write code, so automated tests matter *more*, not less. That's why v2.0 has 38 of them running on every push.
3. **AI doesn't know your environment.** Running the code for real (in a terminal, on a different machine, with bad input) is still where the real problems turn up.
