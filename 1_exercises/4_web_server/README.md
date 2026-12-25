# 分层架构学习系统
概念: Load Balancer(轮询) -> Router -> Controller -> Service(应用层) -> Repository(基础设施) -> SQLite; 领域模型 User; RESTful CRUD; 客户端 MVVM(View/ViewModel/Model)。
## 运行(4 个终端)
cd 0_servier_side && python3 server.py 8001
cd 0_servier_side && python3 server.py 8002
cd 0_servier_side && python3 load_balancer.py
cd 1_client_side && python3 main.py
或 curl: curl localhost:8000/users; curl -X POST localhost:8000/users -d '{"name":"David","email":"d@x.com"}'
注意两后端共用同一 app.db(SQLite 文件),所以数据一致;真生产换 PostgreSQL。
