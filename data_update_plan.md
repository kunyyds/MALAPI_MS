# 任务需求描述： 定期获取MITRE官方的ATT&CK数据，更新到数据库中
ATT&CK数据源：MITRE官方的ATT&CK数据：https://github.com/mitre-attack/attack-stix-data/tree/master/enterprise-attack，实验选择的是enterprise-attack.json文件
更新频率：每周一次

如何解析STIX2.1格式的JSON文件，提取出ATT&CK数据：参照这个GitHub项目https://github.com/mitre-attack/mitreattack-python/

实现完整的面向对象的python服务，用于下载、解析和更新MITRE官方的ATT&CK数据，并将此功能集成到当前的web应用中

对于有变化的技术标签如何处理？
- 对于新增的技术标签，直接添加到数据库中
- 对于删除的技术标签，从数据库中删除
- 对于更新的技术标签，更新数据库中的标签信息

# python环境的选择
现在已有python环境：backend_fastapi/.venv/bin/python3
使用uv pip install 安装需要的依赖

# 代码实现的规范
- 代码采用python3实现
- 代码采用面向对象的编程风格
- 代码采用PEP8规范
- 代码采用SOLID原则
- 不要添加大量的单独运行的脚本，而应该将这些功能集成到web应用中