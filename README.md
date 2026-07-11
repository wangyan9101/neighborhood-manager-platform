# 小区经理 · 游戏数据与资源管理平台

一个可运行的 P0 管理平台：React + Vite 管理端、FastAPI 统一后端、SQLite、受控本地文件存储、JWT 单管理员认证，以及 Docker Compose + Nginx 部署。

## 功能范围

- 管理员登录、受保护路由、仪表盘与响应式中文管理界面
- JSON / CSV 游戏数据上传、解析、版本激活、归档、下载与 Unity 运行时读取
- 图片、音频、JSON / CSV、ZIP 等资源上传，真实落盘、预览、下载与删除
- SHA-256 去重、扩展名/MIME/文件签名/大小校验和路径穿越防护
- 成功与失败上传记录、筛选和分页
- Alembic 初始化迁移、开发种子数据和 pytest API 测试

## 目录

```text
console/  React + Vite + TypeScript + Ant Design 管理端
api/      FastAPI + SQLAlchemy 2 + Alembic 后端
docker-compose.yml
```

## Windows 本地启动

前置条件：Python 3.11+、Node.js 20+、npm。所有命令均从项目根目录执行。

### 1. 后端

```powershell
cd api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

编辑 `api/.env`，至少把 `ADMIN_PASSWORD` 和 `JWT_SECRET` 换成随机强密码/密钥。然后执行：

```powershell
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

如果 PowerShell 禁止执行激活脚本，可不改系统策略，直接使用：

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

API 文档：[http://localhost:8000/docs](http://localhost:8000/docs)，健康检查：[http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)。首次启动应用时，如果管理员不存在，会将环境变量中的密码安全哈希后写入 `admin_users`，不会保存明文密码。

### 2. 前端

新开终端：

```powershell
cd console
Copy-Item .env.example .env
npm install
npm run dev
```

访问 [http://localhost:5173](http://localhost:5173)。若 `npm.ps1` 被系统执行策略拦截，使用 `npm.cmd install` 和 `npm.cmd run dev`。

## 数据库迁移与初始化

初始化/升级数据库：

```powershell
cd api
.\.venv\Scripts\python.exe -m alembic upgrade head
```

回退一次迁移：

```powershell
.\.venv\Scripts\python.exe -m alembic downgrade -1
```

应用启动不会替代 Alembic 建表；部署前必须执行迁移。Docker 容器启动命令会自动执行 `alembic upgrade head`。

## 开发种子数据

仅当 `APP_ENV=development` 时可运行，数据名称和内容明确标记为开发数据，生产环境不会自动创建：

```powershell
cd api
.\.venv\Scripts\python.exe -m app.seed
```

包含电梯、停车场、快递柜、投诉事件、预算平衡，以及两个极小的示例图片资源元数据。

## Docker Compose

建议先在项目根目录创建 `.env`：

```dotenv
APP_ENV=production
ADMIN_USERNAME=admin
ADMIN_PASSWORD=请替换为强密码
JWT_SECRET=请替换为长随机密钥
MAX_UPLOAD_SIZE_MB=100
```

生产模式检测到默认密码或密钥会拒绝启动。构建并启动：

```powershell
docker compose up --build -d
docker compose ps
```

访问 [http://localhost:8080](http://localhost:8080)。Nginx 提供 React 静态文件，并把 `/api` 代理到 FastAPI。`database_data` 保存 SQLite，`uploaded_files` 保存上传文件，重建容器后数据仍保留。

停止服务：

```powershell
docker compose down
```

不要使用 `docker compose down -v`，除非确认要删除数据库和全部上传文件。

## 配置

后端配置见 `api/.env.example`：

- `DATABASE_URL`：本地默认 `sqlite:///./data/neighborhood_manager.db`
- `STORAGE_ROOT`：本地默认 `./storage`
- `MAX_UPLOAD_SIZE_MB`：默认单文件 100 MB
- `CORS_ORIGINS`：逗号分隔的前端来源
- `ADMIN_USERNAME` / `ADMIN_PASSWORD`：初始管理员凭据
- `JWT_SECRET`：JWT 签名密钥

本地上传文件位于 `api/storage/`，数据库只保存服务端生成的 `storage_key`。SQLite 文件位于 `api/data/`。二者均已加入 `.gitignore`。

## 测试与构建

```powershell
cd api
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m alembic upgrade head

cd ..\console
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run build
```

## Unity 运行时读取

先在后台把某个数据版本设为 `active`，Unity 再读取无需管理员 Token 的只读接口：

```http
GET /api/v1/runtime/game-data/{key}
```

例如 `GET http://localhost:8000/api/v1/runtime/game-data/facility.elevator`。响应统一为：

```json
{"data":{"capacity":13},"message":"success"}
```

Unity 可使用 `UnityWebRequest.Get(url)` 获取响应，再解析外层 `data`。生产环境应由 Nginx 配置限流、TLS 和允许的跨域来源。

## 后续扩展点（本次未实现）

- PostgreSQL：修改 `DATABASE_URL` 并安装对应 SQLAlchemy 驱动；模型和业务查询无需重写。
- MinIO / S3：实现 `app/storage/base.py` 中的 `StorageService` 接口，并在依赖装配处替换 `LocalStorageService`。
- P1：Unity 编辑器上传插件、运行时资源清单、在线 JSON 编辑、批量上传、版本对比、发布到 Unity。
- P2：多租户、复杂 RBAC、审批、3D 预览、CDN 和 AI 标签等不在 MVP 范围内。
