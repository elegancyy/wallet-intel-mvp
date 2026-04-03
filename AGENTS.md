# AGENTS.md

## Project goal
Build a crypto wallet intelligence MVP for research and paper trading only.

## Hard rules
- Never implement real trade execution.
- Keep all trading in paper-trading or simulation mode.
- Keep architecture modular and MVP-sized.
- Prefer simple, readable code over clever abstractions.
- Do not add infrastructure like Redis, Celery, Kafka, or microservices unless explicitly requested.
- Mark all mocked logic clearly with TODO or MOCK labels.
- Update README when setup or commands change.
- Add or update tests for any backend feature change.
- Keep API response shapes consistent.
- Avoid fake claims about strategy profitability.

## Build priorities
1. backend correctness
2. testability
3. local Docker usability
4. replace mocks with real data gradually
5. improve UI last
