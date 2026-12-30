"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "chatty": [
  'from pantry import *',
  'reply = ask("Give the eggs line as JSON.")',
  'print(reply)',
 ],
 "crash": [
  'import json',
  'json.loads(reply)',
 ],
 "shape": [
  'reply = ask("Eggs as JSON, any keys.")',
  'data = json.loads(reply)',
  'data',
  'data["usd"]',
 ],
 "json": [
  'text = \'{"item": "eggs", "qty": 12}\'',
  'data = json.loads(text)',
  'data["qty"] * 2',
  'type(data)',
 ],
 "schema": [
  'SCHEMA["required"]',
  'SCHEMA["properties"]["qty"]',
 ],
 "send": [
  'r = send(SCHEMA)',
  'r.content[0].text',
  'json.loads(r.content[0].text)["usd"]',
 ],
 "model": [
  'Line.model_json_schema()["required"]',
  'Line.model_json_schema()["properties"]["qty"]',
 ],
 "validate": [
  'good = \'{"item":"eggs","qty":12,"usd":3.2}\'',
  'Line.model_validate_json(good)',
  'bad = \'{"item":"eggs","qty":"lots","usd":3.2}\'',
  'Line.model_validate_json(bad)',
 ],
 "rules": [
  'neg = \'{"item":"rice","qty":1,"usd":-4.5}\'',
  'Line.model_validate_json(neg)',
 ],
 "parse": [
  'p = extract().parsed_output',
  'p.lines[0]',
  'round(sum(x.usd for x in p.lines), 2)',
 ],
 "stop": [
  'r = send(SCHEMA, max_tokens=3)',
  'r.stop_reason',
  'r.content[0].text',
  'r = extract(max_tokens=8)',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
