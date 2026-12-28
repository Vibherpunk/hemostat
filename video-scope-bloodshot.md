# Hemostat + Circulation — Bloodshot video scope

## Who this is for
Business owners and managers. People who pay bills, approve work, answer to customers, and worry about mistakes. Not programmers. No code on screen.

Use words a busy owner would use at work. If a word needs explaining, cut it or explain it with an example.

## Idea
**AI should ask before it spends your money.**

Show one job from start to finish. AI prepares a vendor payment. It stops before paying. The owner approves. The payment goes out once. The owner gets a receipt showing who approved it and what happened.

Hemostat is the stop point. Circulation is the map that shows each step before the work starts.

## Length
60 to 75 seconds. Also make a 30-second cut. Make wide and tall versions from the same Bloodshot program.

## Voiceover script (about 70 seconds)
1. “Say AI is helping run your business.”
2. “It can prepare a vendor payment, send a customer notice, update a record, or send a robot to do a job.”
3. “That help is useful. It is also where mistakes get expensive.”
4. “You do not want the same bill paid twice. You do not want a notice sent before you approve it.”
5. “Hemostat stops the work at the risky step. Nothing goes out until the right person says yes.”
6. “Circulation shows the plan first. You can see each step, who approves it, and what happens if something fails.”
7. “If the computer crashes halfway through, the work picks up where it left off. It does not pay the bill again.”
8. “When the job ends, you get a receipt. It shows what was done, who approved it, and what was skipped.”
9. “Hemostat and Circulation. AI does the legwork. You keep the final say.”

## Storyboard
| Time | Scene | What the viewer sees | Words on screen |
|---|---|---|---|
| 0–8s | A normal workday | An office screen shows three jobs ready to go: “Pay vendor,” “Send customer notice,” “Send robot to clean lobby.” | AI can help run the work |
| 8–18s | The worry | The vendor payment appears twice. The customer notice is marked “sent” with no approval shown. The robot job has no person listed as approving it. | Paid twice? Sent too soon? Who said yes? |
| 18–30s | The stop point | A simple clamp closes on the payment line. The payment waits. A manager taps “Approve.” Only that one payment moves forward. | Hemostat stops risky work until you approve it |
| 30–42s | The plan | A clear map appears: “Check bill → Manager approves → Pay vendor → Receipt.” A side path says, “If the bill does not match, notify manager.” | Circulation shows the plan before work starts |
| 42–54s | Crash and restart | The screen goes dark during the payment step, then comes back. The payment is marked “already sent.” No second payment appears. | Crash? It picks up without repeating the payment |
| 54–65s | Receipt | A receipt fills the screen: “Vendor paid once. Approved by Maria. Customer notice skipped. Robot job completed.” | You get a receipt for every job |
| 65–75s | Close | The clamp opens. The three jobs move through cleanly. Names appear. | Hemostat + Circulation. You keep the final say. |

## How Bloodshot builds it
- `main.blood` sets the timing and makes wide and tall versions.
- `scenes/workday.blood` shows the three jobs.
- `scenes/worry.blood` shows the duplicate payment and unapproved notice.
- `scenes/clamp.blood` shows the clamp stopping and releasing one step.
- `scenes/map.blood` draws the step-by-step plan from the same Circulation data used in the product demo.
- `scenes/crash.blood` shows the screen going dark and coming back.
- `scenes/receipt.blood` shows the receipt from the demo run.
- `audio.blood` times the voice, music, and clamp click.
- `brand.blood` holds colors, type, captions, and the name lockup.
- Settings: wide or tall, 70 or 30 seconds, captions on or off.

The map and receipt in the video come from the real demo data. The video is not a cartoon of a different product.

## Assets needed
- Hemostat and Circulation name lockup. Needs Adam approval.
- Circulation map data. Exists: `circulation-graph.svg`.
- Demo receipt values. Exists: `circulation-log.txt`.
- Voice: Adam voice or a hired neutral voice. Using Adam voice or likeness needs his approval first.
- Music and sound effects made in Bloodshot or licensed.
- Simple office and robot shapes made in Bloodshot. No client logos. No real customer data. No medical or surgical footage.

## Production steps
1. Adam approves the idea, names, and voice choice.
2. Build the first version with timing, map, receipt, and captions.
3. Render six still pictures: workday, worry, clamp, map, crash, receipt.
4. Adam approves the stills and voiceover words.
5. Render wide and tall versions, long and short cuts.
6. Check that rendering the same frame twice gives the same picture.
7. Check every claim against what the product can do today.
8. Deliver files. Do not publish or send without Adam approval.

## Claims guardrails
- Do not say the product is ready for live customer money, messages, or robots. Today it is a working prototype with a fake connector.
- Do not claim outside security review. There has not been one.
- The robot scene shows a possible job. It does not claim Hemostat controls robots today.
- Keep the clamp simple and clean. No blood, no surgery, no medical claims.
- Claims that match proof today: the demo stops for approval, resumes after a crash, does not repeat the fake payment, and produces a receipt. The test suite has 19 passing tests.

## Words to avoid on screen and in voiceover
Governed, audit, deterministic, hash-chain, workflow orchestration, agent-native, idempotency, blast radius, tenant, connector, runtime.

Say this instead:
- Governed → “You approve risky steps.”
- Audit → “You get a receipt.”
- Deterministic → “Same plan, same steps.”
- Idempotency → “It does not pay twice.”
- Workflow → “Job” or “plan,” unless the viewer already uses workflow at work.
- Agent → “AI helper” or just “AI.”

## Approval points for Adam
1. Idea and closing line.
2. Voice choice.
3. Name lockup picture.
4. Six storyboard stills.
5. Final video before any publish or send.
