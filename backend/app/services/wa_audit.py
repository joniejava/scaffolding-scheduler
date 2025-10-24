# app/services/wa_audit.py
import json, datetime, psycopg  # or use your existing DB session helper

def wa_audit_insert(conn_str: str, *, to_msisdn: str, template: str, payload: dict,
                    result: dict | None = None, job_id: int | None = None, phase_id: int | None = None):
    with psycopg.connect(conn_str) as conn, conn.cursor() as cur:
        cur.execute("""
            INSERT INTO outbound_messages (channel,to_msisdn,template_name,payload,result,job_id,phase_id)
            VALUES ('WHATSAPP', %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (to_msisdn, template, json.dumps(payload), json.dumps(result or {}), job_id, phase_id))
        oid = cur.fetchone()[0]
        conn.commit()
        return oid

