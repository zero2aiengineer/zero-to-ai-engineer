import sys; sys.path.insert(0, ".")
from helpsync import *

fresh_site(); first_build()   # index the help centre as it was
edit_site()                   # 1 Dec 2026: 1 edit, 1 removal, 1 new page
sync()                        # hash, plan, upsert, delete
sync()                        # nothing changed: nothing to do
ask("Is chat open on Sunday?")
ask("Who pays postage when I return a book?")
ask("Can you gift wrap my order?")
