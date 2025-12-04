#!/usr/bin/env python3
"""
通过SSH执行appuser用户的命令
"""
import subprocess
import sys
import os

def run_as_appuser(command):
    """在appuser用户下执行命令"""
    try:
        # 使用sshpass来自动化密码输入
        ssh_cmd = [
            'sshpass', '-p', 'bairuowei@123',
            'ssh', '-o', 'StrictHostKeyChecking=no',
            '-o', 'UserKnownHostsFile=/dev/null',
            'appuser@localhost', command
        ]
        
        result = subprocess.run(ssh_cmd, capture_output=True, text=True, timeout=60)
        return {
            'success': result.returncode == 0,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode
        }
    except Exception as e:
        return {
            'success': False,
            'stdout': '',
            'stderr': str(e),
            'returncode': -1
        }

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python3 run_as_appuser.py <command>")
        sys.exit(1)
    
    command = ' '.join(sys.argv[1:])
    result = run_as_appuser(command)
    
    if result['success']:
        print(result['stdout'])
        sys.exit(0)
    else:
        print(f"错误: {result['stderr']}", file=sys.stderr)
        sys.exit(result['returncode'])



