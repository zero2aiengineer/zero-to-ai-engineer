from pantry import batches, req, wait_for, QS
reqs = [req(i, q) for i, q in enumerate(QS)]
batch = batches.create(requests=reqs)
b = wait_for(batch.id, every=1)  # 60 in real use
answers, retry = {}, []
for r in batches.results(b.id):
    res = r.result
    if res.type == "succeeded":
        t = res.message.content[0].text
        answers[r.custom_id] = t
    else:
        retry.append(r.custom_id)
print(len(answers), retry)
