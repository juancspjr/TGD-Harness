# opencode-go local proxy

Configuration-only DSH bundle that inserts a pi-ai provider row:

- route: `opencode-go-local`
- display name: `opencode-go (local proxy)`
- protocol: `openai-completions`
- base URL: `http://localhost:20128/v1`
- model: `subq-savant-1.4-free`
- credential reference: `OPENCODE_GO_API_KEY` (name only; no secret is stored in this package)

The existing `opencode-go` route and the default model are left untouched.
