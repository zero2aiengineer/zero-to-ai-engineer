"""Replay each scene's REPL lines and print exactly what Python shows.
Top-level await is allowed, as in `python -m asyncio`; each entry runs
to completion on one event loop."""
import ast, asyncio, code, contextlib, inspect, io, sys, types
sys.path.insert(0, ".")

SCENES = {
 "setup": ['from agent import *'],
 "drift": ['[t["name"] for t in HAND_TOOLS]',
           'r = await once(SHOP, "check_stock", {})',
           'r.is_error, r.content[0].text'],
 "start": ['async with Client(SHOP) as shop:\n    print(shop.server_info.name)\n    print(shop.protocol_version)\n'],
 "list": ['async with Client(SHOP) as shop:\n    tools = (await shop.list_tools()).tools\n',
          '[t.name for t in tools]',
          'tools[0].description',
          'tools[0].input_schema["required"]'],
 "convert": ['wire = tools[0].model_dump(by_alias=True)',
             '"inputSchema" in wire, "input_schema" in wire',
             'TOOLS = [to_claude(t) for t in tools]',
             'list(TOOLS[0])',
             '[t["name"] for t in TOOLS]'],
 "trace": ['print(await agent("Where is BK-1004?", ONE))'],
 "crash": ['v1 = {"shop": CRASH}   # raises ValueError',
           'print(await agent("Where is BK-1040?", v1))',
           'BAD = {"order_id": "BK-1040"}',
           'r = await once(CRASH, "get_order", BAD)',
           'r.content[0].text'],
 "tool-error": ['print(await agent("Where is BK-1040?", ONE))',
                'r = await once(SHOP, "get_order", BAD)',
                'print(r.content[0].text)'],
 "collide": ['async with Client(SHOP) as s, Client(HELP) as h:\n    a = (await s.list_tools()).tools\n    b = (await h.list_tools()).tools\n',
             '[t.name for t in a], [t.name for t in b]',
             'names = [t.name for t in a + b]',
             'len(names), len(set(names))'],
 "prefix": ['async with AsyncExitStack() as st:\n    tools, route = await connect(st, BOTH, True)\n',
            '[t["name"] for t in tools]',
            'route["help_search"][::2]',
            'bool(re.match(NAME, "help_search"))',
            'bool(re.match(NAME, "help.search"))'],
 "two": ['Q = "Is Maps of the Sea in stock? And refunds?"',
         'print(await agent(Q, BOTH, prefix=True))'],
}


class Console(code.InteractiveConsole):
    def __init__(self, loop):
        super().__init__({})
        self.compile.compiler.flags |= ast.PyCF_ALLOW_TOP_LEVEL_AWAIT
        self.loop = loop

    def write(self, data):   # tracebacks go with the output
        sys.stdout.write(data)

    def runcode(self, c):
        try:
            func = types.FunctionType(c, self.locals)
            res = func()
            if inspect.iscoroutine(res):
                self.loop.run_until_complete(res)
        except SystemExit:
            raise
        except BaseException:
            self.showtraceback()


loop = asyncio.new_event_loop()
con = Console(loop)
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):  # child servers keep real stderr
            for l in line.split("\n"):
                con.push(l)
        print(">>> " + line.replace("\n", "\n... ").rstrip(". \n"))
        sys.stdout.write(buf.getvalue())
