# Phase I use cases

| ID | Conversational scenario / sample input | Expected behavior | Success criterion |
|---|---|---|---|
| UC1 | `I got paid 80k this month` | Detect income intent and normalize `80k` to 80,000 | Monthly income is stored as 80,000 |
| UC2 | `I went out for dinner yesterday and paid 650` | Detect expense, map dinner to food and extract amount | A 650 food transaction is stored |
| UC3 | `My groceries were around 8k` | Infer expense from amount + category context and normalize 8k | An 8,000 food transaction is stored |
| UC4 | `I spent on food` followed by `4500` | Ask for missing amount, then use pending category in the next turn | A 4,500 food transaction is stored |
| UC5 | `Actually, that dinner expense was 450, not 650` | Treat as correction and update the latest matching food transaction | The prior amount is replaced with 450, not duplicated |
| UC6 | `Where is most of my salary going?` | Recognize a spending-analysis question and return budget summary | Summary includes income, expenses and remaining balance |
| UC7 | `I want to save 1.5 lakh in 18 months` | Normalize target amount and calculate monthly contribution | Goal saved with ₹150,000 target and ₹8,333.33 monthly contribution |
| UC8 | `I spent -500 on dinner` | Reject negative amount through validation | No invalid transaction is stored |

These are representative test scenarios. Natural-language understanding is local and deterministic; the supported phrase and category vocabulary is finite and unfamiliar inputs can still require clarification.
