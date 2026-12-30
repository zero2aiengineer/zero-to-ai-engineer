# Send N requests to the helper; count answers per worker pid.
for i in $(seq "$1"); do
  curl -s '127.0.0.1:8190/ask?q=hi' |
    python3 -c 'import json,sys; print(json.load(sys.stdin)["pid"])'
done | sort | uniq -c
