# AoPS 系列教材 LaTeX 翻译

每册书在 [books/](books/) 下拥有自己的原书 PDF、译稿和编译入口。共用导言与版式放在 [shared/](shared/)。目录结构、书目和新增书籍流程见 [PROJECT_RULES.md](PROJECT_RULES.md)。

## 编译一册

在项目根目录指定所需书册的 `main.tex`。以下命令编译第 06 册 *Intermediate Algebra*。

```sh
latexmk -cd -xelatex -outdir=build books/06-intermediate-algebra/main.tex
```

输出至 [第 06 册 build/main.pdf](books/06-intermediate-algebra/build/main.pdf)。如果已经进入单册目录，用 `latexmk -r ../../latexmkrc -xelatex -outdir=build main.tex` 编译。

第 05 册 *Introduction to Number Theory* 已有[编译入口](books/05-introduction-to-number-theory/main.tex)，可在开始翻译时按原书目录添加章、节。项目使用 TeX Live 中的 CTeX、Fandol 和 TeX Gyre 字体，可直接排版中文、英文和数学公式。

## 填写一节

单册内的 `chapters/章号/节序.tex` 对应原书节号。例如，第 9.3 节写在本册的 `chapters/09/03.tex`。节标题、目录和页码会随编译生成。

在节文件中写正文，按需要加入引导题、解答和练习。以下代码可复制进节文件。

```latex
这一节讨论怎样通过等式两边做同样的运算来求解方程。

\Problems
\begin{problem}{linear-equation}
解方程 $3x+2=14$。
\end{problem}

\begin{solution}{linear-equation}
等式两边减去 $2$，再除以 $3$。
\[
  x=\frac{14-2}{3}=4.\qedhere
\]
\end{solution}

\Exercises
\begin{exercise}*[linear-practice]
分别求解下列方程。
\begin{problemparts}
  \item $2x-3=7$
  \item $5-2y=13$
\end{problemparts}
\end{exercise}
```

- `problem` 使用全书唯一的键。`solution` 使用同一个键，自动重排题文、题号和解答标题。引导题中的行间公式可用 `\[...\]` 或 `align*`，插图可直接放入题框。带编号的公式、脚注和浮动图放在普通正文或解答里。
- `exercise` 和 `chapterproblem` 的星号及方括号键均可省略。用 `\ref{prob:linear-equation}` 引用引导题，用 `\ref{ex:linear-practice}` 引用练习。`problemparts` 生成 `(a)`、`(b)`，可在需要时配合 `multicols` 排版。
- 用 `concept`、`bogussolution`、`warning` 和 `sidenote` 插入带图标的提示框。启用 `\AlgebraChineseLabels` 后，编号题框使用「问题」，四种提示框分别显示「概念：」「错误解法：」「警告！！」「旁注：」。其他可用环境有 `important`、`proof` 和 `definitions`。用 `\ProblemSource{题源}` 标注出处。

## 按需填写其他部分

- 每章的 `00-introduction.tex` 可填章导言，`chapter-end.tex` 可填复习题与挑战题。后者已备好注释示例。章末题接续章内引导题的编号。
- `chapters/NN/chapter.tex` 管理该章标题和节文件。章首默认使用 TikZ 网格图，可用 `\AlgebraChapter[figures/your-banner.pdf][可选引言]{章名}` 指定图和引言。
- 每册的 `main.tex` 集中配置书名、作者、标签语言和可选的参考资料、提示及索引。在 `problemhint` 环境里填提示后，可用 `\HintRef{提示的键}` 从题目引用它。

版式依据和对照页见 [PROJECT_RULES.md](PROJECT_RULES.md)。
