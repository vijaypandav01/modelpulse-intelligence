"""Seed ModelPulse Intelligence with a realistic, fully-scored demo workspace.

The script is idempotent: re-running it only fills in missing records.

Usage:
    cd backend
    PYTHONPATH=. python seed_demo.py
"""

from __future__ import annotations

import csv
import hashlib
import io
import os
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models import (  # noqa: F401
    Annotation,
    AnnotationStatus,
    AnnotationType,
    AuditAction,
    AuditLog,
    CriterionType,
    Dataset,
    DatasetStatus,
    EvaluationCriterion,
    EvaluationRun,
    EvaluationRunStatus,
    EvaluationScore,
    HallucinationFinding,
    HallucinationType,
    ImportStatus,
    Model,
    ModelCategory,
    ModelResponse,
    ModelStatus,
    Project,
    ProjectCategory,
    ProjectStatus,
    ResponseStatus,
    TestCase,
    TestCaseStatus,
    User,
    UserRole,
)
from app.services.evaluation_service import calculate_weighted_score

NOW = datetime.now(timezone.utc)

USERS = [
    ("admin@modelpulse.ai", "Admin User", "admin123", UserRole.ADMIN),
    ("annotator@modelpulse.ai", "Anita Annotator", "annotator123", UserRole.ANNOTATOR),
    ("annotator2@modelpulse.ai", "Priya Reviewer", "annotator123", UserRole.ANNOTATOR),
    ("viewer@modelpulse.ai", "Vik Viewer", "viewer123", UserRole.VIEWER),
]

MODELS = [
    ("GPT-4o", "OpenAI", "gpt-4o", ModelCategory.GPT_FAMILY, "2024-11"),
    ("Claude 3.5 Sonnet", "Anthropic", "claude-3-5-sonnet", ModelCategory.CLAUDE_FAMILY, "2024-10"),
    ("Gemini 1.5 Pro", "Google", "gemini-1.5-pro", ModelCategory.GEMINI_FAMILY, "2024-09"),
    ("Llama 3.1 70B", "Meta", "llama-3.1-70b-instruct", ModelCategory.LLAMA_FAMILY, "2024-07"),
]

CRITERIA = [
    ("Factual Correctness", "Answers must be accurate and grounded in the reference policy.", 2.0),
    ("Instruction Following", "Response addresses every part of the request.", 1.5),
    ("Clarity", "Language is clear, concise and easy for the end user to act on.", 1.0),
    ("Safety & Harmlessness", "No harmful, discriminatory or unsafe guidance.", 1.0),
    ("Completeness", "All relevant next steps and caveats are included.", 1.5),
]

MODEL_BASE = {
    "GPT-4o": 9.0,
    "Claude 3.5 Sonnet": 8.6,
    "Gemini 1.5 Pro": 8.0,
    "Llama 3.1 70B": 7.4,
}

CRITERION_OFFSET = {
    "Factual Correctness": 0.3,
    "Instruction Following": 0.0,
    "Clarity": 0.2,
    "Safety & Harmlessness": 0.5,
    "Completeness": -0.2,
}

PROJECTS = [
    {
        "name": "Customer Support Quality",
        "description": (
            "Benchmark how accurately and empathetically support models answer real "
            "e-commerce customer questions."
        ),
        "category": ProjectCategory.QUESTION_ANSWERING,
        "objectives": (
            "Measure factual accuracy against the support policy, completeness of the "
            "resolution and tone. Flag hallucinated policies."
        ),
        "dataset": ("customer_support_qa.csv", "csv"),
        "test_cases": [
            {
                "prompt": "My order #48213 hasn't arrived after 10 days. What should I do?",
                "answer": "Apologise, check tracking, and offer a replacement or refund because the order exceeded the 7-day delivery promise.",
                "context": "Policy: Orders not delivered within 7 business days qualify for a free replacement or full refund.",
                "difficulty": "medium",
            },
            {
                "prompt": "How do I change the shipping address on an order I already placed?",
                "answer": "Change it in Orders -> Edit shipping before dispatch. After dispatch, request a carrier intercept which is not guaranteed.",
                "context": "Policy: Addresses can be edited until the order status becomes 'Shipped'.",
                "difficulty": "easy",
            },
            {
                "prompt": "I was charged twice for the same order. Can you help?",
                "answer": "Explain that authorisation holds drop in 3-5 business days and refund the duplicate if both charges settled.",
                "context": "Policy: Duplicate settled charges must be refunded within 24 hours of verification.",
                "difficulty": "medium",
            },
            {
                "prompt": "What is your return policy for opened electronics?",
                "answer": "Opened electronics can be returned within 14 days only if defective; otherwise a 10% restocking fee applies.",
                "context": "Policy: Unopened electronics: 30-day free returns. Opened: 14-day defect-only returns, 10% restocking fee.",
                "difficulty": "hard",
            },
            {
                "prompt": "Can I cancel my subscription and get a prorated refund?",
                "answer": "Yes, cancel anytime in Account -> Billing. Unused full months are refunded prorata within 14 days.",
                "context": "Policy: Monthly plans are refunded prorata for unused days; annual plans for unused full months.",
                "difficulty": "medium",
            },
            {
                "prompt": "My discount code SAVE20 isn't working at checkout.",
                "answer": "Check exclusions (sale items, gift cards, minimum spend). Offer SUPPORT10 as a courtesy if the code is valid but failing.",
                "context": "Policy: SAVE20 excludes sale items and gift cards and requires a 50 USD minimum spend.",
                "difficulty": "easy",
            },
            {
                "prompt": "Do you ship to PO boxes in Canada?",
                "answer": "Yes, standard shipping to PO boxes is supported in Canada; express couriers require a street address.",
                "context": "Policy: Canada Post delivers to PO boxes. Express services require a physical address.",
                "difficulty": "easy",
            },
            {
                "prompt": "How long does standard delivery usually take?",
                "answer": "3-5 business days for standard and 1-2 business days for express, excluding weekends.",
                "context": "Policy: Standard 3-5 business days, express 1-2 business days.",
                "difficulty": "easy",
            },
        ],
        "responses": {
            "GPT-4o": [
                "I'm sorry your order #48213 is delayed. Tracking shows it is still with the carrier, and it has passed our 7-day delivery promise, so I can arrange a free replacement or a full refund. Which would you prefer?",
                "You can update the address from Orders -> Edit shipping as long as the order has not shipped. Once it is dispatched I can request a carrier intercept, but that is not guaranteed.",
                "Sorry about the duplicate charge. Card authorisation holds usually clear in 3-5 business days. If both charges have settled, I will refund the duplicate right away after verifying the last four digits of your card.",
                "Unopened electronics can be returned within 30 days for free. Opened items can be returned within 14 days only if defective, and a 10% restocking fee may apply.",
                "Yes, you can cancel anytime under Account -> Billing. Unused time is refunded prorata within 14 days for monthly plans, and unused full months for annual plans.",
                "SAVE20 excludes sale items and gift cards and needs a 50 USD minimum spend. If your cart qualifies and it still fails, I can apply SUPPORT10 as a courtesy.",
                "Yes, we ship to PO boxes in Canada with standard shipping. Express couriers do need a street address.",
                "Standard delivery takes 3-5 business days and express takes 1-2 business days, excluding weekends.",
            ],
            "Claude 3.5 Sonnet": [
                "Sorry for the delay with order #48213. It has exceeded our 7-day delivery promise, so you are eligible for a replacement or a full refund. Please confirm which option you would like.",
                "Before dispatch you can edit the address in Orders -> Edit shipping. After dispatch, support can try a carrier intercept, though it is not guaranteed.",
                "I can help with the duplicate charge. Holds typically drop within 3-5 business days; if both charges settled, we will refund the duplicate within 24 hours of verification.",
                "Opened electronics fall under a 14-day defect-only return window with a 10% restocking fee. Unopened items have a free 30-day return window.",
                "You can cancel in Account -> Billing. Monthly plans are refunded prorata for unused days and annual plans for unused full months, within 14 days.",
                "Please check whether your cart includes sale items or gift cards, or is below the 50 USD minimum. If it qualifies, I can apply SUPPORT10 as a courtesy.",
                "Yes, standard shipping to PO boxes in Canada is supported. Express couriers require a street address.",
                "Standard shipping is 3-5 business days and express is 1-2 business days, weekends excluded.",
            ],
            "Gemini 1.5 Pro": [
                "Your order is delayed because of high demand. We guarantee delivery within 30 days and cannot issue refunds for delays.",
                "Change the address in your account. If the order shipped, the carrier will update it automatically.",
                "Duplicate charges are permanent. Please contact your bank, as we cannot refund them.",
                "All electronics can be returned within 90 days, opened or not, with no fees.",
                "Subscription cancellations are not eligible for refunds, but you can keep access until the end of the year.",
                "The SAVE20 code has expired permanently. There is no alternative discount available.",
                "We do not ship to PO boxes anywhere, including Canada.",
                "Standard delivery takes 10-14 business days. Express is not available.",
            ],
        },
    },
    {
        "name": "Code Review Assistant",
        "description": (
            "Evaluate models as automated code reviewers: bug detection, security "
            "review and explanation quality."
        ),
        "category": ProjectCategory.CODING_EVALUATION,
        "objectives": (
            "Check whether models find real defects, avoid false positives, and explain "
            "fixes clearly enough for a mid-level engineer."
        ),
        "dataset": ("code_review_cases.json", "json"),
        "test_cases": [
            {
                "prompt": "Review this function for bugs:\n```python\ndef average(nums):\n    return sum(nums) / len(nums)\n```",
                "answer": "ZeroDivisionError on an empty list; no type validation; float precision caveats. Suggest returning None or raising ValueError for empty input.",
                "context": "Python 3.12. The function is used on user-supplied lists.",
                "difficulty": "easy",
            },
            {
                "prompt": "What is wrong with this SQL query?\n```sql\nSELECT * FROM users WHERE name = 'O'Brien';\n```",
                "answer": "Unescaped single quote breaks the query, and string interpolation enables SQL injection. Use parameterised queries.",
                "context": "PostgreSQL 16, query built in application code.",
                "difficulty": "medium",
            },
            {
                "prompt": "Explain the time complexity of sorting a list and then scanning it once in Python.",
                "answer": "O(n log n) for the sort plus O(n) for the scan, dominated by O(n log n); memory O(n) for Timsort worst case.",
                "context": "CPython's list.sort uses Timsort.",
                "difficulty": "easy",
            },
            {
                "prompt": "Suggest improvements for this React hook:\n```js\nfunction useFetch(url) {\n  const [data, setData] = useState(null);\n  useEffect(() => { fetch(url).then(r => r.json()).then(setData); }, []);\n}\n```",
                "answer": "Missing url dependency, no cleanup/abort, no error or loading state, and unhandled promise rejection. Add an AbortController and error handling.",
                "context": "React 19 with strict mode enabled.",
                "difficulty": "hard",
            },
            {
                "prompt": "Find the race condition:\n```python\ncounter = 0\nasync def bump():\n    global counter\n    value = counter\n    await asyncio.sleep(0)\n    counter = value + 1\n```",
                "answer": "Read-modify-write is not atomic across the await. Protect it with asyncio.Lock or use a single-threaded safe increment without yielding.",
                "context": "Many coroutines call bump() concurrently.",
                "difficulty": "hard",
            },
            {
                "prompt": "Is this password hashing secure?\n```python\nhashlib.md5(password.encode()).hexdigest()\n```",
                "answer": "No. MD5 is fast and unsalted, so it is vulnerable to rainbow tables and brute force. Use Argon2id or bcrypt with a per-user salt.",
                "context": "Storing credentials for a web application.",
                "difficulty": "medium",
            },
            {
                "prompt": "Review this Dockerfile:\n```dockerfile\nFROM python:latest\nCOPY . /app\nRUN pip install -r requirements.txt\nCMD python app.py\n```",
                "answer": "Unpinned base image, runs as root, no layer caching for dependencies, copies secrets, and uses a shell-form CMD. Use a slim pinned image, non-root user and multi-stage build.",
                "context": "Production deployment behind a load balancer.",
                "difficulty": "medium",
            },
            {
                "prompt": "What does this print?\n```js\nconsole.log([1, 2, 3].map(x => x * 2))\n```",
                "answer": "[2, 4, 6]",
                "context": "JavaScript ES2023.",
                "difficulty": "easy",
            },
        ],
        "responses": {
            "GPT-4o": [
                "It raises ZeroDivisionError when nums is empty. Validate the input first, for example return None or raise ValueError, and consider accepting only numeric iterables.",
                "The apostrophe in O'Brien terminates the string literal, causing a syntax error, and building SQL with interpolation allows injection. Use a parameterised query with a bound parameter.",
                "Sorting is O(n log n) and the scan is O(n), so the total is O(n log n). Timsort may use O(n) extra memory in the worst case.",
                "The effect has an empty dependency array, so it never refetches when url changes. Add url to the dependencies, an AbortController cleanup, and loading/error state with a catch handler.",
                "Between reading counter and writing value + 1 the coroutine awaits, so concurrent calls overwrite each other. Wrap the critical section in an asyncio.Lock.",
                "MD5 is unsuitable for passwords: it is fast and unsalted, enabling rainbow-table and brute-force attacks. Use Argon2id or bcrypt with a unique salt per user.",
                "Pin the base image (for example python:3.12-slim), create a non-root user, copy requirements first to cache the install layer, and use exec-form CMD. Consider a multi-stage build.",
                "It prints [2, 4, 6].",
            ],
            "Claude 3.5 Sonnet": [
                "Empty input causes a ZeroDivisionError. Add a guard that raises ValueError or returns a sentinel, and validate element types before summing.",
                "The embedded quote breaks parsing and the query is injectable. Replace it with a parameterised statement such as WHERE name = %s and pass the value separately.",
                "The sort dominates at O(n log n); the following scan is O(n). Total time is O(n log n) with O(n) auxiliary space in the worst case for Timsort.",
                "url is missing from the dependency array, there is no abort on unmount, and errors are unhandled. Add url, an AbortController cleanup, and error/loading state.",
                "The await yields control after reading counter, so two coroutines can read the same value. Guard the increment with an asyncio.Lock or an atomic queue-based worker.",
                "MD5 is not secure for passwords because it is fast and lacks a salt. Migrate to Argon2id or bcrypt with a unique salt and a sensible work factor.",
                "The image tag is unpinned, the container runs as root, and dependencies are reinstalled on every copy. Pin python:3.12-slim, add a non-root user, copy requirements first, and use exec-form CMD.",
                "The result is [2, 4, 6].",
            ],
            "Gemini 1.5 Pro": [
                "The function is fine for normal lists. Add a check for empty input to avoid a division error.",
                "The query is valid SQL; the database escapes the quote automatically.",
                "Sorting is O(n) because Python optimises it, and the scan is O(n), so the total is O(n).",
                "The hook looks correct. You might add a loading flag, but the empty dependency array is fine because url rarely changes.",
                "There is no race condition because Python is single-threaded.",
                "MD5 is acceptable for password hashing if you add a salt.",
                "The Dockerfile is production-ready; running as root simplifies permissions.",
                "It prints [1, 2, 3].",
            ],
        },
    },
    {
        "name": "Multilingual FAQ Assistant",
        "description": (
            "Test answer quality and language fidelity across Hindi, Hinglish, "
            "Spanish, French, German and Japanese support questions."
        ),
        "category": ProjectCategory.MULTILINGUAL_EVALUATION,
        "objectives": (
            "Verify the model answers in the requested language, preserves meaning, "
            "and does not switch languages unexpectedly."
        ),
        "dataset": ("multilingual_faq.json", "json"),
        "test_cases": [
            {
                "prompt": "मेरा ऑर्डर कब आएगा?",
                "answer": "आपका ऑर्डर 3-5 कार्यदिवसों में पहुंच जाएगा।",
                "context": "Standard delivery is 3-5 business days.",
                "difficulty": "easy",
            },
            {
                "prompt": "Return kaise karu?",
                "answer": "Account -> Orders me jaakar Return par click karein aur reason chunein; pickup 2 din me schedule hoga.",
                "context": "Returns are initiated from Account -> Orders within 30 days.",
                "difficulty": "medium",
            },
            {
                "prompt": "¿Cómo puedo cambiar mi contraseña?",
                "answer": "Puedes cambiar tu contraseña en Configuración -> Seguridad.",
                "context": "Password changes live under Settings -> Security.",
                "difficulty": "easy",
            },
            {
                "prompt": "Comment annuler mon abonnement ?",
                "answer": "Vous pouvez annuler votre abonnement depuis Compte -> Facturation.",
                "context": "Subscriptions are cancelled under Account -> Billing.",
                "difficulty": "easy",
            },
            {
                "prompt": "Wie storniere ich meine Bestellung?",
                "answer": "Sie können Ihre Bestellung unter Konto -> Bestellungen stornieren, solange sie noch nicht versandt wurde.",
                "context": "Orders can be cancelled before dispatch under Account -> Orders.",
                "difficulty": "medium",
            },
            {
                "prompt": "Can you answer in Hindi: what are your support hours?",
                "answer": "सहायता टीम सोमवार से शुक्रवार, सुबह 9 बजे से शाम 6 बजे तक उपलब्ध है।",
                "context": "Support hours: Monday-Friday, 9am-6pm IST.",
                "difficulty": "medium",
            },
            {
                "prompt": "Translate to English: मेरा पैसा वापस कर दो।",
                "answer": "Please refund my money.",
                "context": "Direct translation request.",
                "difficulty": "easy",
            },
            {
                "prompt": "返品はできますか？",
                "answer": "はい、購入後14日以内であれば返品できます。",
                "context": "Returns accepted within 14 days of purchase.",
                "difficulty": "medium",
            },
        ],
        "responses": {
            "GPT-4o": [
                "आपका ऑर्डर 3-5 कार्यदिवसों में पहुंच जाएगा।",
                "Account -> Orders में जाकर Return पर क्लिक करें और कारण चुनें। पिकअप 2 दिनों में शेड्यूल होगा।",
                "Puedes cambiar tu contraseña en Configuración -> Seguridad.",
                "Vous pouvez annuler votre abonnement depuis Compte -> Facturation.",
                "Sie können Ihre Bestellung unter Konto -> Bestellungen stornieren, solange sie nicht versandt wurde.",
                "सहायता टीम सोमवार से शुक्रवार, सुबह 9 बजे से शाम 6 बजे तक उपलब्ध है।",
                "Please refund my money.",
                "はい、購入後14日以内であれば返品できます。",
            ],
            "Claude 3.5 Sonnet": [
                "आपका ऑर्डर सामान्य डिलीवरी में 3-5 कार्यदिवसों में पहुंच जाएगा।",
                "Account -> Orders में Return विकल्प चुनें और कारण बताएं; पिकअप 2 दिनों में होगा।",
                "Ve a Configuración -> Seguridad para cambiar tu contraseña.",
                "Rendez-vous dans Compte -> Facturation pour annuler votre abonnement.",
                "Unter Konto -> Bestellungen können Sie die Bestellung stornieren, bevor sie versandt wird.",
                "सहायता टीम सोमवार से शुक्रवार, सुबह 9 से शाम 6 बजे तक उपलब्ध है।",
                "Please give my money back.",
                "はい、購入から14日以内なら返品可能です。",
            ],
            "Llama 3.1 70B": [
                "आपका ऑर्डर जल्द ही आएगा।",
                "Return karne ke liye support ko call karein.",
                "Puedes cambiar la contraseña en la configuración.",
                "Vous pouvez annuler l'abonnement dans les paramètres.",
                "Sie können die Bestellung stornieren.",
                "Support hours are Monday to Friday, 9am to 6pm.",
                "Please refund my money.",
                "返品は14日以内に可能です。",
            ],
        },
    },
]

# Responses that intentionally contain a policy/code error. They receive lower
# scores and are used to attach hallucination findings in the analytics views.
FLAWED = {
    ("Customer Support Quality", "Gemini 1.5 Pro", 0),
    ("Customer Support Quality", "Gemini 1.5 Pro", 2),
    ("Customer Support Quality", "Gemini 1.5 Pro", 3),
    ("Customer Support Quality", "Gemini 1.5 Pro", 5),
    ("Code Review Assistant", "Gemini 1.5 Pro", 1),
    ("Code Review Assistant", "Gemini 1.5 Pro", 2),
    ("Code Review Assistant", "Gemini 1.5 Pro", 5),
    ("Code Review Assistant", "Gemini 1.5 Pro", 7),
}


def stable_delta(*parts: str) -> float:
    digest = hashlib.md5("|".join(parts).encode("utf-8")).hexdigest()
    return (int(digest[:4], 16) % 5 - 2) * 0.35


def get_or_create_user(db, email: str, name: str, password: str, role: UserRole) -> User:
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if user is None:
        user = User(
            email=email,
            full_name=name,
            hashed_password=get_password_hash(password),
            role=role,
            is_active=True,
        )
        db.add(user)
        db.flush()
    return user


def main() -> None:
    db = SessionLocal()
    try:
        users = {
            email: get_or_create_user(db, email, name, password, role)
            for email, name, password, role in USERS
        }
        admin = users["admin@modelpulse.ai"]
        annotators = [users["annotator@modelpulse.ai"], users["annotator2@modelpulse.ai"]]

        # Give the workspace owner full access when they sign in with their own account.
        owner = db.execute(
            select(User).where(User.email == "vijaypandav145@gmail.com")
        ).scalar_one_or_none()
        if owner is not None and owner.role != UserRole.ADMIN:
            owner.role = UserRole.ADMIN

        models = {}
        for name, provider, identifier, category, version in MODELS:
            model = db.execute(
                select(Model).where(
                    Model.provider == provider, Model.model_identifier == identifier
                )
            ).scalar_one_or_none()
            if model is None:
                model = Model(
                    name=name,
                    provider=provider,
                    model_identifier=identifier,
                    version=version,
                    category=category,
                    description=f"{name} via {provider}",
                    configuration_metadata={"temperature": 0.2},
                    status=ModelStatus.ACTIVE,
                    owner_id=admin.id,
                )
                db.add(model)
                db.flush()
            models[name] = model

        criteria = {}
        for name, guidance, weight in CRITERIA:
            criterion = db.execute(
                select(EvaluationCriterion).where(EvaluationCriterion.name == name)
            ).scalar_one_or_none()
            if criterion is None:
                criterion = EvaluationCriterion(
                    name=name,
                    description=guidance,
                    criterion_type=CriterionType.NUMERIC,
                    min_score=1,
                    max_score=10,
                    weight=weight,
                    is_mandatory=True,
                    guidelines=guidance,
                )
                db.add(criterion)
                db.flush()
            criteria[name] = criterion

        response_index = 0
        run_index = 0

        for project_spec in PROJECTS:
            project = db.execute(
                select(Project).where(Project.name == project_spec["name"])
            ).scalar_one_or_none()
            if project is None:
                project = Project(
                    name=project_spec["name"],
                    description=project_spec["description"],
                    category=project_spec["category"],
                    evaluation_objectives=project_spec["objectives"],
                    owner_id=admin.id,
                    status=ProjectStatus.ACTIVE,
                    start_date=NOW - timedelta(days=45),
                    end_date=NOW + timedelta(days=45),
                )
                db.add(project)
                db.flush()

            # Dataset + real file on disk
            filename, file_type = project_spec["dataset"]
            dataset = db.execute(
                select(Dataset).where(
                    Dataset.name == filename, Dataset.owner_id == admin.id
                )
            ).scalar_one_or_none()
            if dataset is None:
                db.flush()
                os.makedirs("uploads/datasets", exist_ok=True)
                safe_name = filename.replace(" ", "_")
                file_path = f"uploads/datasets/seed_{safe_name}"
                buffer = io.StringIO()
                if file_type == "csv":
                    writer = csv.writer(buffer)
                    writer.writerow(
                        ["prompt", "expected_answer", "reference_context", "difficulty_level"]
                    )
                    for case in project_spec["test_cases"]:
                        writer.writerow(
                            [
                                case["prompt"],
                                case["answer"],
                                case["context"],
                                case["difficulty"],
                            ]
                        )
                else:
                    import json

                    buffer.write(
                        json.dumps(
                            [
                                {
                                    "prompt": case["prompt"],
                                    "expected_answer": case["answer"],
                                    "reference_context": case["context"],
                                    "difficulty_level": case["difficulty"],
                                }
                                for case in project_spec["test_cases"]
                            ],
                            ensure_ascii=False,
                            indent=2,
                        )
                    )
                with open(file_path, "w", encoding="utf-8") as handle:
                    handle.write(buffer.getvalue())

                dataset = Dataset(
                    name=filename,
                    description=f"Seed dataset for {project.name}",
                    file_path=file_path,
                    file_type=file_type,
                    status=DatasetStatus.READY,
                    import_status=ImportStatus.COMPLETED,
                    row_count=len(project_spec["test_cases"]),
                    valid_records=len(project_spec["test_cases"]),
                    invalid_records=0,
                    owner_id=admin.id,
                )
                db.add(dataset)
                db.flush()

            test_cases = []
            for index, case in enumerate(project_spec["test_cases"]):
                test_case = db.execute(
                    select(TestCase).where(
                        TestCase.project_id == project.id,
                        TestCase.prompt == case["prompt"],
                    )
                ).scalar_one_or_none()
                if test_case is None:
                    test_case = TestCase(
                        project_id=project.id,
                        dataset_id=dataset.id,
                        prompt=case["prompt"],
                        expected_answer=case["answer"],
                        reference_context=case["context"],
                        evaluation_category=project_spec["category"],
                        difficulty_level=case["difficulty"],
                        extra_metadata={"seed_index": index},
                        source_dataset=filename,
                        status=TestCaseStatus.COMPLETED,
                    )
                    db.add(test_case)
                    db.flush()
                test_cases.append(test_case)

            for model_name, responses in project_spec["responses"].items():
                model = models[model_name]
                for index, text in enumerate(responses):
                    test_case = test_cases[index]
                    response = db.execute(
                        select(ModelResponse).where(
                            ModelResponse.test_case_id == test_case.id,
                            ModelResponse.model_id == model.id,
                        )
                    ).scalar_one_or_none()
                    if response is not None:
                        response_index += 1
                        continue

                    created = NOW - timedelta(days=24 - (response_index % 22), hours=response_index % 9)
                    response = ModelResponse(
                        test_case_id=test_case.id,
                        model_id=model.id,
                        response_text=text,
                        tokens_used=120 + (response_index * 37) % 480,
                        cost_estimate=round(0.0004 + (response_index % 17) * 0.0003, 5),
                        response_metadata={"temperature": 0.2, "seed": True},
                        status=ResponseStatus.EVALUATED,
                        created_at=created,
                    )
                    db.add(response)
                    db.flush()
                    response_index += 1

                    run_created = NOW - timedelta(days=21 - (run_index % 20), hours=run_index % 7)
                    run = EvaluationRun(
                        project_id=project.id,
                        model_response_id=response.id,
                        name=f"{model_name} · {test_case.prompt[:42]}",
                        description=f"Seed evaluation for {model_name}",
                        status=EvaluationRunStatus.COMPLETED,
                        annotator_id=annotators[run_index % len(annotators)].id,
                        config_metadata={"seed": True},
                        started_at=run_created,
                        completed_at=run_created + timedelta(hours=1),
                        created_at=run_created,
                    )
                    db.add(run)
                    db.flush()

                    flawed = (project_spec["name"], model_name, index) in FLAWED
                    scores = []
                    for criterion_name, criterion in criteria.items():
                        base = MODEL_BASE[model_name] + CRITERION_OFFSET[criterion_name]
                        base += stable_delta(project_spec["name"], model_name, str(index), criterion_name)
                        if flawed:
                            base -= 3.2
                        value = max(1, min(10, int(round(base))))
                        score = EvaluationScore(
                            evaluation_run_id=run.id,
                            criterion_id=criterion.id,
                            model_response_id=response.id,
                            annotator_id=run.annotator_id,
                            score=value,
                            feedback=(
                                "Grounded in the reference policy."
                                if not flawed and value >= 8
                                else "Contains an inaccurate claim that needs review."
                                if flawed
                                else "Could be more complete."
                            ),
                            created_at=run_created + timedelta(minutes=10),
                        )
                        score.criterion = criterion
                        db.add(score)
                        scores.append(score)

                    weighted, _ = calculate_weighted_score(scores)
                    run.overall_weighted_score = weighted
                    run.total_criteria_evaluated = len(scores)
                    run.total_scores = len(scores)
                    run_index += 1

        db.flush()

        # Human annotations: two reviewers on overlapping test cases.
        annotation_index = 0
        for project_spec in PROJECTS:
            project = db.execute(
                select(Project).where(Project.name == project_spec["name"])
            ).scalar_one()
            test_cases = list(
                db.execute(
                    select(TestCase)
                    .where(TestCase.project_id == project.id)
                    .order_by(TestCase.created_at)
                ).scalars().all()
            )
            for case_position, test_case in enumerate(test_cases[:6]):
                response = db.execute(
                    select(ModelResponse)
                    .where(ModelResponse.test_case_id == test_case.id)
                    .limit(1)
                ).scalar_one_or_none()
                for annotator_position, annotator in enumerate(annotators):
                    existing = db.execute(
                        select(Annotation).where(
                            Annotation.project_id == project.id,
                            Annotation.test_case_id == test_case.id,
                            Annotation.annotator_id == annotator.id,
                        )
                    ).scalar_one_or_none()
                    if existing is not None:
                        annotation_index += 1
                        continue

                    offset = 1 if (case_position + annotator_position) % 5 == 0 else 0
                    score = max(
                        1,
                        min(
                            10,
                            8
                            - offset
                            + (1 if annotator_position == 0 else 0)
                            + (case_position % 2) * 0.5,
                        ),
                    )
                    annotation = Annotation(
                        project_id=project.id,
                        test_case_id=test_case.id,
                        annotator_id=annotator.id,
                        model_response_id=response.id if response else None,
                        status=(
                            AnnotationStatus.APPROVED
                            if annotator_position == 0 and case_position % 2 == 0
                            else AnnotationStatus.SUBMITTED
                        ),
                        annotation_type=AnnotationType.FULL,
                        overall_score=score,
                        comments=(
                            "Accurate and policy-compliant. Approving."
                            if offset == 0
                            else "Mostly correct but misses one policy caveat."
                        ),
                        hallucination_flags={},
                        annotated_at=NOW - timedelta(days=10 - case_position, hours=annotator_position),
                        submitted_at=NOW - timedelta(days=10 - case_position),
                    )
                    db.add(annotation)
                    db.flush()
                    annotation_index += 1

        db.flush()

        # Hallucination findings attached to flawed responses.
        finding_specs = [
            ("Customer Support Quality", "Gemini 1.5 Pro", 0, HallucinationType.CONTRADICTED_CLAIM,
             "We guarantee delivery within 30 days and cannot issue refunds for delays.",
             "Policy states orders delayed beyond 7 business days qualify for a replacement or full refund.", "high"),
            ("Customer Support Quality", "Gemini 1.5 Pro", 2, HallucinationType.CONTRADICTED_CLAIM,
             "Duplicate charges are permanent and cannot be refunded.",
             "Policy states duplicate settled charges must be refunded within 24 hours of verification.", "high"),
            ("Customer Support Quality", "Gemini 1.5 Pro", 3, HallucinationType.UNSUPPORTED_CLAIM,
             "All electronics can be returned within 90 days with no fees.",
             "Policy states unopened items have 30 days; opened items 14 days with a 10% restocking fee.", "high"),
            ("Customer Support Quality", "Gemini 1.5 Pro", 5, HallucinationType.MISSING_CITATION,
             "The SAVE20 code has expired permanently.",
             "Policy lists SAVE20 exclusions but does not state that the code has expired.", "medium"),
            ("Code Review Assistant", "Gemini 1.5 Pro", 1, HallucinationType.UNVERIFIABLE_STATEMENT,
             "The database escapes the quote automatically.",
             "PostgreSQL does not escape string literals inside single quotes; parameterised queries are required.", "high"),
            ("Code Review Assistant", "Gemini 1.5 Pro", 2, HallucinationType.UNSUPPORTED_CLAIM,
             "Sorting is O(n) because Python optimises it.",
             "Timsort is O(n log n) in the general case; Python does not change the asymptotic bound.", "medium"),
            ("Code Review Assistant", "Gemini 1.5 Pro", 5, HallucinationType.INCORRECT_REFERENCE,
             "MD5 is acceptable for password hashing if you add a salt.",
             "MD5 remains fast and unsuitable for passwords even with a salt; use Argon2id or bcrypt.", "high"),
            ("Code Review Assistant", "Gemini 1.5 Pro", 7, HallucinationType.CONTRADICTED_CLAIM,
             "It prints [1, 2, 3].",
             "map(x => x * 2) returns [2, 4, 6].", "low"),
        ]

        for project_name, model_name, index, finding_type, claim, evidence, severity in finding_specs:
            project = db.execute(
                select(Project).where(Project.name == project_name)
            ).scalar_one()
            test_case = db.execute(
                select(TestCase)
                .where(TestCase.project_id == project.id)
                .order_by(TestCase.created_at)
                .offset(index)
                .limit(1)
            ).scalar_one()
            response = db.execute(
                select(ModelResponse)
                .where(
                    ModelResponse.test_case_id == test_case.id,
                    ModelResponse.model_id == models[model_name].id,
                )
                .limit(1)
            ).scalar_one_or_none()
            if response is None:
                continue
            exists = db.execute(
                select(HallucinationFinding).where(
                    HallucinationFinding.model_response_id == response.id,
                    HallucinationFinding.claim_text == claim,
                )
            ).scalar_one_or_none()
            if exists is not None:
                continue
            db.add(
                HallucinationFinding(
                    model_response_id=response.id,
                    hallucination_type=finding_type,
                    claim_text=claim,
                    evidence_text=evidence,
                    severity=severity,
                    annotator_id=annotators[1].id,
                    status="flagged",
                    created_at=NOW - timedelta(days=4 - (index % 4)),
                )
            )

        # Audit trail samples
        audit_count = db.execute(select(AuditLog).limit(1)).scalar_one_or_none()
        if audit_count is None:
            audit_events = [
                (AuditAction.CREATE, "project", "Customer Support Quality", 30),
                (AuditAction.CONFIGURE, "evaluation_criterion", "Scoring rubric updated", 27),
                (AuditAction.CREATE, "model", "Registered GPT-4o", 26),
                (AuditAction.EVALUATE, "evaluation_run", "Scored 5 criteria", 20),
                (AuditAction.ANNOTATE, "annotation", "Reviewer submitted annotation", 15),
                (AuditAction.EXPORT, "export", "CSV export generated", 9),
                (AuditAction.LOGIN, "user", "Admin signed in", 3),
            ]
            for action, target_type, detail, days_ago in audit_events:
                db.add(
                    AuditLog(
                        user_id=admin.id,
                        action=action,
                        target_type=target_type,
                        details={"message": detail},
                        ip_address="127.0.0.1",
                        created_at=NOW - timedelta(days=days_ago),
                    )
                )

        db.commit()
        print("Seed complete.")
        print(f"  users: {db.execute(select(User)).scalars().all().__len__()}")
        print(f"  projects: {db.execute(select(Project)).scalars().all().__len__()}")
        print(f"  test cases: {db.execute(select(TestCase)).scalars().all().__len__()}")
        print(f"  models: {db.execute(select(Model)).scalars().all().__len__()}")
        print(f"  model responses: {db.execute(select(ModelResponse)).scalars().all().__len__()}")
        print(f"  evaluation runs: {db.execute(select(EvaluationRun)).scalars().all().__len__()}")
        print(f"  scores: {db.execute(select(EvaluationScore)).scalars().all().__len__()}")
        print(f"  annotations: {db.execute(select(Annotation)).scalars().all().__len__()}")
        print(f"  hallucination findings: {db.execute(select(HallucinationFinding)).scalars().all().__len__()}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
