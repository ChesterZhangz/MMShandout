# 去重方案执行 + 思维图改写（2026-11-09，用户已批准）

用户要求：“不要有任何重复的主题与题目！请你保证！”；思维图须体现逆向思考，列出全部路径再选定一条。

工作目录 /Users/chesterzhang/Desktop/Viquard/MMS课程/MMSHandout。文件系统较慢，命令加长 timeout。

## 必读
1. 本班方案 reports/dedup/PLAN-MMSn.md 中“执行文件”属于你的各节（以及总表中涉及你的条目）；编目 reports/dedup/CATALOG-MMSn.tsv。
2. reports/thinkmap-paths-brief-2026-11-09.md（思维图新格式，全文照做）及其中的范例。
3. Template/HANDOUT-GUIDE.md（例题、解答、语言、思维图规则）；寒假还读 2027Winter/WRITING-BRIEF.md（【方法】approach 块）。

## 只改分配给你的 mmsn-content.tex（本班），以及同课的 checks/verify_mmsn.py、SOURCES.md 或 SOURCES-mmsn.md 中本班部分、本班 figures（如需新图，命令名加本班前缀，不改另一班用到的图）。
SOURCES.md 两班共用时只用 Edit 工具做局部替换（另一班的人可能同时编辑它），不要整体重写。

## 执行
1. 逐条执行方案中属于你的指令：删题、移题（同组内）、改写板块角度、把重复讲授的要点框改为纯文字引用（如“由秋季第十八课结论（下凸函数的性质）”，不写跨课 \ref）、替换新题。
2. 新题：按方案写明的板块、题型、难度档与禁用结构选题；题源优先 /Users/chesterzhang/Desktop/Viquard/MMS课程/课程LaTeX/FirstRoundReview/素材/（上海 2021–2025 一模二模）、/Users/chesterzhang/Desktop/Viquard/MMS课程/课程LaTeX/上海高考数学合集/；公式回原卷渲染页核对（pdftoppm -r 110）。使用前必须运行 `python3 Template/tools/claim_problem.py MMSn '<来源标签>' <学期>/<LessonNN>`，只有输出 CLAIMED 才能用。新题须与本班两学期所有其他例题的关键方法与结构不同（用编目与 grep 自查）。写题源注释、SOURCES 行、verify 验算。
3. 删题、移题后：题源ID 按新顺序重编（注释与 SOURCES 一致）；被删题的题源行从 SOURCES 删去；结论框引用（\ref）不得悬空。
4. 本课全部思维图（含新题）按新格式改写。
5. 方案某条指令若数学上或教学上不合理（例如删后板块无例题、替换后与他处重复），不要硬做：做出最接近方案意图的处理并在报告中说明。

## 验收（每个文件）
1. verify 脚本全 PASS；check_phrases 无命中；splitsteps --check、leftright --check 为 0。
2. 教师版、学生版 single 编译 ok；教师版日志无 Overfull、Missing character、undefined、错误、“thinkmap scaled below 0.8”。
3. check_orphans 全 OK；check_page_tails 教师版 OK；学生版 pdftotext 无“分析】”“解析】”“点评】”“思路】”“方法】”“欲证”“欲求”“解法一”。
4. 渲染改动的页逐页看（到你自己的临时目录）。
5. 全部做完后运行 python3 Template/tools/check_cross_duplicates.py，报告结果（其他组可能尚未完成，只看与你的文件相关的行）。

## 交付报告（简短）
按文件：执行了方案哪些条目（编号）、删/移/换的题（新题来源、类别、答案）、改写与拆分的思维图数、例题数与教师版页数前后、验收结果；未按方案执行或存疑之处单列。
