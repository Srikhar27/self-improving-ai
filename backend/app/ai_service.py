import re
from typing import Dict, List, Optional, Tuple
from openai import OpenAI
from sqlalchemy.orm import Session

from app.config import settings
from app.memory_retrieval import search_relevant_memories
from app.models import Message, UserFile
from app.role_guides import (
    ROLE_GUIDES,
    build_dynamic_role_guide,
    extract_custom_role_title,
    format_level_wise_questions,
    match_role_domain,
)
from app.topic_explainer import explain_topic_response


def _build_context_summary(used_memories: List[Dict], recent_count: int) -> str:
    if not used_memories:
        return (
            f"No specific long-term memories matched this query; generated response using "
            f"general knowledge and {recent_count} recent message(s) in this conversation."
        )
    categories = sorted({item["memory"].category.replace("_", " ") for item in used_memories})
    return (
        f"Retrieved {len(used_memories)} relevant long-term memor{'y' if len(used_memories) == 1 else 'ies'} "
        f"across [{', '.join(categories)}] combined with {recent_count} recent conversation message(s)."
    )


def _format_used_memories(used_memories: List[Dict]) -> List[Dict]:
    return [
        {
            "id": item["memory"].id,
            "memory_text": item["memory"].memory_text,
            "category": item["memory"].category,
            "importance": round(item["memory"].importance, 2),
            "confidence": round(item["memory"].confidence, 2),
            "similarity": round(item["similarity"], 4),
        }
        for item in used_memories
    ]


def _generate_with_openai(
    user_message: str,
    recent_messages: List[Message],
    used_memories: List[Dict],
    attached_files: Optional[List[UserFile]] = None,
) -> str:
    client_kwargs = {"api_key": settings.openai_api_key}
    if settings.openai_base_url.strip():
        client_kwargs["base_url"] = settings.openai_base_url.strip()
    client = OpenAI(**client_kwargs)

    memory_lines = [
        f"- [{item['memory'].category}] {item['memory'].memory_text} (relevance={item['similarity']:.2f})"
        for item in used_memories
    ]
    memory_block = "\n".join(memory_lines) if memory_lines else "None directly relevant."

    file_blocks = []
    for f in attached_files or []:
        if f.extracted_text:
            file_blocks.append(f"[{f.file_kind.upper()}: {f.filename}]\n{f.extracted_text[:2500]}")
        else:
            file_blocks.append(f"[{f.file_kind.upper()}: {f.filename}] (binary/image file attached)")
    files_context = "\n\n".join(file_blocks) if file_blocks else "None attached."

    system_prompt = (
        "You are an intelligent, helpful personal AI assistant with long-term memory.\n"
        "Use the retrieved user memories below ONLY when relevant to personalize your answer. "
        "Respect the user's preferences and feedback corrections (for example, avoid basic/beginner "
        "suggestions if the user prefers advanced or specific domains). "
        "When the user asks for interview questions, always divide them into three difficulty levels: "
        "**Level 1: Easy**, **Level 2: Medium**, and **Level 3: Hard** (at least 10-12 questions total) "
        "and include a concise **Answer** directly beneath every question.\n\n"
        f"Retrieved Long-Term Memories:\n{memory_block}\n\n"
        f"Attached / Referenced User Files:\n{files_context}"
    )

    chat_messages = [{"role": "system", "content": system_prompt}]
    for msg in recent_messages[-8:]:
        chat_messages.append({"role": msg.role, "content": msg.content})
    chat_messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=chat_messages,
        temperature=0.6,
        max_tokens=700,
    )
    return (response.choices[0].message.content or "").strip()


def _extract_profile_facts(used_memories: List[Dict]) -> Dict[str, object]:
    """Parse retrieved memories into structured cues for the contextual fallback generator."""
    profile = {
        "name": None,
        "education_or_role": None,
        "interests": [],
        "skills": [],
        "preferences": [],
        "dislikes_basic": False,
        "goals": [],
        "other": [],
    }
    for item in used_memories:
        mem = item["memory"]
        text = mem.memory_text
        lower = text.lower()

        if "name is " in lower:
            m = re.search(r"name is ([A-Za-z]+)", text, re.IGNORECASE)
            if m:
                profile["name"] = m.group(1)
        elif mem.category == "personal_info":
            profile["education_or_role"] = text
        elif mem.category == "interest":
            profile["interests"].append(text)
        elif mem.category == "skill":
            profile["skills"].append(text)
        elif mem.category == "goal":
            profile["goals"].append(text)
        elif mem.category == "learning_preference":
            profile["preferences"].append(text)
            if any(w in lower for w in ("basic", "beginner", "dislike", "challenging")):
                profile["dislikes_basic"] = True
        else:
            profile["other"].append(text)
    return profile


def _detect_domain(q: str, all_mem_text: str, recent_user_text: str) -> str:
    """Prioritize explicit tech/non-tech/custom role in the current query before older memories."""
    found_in_q = match_role_domain(q)
    if found_in_q:
        return found_in_q
    if extract_custom_role_title(q) != "Your Target Role":
        return "custom"
    for source in (all_mem_text, recent_user_text):
        found = match_role_domain(source)
        if found:
            return found
    return "general"


def _extract_resume_sections(text: str) -> Dict[str, str]:
    """Parse common resume section headings from extracted PDF/TXT content."""
    section_aliases = {
        "summary": "summary",
        "objective": "summary",
        "profile": "summary",
        "about": "summary",
        "education": "education",
        "academic": "education",
        "experience": "experience",
        "work experience": "experience",
        "employment": "experience",
        "internship": "experience",
        "internships": "experience",
        "projects": "projects",
        "project": "projects",
        "academic projects": "projects",
        "personal projects": "projects",
        "key projects": "projects",
        "skills": "skills",
        "technical skills": "skills",
        "core competencies": "skills",
        "tools": "skills",
        "certifications": "certifications",
        "certificates": "certifications",
        "achievements": "certifications",
    }
    heading_pattern = re.compile(
        r"^(?:#{1,3}\s*)?(summary|objective|profile|about|education|academic|work experience|experience|employment|internships?|academic projects|personal projects|key projects|projects?|technical skills|core competencies|skills|tools|certifications?|certificates|achievements)\s*[:\-–—]?\s*(.*)$",
        re.IGNORECASE,
    )

    sections: Dict[str, List[str]] = {}
    current_key = "overview"
    sections[current_key] = []

    for raw_line in text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if not line:
            continue
        m = heading_pattern.match(line)
        if m:
            raw_heading = m.group(1).lower()
            current_key = section_aliases.get(raw_heading, raw_heading)
            sections.setdefault(current_key, [])
            trailing = (m.group(2) or "").strip()
            if trailing:
                sections[current_key].append(trailing)
        else:
            sections.setdefault(current_key, []).append(line)

    return {
        k: "\n".join(v).strip()
        for k, v in sections.items()
        if "\n".join(v).strip()
    }


def _format_resume_reply(
    q: str,
    f: UserFile,
    name: Optional[str],
    domain: str,
) -> str:
    txt = f.extracted_text or ""
    sections = _extract_resume_sections(txt)
    who = f" (for **{name}**)" if name else ""

    if any(w in q for w in ("project", "projects")):
        proj_body = sections.get("projects", "")
        if not proj_body:
            # Fallback: extract lines mentioning project-like keywords
            matching_lines = [
                ln.strip()
                for ln in txt.splitlines()
                if any(k in ln.lower() for k in ("project", "built", "developed", "dashboard", "analysis", "model", "system", "pipeline", "sql", "python"))
            ]
            proj_body = "\n".join(matching_lines[:10]).strip()

        if proj_body:
            snippet = proj_body[:1300].strip()
            return (
                f"### Projects Extracted from {f.filename}{who}\n"
                f"{snippet}\n\n"
                "### How to Explain Your Projects in an Interview\n"
                "1. **Problem & Goal**: Start in 1 sentence with *what business or user problem* the project solved.\n"
                "2. **Tools & Your Contribution**: Name the exact tools/methods you used (e.g., SQL, Python, Power BI, APIs) and what *you* built.\n"
                "3. **Result & Impact**: Highlight a concrete outcome, accuracy/speed metric, or key insight uncovered.\n"
                "4. **Challenge Faced**: Be ready to share one data/technical issue you debugged and how you fixed it."
            )

    if any(w in q for w in ("skill", "skills", "technologies", "tech stack", "tools")):
        skill_body = sections.get("skills", "")
        if skill_body:
            return (
                f"### Skills Extracted from {f.filename}{who}\n"
                f"{skill_body[:1100]}\n\n"
                "### Quick Tip\n"
                "Make sure you can explain every skill listed here with at least one practical project example or SQL/coding use case."
            )

    if any(w in q for w in ("experience", "internship", "work")):
        exp_body = sections.get("experience", "")
        if exp_body:
            return (
                f"### Experience Extracted from {f.filename}{who}\n"
                f"{exp_body[:1100]}\n\n"
                "### How to Present This\n"
                "Lead each bullet with a strong action verb + tool + measurable outcome."
            )

    if "education" in q or "degree" in q or "college" in q:
        edu_body = sections.get("education", "")
        if edu_body:
            return f"### Education Extracted from {f.filename}{who}\n{edu_body[:800]}"

    # Comprehensive resume overview showing actual extracted content
    has_metrics = bool(re.search(r"\b\d+%|\b\d+\+|\$\d+", txt))
    found_keys = [k for k in ("summary", "education", "skills", "projects", "experience", "certifications") if k in sections]
    preview_parts = []
    for key in ("skills", "projects", "experience", "education"):
        if key in sections:
            preview_parts.append(f"**{key.title()}**:\n{sections[key][:420]}")

    preview_block = "\n\n".join(preview_parts) if preview_parts else txt[:700]
    metrics_tip = (
        "Your resume already includes measurable numbers/metrics—great!"
        if has_metrics
        else "Add measurable numbers/metrics (e.g., `improved accuracy by 15%`, `analyzed 50k+ rows`) to make your bullets stand out."
    )

    return (
        f"### Resume Analysis: {f.filename}{who}\n"
        f"- **Sections Found**: {', '.join(k.title() for k in found_keys) if found_keys else 'General Resume Content'}\n"
        f"- **Metrics Check**: {metrics_tip}\n\n"
        f"{preview_block}\n\n"
        "Ask me things like *\"explain my projects\"*, *\"give me interview questions based on my resume\"*, or *\"review my skills\"*!"
    )


def _generate_contextual_fallback(
    user_message: str,
    recent_messages: List[Message],
    used_memories: List[Dict],
    attached_files: Optional[List[UserFile]] = None,
) -> str:
    """
    Intelligent context-aware fallback response generator used when OpenAI is unavailable
    or unset. Tailors responses dynamically from retrieved memories & user history.
    """
    q = user_message.lower().strip()
    profile = _extract_profile_facts(used_memories)
    name = profile["name"]

    all_mem_text = " ".join(item["memory"].memory_text.lower() for item in used_memories)
    recent_user_text = " ".join(m.content.lower() for m in recent_messages[-4:] if m.role == "user")
    domain = _detect_domain(q, all_mem_text, recent_user_text)

    has_python = "python" in q or "python" in all_mem_text
    wants_practical = "practical" in all_mem_text or "hands-on" in all_mem_text
    is_cs_student = "computer science" in all_mem_text or "final-year" in all_mem_text or "final year" in all_mem_text or "final year" in q

    wants_skills = any(
        w in q
        for w in (
            "skill",
            "skills",
            "technologies",
            "tech stack",
            "checklist",
            "study",
            "what should i learn",
            "want to learn",
            "roadmap",
            "tools",
            "frameworks",
        )
    )
    wants_questions = any(w in q for w in ("question", "questions", "questiona", "mock", "q&a", "ask me"))
    wants_prep = any(w in q for w in ("preparation", "prepare", "prep", "plan")) or (
        "interview" in q and not wants_skills and not wants_questions
    )

    # Case 1: Pure introduction or preference statement (without asking for prep/skills/questions/projects)
    is_pure_intro = any(p in q for p in ("my name is", "i am a ", "i'm a ", "i am more interested", "i prefer ", "i don't like"))
    is_requesting_help = wants_prep or wants_skills or wants_questions or any(
        w in q for w in ("give me", "suggest", "recommend", "what ", "how ", "explain", "project")
    )
    if is_pure_intro and not is_requesting_help:
        parts = []
        if name:
            parts.append(f"Nice to meet you, **{name}**! I've noted your background and will remember this across future conversations.")
        elif "more interested" in q or "prefer" in q or "don't like" in q:
            parts.append(f"Got it{', ' + name if name else ''}! I've updated your preference profile in long-term memory.")
        else:
            parts.append("Thanks for sharing! I've saved those details to your long-term memory.")

        if domain == "computer_vision":
            parts.append(
                "Since you're focusing on **Computer Vision**, I'll prioritize vision-oriented architectures, "
                "real-world datasets, and applied projects in my future recommendations."
            )
        elif is_cs_student:
            parts.append(
                "As a **final-year student**, I can tailor project ideas, interview prep, "
                "and technical explanations to portfolio/job-ready level rather than introductory basics."
            )
        if wants_practical:
            parts.append("I'll also keep explanations grounded in **practical code examples**.")
        parts.append("What would you like to explore or build next?")
        return "\n\n".join(parts)

    # Case 1b: Direct common HR / behavioral interview questions
    if any(p in q for p in ("tell me about yourself", "introduce yourself", "about yourself")):
        who = name or "Candidate"
        bg = "a final-year student" if is_cs_student else "a motivated candidate"
        return (
            f"### Sample Answer: \"Tell me about yourself\" (Tailored for {who})\n"
            f"\"Hi, I'm **{who}**, currently {bg}. Over the past year, I've focused on building practical projects, "
            "strengthening my problem-solving skills, and learning how real-world teams ship reliable work. "
            "What excites me about this role is the opportunity to apply my foundation on meaningful problems, "
            "collaborate with experienced teammates, and grow quickly while contributing from day one.\""
        )
    if "why should we hire you" in q or "hire you" in q:
        return (
            f"### Sample Answer: \"Why should we hire you?\"{(f' ({name})' if name else '')}\n"
            "\"You should hire me for three reasons: first, I have a strong practical foundation in the core skills this role requires; "
            "second, I learn fast and take ownership—when I hit a blocker, I debug systematically and deliver; "
            "and third, I communicate clearly with teammates so projects move smoothly from idea to execution.\""
        )
    if "strength" in q or "weakness" in q:
        return (
            "### Sample Answer: Strengths & Weaknesses\n"
            "- **Strength**: \"My biggest strength is structured problem-solving and follow-through—I break complex tasks into small, verifiable steps and back it up with real project examples.\"\n"
            "- **Weakness**: \"I sometimes spend extra time polishing details before sharing work. To manage that, I now set clear timeboxes and share early drafts for feedback sooner.\""
        )
    if "5 years" in q or "five years" in q:
        return (
            "### Sample Answer: \"Where do you see yourself in 5 years?\"\n"
            "\"In the next 1-2 years, I want to master the core workflows here and become a dependable contributor. "
            "By year 3-5, I see myself taking ownership of larger initiatives, mentoring newer team members, and growing into a senior specialist or lead role within the company.\""
        )

    # Case 2b: Resume / attached file review & Q&A
    wants_resume_action = any(
        w in q
        for w in (
            "resume",
            "cv",
            "review",
            "analyze",
            "file",
            "photo",
            "image",
            "check",
            "feedback",
            "my project",
            "my projects",
            "my skill",
            "my skills",
            "my experience",
            "my education",
        )
    )
    if attached_files and (wants_resume_action or (not (wants_prep or wants_skills or wants_questions) and len(q) < 60)):
        text_files = [f for f in attached_files if f.extracted_text]
        image_files = [f for f in attached_files if f.file_kind == "image"]
        parts = []
        if text_files:
            parts.append(_format_resume_reply(q, text_files[0], name, domain))
        if image_files:
            names = ", ".join(f"`{img.filename}`" for img in image_files)
            parts.append(
                f"Saved your uploaded image(s) ({names}) to **Files & Resumes** so you can reference and preview them anytime."
            )
        if parts:
            return "\n\n".join(parts)

    # Case 1c: Topic or referenced question explanation (checked before generic question lists)
    tailored_note = (
        "\n\n*(Tailored with a practical, code-first approach based on your learning preferences.)*"
        if (wants_practical or has_python)
        else ""
    )
    is_explain_request = any(
        w in q for w in ("explain", "teach me", "what is", "what are", "how does", "how do", "difference between")
    )
    if (
        is_explain_request
        and not wants_resume_action
        and not any(w in q for w in ("questions", "questiona", "preparation", "prepare"))
        and not (wants_skills and not any(w in q for w in ("explain", "what is", "difference")))
    ):
        return explain_topic_response(user_message, recent_messages, name, tailored_note)

    # Case 2: Combined or individual Interview Prep / Skills to Study / Interview Questions
    if wants_prep or wants_skills or wants_questions:
        guide = ROLE_GUIDES.get(domain)
        if not guide:
            custom_title = extract_custom_role_title(f"{q} {all_mem_text} {recent_user_text}")
            guide = build_dynamic_role_guide(custom_title)

        role_title = guide["title"]
        sections: List[str] = []
        intro_suffix = f", **{name}**" if name else ""
        student_note = " (tailored for a final-year student)" if is_cs_student else ""

        if wants_prep and not (wants_questions and not wants_prep and not wants_skills):
            sections.append(f"### {role_title} Interview Preparation Plan{intro_suffix}{student_note}\n{guide['prep']}")
        if wants_skills:
            sections.append(f"### Key Skills & Technologies to Study ({role_title})\n{guide['skills']}")
        if wants_questions:
            requested_level = None
            if "easy" in q or "beginner" in q:
                requested_level = "easy"
            elif "medium" in q or "intermediate" in q:
                requested_level = "medium"
            elif "hard" in q or "advanced" in q or "tough" in q:
                requested_level = "hard"
            leveled_questions = format_level_wise_questions(guide["questions"], requested_level)
            sections.append(f"### Top {role_title} Interview Questions (Level-Wise)\n{leveled_questions}")
            if "answer" in q and "*answer*" not in leveled_questions.lower() and "*how to answer*" not in leveled_questions.lower():
                sections.append(
                    "### How to Structure Strong Answers\n"
                    "- **Technical / Domain Questions**: Give a 1-sentence direct definition, a concrete example or formula/query, and one trade-off.\n"
                    "- **Scenario / Behavioral Questions**: Use **STAR** (Situation -> Task -> Action -> Result) or ask *'explain me question 2'* for a detailed breakdown of any item above!"
                )

        if not sections:
            sections.append(f"### {role_title} Interview Preparation Plan{intro_suffix}\n{guide['prep']}")

        return "\n\n".join(sections)

    # Fallback if attached_files exists without matching keywords above (e.g., long prompt)
    # (Old Case 2b removed since resume/file handling now runs right above Case 2)

    # Case 3: Project recommendation / suggestion
    if any(w in q for w in ("project", "suggest", "recommend", "idea", "build", "capstone")):
        if domain == "data_analyst":
            return (
                f"Here are **Data Analyst portfolio project ideas** tailored for you{', ' + name if name else ''}:\n\n"
                "1. **E-Commerce Funnel, Retention & Revenue SQL + Power BI Dashboard**\n"
                "   - *Stack*: PostgreSQL (window functions & CTEs), Power BI / Tableau.\n"
                "   - *Why it stands out*: Answers real business questions like cohort churn, RFM segmentation, and conversion drop-offs.\n\n"
                "2. **A/B Testing & Marketing Campaign Effectiveness Analysis**\n"
                "   - *Stack*: Python (`pandas`, `scipy`, `seaborn`), Jupyter.\n"
                "   - *Why it stands out*: Shows statistical rigor (p-values, confidence intervals, power analysis) plus clear business recommendations."
            )
        if domain == "computer_vision":
            intro = (
                f"Here are **Computer Vision project ideas** tailored for you"
                f"{', ' + name if name else ''}"
                f"{' (ideal for a final-year portfolio)' if is_cs_student else ''}:"
            )
            projects = (
                "1. **Real-Time Multi-Object Tracking & Behavior Analytics Pipeline**\n"
                "   - *Stack*: PyTorch, YOLOv8 / RT-DETR, ByteTrack, OpenCV, FastAPI.\n\n"
                "2. **Vision-Language Visual Question Answering (VQA) & Document Inspector**\n"
                "   - *Stack*: CLIP / Florence-2 or OpenAI Vision, FAISS vector search, Python.\n\n"
                "3. **Automated Defect Detection with Few-Shot Anomaly Segmentation**\n"
                "   - *Stack*: PatchCore / Segment Anything (SAM 2), ONNX Runtime."
            )
            return f"{intro}\n\n{projects}\n\nWould you like a step-by-step architecture and dataset plan for one of these?"

        if domain == "ai_ml":
            return (
                f"Based on your profile{', ' + name if name else ''}, here are applied AI/ML projects (skipping basic tutorials):\n\n"
                "1. **Context-Aware Codebase RAG Assistant with Evaluation Harness** (Python, AST chunking, FAISS)\n"
                "2. **Real-Time Anomaly Detection on Streaming Telemetry** (FastAPI, Isolation Forest + LSTM)\n"
                "3. **Multimodal Lecture Summarizer with Action-Item Extraction** (Whisper + embeddings)"
            )

        if is_cs_student or profile["dislikes_basic"]:
            student_label = (
                "final-year Computer Science student"
                if "computer science" in all_mem_text
                else "final-year student"
            )
            return (
                f"Based on your background{', ' + name if name else ''} as a **{student_label}**, "
                "here are portfolio-grade engineering project ideas:\n\n"
                "1. **Distributed Task Queue & Job Scheduler with Observability**\n"
                "2. **Semantic Search Engine with Hybrid BM25 + Vector Retrieval**\n"
                "3. **Automated CI/CD Security & Dependency Risk Analyzer**\n\n"
                "Tell me which domain interests you most (e.g., Data Analytics, Backend, AI, Computer Vision) and I'll narrow it down!"
            )

        return (
            "Here are a few well-scoped software projects you could build:\n\n"
            "1. **Personal Knowledge Base with Semantic Search** (FastAPI + FAISS + React)\n"
            "2. **Real-Time Collaborative Markdown Notes** (WebSockets + SQLite)\n"
            "3. **API Rate-Limiter & Analytics Gateway**"
        )

    # Case 4: Who am I / what do you remember about me
    if any(w in q for w in ("who am i", "what do you know about me", "remember about me", "my profile")):
        if not used_memories:
            return "I don't have any personal details stored for you yet. Tell me about your background, skills, or goals and I'll remember them!"
        bullets = "\n".join(f"- **{item['memory'].category.replace('_', ' ').title()}**: {item['memory'].memory_text}" for item in used_memories)
        return f"Here is what I currently remember about you{', ' + name if name else ''}:\n\n{bullets}"

    # Case 5: Learning / explanation / technical Q&A request
    if any(w in q for w in ("explain", "how", "what is", "what are", "learn", "tutorial", "example", "python", "vision", "difference", "jwt", "sql", "n+1", "index", "redis", "cache", "docker", "rest", "api", "quiz")):
        return explain_topic_response(user_message, recent_messages, name, tailored_note)

    # Case 6: General fallback keeping conversation continuity
    if used_memories:
        top_mem = used_memories[0]["memory"].memory_text
        return (
            f"Thanks for your message{', ' + name if name else ''}. Keeping in mind your context (*{top_mem}*), "
            "tell me what you'd like help with next—such as interview preparation, skills to study, project ideas, or a specific technical topic."
        )
    return (
        "I'm ready to help! Share your background, target role, or ask a question about skills, projects, or interview prep."
    )


def generate_chat_response(
    db: Session,
    user_id: int,
    user_message: str,
    recent_messages: List[Message],
    attached_files: Optional[List[UserFile]] = None,
) -> Tuple[str, List[Dict], str, str]:
    """
    Full Context-Aware Response Pipeline:
    1. Embed question & search user's FAISS index for relevant memories
    2. Filter unrelated memories
    3. Combine retrieved memories + recent conversation history + attached files
    4. Generate personalized response via OpenAI (or contextual fallback)
    Returns: (reply_text, formatted_used_memories, context_summary, ai_mode)
    """
    effective_files = list(attached_files or [])
    if not effective_files and any(
        w in user_message.lower()
        for w in ("resume", "my cv", "my project", "my projects", "my skill", "my skills", "my experience")
    ):
        latest_resume = (
            db.query(UserFile)
            .filter(UserFile.user_id == user_id, UserFile.extracted_text.isnot(None))
            .order_by(UserFile.created_at.desc(), UserFile.id.desc())
            .first()
        )
        if latest_resume:
            effective_files.append(latest_resume)

    used_memories = search_relevant_memories(
        db=db,
        user_id=user_id,
        query=user_message,
        top_k=5,
        min_similarity=0.28,
        for_chat_context=True,
    )

    formatted_memories = _format_used_memories(used_memories)
    context_summary = _build_context_summary(used_memories, len(recent_messages))
    if effective_files:
        file_names = ", ".join(f.filename for f in effective_files)
        context_summary = f"{context_summary} Attached/referenced file(s): [{file_names}]."

    if settings.has_openai_key:
        try:
            reply = _generate_with_openai(
                user_message, recent_messages, used_memories, effective_files
            )
            if reply:
                return reply, formatted_memories, context_summary, "openai"
        except Exception as exc:
            print(f"[OpenAI fallback] {exc}")

    reply = _generate_contextual_fallback(
        user_message, recent_messages, used_memories, effective_files
    )
    return reply, formatted_memories, context_summary, "local_contextual"
