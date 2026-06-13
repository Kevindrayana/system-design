"""Seed DDIA system-design topics, lessons, and quiz questions.

The app is structured like boot.dev: each chapter (topic) is a linear sequence
of short lessons. A lesson teaches one idea with intuitive prose (markdown),
then checks understanding with a few questions. The existing question
explanations live on as post-answer feedback, distinct from the lesson body.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from models import connect, init_schema  # noqa: E402

TOPICS = [
    # Part I: Foundations
    {
        "slug": "reliability-scalability-maintainability",
        "title": "Reliability, Scalability & Maintainability",
        "description": "The three goals of a data-intensive application: surviving faults, handling load, and enabling change.",
        "chapter_num": 1,
        "part_num": 1,
        "position_order": 1,
        "prerequisites": "",
    },
    {
        "slug": "data-models-query-languages",
        "title": "Data Models & Query Languages",
        "description": "Relational, document, and graph models — and the trade-offs between them.",
        "chapter_num": 2,
        "part_num": 1,
        "position_order": 2,
        "prerequisites": "reliability-scalability-maintainability",
    },
    {
        "slug": "storage-and-retrieval",
        "title": "Storage & Retrieval",
        "description": "How storage engines work: B-trees, LSM-trees, SSTables, and column stores.",
        "chapter_num": 3,
        "part_num": 1,
        "position_order": 3,
        "prerequisites": "data-models-query-languages",
    },
    {
        "slug": "encoding-and-evolution",
        "title": "Encoding & Evolution",
        "description": "Serialisation formats, schema evolution, and dataflow between services.",
        "chapter_num": 4,
        "part_num": 1,
        "position_order": 4,
        "prerequisites": "storage-and-retrieval",
    },
    # Part II: Distributed Data
    {
        "slug": "replication",
        "title": "Replication",
        "description": "Keeping copies of data on multiple nodes: leaders, followers, and conflict resolution.",
        "chapter_num": 5,
        "part_num": 2,
        "position_order": 1,
        "prerequisites": "encoding-and-evolution",
    },
    {
        "slug": "partitioning",
        "title": "Partitioning (Sharding)",
        "description": "Splitting data across nodes to spread load, and handling rebalancing.",
        "chapter_num": 6,
        "part_num": 2,
        "position_order": 2,
        "prerequisites": "replication",
    },
    {
        "slug": "transactions",
        "title": "Transactions",
        "description": "ACID guarantees, isolation levels, and the cost of serializability.",
        "chapter_num": 7,
        "part_num": 2,
        "position_order": 3,
        "prerequisites": "partitioning",
    },
    {
        "slug": "distributed-systems-trouble",
        "title": "Trouble with Distributed Systems",
        "description": "Unreliable networks, clocks, and process pauses — what you can and cannot assume.",
        "chapter_num": 8,
        "part_num": 2,
        "position_order": 4,
        "prerequisites": "transactions",
    },
    {
        "slug": "consistency-and-consensus",
        "title": "Consistency & Consensus",
        "description": "Linearizability, CAP theorem, ordering guarantees, and distributed consensus.",
        "chapter_num": 9,
        "part_num": 2,
        "position_order": 5,
        "prerequisites": "distributed-systems-trouble",
    },
    # Part III: Derived Data
    {
        "slug": "batch-processing",
        "title": "Batch Processing",
        "description": "MapReduce, dataflow engines (Spark), and the Unix philosophy at scale.",
        "chapter_num": 10,
        "part_num": 3,
        "position_order": 1,
        "prerequisites": "consistency-and-consensus",
    },
    {
        "slug": "stream-processing",
        "title": "Stream Processing",
        "description": "Kafka, event sourcing, CQRS, and handling time in unbounded data streams.",
        "chapter_num": 11,
        "part_num": 3,
        "position_order": 2,
        "prerequisites": "batch-processing",
    },
    {
        "slug": "future-of-data-systems",
        "title": "The Future of Data Systems",
        "description": "Unbundling databases, derived data views, and end-to-end correctness.",
        "chapter_num": 12,
        "part_num": 3,
        "position_order": 3,
        "prerequisites": "stream-processing",
    },
]


def _c(correct: str, *wrong: str) -> list[dict]:
    """Shorthand: first arg is the correct choice, the rest are distractors."""
    return [{"text": correct, "is_correct": True}] + [
        {"text": w, "is_correct": False} for w in wrong
    ]


# Each topic maps to an ordered list of lessons. A lesson has:
#   slug, title, content (markdown teaching prose), and questions.
# Each question has prompt, explanation (post-answer feedback), and choices.
LESSONS: dict[str, list[dict]] = {
    "reliability-scalability-maintainability": [
        {
            "slug": "faults-vs-failures",
            "title": "Faults vs. Failures",
            "content": (
                "A **fault** is when one component deviates from its spec — a disk dies, a "
                "network packet drops, a process hangs. A **failure** is when the *system as a "
                "whole* stops giving the service its users need.\n\n"
                "The whole game of reliability is **stopping faults from becoming failures**. "
                "Faults are inevitable, so we build redundancy and isolation so that one broken "
                "part doesn't take everything down.\n\n"
                "Counterintuitively, the best way to trust your fault-tolerance is to *trigger "
                "faults on purpose*. Netflix's **Chaos Monkey** kills random production servers "
                "so the recovery machinery is exercised constantly — weaknesses surface during "
                "business hours, not at 3am during a real outage."
            ),
            "questions": [
                {
                    "prompt": "What is the key difference between a 'fault' and a 'failure' in DDIA's terminology?",
                    "explanation": "A fault is a deviation in one component from its spec. A failure is when the whole system stops providing its required service. Fault-tolerant systems prevent faults from causing failures.",
                    "choices": _c(
                        "A fault is a deviation in one component; a failure is when the overall system stops providing its service.",
                        "A fault is a software bug; a failure is a hardware crash.",
                        "A fault is always recoverable; a failure is permanent.",
                        "A fault is user-visible; a failure is internal and unobserved.",
                    ),
                },
                {
                    "prompt": "Why does Netflix's Chaos Monkey deliberately kill random production servers?",
                    "explanation": "Deliberately triggering faults ensures fault-tolerance machinery is continuously exercised. It surfaces weaknesses before a real unplanned failure occurs and trains teams to respond.",
                    "choices": _c(
                        "To ensure fault-tolerance code is regularly exercised and weaknesses are found before a real incident.",
                        "To reduce infrastructure costs by removing redundant instances.",
                        "To test the monitoring and alerting systems in isolation.",
                        "To simulate load and measure performance under stress.",
                    ),
                },
                {
                    "prompt": "A fault-tolerant system aims primarily to do what?",
                    "explanation": "Fault tolerance is about containment: a single fault should be handled gracefully so it never escalates into a system-wide failure.",
                    "choices": _c(
                        "Prevent individual faults from escalating into a whole-system failure.",
                        "Guarantee that faults never occur in the first place.",
                        "Make every component identical so none can fail.",
                        "Ensure that failures are always permanent and easy to spot.",
                    ),
                },
            ],
        },
        {
            "slug": "describing-load-and-latency",
            "title": "Describing Load and Latency",
            "content": (
                "Before you can scale, you have to *describe* load with concrete numbers — "
                "requests/sec, read/write ratio, cache hit rate. DDIA calls these **load "
                "parameters**.\n\n"
                "To describe performance, **don't use the average**. Use **percentiles**. "
                "The median (p50) is the typical experience; the tail (p95, p99) is the worst "
                "experience. If p99 = 2 s, then 1 request in 100 takes at least 2 seconds.\n\n"
                "Tails matter because the slowest requests often belong to your *most valuable* "
                "users — the ones with the most data. **Elastic** systems respond by automatically "
                "adding resources when load rises and releasing them when it falls."
            ),
            "questions": [
                {
                    "prompt": "A service reports p50=50 ms, p95=200 ms, p99=2000 ms. What does p99=2000 ms mean in practice?",
                    "explanation": "p99 (99th percentile) means 1 in 100 requests takes ≥2 s. Tail latencies disproportionately affect the users who interact most heavily with the service.",
                    "choices": _c(
                        "1 in 100 requests takes at least 2 seconds; the heaviest users experience the worst tail.",
                        "99% of requests fail within 2 seconds.",
                        "The average request takes 2 seconds for 99% of users.",
                        "99% of the time the service is unavailable.",
                    ),
                },
                {
                    "prompt": "Why does DDIA prefer percentiles over the mean (average) when describing response times?",
                    "explanation": "The mean hides outliers — a few very slow requests barely move the average, but they ruin the experience for real users. Percentiles expose the tail directly.",
                    "choices": _c(
                        "The mean hides outliers, while percentiles reveal the tail latency that real users actually feel.",
                        "The mean is harder to compute than percentiles at scale.",
                        "Percentiles are always smaller numbers, which look better in reports.",
                        "The mean cannot be calculated for response-time data.",
                    ),
                },
                {
                    "prompt": "What is 'elastic scalability'?",
                    "explanation": "Elastic systems automatically add resources when load spikes and release them when load drops — a key property of cloud-native architectures.",
                    "choices": _c(
                        "Automatically adding or removing resources in response to detected load changes.",
                        "Scaling horizontally by manually adding commodity hardware.",
                        "Surviving hardware failures without data loss.",
                        "Scaling vertically by upgrading individual machine sizes.",
                    ),
                },
            ],
        },
        {
            "slug": "maintainability-and-evolvability",
            "title": "Maintainability and Evolvability",
            "content": (
                "Most of the cost of software is **not** the initial build — it's the years of "
                "maintenance afterward. DDIA breaks maintainability into three parts:\n\n"
                "- **Operability** — make life easy for the people who run the system.\n"
                "- **Simplicity** — manage complexity so new engineers can understand it.\n"
                "- **Evolvability** — make it easy to *change* the system later.\n\n"
                "**Evolvability** (also called extensibility) is the big one: requirements never "
                "stop changing, so the system must be easy to adapt to needs nobody anticipated. "
                "A system that's painful to change becomes a liability long before it becomes obsolete."
            ),
            "questions": [
                {
                    "prompt": "What does DDIA mean by 'evolvability' (also called extensibility) under maintainability?",
                    "explanation": "Evolvability means making it easy for engineers to adapt the system to unanticipated future requirements — essential because requirements never stop changing.",
                    "choices": _c(
                        "Making it easy to adapt the system to unanticipated future requirements.",
                        "Using version control so the system can be rolled back to a previous state.",
                        "Deploying the system to multiple environments (dev, staging, prod).",
                        "Ensuring backward compatibility when upgrading third-party dependencies.",
                    ),
                },
                {
                    "prompt": "Which trio of concerns does DDIA group under 'maintainability'?",
                    "explanation": "Maintainability = operability (easy to run), simplicity (easy to understand), and evolvability (easy to change).",
                    "choices": _c(
                        "Operability, simplicity, and evolvability.",
                        "Reliability, scalability, and availability.",
                        "Atomicity, consistency, and durability.",
                        "Latency, throughput, and concurrency.",
                    ),
                },
            ],
        },
    ],

    "data-models-query-languages": [
        {
            "slug": "relational-vs-document",
            "title": "Relational vs. Document Models",
            "content": (
                "Application code thinks in **objects**; relational databases think in **tables "
                "and rows**. Bridging the two needs a translation layer (an ORM), and the awkward "
                "gap between them is called the **impedance mismatch**.\n\n"
                "**Document** databases (like MongoDB) store a whole record — say, a résumé with "
                "its jobs and education nested inside — as one self-contained document. This gives "
                "great **data locality**: one read fetches everything. But locality backfires when "
                "you only need a small slice of a big document, or when data naturally spans many "
                "documents and you end up needing joins the document model handles poorly."
            ),
            "questions": [
                {
                    "prompt": "What is 'impedance mismatch' in the context of relational databases?",
                    "explanation": "Application code uses objects and classes; the relational model uses tables and rows. An awkward ORM translation layer is needed between these two representations.",
                    "choices": _c(
                        "The disconnect between object-oriented application code and the relational table representation.",
                        "The performance gap between read and write operations in a relational database.",
                        "The inconsistency in data between a leader replica and its followers.",
                        "The speed difference between SQL and NoSQL query engines.",
                    ),
                },
                {
                    "prompt": "When does a document database's 'data locality' advantage break down?",
                    "explanation": "Locality helps when you need the whole document. It hurts when you need only a small part of a large document (you still load it all) or when data naturally spans multiple documents and requires joins.",
                    "choices": _c(
                        "When you need only a small part of a large document, or when data spans multiple documents.",
                        "When the document database doesn't support secondary indexes.",
                        "When the collection has more than 10,000 documents.",
                        "When the database is deployed across multiple data centers.",
                    ),
                },
            ],
        },
        {
            "slug": "schema-on-read-vs-write",
            "title": "Schema-on-Read vs. Schema-on-Write",
            "content": (
                "Relational databases enforce structure when you *write*: every row must match the "
                "table's columns and types. This is **schema-on-write** — like static typing for "
                "your data.\n\n"
                "Document databases often use **schema-on-read**: the structure is implicit and only "
                "interpreted when you read the data back — like dynamic typing. Nothing validates the "
                "shape at write time.\n\n"
                "The trade-off is flexibility vs. guarantees. Schema-on-read shines when records are "
                "heterogeneous or the shape changes often; schema-on-write catches mistakes early and "
                "documents the data's structure for everyone."
            ),
            "questions": [
                {
                    "prompt": "What does 'schema-on-read' mean, and which database type typically uses it?",
                    "explanation": "Schema-on-read: the data's structure is implicit and only interpreted when read, not enforced at write time. Document databases like MongoDB use this, offering flexibility at the cost of no write-time validation.",
                    "choices": _c(
                        "The schema is implicit; structure is applied when reading rather than enforced on write. Document databases use this.",
                        "The schema is validated on every read query to catch corruption.",
                        "Reads are faster because there is no schema validation overhead.",
                        "The DBA defines the schema at query time rather than at table creation.",
                    ),
                },
                {
                    "prompt": "Schema-on-write (the relational approach) is most analogous to what programming concept?",
                    "explanation": "Schema-on-write validates structure up front, like static typing checks types at compile time. Schema-on-read is like dynamic typing — checked only when used.",
                    "choices": _c(
                        "Static typing — structure is checked up front, before the data is stored.",
                        "Garbage collection — unused data is reclaimed automatically.",
                        "Lazy evaluation — values are computed only when needed.",
                        "Reflection — types are discovered at runtime by inspection.",
                    ),
                },
            ],
        },
        {
            "slug": "graphs-and-declarative-queries",
            "title": "Graphs and Declarative Queries",
            "content": (
                "When relationships are many-to-many and you need to follow them several hops deep — "
                "'friends of friends', fraud rings, road networks — a **graph** model fits best. "
                "Graph databases store **edges explicitly**, so traversing a connection is cheap. In a "
                "relational model each hop is another join, which gets expensive fast.\n\n"
                "Separately, note *how* you ask for data. **Declarative** languages like SQL say *what* "
                "you want and let the optimizer decide *how* to get it. **Imperative** code (like raw "
                "MapReduce) spells out every step. Declarative wins because the database can change its "
                "execution plan — parallelize, use a new index — without you rewriting the query."
            ),
            "questions": [
                {
                    "prompt": "What makes graph databases particularly suited for multi-hop relationship queries?",
                    "explanation": "Graph databases store vertices and edges explicitly. Traversing 'friends of friends' or fraud chains requires following edges, which is cheap. In a relational model, each hop would require an expensive join.",
                    "choices": _c(
                        "They store edges explicitly, making multi-hop traversal cheap without repeated joins.",
                        "They keep all data in memory for constant-time access.",
                        "Their declarative query language is easier for optimizers to handle.",
                        "They don't require a schema, so relationship types can change freely.",
                    ),
                },
                {
                    "prompt": "What is the key advantage of declarative queries (like SQL) over imperative APIs (like MapReduce)?",
                    "explanation": "Declarative queries state WHAT you want; the optimizer chooses HOW. This lets the database improve its execution plan, parallelize operations, or exploit new indexes without changing your query.",
                    "choices": _c(
                        "The optimizer can choose and improve the execution plan without changing the query.",
                        "Declarative languages are always faster than imperative code.",
                        "They enforce data types, preventing application errors.",
                        "Declarative queries are portable across any database engine.",
                    ),
                },
            ],
        },
    ],

    "storage-and-retrieval": [
        {
            "slug": "lsm-trees-vs-btrees",
            "title": "LSM-Trees vs. B-Trees",
            "content": (
                "Two families of storage engines dominate.\n\n"
                "**B-trees** update data *in place*: to change a value, you find its page on disk and "
                "rewrite it. That means random disk I/O on every write. They're the classic choice and "
                "great for reads.\n\n"
                "**LSM-trees** (used by RocksDB, Cassandra) take a different bet. Writes go into an "
                "in-memory buffer (the *memtable*), then get flushed to disk in big **sequential** "
                "batches as sorted files (SSTables). Turning random writes into sequential ones makes "
                "writes much faster and gentler on SSDs — the core write-side advantage of LSM-trees."
            ),
            "questions": [
                {
                    "prompt": "What is the primary write-performance advantage of LSM-trees over B-trees?",
                    "explanation": "LSM-trees buffer writes in memory (memtable) and flush them as sequential SSTable files, converting random writes to sequential disk I/O. B-trees update pages in-place (random I/O). Sequential writes are much faster on HDDs and better for SSD write amplification.",
                    "choices": _c(
                        "LSM-trees convert random writes to sequential disk writes by batching through an in-memory buffer.",
                        "LSM-trees use less memory than B-trees for the same dataset.",
                        "LSM-trees support transactions natively while B-trees do not.",
                        "LSM-trees never write to disk during normal operation.",
                    ),
                },
                {
                    "prompt": "What is 'write amplification' and why does it matter for SSDs?",
                    "explanation": "Write amplification: one logical write causes multiple physical disk writes (e.g., SSTable compaction rewrites data repeatedly). SSDs have limited write cycles per cell, so high write amplification shortens SSD lifespan and reduces sustained write throughput.",
                    "choices": _c(
                        "A single logical write causes multiple physical writes (e.g., compaction); it wears out SSDs faster and limits throughput.",
                        "Writes are replicated to multiple nodes, amplifying network traffic.",
                        "The database pads writes to align with disk block boundaries.",
                        "Write operations must be retried multiple times due to lock contention.",
                    ),
                },
                {
                    "prompt": "What does a Bloom filter do in a storage engine like RocksDB?",
                    "explanation": "A Bloom filter is a probabilistic data structure: it can say 'definitely not present' or 'probably present.' Before a potentially expensive SSTable disk read for a missing key, RocksDB checks the Bloom filter; a 'not present' result skips the read entirely.",
                    "choices": _c(
                        "Quickly determines a key is definitely absent, avoiding expensive disk reads for non-existent keys.",
                        "Compresses SSTable files before they are written to disk.",
                        "Distributes keys evenly across partitions to avoid hot spots.",
                        "Schedules when SSTable files should be compacted.",
                    ),
                },
            ],
        },
        {
            "slug": "durability-with-wal",
            "title": "Durability with a Write-Ahead Log",
            "content": (
                "Here's a problem: if writes are buffered in memory for speed, what happens when the "
                "power cuts out before they reach disk? You'd lose committed data.\n\n"
                "The fix is the **Write-Ahead Log (WAL)**. Before applying any change to the main data "
                "structures, the engine first appends a record of that change to an append-only log on "
                "disk. Appending to a log is cheap (sequential I/O).\n\n"
                "After a crash, the engine **replays** the WAL to reconstruct any committed changes that "
                "hadn't yet made it into the main files. This is how databases promise **durability** "
                "without paying for a slow synchronous write to the main structure on every operation."
            ),
            "questions": [
                {
                    "prompt": "What is the purpose of a Write-Ahead Log (WAL) in a storage engine?",
                    "explanation": "The WAL records every intended change before applying it to the main data structures. After a crash, the engine replays the WAL to recover committed changes — ensuring durability without requiring immediate synchronous writes to the main file.",
                    "choices": _c(
                        "To ensure durability: changes are logged before being applied, enabling crash recovery.",
                        "To improve write throughput by batching many writes into one disk flush.",
                        "To enable MVCC snapshots for concurrent read transactions.",
                        "To replicate write operations to follower nodes in real time.",
                    ),
                },
                {
                    "prompt": "After a crash, how does a storage engine use its WAL?",
                    "explanation": "On restart the engine replays the WAL, re-applying any committed changes that had not yet been persisted into the main data structures, restoring a consistent state.",
                    "choices": _c(
                        "It replays the log to re-apply committed changes that hadn't reached the main data files.",
                        "It deletes the log and starts from an empty database.",
                        "It compares the log against a backup to detect tampering.",
                        "It uses the log to roll the database back to the previous day.",
                    ),
                },
            ],
        },
        {
            "slug": "column-oriented-storage",
            "title": "Column-Oriented Storage for Analytics",
            "content": (
                "Most databases store data **row by row**: all of a row's columns sit together. That's "
                "perfect for transactional (OLTP) work, where you read or write whole records.\n\n"
                "Analytical (OLAP) queries are different — they scan *millions of rows* but only touch a "
                "*few columns*, e.g. `SUM(amount)` over every order. **Column-oriented** storage keeps all "
                "values of one column together, so the query reads only the columns it needs and skips the "
                "rest.\n\n"
                "A bonus: storing similar values next to each other compresses extremely well, shrinking "
                "the data the query has to read in the first place. That's why data warehouses are columnar."
            ),
            "questions": [
                {
                    "prompt": "How does column-oriented storage improve performance for analytical (OLAP) queries?",
                    "explanation": "OLAP queries read a few columns across many rows (e.g., SUM(amount) for all orders). Column storage keeps all values for one column together, so the query reads only the relevant columns. It also enables much better compression (similar values adjacent).",
                    "choices": _c(
                        "Queries read only the needed columns, skipping irrelevant data; adjacent similar values also compress better.",
                        "Column stores keep all data in RAM, making all operations faster.",
                        "Column stores eliminate the need for indexes on analytical tables.",
                        "Column stores are faster for point reads and single-row inserts.",
                    ),
                },
                {
                    "prompt": "For which workload is row-oriented storage typically the better fit?",
                    "explanation": "Row storage keeps a record's fields together, which suits OLTP: reading and writing whole records (a single user, a single order) at a time.",
                    "choices": _c(
                        "OLTP — transactional reads and writes of whole individual records.",
                        "OLAP — aggregating one column across millions of rows.",
                        "Full-text search across large documents.",
                        "Archival cold storage that is never queried.",
                    ),
                },
            ],
        },
    ],

    "encoding-and-evolution": [
        {
            "slug": "backward-and-forward-compatibility",
            "title": "Backward and Forward Compatibility",
            "content": (
                "When you deploy a new version, old and new code run **at the same time** during a rolling "
                "upgrade. So your data formats need two kinds of compatibility:\n\n"
                "- **Backward compatibility** — *new* code can read data written by *old* code. (Usually "
                "easy: you know the old format.)\n"
                "- **Forward compatibility** — *old* code can read data written by *new* code. (Harder: "
                "old code must ignore fields it doesn't understand.)\n\n"
                "Get this wrong and a rollout corrupts data or crashes. Get it right and you can deploy new "
                "versions gradually with zero downtime — which is exactly why encoding formats are designed "
                "around these guarantees."
            ),
            "questions": [
                {
                    "prompt": "What is 'backward compatibility' in schema evolution?",
                    "explanation": "Backward compatibility: new code can read data written by old code. This is critical during rolling upgrades when new and old code run simultaneously — the new code must tolerate data encoded with the old schema.",
                    "choices": _c(
                        "New code can read data that was written by old code.",
                        "Old code can read data that was written by new code.",
                        "The current schema matches the schema stored in the database.",
                        "Data encoded in one format can be decoded by any other format.",
                    ),
                },
                {
                    "prompt": "Why must services often support BOTH forward and backward compatibility at once?",
                    "explanation": "During a rolling upgrade, old and new versions coexist. A new server may receive data from an old client (needs backward compat) and an old server may receive data from a new client (needs forward compat) — simultaneously.",
                    "choices": _c(
                        "Because old and new versions run simultaneously during rolling upgrades, in both directions.",
                        "Because every database requires both by law.",
                        "Because JSON cannot be parsed without both enabled.",
                        "Because forward and backward compatibility are actually the same thing.",
                    ),
                },
            ],
        },
        {
            "slug": "binary-formats-and-language-specific-serialization",
            "title": "Binary Formats vs. Language-Specific Serialization",
            "content": (
                "It's tempting to reach for your language's built-in serialization — Java's "
                "`Serializable`, Python's `pickle`. **Don't**, especially across services. These formats "
                "lock you to one language, lack proper versioning, and can **execute arbitrary code** when "
                "deserializing untrusted data — a serious security hole.\n\n"
                "The trade-off you actually want to reason about is **text vs. binary**. Text formats (JSON, "
                "XML) are human-readable and flexible. Binary formats (Protocol Buffers, Avro, Thrift) are "
                "much more compact, faster to encode/decode, and enforce a schema with real evolution support "
                "— at the cost of not being readable without tooling."
            ),
            "questions": [
                {
                    "prompt": "Why is using language-specific serialization (Java Serialization, Python pickle) for inter-service communication dangerous?",
                    "explanation": "Language-specific formats couple you to one language, have no cross-language support, lack versioning/schema evolution, are often inefficient, and can have severe security vulnerabilities — deserializing untrusted data can execute arbitrary code.",
                    "choices": _c(
                        "It couples you to one language, has no versioning support, and can execute arbitrary code on deserialization.",
                        "It uses too much disk space compared to text formats like JSON.",
                        "It's too slow for production workloads.",
                        "It doesn't support nested objects or arrays.",
                    ),
                },
                {
                    "prompt": "What is the key trade-off between text formats (JSON, XML) and binary formats (Protobuf, Avro, Thrift)?",
                    "explanation": "Text formats: human-readable, easy to debug, wide tooling support, flexible. Binary formats: more compact (3–10× smaller), faster to encode/decode, enforce schemas with type checking and evolution support — but not human-readable without tooling.",
                    "choices": _c(
                        "Text formats are human-readable and flexible; binary formats are more compact, faster, and enforce schemas.",
                        "Text formats are always safer; binary formats can cause data corruption.",
                        "Binary formats support more data types; text formats only handle strings.",
                        "Text formats are faster because they skip the encoding/decoding step.",
                    ),
                },
            ],
        },
        {
            "slug": "avro-and-dataflow-through-services",
            "title": "Avro and Dataflow Through Services",
            "content": (
                "**Avro** encodes data with *no field tags at all*. Instead, it decodes using the writer's "
                "schema and the reader's schema together, matching fields between them. This makes Avro very "
                "compact and ideal for dynamically generated schemas (think Hadoop files) — but the writer's "
                "schema must travel with the data. Protocol Buffers, by contrast, tag each field with an "
                "integer in the bytes themselves.\n\n"
                "Zooming out: data also flows **through services** via REST and RPC. Because services deploy "
                "independently, an old client may call a new server or vice versa. So API evolution demands "
                "**both** forward and backward compatibility holding at the same time."
            ),
            "questions": [
                {
                    "prompt": "How does Avro handle schema evolution differently from Protocol Buffers?",
                    "explanation": "Avro encodes no field tags in the data. Fields are matched by position using the writer's schema against the reader's schema at decode time. This makes Avro very compact and ideal for dynamically generated schemas (like Hadoop Avro), but the writer's schema must be shipped alongside the data.",
                    "choices": _c(
                        "Avro encodes no field tags; fields are matched using the writer's and reader's schemas together at decode time.",
                        "Avro embeds the full schema in every encoded message, making it self-describing.",
                        "Avro requires every field to have a default value for backward compatibility.",
                        "Avro uses string field names for readability while Protobuf uses integer tags.",
                    ),
                },
                {
                    "prompt": "What is 'dataflow through services' (REST/RPC), and what is its key schema-evolution challenge?",
                    "explanation": "Services deploy independently, so at any point old and new versions coexist. The client calling an API might be older than the server, or vice versa. Both forward compatibility (old code reads new data) and backward compatibility (new code reads old data) must hold simultaneously.",
                    "choices": _c(
                        "Services upgrade independently, so both forward and backward compatibility must hold at the same time.",
                        "REST always uses JSON, which is schemaless, so evolution is never a problem.",
                        "Services share a database schema, so evolution is centrally managed.",
                        "RPC frameworks automatically version themselves using semantic versioning.",
                    ),
                },
            ],
        },
    ],

    "replication": [
        {
            "slug": "replication-sync-vs-async",
            "title": "Synchronous vs. Asynchronous Replication",
            "content": (
                "In **leader-based** replication, all writes go to one leader, which forwards them to its "
                "followers. The crucial knob is *when* the leader confirms the write to the client.\n\n"
                "**Synchronous**: the leader waits for a follower to acknowledge before confirming. No data "
                "is lost if the leader dies — but the write stalls if that follower is slow or down.\n\n"
                "**Asynchronous**: the leader confirms immediately and replicates in the background. Fast, but "
                "if the leader crashes before followers catch up, **acknowledged writes can be lost**.\n\n"
                "Most real systems use *semi-synchronous*: one synchronous follower for safety, the rest async "
                "for speed."
            ),
            "questions": [
                {
                    "prompt": "What is the fundamental trade-off between synchronous and asynchronous replication?",
                    "explanation": "Synchronous: the leader waits for follower acknowledgment before confirming the write — no data loss on leader failure, but writes block if the follower is slow or down. Asynchronous: faster writes, but if the leader fails before followers catch up, acknowledged writes can be lost.",
                    "choices": _c(
                        "Synchronous guarantees no data loss but blocks if a follower is slow; asynchronous is faster but can lose acknowledged writes.",
                        "Synchronous replication is faster because it uses a direct connection.",
                        "Asynchronous replication never loses data because it retries until acknowledged.",
                        "Synchronous replication requires more follower nodes than asynchronous.",
                    ),
                },
                {
                    "prompt": "Why do many systems use 'semi-synchronous' replication?",
                    "explanation": "Semi-sync keeps just one follower synchronous (so at least one up-to-date copy always exists) while the rest are asynchronous, balancing durability against the risk of writes stalling.",
                    "choices": _c(
                        "It keeps one up-to-date copy for safety while avoiding the stalls of making every follower synchronous.",
                        "It makes all followers synchronous to guarantee zero latency.",
                        "It removes the leader entirely to avoid a single point of failure.",
                        "It only replicates half of each write to save bandwidth.",
                    ),
                },
            ],
        },
        {
            "slug": "replication-lag-and-read-your-writes",
            "title": "Replication Lag and Reading Your Own Writes",
            "content": (
                "With async replication, followers trail the leader by some **replication lag**. If you "
                "load-balance reads across followers, a user can read **stale** data — or worse, submit a "
                "change and then have it *vanish* when their next read hits a lagging follower.\n\n"
                "That specific bug is fixed by **read-your-writes consistency**: a guarantee that *you* always "
                "see *your own* writes, even if others briefly see stale data. A common implementation: route a "
                "user's reads to the leader for a short window after they write.\n\n"
                "This is the first hint of a deep theme — weaker consistency is cheaper, so we pick the exact "
                "guarantee each use case actually needs."
            ),
            "questions": [
                {
                    "prompt": "What is 'replication lag' and what user-visible problem can it cause?",
                    "explanation": "Replication lag is the delay between a write hitting the leader and appearing on followers. If reads are load-balanced across followers, a user may see stale data — or worse, see their own just-submitted change disappear when the next read hits a lagging follower.",
                    "choices": _c(
                        "The delay before a leader write appears on followers; reading from a lagging follower can return stale or vanishing data.",
                        "The time it takes to copy the full dataset to a new replica when it first joins.",
                        "The extra latency added to writes because synchronous replication waits for followers.",
                        "The delay caused when the leader waits for a network partition to heal.",
                    ),
                },
                {
                    "prompt": "What consistency guarantee does 'read-your-writes' (read-after-write consistency) provide?",
                    "explanation": "After a user submits data, they will always see their own change on subsequent reads — even if the system routes reads to lagging followers. Other users may still see stale data. Typically implemented by routing the submitting user's reads to the leader.",
                    "choices": _c(
                        "After you write data, your own subsequent reads will always see that write.",
                        "All users immediately see your writes across every replica.",
                        "Writes are acknowledged only after they appear on all replicas.",
                        "Every read from any replica returns the globally most recent value.",
                    ),
                },
            ],
        },
        {
            "slug": "multi-leader-and-leaderless",
            "title": "Multi-Leader and Leaderless Replication",
            "content": (
                "Single-leader is simple but the leader is a bottleneck and a single point for writes. Two "
                "alternatives relax that:\n\n"
                "**Multi-leader**: several nodes accept writes (e.g. one per data center). Great for "
                "multi-region latency, but it introduces a problem single-leader can't have — **write "
                "conflicts**, where the same record is edited on two leaders at once. Detecting and resolving "
                "those conflicts is the defining challenge.\n\n"
                "**Leaderless** (Dynamo-style: Cassandra, Riak): clients write to *several* nodes directly and a "
                "write succeeds once a **quorum** acknowledges. The payoff is availability — writes keep working "
                "even while some nodes are down, with no leader whose failure halts writes."
            ),
            "questions": [
                {
                    "prompt": "What problem is unique to multi-leader replication that single-leader setups avoid entirely?",
                    "explanation": "In multi-leader replication, two leaders can accept writes to the same record simultaneously, creating conflicting versions. Single-leader prevents this because all writes funnel through one node. Conflict detection and resolution is the defining challenge of multi-leader systems.",
                    "choices": _c(
                        "Write conflicts: the same data can be modified on two leaders at the same time.",
                        "Follower failures, since each leader has its own set of followers.",
                        "Network partitions, which only occur with multiple active leaders.",
                        "Higher read latency because reads must be coordinated across leaders.",
                    ),
                },
                {
                    "prompt": "What is the key availability advantage of leaderless (Dynamo-style) replication?",
                    "explanation": "Leaderless systems (Cassandra, Riak, Amazon Dynamo) send writes to multiple nodes simultaneously. Writes succeed when a quorum (w out of n) nodes acknowledge — even with some nodes down. There is no single leader whose failure stops writes.",
                    "choices": _c(
                        "Writes succeed as long as a quorum of nodes is reachable, even when some nodes are offline.",
                        "It provides stronger consistency than leader-based replication.",
                        "It eliminates write conflicts, since there is no leader to serialize writes.",
                        "It provides lower read latency because there is no leader coordination step.",
                    ),
                },
            ],
        },
    ],

    "partitioning": [
        {
            "slug": "key-range-vs-hash-partitioning",
            "title": "Key-Range vs. Hash Partitioning",
            "content": (
                "To spread a big dataset across nodes, you split it into **partitions** (shards). How you "
                "assign keys to partitions is the central decision.\n\n"
                "**Key-range** partitioning keeps keys sorted (partition A–F, G–M, …). Range scans are "
                "efficient — but a monotonically increasing key like a timestamp sends *all* of today's writes "
                "to one partition, a **hot spot**, while the rest sit idle.\n\n"
                "**Hash** partitioning hashes the key first, scattering writes evenly and killing hot spots. The "
                "cost: adjacent keys land on different partitions, so range queries must fan out to every "
                "partition (scatter/gather). It's the classic spread-load-vs-range-scan trade-off."
            ),
            "questions": [
                {
                    "prompt": "What is the main risk of key-range partitioning using a monotonically increasing key like a timestamp?",
                    "explanation": "All writes go to the partition containing today's timestamp range — a 'hot partition.' Other partitions are idle. Hash-based or compound partitioning distributes writes more evenly at the cost of losing efficient range scans.",
                    "choices": _c(
                        "All recent writes land on one partition (hot spot) while older partitions sit idle.",
                        "Keys cannot be located without scanning all partitions.",
                        "Key-range partitions cannot be rebalanced when a new node joins.",
                        "Secondary indexes are incompatible with key-range partitioning.",
                    ),
                },
                {
                    "prompt": "What problem does hash-based partitioning solve, and what does it sacrifice?",
                    "explanation": "Hashing distributes keys evenly, eliminating hot spots. But adjacent keys land on different partitions, so range queries (all records between A and B) must scatter across all partitions — an expensive scatter/gather operation.",
                    "choices": _c(
                        "It distributes keys evenly to avoid hot spots, at the cost of efficient range queries.",
                        "It ensures all related data is co-located on the same node.",
                        "It eliminates the need for rebalancing when nodes join or leave.",
                        "It makes secondary index queries faster by grouping similar values.",
                    ),
                },
            ],
        },
        {
            "slug": "secondary-indexes-when-partitioned",
            "title": "Secondary Indexes When Partitioned",
            "content": (
                "Partitioning by primary key is tidy. The mess starts with **secondary indexes** — say you "
                "partition orders by `order_id` but want to query by `color`. The color index doesn't line up "
                "with the partition key.\n\n"
                "Two designs, each with a tax:\n\n"
                "- **Local (document-partitioned) index**: each partition indexes only its own data. Writes are "
                "cheap, but a read must query *every* partition and merge results — **scatter/gather**.\n"
                "- **Global (term-partitioned) index**: the index itself is partitioned by the term. Reads hit "
                "one partition, but a single write may have to update index entries on *several* partitions."
            ),
            "questions": [
                {
                    "prompt": "What is the challenge of secondary indexes in a partitioned dataset?",
                    "explanation": "Secondary indexes don't map neatly to partition keys. Local (document-based) indexes require scatter/gather reads across all partitions. Global (term-based) indexes are more efficient to read but complicate writes — a single write may need to update index entries on several partitions.",
                    "choices": _c(
                        "Secondary indexes don't align with partition keys: local indexes need scatter/gather reads; global indexes complicate writes.",
                        "Secondary indexes are unsupported in all distributed databases.",
                        "Secondary indexes must be stored on a separate dedicated cluster.",
                        "Using a secondary index forces you to use the same partition scheme as the primary index.",
                    ),
                },
                {
                    "prompt": "A global (term-partitioned) secondary index makes reads efficient but pays a cost where?",
                    "explanation": "Because index entries for one term live on one partition, reads are focused — but a single document write can touch several terms living on different partitions, so writes must update multiple partitions.",
                    "choices": _c(
                        "On writes — one write may need to update index entries spread across multiple partitions.",
                        "On reads — every read must scatter across all partitions.",
                        "On storage — it requires duplicating the entire dataset.",
                        "On the primary key — it forces the primary key to change.",
                    ),
                },
            ],
        },
        {
            "slug": "rebalancing-and-routing",
            "title": "Rebalancing and Request Routing",
            "content": (
                "Nodes join and leave, so partitions must move — **rebalancing**. A clever trick: create *far "
                "more* partitions than nodes up front (say 1000 partitions for 10 nodes). Adding a node just "
                "reassigns some whole partitions to it; **keys never get rehashed**, only the "
                "partition-to-node mapping changes.\n\n"
                "But then clients need to know *which node holds which partition* — the **request routing** "
                "problem. Many systems delegate this to **ZooKeeper**, which holds the authoritative mapping and "
                "notifies routers and clients whenever a partition moves, so everyone's routing tables stay "
                "current without a central load balancer."
            ),
            "questions": [
                {
                    "prompt": "What is the 'fixed number of partitions' rebalancing strategy and why does it simplify operations?",
                    "explanation": "Create far more partitions than nodes upfront (e.g., 1000 partitions for 10 nodes). When a node joins, move some complete partitions to it. Keys never change their partition; only the partition-to-node assignment changes — so no key rehashing is needed.",
                    "choices": _c(
                        "Pre-create many more partitions than nodes; adding a node just reassigns existing partitions without rehashing keys.",
                        "Keep the number of partitions equal to the number of nodes at all times.",
                        "Fixed partitions require all traffic to pause while partitions are moved.",
                        "Each write operation triggers a check to see if rebalancing is needed.",
                    ),
                },
                {
                    "prompt": "What role does ZooKeeper play in request routing for systems like Kafka or HBase?",
                    "explanation": "ZooKeeper holds the authoritative partition-to-node mapping. Routing tiers and clients subscribe to changes. When a rebalance occurs, ZooKeeper notifies subscribers so they can update their routing tables without needing a central load balancer.",
                    "choices": _c(
                        "It maintains the partition-to-node mapping and notifies clients/routers when partitions move.",
                        "It acts as a load balancer, directing each request to the least-loaded node.",
                        "It stores partition data redundantly so any node can answer any request.",
                        "It runs leader election for every individual partition key.",
                    ),
                },
            ],
        },
    ],

    "transactions": [
        {
            "slug": "acid-and-atomicity",
            "title": "ACID and Atomicity",
            "content": (
                "**ACID** describes the guarantees a transaction can provide: **A**tomicity, **C**onsistency, "
                "**I**solation, **D**urability. (The word is marketing-fuzzy, but the ideas are real.)\n\n"
                "**Atomicity** is the all-or-nothing guarantee: every operation in the transaction commits, or "
                "*none* do. If anything fails partway — a crash, a constraint violation — the database rolls "
                "back any partial changes, leaving things exactly as if the transaction never ran.\n\n"
                "This is what lets you safely move money between accounts: you'll never debit one account and "
                "fail to credit the other. **Isolation**, covered next, is about transactions not stepping on "
                "each other when they run concurrently."
            ),
            "questions": [
                {
                    "prompt": "What does 'atomicity' guarantee in ACID transactions?",
                    "explanation": "Atomicity means all operations in the transaction either all commit or all abort — no partial success. If a failure occurs mid-transaction, any partial changes are rolled back, leaving the database as if the transaction never started.",
                    "choices": _c(
                        "All operations succeed together or all are rolled back — no partial commits.",
                        "Concurrent operations cannot interfere with each other.",
                        "Each CPU instruction in the transaction is indivisible.",
                        "Committed data is never erased even after hardware failure.",
                    ),
                },
                {
                    "prompt": "In ACID, which letter specifically addresses concurrent transactions not interfering with each other?",
                    "explanation": "Isolation governs concurrency: it ensures concurrently executing transactions don't see each other's partial, uncommitted effects. Atomicity is all-or-nothing; durability is surviving crashes.",
                    "choices": _c(
                        "Isolation.",
                        "Atomicity.",
                        "Durability.",
                        "Consistency.",
                    ),
                },
            ],
        },
        {
            "slug": "isolation-levels-and-anomalies",
            "title": "Isolation Levels and Their Anomalies",
            "content": (
                "Full isolation (every transaction acting as if it ran alone) is expensive, so databases offer "
                "weaker **isolation levels** that each permit certain **anomalies**.\n\n"
                "- **Read committed** blocks *dirty reads* (seeing uncommitted data) and *dirty writes* — but "
                "still allows **non-repeatable reads**: read a row twice and get different values if another "
                "transaction committed in between.\n"
                "- A **phantom read** is nastier: re-run a *range query* and find new rows that a concurrent "
                "transaction inserted. It's hard to prevent because the new rows didn't exist to lock during "
                "the first read — you need predicate or gap locks.\n\n"
                "Knowing which anomaly each level allows is how you choose the weakest safe setting."
            ),
            "questions": [
                {
                    "prompt": "What anomaly does 'read committed' isolation prevent, and what does it still allow?",
                    "explanation": "Read committed blocks dirty reads (seeing uncommitted data) and dirty writes (overwriting another transaction's uncommitted change). But it still allows non-repeatable reads: the same row read twice within a transaction may return different values if another transaction committed between reads.",
                    "choices": _c(
                        "Prevents dirty reads and dirty writes, but allows non-repeatable reads.",
                        "Prevents all anomalies including phantom reads and write skew.",
                        "Prevents non-repeatable reads but allows dirty reads for performance.",
                        "Prevents dirty writes only; all reads may see uncommitted data.",
                    ),
                },
                {
                    "prompt": "What is a 'phantom read' and why is it harder to prevent than a non-repeatable read?",
                    "explanation": "A phantom read: a transaction re-executes a range query and finds new rows inserted by a concurrently committed transaction. It's harder to prevent because the new rows don't exist yet when the first read happens, so there's nothing to lock. Predicate locks or gap locks are needed.",
                    "choices": _c(
                        "A range query returns different rows on re-execution because new matching rows were inserted concurrently.",
                        "A row disappears and reappears between two reads in the same transaction.",
                        "A read returns NULL for data deleted by a concurrent transaction.",
                        "A read sees another transaction's uncommitted data.",
                    ),
                },
            ],
        },
        {
            "slug": "write-skew-and-serializability",
            "title": "Write Skew and Serializability",
            "content": (
                "Two subtle write anomalies:\n\n"
                "- **Lost update**: two transactions read the *same* record, both modify it, and one silently "
                "overwrites the other.\n"
                "- **Write skew**: two transactions read overlapping data, then write to *different* records, "
                "together breaking an invariant. Classic example: two on-call doctors each check 'are 2 still "
                "on call?', both see yes, and both go off-call — leaving zero.\n\n"
                "The cure is **serializable** isolation. Two-phase locking (**2PL**) is *pessimistic* — it locks "
                "and blocks. **Serializable Snapshot Isolation (SSI)** is *optimistic* — transactions run "
                "lock-free and the system aborts the loser only if a real conflict is detected at commit, giving "
                "much higher throughput under low contention."
            ),
            "questions": [
                {
                    "prompt": "What is 'write skew', and how does it differ from a 'lost update'?",
                    "explanation": "Write skew: two transactions read overlapping data, then each writes to different records, violating an application invariant (e.g., two doctors both go off-call because each saw two doctors were still on call). Lost update: both transactions read and write the same record; one overwrites the other.",
                    "choices": _c(
                        "Write skew: two transactions read overlapping data and write different records, breaking an invariant. Lost update: both write the same record and one overwrites the other.",
                        "Write skew occurs only in distributed systems; lost updates happen on single-node databases.",
                        "They are the same anomaly with different names in different communities.",
                        "Write skew is prevented by read committed; lost updates require serializable isolation.",
                    ),
                },
                {
                    "prompt": "What is 'serializable snapshot isolation' (SSI) and what is its key advantage over two-phase locking (2PL)?",
                    "explanation": "SSI is optimistic: transactions run without acquiring locks; at commit time, the system checks for serialization conflicts and aborts the loser. 2PL is pessimistic: it acquires locks that block concurrent readers and writers. SSI offers much higher throughput under low contention because reads and writes don't block each other.",
                    "choices": _c(
                        "SSI is optimistic (detect conflicts at commit, abort loser); 2PL is pessimistic (block via locks). SSI gives higher throughput under low contention.",
                        "SSI is stronger than 2PL and prevents more anomalies.",
                        "SSI is only used for read-only transactions; 2PL handles writes.",
                        "SSI requires two separate database instances to compare snapshots.",
                    ),
                },
            ],
        },
    ],

    "distributed-systems-trouble": [
        {
            "slug": "unreliable-clocks",
            "title": "Unreliable Clocks",
            "content": (
                "It's tempting to order events across machines by timestamp. **Don't trust wall-clock time** to "
                "establish causality. Every machine's clock drifts at its own rate, and NTP only syncs them "
                "*approximately* — usually within milliseconds, sometimes far worse.\n\n"
                "So node A's timestamp can claim to precede node B's even when A's event actually happened "
                "*later*. Order two events by their wall-clock timestamps and you can get the causality "
                "backwards, silently corrupting data (e.g. last-write-wins picking the wrong write).\n\n"
                "For ordering, you need **logical clocks** (next chapter) — not the time-of-day clock on the wall."
            ),
            "questions": [
                {
                    "prompt": "Why can't distributed systems rely on wall-clock timestamps to order events across nodes?",
                    "explanation": "Clocks on different machines drift at different rates, and NTP synchronization is only approximate (typically within milliseconds but sometimes much worse). A timestamp from node A may claim to be earlier than node B's even if A's event happened later. You cannot safely infer causality from wall-clock time alone.",
                    "choices": _c(
                        "Machine clocks drift and NTP is approximate, so timestamps cannot reliably establish causality across nodes.",
                        "Timestamp comparison is too slow for high-throughput distributed systems.",
                        "Time zone differences make cross-region timestamp comparisons impossible.",
                        "Timestamps only work within a single database transaction.",
                    ),
                },
                {
                    "prompt": "A 'last write wins' conflict resolution based on wall-clock timestamps risks what?",
                    "explanation": "Because clocks drift, the write with the larger timestamp isn't necessarily the one that actually happened later. LWW can therefore silently discard the genuinely newer write, causing data loss.",
                    "choices": _c(
                        "Silently discarding the genuinely newer write because clock skew made it look older.",
                        "Permanently locking the record until clocks resync.",
                        "Doubling write latency while timestamps are compared.",
                        "Forcing all writes to go through a single global clock server.",
                    ),
                },
            ],
        },
        {
            "slug": "split-brain-and-fencing",
            "title": "Split Brain and Fencing Tokens",
            "content": (
                "When the network partitions, two nodes can each conclude *they* are the leader. Both accept "
                "writes; the data diverges. This is **split brain**, and it's one of the scariest failure modes "
                "in distributed systems.\n\n"
                "A defense is the **fencing token**: every time a lock or leadership is granted, the issuer hands "
                "out a monotonically increasing number. Clients attach the token to each write, and storage "
                "**rejects any write carrying a lower token than it has already seen**.\n\n"
                "So a 'zombie' leader — one that paused, missed that it was replaced, and woke up still thinking "
                "it's in charge — gets fenced out the moment it tries to write with its stale token."
            ),
            "questions": [
                {
                    "prompt": "What does the 'split-brain' problem mean in a distributed system?",
                    "explanation": "Split-brain: a network partition causes two nodes each to believe they are the current leader. Both accept writes, producing conflicting state. Single-leader systems prevent this with fencing tokens or epoch numbers that invalidate stale leaders.",
                    "choices": _c(
                        "Two nodes each believe they are the active leader simultaneously due to a network partition.",
                        "The database index is split across nodes, causing inconsistent query results.",
                        "A node's memory is split between two competing workloads, causing OOM.",
                        "Two replicas permanently diverge because replication was never repaired.",
                    ),
                },
                {
                    "prompt": "What is a 'fencing token' and what problem does it solve?",
                    "explanation": "A fencing token is a monotonically increasing number issued with each lock grant. Clients include it on every write request. Storage nodes reject any write with a token lower than the highest seen. This prevents a 'zombie' leader — one that still believes it holds the lock after a new leader was elected — from corrupting data.",
                    "choices": _c(
                        "A monotonically increasing number that prevents an expired lock holder from writing after a new leader is elected.",
                        "A cryptographic token that authenticates requests between distributed nodes.",
                        "A counter tracking how many times a partition has been rebalanced.",
                        "A token passed between nodes to coordinate which handles the next request.",
                    ),
                },
            ],
        },
        {
            "slug": "fault-models-and-impossibility",
            "title": "Fault Models and Impossibility",
            "content": (
                "To reason about failures, you pick a **fault model** — your assumption about *how* nodes fail:\n\n"
                "- **Crash-stop**: a failed node stops forever.\n"
                "- **Crash-recovery**: a node may crash and restart, keeping durable disk state but losing "
                "in-memory state. Most real systems assume this — which is exactly why WALs and durable storage "
                "matter.\n\n"
                "And some uncertainty is **irreducible**. The **Two Generals Problem** shows that two parties "
                "communicating over an unreliable channel can *never* be certain they've agreed — no finite "
                "number of messages suffices. It's the theoretical reason perfect consensus over a lossy network "
                "is impossible; we can only manage the uncertainty, not erase it."
            ),
            "questions": [
                {
                    "prompt": "What is the difference between 'crash-stop' and 'crash-recovery' fault models?",
                    "explanation": "Crash-stop: a failed node stops permanently. Crash-recovery: the node may crash and restart, retaining durable (disk) state but losing in-memory state. Most real systems assume crash-recovery, which is why WALs and durable storage matter — in-memory state must be re-derived after restart.",
                    "choices": _c(
                        "Crash-stop: the node fails permanently. Crash-recovery: the node may restart and recover durable state but loses in-memory state.",
                        "Crash-stop is a software failure; crash-recovery is a hardware failure.",
                        "Crash-stop loses all data; crash-recovery loses only the last transaction.",
                        "They describe the same event but at different levels of granularity.",
                    ),
                },
                {
                    "prompt": "What does the 'two generals problem' prove about distributed systems?",
                    "explanation": "Two armies must coordinate a simultaneous attack over an unreliable messenger; no finite exchange of messages can guarantee both sides commit. In distributed systems this proves no algorithm can achieve perfect consensus over an unreliable channel — some irreducible uncertainty always remains.",
                    "choices": _c(
                        "No algorithm can guarantee consensus over an unreliable communication channel — some uncertainty always remains.",
                        "You need at least two independent nodes for any form of fault tolerance.",
                        "Message ordering cannot be guaranteed in distributed systems.",
                        "Byzantine fault tolerance requires more than two nodes.",
                    ),
                },
            ],
        },
    ],

    "consistency-and-consensus": [
        {
            "slug": "linearizability",
            "title": "Linearizability",
            "content": (
                "**Linearizability** is the strongest single-object consistency model: once a write completes, "
                "*every* subsequent read returns that value. The whole system behaves as if there were a single "
                "copy of the data — a *recency* guarantee.\n\n"
                "Don't confuse it with **serializability**, which is about *transactions* appearing to run in "
                "some serial order (an isolation property). They're **orthogonal** — you can have either without "
                "the other.\n\n"
                "Linearizability is expensive: it needs cross-node coordination and, during a network partition, "
                "forces the minority side to **refuse requests** rather than serve possibly-stale data. That cost "
                "is the heart of the CAP theorem, up next."
            ),
            "questions": [
                {
                    "prompt": "What does 'linearizability' guarantee, and how does it differ from 'serializability'?",
                    "explanation": "Linearizability (recency guarantee): once a write completes, all subsequent reads see the new value — the system appears as a single copy. Serializability (isolation guarantee): concurrent transactions appear to execute in some serial order. They are orthogonal: you can have one without the other.",
                    "choices": _c(
                        "Linearizability: reads see the latest write (single-copy illusion). Serializability: transactions appear in a serial order. They are orthogonal.",
                        "They are the same concept with different names used in different communities.",
                        "Serializability is strictly stronger and implies linearizability.",
                        "Linearizability applies to transactions; serializability applies to individual operations.",
                    ),
                },
                {
                    "prompt": "Why does requiring linearizability come at a high cost in distributed systems?",
                    "explanation": "Linearizability requires that reads reflect the latest write, which means stale replicas can't serve reads and writes must be acknowledged by a quorum. During a network partition, a linearizable system must refuse requests on the minority side rather than serve potentially stale data — sacrificing availability.",
                    "choices": _c(
                        "It requires cross-node coordination, hurts latency, and forces the system to sacrifice availability during partitions.",
                        "It requires storing multiple versions of every record.",
                        "It serializes all writes globally so only one write proceeds at a time.",
                        "It needs a global lock manager that becomes a single point of failure.",
                    ),
                },
            ],
        },
        {
            "slug": "cap-theorem",
            "title": "The CAP Theorem",
            "content": (
                "The **CAP theorem** is widely misquoted. It does *not* say 'pick 2 of 3'. What it actually says: "
                "**when a network partition happens**, you must choose between **C**onsistency (linearizability) "
                "and **A**vailability (every request gets a response).\n\n"
                "Since real networks *do* partition, the partition isn't optional — so the real choice is C-vs-A "
                "*during* a partition. 'CA without P' isn't a meaningful option for a distributed system.\n\n"
                "Practically: a CP system refuses requests on the minority side to stay consistent; an AP system "
                "keeps answering everywhere and reconciles divergence later."
            ),
            "questions": [
                {
                    "prompt": "What does the CAP theorem actually say, and what is its most important practical implication?",
                    "explanation": "CAP: during a network Partition you must choose between Consistency (linearizability) and Availability (responding to every request). Since real networks do partition, you must decide which property to sacrifice. 'CA without P' is not a real option for distributed systems.",
                    "choices": _c(
                        "During a partition you must choose between consistency and availability — 'CA without P' is not a real distributed-system option.",
                        "You can never have both consistency and availability in a distributed system.",
                        "Consistency, availability, and performance are the three things you trade off.",
                        "Using enough replicas lets you achieve all three (C, A, P) simultaneously.",
                    ),
                },
                {
                    "prompt": "During a network partition, how does an AP (availability-favoring) system behave?",
                    "explanation": "An AP system keeps responding on all sides of the partition, accepting that replicas may diverge, and reconciles the differences once the partition heals — trading consistency for availability.",
                    "choices": _c(
                        "It keeps serving requests on all sides and reconciles divergent data after the partition heals.",
                        "It refuses all requests until the partition is resolved.",
                        "It elects a new leader for every request to stay consistent.",
                        "It shuts down the minority side to preserve linearizability.",
                    ),
                },
            ],
        },
        {
            "slug": "logical-clocks-and-consensus",
            "title": "Logical Clocks and Consensus",
            "content": (
                "Since wall clocks can't order events, we use **logical clocks**. A **Lamport timestamp** is just "
                "a counter that advances on each event and on message receipt. Its guarantee: if A causally "
                "precedes B, then `ts(A) < ts(B)`. (The reverse isn't guaranteed — unrelated events can be "
                "ordered arbitrarily.) It captures *causality*, not time of day.\n\n"
                "**Consensus** is getting nodes to agree on a value. **Raft** elects a single leader and "
                "guarantees all nodes end up with the *same log in the same order*. It makes progress as long as "
                "a **majority** can communicate — and it prioritizes safety: with no majority (a partition), it "
                "stops accepting writes rather than risk divergence."
            ),
            "questions": [
                {
                    "prompt": "What is a Lamport timestamp (logical clock) and what ordering property does it provide?",
                    "explanation": "A Lamport timestamp is a counter incremented with each event. If event A causally precedes B, then ts(A) < ts(B). But the converse doesn't hold: two unrelated events might have ts(X) < ts(Y) without any causal link. Lamport clocks capture causal ordering, not wall-clock time.",
                    "choices": _c(
                        "A counter that captures causal ordering: if A → B then ts(A) < ts(B), but not the reverse.",
                        "A clock synchronized via NTP that provides millisecond-accurate distributed timestamps.",
                        "A vector of per-node clocks that captures all concurrent events.",
                        "A global sequence number issued by a single coordinator node.",
                    ),
                },
                {
                    "prompt": "What does the Raft consensus algorithm guarantee, and when does it make progress?",
                    "explanation": "Raft guarantees: a single elected leader, and all committed log entries appear on all nodes in the same order. It makes progress (liveness) when a majority of nodes can communicate. It prioritizes safety over availability — during a partition with no majority, it stops accepting writes.",
                    "choices": _c(
                        "A single agreed-upon log with one leader; progress is guaranteed as long as a majority of nodes can communicate.",
                        "Every node always has an identical copy of data, even during network partitions.",
                        "Zero-downtime leader elections, ensuring no writes are ever rejected.",
                        "Leaderless consensus using a voting round for each individual operation.",
                    ),
                },
            ],
        },
    ],

    "batch-processing": [
        {
            "slug": "unix-philosophy-and-mapreduce",
            "title": "The Unix Philosophy and MapReduce",
            "content": (
                "Batch processing inherited its soul from **Unix pipes**: small programs that each do one thing "
                "well, read from stdin, write to stdout, and compose via uniform interfaces. The output of one is "
                "the input of the next.\n\n"
                "**MapReduce** scales that idea across thousands of machines: each job does one transformation, "
                "and jobs chain together through files in a distributed filesystem (HDFS). Because every step has "
                "the same simple contract, jobs are **composable, independently retryable, and debuggable** — "
                "exactly the properties that make huge pipelines manageable. A small but mighty optimization, the "
                "**combiner**, runs a local pre-aggregation on each mapper to shrink the data crossing the network."
            ),
            "questions": [
                {
                    "prompt": "What Unix philosophy did MapReduce inherit, and why does it matter for large-scale data processing?",
                    "explanation": "Unix programs: do one thing well, communicate via stdin/stdout, compose via pipes. MapReduce: each job does one transformation; jobs chain via HDFS files. This composability makes jobs debuggable, retryable independently, and reusable.",
                    "choices": _c(
                        "Programs do one thing well and compose via uniform interfaces (files/stdin/stdout) — making jobs composable, retryable, and debuggable.",
                        "Programs should be written in C for maximum performance on large datasets.",
                        "Each program automatically parallelizes by using all available CPU cores.",
                        "Programs share mutable state via a central file system for coordination.",
                    ),
                },
                {
                    "prompt": "What is a MapReduce 'combiner' and what problem does it solve?",
                    "explanation": "A combiner is a local mini-reduce that runs on each mapper before the shuffle. For commutative/associative operations (e.g., counts, sums), it partially aggregates data locally, reducing the volume of data sent over the network during the shuffle — the most expensive MapReduce phase.",
                    "choices": _c(
                        "A local pre-aggregation step on each mapper that reduces data sent over the network during the shuffle.",
                        "A process that merges the output of multiple MapReduce jobs into a single result.",
                        "A fault-tolerance mechanism that re-runs failed reduce tasks on a different node.",
                        "A tool that combines small input files into a single split for a mapper.",
                    ),
                },
            ],
        },
        {
            "slug": "joins-and-skew",
            "title": "Joins and Skew in Batch Jobs",
            "content": (
                "Joining two huge datasets in a batch job has its own techniques. A **sort-merge join** sorts "
                "both inputs by the join key, then merges them in one sequential pass — like closing a zipper. "
                "Unlike a hash join, it never has to hold a whole dataset in memory, so it shines when both sides "
                "are large.\n\n"
                "The villain of batch processing is **skew**: a few 'hot' keys (a celebrity user, a popular "
                "product) get far more records than the rest, so one reducer drowns while others idle — a "
                "**straggler**. The standard fix is **salting**: append a random suffix to hot keys to split them "
                "across several reducers, then combine the partial results in a second stage."
            ),
            "questions": [
                {
                    "prompt": "What is a 'sort-merge join' in batch processing and when is it preferred?",
                    "explanation": "Both input datasets are sorted by the join key, then merged in a single sequential pass (like a zipper). Unlike hash joins, it doesn't require holding an entire dataset in memory, making it preferable when both datasets are large or when the data is already sorted.",
                    "choices": _c(
                        "Both inputs are sorted by join key, then merged in one sequential pass — efficient for large datasets without hash table memory pressure.",
                        "The smaller dataset is sorted into the larger one sequentially.",
                        "Sort outputs from different nodes are merged at a central reducer.",
                        "A join that exploits MapReduce's implicit sort to avoid writing a custom comparator.",
                    ),
                },
                {
                    "prompt": "What is the 'skew' problem in batch processing and how is it typically addressed?",
                    "explanation": "Skew: some keys are much more frequent than others (e.g., a celebrity user), so a few reduce tasks receive disproportionately large amounts of data and become stragglers. Common mitigations: salting (append a random suffix to hot keys, split across multiple reducers, then merge) or two-stage aggregation.",
                    "choices": _c(
                        "Hot keys cause some reduce tasks to receive far more data, creating stragglers. Mitigated by salting hot keys or two-stage aggregation.",
                        "Data is unevenly distributed across time, causing some partitions to be much larger.",
                        "Map tasks finish at different speeds because some input files are larger.",
                        "Alphabetical key distribution causes uneven load in the sort phase.",
                    ),
                },
            ],
        },
        {
            "slug": "dataflow-engines",
            "title": "Dataflow Engines",
            "content": (
                "MapReduce has a hidden tax: it **writes all intermediate state to disk** between every map and "
                "reduce stage. For a pipeline with many stages, that's a lot of slow disk round-trips.\n\n"
                "**Dataflow engines** like Spark, Flink, and Tez fix this. They model the whole job as a "
                "**DAG** (directed acyclic graph) of operators and keep intermediate results **in memory** "
                "whenever possible, only spilling to disk when they must. By skipping the forced materialization "
                "between stages, multi-stage pipelines run dramatically faster — which is why Spark largely "
                "displaced raw MapReduce for iterative and interactive workloads."
            ),
            "questions": [
                {
                    "prompt": "What is the key performance advantage of dataflow engines (Spark) over MapReduce?",
                    "explanation": "MapReduce materializes (writes to disk) all intermediate state between every map and reduce stage. Spark builds a DAG of operations and keeps intermediate results in memory when possible, avoiding many expensive disk round-trips for multi-stage pipelines.",
                    "choices": _c(
                        "They avoid materializing all intermediate state to disk between stages, keeping results in memory when possible.",
                        "They support real-time streaming, which MapReduce fundamentally cannot do.",
                        "They are simpler to program because they drop the map/reduce paradigm entirely.",
                        "They use less memory by streaming data through without buffering.",
                    ),
                },
                {
                    "prompt": "How does a dataflow engine model a multi-stage job?",
                    "explanation": "It represents the job as a DAG of operators, which lets the engine schedule stages, keep intermediate data in memory, and recover lost partitions without rerunning everything.",
                    "choices": _c(
                        "As a DAG of operators, enabling in-memory hand-off between stages.",
                        "As a single monolithic map function with no reduce step.",
                        "As an infinite loop that reprocesses the data continuously.",
                        "As a sequence of independent jobs that share nothing.",
                    ),
                },
            ],
        },
    ],

    "stream-processing": [
        {
            "slug": "event-sourcing",
            "title": "Event Sourcing",
            "content": (
                "Instead of storing only the *current* state ('balance = $80'), **event sourcing** stores every "
                "change as an immutable **event** in an append-only log ('+$100', '−$20'). The current state is "
                "just a fold over that log.\n\n"
                "Why bother? The log becomes a perfect **audit trail**, you can ask 'what was the state at time "
                "T?' (temporal queries), debugging is far easier, and — crucially — you can build **brand-new "
                "derived views** later by replaying history. Events are facts that happened; they're never "
                "updated or deleted, only appended. This immutability is what makes the whole approach so powerful."
            ),
            "questions": [
                {
                    "prompt": "What is 'event sourcing' and what is its key advantage over storing current state?",
                    "explanation": "Event sourcing stores every state change as an immutable event in a log; current state is derived by replaying events. Advantages: full audit trail, temporal queries (state at time T), easy debugging, and the ability to build new derived views by replaying the log.",
                    "choices": _c(
                        "Storing every change as an immutable event log; enables full audit trails, temporal queries, and rebuilding derived views.",
                        "Sourcing events from an external system to trigger database writes.",
                        "Using events instead of synchronous HTTP calls between microservices.",
                        "Logging API requests for security auditing.",
                    ),
                },
                {
                    "prompt": "What is CQRS (Command Query Responsibility Segregation) and why is it useful with event sourcing?",
                    "explanation": "CQRS separates write operations (commands that mutate state) from read operations (queries over projections). Combined with event sourcing, the event log is the write model; multiple read models are derived asynchronously from events, each optimized for a different query pattern.",
                    "choices": _c(
                        "Separating write operations (commands) from read operations (queries), each with its own independently optimized model.",
                        "Using a different physical database for read replicas versus the write primary.",
                        "Caching query results to avoid re-querying the command database.",
                        "A microservices pattern where one service handles reads and another handles writes.",
                    ),
                },
            ],
        },
        {
            "slug": "processing-guarantees-and-time",
            "title": "Processing Guarantees and Time",
            "content": (
                "Streams force you to confront **delivery semantics**. *At-least-once* means a message is never "
                "lost but may be processed more than once. *Exactly-once* means each effect happens once — but "
                "true exactly-once is costly, so in practice we achieve the same *visible* result by making "
                "operations **idempotent** on top of at-least-once.\n\n"
                "Time is the other hard part. Events arrive **out of order** (a phone reconnects and dumps an "
                "hour of buffered events). A **watermark** is a threshold that says 'we believe all events up to "
                "time T have now arrived', letting the processor safely close a time window and emit its result "
                "despite stragglers."
            ),
            "questions": [
                {
                    "prompt": "What is the practical difference between 'at-least-once' and 'exactly-once' processing semantics?",
                    "explanation": "At-least-once: messages are never lost but may be re-delivered and processed multiple times. Exactly-once: each message is processed exactly one time. True exactly-once is expensive (requires distributed transactions or idempotency checks). In practice, idempotent at-least-once processing achieves the same visible effect.",
                    "choices": _c(
                        "At-least-once may produce duplicates; exactly-once avoids them, typically via idempotent operations or transactions.",
                        "At-least-once is stronger because it guarantees every message is delivered.",
                        "Exactly-once means each message is processed in under one millisecond.",
                        "They are equivalent in practice because duplicate events have no real-world effect.",
                    ),
                },
                {
                    "prompt": "What is a 'watermark' in stream processing and why is it needed?",
                    "explanation": "A watermark is a timestamp threshold signaling that all events with timestamps ≤ T have been received. Events arrive out of order (a mobile app sends delayed events when it reconnects). The processor uses the watermark to decide when it's safe to close a time window and emit results despite late arrivals.",
                    "choices": _c(
                        "A timestamp threshold signaling all events up to time T have arrived; used to close time windows despite out-of-order events.",
                        "A checkpoint marker that triggers a durable state snapshot for fault recovery.",
                        "A rate limiter that pauses processing when the input stream is too fast.",
                        "A message that marks the boundary between two Kafka topic partitions.",
                    ),
                },
            ],
        },
        {
            "slug": "stream-joins",
            "title": "Stream Joins",
            "content": (
                "Joining streams is trickier than joining static tables, because the inputs never stop. A common "
                "and useful case is the **stream-table join**: enrich each incoming event with data from a "
                "slowly-changing reference table.\n\n"
                "For example, join a click-stream with user profiles to attach each click's user details. The "
                "trick is to keep the table in the processor's **local state** and look up each event locally — "
                "avoiding a remote database round-trip *per event*, which would never keep up with a high-throughput "
                "stream. The table is itself kept fresh by consuming a change stream (a *changelog*) of updates to "
                "those profiles."
            ),
            "questions": [
                {
                    "prompt": "What is a 'stream-table join' and what problem does it solve?",
                    "explanation": "A stream-table join enriches each stream event with data from a slowly-changing lookup table (e.g., joining a click-stream with user profiles). The processor keeps the table in local state and looks up each event locally, avoiding expensive remote database calls per event.",
                    "choices": _c(
                        "Enriching each stream event with data from a slowly-changing reference table kept in local processor state.",
                        "Joining two high-throughput event streams on a common key in real time.",
                        "Converting a batch table into a streaming format for incremental processing.",
                        "Filtering stream events based on membership in a database table.",
                    ),
                },
                {
                    "prompt": "Why keep the reference table in the processor's local state for a stream-table join?",
                    "explanation": "A high-throughput stream can't afford a remote database call for every event. Keeping the table in local state makes each lookup fast and local, so the join can keep up with the stream.",
                    "choices": _c(
                        "To avoid a slow remote database lookup on every single event.",
                        "To guarantee exactly-once delivery of the stream.",
                        "Because streams cannot read from databases at all.",
                        "To compress the reference table before joining.",
                    ),
                },
            ],
        },
    ],

    "future-of-data-systems": [
        {
            "slug": "unbundling-the-database",
            "title": "Unbundling the Database",
            "content": (
                "A traditional database bundles many functions into one box: storage, indexing, caching, "
                "replication, transactions, a query engine. DDIA's closing vision is **unbundling** — using "
                "purpose-built tools for each function and wiring them together explicitly.\n\n"
                "Kafka for the durable log, Elasticsearch for search, Redis for caching, Flink for stream "
                "processing — each does one job superbly, composed into a system tailored to your needs. The "
                "**lambda architecture** is one concrete pattern in this spirit: a slow-but-accurate **batch "
                "layer** plus a fast-but-approximate **speed layer**, combining freshness with eventual "
                "correctness."
            ),
            "questions": [
                {
                    "prompt": "What does 'unbundling the database' mean in DDIA's final chapter?",
                    "explanation": "Traditional databases bundle storage, indexing, caching, replication, transactions, and a query engine into one system. 'Unbundling' means using purpose-built tools for each function (Kafka for durable log, Elasticsearch for search, Redis for caching, Flink for stream processing) and wiring them together explicitly.",
                    "choices": _c(
                        "Using specialized tools (Kafka, Elasticsearch, Redis, Flink) for each database function and composing them explicitly.",
                        "Breaking a monolithic application into microservices each with its own database.",
                        "Separating the storage engine from the query engine for independent scaling.",
                        "Removing ACID guarantees from a database to gain higher performance.",
                    ),
                },
                {
                    "prompt": "What is the 'lambda architecture' and what tension does it try to resolve?",
                    "explanation": "Lambda architecture: a batch layer (accurate, slow — reprocesses all historical data) plus a speed layer (approximate, fast — handles recent data only). It resolves the tension between latency and correctness: the speed layer gives low-latency results; the batch layer corrects them over time.",
                    "choices": _c(
                        "A dual-layer design combining accurate batch processing and low-latency stream processing to balance freshness and correctness.",
                        "A serverless architecture pattern using AWS Lambda for event-driven data processing.",
                        "A three-tier architecture: ingestion, processing, and serving layers.",
                        "A stream-only architecture that eliminates batch processing entirely.",
                    ),
                },
            ],
        },
        {
            "slug": "systems-of-record-and-derived-data",
            "title": "Systems of Record and Derived Data",
            "content": (
                "A clarifying distinction runs through all of data engineering:\n\n"
                "- The **system of record** is the authoritative source of truth — what actually happened. There's "
                "exactly one, and it's normalized.\n"
                "- **Derived data** is computed *from* the source: caches, search indexes, materialized views, ML "
                "features. It's redundant by design.\n\n"
                "The liberating insight: derived data can always be **thrown away and rebuilt** from the system of "
                "record. That makes it safe to add a new index or cache — if it breaks, you rebuild it. Most of "
                "modern data infrastructure is just keeping derived data in sync with the source of truth."
            ),
            "questions": [
                {
                    "prompt": "What is the distinction between 'system of record' and 'derived data'?",
                    "explanation": "The system of record (source of truth) holds the authoritative version — what actually happened. Derived data (caches, search indexes, ML models, materialized views) is computed by transforming the source. Derived data can always be discarded and rebuilt from the system of record.",
                    "choices": _c(
                        "The system of record is authoritative; derived data is computed from it and can be rebuilt if lost.",
                        "Derived data is more recent and accurate than the system of record.",
                        "The system of record is always a relational database; derived data lives in NoSQL.",
                        "They are the same — all data is ultimately derived from other data.",
                    ),
                },
                {
                    "prompt": "According to DDIA's conclusion, what is the relationship between 'reads' and 'writes' in the broader view of data systems?",
                    "explanation": "DDIA's concluding insight: every read is a query over derived state; caches, indexes, and materialized views are all precomputed query results. The boundary between a 'database' and a 'stream processor' blurs — both transform inputs (writes) into derived outputs (read models).",
                    "choices": _c(
                        "Reads are queries over derived state; caches and indexes are precomputed results — the line between storage and streaming blurs.",
                        "Writes are always more expensive than reads; systems should minimize writes.",
                        "Reads and writes are independent; optimizing one doesn't affect the other.",
                        "Writes create state permanently; reads are ephemeral and leave no trace.",
                    ),
                },
            ],
        },
        {
            "slug": "end-to-end-correctness",
            "title": "End-to-End Correctness",
            "content": (
                "Finally, where should correctness live? The **end-to-end argument** says: guarantees from "
                "lower layers — the network's checksums, the database's transactions — are *necessary but not "
                "sufficient*. Only the application understands what 'correct' actually means for its users.\n\n"
                "Take at-least-once delivery: the infrastructure can promise the message arrives, but only the "
                "*application* can use an **idempotency key** to ensure a duplicate payment isn't charged twice. "
                "True correctness has to be enforced at the endpoints. Lower-level guarantees help, but you can't "
                "delegate the final responsibility for correctness away from the application itself."
            ),
            "questions": [
                {
                    "prompt": "What does the 'end-to-end argument' suggest about where to enforce data correctness?",
                    "explanation": "The end-to-end argument: guarantees provided by lower-level components (the network, the database) are insufficient on their own. The application must verify correctness at the endpoints (e.g., using idempotency keys for at-least-once delivery), because only the application understands its full correctness requirements.",
                    "choices": _c(
                        "Correctness must be verified at the application level; lower-level guarantees are necessary but not sufficient.",
                        "End-to-end encryption provides sufficient data integrity for all applications.",
                        "Every intermediate system should validate data independently before passing it downstream.",
                        "Distributed transactions at the infrastructure level provide end-to-end correctness.",
                    ),
                },
                {
                    "prompt": "How does an idempotency key illustrate the end-to-end argument for at-least-once delivery?",
                    "explanation": "The infrastructure may deliver a message more than once; only the application, by recognizing a repeated idempotency key, can ensure the operation's effect (e.g., a charge) happens just once. Correctness is enforced at the endpoint.",
                    "choices": _c(
                        "The application uses the key to recognize duplicates so the effect happens once, despite redelivery.",
                        "The network uses the key to encrypt each message end-to-end.",
                        "The database uses the key to shard data across partitions.",
                        "The key guarantees messages are delivered in strict order.",
                    ),
                },
            ],
        },
    ],
}


def seed() -> None:
    conn = connect()

    # Content is fully seeded (not user-authored), so a clean rebuild is the
    # simplest, safest migration when the question/lesson schema changes.
    conn.executescript(
        """
        DROP TABLE IF EXISTS sd_choices;
        DROP TABLE IF EXISTS sd_questions;
        DROP TABLE IF EXISTS sd_lesson_progress;
        DROP TABLE IF EXISTS sd_lessons;
        DROP TABLE IF EXISTS sd_progress;
        """
    )
    conn.commit()
    init_schema(conn)

    lesson_count = 0
    question_count = 0

    for topic in TOPICS:
        conn.execute(
            """
            INSERT INTO sd_topics (slug, title, description, chapter_num, part_num, position_order, prerequisites)
            VALUES (:slug, :title, :description, :chapter_num, :part_num, :position_order, :prerequisites)
            ON CONFLICT(slug) DO UPDATE SET
                title = excluded.title,
                description = excluded.description,
                chapter_num = excluded.chapter_num,
                part_num = excluded.part_num,
                position_order = excluded.position_order,
                prerequisites = excluded.prerequisites
            """,
            topic,
        )
        conn.commit()

        topic_row = conn.execute(
            "SELECT id FROM sd_topics WHERE slug = ?", (topic["slug"],)
        ).fetchone()
        topic_id = topic_row["id"]

        for l_order, lesson in enumerate(LESSONS.get(topic["slug"], []), start=1):
            cur = conn.execute(
                """
                INSERT INTO sd_lessons (topic_id, slug, title, content, position_order)
                VALUES (?, ?, ?, ?, ?)
                """,
                (topic_id, lesson["slug"], lesson["title"], lesson["content"], l_order),
            )
            lesson_id = cur.lastrowid
            lesson_count += 1

            for q_order, q in enumerate(lesson["questions"], start=1):
                qcur = conn.execute(
                    "INSERT INTO sd_questions (topic_id, lesson_id, position_order, prompt, explanation) VALUES (?, ?, ?, ?, ?)",
                    (topic_id, lesson_id, q_order, q["prompt"], q["explanation"]),
                )
                question_id = qcur.lastrowid
                question_count += 1
                for c in q["choices"]:
                    conn.execute(
                        "INSERT INTO sd_choices (question_id, text, is_correct) VALUES (?, ?, ?)",
                        (question_id, c["text"], 1 if c["is_correct"] else 0),
                    )
        conn.commit()

    conn.close()
    print(
        f"Seeded {len(TOPICS)} topics, {lesson_count} lessons, {question_count} questions."
    )


if __name__ == "__main__":
    seed()
