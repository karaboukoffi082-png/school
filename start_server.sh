#!/bin/bash
cd /home/z/my-project/smart-school-erp
nohup python manage.py runserver 0.0.0.0:8020 > /home/z/my-project/server.log 2>&1 &
echo $! > /home/z/my-project/server.pid
echo "Server started with PID $(cat /home/z/my-project/server.pid)"
sleep 2
echo "Server status:"
curl -s -o /dev/null -w "HTTP %{http_code}" http://localhost:8020/login/
