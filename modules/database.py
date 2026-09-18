import psycopg2
from pgvector.psycopg2 import register_vector
import json
import os
import streamlit as st

# NeonDB (and others) provide a single connection string
DATABASE_URL = os.getenv("DATABASE_URL")

# Fallbacks for local instances
DB_NAME = os.getenv("DB_NAME", "paperforge")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

def get_connection():
    try:
        if DATABASE_URL:
            return psycopg2.connect(DATABASE_URL)
        else:
            return psycopg2.connect(
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
                host=DB_HOST,
                port=DB_PORT
            )
    except psycopg2.OperationalError as oe:
        # If using NeonDB or a remote URL, don't try to auto-create the database.
        if DATABASE_URL:
            print(f"Failed to connect to NeonDB: {oe}")
            return None
            
        try:
            # Fallback to local postgres DB to create our local DB
            conn = psycopg2.connect(
                dbname="postgres",
                user=DB_USER,
                password=DB_PASSWORD,
                host=DB_HOST,
                port=DB_PORT
            )
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute(f"CREATE DATABASE {DB_NAME}")
            conn.close()
            # Retry connection
            return psycopg2.connect(
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
                host=DB_HOST,
                port=DB_PORT
            )
        except Exception as e:
            return None

def init_db():
    conn = get_connection()
    if not conn:
        return
    
    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS papers (
                id SERIAL PRIMARY KEY,
                filename TEXT NOT NULL,
                extraction_json JSONB
            );
        """)
        
        # We assume 768 dimensions for SPECTER2 embeddings
        cur.execute("""
            CREATE TABLE IF NOT EXISTS document_chunks (
                id SERIAL PRIMARY KEY,
                paper_id INTEGER REFERENCES papers(id),
                chunk_index INTEGER,
                content TEXT,
                embedding vector(768)
            );
        """)
    conn.commit()
    conn.close()

def save_paper(filename, extraction_json):
    conn = get_connection()
    if not conn:
        return None
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO papers (filename, extraction_json) VALUES (%s, %s) RETURNING id;",
            (filename, json.dumps(extraction_json))
        )
        paper_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return paper_id

def save_chunks(paper_id, chunks, embeddings):
    conn = get_connection()
    if not conn:
        return
    register_vector(conn)
    with conn.cursor() as cur:
        for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            cur.execute(
                "INSERT INTO document_chunks (paper_id, chunk_index, content, embedding) VALUES (%s, %s, %s, %s)",
                (paper_id, i, chunk, emb)
            )
    conn.commit()
    conn.close()

def query_similar_chunks(query_embedding, limit=5, paper_ids=None):
    conn = get_connection()
    if not conn:
        return []
    register_vector(conn)
    with conn.cursor() as cur:
        if paper_ids:
            # Filter by specific papers uploaded in this session
            cur.execute(
                "SELECT content FROM document_chunks WHERE paper_id = ANY(%s) ORDER BY embedding <-> %s::vector LIMIT %s;",
                (paper_ids, str(query_embedding), limit)
            )
        else:
            # Global search
            cur.execute(
                "SELECT content FROM document_chunks ORDER BY embedding <-> %s::vector LIMIT %s;",
                (str(query_embedding), limit)
            )
        results = [row[0] for row in cur.fetchall()]
    conn.close()
    return results
