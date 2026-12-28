# ChatGPT Controller: verified status

Last checked: 2026-12-28
Owner requirement: the Controller must continue after **every ChatGPT work session**, not once per day. The owner normally checks progress once per day. No manual `V` should be required.

## Required behaviour
1. Receive the actual completed output from the Studio work session.
2. Check claims against GitHub, Cloudflare, platform and artifact evidence.
3. Update the persistent handoff and progress ledger.
4. Choose and send the next Studio task to the same working assistant.
5. Receive and verify the next real response, then repeat.
6. Stop only for a genuine owner-only action (identity, legal/tax, account approval, payment, contract, or irreversible decision). Continue independent safe work.

## Verified available components
- GitHub repository: `kastetealeksevs-web/gatisjonaks-studio-bots`.
- Cloudflare Worker: `gatisjonaks-studio-telegram`. It is event-driven and has a six-hour scheduled check; its current logic is not a ChatGPT conversation controller.
- ChatGPT automation `Studio Operator in This Chat` (ID `6b32a332d02081918fffc5e6a918709f`) is an existing-chat **daily scheduled task**, not a per-session trigger. It has no recorded run at the last inspected state.
- ChatGPT automation `Autonomous Studio Operator` (ID `6b2fc69fcef88191825dce1d9d0c7a6d`) is paused and runs in a new chat.
- Browser connector exposes only read-only tab listing and page-context reading. It cannot send a message into ChatGPT or capture a completed ChatGPT turn.
- The available Automations create/update interface accepts calendar schedules. No per-assistant-turn completion trigger is exposed in the connected tools.
- Automations has a `notify_parent` action for a child task to notify/wake its parent thread. This is a one-way notification path, not a complete per-session request/response loop by itself.

## Result
**BLOCKED: not installed or end-to-end verified.** Do not describe the Controller as complete, autonomous, or running.

The connected tools do not expose a supported way to inject a task into the user's existing ChatGPT conversation after every assistant turn and retrieve that conversation's actual reply. Browser automation cannot be used to bypass this limitation.

## Possible supported architecture, but not the same ChatGPT app conversation
OpenAI's Agents API supports persistent sessions and completion webhooks. A separate Studio agent could be built around an API session, with a webhook-driven controller that stores every completed response and queues the next task. This would be a separate API agent, **not a controller of the user's existing ChatGPT app conversation**. It requires an OpenAI API project/key and API usage budget. Do not enable or spend money without the owner's explicit approval. Official references:
- https://developers.openai.com/api/docs/guides/agents-api/sessions
- https://developers.openai.com/api/docs/guides/webhooks
- https://developers.openai.com/api/docs/guides/conversation-state

## Existing scheduled fallback
The existing daily `Studio Operator in This Chat` remains the only verified same-chat scheduled mechanism. Its daily cadence does not meet the owner's per-session requirement. Do not silently call it the finished Controller or change the cadence to frequent polling and claim equivalence.

## End-to-end acceptance test
The Controller is only VERIFIED_DONE after all of these pass:
- A harmless task is sent automatically to the intended assistant after a work session ends.
- The Controller receives the actual assistant response, not a guessed status or a copy of the task.
- It stores the response and evidence in the persistent handoff.
- It selects and sends a second harmless task without owner input.
- The second actual response is received and stored.
- Duplicate delivery/retries do not duplicate tasks or writes.
- The owner can inspect the status from one daily check.
