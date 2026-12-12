#!/usr/bin/env python
import subprocess
import sys

def psql(cmd):
    result = subprocess.run(
        [r'C:\Program Files\PostgreSQL\17\bin\psql', '-U', 'postgres'] + cmd.split(),
        capture_output=True, text=True,
        shell=True
    )
    return result.stdout, result.stderr

# Create the modelpulse user
stdout, stderr = psql("CREATE USER modelpulse_user WITH PASSWORD 'modelpulse_pass'")
print("Create user STDOUT:", stdout)
print("Create user STDERR:", stderr)

# Create the modelpulse database
stdout, stderr = psql("CREATE DATABASE modelpulse OWNER modelpulse_user")
print("Create database STDOUT:", stdout)
print("Create database STDERR:", stderr)

# Grant permissions
stdout, stderr = psql("GRANT ALL PRIVILEGES ON DATABASE modelpulse TO modelpulse_user")
print("Grant permissions STDOUT:", stdout)
print("Grant permissions STDERR:", stderr)