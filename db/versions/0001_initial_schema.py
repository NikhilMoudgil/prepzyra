"""initial schema"""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.execute("""
    CREATE TABLE users (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      name TEXT NOT NULL,
      email TEXT NOT NULL UNIQUE,
      password_hash TEXT,
      google_sub TEXT UNIQUE,
      college TEXT,
      branch TEXT,
      semester SMALLINT CHECK (semester BETWEEN 1 AND 12),
      created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """)

    op.execute("""
    CREATE TABLE subjects (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      name TEXT NOT NULL CHECK (char_length(name) BETWEEN 1 AND 100),
      created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
      UNIQUE (user_id, name)
    )
    """)

    op.execute("""
    CREATE TABLE documents (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      subject_id UUID NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
      file_name TEXT NOT NULL,
      file_type TEXT NOT NULL,
      storage_path TEXT NOT NULL,
      document_type TEXT NOT NULL DEFAULT 'notes'
        CHECK (document_type IN ('notes', 'pyq')),
      status TEXT NOT NULL DEFAULT 'queued'
        CHECK (status IN ('queued', 'processing', 'ready', 'failed')),
      page_count INT,
      error_message TEXT,
      uploaded_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """)

    op.execute("""
    CREATE TABLE document_chunks (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
      chunk_index INT NOT NULL,
      page_start INT,
      page_end INT,
      line_start INT,
      line_end INT,
      content TEXT NOT NULL,
      embedding vector(384) NOT NULL,
      UNIQUE (document_id, chunk_index)
    )
    """)

    op.execute("""
    CREATE INDEX document_chunks_embedding_hnsw
      ON document_chunks USING hnsw (embedding vector_cosine_ops)
    """)

    op.execute("""
    CREATE TABLE questions (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      subject_id UUID NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
      question TEXT NOT NULL CHECK (char_length(question) BETWEEN 1 AND 1000),
      answer_format TEXT NOT NULL CHECK (answer_format IN ('brief', 'detailed')),
      status TEXT NOT NULL CHECK (status IN ('answered', 'not_found')),
      answer TEXT,
      citations JSONB NOT NULL DEFAULT '[]',
      created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """)


def downgrade():
    op.execute("DROP TABLE IF EXISTS questions, document_chunks, documents, subjects, users CASCADE")