"""Eight chatty customer turns with the right page (gold).
For multi-turn chats, a plain bot searches only the last message."""
PAPER = ("helper", "Yes, within 30 days, with a free label.")
CHATS = [
    ("returns-ebooks", [("customer", "Can I return a paperback?"),
        PAPER, ("customer", "And ebooks?")]),
    ("delivery-international", [
        ("customer", "How long does UK delivery take?"),
        ("helper", "3-5 working days from dispatch."),
        ("customer", "what if it's for my sister in Madrid?")]),
    ("damaged", [("customer", "my order came and honestly the book "
        "looks like someone sat on it lol")]),
    ("ebook-devices", [("customer", "Do you sell ebooks?"),
        ("helper", "Yes, you can read them in our app."),
        ("customer", "how many gadgets can i have them on")]),
    ("refunds", [("customer", "I sent a book back on Monday."),
        ("helper", "Thanks, we will check it when it arrives."),
        ("customer", "ok and how long till i get my money?")]),
    ("gift-cards", [("customer", "hiya! my nan got me a voucher "
        "for xmas, can i use it on the postage?? thx")]),
    ("student-discount", [("customer", "Is there a student discount?"),
        ("helper", "Yes, 10% off physical books."),
        ("customer", "does that work on ebooks too?")]),
    ("delivery-express", [("customer", "if i get it in before lunch "
        "will the fast one come tomorrow?")]),
]
