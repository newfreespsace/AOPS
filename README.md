# AoPS 系列教材 LaTeX 翻译

每册书在 [books/](books/) 下拥有自己的原书 PDF、译稿和编译入口。共用导言与版式放在 [shared/](shared/)。目录结构、书目和新增书籍流程见 [PROJECT_RULES.md](PROJECT_RULES.md)。

## 编译一册

在项目根目录指定所需书册的 `main.tex`。以下命令编译第 06 册 *Intermediate Algebra*。

```sh
latexmk -cd -xelatex -outdir=build books/06-intermediate-algebra/main.tex
```

输出至 [第 06 册 build/main.pdf](books/06-intermediate-algebra/build/main.pdf)。如果已经进入单册目录，用 `latexmk -r ../../latexmkrc -xelatex -outdir=build main.tex` 编译。

第 05 册 *Introduction to Number Theory* 已有[编译入口](books/05-introduction-to-number-theory/main.tex)，可在开始翻译时按原书目录添加章、节。项目使用 TeX Live 中的 CTeX、Fandol 和 TeX Gyre 字体，可直接排版中文、英文和数学公式。

## 编译第 06 册中英文书稿

英文电子稿覆盖已译的第 2–14 章和篇前的 Rule 110 说明。英文正文以 `-en.tex` 结尾，与中文正文放在同一个 `chapters/NN/` 目录，由 `main-en.tex` 编译。第 2–14 章已对照原书校对。中英文两版共用 TikZ 插图，坐标轴成稿线宽为 0.9 pt。第 5 章有三处题图因扫描细节模糊保留原图，题旁附有说明。按原书页码保存的原始识别文本位于 `source/ocr/`。

本地使用 Python 3 和 XeLaTeX，从项目根目录运行下列命令。

```sh
python3 scripts/build_english_excerpt.py
```

输出为 [中文版 build/main.pdf](books/06-intermediate-algebra/build/main.pdf) 和 [英文版 build/main-en.pdf](books/06-intermediate-algebra/build/main-en.pdf)。编译直接读取 LaTeX 源码。

## 预览小节、章末或整章

在 VS Code 选中小节文件 `SS.tex` 或章末文件 `chapter-end.tex`，运行默认构建任务 **预览当前节或章末**（macOS 上按 `⇧⌘B`）。英文文件 `SS-en.tex` 和 `chapter-end-en.tex` 使用同一个快捷键。编译成功后，PDF 会在系统默认的阅读器中打开。任务运行期间，保存相关文件会重新生成 PDF。切换预览时，先用 **Tasks: Terminate Task** 停止当前任务，再从新文件启动。需要看章导言或整章时，通过 **Tasks: Run Task** 选择 **预览当前章**，也可从本章的 TikZ 源码启动中文版整章预览。

也可以在项目根目录用 Python 3 编译一次。加 `--watch` 会打开 PDF 并持续编译。

```sh
python3 scripts/preview_chapter.py --section books/06-intermediate-algebra/chapters/03/04.tex
python3 scripts/preview_chapter.py --section books/06-intermediate-algebra/chapters/03/chapter-end.tex
```

中文单节预览输出在本册的 `build/preview/03/04/preview.pdf`，沿用节标题、题号和插图。章末预览输出到 `build/preview/03/chapter-end/preview.pdf`，接续章内题号，页码从第 1 页开始。章末引用前面小节的题目时，会读取对应语言上次全册编译的 `main.aux` 或 `main-en.aux`。省略 `--section` 可编译整章，输出到 `build/preview/03/preview.pdf`。英文版在对应的 `build/preview-en/` 下输出。整章和单节预览从上次全册编译的目录取起始页码，没有对应记录时从第 1 页开始。全书目录、跨章引用和最终页码以全册编译为准。

## 在 GitHub 编译和发布

每次推送 `main`，GitHub Actions 都会自动发现 `books/` 下的书册。新增书册提交 `main.tex`、`main-en.tex` 和两版正文后，即纳入同一次构建、Release 和 Pages 部署。两版都编译成功、产物齐全且正文覆盖一致后才会发布。中文版使用 `<书册目录名>.pdf`，英文版使用 `<书册目录名>-en.pdf`。第 05 册目前沿用已有的中文入口发布。

在项目根目录执行 `python3 scripts/build_pdfs.py build/release` 可以用与 GitHub Actions 相同的命令在本地生成发布用 PDF。

普通推送默认递增补丁版本 `patch`，例如从 `v0.0.3` 升到 `v0.0.4`。仓库还没有版本标签时，首次普通推送会发布 `v0.0.1`。

发布书稿里程碑时，在这次推送的最后一条提交说明里单独写一行 `Release: minor`。例如，暂存改动后执行下面的命令，工作流就会把 `v0.0.3` 这样的版本升到 `v0.1.0`。

```bash
git commit -m "完成并校对第 6 章" -m "Release: minor"
git push origin main
```

在仓库的 **Actions → Build and release PDFs** 查看编译和发布状态，在 **Releases** 下载正式版 PDF。

## 在线阅读

打开 [AoPS 书稿](https://newfreespsace.github.io/AOPS/)，在对应书目下点「中文版」或「English」即可阅读该版本的 PDF。首页会显示当前版本号并链接到 GitHub Release。

推送 `main` 或在 `main` 上手动运行工作流并成功发布后，工作流会将书目页和同一批 PDF 部署到 GitHub Pages。中文 PDF 的地址为 `pdf/<书册目录名>.pdf`，英文 PDF 的地址为 `pdf/<书册目录名>-en.pdf`。仓库的 [Pages 设置](https://github.com/newfreespsace/AOPS/settings/pages) 使用 **GitHub Actions** 作为发布来源。

## 填写一节

每章的两种语言稿放在同一目录。例如，第 9.3 节的中文是 `chapters/09/03.tex`，英文是同目录的 `03-en.tex`。节标题、目录和页码会随各版本编译生成。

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

- 每章的 `00-introduction.tex` 和 `00-introduction-en.tex` 分别填写中英文章导言，`chapter-end.tex` 和 `chapter-end-en.tex` 分别填写中英文复习题与挑战题。章末题接续章内引导题的编号。
- `chapters/NN/chapter.tex` 和同目录的 `chapter-en.tex` 分别管理两版的章标题和节文件。章首按本册扫描件排版，见[项目规则](PROJECT_RULES.md)。原书有横幅和引言时，可按本册样式使用 `\AlgebraChapter[figures/your-banner.pdf][可选引言]{章名}` 指定。
- 每册的 `main.tex` 集中配置书名、作者、标签语言和可选的参考资料、提示及索引。在 `problemhint` 环境里填提示后，可用 `\HintRef{提示的键}` 从题目引用它。

版式依据和对照页见 [PROJECT_RULES.md](PROJECT_RULES.md)。
