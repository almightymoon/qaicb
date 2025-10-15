@echo off
echo ============================
echo Starting Hadoop NameNode...
echo ============================
start %HADOOP_HOME%\sbin\start-dfs.cmd

timeout /t 5 /nobreak

echo ============================
echo Opening NameNode UI...
echo ============================
start http://localhost:9870

echo ============================
echo Hadoop services started.
echo ============================
pause
