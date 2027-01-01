import sys
sys.path.insert(0, 'backend')
from app.core.db import engine
from sqlmodel import Session, text

with Session(engine) as s:
    rows = s.exec(text("""
        SELECT id, build_id, environment, status 
        FROM releasecycle 
        WHERE project_id = '77948baa-d7ec-47bf-826f-d9413b6d2e64'
        ORDER BY created_at
    """)).all()
    print("Releases for ShopFlow E-Commerce Platform:")
    for r in rows:
        print(f"  {r[1]} ({r[2]}, status={r[3]}, id={r[0]})")
