# 2027Spring 春季讲义（MMS1、MMS2）

两个班各 18 课的春季课堂讲义。课程设计见 `SPRING-PLAN.md`。版式为 `../styles/` 的统一样式（`../STYLE-GUIDE.md`，与 2026Fall、2027Winter 相同），书名、配色与封面图按寒假的做法另定，2026-11-11 经用户确认。各课讲义尚未编写。

## 书名与配色

| 项目 | 设定 | 文件 |
|---|---|---|
| 书名 | 春季讲义（SPRING HANDOUTS） | `book/config.tex` |
| 学期名与阶段名 | 学期名为“2027年”，阶段名为“春季”：封面书脊、各课标题行与本册说明都把两者连写，学期名若写“2027年春季”会出现“春季春季” | `book/config.tex` |
| 封面与模块页 | 只用一组绿色：松绿 `#2D4F3C` 作主色，嫩芽绿 `#6F9446` 作唯一的强调色，暖白纸色 `#F5F4EE`；不混用其他色相（2026-11-11 试过玫瑰红强调色，红绿相配不协调，已弃用） | `book/config.tex` |
| 各课页面 | 四个模块分别用同一绿色的四个色调：模块一松青、模块二叶绿（即书的主色）、模块三苔绿、模块四灰绿；强调色统一为嫩芽绿 | 配色 `spring-1`…`spring-4`（`../styles/mms.sty`） |
| 封面图 | 割线逼近切线：曲线 $y=\mathrm e^x$，过点 $P(0,1)$ 的四条割线随 $Q$ 靠近 $P$ 由浅变深，切线 $y=x+1$ 用强调色；各线止于 $x$ 轴 | `book/cover-emblem.tex` |
| 题词 | 伽利略《试金者》（1623）：宇宙这部大书是用数学语言写成的，它的字母是三角形、圆和其他几何图形（意大利文原句已核对） | `book/config.tex` |
| 教师版【方法】 | `approach` 块 | `../styles/mms.sty` |

## 模块

| 模块 | 课次 |
|---|---|
| 一　几何、三角与向量 | 第二、五、六、十二课 |
| 二　数列、函数与导数 | 第三、四、七、八、十、十一课 |
| 三　计数、概率与统计 | 第九、十三、十四课 |
| 四　综合与新卷 | 第一、十五至十八课 |

模块在 `book/structure.tex` 中声明；`book/units-MMS1.tex`、`units-MMS2.tex` 目前只以注释列出计划课次，每课写成后再加入 `\beginchapter` 与 `\lesson`。

## 编写各课时

- 每课入口读入 `book/lesson`（学期名与阶段名），再写 `\MMSSetup{palette=spring-<模块号>, class=…, number=…, title=…}`，格式见 `../STYLE-GUIDE.md` 第二节。
- 版式与命令以 `../STYLE-GUIDE.md` 为准；编写约定与寒假相同（`../2027Winter/WRITING-BRIEF.md`、`../Template/HANDOUT-GUIDE.md`）。

## 编译

```bash
bash build.sh books
```

`build.sh` 调用 `../Template/build.sh`，再把输出改名为 `2027Spring-MMSc-春季讲义-教师版.pdf` 等。`units-*.tex` 中还没有课次路径时只能编译 `books`；`all`、`lessons`、`singles` 会因没有课次而停止。`output/preview/` 中是当前封面与本册说明的预览图。
