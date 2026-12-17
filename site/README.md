# 手稿阅读站

[GitHub Pages](https://eason204646-droid.github.io/collatz-research/) 从仓库根目录的中英文 README、贡献指南及 `notes/*.md` 生成。[工作流](../.github/workflows/pages.yml)在拉取请求中只构建，推送到 `main` 后构建并发布。数学计算和测试不需要 Node.js。

## 更新手稿

直接编辑原 Markdown，使用 `$...$` 写行内公式、`$$...$$` 写独立公式。代码用反引号或围栏包裹。链接仍按原稿路径书写，构建时会转换文档路径，并检查目标文件和章节。程序、证书和其他非手稿文件指向 GitHub。KaTeX 在构建时生成 HTML 和 MathML，字体随站点发布。独立公式可复制原始 LaTeX。

新手稿首行用一级标题，文件名建议使用英文小写字母和连字符。新文件会自动进入“其他手稿”，可在 [catalog.js](catalog.js) 中指定分类、阶段和排序。重命名或删除手稿时同步更新分类和引用。

## 本地预览

在仓库根目录使用 Node.js 24，运行以下命令。

```sh
npm ci --prefix site --ignore-scripts
npm --prefix site run build
python -m http.server 8000 --bind 127.0.0.1 --directory site/dist
```

打开 [本地首页](http://127.0.0.1:8000/)。修改后重新构建并刷新。生成的 `site/dist/` 和依赖目录无需提交。构建输出中的公式计数包含双语页面，校验只覆盖语法与链接，不验证数学论证。
