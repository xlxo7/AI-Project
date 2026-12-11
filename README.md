# مشروع الذكاء الاصطناعي — لاعب كوريدور ذكي

نظام بلعب كوريدور (Quoridor) على لوحة 9×9، مبني بلغة Python وواجهة Pygame، ويحتوي على لاعب ذكاء اصطناعي يستخدم Minimax مع Alpha-Beta Pruning ودالة تقييم تعتمد على بحث أقصر مسار (BFS) لحركة اللاعبين، مع فحص صارم لقاعدة عدم إحباس أي مهرز.

## الميزات الرئيسية

- لعب ضد الحاسوب أو بين لاعبين على نفس الجهاز.
- إبراز الحركات القانونية ومعاينة الجدران قبل وضعها.
- تنفيذ كامل لقواعد القفز والحركة المائلة.
- فحص عدم الإحباس عند وضع الجدار، مع تحسين يعتمد على المسار الأقصر.
- شاشة فوز وزر إعادة اللعب.
- مجموعة اختبارات للوحدات (`tests/`).

## بنية المشروع

```
Quoridor-Game---Pygame-main/
├── main.py                 # حلقة اللعبة الرئيسية
├── constants.py            # الأبعاد والألوان
├── utils_functions.py      # تحويل الإحداثيات وإنشاء اللعبة
├── Game/
│   ├── Board.py            # الجدران والحركات القانونية
│   ├── GameState.py        # حالة اللعبة والقواعد
│   ├── Player.py           # المهرز وعدد الجدران
│   └── pathfinding.py      # BFS وأقصر مسار
├── AI/
│   ├── AIAgent.py          # اختيار الحركة الأمثل
│   ├── alpha_beta.py       # البحث المحدود
│   └── minimax.py          # مرجع Minimax
├── UI/
│   ├── Renderer.py         # الرسم
│   └── StartScreen.py      # شاشة البداية
├── tests/                  # اختبارات الوحدات
├── experiments/            # أدوات التجارب ونتائج AI-vs-AI
└── docs/                   # التقرير والدلائل
```

## التشغيل

أنشئ بيئة افتراضية ثم ثبّت pygame:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows
pip install pygame
python Quoridor-Game---Pygame-main/Quoridor-Game---Pygame-main/main.py
```

يمكن أيضًا تشغيل الملف من داخل مجلد اللعبة بعد تثبيت pygame.

## الاختبارات

```bash
cd Quoridor-Game---Pygame-main/Quoridor-Game---Pygame-main
python -m unittest discover -s tests
```

## التجارب

توجد أدوات تجارب AI-vs-AI في `experiments/run_experiments.py`، ونتائجها الخام في `experiments/results/`. راجع `experiments/README.md` للوصف الكامل.

## التقرير

يتوفر التقرير بصيغة Word والملف المصدر Markdown في `docs/`:

- `docs/Quoridor_Project_Report.docx` — التقرير النهائي المهيأ.
- `docs/report.md` — مصدر التقرير.
- `docs/Cover_Sheet.docx` — ورقة التغطية المطبوعة المطلوبة.

يجب إكمال أسماء أعضاء الفريق وأرقام الجامعات والأدوار قبل التسليم، كما هو موضح في الملحقات.
