# SMART HIRE — RESUME DEVELOPMENT SESSION

We are continuing development of the existing SmartHire project.

Do not start a new project or recreate existing functionality.

## STEP 1: READ PROJECT MEMORY

Before making any changes, inspect and read:

1. `GEMINI.md`
2. `AGENTS.md`
3. `PROJECT_CONTEXT.md`
4. `docs/PROJECT_PROGRESS.md`
5. `docs/CURRENT_TASK.md`
6. `docs/DEVELOPMENT_ROADMAP.md`
7. `docs/DECISIONS.md`
8. Relevant module documentation.

If any file is missing, report it and establish it without inventing previous progress.

## STEP 2: INSPECT THE ACTUAL PROJECT

Inspect:

- Repository structure.
- Current Git branch.
- Git status.
- Recent commits.
- Existing frontend and backend implementation.
- Existing routes and components.
- Database schema and migrations.
- Existing tests.
- Current running application, if available.

Do not rely only on documentation. Verify the actual code.

## STEP 3: RESTORE PROJECT STATE

Identify and report:

1. What has already been implemented.
2. What is partially implemented.
3. What remains incomplete.
4. Current development milestone.
5. Last completed task.
6. Current active task.
7. Next recommended task.
8. Existing errors or blockers.
9. Important technical decisions.

Use the actual repository as the source of truth when documentation and code disagree.

## STEP 4: CONFIRM THE NEXT TASK

Recommend the next task according to:

- Development roadmap.
- Existing dependencies.
- Current project progress.
- Unresolved blockers.

Do not independently expand the scope.

If the current task is clear in `CURRENT_TASK.md`, resume it. If it is ambiguous or conflicting, ask me one concise clarification.

## STEP 5: IMPLEMENT IN SMALL MILESTONES

For the approved task:

1. Explain the implementation plan briefly.
2. Identify the files that need modification.
3. Implement the feature.
4. Run relevant tests.
5. Fix issues introduced by the changes.
6. Verify that existing functionality still works.
7. Avoid unrelated refactoring.

Keep the application runnable.

## STEP 6: UPDATE PERMANENT PROJECT MEMORY

At the end of the session, update:

`docs/PROJECT_PROGRESS.md`
- Completed work.
- Remaining work.
- Current milestone.
- Overall project status.

`docs/CURRENT_TASK.md`
- Current task status.
- Files changed.
- Outstanding issues.
- Exact next action.

`docs/CHANGELOG.md`
- Meaningful implementation changes.

`docs/DECISIONS.md`
- New architectural or product decisions, including their reasoning.

`docs/session-logs/`
- Create a new numbered session report.
- Summarize work performed, tests, results, blockers and next steps.

Update other documentation if the implementation changes its requirements or architecture.

## STEP 7: GIT SAFETY

Before finishing:

- Review `git diff`.
- Check for accidental secrets or environment files.
- Do not commit broken or untested work.
- Do not overwrite unrelated user changes.
- Suggest a meaningful Git commit message.
- Push only when authorized and appropriate.

## FINAL RESPONSE

At the end, provide:

1. What was completed.
2. Files created or modified.
3. Tests performed and their results.
4. Current project status.
5. Remaining issues.
6. Exact next task.
7. Suggested Git commit message.

IMPORTANT:

The repository documentation is the permanent memory of SmartHire.

Every new conversation must be able to recover project state without depending on previous conversation history.

Never claim a feature is complete unless you have verified its implementation.



# SMART HIRE — SAVE SESSION AND UPDATE PROJECT MEMORY

I am finishing this development session.

Do not start another feature.

Your responsibility is to preserve the exact current state of the project so I can resume development in a completely new conversation.

Perform the following:

1. Review all changes made during this session.
2. Verify which features are actually completed.
3. Identify incomplete implementations and known bugs.
4. Run the relevant tests and report their actual results.
5. Update `docs/PROJECT_PROGRESS.md`.
6. Update `docs/CURRENT_TASK.md`.
7. Update `docs/CHANGELOG.md`.
8. Update `docs/DECISIONS.md` if any decisions were made.
9. Create a numbered session report in `docs/session-logs/`.
10. Update relevant technical documentation.
11. Record the exact next task and the files likely to be involved.
12. Review Git status and suggest an appropriate commit message.

The CURRENT_TASK.md file must contain:

- Last completed milestone.
- Current task.
- Current task status.
- Completed subtasks.
- Incomplete subtasks.
- Files modified.
- Tests performed.
- Known issues.
- Exact next action.
- Relevant dependencies.

Do not mark incomplete work as completed.

Do not delete or overwrite previous session logs.

Do not commit or push without my authorization.

Finally, show me a concise development handover report so I know exactly where to continue next time.


# SMART HIRE — INITIALIZE PERMANENT PROJECT MEMORY

Set up a permanent project memory and development tracking system inside the existing SmartHire repository.

First inspect the repository and all existing project documentation.

Do not delete or overwrite useful existing content.

Create or update:

1. `PROJECT_CONTEXT.md`
2. `GEMINI.md`
3. `AGENTS.md`
4. `docs/PROJECT_PROGRESS.md`
5. `docs/CURRENT_TASK.md`
6. `docs/DEVELOPMENT_ROADMAP.md`
7. `docs/DECISIONS.md`
8. `docs/CHANGELOG.md`
9. `docs/session-logs/`

Requirements:

PROJECT_CONTEXT.md:
Complete product vision, brand identity, tagline, technology stack, modules, architecture, security, AI provider strategy and zero-budget requirements.

GEMINI.md:
Permanent Antigravity instructions. Require the agent to read project memory, inspect code, work incrementally and update project documentation.

AGENTS.md:
Shared coding standards and project instructions for compatible development agents.

PROJECT_PROGRESS.md:
Maintain a verified summary of completed features, partially completed features, remaining work and current milestone.

CURRENT_TASK.md:
Maintain the exact active task, status, implementation details, tests, blockers and next action.

DEVELOPMENT_ROADMAP.md:
Maintain phased development milestones and dependencies.

DECISIONS.md:
Record important product and architectural decisions with dates, reasoning and consequences.

CHANGELOG.md:
Maintain a chronological record of meaningful changes.

SESSION LOGS:
Create sequential session reports without overwriting older reports.

IMPORTANT RULES:

- Never fabricate progress.
- Verify code before marking features complete.
- Never recreate existing functionality unnecessarily.
- Keep project documentation synchronized with code.
- Preserve existing decisions unless explicitly changed.
- Record new decisions.
- Do not introduce paid services without approval.
- Keep the application runnable.
- Make the system compatible with both Antigravity and OpenCode.

After initialization, report which files were created or updated and how the project will resume development in future conversations.

Do not start implementing application features until this memory setup is complete.


pnpm.cmd --dir frontend dev

backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload --port 8000