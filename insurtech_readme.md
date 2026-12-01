# InsurTech: Automated Claim Processor

A Python Object-Oriented Programming (OOP) backend application for an insurance company to manage customer claims, dynamically compute policy payouts, handle denied claim appeals, and export financial reports.

Developed for **Object-Oriented Programming (BS FinTech)** at **FAST-NUCES**.

---

## Features & OOP Architecture

| Principle | Implementation in InsurTech |
| :--- | :--- |
| **Abstraction & Inheritance** | `Claim` is an abstract base class (`ABC`) declaring `calculate_payout()`. `HealthClaim`, `AutoClaim`, and `PropertyClaim` inherit from it with distinct deductible and coverage rules. |
| **Polymorphism** | The core engine calls `calculate_payout()` dynamically on any claim object without checking its concrete type. |
| **Encapsulation** | Claim IDs, customer names, amounts, and statuses are stored as private attributes (`__`) accessed via validated getters and setters. |
| **Custom Exceptions** | `InvalidClaimAmountError` and `PolicyExpiredException` catch invalid inputs and expired policies gracefully without crashing the system. |

### Payout Rules
* **HealthClaim:** 80% coverage after a $200 flat deductible.
* **AutoClaim:** 90% coverage after a $500 flat deductible.
* **PropertyClaim:** 85% coverage after a $1,000 flat deductible.

---

## Data Structures, Algorithms & Persistence

| Component | Structure / Algorithm | Purpose |
| :--- | :--- | :--- |
| **Pending Claims** | FIFO Queue (`ClaimQueue`) | Processes incoming claims in strict arrival order for fairness. |
| **Appeals** | LIFO Stack (`AppealStack`) | Allows admins to review the most recently denied claim appeals first. |
| **Claim History** | Singly Linked List (`ClaimHistoryList`) | Append-only record storing lifetime customer claim interactions. |
| **Ranking** | Bubble Sort (`bubble_sort_by_payout`) | Ranks pending claims from highest to lowest payout without altering the FIFO queue. |
| **Lookup** | Binary Search (`binary_search_by_id`) | Quickly locates a specific claim in history by its unique numeric ID. |
| **Persistence** | JSON & CSV | Saves approved claims to `data/claims.json` and exports monthly reports to `data/reports.csv`. |

---

## Project Structure

```text
InsurTech-Claim-Processor/
├── core/
│   ├── data_structures.py      # FIFO Queue, LIFO Stack, Singly Linked List
│   └── processing_engine.py    # Bubble Sort, Binary Search, JSON/CSV handlers
├── data/
│   ├── claims.json             # Saved approved claims
│   └── reports.csv             # Exported monthly financial report
├── models/
│   ├── claim.py                # Claim ABC and Health/Auto/Property subclasses
│   └── exceptions.py           # InvalidClaimAmountError, PolicyExpiredException
├── main.py                     # Menu-driven CLI entry point
└── README.md
```

---

## How to Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com/suhainailyaskhann/InsurTech-Claim-Processor.git
   cd InsurTech-Claim-Processor
   ```

2. **Run the application** (requires Python 3.8+, no external packages needed):
   ```bash
   python main.py
   ```

3. **Use the interactive menu:**
   * `1` — Submit New Claim (Enqueue)
   * `2` — Process Next Pending Claim (Dequeue → Approve or Push to Appeals Stack)
   * `3` — Review Latest Appeal (Pop Stack)
   * `4` — Rank Pending Claims by Payout (Bubble Sort)
   * `5` — Search Claim History by ID (Binary Search)
   * `6` — Save Approved Claims (JSON) & Export Report (CSV)
   * `7` — Exit

---

## Team & Work Breakdown

| Member | Roll No. | Responsibilities |
| :--- | :--- | :--- |
| **Suhaina Ilyas Khan** | 25K-5743 | Abstract base classes, polymorphism, Singly Linked List, Binary Search, JSON & CSV file handling. |
| **Umm e Imaan** | 25K-5611 | FIFO Queue, LIFO Stack, Bubble Sort algorithm, custom exception handling. |
| **Ashka** | 25K-5608 | Encapsulated OOP attributes & validation, CLI user menu interface, final report documentation. |