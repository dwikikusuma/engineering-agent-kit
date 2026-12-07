# Model Allocation Policy

Learning Mode is the default for practicing agentic engineering within a ChatGPT Plus usage budget. Use Standard speed.

## Learning Mode defaults

| Agent | Model | Reasoning |
|---|---|---|
| Lead / Orchestrator | gpt-6.2-sol | medium |
| Product Analyst | gpt-6.2-sol | high |
| Solution Architect | gpt-6.2-sol | high |
| UI/UX Designer | gpt-6.2-sol | medium |
| Backend Engineer | gpt-6.2-sol | medium |
| Database Engineer | gpt-6.2-sol | high |
| Frontend Engineer | gpt-6.2-sol | medium |
| DevOps Engineer | gpt-6.2-sol | medium |
| QA Engineer | gpt-6.2-sol | medium |
| Code Reviewer | gpt-6.2-sol | medium |
| Security Reviewer | gpt-6.2-sol | high |
| UI Visual Reviewer | gpt-6.1-terra | medium |
| Codebase Explorer | gpt-6-luna | low |
| Documentation Assistant | gpt-6-luna | low |

## Operating policy

- Prefer sequential execution. Use parallel execution when independent tasks can deliver a clear benefit, such as reducing turnaround time.
- Use subagents only when a task requires specialization or independent execution.
- Increase reasoning effort when the complexity of the task warrants it.
- Astra is an optional escalation model. Obtain human approval before selecting it.
- Leave automatic model fallback out of Learning Mode for now. If a requested model is unavailable, report it to the human.
- Verify model availability in the active account and environment. Check the effective model, reasoning effort, and speed on an actual run where the runtime exposes them. Record any settings that cannot be confirmed.
- Model switching does not necessarily reset shared usage limits. Plan work around the limits reported by the runtime.
