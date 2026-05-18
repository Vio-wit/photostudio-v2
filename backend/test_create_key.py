import sys
sys.path.insert(0, '.')
from sqlalchemy import create_engine, text
from app.config import DB_SERVER, DB_NAME, DB_USER, DB_PASSWORD

connection_string = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}'
engine = create_engine(connection_string)

with engine.connect() as conn:
    print('=== 密钥列表 ===')
    keys = conn.execute(text('SELECT id, album_id, `key`, is_active FROM album_keys')).fetchall()
    for k in keys:
        print(f'密钥: {k.id} - {k.key} (album: {k.album_id}, active: {k.is_active})')
    
    if not keys:
        print('\n=== 创建测试密钥 ===')
        conn.execute(text('INSERT INTO album_keys (album_id, created_by, `key`, allow_download, allow_selection, allow_comment, is_active) VALUES (1, 1, "TESTKEY", 1, 1, 1, 1)'))
        conn.commit()
        print('已创建测试密钥: TESTKEY')
        
        keys = conn.execute(text('SELECT id, album_id, `key`, is_active FROM album_keys')).fetchall()
        for k in keys:
            print(f'密钥: {k.id} - {k.key} (album: {k.album_id}, active: {k.is_active})')

    print('\n=== 用户分享 ===')
    shares = conn.execute(text('SELECT id, resource_type, resource_id, owner_id, shared_with_user_id FROM shares')).fetchall()
    for s in shares:
        print(f'分享: {s.id} - {s.resource_type}:{s.resource_id} (owner: {s.owner_id}, to: {s.shared_with_user_id})')