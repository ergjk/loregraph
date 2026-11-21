# 书库 Web 浏览器（本地，技术积累）

> AI 生成声明 / AI-Generated Notice：本工具/文档由 AI 代理生成，属于 P-01 技术积累；**不是产品、不是 demo、不是发布物**。抽取由用户本地执行。

## 定位

本地多书库浏览器：浏览全书抽取结果的**实体、断言、关系图谱、章节与证据短引文**。基于 [novel-graph-lab](https://github.com/fuxiaoji/novel-graph-lab)（MIT）的前端布局思路/图布局代码改造；**无第三方依赖、无 CDN、无外部请求**。

## 启动

```powershell
python src\loregraph\book_web.py --books-dir books --port 8790 --open
# 打开 http://127.0.0.1:8790
```

仅绑定 `127.0.0.1`，无鉴权、**不要暴露到公网**。

## 数据准备（由你执行抽取）

1. 抽取（用你配置的模型 key）：
```powershell
python src\loregraph\fullbook_probe.py --database <隔离库> --text "<书>.txt" `
  --save-json artifacts/evidence/PROBE/book.json --workers 4 --budget-tokens 1200000 `
  --checkpoint artifacts/evidence/PROBE/run_ck.json --out artifacts/evidence/PROBE/run
```
2. 生成书库条目（把章节原文短引文定位进断言）：
```powershell
python src\loregraph\build_book.py --extracted artifacts/evidence/PROBE/book.json `
  --source "<书>.txt" --out books\<book-id> --id <book-id> --title "书名" --author "作者"
```
3. 刷新浏览器即可看到书架。

## 目录约定

```
books/<book-id>/
├── meta.json    # id/title/author/chapters/entities/assertions/note
└── book.json    # 章节→实体/事件/断言（含 ≤200 字 quote）；不含全书原文
```

## HTTP API（只读）

| 路径 | 说明 |
|---|---|
| `GET /api/health` | 健康检查 |
| `GET /api/books` | 书架列表 |
| `GET /api/books/<id>` | 单本书 `{meta, book}` |
| `GET /`、`/app.js`、`/style.css`、`/vendor/graph-utils.js` | 静态资源白名单 |

## 限制

- 只支持 `fullbook_probe.py --save-json` 产出的 `book.json`（经 `build_book.py` 转换）；
- 引文为原文短切片（≤200 字），仅用于核对，不替代完整上下文；
- 抽取为 AI 自动产物，**未经人工质量评测**；产出量≠准确率；
- 多书库一次只加载一本；图谱最多渲染 400 节点/1200 边；
- 无用户系统、无写接口、无持久化修改。

## 许可

- `webui/vendor/graph-utils.js`：来自 novel-graph-lab（MIT），见 `webui/vendor/LICENSE-novel-graph-lab.txt`；
- 其余代码为本项目自研，遵循项目约定。
