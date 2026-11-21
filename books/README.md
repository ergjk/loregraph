# books/ — 多书库目录

每本书一个子目录：`books/<book-id>/`，含：

- `meta.json`：`id/title/author/kind/chapters/entities/assertions/note`
- `book.json`：章节 → 实体/事件/断言（断言含 ≤200 字原文短引文）；**不含全书原文**

生成方式见 `docs/operations/BOOK_WEB.md`：先由用户本地跑抽取（`fullbook_probe.py --save-json`），再用 `build_book.py` 转换。

浏览器：`python src/loregraph/book_web.py --books-dir books --port 8790 --open`。

示例：`books/mojiaoxueyuan/`（《魔女学院》前 10 章样本，技术积累用）。

> AI 生成/抽取，未经人工质量评测；不是 demo/版本/发布物。
