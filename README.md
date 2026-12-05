# AoPS 系列教材 LaTeX 翻译

每册书在 [books/](books/) 下拥有自己的原书 PDF、译稿和编译入口。共用导言与版式放在 [shared/](shared/)。目录结构、书目和新增书籍流程见 [PROJECT_RULES.md](PROJECT_RULES.md)。

## 编译一册

在项目根目录指定所需书册的 `main.tex`。以下命令编译第 06 册 *Intermediate Algebra*。

```sh
latexmk -cd -xelatex -outdir=build books/06-intermediate-algebra/main.tex
```

输出至 [第 06 册 build/main.pdf](books/06-intermediate-algebra/build/main.pdf)。如果已经进入单册目录，用 `latexmk -r ../../latexmkrc -xelatex -outdir=build main.tex` 编译。

第 05 册 *Introduction to Number Theory* 已有[编译入口](books/05-introduction-to-number-theory/main.tex)，可在开始翻译时按原书目录添加章、节。项目使用 TeX Live 中的 CTeX、Fandol 和 TeX Gyre 字体，可直接排版中文、英文和数学公式。

## 生成第 06 册英文原版对照稿

对照稿收录已译的第 2–12 章和篇前的 Rule 110 说明。题名页、目录及 Rule 110 说明使用项目模板，说明里的网格和示意图由中英文版共用。正文保留英文原书的扫描页、公式、题图与印刷页码，叠加本地 OCR 文字层以便检索。OCR 原始文本按章保存在本册的 `source/ocr/`，供逐页校对和录入英文 LaTeX 时使用。

本地准备 Python 3.11 或更新版本、`pypdf`、`pypdfium2`、带 `eng` 语言数据的 Tesseract，以及与中文稿相同的 XeLaTeX 环境。从项目根目录运行下列命令。

```sh
python3 scripts/build_english_excerpt.py
```

输出为 [第 06 册 build/main-en.pdf](books/06-intermediate-algebra/build/main-en.pdf)。下次构建会重用同一原书 PDF 的 OCR 缓存。

## 预览当前节或章

在 VS Code 打开 `chapters/NN/SS.tex` 节文件，运行默认构建任务 **预览当前节**（macOS 上按 `⇧⌘B`）。编译成功后，PDF 会在系统默认的阅读器中打开。任务运行期间，保存该节或它用到的插图会重新生成 PDF。切换预览时，先用 **Tasks: Terminate Task** 停止当前任务，再从新文件启动。需要看章导言、章末题组或整章时，通过 **Tasks: Run Task** 选择 **预览当前章**，也可从本章的 TikZ 源码启动该任务。

也可以在项目根目录用 Python 3 编译一次。加 `--watch` 会打开 PDF 并持续编译。

```sh
python3 scripts/preview_chapter.py --section books/06-intermediate-algebra/chapters/03/04.tex
```

单节预览输出在本册的 `build/preview/03/04/preview.pdf`，沿用节标题、题号和插图。省略 `--section` 可编译整章，输出到 `build/preview/03/preview.pdf`。起始页取上次全册编译的目录页码，没有对应记录时从第 1 页开始。跨节引用和页间衔接用按章预览核对。全书目录、跨章引用和最终页码用本册 `main.tex` 核对，可在 VS Code 运行 **LaTeX Workshop: Build LaTeX project**，或使用上面的全册编译命令。

## 在 GitHub 编译和发布

每次推送 `main`，GitHub Actions 都会编译 `books/*/main.tex` 对应的所有书册。编译成功后，工作流会自动创建版本标签和正式 Release，并附上该版本的各册 PDF。新增书册随源码一起提交后会自动纳入编译。

普通推送默认递增补丁版本 `patch`，例如从 `v0.0.3` 升到 `v0.0.4`。仓库还没有版本标签时，首次普通推送会发布 `v0.0.1`。

发布书稿里程碑时，在这次推送的最后一条提交说明里单独写一行 `Release: minor`。例如，暂存改动后执行下面的命令，工作流就会把 `v0.0.3` 这样的版本升到 `v0.1.0`。

```bash
git commit -m "完成并校对第 6 章" -m "Release: minor"
git push origin main
```

在仓库的 **Actions → Build and release PDFs** 查看编译和发布状态，在 **Releases** 下载正式版 PDF。

## 在线阅读

打开 [AoPS 中文书稿](https://newfreespsace.github.io/AOPS/)，点击书名即可在浏览器中阅读 PDF。首页会显示当前版本号并链接到 GitHub Release。

推送 `main` 并成功发布后，工作流会将书目页和同一批 PDF 部署到 GitHub Pages。新增书册会自动出现在书目页，每册通过固定的 `pdf/<书册目录名>.pdf` 地址访问。仓库的 [Pages 设置](https://github.com/newfreespsace/AOPS/settings/pages) 使用 **GitHub Actions** 作为发布来源。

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
