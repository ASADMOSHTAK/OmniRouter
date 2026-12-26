# الكل بمكان واحد هنا 🏠

كل مستودعات `ASADMOSHTAK` العدنا الـ9 موجودة وتشتغل من هذا المجلد الواحد.

## الفكرة ببساطة

```
<المجلد الأب}/repos/          ← النسخ الحقيقية الكاملة (تخزين واحد، بدون تكرار)
        ▲ ملفات ربط (symlinks)
OmniRouter/all-repos/          ← هنا: مدخلك الواحد لكل الريبو
  ├── README.md                ← هذا الملف
  ├── manifest.json            ← قائمة الريبو + فرعها الافتراضي + أمر تشغيلها
  ├── run.sh                   ← المشغّل الموحّد
  ├── OmniRouter               ← هذا الريبو نفسه (..)
  ├── OmniRoute2  n8n  impeccable  Agent-Reach  Trading-R1-
  └── superpowers  taste-skill  ui-ux-pro-max-skill
```

الروابط الرمزية (symlinks) محلية بهذه البيئة فقط وموجودة بـ`.gitignore` حتى ما تنرفع
لـGitHub كروابط مكسورة عند غيرنا. النسخ الحقيقية عايشة مرة وحدة بـ`../repos`،
و`run.sh setup` يعيد إنشاء كل الروابط (وينزّل الناقص) بأي جهاز.

> ملاحظة عن `OmniRouter`: هو الريبو اللي إحنا بداخله أصلاً، فرابطه هنا يوجّه لـ`..`
> (نفس المجلد الأب). الباقيات يوجهن لمجلد `../repos`.

## الأوامر

من داخل `all-repos/`:

```bash
./run.sh setup     # نزّل الناقص واربط الكل هنا (أول مرة / بأي جهاز جديد)
./run.sh list      # جدول: ريبو، فرع، آخر commit، ملفات معدّلة، حجم
./run.sh check     # تأكد كل نسخة صالحة وكاملة
./run.sh status    # git status لكل ريبو
./run.sh fetch     # حدّث بيانات git عن بُعد للكل
./run.sh sync      # fetch + pull --ff-only (يتخطى المتوسّخة وفرع جلسة OmniRouter)
./run.sh paths     # المسار الحقيقي لكل ريبو

./run.sh run <repo> [args...]
```

أمثلة:

```bash
./run.sh run OmniRouter --help        # يحتاج uv + Python >=3.12
./run.sh run OmniRoute2               # npm run dev (Node 22/24)
./run.sh run n8n                      # pnpm start (بعد pnpm install + pnpm build)
./run.sh run Trading-R1-              # uv run trading-r1 serve --reload
./run.sh run Agent-Reach --help       # uv run agent-reach
./run.sh run impeccable               # npm test
./run.sh run taste-skill              # حزمة skills: يعرض الـskills الموجودة
./run.sh run superpowers
./run.sh run ui-ux-pro-max-skill
```

وتكدر تشتغل على أي ريبو مباشرة من هنا مثلاً:

```bash
cd all-repos/n8n
cd all-repos/OmniRoute2
```

## شنو نوع كل ريبو؟

| الريبو | النوع | الفرع الافتراضي | أمر التشغيل الأصلي |
|---|---|---|---|
| OmniRouter | تطبيق Python (`omni` CLI) | `dev` | `uv run omni` |
| OmniRoute2 | تطبيق Node | `release/v3.8.57` | `npm run dev` |
| n8n | Monorepo ‏Node/pnpm | `master` | `pnpm start` |
| impeccable | أدوات Node/Rust + skills | `main` | `npm test` / `npm run build` |
| Agent-Reach | CLI ‏Python | `main` | `uv run agent-reach` |
| Trading-R1- | تطبيق Python | `main` | `uv run trading-r1 serve --reload` |
| superpowers | حزمة skills | `main` | — (محتوى) |
| taste-skill | حزمة skills | `main` | — (محتوى) |
| ui-ux-pro-max-skill | حزمة skills | `main` | — (محتوى) |

حزم الـskills ما إلها سيرفر يشغّل — "تشغيلها" يعني استخدام الـskills اللي بداخلها،
فأمر `run` إلها يعرض محتوياتها الجاهزة.
