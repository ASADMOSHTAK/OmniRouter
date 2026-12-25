# الايجنتات عندك — مصنّفة حسب عملها

تصنيف الـ157 مشروعاً في `third_party/awesome-llm-apps/` حسب **الوظيفة الأساسية** (primary job)، مو حسب مجلد المنشأ upstream. الايجنت الواحد قد عنده قدرات ثانوية (أدوات، صوت…) لكن يُصنّف بشغله الأساسي. مولّد من `src/omni/data/awesome_apps.yaml`.

## الخلاصة بالأعداد

| # | العمل | العدد |
|---|---|---|
| 1 | بحث واستخبارات (Research & Intelligence) | 11 |
| 2 | مال وتحليل بيانات واستثمار (Finance, Data & Investment) | 8 |
| 3 | محتوى ووسائط وإنتاج (Content & Media) | 6 |
| 4 | صوت ومحادثة صوتية (Voice) | 6 |
| 5 | معرفة وRAG واسترجاع (Knowledge & RAG) | 11 |
| 6 | برمجة وهندسة ومراجعة كود (Software & Dev Tools) | 10 |
| 7 | فرق ايجنتات وتنسيق وتحكيم بين النماذج (Multi-Agent Teams, Panels & Coordination) | 3 |
| 8 | واجهات وتطبيقات تفاعلية توليدية (Generative UI & Interactive Apps) | 11 |
| 9 | أدوات وMCP وربط أنظمة خارجية (Tools, MCP & External Systems) | 6 |
| 10 | حوكمة وجودة وتدقيق وتحقق (Governance, Quality & Verification) | 3 |
| 11 | مهام شخصية وأعمال (Personal & Business Tasks) | 16 |
| 12 | ألعاب ومحاكاة (Games & Simulation) | 3 |
| 13 | مهارات مساعدة للوكيل البرمجي (Agent Skills (meta)) | 10 |
| 14 | تعليم وكورسات (Crash Courses / Education) | 53 |
| | **المجموع** | **157** |

## التفصيل — شنو يسوّي كل صنف ومنو بيه

### بحث واستخبارات — 11 (Research & Intelligence)

شغلهم يجمع معلومات من الويب/المصادر ويرتّبها ويطلّع تقرير أو موجز. هذا يشمل المستشار والصحفي الاستقصائي ومراقبي الأخبار الدائمين (Always-On) — أي وكيل ناتجه معلومات تخدم قرار، مو إجراء تنفيذي.

1. **AI Competitor Intelligence Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_competitor_intelligence_agent_team`
2. **AI SEO Audit Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team`
3. **DevPulseAI — Multi-Agent Signal Intelligence** — `advanced_ai_agents/multi_agent_apps/devpulse_ai`
4. **AI Product Launch Intelligence Agent** — `advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent`
5. **AI Consultant Agent with Google ADK** — `advanced_ai_agents/single_agent_apps/ai_consultant_agent`
6. **Ai Journalist Agent** — `advanced_ai_agents/single_agent_apps/ai_journalist_agent`
7. **Needle - A New Way to Find** — `advanced_llm_apps/needle`
8. **Always-on Hacker News Briefing Agent** — `always_on_agents/always_on_hn_briefing_agent`
9. **Release Radar Agent** — `always_on_agents/release_radar_agent`
10. **AI Deep Research Agent** — `generative_ui_agents/ai-deep-research-agent`
11. **OpenAI Researcher Agent** — `starter_ai_agents/openai_research_agent`

### مال وتحليل بيانات واستثمار — 8 (Finance, Data & Investment)

شغلهم أرقام وفلوس: تحليل بيانات جداول، أسهم ونتائج شركات، تقييم شركات ناشئة (VC)، مدرب ميزانية، وحتى وكيل يدفع مقابل خدمات (x402). ناتجهم تحليل أو توصية مالية.

12. **AI VC Due Diligence Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_vc_due_diligence_agent_team`
13. **AI Financial Coach Agent with Google ADK 💰** — `advanced_ai_agents/multi_agent_apps/ai_financial_coach_agent`
14. **Ai Investment Agent** — `advanced_ai_agents/single_agent_apps/ai_investment_agent`
15. **Earnings Call Analyst Agent** — `advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent`
16. **AI Financial Coach Agent** — `generative_ui_agents/ai-financial-coach-agent`
17. **AI Data Analysis Agent** — `starter_ai_agents/ai_data_analysis_agent`
18. **Ai X402 Paying Agent** — `starter_ai_agents/ai_x402_paying_agent`
19. **Xai Finance Agent** — `starter_ai_agents/xai_finance_agent`

### محتوى ووسائط وإنتاج — 6 (Content & Media)

شغلهم ينتج محتوى: بودكاست من مقال، موسيقى، ميمز، سيناريو/إنتاج فيلم، إيجاد لحظة بفيديو، ومراقبة اتساق مستند أثناء تحريره (Ripple).

20. **Ai Movie Production Agent** — `advanced_ai_agents/single_agent_apps/ai_movie_production_agent`
21. **Frontend** — `advanced_llm_apps/multimodal_video_moment_finder/frontend`
22. **Ripple - Change One Thing, Find What Else Needs to Change** — `advanced_llm_apps/ripple`
23. **Ai Blog To Podcast Agent** — `starter_ai_agents/ai_blog_to_podcast_agent`
24. **AI Meme Generator Agent - Browser Use** — `starter_ai_agents/ai_meme_generator_agent_browseruse`
25. **Ai Music Generator Agent** — `starter_ai_agents/ai_music_generator_agent`

### صوت ومحادثة صوتية — 6 (Voice)

شغلهم الأساسي صوت ومحادثة حية أو تفاعل صوتي: دعم صوتي، جولات صوتية، تدريب نطق، وفريق مطالبات تأمين حي عبر الكاميرا والصوت، وExcaliFlow اللي يحول كلامك لمخطط مرسوم.

26. **AI Speech Trainer Agent** — `advanced_ai_agents/multi_agent_apps/ai_speech_trainer_agent`
27. **ExcaliFlow canvas and MCP setup** — `advanced_llm_apps/excaliflow`
28. **Self-Guided AI Audio Tour Agent** — `voice_ai_agents/ai_audio_tour_agent`
29. **Customer Support Voice Agent** — `voice_ai_agents/customer_support_voice_agent`
30. **ExcaliFlow Live** — `voice_ai_agents/excaliflow_live`
31. **Insurance Claim Live Agent Team** — `voice_ai_agents/insurance_claim_live_agent_team`

### معرفة وRAG واسترجاع — 11 (Knowledge & RAG)

شغلهم يبحث داخل مستنداتك/قاعدة معرفتك ويجاوب منها مع استشهاد: RAG بأنواعه (محلي، هجين، رسم معرفي، متعدد الوسائط). الفرق عن البحث العام: المصدر مستنداتك أنت مو الويب.

32. **AI Knowledge Explorer** — `generative_ui_agents/ai-knowledge-explorer`
33. **Agentic Rag Embedding Gemma** — `rag_tutorials/agentic_rag_embedding_gemma`
34. **Typed Agentic RAG with Pydantic AI** — `rag_tutorials/agentic_typed_rag_pydanticai`
35. **Corrective RAG Agent** — `rag_tutorials/corrective_rag`
36. **Agentic RAG with Gemini Flash Thinking** — `rag_tutorials/gemini_agentic_rag`
37. **Knowledge Graph RAG with Verifiable Citations** — `rag_tutorials/knowledge_graph_rag_citations`
38. **Local RAG App with Hybrid Search** — `rag_tutorials/local_hybrid_search_rag`
39. **Qwen 3 Local RAG Reasoning Agent** — `rag_tutorials/qwen_local_rag`
40. **PharmaQuery** — `rag_tutorials/rag_chain`
41. **RAG Agent with Database Routing** — `rag_tutorials/rag_database_routing`
42. **Vision RAG with Cohere Embed-4 🖼️** — `rag_tutorials/vision_rag`

### برمجة وهندسة ومراجعة كود — 10 (Software & Dev Tools)

شغلهم لبيئة البرمجة: مراجعة PR بفريق نماذج، توليد/إصلاح كود، هندسة أنظمة، وأداة Open Capture اللي تسجّل تغييرات الواجهة لفيديو جاهز للـPR.

43. **AI PR Review Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_pr_review_agent_team`
44. **Multimodal AI Coding Agent Team with o3-mini and Gemini** — `advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_coding_agent_team`
45. **AI System Architect Advisor with R1** — `advanced_ai_agents/single_agent_apps/ai_system_architect_r1`
46. **Open Capture** — `plugins/open-capture`
47. **Edit & Render a Demo Video** — `plugins/open-capture/skills/capture-edit`
48. **Plan a Visual Demo** — `plugins/open-capture/skills/capture-plan`
49. **Offer a Post-PR Visual Demo** — `plugins/open-capture/skills/capture-pr-offer`
50. **Capture & Annotate Screenshots** — `plugins/open-capture/skills/capture-screenshot`
51. **Share Approved Media on PRs & MRs** — `plugins/open-capture/skills/capture-share`
52. **Record Raw Demo Footage** — `plugins/open-capture/skills/capture-video`

### فرق ايجنتات وتنسيق وتحكيم بين النماذج — 3 (Multi-Agent Teams, Panels & Coordination)

هذا الصنف صغير عمداً! لأن أغلب 'فرق الايجنتات' صنّفناها حسب ناتجها (فريق قانوني ← مهام شخصية، فريق PR ← برمجة). هنا فقط اللي شغلهم الأساسي هو التنسيق/التحكيم بين النماذج نفسها: لوحة تحكيم، مزيج أجوبة، ووكيل يطوّر نفسه.

53. **LLM Panel Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/llm_panel_agent_team`
54. **Self-Evolving AI Agent** — `advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent`
55. **Mixture of Agents** — `starter_ai_agents/mixture_of_agents`

### واجهات وتطبيقات تفاعلية توليدية — 11 (Generative UI & Interactive Apps)

شغلهم يبني واجهات وتطبيقات تفاعلية حالياً بالمحادثة: لوحة قيادة ترسم الرسوم من الوصف، مولّد مكونات، باني تطبيقات MCP، ومشاريع بداية جاهزة.

56. **Multimodal UI/UX Feedback Agent Team with Nano Banana** — `advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_uiux_feedback_agent_team`
57. **ThinkPath Chatbot  🧠** — `advanced_llm_apps/thinkpath_chatbot_app`
58. **AI Dashboard Canvas Agent** — `generative_ui_agents/ai-dashboard-canvas-agent`
59. **AI MCP App Builder** — `generative_ui_agents/ai-mcp-app-builder`
60. **ChatGPT App Builder** — `generative_ui_agents/ai-mcp-app-builder/apps/mcp-use-server/.agent/skills/chatgpt-app-builder`
61. **IMPORTANT: How to Use This Skill** — `generative_ui_agents/ai-mcp-app-builder/apps/mcp-use-server/.agent/skills/mcp-apps-builder`
62. **Example: Three.js App** — `generative_ui_agents/ai-mcp-app-builder/apps/threejs-server`
63. **Web** — `generative_ui_agents/ai-mcp-app-builder/apps/web`
64. **AI Shadcn Component Generator** — `generative_ui_agents/ai-shadcn-component-generator`
65. **Generative UI Starter Project** — `generative_ui_agents/generative-ui-starter-project`
66. **MCP Apps Generative UI Showcase** — `generative_ui_agents/mcp-apps-generative-ui-showcase`

### أدوات وMCP وربط أنظمة خارجية — 6 (Tools, MCP & External Systems)

شغلهم يربط النموذج بأدوات وأنظمة خارجية عبر MCP: متصفح يتحكم بيه، موجّه يوزّع المهام على خوادم MCP متخصصة، جسر OpenAI، ومستشار ترقيات dependencies.

67. **MCP Server built with mcp-use** — `generative_ui_agents/ai-mcp-app-builder/apps/mcp-use-server`
68. **MCP Server Builder** — `generative_ui_agents/ai-mcp-app-builder/apps/mcp-use-server/.agent/skills/mcp-builder`
69. **Browser MCP Agent** — `mcp_ai_agents/browser_mcp_agent`
70. **Dependency Upgrade Advisor** — `mcp_ai_agents/dependency_upgrade_advisor`
71. **Multi-MCP Agent Router** — `mcp_ai_agents/multi_mcp_agent_router`
72. **OpenAI Remote MCP Tool Bridge** — `mcp_ai_agents/openai_remote_mcp_bridge`

### حوكمة وجودة وتدقيق وتحقق — 3 (Governance, Quality & Verification)

شغلهم يضبط ويتحقق: حوكمة أفعال الوكيل (اسمح/امنع/وافق بشري)، تحقيق احتيال، ومدقّق يتحقق من كل رقم بمصدره قبل قبوله. هذا الصنف هو أقرب شيء لروح OmniRouter نفسه.

73. **AI Agent Governance - Policy-Based Sandboxing** — `advanced_ai_agents/single_agent_apps/ai_agent_governance`
74. **Ai Fraud Investigation Agent** — `advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent`
75. **Financial Claim Verifier** — `rag_tutorials/financial_claim_verifier`

### مهام شخصية وأعمال — 16 (Personal & Business Tasks)

أكبر صنف تطبيقات حقيقية: سفر، صحة ولياقة، قانون، عقارات، توظيف، مبيعات وتواصل، اجتماعات، تجديد منازل، دعم نفسي، تشخيص صور طبية. شغلهم إنجاز مهام بشرية محددة — لو شلت اسم النموذج يبقى التطبيق مفهوم.

76. **AI Legal Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_legal_agent_team`
77. **Local Ai Legal Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_legal_agent_team/local_ai_legal_agent_team`
78. **AI Real Estate Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team`
79. **AI Recruitment Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_recruitment_agent_team`
80. **AI Sales Intelligence Agent Team** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_sales_intelligence_agent_team`
81. **TripCraft AI - Agent Architecture** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_travel_planner_agent_team/backend/agents`
82. **Client** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_travel_planner_agent_team/client`
83. **Ai Email Gtm Outreach Agent** — `advanced_ai_agents/multi_agent_apps/ai_email_gtm_outreach_agent`
84. **AI Home Renovation Planner Agent** — `advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent`
85. **AI Mental Wellbeing Agent Team 🧠** — `advanced_ai_agents/multi_agent_apps/ai_mental_wellbeing_agent`
86. **AI Health & Fitness Planner Agent 🏋️‍♂️** — `advanced_ai_agents/single_agent_apps/ai_health_fitness_agent`
87. **Ai Meeting Agent** — `advanced_ai_agents/single_agent_apps/ai_meeting_agent`
88. **Take Back Your TV** — `advanced_llm_apps/take-back-your-tv`
89. **Breakup Recovery Agent Team** — `starter_ai_agents/ai_breakup_recovery_agent`
90. **Medical Imaging Diagnosis Agent** — `starter_ai_agents/ai_medical_imaging_agent`
91. **Ai Travel Agent** — `starter_ai_agents/ai_travel_agent`

### ألعاب ومحاكاة — 3 (Games & Simulation)

شغلهم لعب ومنافسة بين نموذجين أو تصميم ألعاب: تقدّر تقارن أداء النماذج عبر اللعب نفسه.

92. **Agent White vs Agent Black: Chess Game** — `advanced_ai_agents/autonomous_game_playing_agent_apps/ai_chess_agent`
93. **Agent X vs Agent O: Tic-Tac-Toe Game** — `advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent`
94. **AI Game Design Agent Team 🎮** — `advanced_ai_agents/multi_agent_apps/agent_teams/ai_game_design_agent_team`

### مهارات مساعدة للوكيل البرمجي — 10 (Agent Skills (meta))

هذه مو تطبيقات تقف وحدها؛ هذه 'مهارات' تُثبّت على وكيلك البرمجي (Claude Code/Cursor) فتعلّمه قواعد: Notary يمنع تأليف الأرقام، Arabic Text Doctor يصلح النص العربي، Scope Creep Detector يمسك تضخم الـdiff، وغيرها.

95. **Advisor Orchestrator Worker** — `agent_skills/advisor-orchestrator-worker`
96. **Arabic Text Doctor** — `agent_skills/arabic-text-doctor`
97. **Commit Archaeologist Agent Skill** — `agent_skills/commit-archaeologist`
98. **Dependency Doctor Agent Skill** — `agent_skills/dependency-doctor`
99. **First Reader** — `agent_skills/first-reader`
100. **notary** — `agent_skills/notary`
101. **Project Graveyard Agent Skill** — `agent_skills/project-graveyard`
102. **Scope Creep Detector** — `agent_skills/scope-creep-detector`
103. **shift-brief** — `agent_skills/shift-brief`
104. **Thinking Out Loud** — `agent_skills/thinking-out-loud`

### تعليم وكورسات — 53 (Crash Courses / Education)

هذه مو وكلاء يشتغلون؛ هذه دروس متدرجة (Google ADK وOpenAI SDK) تعلّمك تبني كل الأنماط اللي فوق: أدوات، ذاكرة، صوت، فرق، Guardrails… صنّفناها وحدها حتى لا تنخدع بضخامتها — وجودها للتعلم لا للتشغيل.

105. **Google ADK Crash Course** — `ai_agent_framework_crash_course/google_adk_crash_course`
106. **Tutorial 1: Your First ADK Agent** — `ai_agent_framework_crash_course/google_adk_crash_course/1_starter_agent`
107. **Tutorial 2: Model-Agnostic Agent** — `ai_agent_framework_crash_course/google_adk_crash_course/2_model_agnostic_agent`
108. **Customer Support Ticketing Agent with Structured Output** — `ai_agent_framework_crash_course/google_adk_crash_course/3_structured_output_agent/3_1_customer_support_ticket_agent`
109. **Email Generation Agent with Structured Output** — `ai_agent_framework_crash_course/google_adk_crash_course/3_structured_output_agent/3_2_email_agent`
110. **Built-in Tools** — `ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_1_builtin_tools`
111. **Function Tools** — `ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_2_function_tools`
112. **Third-party Tools** — `ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_3_thirdparty_tools`
113. **MCP Tools Integration** — `ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools`
114. **Filesystem Agent - MCP Integration** — `ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/filesystem_agent`
115. **Firecrawl Agent - Advanced Web Scraping with MCP** — `ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent/4_4_mcp_tools/firecrawl_agent`
116. **Tutorial 5.1: In-Memory Conversation Agent** — `ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_1_in_memory_conversation_agent`
117. **Tutorial 5.2: Persistent Conversation Agent** — `ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent/5_2_persistent_conversation_agent`
118. **6.1 Agent Lifecycle Callbacks** — `ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_1_agent_lifecycle_callbacks`
119. **6.2 LLM Interaction Callbacks** — `ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_2_llm_interaction_callbacks`
120. **Tutorial 6.3: Tool Execution Callbacks** — `ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks/6_3_tool_execution_callbacks`
121. **Tutorial 7: Plugins** — `ai_agent_framework_crash_course/google_adk_crash_course/7_plugins`
122. **Tutorial 8: Simple Multi‑Agent Researcher (Runs with ADK)** — `ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent`
123. **Tutorial 9.1: Sequential Agents - Business Implementation Plan Generator** — `ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_1_sequential_agent`
124. **Tutorial 9.2: Loop Agents - Iterative Plan Refiner** — `ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_2_loop_agent`
125. **Tutorial 9.3: Parallel Agents - Market Snapshot Team** — `ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns/9_3_parallel_agent`
126. **Multi-Agent Web Research System (YAML-based)** — `ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples/multi_agent_web_research_team`
127. **Tutorial 8: Tracing & Observability** — `ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability`
128. **Default Tracing** — `ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/10_1_default_tracing`
129. **Custom Tracing** — `ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability/10_2_custom_tracing`
130. **Tutorial 11: Voice Agents** — `ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice`
131. **Realtime Voice Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/realtime`
132. **Static Voice Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/static`
133. **Streaming Voice Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice/streamed`
134. **Tutorial 1: Your First OpenAI Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent`
135. **Personal Assistant Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent/1_personal_assistant_agent`
136. **Tutorial 2: Structured Output Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent`
137. **Support Ticket Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_1_support_ticket_agent`
138. **Product Review Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent/2_2_product_review_agent`
139. **Tutorial 3: Tool Using Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/3_tool_using_agent`
140. **Function Tools Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/3_tool_using_agent/3_1_function_tools`
141. **Built-in Tools Agent** — `ai_agent_framework_crash_course/openai_sdk_crash_course/3_tool_using_agent/3_2_builtin_tools`
142. **Agents as Tools** — `ai_agent_framework_crash_course/openai_sdk_crash_course/3_tool_using_agent/3_3_agents_as_tools`
143. **Tutorial 4: Running Agents** — `ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents`
144. **Execution Methods** — `ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_1_execution_methods`
145. **Conversation Management** — `ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents/4_2_conversation_management`
146. **Tutorial 5: Context Management** — `ai_agent_framework_crash_course/openai_sdk_crash_course/5_context_management`
147. **Tutorial 6: Guardrails & Validation** — `ai_agent_framework_crash_course/openai_sdk_crash_course/6_guardrails_validation`
148. **Tutorial 7: Sessions & Memory Management** — `ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions`
149. **Basic Sessions** — `ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/7_1_basic_sessions`
150. **Memory Operations** — `ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/7_2_memory_operations`
151. **Multi Sessions** — `ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions/7_3_multi_sessions`
152. **Tutorial 8: Handoffs & Delegation** — `ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation`
153. **Basic Handoffs** — `ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/8_1_basic_handoffs`
154. **Advanced Handoffs** — `ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation/8_2_advanced_handoffs`
155. **Tutorial 9: Multi-Agent Orchestration** — `ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration`
156. **Parallel Execution** — `ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/9_1_parallel_execution`
157. **Agents as Tools** — `ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration/9_2_agents_as_tools`

## شلون تختار حسب حاجتك؟

- **أريد جواب من مستنداتي أنا** → معرفة وRAG (صنف ٥)
- **أريد تقرير/بحث من الويب** → بحث واستخبارات (١)
- **أريد تحليل فلوس أو بيانات** → مال وتحليل (٢)
- **أريد إنتاج: صوت/فيديو/نص** → محتوى (٣) أو صوت (٤)
- **أريد مساعدة كود ومراجعة** → برمجة (٦)، وللجودة → حوكمة (١٠) + OmniRouter check
- **أريد نماذج تتناقش وتحكّم بينها** → فرق وتحكيم (٧)
- **أريد بناء تطبيق/واجهة** → واجهات توليدية (٨)
- **أريد ربط أدوات وأنظمة** → أدوات وMCP (٩)
- **أريد إنجاز مهمة بشرية جاهزة** → مهام شخصية وأعمال (١١)
- **أريد أتعلم أو أعلّم وكيل قواعد** → تعليم (١٤) ومهارات (١٣)


> ملاحظة الأعداد: الكورسات (٥٣) دروس مو وكلاء عاملين، والمهارات (١٠) قواعد تثبّت على وكيل برمجي مو تطبيقات مستقلة. التطبيقات العاملة فعلياً ≈ 94.
