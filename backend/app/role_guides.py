import re
from typing import Dict, Optional


ROLE_GUIDES: Dict[str, Dict[str, str]] = {
    "data_analyst": {
        "title": "Data Analyst",
        "prep": (
            "1. **SQL & Data Querying**: Master `SELECT`, `JOIN`s, `GROUP BY`/`HAVING`, CTEs (`WITH`), subqueries, and window functions (`ROW_NUMBER`, `RANK`, `LAG`/`LEAD`).\n"
            "2. **Excel & Spreadsheets**: Pivot tables, `XLOOKUP`/`INDEX-MATCH`, conditional formulas (`SUMIFS`/`COUNTIFS`), and data cleaning.\n"
            "3. **BI & Visualization**: Build 2-3 clean dashboards in **Power BI** or **Tableau** showing KPIs, trends, and drill-downs.\n"
            "4. **Python & Statistics**: Data cleaning/EDA in **Pandas & NumPy**, descriptive stats, hypothesis testing (t-test, chi-square), and A/B test interpretation.\n"
            "5. **Business Case Studies**: Practice answering \"Why did metric X drop?\" with structured funnel and segment breakdowns."
        ),
        "skills": (
            "1. **Core Querying**: **SQL** (PostgreSQL / MySQL / BigQuery).\n"
            "2. **Spreadsheets & BI**: **Microsoft Excel**, **Power BI** (DAX basics) or **Tableau**.\n"
            "3. **Programming & Analysis**: **Python** (`pandas`, `numpy`, `matplotlib`/`seaborn`).\n"
            "4. **Statistics & Storytelling**: KPI definition, cohort/funnel analysis, A/B testing, and executive reporting."
        ),
        "questions": (
            "1. **SQL: Write a query to find the top 3 highest-earning employees per department.**\n"
            "   - *Answer*: Use a window function: `SELECT * FROM (SELECT name, dept, salary, DENSE_RANK() OVER (PARTITION BY dept ORDER BY salary DESC) r FROM emp) t WHERE r <= 3;`.\n"
            "2. **What is the difference between `WHERE` and `HAVING`, and `INNER JOIN` vs. `LEFT JOIN`?**\n"
            "   - *Answer*: `WHERE` filters individual rows before `GROUP BY`; `HAVING` filters grouped aggregates after `GROUP BY`. `INNER JOIN` keeps only matching rows; `LEFT JOIN` keeps all left rows plus matches (or `NULL`).\n"
            "3. **Explain `UNION` vs. `UNION ALL` and when each impacts performance.**\n"
            "   - *Answer*: `UNION` removes duplicates (slower due to sort/distinct); `UNION ALL` keeps all rows and is much faster when duplicates don't exist or don't matter.\n"
            "4. **How do you handle missing values, duplicates, and outliers in a messy dataset?**\n"
            "   - *Answer*: Inspect why they occur first—drop or impute missing values (median/mode/flag), deduplicate by primary key + timestamp (`ROW_NUMBER`), and cap or investigate outliers rather than blindly deleting.\n"
            "5. **Case Study: Daily active users dropped 15% this week — how do you investigate?**\n"
            "   - *Answer*: Verify tracking/ETL pipeline health first, then segment by platform (iOS/Android/Web), region, new vs. returning users, and recent releases.\n"
            "6. **Explain A/B testing: what are p-value, statistical significance, and Type I / Type II errors?**\n"
            "   - *Answer*: `p-value` is the probability of seeing the observed difference if the null hypothesis is true (`p < 0.05` = statistically significant). Type I is a false positive; Type II is a false negative.\n"
            "7. **How do you choose the right chart type (bar, line, scatter, box plot, funnel) for stakeholders?**\n"
            "   - *Answer*: Line for time trends, bar for category comparisons, scatter for correlation, box plot for distribution/outliers, and funnel for stage-by-stage drop-off.\n"
            "8. **In Excel/Power BI, when would you use `INDEX-MATCH` / `XLOOKUP` vs. Pivot Tables or DAX measures?**\n"
            "   - *Answer*: `XLOOKUP`/`INDEX-MATCH` pulls matching values row-by-row; Pivot Tables aggregate quickly; DAX measures compute dynamic KPIs responding to report filters.\n"
            "9. **What is data normalization vs. star schema modeling in BI dashboards?**\n"
            "   - *Answer*: Normalization (3NF) removes redundancy for transactional writes; Star Schema uses a central Fact table linked to Dimension tables for fast analytical queries.\n"
            "10. **Behavioral: Tell me about an insight you discovered that changed a decision or fixed a problem.**\n"
            "   - *Answer*: Structure with STAR—state the business metric, the SQL/BI analysis you ran, the exact root cause found, and the measurable improvement."
        ),
    },
    "data_science": {
        "title": "Data Scientist",
        "prep": (
            "1. **SQL & Python EDA**: Window functions, Pandas/NumPy manipulation, and feature engineering.\n"
            "2. **Statistics & Experimentation**: Probability distributions, hypothesis testing, confidence intervals, and A/B testing.\n"
            "3. **Machine Learning**: Linear/logistic regression, tree ensembles (XGBoost/LightGBM), cross-validation, and class-imbalance metrics.\n"
            "4. **Project Storytelling**: Explain business impact, baseline comparison, and error analysis."
        ),
        "skills": (
            "1. **Languages**: **Python** (`pandas`, `scikit-learn`, `scipy`) and **SQL**.\n"
            "2. **ML & Stats**: Regression, classification, clustering, feature selection, and experimentation.\n"
            "3. **Communication**: Translating model metrics into business decisions."
        ),
        "questions": (
            "1. **Precision vs. Recall vs. PR-AUC — which metric do you pick for imbalanced fraud detection?**\n"
            "   - *Answer*: Use Precision-Recall AUC and F1/Recall because ROC-AUC looks overly optimistic when negatives vastly outnumber positives; tune the threshold to balance missed fraud (Recall) vs. false blocks (Precision).\n"
            "2. **Explain the bias-variance tradeoff and how `L1` vs. `L2` regularization controls overfitting.**\n"
            "   - *Answer*: High bias underfits (too simple); high variance overfits training noise. `L1` (Lasso) adds absolute-weight penalties for feature sparsity; `L2` (Ridge) shrinks weights smoothly.\n"
            "3. **How does Random Forest differ from Gradient Boosting (XGBoost/LightGBM)?**\n"
            "   - *Answer*: Random Forest trains independent trees in parallel (bagging, reduces variance); Gradient Boosting trains trees sequentially where each tree corrects prior residual errors (reduces bias).\n"
            "4. **How do you prevent data leakage during cross-validation and feature scaling?**\n"
            "   - *Answer*: Split train/validation/test first, and fit scalers, imputers, and encoders strictly inside each training fold using a scikit-learn `Pipeline`.\n"
            "5. **Explain how k-means clustering works and how you pick `k`.**\n"
            "   - *Answer*: K-means assigns points to nearest centroids and updates centroids iteratively until convergence; pick `k` using the Elbow method (inertia) and Silhouette Score.\n"
            "6. **What assumptions does linear regression make, and how do you check multicollinearity?**\n"
            "   - *Answer*: Linearity, independent errors, homoscedasticity, and normality of residuals; check multicollinearity via Variance Inflation Factor (VIF).\n"
            "7. **How do you design an A/B test when network effects or novelty bias exist?**\n"
            "   - *Answer*: Use cluster/geo randomization for network effects, and run the test long enough past initial launch spikes to let novelty wear off.\n"
            "8. **How do you handle high-cardinality categorical features?**\n"
            "   - *Answer*: Group rare categories into `Other`, use out-of-fold target encoding, or learned embeddings instead of huge one-hot matrices.\n"
            "9. **How would you monitor model drift after deploying a model in production?**\n"
            "   - *Answer*: Track input feature distribution shifts (PSI/KS test), prediction score shifts, and delayed ground-truth accuracy metrics.\n"
            "10. **Walk through a modeling project where your baseline beat or surprised a complex model.**\n"
            "   - *Answer*: Share how a simple logistic regression/tree baseline set a strong benchmark, revealed bad features or leakage, and guided meaningful improvements."
        ),
    },
    "backend": {
        "title": "Backend Developer",
        "prep": (
            "1. **REST APIs & HTTP**: Status codes (`200`, `201`, `400`, `401`, `403`, `404`, `429`, `500`), idempotency, pagination, and rate limiting.\n"
            "2. **Databases & Query Optimization**: SQL joins, ACID transactions, normalization, B-tree indexes, and diagnosing N+1 queries.\n"
            "3. **Auth & Security**: Sessions vs. JWTs, bcrypt hashing, OAuth2, CORS, and SQL injection prevention.\n"
            "4. **Concurrency & Caching**: Async I/O vs. threads/processes, Redis caching (cache-aside, TTL), and queues.\n"
            "5. **System Design & DSA**: Designing a URL shortener or rate limiter, plus array/hash/graph coding practice."
        ),
        "skills": (
            "1. **Language & Framework**: Python (**FastAPI** / Django), Node.js (**Express** / NestJS), or Java (**Spring Boot**).\n"
            "2. **Databases & Caching**: **PostgreSQL**, SQLAlchemy/Prisma, and **Redis**.\n"
            "3. **Auth & Testing**: **JWT / OAuth2**, OpenAPI/Swagger, **Pytest** / Jest.\n"
            "4. **DevOps**: **Git**, **Docker**, and CI/CD."
        ),
        "questions": (
            "1. **PUT vs. PATCH vs. POST — what does idempotency mean in REST APIs?**\n"
            "   - *Answer*: Repeating an idempotent request leaves server state unchanged (`PUT` replaces a resource, `DELETE` deletes it, `GET` reads it). `PATCH` partially updates; `POST` creates a new resource unless guarded by an `Idempotency-Key`.\n"
            "2. **What is the N+1 query problem and how do you fix it?**\n"
            "   - *Answer*: Running 1 query for N parent rows plus N separate queries for child rows in a loop. Fix with SQL `JOIN`s or ORM eager loading (`joinedload` / `selectinload`).\n"
            "3. **How do B-tree indexes speed up reads (`O(N)` to `O(log N)`), and what is the write trade-off?**\n"
            "   - *Answer*: Balanced sorted pointers avoid full table scans on `WHERE`/`JOIN`/`ORDER BY`, at the cost of extra disk space and slightly slower `INSERT`/`UPDATE`/`DELETE` writes.\n"
            "4. **JWT vs. Session-based authentication — when do you choose each?**\n"
            "   - *Answer*: Sessions (Redis + `HttpOnly` cookie) allow instant server-side revocation; JWTs are stateless for microservices and should use short expiry + refresh tokens.\n"
            "5. **Explain ACID properties and database isolation levels (dirty reads vs. phantom reads).**\n"
            "   - *Answer*: Atomicity, Consistency, Isolation, Durability. Higher isolation (`Read Committed` -> `Repeatable Read` -> `Serializable`) prevents dirty, non-repeatable, and phantom reads at a concurrency cost.\n"
            "6. **How would you implement Redis caching (cache-aside) and prevent stale reads?**\n"
            "   - *Answer*: Check Redis -> on miss, query DB and cache with a `TTL`; delete/update the cache key whenever the underlying record is mutated.\n"
            "7. **Async I/O vs. multithreading vs. multiprocessing — when do you use each?**\n"
            "   - *Answer*: Async I/O (`asyncio`) excels at high-concurrency network/DB I/O; multithreading helps blocking I/O; multiprocessing bypasses Python's GIL for CPU-bound tasks.\n"
            "8. **Offset pagination vs. cursor-based pagination — why does cursor pagination scale better?**\n"
            "   - *Answer*: `OFFSET 100000` still scans and discards 100k rows and shifts on inserts; cursor pagination (`WHERE id > last_id LIMIT 20`) uses an index directly.\n"
            "9. **System Design: How would you design an API rate limiter or URL shortener?**\n"
            "   - *Answer*: For a rate limiter, use a sliding-window or token-bucket counter in Redis (`INCR` + `EXPIRE`) returning `429 Too Many Requests`; for a URL shortener, generate base62 keys mapped in DB + Redis cache.\n"
            "10. **How do you handle background tasks, retries, and dead-letter queues reliably?**\n"
            "   - *Answer*: Offload slow work to a queue (Celery/Redis/SQS), make consumers idempotent, retry with exponential backoff + jitter, and route repeated failures to a dead-letter queue for inspection."
        ),
    },
    "frontend": {
        "title": "Frontend Developer",
        "prep": (
            "1. **JavaScript Core**: Closures, promises/`async-await`, event loop, and DOM events.\n"
            "2. **React & State**: Hooks (`useState`, `useEffect`, `useMemo`), reconciliation, and component architecture.\n"
            "3. **Performance & Security**: Lazy loading, caching, CORS, XSS/CSRF prevention, and accessibility."
        ),
        "skills": (
            "1. **Core Web**: Semantic HTML5, CSS / **Tailwind CSS**, ES6+ JavaScript / **TypeScript**.\n"
            "2. **Frameworks & Tooling**: **React**, **Vite** / Next.js, Axios/Fetch, Vitest / Playwright."
        ),
        "questions": (
            "1. **How does React reconciliation work and why do `key` props matter in lists?**\n"
            "   - *Answer*: React diffs the new Virtual DOM against the previous one to patch only changed DOM nodes; stable `key`s let React match list items across reorders instead of recreating state.\n"
            "2. **Explain the JavaScript event loop (call stack, macrotasks, and microtasks).**\n"
            "   - *Answer*: Synchronous code runs on the call stack; when empty, all queued microtasks (`Promise.then`) drain before the next macrotask (`setTimeout`, UI events).\n"
            "3. **Explain closures and how stale closures happen inside `useEffect`.**\n"
            "   - *Answer*: A closure captures outer lexical variables; omitting a used variable from `useEffect`'s dependency array traps an outdated value until re-subscribed.\n"
            "4. **How do you prevent unnecessary re-renders (`React.memo`, `useCallback`, state colocation)?**\n"
            "   - *Answer*: Keep state close to where it's used, pass stable callbacks/props (`useCallback`/`useMemo`), and memoize expensive child trees with `React.memo`.\n"
            "5. **Compare `localStorage` vs. `HttpOnly` cookies for storing auth tokens.**\n"
            "   - *Answer*: `HttpOnly` cookies can't be read by JavaScript (safer against XSS, pair with `SameSite`/CSRF protection); `localStorage` is convenient for Bearer APIs if XSS is strictly mitigated.\n"
            "6. **What is debouncing vs. throttling, and where do you use each?**\n"
            "   - *Answer*: Debouncing waits until activity pauses (search input API calls); throttling executes at most once per interval (scroll/resize handlers).\n"
            "7. **How do you optimize Core Web Vitals (LCP, CLS, INP)?**\n"
            "   - *Answer*: Preload hero assets and code-split routes (LCP), set explicit image dimensions (CLS), and keep main-thread work short (INP).\n"
            "8. **Explain CSS Flexbox vs. Grid and how responsive layouts work.**\n"
            "   - *Answer*: Flexbox handles 1D row/column alignment; Grid excels at 2D page/card layouts combined with responsive breakpoints.\n"
            "9. **How do you handle API error states, loading skeletons, and race conditions on search inputs?**\n"
            "   - *Answer*: Track loading/error state explicitly, show skeletons, and cancel stale requests using `AbortController`.\n"
            "10. **What accessibility (a11y) practices do you follow for forms, modals, and keyboard navigation?**\n"
            "   - *Answer*: Use semantic HTML, `<label>` associations, ARIA attributes on modals, focus trapping, visible focus rings, and sufficient color contrast."
        ),
    },
    "fullstack": {
        "title": "Full-Stack Developer",
        "prep": (
            "1. **Frontend Architecture**: React state management, API integration, and responsive UI.\n"
            "2. **Backend & Databases**: REST APIs, relational schema design, indexing, and authentication.\n"
            "3. **End-to-End Delivery**: CORS, validation, Docker deployment, and integration testing."
        ),
        "skills": (
            "1. **Frontend**: **React**, **TypeScript/JavaScript**, **Tailwind CSS**.\n"
            "2. **Backend & DB**: **FastAPI** or **Node.js/Express**, **PostgreSQL**, **Redis**.\n"
            "3. **Delivery**: Git, **Docker**, Pytest/Playwright, CI/CD."
        ),
        "questions": (
            "1. **Trace everything that happens when a user submits a login form from React to PostgreSQL.**\n"
            "   - *Answer*: React validates input -> Axios sends `POST /api/login` -> FastAPI/Express validates schema -> queries user by email -> verifies `bcrypt` password hash -> returns JWT/cookie -> React stores auth state.\n"
            "2. **How do you design pagination, filtering, and optimistic UI updates cleanly?**\n"
            "   - *Answer*: Pass query params (`limit`, `cursor`, `filter`) to indexed SQL queries; update UI immediately on mutation and roll back if the API call fails.\n"
            "3. **How do you debug a slow page load across network, API, and SQL query layers?**\n"
            "   - *Answer*: Check browser DevTools Network waterfall -> inspect API latency/logs -> run `EXPLAIN ANALYZE` on slow SQL queries and add indexes or caching.\n"
            "4. **Explain CORS: why do preflight `OPTIONS` requests happen and how do you configure headers safely?**\n"
            "   - *Answer*: Browsers send `OPTIONS` before cross-origin requests with custom headers like `Authorization`; whitelist exact frontend origins instead of `*` when using credentials.\n"
            "5. **How do you share validation rules cleanly between frontend forms and backend Pydantic/Zod schemas?**\n"
            "   - *Answer*: Enforce strict validation on the backend as source of truth, mirror rules in the UI, and return structured `422`/`400` field errors.\n"
            "6. **Compare JWT vs. session cookies in a single-page application.**\n"
            "   - *Answer*: Session cookies offer easy server-side logout/revocation; JWTs simplify stateless API scaling across domains/services.\n"
            "7. **How do you prevent SQL injection, XSS, and CSRF attacks?**\n"
            "   - *Answer*: Parameterized queries/ORM (SQLi), auto-escaping JSX + CSP headers (XSS), and `SameSite` cookies + CSRF tokens (CSRF).\n"
            "8. **How do you structure database migrations without downtime?**\n"
            "   - *Answer*: Use expand-and-contract migrations (add nullable columns/backfill first, deploy new code, then drop old columns later).\n"
            "9. **When would you introduce Redis caching or background workers?**\n"
            "   - *Answer*: Cache hot read-heavy endpoints in Redis; move slow jobs (PDF parsing, emails, embeddings) to async workers.\n"
            "10. **Describe how you tested and deployed your favorite full-stack project.**\n"
            "   - *Answer*: Explain unit/API tests (`pytest`), frontend build verification (`vite build`), Docker containerization, and environment variable management."
        ),
    },
    "computer_vision": {
        "title": "Computer Vision Engineer",
        "prep": (
            "1. **Image Processing & Deep Learning**: Convolutions, pooling, ResNet/ViT backbones, and augmentation.\n"
            "2. **Core CV Tasks**: Classification, detection (YOLO/DETR), segmentation (SAM/U-Net), and evaluation (IoU, mAP).\n"
            "3. **Deployment**: ONNX/TensorRT optimization, batching, and OpenCV + FastAPI serving."
        ),
        "skills": (
            "1. **Libraries**: Python, **OpenCV**, NumPy, **PyTorch**, `torchvision`.\n"
            "2. **Models & Tools**: **YOLOv8 / RT-DETR**, **SAM 2**, **CLIP**, **ONNX Runtime**, **FAISS**."
        ),
        "questions": (
            "1. **Precision vs. Recall vs. mAP / IoU — how do you evaluate an object detector?**\n"
            "   - *Answer*: IoU measures box overlap; Precision/Recall trade off at a confidence threshold; mAP averages Precision across recall levels and classes (e.g., `mAP@0.5` and `mAP@0.5:0.95`).\n"
            "2. **Explain Non-Maximum Suppression (NMS) and why thresholds matter.**\n"
            "   - *Answer*: NMS keeps the highest-confidence box and suppresses overlapping boxes above an IoU threshold; too low removes nearby true objects, too high leaves duplicate boxes.\n"
            "3. **Explain Transfer Learning and when to freeze vs. fine-tune backbone layers.**\n"
            "   - *Answer*: Start from COCO/ImageNet weights; freeze the backbone when data is small to avoid overfitting, and unfreeze top layers with a low LR when domain visuals differ.\n"
            "4. **How do CNNs differ from Vision Transformers (ViTs) in inductive bias and data needs?**\n"
            "   - *Answer*: CNNs have local translation equivariance (work well on smaller datasets); ViTs model global self-attention across patches and shine with large data/pretraining.\n"
            "5. **How do you handle severe class imbalance or small objects in detection datasets?**\n"
            "   - *Answer*: Use focal loss, copy-paste/mosaic augmentation, higher input resolution, and SAHI sliced inference for tiny objects.\n"
            "6. **What image augmentations help generalization without breaking labels (e.g., bounding boxes)?**\n"
            "   - *Answer*: Color/brightness jitter and blur keep boxes intact; flips/crops/rotations must transform bounding box coordinates via libraries like Albumentations.\n"
            "7. **How do you reduce inference latency for real-time video (quantization, TensorRT, ONNX)?**\n"
            "   - *Answer*: Export to ONNX/TensorRT, apply FP16/INT8 quantization, batch frames, and skip redundant frames with a tracker like ByteTrack.\n"
            "8. **How does cosine similarity in FAISS image retrieval compare to Euclidean distance?**\n"
            "   - *Answer*: On L2-normalized embeddings, cosine similarity (`IndexFlatIP`) equals normalized dot product and focuses strictly on feature direction rather than vector magnitude.\n"
            "9. **How do you debug a vision model that performs well in validation but fails under production lighting?**\n"
            "   - *Answer*: Inspect failure frames for domain shift (glare, motion blur, camera angle), add targeted lighting augmentations, and fine-tune on real deployment samples.\n"
            "10. **Walk through an end-to-end CV pipeline you built from dataset curation to deployment.**\n"
            "   - *Answer*: Cover labeling quality checks, baseline model, validation metrics, latency optimization, and API/edge serving."
        ),
    },
    "ai_ml": {
        "title": "AI / ML Engineer",
        "prep": (
            "1. **Core ML & Math**: Bias-variance, regularization, F1/ROC-AUC, and gradient descent.\n"
            "2. **Deep Learning & LLMs**: Transformers, attention, embeddings, RAG, and FAISS vector search.\n"
            "3. **Production ML**: Data leakage checks, evaluation harnesses, latency optimization, and API serving."
        ),
        "skills": (
            "1. **Core**: Python, **PyTorch**, **scikit-learn**, NumPy, **Transformers**.\n"
            "2. **Applied AI**: **Sentence Transformers**, **FAISS**, FastAPI, and retrieval/LLM evaluation."
        ),
        "questions": (
            "1. **How does cosine similarity in FAISS vector search compare to L2 distance?**\n"
            "   - *Answer*: Cosine measures angle similarity (invariant to vector length once normalized, great for text embeddings); L2 measures straight-line Euclidean distance.\n"
            "2. **How do you evaluate a RAG pipeline for retrieval quality and hallucination rate?**\n"
            "   - *Answer*: Evaluate retrieval separately (`Recall@K`, `MRR`) and generation separately (faithfulness/groundedness against retrieved context and answer relevance).\n"
            "3. **Explain self-attention in Transformers and why positional encodings are needed.**\n"
            "   - *Answer*: Self-attention lets every token weigh every other token via `softmax(QK^T / sqrt(d))V`; positional encodings inject word-order information because attention itself is order-agnostic.\n"
            "4. **How do you handle class imbalance and prevent data leakage?**\n"
            "   - *Answer*: Use stratified splits, class weights/resampling strictly inside training folds, and evaluate with PR-AUC/F1.\n"
            "5. **Compare fine-tuning / LoRA vs. prompt engineering vs. RAG — when do you choose each?**\n"
            "   - *Answer*: Prompting for fast behavior shaping, RAG for dynamic/private factual knowledge, and LoRA fine-tuning for specialized format, tone, or domain reasoning.\n"
            "6. **Explain bias-variance tradeoff and how regularization controls overfitting.**\n"
            "   - *Answer*: Balance model simplicity vs. flexibility; `L1`/`L2`, dropout, and early stopping constrain capacity to generalize better.\n"
            "7. **How do you choose chunk size, overlap, and similarity thresholds in semantic search?**\n"
            "   - *Answer*: Tune chunk size (~200-500 tokens) with 10-20% overlap to keep sentences intact, and set a minimum similarity threshold so unrelated context is filtered out.\n"
            "8. **How do you optimize model serving latency and cost in production?**\n"
            "   - *Answer*: Cache repeated embeddings/responses, route simple tasks to smaller models, quantize local models, and batch inference.\n"
            "9. **What happens during gradient vanishing/exploding and how do LayerNorm/residual connections help?**\n"
            "   - *Answer*: Deep chain-rule products shrink or blow up gradients; residual skip connections provide direct gradient paths and LayerNorm stabilizes activations.\n"
            "10. **Describe how you debugged an ML model that underperformed in real-world testing.**\n"
            "   - *Answer*: Audit input preprocessing parity, inspect error slices, fix label noise or distribution drift, and validate against a clean holdout set."
        ),
    },
    "devops": {
        "title": "DevOps / Cloud Engineer",
        "prep": (
            "1. **Linux & Networking**: Processes, ports, DNS, TLS, reverse proxies (Nginx), and troubleshooting.\n"
            "2. **Containers & Orchestration**: Dockerfiles, multi-stage builds, Docker Compose, and Kubernetes pods/services.\n"
            "3. **CI/CD & IaC**: GitHub Actions, Terraform, monitoring, and rollback strategies."
        ),
        "skills": (
            "1. **Core**: **Linux**, Bash, **Git**, **Docker**, **Kubernetes**.\n"
            "2. **Cloud & Automation**: AWS/GCP basics, **Terraform**, **GitHub Actions**, Prometheus/Grafana."
        ),
        "questions": (
            "1. **How do you reduce Docker image size and secure containers in production?**\n"
            "   - *Answer*: Use multi-stage builds, slim/alpine base images, `.dockerignore`, run as a non-root user, and scan images for CVEs.\n"
            "2. **Walk through rolling vs. blue-green vs. canary deployments.**\n"
            "   - *Answer*: Rolling updates instances gradually; blue-green switches traffic between two full environments for instant rollback; canary routes a small % of traffic first.\n"
            "3. **How do you debug a service returning `502 Bad Gateway` behind Nginx?**\n"
            "   - *Answer*: Check if upstream app is running and listening on the expected port/socket, inspect Nginx error logs, verify firewall/security groups, and check upstream timeouts.\n"
            "4. **Explain Kubernetes Pods, Deployments, Services, and Readiness vs. Liveness probes.**\n"
            "   - *Answer*: Pods run containers, Deployments manage replicas/rollouts, Services route stable traffic. Readiness controls when traffic is sent; Liveness restarts hung containers.\n"
            "5. **How does Terraform state work and how do you avoid state corruption in teams?**\n"
            "   - *Answer*: State maps config to real cloud resources; store it remotely (e.g., S3) with state locking (DynamoDB) and never edit manually.\n"
            "6. **What happens step-by-step when you type a URL in a browser (DNS, TCP, TLS, HTTP)?**\n"
            "   - *Answer*: DNS resolves domain to IP -> TCP 3-way handshake -> TLS certificate verification & key exchange -> HTTP request/response.\n"
            "7. **How do you manage secrets safely across CI/CD pipelines and environments?**\n"
            "   - *Answer*: Never commit `.env` secrets; use encrypted CI secrets, cloud secret managers/Vault, and short-lived IAM/OIDC roles.\n"
            "8. **How do you investigate high CPU or memory leaks on a Linux server?**\n"
            "   - *Answer*: Use `top`/`htop`, `ps`, `free -m`, `df -h`, `vmstat`, and application logs/profilers to isolate the offending process.\n"
            "9. **Explain Infrastructure as Code (IaC) benefits and idempotency.**\n"
            "   - *Answer*: Version-controlled, repeatable environments; idempotency ensures applying the same template twice produces the exact same state.\n"
            "10. **Tell me about an outage or broken deployment you diagnosed and prevented from recurring.**\n"
            "   - *Answer*: Explain root-cause triage, rollback, postmortem, and automated checks/alerts added afterward."
        ),
    },
    "cybersecurity": {
        "title": "Cybersecurity Analyst",
        "prep": (
            "1. **Networking & Protocols**: OSI model, TCP/UDP, DNS, HTTP/TLS, firewalls, and packet analysis.\n"
            "2. **Application & Threat Security**: OWASP Top 10, phishing/malware triage, IAM, and SIEM logs.\n"
            "3. **Incident Response**: Preparation, detection, containment, eradication, recovery, and lessons learned."
        ),
        "skills": (
            "1. **Core**: Networking fundamentals, Linux/Windows internals, **OWASP Top 10**.\n"
            "2. **Tools**: Wireshark, Nmap, Burp Suite, SIEM concepts (Splunk/ELK), Python/Bash scripting."
        ),
        "questions": (
            "1. **Explain the CIA Triad (Confidentiality, Integrity, Availability) with real examples.**\n"
            "   - *Answer*: Confidentiality protects data secrecy (encryption/ACL), Integrity ensures data isn't tampered with (hashes/signatures), Availability keeps systems online (redundancy/DDoS protection).\n"
            "2. **Walk through the top OWASP risks: SQL Injection, XSS, and CSRF — and how to prevent each.**\n"
            "   - *Answer*: Prevent SQLi with parameterized queries; XSS with output encoding + CSP; CSRF with `SameSite` cookies + anti-CSRF tokens.\n"
            "3. **Symmetric vs. Asymmetric encryption vs. Hashing — where is each used in HTTPS/TLS?**\n"
            "   - *Answer*: Asymmetric keys verify identity and exchange a session key during handshake; fast symmetric encryption secures bulk traffic; hashing (`bcrypt`/SHA) verifies integrity and passwords.\n"
            "4. **How do you investigate a suspected phishing email or brute-force login alert?**\n"
            "   - *Answer*: Inspect headers/SPF/DKIM/DMARC and sandbox URLs for phishing; check source IPs, geo, failed/successful login logs, lock compromised accounts, and block malicious IPs.\n"
            "5. **Explain the difference between IDS and IPS, and stateful vs. stateless firewalls.**\n"
            "   - *Answer*: IDS detects and alerts passively; IPS sits inline and blocks threats. Stateless firewalls filter packet-by-packet; stateful firewalls track active connection state.\n"
            "6. **What is Zero Trust architecture and least-privilege access?**\n"
            "   - *Answer*: Never trust implicitly by network location—verify every user/device continuously and grant only the minimum permissions needed.\n"
            "7. **How do you distinguish a false positive from a true incident in SIEM logs?**\n"
            "   - *Answer*: Correlate across multiple log sources (endpoint, auth, firewall), check asset context, baseline normal user behavior, and verify indicators of compromise.\n"
            "8. **Explain the stages of the Incident Response lifecycle.**\n"
            "   - *Answer*: Preparation -> Detection & Analysis -> Containment, Eradication & Recovery -> Post-Incident Lessons Learned.\n"
            "9. **What ports and protocols do SSH, HTTPS, DNS, RDP, and SMTP use?**\n"
            "   - *Answer*: SSH (`22/TCP`), HTTPS (`443/TCP`), DNS (`53/UDP+TCP`), RDP (`3389/TCP`), SMTP (`25/587/TCP`).\n"
            "10. **Describe a vulnerability or security lab challenge you analyzed and remediated.**\n"
            "   - *Answer*: Walk through discovery, impact assessment, proof-of-concept verification, and the exact patch/config fix."
        ),
    },
    "qa_testing": {
        "title": "QA / Software Test Engineer",
        "prep": (
            "1. **Testing Fundamentals**: Test pyramid (unit, integration, E2E), boundary value analysis, and bug life cycle.\n"
            "2. **Automation & API Testing**: Writing reliable selectors, Postman/REST assertions, and Playwright/Pytest.\n"
            "3. **CI Integration**: Handling flaky tests, test data isolation, and regression suites."
        ),
        "skills": (
            "1. **Core QA**: Test planning, bug reporting, regression/smoke testing, API testing (Postman).\n"
            "2. **Automation**: **Playwright** / Selenium, **Pytest** / Jest, Git, CI pipelines."
        ),
        "questions": (
            "1. **Explain the difference between smoke testing, sanity testing, and regression testing.**\n"
            "   - *Answer*: Smoke checks critical build health; sanity verifies a specific bug fix/change works; regression ensures new changes didn't break existing features.\n"
            "2. **How do you write a high-quality bug report that developers can act on immediately?**\n"
            "   - *Answer*: Include clear title, environment, exact steps to reproduce, expected vs. actual result, screenshots/video, and console/network logs.\n"
            "3. **Walk through the testing pyramid (unit vs. integration vs. end-to-end).**\n"
            "   - *Answer*: Many fast unit tests at the base, integration/API tests in the middle, and fewer critical user-journey E2E tests at the top.\n"
            "4. **How do you test a REST API (status codes, schema, auth, edge cases, rate limits)?**\n"
            "   - *Answer*: Verify happy paths, `400`/`401`/`403`/`404` error handling, response schema types, boundary inputs, and user isolation.\n"
            "5. **How do you diagnose and fix flaky automated UI tests?**\n"
            "   - *Answer*: Replace brittle sleep timers with explicit auto-waits, use stable `data-testid` selectors, and isolate test data per run.\n"
            "6. **Explain boundary value analysis and equivalence partitioning with a login/age input example.**\n"
            "   - *Answer*: Group inputs into valid/invalid classes and test right at edges (e.g., for age `18-60`, test `17, 18, 60, 61`).\n"
            "7. **Verification vs. Validation — how do they differ?**\n"
            "   - *Answer*: Verification checks \"Are we building the product right?\" (specs/reviews); Validation checks \"Are we building the right product?\" (user needs).\n"
            "8. **How do you prioritize what to test when a release deadline is tight?**\n"
            "   - *Answer*: Focus on high-risk, high-traffic core flows (auth, payments, data persistence) and areas touched by recent commits.\n"
            "9. **How do you test features involving databases or third-party APIs safely?**\n"
            "   - *Answer*: Use isolated test databases/containers (`tmp_path` SQLite) and mock/stub external paid or flaky APIs.\n"
            "10. **Tell me about a critical bug you caught before production—how did you find it?**\n"
            "   - *Answer*: Explain the edge case you thought to test, how you isolated reproduction, and the business impact prevented."
        ),
    },
    "product_manager": {
        "title": "Product Manager",
        "prep": (
            "1. **Product Sense**: Practice user-centric problem breakdown (user segments, pain points, solutions, trade-offs).\n"
            "2. **Metrics & Execution**: Define North Star metrics, guardrail metrics, funnels, and A/B test decisions.\n"
            "3. **Prioritization & Stakeholder Management**: Practice RICE/MoSCoW, writing crisp PRDs, and saying no with data."
        ),
        "skills": (
            "1. **Product Strategy**: User discovery, PRDs, roadmapping, prioritization (RICE/ICE).\n"
            "2. **Analytics & Execution**: SQL basics, funnel metrics, experimentation, Agile/Scrum collaboration."
        ),
        "questions": (
            "1. **How would you improve a product you use every day (user pain point -> solution -> metric)?**\n"
            "   - *Answer*: Pick a clear user segment, identify their sharpest friction, propose 1-2 focused solutions, discuss trade-offs, and pick a primary success metric.\n"
            "2. **Design a feature for college students on a campus app — who are the personas and how do you measure success?**\n"
            "   - *Answer*: Segment personas (freshmen vs. graduating seniors), solve one high-frequency pain (events/study groups), and measure weekly active usage and retention.\n"
            "3. **Daily engagement dropped 10% after a redesign — how do you diagnose and respond?**\n"
            "   - *Answer*: Rule out logging bugs first, segment by platform/cohort/funnel step to pinpoint where users drop, and run a targeted rollback or fix.\n"
            "4. **How do you prioritize 10 competing feature requests from sales, engineering, and users?**\n"
            "   - *Answer*: Score using RICE (`Reach * Impact * Confidence / Effort`) anchored to company goals, and communicate the \"why\" clearly.\n"
            "5. **What is a North Star metric vs. a guardrail metric? Give an example.**\n"
            "   - *Answer*: North Star captures core delivered value (e.g., weekly completed rides); guardrail ensures quality doesn't degrade (e.g., cancellation rate or app crashes).\n"
            "6. **Walk through how you write a Product Requirements Document (PRD) for engineers and designers.**\n"
            "   - *Answer*: Cover Problem Statement, Goals/Non-Goals, User Stories, Edge Cases, Success Metrics, and Rollout Plan.\n"
            "7. **Tell me about a time you had to push back on a senior stakeholder's feature idea.**\n"
            "   - *Answer*: Acknowledge their goal, share user/metric data showing opportunity cost, and offer a leaner alternative.\n"
            "8. **How do you decide whether to build, buy, or partner for a capability?**\n"
            "   - *Answer*: Build core differentiators; buy or partner for commodity infrastructure (payments, auth) to ship faster.\n"
            "9. **How do you run effective user interviews without leading the user?**\n"
            "   - *Answer*: Ask about past real behavior (\"Walk me through the last time you...\") rather than hypotheticals.\n"
            "10. **Describe a launch that didn't go as planned and what you learned from it.**\n"
            "   - *Answer*: Share the missed assumption, how telemetry surfaced it, the quick mitigation, and the process improvement."
        ),
    },
    "project_manager": {
        "title": "Project / Operations Manager",
        "prep": (
            "1. **Methodologies**: Agile/Scrum vs. Waterfall, sprint planning, retrospectives, and critical path scheduling.\n"
            "2. **Risk & Resource Management**: Risk registers, dependency tracking, scope-creep control, and stakeholder updates.\n"
            "3. **Behavioral Leadership**: Practice STAR stories about resolving blockers, missed deadlines, and cross-team conflict."
        ),
        "skills": (
            "1. **Planning & Tracking**: Roadmapping, risk mitigation, Jira/Asana/Linear, budgeting.\n"
            "2. **Leadership**: Cross-functional communication, conflict resolution, KPIs/SLAs."
        ),
        "questions": (
            "1. **How do you handle scope creep when a stakeholder requests last-minute changes before launch?**\n"
            "   - *Answer*: Assess impact on timeline/budget, propose moving new asks to Phase 2 or swapping out lower-priority scope.\n"
            "2. **Agile vs. Waterfall — when is each methodology the better fit?**\n"
            "   - *Answer*: Agile suits evolving requirements and fast feedback; Waterfall fits fixed-scope, heavily regulated, sequential builds.\n"
            "3. **How do you identify project risks early and build mitigation plans?**\n"
            "   - *Answer*: Maintain a Risk Register (probability x impact), assign owners, and track early warning triggers weekly.\n"
            "4. **A key dependency from another team is delayed by 2 weeks — what steps do you take?**\n"
            "   - *Answer*: Reprioritize independent tasks/critical path, agree on mocks/interfaces to unblock parallel work, and update stakeholders early.\n"
            "5. **How do you run an effective sprint planning meeting or status review?**\n"
            "   - *Answer*: Confirm clear goal, capacity, dependencies, and crisp action owners with dates.\n"
            "6. **What metrics do you track to know if a project is truly healthy (beyond \"% complete\")?**\n"
            "   - *Answer*: Milestone burn-up, blocker age, scope churn, defect escape rate, and budget variance.\n"
            "7. **Describe a time two team members disagreed on an approach — how did you align them?**\n"
            "   - *Answer*: Focus both sides on shared success criteria, compare pros/cons objectively, and document the agreed decision.\n"
            "8. **How do you estimate timelines accurately when requirements are ambiguous?**\n"
            "   - *Answer*: Break into small deliverables, run a short discovery spike, and give three-point/range estimates with buffer.\n"
            "9. **How do you communicate bad news or a schedule slip to leadership?**\n"
            "   - *Answer*: Communicate early with facts, root cause, revised timeline, and concrete options to recover.\n"
            "10. **Tell me about a complex project you led from kickoff to delivery.**\n"
            "   - *Answer*: Summarize scope, team coordination, key risk handled, and on-time/impact outcome."
        ),
    },
    "ui_ux": {
        "title": "UI/UX Designer",
        "prep": (
            "1. **Portfolio Walkthrough**: Prepare 2-3 case studies showing problem -> research -> wireframes -> final UI -> measurable impact.\n"
            "2. **Design Systems & Accessibility**: Spacing, typography hierarchy, contrast ratios, and component states.\n"
            "3. **Usability & Critique**: Practice critiquing an app flow and sketching improvements live."
        ),
        "skills": (
            "1. **Tools**: **Figma** (auto-layout, components, prototyping), FigJam.\n"
            "2. **Craft & Research**: User interviews, information architecture, wireframing, usability testing, WCAG accessibility."
        ),
        "questions": (
            "1. **Walk me through your favorite case study: what problem did you solve and how did research shape it?**\n"
            "   - *Answer*: Explain the user pain discovered in interviews, how insights changed your initial layout, and the measurable improvement.\n"
            "2. **UI vs. UX — how do they work together in a product lifecycle?**\n"
            "   - *Answer*: UX shapes the end-to-end flow and usability; UI crafts the visual hierarchy, typography, and interactive polish.\n"
            "3. **How do you run a usability test and turn qualitative feedback into design changes?**\n"
            "   - *Answer*: Give realistic tasks without leading, observe where 3-5 users hesitate, group severity, and iterate prototypes.\n"
            "4. **How do you design for accessibility (color contrast, keyboard navigation, screen readers)?**\n"
            "   - *Answer*: Meet WCAG AA contrast (4.5:1), never rely on color alone, support Tab focus states, and label controls clearly.\n"
            "5. **How do you handle a disagreement when an engineer or PM wants to skip a UX step for speed?**\n"
            "   - *Answer*: Explain user-drop/support risk, propose an MVP compromise now, and schedule the polish fast-follow.\n"
            "6. **What makes a design system scalable across multiple teams?**\n"
            "   - *Answer*: Design tokens, reusable Figma/code components with clear states, and clear usage documentation.\n"
            "7. **How do you design empty states, loading states, and error recovery cleanly?**\n"
            "   - *Answer*: Give helpful next-step CTAs on empty screens, skeletons for loading, and plain-language fixes on errors.\n"
            "8. **How do you balance visual aesthetics with conversion or task-completion speed?**\n"
            "   - *Answer*: Keep primary actions obvious, reduce cognitive clutter, and validate layout choices with funnel/task metrics.\n"
            "9. **Which app or website has great UX, and what is one thing you would improve in it?**\n"
            "   - *Answer*: Praise a clear flow (onboarding, feedback, clarity) and give one thoughtful, user-backed improvement.\n"
            "10. **How do you validate that your redesign actually improved the user experience?**\n"
            "   - *Answer*: Compare pre/post task-completion rate, time-on-task, error rates, and support tickets."
        ),
    },
    "hr_round": {
        "title": "HR Round & Behavioral Interview",
        "prep": (
            "1. **60-Second Self-Introduction**: Structure it as Present (education/skills) -> Past (projects/internships) -> Future (why this role).\n"
            "2. **STAR Method for Behavioral Questions**: Situation -> Task -> Action (what *you* did) -> Result (measurable outcome).\n"
            "3. **Company Research**: Know the company's main products/services, recent news, and 2 reasons why you want to join them."
        ),
        "skills": (
            "1. **Communication & Clarity**: Confident, concise answers without rambling (60-90 seconds per answer).\n"
            "2. **Attitude & Fit**: Ownership, teamwork, adaptability, willingness to learn, and honesty about weaknesses."
        ),
        "questions": (
            "1. **Tell me about yourself.**\n"
            "   - *How to answer*: Current degree/role -> 1-2 strong projects or internships -> why you're excited for this role.\n"
            "2. **Why should we hire you?**\n"
            "   - *How to answer*: Match your top 2 skills + quick learning ability directly to the job's core needs.\n"
            "3. **What are your greatest strengths and one weakness?**\n"
            "   - *How to answer*: Pair a real strength (with proof) + a genuine, non-fatal weakness you are actively improving (e.g., over-polishing details -> using timeboxes).\n"
            "4. **Where do you see yourself in 5 years?**\n"
            "   - *How to answer*: Show ambition aligned with growth inside the company—mastering the craft, owning larger projects, and mentoring juniors.\n"
            "5. **Why do you want to join our company?**\n"
            "   - *How to answer*: Mention something specific about their product, culture, or learning environment.\n"
            "6. **Describe a difficult challenge or failure and how you handled it.**\n"
            "   - *How to answer*: Own the mistake briefly, then focus 70% on what you fixed and learned.\n"
            "7. **Tell me about a time you worked in a team or resolved a conflict.**\n"
            "   - *How to answer*: Highlight listening to the other side, finding common ground, and delivering the goal.\n"
            "8. **How do you handle tight deadlines and work pressure?**\n"
            "   - *How to answer*: Prioritize critical tasks, break work into milestones, and communicate early if blockers arise.\n"
            "9. **What is your proudest achievement so far?**\n"
            "   - *How to answer*: Pick a concrete project, leadership role, or problem solved with measurable impact.\n"
            "10. **Are you comfortable with relocation, shift timings, or travel if required?**\n"
            "   - *How to answer*: Be honest and professional; express flexibility if you are open to it.\n"
            "11. **What are your salary / compensation expectations?**\n"
            "   - *How to answer*: State that you're open to standard company compensation for the role/skill level (or give a researched range).\n"
            "12. **Do you have any questions for us?**\n"
            "   - *How to answer*: Always ask 1-2 thoughtful questions (e.g., \"What does success in the first 90 days look like?\")."
        ),
    },
    "hr": {
        "title": "HR / Talent Acquisition Specialist",
        "prep": (
            "1. **Hiring & Talent Lifecycle**: Job intake, sourcing channels, structured interviewing, offer negotiation, and onboarding.\n"
            "2. **Employee Relations & Policy**: Conflict resolution, performance reviews, retention, and labor compliance basics.\n"
            "3. **HR Metrics & Situational Scenarios**: Time-to-hire, offer acceptance rate, attrition, and handling sensitive employee cases."
        ),
        "skills": (
            "1. **Recruitment & Ops**: Sourcing (LinkedIn/job boards), ATS workflows, structured interviews, onboarding.\n"
            "2. **People & Compliance**: Communication, empathy, conflict mediation, HR analytics, policy compliance."
        ),
        "questions": (
            "1. **How do you design a structured interview process to reduce bias and improve hire quality?**\n"
            "   - *Answer*: Define job competencies upfront, ask standardized behavioral/role questions, and score candidates independently on a rubric.\n"
            "2. **A hiring manager keeps rejecting candidates without clear criteria — how do you handle it?**\n"
            "   - *Answer*: Schedule a calibration sync using 2-3 sample profiles to lock down must-have vs. nice-to-have skills.\n"
            "3. **How do you source passive candidates for a hard-to-fill role?**\n"
            "   - *Answer*: Use Boolean search on LinkedIn/GitHub/communities, employee referrals, and personalized outreach highlighting impact.\n"
            "4. **What HR metrics matter most (time-to-fill, quality of hire, retention, offer acceptance rate)?**\n"
            "   - *Answer*: Track funnel conversion, time-to-fill, offer acceptance rate, 90-day retention, and hiring-manager satisfaction.\n"
            "5. **How would you mediate a conflict between an employee and their manager?**\n"
            "   - *Answer*: Listen privately to both sides without judgment, focus on observable behaviors/expectations, and facilitate a clear action plan.\n"
            "6. **How do you ensure a smooth onboarding experience in a new hire's first 30-90 days?**\n"
            "   - *Answer*: Prepare Day-1 access, pair with a buddy, set 30-60-90 day goals, and run regular check-ins.\n"
            "7. **A top candidate has a competing offer — how do you handle compensation negotiation?**\n"
            "   - *Answer*: Understand their priorities (base, growth, role), benchmark internal bands, and highlight total rewards transparently.\n"
            "8. **How do you maintain confidentiality and empathy during sensitive employee relations cases?**\n"
            "   - *Answer*: Restrict details strictly to need-to-know parties, document objectively, and treat everyone with respect.\n"
            "9. **What strategies help reduce early employee turnover?**\n"
            "   - *Answer*: Set realistic job expectations during hiring, strengthen manager check-ins, and recognize early wins.\n"
            "10. **Behavioral: Tell me about a difficult recruitment or people challenge you solved.**\n"
            "   - *Answer*: Use STAR to show how alignment, sourcing adjustments, or empathetic mediation closed the gap."
        ),
    },
    "marketing": {
        "title": "Marketing / Digital Marketing Specialist",
        "prep": (
            "1. **Funnel & Channels**: Awareness -> Acquisition -> Activation -> Retention; SEO, paid ads, email, and social.\n"
            "2. **Metrics & ROI**: CAC, LTV, CTR, conversion rate, ROAS, and attribution basics.\n"
            "3. **Campaign Case Study**: Be ready to pitch a 30-day campaign with target audience, messaging, channels, and KPIs."
        ),
        "skills": (
            "1. **Channels**: **SEO/SEM**, social media, email lifecycle marketing, content strategy.\n"
            "2. **Analytics**: Google Analytics (GA4), A/B testing copy/creatives, Excel/sheets, CRM basics."
        ),
        "questions": (
            "1. **Walk through how you would launch a new product on a limited budget.**\n"
            "   - *Answer*: Focus on one tight ICP, launch organic content + community/referral loops + small targeted search/social tests, and double down on the top ROI channel.\n"
            "2. **Explain CAC, LTV, CTR, and ROAS — how do you know if a campaign is truly profitable?**\n"
            "   - *Answer*: CAC is acquisition cost per customer; LTV is lifetime gross margin (`LTV:CAC >= 3:1` is healthy); CTR measures ad clicks; ROAS measures revenue per ad dollar.\n"
            "3. **Traffic to a landing page is high, but sign-ups are low — how do you diagnose and fix it?**\n"
            "   - *Answer*: Check audience-message mismatch, page speed, unclear value proposition, or long forms; A/B test sharper headlines and CTAs.\n"
            "4. **SEO vs. Paid Search (SEM): when do you invest in each?**\n"
            "   - *Answer*: SEM delivers immediate high-intent traffic for testing/launches; SEO compounds long-term organic traffic at lower marginal cost.\n"
            "5. **How do you define an Ideal Customer Profile (ICP) and tailor messaging for different segments?**\n"
            "   - *Answer*: Interview top buyers, analyze high-LTV cohorts, and map messaging to each segment's main pain and desired outcome.\n"
            "6. **How do you A/B test ad creatives or email subject lines cleanly?**\n"
            "   - *Answer*: Change one variable at a time, split audiences randomly, and wait for sufficient sample size before picking a winner.\n"
            "7. **How do you measure the impact of content or brand marketing?**\n"
            "   - *Answer*: Track organic traffic, branded search lift, assisted conversions, email sign-ups, and share-of-voice.\n"
            "8. **Tell me about a marketing campaign you admire and why it worked.**\n"
            "   - *Answer*: Highlight clear audience insight, memorable creative hook, channel fit, and measurable business lift.\n"
            "9. **How do you align marketing leads with the sales team?**\n"
            "   - *Answer*: Agree on shared MQL/SQL definitions, share lead-context notes in CRM, and review feedback loops weekly.\n"
            "10. **Describe a campaign or project that underperformed initially and how you iterated.**\n"
            "   - *Answer*: Show how you spotted weak funnel metrics, adjusted targeting/creative, and improved conversion."
        ),
    },
    "sales": {
        "title": "Sales / Business Development Associate",
        "prep": (
            "1. **Sales Process**: Prospecting -> Discovery -> Demo/Pitch -> Objection Handling -> Closing -> Follow-up.\n"
            "2. **Discovery & Listening**: Practice asking open-ended questions to uncover budget, authority, need, and timeline (BANT/MEDDIC).\n"
            "3. **Mock Pitch & Objections**: Prepare crisp responses to \"It's too expensive\" and \"Send me an email\"."
        ),
        "skills": (
            "1. **Sales Craft**: Cold outreach, discovery calls, value-based pitching, negotiation, closing.\n"
            "2. **Execution**: CRM hygiene (HubSpot/Salesforce), pipeline forecasting, resilience, active listening."
        ),
        "questions": (
            "1. **Sell me a pen — or walk through how you pitch a product by uncovering need first.**\n"
            "   - *Answer*: Ask discovery questions first (how/when they use it, pain points), then tailor the pitch around the exact value they care about and ask for the next step.\n"
            "2. **A prospect says \"Your product is too expensive\" — how do you respond?**\n"
            "   - *Answer*: Acknowledge and probe (\"Compared to what or is it budget timing?\"), then re-anchor on ROI/time saved rather than immediately discounting.\n"
            "3. **How do you research and personalize cold outreach before contacting a lead?**\n"
            "   - *Answer*: Check company news, role priorities, and relevant pain triggers to write a concise 3-4 line message focused on them.\n"
            "4. **What questions do you ask during a discovery call to qualify a prospect?**\n"
            "   - *Answer*: Probe current workflow pain, cost of inaction, decision process, timeline, and budget (BANT/MEDDIC).\n"
            "5. **A prospect goes silent after a great demo — how do you follow up without being pushy?**\n"
            "   - *Answer*: Send value-added follow-ups (relevant case study, ROI recap) and ask a direct closing/disqualifying question.\n"
            "6. **How do you prioritize your daily pipeline when you have 50 leads at different stages?**\n"
            "   - *Answer*: Prioritize late-stage deals near close first, then hot inbound/responsive leads, followed by structured daily prospecting blocks.\n"
            "7. **What metrics do you track daily and weekly in sales (conversion rate, pipeline velocity)?**\n"
            "   - *Answer*: Outbound touches, discovery calls booked, stage-to-stage conversion, average deal size, and quota attainment.\n"
            "8. **Tell me about a time you handled rejection or missed a target and bounced back.**\n"
            "   - *Answer*: Show resilience, honest review of what went wrong, and disciplined habit adjustments that improved results.\n"
            "9. **How do you handle a prospect comparing you directly to a cheaper competitor?**\n"
            "   - *Answer*: Never bash competitors; differentiate on reliability, support, total cost of ownership, and fit for their specific need.\n"
            "10. **Why are you interested in sales / business development?**\n"
            "   - *Answer*: Highlight energy for solving customer problems, measurable goals, and continuous persuasion/growth."
        ),
    },
    "finance": {
        "title": "Finance / Financial Analyst",
        "prep": (
            "1. **Accounting Foundations**: Income Statement, Balance Sheet, Cash Flow Statement, and how they link together.\n"
            "2. **Valuation & Modeling**: DCF, WACC, comparable company analysis, NPV/IRR, and sensitivity tables.\n"
            "3. **Excel & Business Sense**: Variance analysis (budget vs. actuals), working capital, and market awareness."
        ),
        "skills": (
            "1. **Technical**: Financial accounting, three-statement modeling, valuation (DCF/comps), **Excel**.\n"
            "2. **Analytical**: Variance/KPI analysis, SQL/BI basics, clear executive presentation."
        ),
        "questions": (
            "1. **Walk me through the three financial statements and how a $10 increase in depreciation affects all three.**\n"
            "   - *Answer*: Assuming 30% tax: Income Statement EBIT drops $10, Net Income drops $7. Cash Flow adds back $10 non-cash D&A so Cash rises $3. Balance Sheet Cash +$3, PP&E -$10 (Assets -$7), Retained Earnings -$7.\n"
            "2. **Why is Cash Flow often more important than Net Income?**\n"
            "   - *Answer*: Net Income includes non-cash items and accrual timing; Cash Flow shows actual liquidity to pay bills, debt, and invest.\n"
            "3. **Walk through how to build a Discounted Cash Flow (DCF) valuation.**\n"
            "   - *Answer*: Project Unlevered Free Cash Flows (5-10 yrs), calculate Terminal Value, discount all back using WACC to get Enterprise Value, then adjust for net debt.\n"
            "4. **What is WACC and how do debt vs. equity affect it?**\n"
            "   - *Answer*: Weighted Average Cost of Capital blends after-tax cost of debt and cost of equity; debt is cheaper (tax shield) up to financial-distress risk.\n"
            "5. **Explain Working Capital and what negative working capital means.**\n"
            "   - *Answer*: `Current Assets - Current Liabilities`. Negative working capital can signal liquidity stress—or strong bargaining power (collecting cash upfront before paying suppliers, like Amazon).\n"
            "6. **Enterprise Value vs. Equity Value — what is the difference?**\n"
            "   - *Answer*: Equity Value is market value to shareholders; Enterprise Value (`Equity Value + Debt - Cash`) is total operating value to all capital providers.\n"
            "7. **How do you perform a budget vs. actual variance analysis for management?**\n"
            "   - *Answer*: Quantify favorable/unfavorable variances, separate price vs. volume drivers, and recommend corrective actions.\n"
            "8. **Explain NPV vs. IRR and when they might give conflicting decisions.**\n"
            "   - *Answer*: NPV measures total dollar value created; IRR is break-even return rate. They conflict when projects differ in scale or cash-flow timing (prefer NPV).\n"
            "9. **What financial ratios do you check to evaluate a company's liquidity and profitability?**\n"
            "   - *Answer*: Liquidity: Current/Quick ratios; Profitability: Gross/Operating margins, ROE, ROIC; Leverage: Debt/EBITDA and interest coverage.\n"
            "10. **Tell me about a financial model, budget, or analysis you built and what decision it supported.**\n"
            "   - *Answer*: Explain assumptions, sensitivity checks in Excel, and the final business recommendation."
        ),
    },
    "customer_support": {
        "title": "Customer Success / Support Specialist",
        "prep": (
            "1. **Customer Empathy & De-escalation**: Practice acknowledging frustration, taking ownership, and giving clear timelines.\n"
            "2. **Process & Metrics**: CSAT, NPS, first-response time, resolution time, churn prevention, and SLA prioritization.\n"
            "3. **Cross-Team Escalation**: Writing clear reproduction/context notes for engineering or billing teams."
        ),
        "skills": (
            "1. **Communication**: Active listening, clear written responses, de-escalation, empathy.\n"
            "2. **Operations**: Ticketing/CRM tools, root-cause troubleshooting, KPI tracking (CSAT/NPS)."
        ),
        "questions": (
            "1. **An angry customer threatens to cancel due to a recurring bug — how do you handle the call?**\n"
            "   - *Answer*: Listen calmly without interrupting, validate their frustration, own the next step with a workaround or escalation, and follow up until resolved.\n"
            "2. **How do you say \"no\" to an out-of-policy request while keeping the customer's trust?**\n"
            "   - *Answer*: Explain the reason clearly without robotic jargon, focus on what you *can* offer as an alternative, and keep tone warm.\n"
            "3. **How do you prioritize 25 open tickets when several are marked urgent?**\n"
            "   - *Answer*: Triage by real business impact (system-down/security/billing first), SLA deadlines, and quick-win unblocks.\n"
            "4. **What is the difference between Customer Support and Customer Success?**\n"
            "   - *Answer*: Support reacts to solve immediate issues; Success proactively drives adoption, value realization, and renewals.\n"
            "5. **What metrics measure great customer experience (CSAT, NPS, FCR, churn)?**\n"
            "   - *Answer*: CSAT (ticket satisfaction), NPS (loyalty), First Contact Resolution (FCR), SLA response time, and Net Revenue Retention.\n"
            "6. **How do you explain a complex technical or billing issue in simple, jargon-free language?**\n"
            "   - *Answer*: State what happened, how it affects them, and the exact fix/timeline in plain everyday terms.\n"
            "7. **How do you spot early warning signs that a customer might churn?**\n"
            "   - *Answer*: Dropping product usage, repeated unresolved tickets, champion turnover, and missed check-in calls.\n"
            "8. **Tell me about a time you turned an unhappy customer or teammate into an advocate.**\n"
            "   - *Answer*: Share how fast ownership, empathy, and over-delivering on follow-through rebuilt trust.\n"
            "9. **How do you document recurring customer issues to help product teams fix root causes?**\n"
            "   - *Answer*: Tag ticket categories, quantify impacted accounts/revenue, and share clear reproduction steps.\n"
            "10. **How do you stay calm and accurate during high-volume support queues?**\n"
            "   - *Answer*: Use saved templates customized per user, verify details before hitting send, and batch similar tickets."
        ),
    },
    "content_writer": {
        "title": "Content / Technical Writer",
        "prep": (
            "1. **Writing Samples**: Prepare 2-3 crisp pieces showing clarity, audience adaptation, and strong structure.\n"
            "2. **Research & SEO**: Keyword intent, readable formatting (headers, bullets, examples), and fact-checking.\n"
            "3. **Editing & Metrics**: Cutting fluff, matching brand voice, and measuring engagement/conversions."
        ),
        "skills": (
            "1. **Craft**: Clear prose, storytelling, technical/product explanation, proofreading.\n"
            "2. **Strategy**: SEO basics, audience research, content calendars, analytics."
        ),
        "questions": (
            "1. **How do you adapt your writing tone for a beginner user vs. an executive buyer?**\n"
            "   - *Answer*: Beginners need step-by-step clarity and examples; executives want concise ROI, risks, and bottom-line impact upfront.\n"
            "2. **Walk through your research and outlining process before writing a long-form piece.**\n"
            "   - *Answer*: Define reader goal -> research SMEs/docs -> outline key takeaways and headers -> draft -> edit ruthlessly for flow.\n"
            "3. **How do you balance SEO keywords with natural, human-first readability?**\n"
            "   - *Answer*: Match search intent first, place primary keywords naturally in titles/headings/intro, and never stuff awkward phrases.\n"
            "4. **How do you measure whether a piece of content actually succeeded?**\n"
            "   - *Answer*: Check organic traffic, time on page/scroll depth, sign-ups/conversions, and reduced support tickets (for docs).\n"
            "5. **Tell me about a piece of your writing that received tough editorial feedback—how did you revise it?**\n"
            "   - *Answer*: Separate ego from the draft, understand the reader gap highlighted, tighten structure, and verify alignment.\n"
            "6. **How do you simplify complex technical concepts without losing accuracy?**\n"
            "   - *Answer*: Start with an everyday analogy, show a concrete example, and have an engineer/SME review edge cases.\n"
            "7. **What makes an effective headline and opening paragraph?**\n"
            "   - *Answer*: Promise a specific, honest benefit in the headline and hook the reader's problem in the first two sentences.\n"
            "8. **How do you verify facts and avoid plagiarism when writing on unfamiliar topics?**\n"
            "   - *Answer*: Cross-check primary sources/official docs, synthesize in original structure, and cite data accurately.\n"
            "9. **How do you repurpose one flagship article or webinar across multiple channels?**\n"
            "   - *Answer*: Turn core insights into a LinkedIn carousel, short video script, newsletter summary, and FAQ snippet.\n"
            "10. **Which brand or publication do you think does content exceptionally well, and why?**\n"
            "   - *Answer*: Name a concrete example (e.g., Stripe Docs or Ahrefs Blog) and explain its clarity, examples, and voice."
        ),
    },
    "teacher": {
        "title": "Teacher / Educator / Corporate Trainer",
        "prep": (
            "1. **Lesson Planning**: Clear learning objectives, hook -> concept -> guided practice -> assessment.\n"
            "2. **Classroom / Session Management**: Engaging diverse learning speeds and handling disruptions constructively.\n"
            "3. **Demo Lesson**: Prepare a 5-10 minute interactive mini-lesson checking for understanding."
        ),
        "skills": (
            "1. **Pedagogy**: Curriculum design, differentiated instruction, formative assessment.\n"
            "2. **Facilitation**: Clear explanation, patience, active engagement, constructive feedback."
        ),
        "questions": (
            "1. **How do you structure a 45-minute lesson so students stay engaged from start to finish?**\n"
            "   - *Answer*: Start with a 5-min real-world hook, 15-min core concept, 15-min guided/hands-on activity, and 10-min recap + quick exit check.\n"
            "2. **How do you adapt when half the class understands quickly and the other half is struggling?**\n"
            "   - *Answer*: Use tiered exercises (extension challenges for fast finishers while giving small-group scaffolding to learners who need support).\n"
            "3. **How do you check for understanding during a lesson beyond asking \"Any questions?\"**\n"
            "   - *Answer*: Use quick polls, think-pair-share, cold-call recap, or 2-minute mini-problems.\n"
            "4. **A student or trainee is disengaged or disruptive — how do you address it respectfully?**\n"
            "   - *Answer*: Redirect calmly without public shaming, engage them with a task, and speak privately afterward to understand root causes.\n"
            "5. **How do you design fair assessments that test real understanding rather than rote memory?**\n"
            "   - *Answer*: Mix foundational checks with applied scenarios, \"explain why\" questions, and practical projects aligned to objectives.\n"
            "6. **Tell me about a lesson that didn't land as expected and how you adjusted it.**\n"
            "   - *Answer*: Describe noticing confusion, switching to a simpler analogy/visual, and re-testing understanding.\n"
            "7. **How do you give constructive feedback that builds a learner's confidence?**\n"
            "   - *Answer*: Praise specific effort/progress, pinpoint 1-2 actionable next steps, and express belief in improvement.\n"
            "8. **How do you integrate practical real-world examples or technology into your teaching?**\n"
            "   - *Answer*: Connect theory to real industry cases and interactive quizzes/simulations.\n"
            "9. **How do you collaborate with colleagues, parents, or stakeholders on learner progress?**\n"
            "   - *Answer*: Share objective observations early, align on support steps, and celebrate milestones.\n"
            "10. **Teach me a 2-minute concept from your subject right now as if I'm a beginner.**\n"
            "   - *Answer*: State one goal, explain with one simple analogy, give an example, and ask one check-in question."
        ),
    },
    "mechanical": {
        "title": "Mechanical / Manufacturing Engineer",
        "prep": (
            "1. **Core Mechanics & Thermofluids**: Stress-strain, bending moments, thermodynamics cycles, heat transfer, and fluid mechanics.\n"
            "2. **Design & Manufacturing**: GD&T, tolerances/fits, CNC machining, casting, injection molding, and FMEA.\n"
            "3. **CAD/CAE & Projects**: Walk through SolidWorks/AutoCAD/ANSYS projects with material selection and cost/safety trade-offs."
        ),
        "skills": (
            "1. **CAD / Simulation**: **SolidWorks**, AutoCAD, CATIA, **ANSYS** (FEA/CFD basics).\n"
            "2. **Engineering & Quality**: GD&T, Lean Manufacturing, Six Sigma, root-cause analysis (5-Why, Fishbone)."
        ),
        "questions": (
            "1. **Explain stress vs. strain, yield strength vs. ultimate tensile strength, and Factor of Safety.**\n"
            "   - *Answer*: Stress is load/area (`F/A`), strain is deformation ratio (`dL/L`). Yield strength marks permanent deformation; UTS is max load before fracture; Factor of Safety = `Strength / Design Stress`.\n"
            "2. **What is GD&T and why do clearances/interference fits matter in assembly?**\n"
            "   - *Answer*: Geometric Dimensioning & Tolerancing defines allowable form/position variation; clearance fits allow sliding/rotation, while interference fits lock press-fit parts.\n"
            "3. **Explain the First and Second Laws of Thermodynamics with an engine or HVAC example.**\n"
            "   - *Answer*: First Law: energy is conserved (`dU = Q - W`); Second Law: heat flows spontaneously hot-to-cold and no cyclic engine can reach 100% thermal efficiency.\n"
            "4. **Conduction vs. Convection vs. Radiation — how do you size a heat sink?**\n"
            "   - *Answer*: Conduction moves heat through solids, convection transfers it to moving air/fluid, radiation emits EM waves; size heat-sink surface area and fin spacing using thermal resistance.\n"
            "5. **What is FEA (Finite Element Analysis) and how do you validate boundary conditions and mesh convergence?**\n"
            "   - *Answer*: FEA splits geometry into finite elements to solve stress/thermal PDEs; refine mesh density until peak stress stabilizes and verify supports match real fixtures.\n"
            "6. **Compare CNC machining, 3D printing, and injection molding for prototyping vs. mass production.**\n"
            "   - *Answer*: 3D printing excels at rapid complex prototypes, CNC for tight-tolerance metal parts, and injection molding for low per-unit cost at high plastic volumes.\n"
            "7. **What is FMEA (Failure Mode and Effects Analysis) and how do you calculate RPN?**\n"
            "   - *Answer*: Systematic risk review scoring `RPN = Severity * Occurrence * Detection` to prioritize design/process safeguards.\n"
            "8. **Explain Bernoulli's principle and laminar vs. turbulent flow (Reynolds number).**\n"
            "   - *Answer*: Faster fluid flow lowers static pressure in steady inviscid flow; `Re < 2300` is smooth laminar flow, `Re > 4000` is turbulent mixing.\n"
            "9. **How do you select the right material (steel vs. aluminum vs. polymer) for a load-bearing part?**\n"
            "   - *Answer*: Compare strength-to-weight, stiffness, corrosion, fatigue, operating temperature, and manufacturing/material cost.\n"
            "10. **Walk through a mechanical design or manufacturing defect you analyzed and solved.**\n"
            "   - *Answer*: Explain root cause (5-Why/FEA), CAD/tolerance fix, and verification test result."
        ),
    },
    "civil": {
        "title": "Civil / Structural / Construction Engineer",
        "prep": (
            "1. **Structural Analysis & Materials**: Shear force/bending moment diagrams, concrete mix grades, rebar detailing, and soil mechanics.\n"
            "2. **Site & Project Execution**: BOQ/estimation, bar bending schedules, curing, quality tests (slump, cube crushing), and safety.\n"
            "3. **Codes & Software**: Local building codes, AutoCAD, STAAD.Pro/ETABS, and site coordination."
        ),
        "skills": (
            "1. **Design & Tools**: **AutoCAD**, **STAAD.Pro / ETABS**, MS Project / Primavera, surveying.\n"
            "2. **Site Engineering**: Structural estimation (BOQ), concrete/soil QA testing, construction safety."
        ),
        "questions": (
            "1. **Explain the slump test and compressive strength cube test (7-day vs. 28-day) for concrete.**\n"
            "   - *Answer*: Slump measures fresh concrete workability; 150mm cube crushing verifies strength (~65% at 7 days, ~99% design grade at 28 days).\n"
            "2. **What is the water-cement ratio and how does it affect strength and workability?**\n"
            "   - *Answer*: Lower w/c ratio increases compressive strength and durability (less capillary porosity), while higher w/c improves flowability—use plasticizers to keep w/c low.\n"
            "3. **Compare shallow foundations (isolated/raft) vs. deep foundations (piles) based on soil bearing capacity.**\n"
            "   - *Answer*: Use shallow footings when firm soil lies near surface; use raft for poor/uneven soil and deep piles when loads must transfer to deeper hard strata.\n"
            "4. **Why do we provide steel reinforcement in concrete, and what is concrete cover?**\n"
            "   - *Answer*: Concrete is strong in compression but weak in tension, so steel carries tensile forces; cover protects rebar from corrosion and fire.\n"
            "5. **Explain singly reinforced vs. doubly reinforced beams and shear stirrups.**\n"
            "   - *Answer*: Singly reinforced puts rebar only in the tension zone; doubly reinforced adds compression steel when beam depth is restricted; stirrups resist diagonal shear.\n"
            "6. **What is curing of concrete and why is it critical in the first 7-14 days?**\n"
            "   - *Answer*: Keeping concrete moist/temperature-controlled allows cement hydration to continue, preventing shrinkage cracks and strength loss.\n"
            "7. **How do you prepare a Bill of Quantities (BOQ) and track cost/schedule variance on site?**\n"
            "   - *Answer*: Take off quantities from drawings by item/unit, attach unit rates, and track planned vs. actual progress weekly.\n"
            "8. **What are the main causes of cracks or honeycombing in concrete, and how do you prevent them?**\n"
            "   - *Answer*: Poor compaction/vibration, improper w/c ratio, and weak curing; prevent with needle vibration, proper spacing, and timely curing.\n"
            "9. **Explain dead load, live load, wind load, and seismic load combinations.**\n"
            "   - *Answer*: Dead = permanent structure weight, Live = occupancy/movable loads, Wind/Seismic = lateral environmental loads factored per building code.\n"
            "10. **Describe a construction site challenge, survey error, or safety issue you resolved.**\n"
            "   - *Answer*: Describe the field issue, inspection/correction taken with contractors, and quality/safety verification."
        ),
    },
    "electrical": {
        "title": "Electrical / Electronics / Embedded Engineer",
        "prep": (
            "1. **Circuits & Power**: Ohm's/Kirchhoff's laws, AC/DC machines, transformers, power factor, and PCB basics.\n"
            "2. **Embedded & Microcontrollers**: C/C++, GPIO, interrupts, ADC/PWM, and protocols (UART, SPI, I2C, CAN).\n"
            "3. **Debugging & Safety**: Multimeter/oscilloscope troubleshooting, grounding, protection relays, and EMI."
        ),
        "skills": (
            "1. **Hardware & Tools**: Circuit analysis, PCB design (KiCad/Altium), oscilloscope/logic analyzer.\n"
            "2. **Embedded / Power**: Embedded C, RTOS, UART/SPI/I2C, MATLAB/Simulink, PLC/SCADA."
        ),
        "questions": (
            "1. **Compare UART, SPI, and I2C communication protocols (speed, wires, addressing).**\n"
            "   - *Answer*: UART is async 2-wire point-to-point; SPI is fast 4-wire full-duplex using chip-select lines; I2C is 2-wire (`SDA`/`SCL`) multi-device using 7/10-bit addresses.\n"
            "2. **Explain how a transformer works and why power is transmitted at high voltage.**\n"
            "   - *Answer*: Mutual electromagnetic induction steps AC voltage up/down; high transmission voltage reduces current for the same power, minimizing `I^2 R` line losses.\n"
            "3. **What is power factor, why does low power factor penalize systems, and how do you correct it?**\n"
            "   - *Answer*: Ratio of real power (`kW`) to apparent power (`kVA`); low PF wastes current capacity and is corrected using capacitor banks.\n"
            "4. **Explain interrupts vs. polling in microcontrollers and why ISRs should stay short.**\n"
            "   - *Answer*: Polling checks pins repeatedly; interrupts trigger immediately on hardware events. Keep ISRs short (set flags/buffers) so other tasks/interrupts aren't starved.\n"
            "5. **How does a buck/boost DC-DC converter compare to a linear voltage regulator (LDO)?**\n"
            "   - *Answer*: Switching converters (buck/boost) achieve high efficiency (85-95%) across wide voltage drops; LDOs are low-noise and simple but dissipate excess voltage as heat.\n"
            "6. **AC induction motor vs. BLDC motor — where do you use each?**\n"
            "   - *Answer*: Induction motors are rugged and low-cost for industrial pumps/fans; BLDC motors offer high efficiency, torque density, and precise speed control (EVs/drones).\n"
            "7. **What is debouncing for hardware switches and how do you implement it in hardware or firmware?**\n"
            "   - *Answer*: Mechanical contacts bounce briefly causing false edges; filter using an RC low-pass network or a 10-20ms timer check in firmware.\n"
            "8. **Explain Nyquist sampling theorem and ADC resolution.**\n"
            "   - *Answer*: Sample at more than `2x` the highest signal frequency to avoid aliasing; N-bit ADC divides reference voltage into `2^N` discrete steps.\n"
            "9. **How do you debug a board that draws excessive current or fails to boot?**\n"
            "   - *Answer*: Check shorts on power rails with a multimeter, verify supply voltages/clocks on an oscilloscope, and isolate subsystems step-by-step.\n"
            "10. **Walk through an embedded or electrical hardware project you designed and tested.**\n"
            "   - *Answer*: Cover schematic/firmware architecture, power budget, bench testing, and bug fixes."
        ),
    },
    "supply_chain": {
        "title": "Supply Chain / Logistics / Procurement Specialist",
        "prep": (
            "1. **Inventory & Forecasting**: Safety stock, EOQ, ABC/XYZ analysis, lead time variability, and bullwhip effect.\n"
            "2. **Procurement & Vendor Management**: RFQ/RFP, supplier evaluation, negotiation, and Incoterms.\n"
            "3. **Logistics & Metrics**: OTIF (On-Time In-Full), inventory turnover, freight optimization, and ERP/Excel."
        ),
        "skills": (
            "1. **Operations**: Demand planning, inventory optimization, vendor negotiation, logistics routing.\n"
            "2. **Tools**: **Excel**, SAP/Oracle ERP, SQL/Power BI for supply KPIs."
        ),
        "questions": (
            "1. **What is the bullwhip effect in supply chains and how do you minimize it?**\n"
            "   - *Answer*: Small retail demand swings amplify up the chain into huge factory swings; reduce by sharing live POS demand data, smaller order batches, and shorter lead times.\n"
            "2. **Explain safety stock, reorder point (ROP), and Economic Order Quantity (EOQ).**\n"
            "   - *Answer*: Safety stock buffers demand/lead-time spikes; `ROP = (Daily Demand * Lead Time) + Safety Stock`; EOQ minimizes total ordering + holding cost.\n"
            "3. **How do you balance holding costs against stockout risk for seasonal demand?**\n"
            "   - *Answer*: Segment SKUs by margin/criticality (ABC), hold higher service levels on A-items, and arrange flexible supplier capacity pre-season.\n"
            "4. **How do you evaluate and onboard a new supplier (cost, quality, lead time, resilience)?**\n"
            "   - *Answer*: Score total landed cost, defect rate, lead-time reliability, financial health, and backup capacity via audits/trial orders.\n"
            "5. **A key vendor warns of a 3-week raw material delay — what immediate actions do you take?**\n"
            "   - *Answer*: Check current safety stock, split/expedite partial shipments, activate backup suppliers, and alert production/sales early.\n"
            "6. **Explain ABC inventory classification and FIFO vs. LIFO / FEFO.**\n"
            "   - *Answer*: ABC ranks items by value contribution (A = top ~80%); FIFO ships oldest stock first, FEFO ships earliest-expiring stock first (pharma/food).\n"
            "7. **What KPIs matter most in logistics (OTIF, inventory turnover, days of supply, freight cost/unit)?**\n"
            "   - *Answer*: Track On-Time In-Full (OTIF), inventory turns, stockout rate, lead-time variance, and freight cost as % of sales.\n"
            "8. **How do you negotiate better payment terms or volume discounts without hurting supplier quality?**\n"
            "   - *Answer*: Offer longer forecast commitments or consolidated SKUs in exchange for tiered pricing or extended net terms.\n"
            "9. **What are Incoterms (e.g., FOB vs. CIF vs. DDP) and why do they matter?**\n"
            "   - *Answer*: Global trade rules defining who pays freight, insurance, customs, and where risk transfers (`FOB` = at port loading; `DDP` = seller delivers duty-paid).\n"
            "10. **Describe a time you cut lead time, waste, or procurement cost in a project or operation.**\n"
            "   - *Answer*: Share baseline metrics, vendor/routing change made, and exact % savings achieved."
        ),
    },
    "healthcare_doctor": {
        "title": "Doctor / Physician / Medical Officer",
        "prep": (
            "1. **Clinical Reasoning & Triage**: Differential diagnosis, red-flag symptom recognition, and evidence-based guidelines.\n"
            "2. **Patient Communication & Ethics**: Breaking difficult news empathetically, informed consent, and confidentiality.\n"
            "3. **Hospital Scenarios**: High-pressure emergency prioritization, multidisciplinary teamwork, and clinical audits."
        ),
        "skills": (
            "1. **Clinical**: History taking, physical examination, differential diagnosis, emergency stabilization.\n"
            "2. **Professional**: Empathetic patient communication, medical ethics, EHR documentation, teamwork."
        ),
        "questions": (
            "1. **Walk through how you triage and stabilize a patient presenting with acute chest pain or shortness of breath.**\n"
            "   - *Answer*: Assess ABCDE (airway, breathing, circulation) immediately, get vitals/12-lead ECG/oxygen/IV access, and rule out life-threatening causes (ACS, PE, pneumothorax).\n"
            "2. **How do you communicate a serious diagnosis or uncertain prognosis empathetically to a patient and family?**\n"
            "   - *Answer*: Use a quiet private setting (SPIKES framework): assess what they know, give clear compassionate facts without jargon, allow emotion, and outline next steps.\n"
            "3. **Describe a clinical case where your initial diagnosis changed after reviewing labs or imaging.**\n"
            "   - *Answer*: Show intellectual humility, explain the unexpected finding, how you revised the care plan quickly, and patient outcome.\n"
            "4. **How do you handle a patient who refuses recommended life-saving treatment?**\n"
            "   - *Answer*: Confirm decision-making capacity, explore their fears/misconceptions empathetically, explain risks clearly, respect autonomy, and document informed refusal.\n"
            "5. **How do you prioritize care when managing multiple unstable patients during a busy night shift?**\n"
            "   - *Answer*: Triage by immediate acuity/ABC stability, delegate appropriate tasks to nurses/residents, and escalate early to seniors when needed.\n"
            "6. **What steps do you take to prevent medication errors and hospital-acquired infections?**\n"
            "   - *Answer*: Double-check allergies/renal dosing/clear orders, follow strict hand hygiene, sterile line bundles, and antibiotic stewardship.\n"
            "7. **Describe a time you disagreed with a senior clinician or colleague on a care plan—how did you handle it?**\n"
            "   - *Answer*: Present objective patient data/guidelines respectfully in private, prioritizing patient safety over ego.\n"
            "8. **How do you stay current with updated clinical guidelines and medical research?**\n"
            "   - *Answer*: Follow peer-reviewed summaries, specialty society updates, and case conferences.\n"
            "9. **How do you manage stress, fatigue, and decision accuracy during long shifts?**\n"
            "   - *Answer*: Use structured checklists, clear handovers, brief resets, and team cross-checks.\n"
            "10. **What motivates you to practice in this specialty / hospital setting?**\n"
            "   - *Answer*: Connect patient care values, clinical curiosity, and team learning culture."
        ),
    },
    "nursing": {
        "title": "Registered Nurse / Healthcare Caregiver",
        "prep": (
            "1. **Patient Safety & Clinical Care**: Vital signs interpretation, medication administration (5/7 rights), infection control, and triage.\n"
            "2. **Communication & Empathy**: Calming anxious patients/families, clear SBAR handovers with doctors.\n"
            "3. **Situational Judgment**: Handling sudden patient deterioration, understaffed shifts, and ethical care."
        ),
        "skills": (
            "1. **Clinical**: Patient assessment, IV/medication safety, wound care, emergency response (BLS/ACLS).\n"
            "2. **Care & Coordination**: Compassion, SBAR clinical communication, EHR charting, resilience."
        ),
        "questions": (
            "1. **Walk through the Rights of Medication Administration and what you do if an order looks unsafe.**\n"
            "   - *Answer*: Verify right patient, drug, dose, route, time, reason, and documentation; hold the medication if unsafe and clarify immediately with the prescriber.\n"
            "2. **A patient's oxygen saturation drops suddenly and they become confused — what are your first steps?**\n"
            "   - *Answer*: Assess airway/breathing, sit patient upright, check probe/oxygen tubing, apply prescribed supplemental O2, take full vitals, and alert the physician immediately.\n"
            "3. **How do you structure a clear SBAR handover to an on-call physician?**\n"
            "   - *Answer*: **S**ituation (patient & urgent change), **B**ackground (diagnosis/meds), **A**ssessment (vitals/findings), **R**ecommendation (action/review requested).\n"
            "4. **How do you comfort a distressed patient or an upset family member demanding immediate answers?**\n"
            "   - *Answer*: Listen calmly, acknowledge their concern, provide honest updates within your scope, and connect them with the physician if needed.\n"
            "5. **How do you prioritize four patients when two need pain medication, one needs discharge, and one has a fever spike?**\n"
            "   - *Answer*: Assess the fever-spike patient first (possible sepsis/instability), then treat acute pain, and complete routine discharge afterward.\n"
            "6. **What protocols do you follow for fall prevention and infection control?**\n"
            "   - *Answer*: Bed low/locked, call bell in reach, non-skid socks, risk rounding; strict hand hygiene and PPE/sterile technique.\n"
            "7. **Tell me about a time a mistake or near-miss happened on your unit—how was it handled?**\n"
            "   - *Answer*: Emphasize immediate patient check, transparent reporting, and system safeguards added.\n"
            "8. **How do you protect patient privacy (HIPAA/confidentiality) in busy wards?**\n"
            "   - *Answer*: Lock screens, speak softly in shared spaces, and share records strictly with the care team.\n"
            "9. **How do you prevent burnout while maintaining empathy during back-to-back shifts?**\n"
            "   - *Answer*: Lean on shift teamwork, take structured breaks, and maintain healthy recovery habits.\n"
            "10. **Why did you choose nursing and what kind of ward or care team do you thrive in?**\n"
            "   - *Answer*: Highlight hands-on patient advocacy, calm teamwork, and continuous clinical growth."
        ),
    },
    "pharmacy": {
        "title": "Pharmacist / Clinical & Biotech Researcher",
        "prep": (
            "1. **Pharmacology & Safety**: Drug-drug interactions, contraindications, dosing calculations, and adverse event reporting.\n"
            "2. **Regulatory & Quality**: GMP/GLP/GCP standards, prescription verification, and controlled-substance compliance.\n"
            "3. **Patient Counseling**: Explaining side effects, adherence, and OTC safety clearly."
        ),
        "skills": (
            "1. **Domain**: Pharmacology, dosage calculation, drug interaction screening, GMP/GCP compliance.\n"
            "2. **Communication**: Patient counseling, physician clarification, meticulous accuracy."
        ),
        "questions": (
            "1. **How do you verify a prescription for potential drug-drug interactions, allergies, and renal dosing adjustments?**\n"
            "   - *Answer*: Cross-check patient profile/eGFR/allergies, screen CYP/pharmacodynamic interactions, and confirm weight/age-appropriate dosing before dispensing.\n"
            "2. **A physician writes a dose that appears 10x higher than standard — what steps do you take?**\n"
            "   - *Answer*: Pause dispensing politely, contact the prescriber directly to verify intent, document the clarification, and only dispense once confirmed.\n"
            "3. **How do you counsel a patient starting a medication with strict timing or side-effect warnings?**\n"
            "   - *Answer*: Explain purpose, exact timing (with/without food), common vs. red-flag side effects, and use teach-back to confirm understanding.\n"
            "4. **Explain pharmacokinetics (ADME: Absorption, Distribution, Metabolism, Excretion) vs. pharmacodynamics.**\n"
            "   - *Answer*: Pharmacokinetics is what the body does to the drug (ADME); pharmacodynamics is what the drug does to the body (receptors/mechanism/effect).\n"
            "5. **What is the difference between GMP, GLP, and GCP in pharmaceutical/clinical work?**\n"
            "   - *Answer*: GMP governs manufacturing quality, GLP governs non-clinical lab studies, and GCP protects human clinical trial subjects and data integrity.\n"
            "6. **How do you handle a customer insisting on an antibiotic or controlled drug without a valid prescription?**\n"
            "   - *Answer*: Refuse respectfully citing safety/legal regulations, explain resistance/health risks, and offer safe OTC relief or doctor referral.\n"
            "7. **How do you prevent look-alike/sound-alike dispensing errors in a busy pharmacy or lab?**\n"
            "   - *Answer*: Use Tall Man lettering, barcode scanning, separate shelf storage, and a final double-check.\n"
            "8. **Explain therapeutic index and why narrow therapeutic index drugs require close monitoring.**\n"
            "   - *Answer*: Ratio of toxic dose to effective dose (`TD50/ED50`); small changes (e.g., warfarin, lithium, digoxin) risk toxicity or failure.\n"
            "9. **How do you stay updated on newly approved drugs, recalls, and safety alerts?**\n"
            "   - *Answer*: Review FDA/regulatory safety bulletins, clinical pharmacy digests, and continuing education.\n"
            "10. **Describe a time your attention to detail caught an error before it reached a patient.**\n"
            "   - *Answer*: Explain the mismatch caught during verification, physician resolution, and patient safety saved."
        ),
    },
    "legal": {
        "title": "Lawyer / Legal Associate / Paralegal",
        "prep": (
            "1. **Core Law & Drafting**: Contract clauses (indemnity, liability caps, termination, IP), legal research, and statutory interpretation.\n"
            "2. **Case Analysis (IRAC)**: Issue, Rule, Application, Conclusion — practice structuring crisp legal memos.\n"
            "3. **Client & Negotiation Skills**: Translating legal risk into practical business or client options."
        ),
        "skills": (
            "1. **Legal Craft**: Legal research, contract drafting/review, compliance, case preparation.\n"
            "2. **Advocacy**: Persuasive writing, negotiation, attention to detail, client confidentiality."
        ),
        "questions": (
            "1. **Walk through how you analyze a legal problem using the IRAC framework.**\n"
            "   - *Answer*: State the exact legal **I**ssue, cite the governing **R**ule/statute/precedent, **A**pply facts to both sides of the rule, and reach a clear **C**onclusion.\n"
            "2. **What are the essential elements of a valid contract, and what makes a clause unenforceable?**\n"
            "   - *Answer*: Offer, acceptance, consideration, mutual intent, capacity, and legality; clauses fail if unconscionable, illegal, vague, or against public policy.\n"
            "3. **Explain indemnification, limitation of liability, and force majeure clauses in commercial contracts.**\n"
            "   - *Answer*: Indemnity shifts third-party claim losses; liability caps limit maximum damages; force majeure excuses delays caused by unforeseeable events beyond control.\n"
            "4. **How do you conduct thorough legal research and verify whether a precedent is still good law?**\n"
            "   - *Answer*: Start with primary statutes/cases, cross-check citators (Shepardize/KeyCite) for reversals, and verify jurisdiction.\n"
            "5. **A client wants to move fast and ignore a compliance risk — how do you advise them?**\n"
            "   - *Answer*: Explain concrete legal/financial penalties clearly, lay out compliant fast-track alternatives, and document written advice.\n"
            "6. **How do you manage tight court/filing deadlines across multiple active matters?**\n"
            "   - *Answer*: Maintain a central docket calendar with internal 7-day/48-hour buffers and prioritize statutory non-extendable deadlines.\n"
            "7. **Explain attorney-client privilege and how confidentiality can accidentally be waived.**\n"
            "   - *Answer*: Protects confidential legal-advice communications between counsel and client; sharing with unnecessary third parties or unsecure channels waives it.\n"
            "8. **How do you negotiate a high-risk clause with opposing counsel without stalling the deal?**\n"
            "   - *Answer*: Focus on real underlying risk, trade lower-priority points, and propose balanced mutual wording.\n"
            "9. **Describe a complex legal memo, brief, or contract you drafted and what feedback improved it.**\n"
            "   - *Answer*: Highlight precision, eliminating ambiguity, and structuring executive takeaways upfront.\n"
            "10. **Which recent legal or regulatory development in your practice area interests you most?**\n"
            "   - *Answer*: Discuss one current ruling/regulation (e.g., AI IP/data privacy) and its practical impact on clients."
        ),
    },
    "government_policy": {
        "title": "Civil Services / Public Policy / Government Candidate",
        "prep": (
            "1. **Current Affairs & Governance**: Constitutional basics, public institutions, economic indicators, and flagship schemes.\n"
            "2. **Ethical & Administrative Case Studies**: Balancing legality, public welfare, transparency, and resource constraints.\n"
            "3. **Structured Speaking**: Practice balanced, non-partisan answers (pros, cons, and actionable way forward)."
        ),
        "skills": (
            "1. **Knowledge**: Constitutional governance, economics, social policy, current events.\n"
            "2. **Leadership**: Ethical judgment, calm articulation, crisis administration, data-backed policy design."
        ),
        "questions": (
            "1. **Why do you want to join public service / civil administration instead of the private sector?**\n"
            "   - *Answer*: Highlight long-term societal impact, scale of public problem solving, and commitment to constitutional values.\n"
            "2. **Case Study: You face political or local pressure to bend a procurement rule for a good cause — what do you do?**\n"
            "   - *Answer*: Uphold statutory rules politely, document decisions transparently, and explore lawful fast-track mechanisms instead.\n"
            "3. **How do you evaluate whether a public welfare scheme is actually reaching its target beneficiaries?**\n"
            "   - *Answer*: Combine audit trails/DBT telemetry with independent field verification and beneficiary feedback.\n"
            "4. **How should governments balance rapid infrastructure/industrial growth with environmental sustainability?**\n"
            "   - *Answer*: Enforce rigorous impact assessments, green offsets/renewables, and transparent compliance monitoring.\n"
            "5. **What are the biggest challenges in implementing digital governance in rural or underserved areas?**\n"
            "   - *Answer*: Connectivity gaps, digital literacy, local-language UX, and assisted citizen service centers.\n"
            "6. **Explain the difference between fiscal policy and monetary policy with current examples.**\n"
            "   - *Answer*: Fiscal policy is government spending & taxation (budget); monetary policy is central bank interest rates & money supply.\n"
            "7. **How would you handle misinformation or panic during a local flood or public health emergency?**\n"
            "   - *Answer*: Establish one verified daily bulletin channel, deploy local leaders, and act visibly on rumors quickly.\n"
            "8. **Discuss one major recent policy reform: what worked well and what still needs improvement?**\n"
            "   - *Answer*: Give a balanced view citing measurable successes, implementation gaps, and practical fixes.\n"
            "9. **How do you resolve conflict between two government departments with overlapping mandates?**\n"
            "   - *Answer*: Convene joint review anchored to shared citizen outcomes and clarify SOP ownership.\n"
            "10. **Tell me about a leadership or community initiative you organized and what you learned.**\n"
            "   - *Answer*: Share how you mobilized volunteers, managed constraints, and delivered measurable benefit."
        ),
    },
    "hospitality": {
        "title": "Hospitality / Hotel & Tourism Manager",
        "prep": (
            "1. **Guest Experience & Service Standards**: Warm welcome, anticipatory service, handling VIPs, and recovery after complaints.\n"
            "2. **Operations & Revenue**: Occupancy rate, ADR, RevPAR, front-office/F&B coordination, and housekeeping standards.\n"
            "3. **Scenario Practice**: Overbooking, noisy guests, billing disputes, and peak-season staffing."
        ),
        "skills": (
            "1. **Service**: Guest relations, service recovery, cultural awareness, poise under pressure.\n"
            "2. **Operations**: PMS systems, F&B/front-office coordination, RevPAR/ADR metrics, team scheduling."
        ),
        "questions": (
            "1. **A room reservation was accidentally overbooked on a sold-out night — how do you handle the guest?**\n"
            "   - *Answer*: Apologize sincerely in private, arrange an upgrade or comparable partner hotel with covered transport, and add a thoughtful recovery gesture.\n"
            "2. **Explain Occupancy Rate, ADR (Average Daily Rate), and RevPAR.**\n"
            "   - *Answer*: Occupancy = sold/available rooms; ADR = room revenue / sold rooms; RevPAR = Occupancy * ADR (overall revenue efficiency).\n"
            "3. **How do you turn a negative guest review into a loyal repeat customer?**\n"
            "   - *Answer*: Respond promptly without defensiveness, take ownership, fix the operational gap, and invite them back personally.\n"
            "4. **Two staff members argue near the lobby during check-in rush — how do you intervene?**\n"
            "   - *Answer*: Move both calmly back-of-house immediately, keep lobby seamless for guests, and mediate afterward.\n"
            "5. **How do you maintain high service consistency across front desk, housekeeping, and F&B?**\n"
            "   - *Answer*: Daily shift briefings, clear checklists, and shared PMS guest preference notes.\n"
            "6. **How do you upsell room upgrades or dining packages naturally without annoying guests?**\n"
            "   - *Answer*: Tailor suggestions to their trip reason (anniversary, business travel) focusing on added value.\n"
            "7. **What food safety, hygiene, and emergency protocols should every hospitality staff member know?**\n"
            "   - *Answer*: HACCP temperature/cross-contamination controls, allergen awareness, fire evacuation, and basic first aid.\n"
            "8. **How do you handle a guest complaining about slow service or wrong billing?**\n"
            "   - *Answer*: Listen actively, verify and correct the bill immediately, apologize, and restore goodwill.\n"
            "9. **How do you motivate shift teams during holidays and peak tourist seasons?**\n"
            "   - *Answer*: Lead from the floor, rotate fair breaks, recognize standout hustle, and brief clearly.\n"
            "10. **What does exceptional hospitality mean to you, with an example you experienced or delivered?**\n"
            "   - *Answer*: Anticipating unstated needs with genuine warmth and personal care."
        ),
    },
    "aviation": {
        "title": "Aviation / Cabin Crew / Airport Operations",
        "prep": (
            "1. **Safety First**: Emergency procedures, pre-flight checks, medical/turbulence response, and regulatory compliance.\n"
            "2. **Passenger Care & Grooming**: Calm demeanor, clear announcements, helping anxious flyers, and conflict de-escalation.\n"
            "3. **Team Coordination**: Crew Resource Management (CRM), turnaround punctuality, and clear briefings."
        ),
        "skills": (
            "1. **Safety & Ops**: Emergency readiness, Crew Resource Management, turnaround coordination.\n"
            "2. **Service**: Poise, empathy, clear communication, cultural sensitivity, stress resilience."
        ),
        "questions": (
            "1. **What is the primary role of cabin crew / airport operations: hospitality or safety, and why?**\n"
            "   - *Answer*: Safety is always primary—warm hospitality elevates the journey, but regulatory safety and emergency readiness protect lives.\n"
            "2. **A passenger refuses to fasten their seatbelt or stow luggage before takeoff — how do you handle it?**\n"
            "   - *Answer*: Stay polite yet firm, explain it is a mandatory safety regulation for everyone's protection, and escalate to the lead/captain if non-compliant.\n"
            "3. **How do you assist an anxious first-time flyer or a passenger with a medical issue mid-flight?**\n"
            "   - *Answer*: Reassure calmly for anxiety; for medical events, assess symptoms, call for onboard medical assistance, alert cockpit, and use first-aid kit.\n"
            "4. **Explain Crew Resource Management (CRM) and why clear communication matters in emergencies.**\n"
            "   - *Answer*: CRM uses every crew member's situational awareness and clear cross-checks to prevent human error under stress.\n"
            "5. **How do you handle a major flight delay with frustrated passengers at the boarding gate?**\n"
            "   - *Answer*: Give honest proactive updates, show empathy, prioritize vulnerable passengers, and coordinate rebooking smoothly.\n"
            "6. **How do you adapt quickly when paired with a brand-new crew on a tight turnaround?**\n"
            "   - *Answer*: Follow standard briefing protocols, introduce warmly, and confirm exact safety/service role splits.\n"
            "7. **What do you do if you notice a minor safety or equipment discrepancy during pre-flight checks?**\n"
            "   - *Answer*: Never overlook it—report immediately per checklist to the purser/engineer before boarding.\n"
            "8. **How do you manage jet lag, irregular schedules, and staying alert on long-haul duties?**\n"
            "   - *Answer*: Disciplined rest blocks, hydration, light nutrition, and pre-duty checklists.\n"
            "9. **Tell me about a time you resolved a tense customer situation calmly.**\n"
            "   - *Answer*: Show active listening, de-escalation tone, and practical resolution.\n"
            "10. **Why do you want to work in aviation and with this airline/airport specifically?**\n"
            "   - *Answer*: Connect safety culture, service excellence, and pride in representing the brand."
        ),
    },
    "real_estate": {
        "title": "Real Estate / Property Management Specialist",
        "prep": (
            "1. **Market & Valuation Basics**: Local price per sq ft, rental yield, cap rate, comparables, and zoning basics.\n"
            "2. **Client Advisory & Negotiation**: Qualifying buyers/tenants, property tours, lease terms, and closing.\n"
            "3. **Property Ops**: Maintenance coordination, tenant retention, and legal documentation."
        ),
        "skills": (
            "1. **Advisory**: Market valuation, negotiation, client discovery, lease/sale documentation.\n"
            "2. **Operations**: CRM pipeline, property inspection, vendor/tenant coordination."
        ),
        "questions": (
            "1. **How do you estimate a fair market price or rent for a property using comparables?**\n"
            "   - *Answer*: Compare 3-5 recent similar transactions in the same micro-market adjusted for floor, age, amenities, and condition.\n"
            "2. **Explain Rental Yield and Cap Rate in simple terms.**\n"
            "   - *Answer*: Gross Rental Yield = `Annual Rent / Price`; Cap Rate = `Net Operating Income (NOI) / Property Value`.\n"
            "3. **A buyer loves a property but feels it's 10% overpriced — how do you handle the negotiation?**\n"
            "   - *Answer*: Back value with comparable data, explore non-price terms (closing timeline, repairs), and bridge buyer-seller expectations.\n"
            "4. **How do you qualify whether a prospect is a serious buyer vs. just browsing?**\n"
            "   - *Answer*: Ask about budget/pre-approval, target move-in timeline, must-have locations, and decision makers.\n"
            "5. **What legal and title checks are essential before closing a property transaction?**\n"
            "   - *Answer*: Clear title/encumbrance check, occupancy/completion certificates, tax receipts, and valid authority of seller.\n"
            "6. **How do you handle a tenant reporting an urgent maintenance issue or disputing a deposit?**\n"
            "   - *Answer*: Dispatch emergency repair fast for habitability issues; rely on move-in/move-out photo checklists for fair deposit deductions.\n"
            "7. **How do you generate consistent property leads in a slow market?**\n"
            "   - *Answer*: Nurture past clients/referrals, publish hyper-local market updates, and partner with relocation/mortgage contacts.\n"
            "8. **What factors matter most to residential buyers vs. commercial investors?**\n"
            "   - *Answer*: Residential prioritizes lifestyle, schools, and commute; commercial focuses on cap rate, lease length, and tenant credit.\n"
            "9. **How do you build long-term referrals after a deal closes?**\n"
            "   - *Answer*: Check in post-move, share trusted vendor contacts, and send annual valuation updates.\n"
            "10. **Describe a deal or negotiation you closed (or saved) through preparation.**\n"
            "   - *Answer*: Explain the obstacle, creative compromise found, and satisfied client outcome."
        ),
    },
    "retail": {
        "title": "Retail Store / Merchandising Manager",
        "prep": (
            "1. **Store KPIs**: Footfall, conversion rate, average basket size, sell-through rate, shrinkage, and sales/sq ft.\n"
            "2. **Visual Merchandising & Stock**: Planograms, seasonal displays, stock replenishment, and fast/slow movers.\n"
            "3. **Floor Leadership**: Shift rostering, coaching associates, and handling peak weekend rushes."
        ),
        "skills": (
            "1. **Retail Ops**: Inventory control, visual merchandising, shrinkage reduction, POS reporting.\n"
            "2. **Leadership**: Floor coaching, customer service recovery, target-driven scheduling."
        ),
        "questions": (
            "1. **Store footfall is up 20%, but sales are flat — what could be wrong and how do you fix it?**\n"
            "   - *Answer*: Check conversion bottlenecks—stockouts on hero sizes, long billing queues, weak floor greeting, or pricing display clarity.\n"
            "2. **Explain conversion rate, average transaction value (ATV), and sell-through rate.**\n"
            "   - *Answer*: Conversion = `Buyers / Visitors`; ATV = `Total Sales / Transactions`; Sell-through = `Units Sold / Units Received`.\n"
            "3. **How do you reduce inventory shrinkage (theft, damage, billing errors) without hurting shopping experience?**\n"
            "   - *Answer*: Train attentive floor greeting, optimize sightlines/EAS tags, audit cycle counts weekly, and tighten POS voids.\n"
            "4. **How do you coach a sales associate who is polite but struggles to close add-on sales?**\n"
            "   - *Answer*: Role-play open discovery questions and natural pairing suggestions (\"This pairs great with...\") during slow hours.\n"
            "5. **How do you plan stock levels and staff shifts ahead of a major festival or holiday sale?**\n"
            "   - *Answer*: Analyze prior year peak hours, front-load hero SKU stock, and schedule top closers during peak traffic windows.\n"
            "6. **What visual merchandising principles make a storefront or aisle convert better?**\n"
            "   - *Answer*: Eye-level hero placement, clean color blocking, clear signage/pricing, and cross-merchandising.\n"
            "7. **A customer demands a refund without a receipt past the return window — how do you respond?**\n"
            "   - *Answer*: Check loyalty/POS lookup if possible; politely explain policy and offer store credit/exchange if authorized.\n"
            "8. **How do you handle slow-moving or dead stock taking up shelf space?**\n"
            "   - *Answer*: Reposition to higher-visibility zones, bundle with fast movers, or run targeted markdowns early.\n"
            "9. **How do you run a quick 10-minute morning huddle to align your store team?**\n"
            "   - *Answer*: Share yesterday's wins, today's sales target, top promos, and clear zone assignments.\n"
            "10. **Tell me about a time you turned around an underperforming metric or busy shift.**\n"
            "   - *Answer*: Share the metric gap, floor action taken, and measurable lift."
        ),
    },
    "architecture": {
        "title": "Architect / Interior Designer",
        "prep": (
            "1. **Portfolio Storytelling**: Present 2-3 projects covering site context, concept, spatial flow, materials, and detailing.\n"
            "2. **Technical & Codes**: Building bye-laws, setbacks, FAR/FSI, daylighting, ventilation, and MEP coordination.\n"
            "3. **Client & Budget Balance**: Translating aesthetic vision within structural and budget limits."
        ),
        "skills": (
            "1. **Design & BIM**: **AutoCAD**, **Revit**, SketchUp, Rhino, Lumion/V-Ray, Photoshop.\n"
            "2. **Execution**: Space planning, material specs, working drawings, site supervision, sustainability."
        ),
        "questions": (
            "1. **Walk me through a project in your portfolio: what was the site constraint and how did your design solve it?**\n"
            "   - *Answer*: Describe climate/plot/circulation constraints, your spatial concept, and how daylight/program flowed cleanly.\n"
            "2. **How do you balance a client's aesthetic ambitions with a tight construction budget?**\n"
            "   - *Answer*: Spend budget on high-impact touchpoints (facade, entry, lighting) and value-engineer hidden finishes.\n"
            "3. **Explain passive design strategies (orientation, cross-ventilation, shading) for sustainable buildings.**\n"
            "   - *Answer*: Orient long facades north/south, add overhangs/louvers against harsh sun, and align openings for cross-breezes.\n"
            "4. **How do you coordinate architectural drawings with structural and MEP (plumbing/electrical/HVAC) consultants?**\n"
            "   - *Answer*: Overlay BIM/CAD layers early to catch beam-duct clashes, shaft alignments, and ceiling heights before site execution.\n"
            "5. **What is FAR/FSI, setback, and ground coverage, and how do they shape massing?**\n"
            "   - *Answer*: Setbacks keep perimeter open, ground coverage limits footprint, and FAR/FSI (`Total Built Area / Plot Area`) caps total floor area.\n"
            "6. **How do you choose interior materials for durability, acoustics, lighting, and maintenance?**\n"
            "   - *Answer*: Match traffic wear-rating, slip resistance, acoustic absorption, and cleanability to each room's function.\n"
            "7. **A contractor executes a detail differently on site than what was drawn — how do you handle it?**\n"
            "   - *Answer*: Inspect immediately, verify structural/aesthetic impact, issue an RFI/revised sketch, and rectify non-compliant work.\n"
            "8. **How do you design spaces that are universally accessible (ramps, clearances, wayfinding)?**\n"
            "   - *Answer*: Follow 1:12 ramp slopes, 1500mm turning radii, tactile/clear signage, and step-free thresholds.\n"
            "9. **Which building or designer inspires your work, and what design principle do you borrow from them?**\n"
            "   - *Answer*: Cite a specific precedent and explain how light, materiality, or human scale informs your own work.\n"
            "10. **How do you handle a client rejecting a concept you spent weeks developing?**\n"
            "   - *Answer*: Listen objectively to pinpoint the gap in their brief, extract what worked, and iterate decisively."
        ),
    },
    "journalism_media": {
        "title": "Journalist / PR / Media & Video Producer",
        "prep": (
            "1. **Story Pitching & Verification**: Prepare 3 sharp story pitches with angles, sources, and audience relevance.\n"
            "2. **Interviewing & Ethics**: Fact-checking, unbiased framing, right of reply, and deadline discipline.\n"
            "3. **Digital Storytelling**: Short-form vs. long-form hooks, editing pacing, and audience retention metrics."
        ),
        "skills": (
            "1. **Editorial**: Research, interviewing, sharp writing/scripting, fact-checking, media ethics.\n"
            "2. **Production**: Video/audio editing (Premiere/DaVinci), social distribution, PR pitching."
        ),
        "questions": (
            "1. **Pitch a timely story or campaign idea for our audience in 60 seconds.**\n"
            "   - *Answer*: State the timely hook, human angle, 2 credible sources/visuals, and why our audience cares right now.\n"
            "2. **How do you verify a breaking story or unconfirmed tip before publishing under deadline pressure?**\n"
            "   - *Answer*: Corroborate with at least two independent primary sources, check metadata/documents, and seek right of reply.\n"
            "3. **How do you ask tough interview questions while keeping a source willing to talk?**\n"
            "   - *Answer*: Build rapport with open background questions first, listen closely, then ask fair, fact-backed accountability questions calmly.\n"
            "4. **What makes a great 5-second hook in video or digital journalism?**\n"
            "   - *Answer*: Open with an intriguing visual, bold question, or immediate stake rather than a slow logo intro.\n"
            "5. **How do you handle an error after publication or a crisis PR situation?**\n"
            "   - *Answer*: Correct transparently and promptly with a clear note; in PR, acknowledge facts quickly and state corrective actions.\n"
            "6. **Explain how you keep reporting fair, accurate, and free from personal bias.**\n"
            "   - *Answer*: Use neutral attribution, represent relevant viewpoints proportionally, and verify data independently.\n"
            "7. **How do you turn dry data or a complex policy report into a compelling human story?**\n"
            "   - *Answer*: Lead with one real person affected by the trend, then zoom out to the data proving the broader pattern.\n"
            "8. **What analytics (watch time, retention, CTR, shares) guide your editorial decisions?**\n"
            "   - *Answer*: Look at retention drop-off curves, completion rate, CTR, and meaningful shares to refine pacing and framing.\n"
            "9. **Tell me about a story or production where everything went wrong on shoot day—how did you deliver?**\n"
            "   - *Answer*: Describe quick gear/location pivots and calm backup planning that still hit deadline.\n"
            "10. **Which journalist, creator, or media outlet sets the bar for you right now, and why?**\n"
            "   - *Answer*: Highlight specific storytelling craft, verification rigor, or visual pacing."
        ),
    },
    "fitness_nutrition": {
        "title": "Fitness Coach / Sports Trainer / Nutritionist",
        "prep": (
            "1. **Assessment & Programming**: Movement/diet intake assessment, progressive overload, recovery, and realistic goal setting.\n"
            "2. **Safety & Form**: Injury prevention, contraindications, warm-ups, and evidence-based nutrition (macros/micros).\n"
            "3. **Client Adherence**: Habit building, plateau troubleshooting, and empathetic accountability."
        ),
        "skills": (
            "1. **Technical**: Exercise biomechanics, program design, nutrition planning, injury modifications.\n"
            "2. **Coaching**: Motivational interviewing, habit coaching, progress tracking, client safety."
        ),
        "questions": (
            "1. **How do you conduct a first-day fitness or nutrition assessment for a complete beginner?**\n"
            "   - *Answer*: Screen medical history/PAR-Q, assess baseline movement/diet habits, discuss lifestyle constraints, and set realistic 4-week milestones.\n"
            "2. **Explain progressive overload and how you program it safely without causing overtraining.**\n"
            "   - *Answer*: Gradually increase load, reps, or volume over weeks while tracking RPE, sleep, and scheduling deload weeks.\n"
            "3. **A client follows the plan for 3 weeks and feels discouraged because the scale hasn't moved — how do you coach them?**\n"
            "   - *Answer*: Explain water/glycogen fluctuations, check waist/strength/energy wins, audit portion accuracy gently, and reinforce consistency.\n"
            "4. **How do you modify training for a client with lower-back pain or knee discomfort?**\n"
            "   - *Answer*: Avoid painful ranges, swap high-impact/axial loads for controlled regressions (box squats, glute bridges), and refer medically if pain persists.\n"
            "5. **Explain energy balance (calories in/out), protein requirements, and sustainable fat loss vs. muscle gain.**\n"
            "   - *Answer*: Moderate 300-500 kcal deficit for fat loss or slight surplus for muscle gain, paired with ~1.6-2.2 g/kg protein and resistance training.\n"
            "6. **How do you spot poor exercise form and cue a client to fix it without overwhelming them?**\n"
            "   - *Answer*: Fix the biggest safety risk first using 1-2 short external cues (\"push the floor away\", \"ribs down\").\n"
            "7. **What red flags tell you a client needs medical clearance before starting intense training?**\n"
            "   - *Answer*: Chest pain, dizziness/syncope, uncontrolled hypertension, recent surgery, or sharp joint pain.\n"
            "8. **How do you help a busy client stick to nutrition habits while traveling or eating out?**\n"
            "   - *Answer*: Focus on simple anchors—protein + veggies first at each meal, portable snacks, and flexible calorie awareness.\n"
            "9. **How do you separate evidence-based sports science from social-media fitness myths?**\n"
            "   - *Answer*: Rely on peer-reviewed consensus, physiology fundamentals, and sustainable adherence rather than quick-fix trends.\n"
            "10. **Tell me about a client transformation or athletic goal you helped someone achieve.**\n"
            "   - *Answer*: Share starting point, individualized adjustments made, and sustainable outcome."
        ),
    },
}


def match_role_domain(text: str) -> Optional[str]:
    """Match a text snippet to any known tech, business, engineering, healthcare, legal, or service role."""
    t = text.lower()
    if any(k in t for k in ("data analyst", "data analytics", "power bi", "tableau", "business analyst")):
        return "data_analyst"
    if any(k in t for k in ("data scien",)):
        return "data_science"
    if any(k in t for k in ("computer vision", "opencv", "yolo", "segmentation")):
        return "computer_vision"
    if any(k in t for k in ("machine learning", "deep learning", "ml engineer", "ai engineer", "artificial intelligence")):
        return "ai_ml"
    if any(k in t for k in ("full stack", "fullstack")):
        return "fullstack"
    if any(k in t for k in ("backend", "fastapi", "django", "spring boot")):
        return "backend"
    if any(k in t for k in ("frontend", "react", "angular", "tailwind")):
        return "frontend"
    if any(k in t for k in ("devops", "cloud engineer", "kubernetes", "terraform", "sre")):
        return "devops"
    if any(k in t for k in ("cybersecurity", "cyber security", "soc analyst", "security analyst", "penetration", "infosec")):
        return "cybersecurity"
    if any(k in t for k in ("qa ", "qa/", "quality assurance", "test engineer", "sdet", "software tester")):
        return "qa_testing"
    if any(k in t for k in ("product manager", "product management", "associate product")):
        return "product_manager"
    if any(k in t for k in ("project manager", "operations manager", "program manager", "scrum master")):
        return "project_manager"
    if any(k in t for k in ("ui/ux", "ux designer", "ui designer", "product designer", "graphic designer")):
        return "ui_ux"
    if any(k in t for k in ("human resources", "talent acquisition", "recruiter", "hr manager", "hr executive", "hr specialist", "role of hr", "for hr role")):
        return "hr"
    if re.search(r"\bhr\b", t):
        if any(k in t for k in ("round", "question", "questions", "questiona", "behavioral", "answer", "crack")):
            return "hr_round"
        return "hr"
    if any(k in t for k in ("marketing", "seo", "growth", "brand manager", "social media")):
        return "marketing"
    if any(k in t for k in ("sales", "business development", "account executive", "bdr", "sdr")):
        return "sales"
    if any(k in t for k in ("finance", "financial analyst", "accountant", "accounting", "investment", "banking", "chartered accountant", "auditor")):
        return "finance"
    if any(k in t for k in ("customer support", "customer success", "client success", "service desk", "helpdesk")):
        return "customer_support"
    if any(k in t for k in ("content writer", "technical writer", "copywriter", "communications")):
        return "content_writer"
    if any(k in t for k in ("teacher", "educator", "trainer", "lecturer", "professor", "tutor")):
        return "teacher"
    if any(k in t for k in ("mechanical", "manufacturing", "automotive", "cad engineer", "hvac")):
        return "mechanical"
    if any(k in t for k in ("civil engineer", "structural engineer", "construction", "site engineer", "quantity surveyor")):
        return "civil"
    if any(k in t for k in ("electrical", "electronics", "embedded", "vlsi", "pcb", "firmware")):
        return "electrical"
    if any(k in t for k in ("supply chain", "logistics", "procurement", "inventory", "warehouse")):
        return "supply_chain"
    if any(k in t for k in ("doctor", "physician", "medical officer", "mbbs", "resident", "surgeon")):
        return "healthcare_doctor"
    if any(k in t for k in ("nurse", "nursing", "caregiver")):
        return "nursing"
    if any(k in t for k in ("pharmacist", "pharmacy", "pharma", "clinical research", "biotech")):
        return "pharmacy"
    if any(k in t for k in ("lawyer", "attorney", "advocate", "legal", "paralegal", "law firm")):
        return "legal"
    if any(k in t for k in ("civil services", "upsc", "ias", "public policy", "government", "policy analyst")):
        return "government_policy"
    if any(k in t for k in ("hospitality", "hotel", "tourism", "front office", "chef", "culinary")):
        return "hospitality"
    if any(k in t for k in ("aviation", "cabin crew", "flight attendant", "pilot", "airport")):
        return "aviation"
    if any(k in t for k in ("real estate", "property manager", "realtor", "broker")):
        return "real_estate"
    if any(k in t for k in ("retail", "store manager", "merchandising", "merchandiser")):
        return "retail"
    if any(k in t for k in ("architect", "architecture", "interior design")):
        return "architecture"
    if any(k in t for k in ("journalist", "journalism", "media producer", "video editor", "public relations", "pr ")):
        return "journalism_media"
    if any(k in t for k in ("fitness", "personal trainer", "nutritionist", "dietitian", "gym coach", "sports coach")):
        return "fitness_nutrition"
    return None


def extract_custom_role_title(q: str) -> str:
    """Extract an arbitrary role/domain name mentioned by the user for dynamic guides."""
    patterns = (
        r"\brole of\s+(?:a|an|the)?\s*([a-zA-Z0-9\s\-/&+]{2,45}?)(?=\s+(?:so|and|to|for|in|with)\b|[.,;!?]|$)",
        r"\binterview\s+(?:for|as|on)\s+(?:a|an|the)?\s*([a-zA-Z0-9\s\-/&+]{2,45}?)(?=\s+(?:role|position|job|so|and|to)\b|[.,;!?]|$)",
        r"\bprepare\s+for\s+(?:a|an|the)?\s*([a-zA-Z0-9\s\-/&+]{2,45}?)(?=\s+(?:role|position|job|interview|exam|so|and|to)\b|[.,;!?]|$)",
        r"\bbecome\s+(?:a|an)\s+([a-zA-Z0-9\s\-/&+]{2,45}?)(?=\s+(?:so|and|to)\b|[.,;!?]|$)",
        r"\bskills\s+for\s+(?:a|an|the)?\s*([a-zA-Z0-9\s\-/&+]{2,45}?)(?=\s+(?:role|position|job|so|and|to)\b|[.,;!?]|$)",
    )
    for pat in patterns:
        m = re.search(pat, q, re.IGNORECASE)
        if m:
            candidate = re.sub(r"\s+", " ", m.group(1)).strip(" .,-")
            if candidate and candidate.lower() not in {"a", "an", "the", "role", "job", "interview"}:
                return candidate.title()
    return "Your Target Role"


def build_dynamic_role_guide(role_title: str) -> Dict[str, str]:
    """Generate a comprehensive 10-question guide for ANY tech or non-tech role."""
    return {
        "title": role_title,
        "prep": (
            f"1. **Understand the {role_title} Responsibilities**: Break down the job description into top 4 core deliverables and measurable outcomes.\n"
            f"2. **Domain Fundamentals & Workflows**: Review key frameworks, industry terminology, and day-to-day tools used by a {role_title}.\n"
            "3. **Portfolio / Real-World Examples**: Prepare 2-3 concrete past projects or academic experiences showing measurable impact.\n"
            "4. **Scenario & Case Practice**: Practice structured answers to \"What would you do if...\" problems common in this role.\n"
            "5. **Behavioral STAR Stories**: Prepare stories for teamwork, handling pressure/deadlines, conflict resolution, and learning from mistakes."
        ),
        "skills": (
            f"1. **Core Domain Execution**: Tools, processes, and quality standards specific to **{role_title}**.\n"
            "2. **Data & Analytical Thinking**: Tracking KPIs, spreadsheets/reporting, and making evidence-based decisions.\n"
            "3. **Communication & Stakeholder Alignment**: Presenting ideas clearly to teammates, managers, and clients.\n"
            "4. **Organization & Adaptability**: Time management, documentation, and continuous improvement."
        ),
        "questions": (
            f"1. **What interests you about the {role_title} role, and which of your strengths fit it best?**\n"
            f"   - *Answer*: Connect 1-2 core strengths directly to the {role_title} job responsibilities and a concrete project or academic example.\n"
            f"2. **Walk through the end-to-end workflow you follow to complete a core {role_title} task accurately.**\n"
            "   - *Answer*: Break it into Intake/Requirements -> Execution & Tools -> Quality/Verification Check -> Final Delivery.\n"
            f"3. **What tools, metrics, or KPIs do you rely on most to measure success as a {role_title}?**\n"
            "   - *Answer*: Name the primary tools used in this field plus 2-3 outcome metrics (accuracy, turnaround time, customer/stakeholder satisfaction).\n"
            "4. **Describe a challenging project or assignment: what was the goal, what obstacle occurred, and what was the result?**\n"
            "   - *Answer*: Use STAR—keep setup short and spend 70% on your specific action and measurable outcome.\n"
            "5. **How do you prioritize multiple urgent tasks with competing deadlines?**\n"
            "   - *Answer*: Triage by business impact and deadlines, unblock dependencies early, and communicate realistic ETAs.\n"
            "6. **Tell me about a time you noticed a mistake, inefficiency, or risk early—how did you fix it?**\n"
            "   - *Answer*: Explain how you spotted the root cause, applied a fix, and added a checklist/process so it wouldn't repeat.\n"
            "7. **How do you explain complex details from your work to someone outside your team or background?**\n"
            "   - *Answer*: Skip jargon, lead with the practical impact/why it matters, and use one clear everyday analogy.\n"
            "8. **Describe a time you disagreed with a teammate or manager—how did you resolve it professionally?**\n"
            "   - *Answer*: Listen first, align around shared goals and objective data, and commit cleanly once decided.\n"
            "9. **Tell me about a time you received critical feedback or failed at a task—what did you change afterward?**\n"
            "   - *Answer*: Own the mistake without excuses and highlight the concrete habit you improved afterward.\n"
            f"10. **Case Scenario: If you joined as a {role_title} next week, what would you focus on in your first 30 days?**\n"
            "   - *Answer*: Week 1-2: learn workflows/tools and meet stakeholders; Week 3-4: deliver a clean quick win and verify quality.\n"
            "11. **How do you balance speed vs. accuracy when high-stakes deliverables are due at once?**\n"
            "   - *Answer*: Deliver a reliable core scope first without cutting safety/quality checks, then polish secondary items.\n"
            f"12. **What major trend or challenge will reshape the {role_title} field over the next 3 years, and how are you preparing for it?**\n"
            "   - *Answer*: Mention automation/AI/data literacy in this field and share one hands-on skill you are actively practicing."
        ),
    }


def format_level_wise_questions(questions_text: str, requested_level: Optional[str] = None) -> str:
    """Group numbered interview questions into Easy, Medium, and Hard difficulty levels."""
    items = [chunk.strip() for chunk in re.split(r"\n(?=\d+\.\s)", questions_text.strip()) if chunk.strip()]
    if len(items) < 6:
        return questions_text

    easy = items[:4]
    medium = items[4:8]
    hard = items[8:]

    sections = []
    if requested_level in (None, "easy") and easy:
        sections.append("**Level 1: Easy (Fundamentals)**\n" + "\n".join(easy))
    if requested_level in (None, "medium") and medium:
        sections.append("**Level 2: Medium (Applied & Scenarios)**\n" + "\n".join(medium))
    if requested_level in (None, "hard") and hard:
        sections.append("**Level 3: Hard (Advanced & Strategy)**\n" + "\n".join(hard))

    return "\n\n".join(sections) if sections else questions_text
