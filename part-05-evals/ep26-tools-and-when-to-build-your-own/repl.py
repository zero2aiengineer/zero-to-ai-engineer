import code, sys
ns = {}
exec(open(sys.argv[1]).read(), ns)
con = code.InteractiveConsole(ns)
for line in sys.argv[2:]:
    print(">>> " + line)
    con.push(line)
