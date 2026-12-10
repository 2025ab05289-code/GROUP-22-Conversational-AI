# Phase I use cases

| ID | Scenario / sample input | Expected behavior | Success criterion |
|---|---|---|---|
| UC1 | `salary 80000` | Store monthly income and ask for an expense | Income stored as 80,000 |
| UC2 | `rent` | Ask for missing rent amount | Pending field becomes `expense:rent` |
| UC3 | `15000` after UC2 | Store rent amount using dialogue context | Rent stored as 15,000 |
| UC4 | `food 8000` | Store food expense and recalculate | Total expenses include food and rent |
| UC5 | `change rent to 18000` | Replace earlier rent value | Rent becomes 18,000, not an additional line |
| UC6 | `show summary` | Report income, expenses, remaining amount and savings rate | Summary uses current session values |
| UC7 | `salary -5000` | Reject invalid negative income | State remains unchanged |
