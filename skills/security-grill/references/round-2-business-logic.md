# Round 2: Business logic and race conditions

Run this right after Round 1: it builds on who can do what. These flaws live in the design, not in a dangerous function call, so scanners rarely find them and the interview matters most here. Start by listing the app's **money and value flows** (payments, balances, credits, refunds, transfers, coupons, rewards, inventory, quotas, subscriptions), then probe each.

Each class lists what to check, the proof that settles it, and a damage starter. The damage starter is a prompt, not the alert: rewrite it for this app's actual flows, data and users.

## Business logic abuse
**Critical-impact class when the flow moves money, credit, inventory or access.**
- **Check:** Can amounts, quantities or prices be negative, zero, fractional or huge? Is the price taken from the client or recalculated on the server? Can a multi-step flow (checkout, onboarding, KYC, approval) be skipped by calling a later step directly? Can coupons, referrals, trials or rewards be reused, stacked, or claimed by self-referral? Can a user act on something after it's cancelled, refunded or expired? Are limits (per-day, per-user, per-plan) enforced on the server?
- **Proof:** The server-side checks for each value flow, quoted; dev tests sending a negative amount, a client-set price, a skipped step, and a reused coupon, each rejected.
- **Damage:** Free goods, negative-price refunds that pay the attacker, money created from nothing, or paid features without paying.
- **Bad fix:** Validating in the UI only, or blocking negative numbers while a client-supplied price or a skipped step still works.

## Race conditions
**Critical-impact class when the flow moves money, credit or inventory.**
- **Check:** What happens when the same request arrives twice at once: two withdrawals from one balance, two redemptions of one coupon, two purchases of the last item, a double-submitted payment? Are balance and stock updates atomic (a single conditional `UPDATE … WHERE balance >= amount`, row locks, or serializable transactions)? Do payment and webhook handlers use idempotency keys? Is any check done in one query and the write in another ("check-then-act")?
- **Proof:** The transaction, lock or conditional-update code for each value flow; a dev test that fires parallel requests (e.g. 20 concurrent withdrawals against a balance that allows one) and shows exactly one succeeds.
- **Damage:** Spending the same balance many times, overdrawn accounts, coupons redeemed hundreds of times, overselling stock: direct financial loss that's hard to claw back.
- **Bad fix:** Checking the balance in application code before writing it, which still races, or adding a mutex that works on one server but not across several instances.
