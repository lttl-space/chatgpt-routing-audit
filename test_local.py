import study as s, tempfile, pathlib, random, os, csv
from unittest.mock import patch
rng=random.Random(7)
with tempfile.TemporaryDirectory() as tmp:
    old=os.getcwd()
    try:
        os.chdir(tmp)
        s.base=pathlib.Path(tmp)
        class Fake:
            status_code=200
            headers={}
            def json(self):
                return dict(model="test",status="completed",output=[dict(content=[dict(type="output_text",text=" ".join(str(rng.randint(1,355)) for _ in range(311)))])])
        with patch("builtins.input",side_effect=["test","1","","3"]),patch.object(s.httpx,"post",return_value=Fake()),patch.dict(os.environ,OPENAI_API_KEY="fake"):
            s.collect("api")
        c=dict(names=["one","two"],n=3)
        s.save("web.json",c)
        seq=list(s.schedule("web",c))
        assert len(seq)==36
        for p,r in seq:
            s.save(p,dict(**r,text=Fake().json()["output"][0]["content"][0]["text"]))
        assert all(a[1]["prompt"]==b[1]["prompt"] and a[1]["arm"]!=b[1]["arm"] for a,b in zip(seq[::2],seq[1::2]))
        s.report()
        assert len(list(csv.DictReader(open('summary.csv',encoding='utf-8-sig'))))==13
    finally:os.chdir(old)
