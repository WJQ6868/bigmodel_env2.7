#!/usr/bin/expect -f
# 使用expect自动执行appuser用户的命令

set command [lindex $argv 0]
set timeout 60

# 启动su命令
spawn su - appuser -c $command

# 等待密码提示
expect "Password:"
send "bairuowei@123\r"

# 等待命令执行完成
expect eof

# 获取退出状态
catch wait result
exit [lindex $result 3]



