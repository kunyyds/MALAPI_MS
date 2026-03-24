import r2pipe

# 打开一个二进制文件
r2 = r2pipe.open("/home/mine/workspace/main")
# 运行分析命令
r2.cmd("aa")
# 打印函数列表
print(r2.cmd("afl"))
# 以 JSON 格式获取函数列表并解析
print(r2.cmdj("aflj"))
# 显示文件格式
print(r2.cmdj("ij").core.format)
# 关闭 Radare2
r2.quit()
