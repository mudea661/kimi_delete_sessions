# Kimi 会话批量删除工具

批量删除 Kimi（kimi.com）历史会话的命令行小工具。

## 功能
- 通过浏览器抓包的 `fetch (Node.js)` 自动解析认证信息
- 支持分页获取全部会话
- 逐条删除并显示进度
- 遇到失败自动停止，避免无限重试

## 前置条件
- Python 3.8+
- Chrome / Edge（用于抓取请求）

## 安装
```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 获取认证信息
1. 打开 https://www.kimi.com 并登录。
2. 打开 DevTools（F12） -> Network。
3. 随便点一下产生请求，找到任意一个到 `kimi.com` 的请求。
4. 右键该请求 -> **Copy** -> **Copy as fetch (Node.js)**。

### 2. 运行脚本
```bash
python kimi_delete_sessions.py
```

按提示粘贴刚复制的 `fetch(...)` 代码，然后连按两次回车。

脚本会先拉取并展示少量会话用于确认，随后询问：
```text
确认全部删除? (yes)
```
输入 `yes` 开始批量删除。

## 注意事项
- 该工具仅用于清理你自己的账号会话。
- Cookie / Token 有时效性，过期后需要重新抓取。
- 删除操作不可恢复，请谨慎使用。

## 许可证
MIT
