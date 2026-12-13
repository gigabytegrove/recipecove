"""Revocable first-party sessions with rotating refresh credentials and short access proofs.

Only hashes of user credentials are stored. The database-local HMAC key permits
idempotent renewal during a bounded retry window, without storing bearer secrets.
Integration and KitchenOwl credentials do not use this module.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import time
import uuid

IDLE=180*86400
ACCESS=15*60
GRACE=120


class InvalidSession(Exception):
    pass


class RefreshRequired(Exception):
    pass


def initialize(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS persistent_session_keys (
        id INTEGER PRIMARY KEY CHECK(id=1), secret BLOB NOT NULL
    );
    CREATE TABLE IF NOT EXISTS persistent_sessions (
        id TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        legacy_hash TEXT NOT NULL UNIQUE, refresh_hash TEXT NOT NULL,
        previous_refresh_hash TEXT, previous_refresh_until REAL,
        access_hash TEXT NOT NULL UNIQUE, access_expires REAL NOT NULL,
        previous_access_hash TEXT, previous_access_expires REAL,
        idle_expires REAL NOT NULL, created_at REAL NOT NULL,
        revoked INTEGER NOT NULL DEFAULT 0
    );
    CREATE INDEX IF NOT EXISTS persistent_sessions_user ON persistent_sessions(user_id);
    CREATE INDEX IF NOT EXISTS persistent_sessions_refresh ON persistent_sessions(refresh_hash);
    CREATE TRIGGER IF NOT EXISTS revoke_persistent_user_sessions
        AFTER UPDATE OF digest,enabled ON users
        WHEN NEW.digest IS NOT OLD.digest OR NEW.enabled IS NOT OLD.enabled
        BEGIN UPDATE persistent_sessions SET revoked=1 WHERE user_id=OLD.id; END;
    """)
    db.execute("INSERT OR IGNORE INTO persistent_session_keys(id,secret) VALUES(1,?)",(secrets.token_bytes(32),))


def digest(raw:str)->str:
    return hashlib.sha256(raw.encode()).hexdigest()


def session_id(raw:str,prefix:str)->str:
    parts=raw.split(".")
    if len(parts)!=3 or parts[0]!=prefix or len(parts[2])!=43:
        raise InvalidSession()
    try:
        if str(uuid.UUID(parts[1]))!=parts[1]:raise InvalidSession()
    except ValueError:raise InvalidSession()
    return parts[1]


def _proof(db,label:str,raw:str)->str:
    key=db.execute("SELECT secret FROM persistent_session_keys WHERE id=1").fetchone()[0]
    material=("recipecove/session/v1/"+label+"\0"+raw).encode()
    return base64.urlsafe_b64encode(hmac.new(key,material,hashlib.sha256).digest()).decode().rstrip("=")


def _access(db,refresh:str,sid:str)->str:
    return "rca."+sid+"."+_proof(db,"access",refresh)


def _next(db,refresh:str,sid:str)->str:
    return "rcr."+sid+"."+_proof(db,"rotate",refresh)


def _row(db,sid):
    return db.execute("SELECT * FROM persistent_sessions WHERE id=?",(sid,)).fetchone()


def issue(db,raw:str):
    now=time.time()
    if raw.startswith("rcr."):
        sid=session_id(raw,"rcr")
        row=_row(db,sid)
        refresh=raw
    else:
        legacy=digest(raw)
        row=db.execute("SELECT * FROM persistent_sessions WHERE legacy_hash=?",(legacy,)).fetchone()
        if row is None:
            old=db.execute("""SELECT s.user_id FROM sessions s JOIN users u ON u.id=s.user_id
                WHERE s.token_hash=? AND s.expires>? AND u.enabled=1""",(legacy,now)).fetchone()
            if old is None:raise InvalidSession()
            sid=str(uuid.uuid4())
            refresh="rcr."+sid+"."+_proof(db,"migration",raw)
            access=_access(db,refresh,sid)
            db.execute("""INSERT INTO persistent_sessions
                (id,user_id,legacy_hash,refresh_hash,access_hash,access_expires,idle_expires,created_at)
                VALUES(?,?,?,?,?,?,?,?)""",
                (sid,old["user_id"],legacy,digest(refresh),digest(access),now+ACCESS,now+IDLE,now))
            db.execute("DELETE FROM sessions WHERE token_hash=?",(legacy,))
            row=_row(db,sid)
        else:
            if now>row["created_at"]+GRACE:raise InvalidSession()
            sid=row["id"]
            refresh="rcr."+sid+"."+_proof(db,"migration",raw)
    if row is None or row["revoked"] or row["idle_expires"]<=now:
        raise InvalidSession()
    if not db.execute("SELECT 1 FROM users WHERE id=? AND enabled=1",(row["user_id"],)).fetchone():
        raise InvalidSession()
    hashed=digest(refresh)
    if not hmac.compare_digest(hashed,row["refresh_hash"]):
        if not row["previous_refresh_hash"] or not hmac.compare_digest(hashed,row["previous_refresh_hash"]):
            raise InvalidSession()
        if row["previous_refresh_until"] is None or now>row["previous_refresh_until"]:
            db.execute("UPDATE persistent_sessions SET revoked=1 WHERE id=?",(sid,))
            db.commit()
            raise InvalidSession()
        refresh=_next(db,refresh,sid)
        if not hmac.compare_digest(digest(refresh),row["refresh_hash"]):raise InvalidSession()
    elif row["access_expires"]<=now+60:
        refresh=_next(db,refresh,sid)
        access=_access(db,refresh,sid)
        db.execute("""UPDATE persistent_sessions SET
            previous_refresh_hash=refresh_hash,previous_refresh_until=?,
            previous_access_hash=access_hash,previous_access_expires=access_expires,
            refresh_hash=?,access_hash=?,access_expires=?,idle_expires=? WHERE id=?""",
            (now+GRACE,digest(refresh),digest(access),now+ACCESS,now+IDLE,sid))
        row=_row(db,sid)
    access=_access(db,refresh,sid)
    if not hmac.compare_digest(digest(access),row["access_hash"]):raise InvalidSession()
    return row,access,refresh


def access_user(db,raw:str)->int:
    sid=session_id(raw,"rca")
    row=_row(db,sid)
    now=time.time()
    if row is None or row["revoked"] or row["idle_expires"]<=now:
        raise InvalidSession()
    hashed=digest(raw)
    if hmac.compare_digest(hashed,row["access_hash"]) and row["access_expires"]>now:
        return row["user_id"]
    if row["previous_access_hash"] and hmac.compare_digest(hashed,row["previous_access_hash"]) and (row["previous_access_expires"] or 0)>now:
        return row["user_id"]
    raise RefreshRequired()


def revoke(db,raw:str):
    hashed=digest(raw)
    now=time.time()
    db.execute("DELETE FROM sessions WHERE token_hash=?",(hashed,))
    db.execute("""UPDATE persistent_sessions SET revoked=1 WHERE legacy_hash=? OR refresh_hash=?
        OR (previous_refresh_hash=? AND previous_refresh_until>?)
        OR (access_hash=? AND access_expires>?)
        OR (previous_access_hash=? AND previous_access_expires>?)""",
        (hashed,hashed,hashed,now,hashed,now,hashed,now))
