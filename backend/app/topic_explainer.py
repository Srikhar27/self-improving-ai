import re
from typing import List, Optional, Tuple

from app.config import settings
from app.models import Message


_TOPIC_ENTRIES: List[Tuple[Tuple[str, ...], str, str]] = [
    (
        ("window function", "row_number", "dense_rank", "rank(", "lag(", "lead("),
        "SQL Window Functions (`ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`/`LEAD`)",
        (
            "- **What they do**: Calculate a value across a related set of rows (`OVER (PARTITION BY ... ORDER BY ...)`) **without collapsing** rows like `GROUP BY` does.\n"
            "- **Key Ranking Difference**: For values `[100, 100, 90]`, `ROW_NUMBER` gives `1, 2, 3`; `RANK` gives `1, 1, 3` (skips 2); `DENSE_RANK` gives `1, 1, 2` (no gaps).\n"
            "- **Example**:\n"
            "  `SELECT name, dept, salary, DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS rnk FROM employees;`"
        ),
    ),
    (
        ("join", "inner join", "left join", "right join", "full join"),
        "SQL Joins (`INNER`, `LEFT`, `RIGHT`, `FULL`)",
        (
            "- **`INNER JOIN`**: Returns only rows where the key matches in **both** tables.\n"
            "- **`LEFT JOIN`**: Returns **all** rows from the left table, plus matching rows from the right (or `NULL` if no match).\n"
            "- **`RIGHT JOIN` / `FULL OUTER JOIN`**: Keeps all right-table rows, or all rows from both tables.\n"
            "- **Interview Tip**: Use `LEFT JOIN ... WHERE right.id IS NULL` to find unmatched records (e.g., customers with zero orders)."
        ),
    ),
    (
        ("where vs having", "having", "group by"),
        "SQL `WHERE` vs. `HAVING`",
        (
            "- **`WHERE`**: Filters **individual rows** *before* `GROUP BY` aggregation (cannot use `SUM()`/`COUNT()` here).\n"
            "- **`HAVING`**: Filters **grouped aggregates** *after* `GROUP BY` runs.\n"
            "- **Example**: `SELECT dept, COUNT(*) FROM emp WHERE active = 1 GROUP BY dept HAVING COUNT(*) > 5;`"
        ),
    ),
    (
        ("n+1", "b-tree", "database index", "indexes", "query optimization"),
        "SQL Optimization: B-Tree Indexes & the N+1 Problem",
        (
            "- **B-Tree Index**: Keeps sorted pointers so `WHERE`, `JOIN`, and `ORDER BY` run in `O(log N)` instead of a full `O(N)` table scan. Trade-off: extra storage and slightly slower writes (`INSERT`/`UPDATE`/`DELETE`).\n"
            "- **N+1 Query Problem**: Running 1 query for N parent rows, then N separate queries in a loop for child rows. Fix with SQL `JOIN`s or ORM eager loading (`joinedload` / `selectinload`)."
        ),
    ),
    (
        ("normalization", "star schema", "fact table", "dimension table", "denormalization"),
        "Data Modeling: Normalization vs. Star Schema",
        (
            "- **Normalization (3NF)**: Splits data into linked tables to eliminate duplicate data and update anomalies (best for OLTP/transactional databases).\n"
            "- **Star Schema**: Centers a **Fact Table** (measurable events like `sales_amount`) surrounded by **Dimension Tables** (`dim_customer`, `dim_date`, `dim_product`) for fast BI reporting in Power BI/Tableau."
        ),
    ),
    (
        ("acid", "transaction", "isolation"),
        "ACID Transactions & Database Consistency",
        (
            "- **Atomicity**: All operations in a transaction succeed together or roll back completely.\n"
            "- **Consistency**: Database rules/constraints remain valid before and after.\n"
            "- **Isolation**: Concurrent transactions don't corrupt each other (Dirty Read, Non-Repeatable Read, Phantom Read).\n"
            "- **Durability**: Once committed, data survives crashes or restarts."
        ),
    ),
    (
        ("power bi", "dax", "tableau", "pivot table", "xlookup", "vlookup"),
        "BI & Analytics Tools (Power BI, DAX, Tableau & Excel)",
        (
            "- **Power BI / Tableau**: Connect clean tables in a Star Schema, define calculated **Measures** (DAX like `CALCULATE`, `SUMX`) rather than heavy calculated columns, and keep dashboards focused on 3-5 clear KPIs.\n"
            "- **Excel**: Use Pivot Tables for fast multi-dimensional summaries and `XLOOKUP` (or `INDEX-MATCH`) instead of fragile `VLOOKUP` column-index formulas."
        ),
    ),
    (
        ("a/b test", "ab test", "p-value", "hypothesis", "statistical significance"),
        "A/B Testing & Hypothesis Testing",
        (
            "- **Goal**: Measure whether a change (Variant B) truly outperforms Control (Variant A) beyond random chance.\n"
            "- **Key Terms**: **Null Hypothesis (`H0`)** assumes no difference; **p-value** is the probability of seeing the observed difference if `H0` were true (typically reject `H0` if `p < 0.05`).\n"
            "- **Pitfalls**: Stopping the test early (*peeking*), small sample size, or ignoring practical significance (business impact)."
        ),
    ),
    (
        ("jwt", "session", "oauth", "authentication", "authorization"),
        "Authentication: JWT vs. Sessions & OAuth2",
        (
            "- **Session Auth**: Server stores session state (e.g., in Redis) and sends an `HttpOnly` cookie (`session_id`). Easy to revoke immediately on logout.\n"
            "- **JWT (JSON Web Token)**: Signed stateless token (`header.payload.signature`) sent via `Authorization: Bearer <token>`. Great for APIs/microservices, paired with short expiry + refresh tokens.\n"
            "- **Authentication vs. Authorization**: AuthN verifies *who you are*; AuthZ checks *what you are allowed to access*."
        ),
    ),
    (
        ("redis", "cache", "caching", "cache-aside"),
        "Caching with Redis & Invalidation Strategies",
        (
            "- **Cache-Aside Pattern**: App checks Redis -> on miss, reads DB -> writes result to Redis with a **TTL** (Time-To-Live).\n"
            "- **Why Redis**: Stores hot data in memory for sub-millisecond reads, reducing database load.\n"
            "- **Preventing Stale Data**: Use short TTLs and explicitly delete/update the cache key whenever the record changes."
        ),
    ),
    (
        ("rest", "idempot", "http", "status code", "api"),
        "REST APIs, HTTP Methods & Idempotency",
        (
            "- **Idempotency**: Calling the same request multiple times leaves the server in the same state (`GET`, `PUT`, `DELETE` are idempotent; `POST` creates a new resource each time unless guarded by an `Idempotency-Key`).\n"
            "- **`PUT` vs. `PATCH`**: `PUT` replaces the entire resource; `PATCH` updates specific fields.\n"
            "- **Status Codes**: `200 OK`, `201 Created`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `429 Too Many Requests`, `500 Server Error`."
        ),
    ),
    (
        ("docker", "container", "kubernetes"),
        "Containers: Docker & Kubernetes",
        (
            "- **Docker**: Packages your app, runtime, and dependencies into a portable image (`Dockerfile`) so it runs identically everywhere.\n"
            "- **Docker Compose**: Runs multi-service stacks locally (e.g., FastAPI + PostgreSQL + Redis).\n"
            "- **Kubernetes**: Orchestrates containers across servers with auto-scaling, health probes (Readiness/Liveness), and zero-downtime rolling updates."
        ),
    ),
    (
        ("async", "multithreading", "multiprocessing", "concurrency", "event loop"),
        "Concurrency: Async I/O vs. Multithreading vs. Multiprocessing",
        (
            "- **Async I/O (`async/await`)**: Single-threaded cooperative multitasking—ideal for **I/O-bound** work (APIs, DB queries, network calls).\n"
            "- **Multithreading**: Multiple threads sharing memory—good for blocking I/O, though Python's GIL limits CPU parallelism.\n"
            "- **Multiprocessing**: Separate OS processes with their own memory—best for **CPU-bound** tasks (ML, image/video processing)."
        ),
    ),
    (
        ("oop", "object oriented", "polymorphism", "inheritance", "encapsulation", "abstraction"),
        "Object-Oriented Programming (The 4 Pillars)",
        (
            "- **Encapsulation**: Bundling data and methods together while hiding internal state behind clean interfaces.\n"
            "- **Abstraction**: Exposing *what* an object does without forcing callers to know *how* it's implemented.\n"
            "- **Inheritance**: Reusing/extending behavior from a base class (`Animal -> Dog`).\n"
            "- **Polymorphism**: Different classes responding to the same method/interface in their own way."
        ),
    ),
    (
        ("decorator", "generator", "list vs tuple", "python"),
        "Core Python Concepts (`list` vs `tuple`, Decorators, Generators)",
        (
            "- **`list` vs. `tuple`**: Lists are mutable (`append`, slower, larger memory); tuples are immutable (hashable if elements are hashable, safer for fixed records).\n"
            "- **Decorators (`@wrapper`)**: Functions that wrap another function to add cross-cutting behavior (auth checks, logging, caching) without modifying its body.\n"
            "- **Generators (`yield`)**: Produce items lazily one-by-one, saving memory on huge streams or files."
        ),
    ),
    (
        ("react", "virtual dom", "useeffect", "usestate", "hooks"),
        "React Fundamentals (Virtual DOM & Hooks)",
        (
            "- **Virtual DOM & `key`**: React diffs an in-memory UI tree against the previous render and updates only changed DOM nodes; stable `key` props tell React which list item moved or changed.\n"
            "- **`useState` vs. `useEffect`**: `useState` stores component state that triggers re-renders; `useEffect` syncs side effects (API calls, timers, subscriptions) and returns a cleanup function."
        ),
    ),
    (
        ("rag", "faiss", "embedding", "cosine similarity", "vector"),
        "Embeddings, Cosine Similarity & FAISS RAG Pipelines",
        (
            "- **Embeddings**: Dense numeric vectors (e.g., 384-d from `all-MiniLM-L6-v2`) capturing semantic meaning so similar ideas sit close together.\n"
            "- **Cosine Similarity**: Measures the angle between L2-normalized vectors (`1.0` = identical meaning, `0.0` = unrelated)—implemented fast in FAISS with `IndexFlatIP`.\n"
            "- **RAG**: Embeds the user's question -> retrieves top matching context -> feeds it to the LLM so answers stay grounded and personalized."
        ),
    ),
    (
        ("overfitting", "bias-variance", "regularization", "precision", "recall", "f1", "roc"),
        "ML Fundamentals: Bias-Variance, Regularization & Metrics",
        (
            "- **Overfitting (High Variance)**: Model memorizes training noise and fails on unseen test data. Fix with more data, regularization (`L1`/`L2`), dropout, or simpler models.\n"
            "- **Precision vs. Recall**: **Precision** = of predicted positives, how many are truly positive; **Recall** = of actual positives, how many did we catch (`F1` balances both)."
        ),
    ),
    (
        ("agile", "scrum", "waterfall", "kanban", "rice"),
        "Agile / Scrum vs. Waterfall & Prioritization",
        (
            "- **Agile / Scrum**: Iterative 1-2 week sprints with continuous user feedback, daily standups, and retrospectives—best when requirements evolve.\n"
            "- **Waterfall**: Sequential phases (Requirements -> Design -> Build -> Test)—best for fixed-scope, heavily regulated work.\n"
            "- **RICE Prioritization**: Score features by `(Reach * Impact * Confidence) / Effort`."
        ),
    ),
    (
        ("dcf", "wacc", "working capital", "balance sheet", "cash flow", "income statement"),
        "Finance Foundations: 3 Statements, DCF & Working Capital",
        (
            "- **3 Financial Statements**: **Income Statement** (revenue - expenses = net income), **Balance Sheet** (Assets = Liabilities + Equity), **Cash Flow Statement** (Operating, Investing, Financing cash).\n"
            "- **DCF Valuation**: Project future Free Cash Flows and discount them back to Present Value using **WACC**.\n"
            "- **Working Capital**: `Current Assets - Current Liabilities` (short-term operational liquidity)."
        ),
    ),
    (
        ("vision", "cnn", "yolo", "opencv", "transfer learning", "nms"),
        "Computer Vision Pipelines (CNNs, YOLO, Transfer Learning & NMS)",
        (
            "- **Pipeline**: Preprocess/augment images -> extract features via CNN/ViT backbone -> decode bounding boxes or masks.\n"
            "- **Transfer Learning**: Start from pretrained weights (ImageNet/COCO) and fine-tune on your domain dataset so you need far fewer labels.\n"
            "- **NMS (Non-Maximum Suppression)**: Removes duplicate overlapping bounding boxes around the same object."
        ),
    ),
]


def _extract_referenced_question(q: str, recent_messages: List[Message]) -> Optional[str]:
    """Check if user asked to explain a numbered question from the previous AI message (e.g. 'explain #2' or 'question 3')."""
    m = re.search(r"(?:#|question|point|number|no\.?)\s*(\d{1,2})\b", q, re.IGNORECASE)
    if not m:
        ordinals = {"first": 1, "1st": 1, "second": 2, "2nd": 2, "third": 3, "3rd": 3, "fourth": 4, "4th": 4, "fifth": 5, "5th": 5}
        for word, num in ordinals.items():
            if word in q:
                target_num = num
                break
        else:
            return None
    else:
        target_num = int(m.group(1))

    last_assistant = next((msg for msg in reversed(recent_messages) if msg.role == "assistant"), None)
    if not last_assistant:
        return None

    content = last_assistant.content
    q_section_idx = content.lower().find("interview questions")
    if q_section_idx != -1:
        content = content[q_section_idx:]

    item_match = re.search(
        rf"(?:^|\n)\s*{target_num}\.\s+([^\n]+(?:\n(?!\s*\d+\.\s)[^\n]+)*)",
        content,
    )
    if not item_match:
        return None
    return item_match.group(1).strip()


def _extract_topic_phrase(user_message: str) -> str:
    cleaned = user_message.strip()
    patterns = (
        r"(?i)^(?:can you |please )?(?:explain(?:\s+to)?(?:\s+me)?(?:\s+about)?|teach(?:\s+me)?(?:\s+about)?|what\s+is|what\s+are|how\s+does|how\s+do|tell\s+me\s+about)\s+(.+)$",
    )
    for pat in patterns:
        m = re.match(pat, cleaned)
        if m:
            topic = m.group(1).strip(" ?!.")
            topic = re.sub(r"(?i)^(?:the\s+topic(?:\s+of)?|topic\s+of|about)\s+", "", topic).strip()
            if topic:
                return topic
    return cleaned.strip(" ?!.")


def explain_topic_response(
    user_message: str,
    recent_messages: List[Message],
    name: Optional[str] = None,
    tailored_note: str = "",
) -> str:
    """Explain a referenced interview question, a known technical/non-tech topic, or any named topic."""
    q = user_message.lower().strip()
    who = f", **{name}**" if name else ""

    # 1. Check if user is asking to explain a specific numbered question from the previous AI reply
    referenced = _extract_referenced_question(q, recent_messages)
    search_text = f"{q} {referenced.lower()}" if referenced else q

    # 2. Match against curated topic knowledge base
    for keywords, title, body in _TOPIC_ENTRIES:
        if any(kw in search_text for kw in keywords):
            header = f"### {title}{who}"
            if referenced:
                header = f"### Explanation for Question: {referenced.splitlines()[0]}\n**Topic: {title}**"
            return f"{header}\n\n{body}{tailored_note}"

    # 3. If user referenced a numbered item we don't have a fixed entry for, break down that exact item
    if referenced:
        return (
            f"### Explanation for: {referenced.splitlines()[0]}{who}\n\n"
            "- **What the interviewer is testing**: Clear definition of the concept, why it matters in real work, and one concrete example from your experience.\n"
            "- **How to structure your answer**:\n"
            "  1. **Direct Definition** (1-2 sentences in plain language).\n"
            "  2. **Practical Example** (describe a real scenario, query, or project where you applied it).\n"
            "  3. **Trade-off / Edge Case** (mention one limitation or best practice)."
            f"{tailored_note}"
        )

    # 4. General topic extraction fallback
    topic = _extract_topic_phrase(user_message)
    api_tip = (
        "Your configured OpenAI request fell back to local mode (for example, due to API quota/billing limits)."
        if settings.has_openai_key
        else "Add an `OPENAI_API_KEY` (or free Groq/OpenRouter key via `OPENAI_BASE_URL`) in `backend/.env` for deep LLM explanations on any arbitrary topic."
    )
    return (
        f"### Explaining: {topic}{who}\n\n"
        f"- **Core Idea**: Understand what problem **{topic}** solves, its main inputs/components, and where it is used in practice.\n"
        f"- **How to Study It Quickly**:\n"
        f"  1. Learn the 1-minute definition and why teams use **{topic}**.\n"
        f"  2. Walk through one small real-world example or hands-on mini-exercise.\n"
        f"  3. Note common mistakes, trade-offs, and how it connects to your target role.\n"
        f"- **Note**: {api_tip}"
        f"{tailored_note}"
    )
