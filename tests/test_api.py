import os, uuid, pytest
from app.db import connection
pytestmark = pytest.mark.skipif(not os.getenv("TEST_DATABASE_URL"), reason="Set TEST_DATABASE_URL to run real PostgreSQL integration tests")
def setup_db(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_DATABASE_URL"])
    from alembic.config import Config
    from alembic import command
    cfg=Config("alembic.ini"); command.upgrade(cfg,"head")
def ev(**kw):
    data={"event_id":str(uuid.uuid4()),"document_id":"doc-"+str(uuid.uuid4()),"revision":1,"operation":"upsert","supplier":"Kite Bearings","visibility":"operations","excerpt":"Payment terms: net 30 days."}; data.update(kw); return data
def test_withdrawal_blocks_stale_and_retry(client, headers, monkeypatch):
    setup_db(monkeypatch); doc="withdraw-"+str(uuid.uuid4())
    high=ev(document_id=doc,revision=3,operation="withdraw"); high.pop("supplier"); high.pop("visibility"); high.pop("excerpt")
    assert client.post("/events",json=high,headers=headers["feed"]).json()["status"]=="applied"
    low=ev(document_id=doc,revision=2)
    assert client.post("/events",json=low,headers=headers["feed"]).json()["status"]=="stale"
    assert client.post("/events",json=high,headers=headers["feed"]).json()["status"]=="retry"
    with connection() as c: assert c.execute("select revision,operation from documents where company='alder' and document_id=%s",(doc,)).fetchone()=={"revision":3,"operation":"withdraw"}
def test_conflicting_revision_and_event_id(client, headers, monkeypatch):
    setup_db(monkeypatch); a=ev(); assert client.post('/events',json=a,headers=headers['feed']).status_code==200
    b=dict(a,event_id=str(uuid.uuid4()),excerpt='Payment terms: net 45 days.')
    assert client.post('/events',json=b,headers=headers['feed']).status_code==409
    c=dict(a,excerpt='Payment terms: net 60 days.')
    assert client.post('/events',json=c,headers=headers['feed']).status_code==409
def test_company_and_role_isolation(client, headers, monkeypatch):
    setup_db(monkeypatch); e=ev(); client.post('/events',json=e,headers=headers['feed'])
    assert client.post('/answers',json={"supplier":"Kite Bearings","question":"What are the payment terms?"},headers=headers['birch_ops']).json()['status']=='insufficient_evidence'
    assert client.post('/events',json=ev(),headers=headers['ops']).status_code==403
    assert client.post('/answers',json={"supplier":"Kite Bearings","question":"What are the payment terms?"},headers=headers['feed']).status_code==403
def test_concurrent_distinct_events_keep_highest_revision(client, headers, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    setup_db(monkeypatch); doc='race-'+str(uuid.uuid4())
    events=[ev(document_id=doc,revision=i,excerpt=f'Payment terms: net {i+10} days.') for i in (2,5,3,7,4,6)]
    with ThreadPoolExecutor(max_workers=6) as pool: results=list(pool.map(lambda e:client.post('/events',json=e,headers=headers['feed']),events))
    assert all(r.status_code==200 for r in results)
    with connection() as c: assert c.execute("select revision from documents where company='alder' and document_id=%s",(doc,)).fetchone()['revision']==7
