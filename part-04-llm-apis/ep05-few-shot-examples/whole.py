from pantry import route, parse, EXAMPLES

reply = route("we're out of rice", EXAMPLES)
intent, item = parse(reply)
print(intent, item)
