# 贡献指南

感谢你对 xhs-analytics 的兴趣！欢迎提交 Issue、PR 或建议。

## 如何贡献

1. **Fork 本仓库**
2. **创建分支**：`git checkout -b feature/your-feature-name`
3. **提交更改**：`git commit -am "Add some feature"`
4. **推送分支**：`git push origin feature/your-feature-name`
5. **提交 Pull Request**

## 开发环境

```bash
uv venv .venv --python 3.10
uv pip install -r requirements.txt --index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

## 代码风格

- 使用 4 个空格缩进
- 函数和类添加 docstring
- 保持最小改动原则

## 测试

在提交 PR 前，请确保相关命令可以正常运行：

```bash
.venv\Scripts\python.exe main.py notes --limit 5
.venv\Scripts\python.exe main.py account
.venv\Scripts\python.exe main.py stats <your_note_id>
```

## 注意事项

- 不要提交 `cookies.json`、`local_storage.json` 或 `data/` 目录下的个人数据
- 不要提交 `.venv/` 目录
- 请尊重小红书用户协议与相关法律法规

## 报告问题

如果你发现问题，请提交 Issue 并包含：

- 操作系统和 Python 版本
- 复现步骤
- 错误日志或截图
