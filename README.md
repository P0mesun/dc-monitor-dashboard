# 数据中心运行监控大屏



本项目是课程作业“数据中心运行监控大屏”的完整实现，基于当前目录中的四个明细数据文件完成数据分析、清洗入库、后端 API 和前端可视化大屏。



## 数据来源



- `host_detail.dat`：主机维度信息，包含主机编号、主机名、负责人、型号、机房、机柜。

- `mod_detail.dat`：指标维度信息，包含指标编码、类型、中文描述、单位、标签。

- `pref_tsar.dat`：主机性能指标，包含 CPU、内存、网络、负载、进程等监控数据。

- `disk_tsar.dat`：磁盘性能指标，包含读写扇区、磁盘利用率、I/O 等待、服务时间等监控数据。



## 技术栈



- 数据处理：Python、pandas、SQLAlchemy、PyMySQL

- 数据库：MySQL 8.x，MySQL 不可用时自动降级 SQLite

- 后端：FastAPI、Uvicorn

- 前端：Vue 3、Vite、ECharts、Axios

- 可视化：深色科技风、PC 大屏、移动端响应式适配



## 目录结构



```text

backend/

  app/                 FastAPI 应用

  scripts/             数据探查、建库、ETL 脚本

  sql/schema.sql       MySQL 建表 SQL

  data/                ETL 生成的前端兜底 JSON 数据

frontend/

  src/                 Vue + ECharts 大屏源码

README.md             项目说明

```



## 后端运行



```bash

cd backend

python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env

python scripts/inspect_data.py

python scripts/init_db.py

python scripts/etl_import.py

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

```



API 地址：



```text

http://127.0.0.1:8000/api/dashboard/all

```



## MySQL 配置



复制配置文件：



```bash

cd backend

cp .env.example .env

```



修改 `.env`：



```env

MYSQL_HOST=127.0.0.1

MYSQL_PORT=3306

MYSQL_USER=root

MYSQL_PASSWORD=你的密码

MYSQL_DATABASE=dc_monitor

```



执行：



```bash

python scripts/init_db.py

python scripts/etl_import.py

```



如果 MySQL 连接失败，脚本会自动创建 SQLite 数据库 `backend/dc_monitor.db`，并生成 `backend/data/dashboard_mock.json`，保证大屏可以正常演示。



## 前端运行



另开一个终端：



```bash

cd frontend

npm install

npm run dev -- --host 127.0.0.1 --port 5174

```



浏览器访问：



```text

http://localhost:5174

```



## 大屏功能



- 顶部 KPI：主机总数、在线主机、异常主机、告警事件、平均 CPU、平均内存、平均磁盘、健康评分。

- 中央态势：健康评分、样本总量、资源覆盖、运行结论。

- 图表：状态分布、机房资源分布、CPU/磁盘趋势、CPU 高负载 Top 10、磁盘高利用率 Top 10、指标类型分布、指标标签样本分布。

- 告警列表：根据 CPU 和磁盘使用情况自动生成异常事件。

- 自动刷新：前端每 30 秒刷新一次 API 数据。

- 响应式：PC 三栏大屏，小屏自动转为单列布局。



## Git 提交



本地提交：



```bash

git init

git add .

git commit -m "完成数据中心运行监控大屏"

```



如果已经创建远程仓库，请执行：



```bash

git remote add origin <你的远程仓库地址>

git branch -M main

git push -u origin main

```



然后将远程仓库地址填写到作业统计表中。

