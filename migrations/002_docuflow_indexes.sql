-- DocuFlow AI PostgreSQL 17 / Supabase indexes
CREATE INDEX IF NOT EXISTS idx_df_clauses_doc_id ON df_clauses (document_id);
CREATE INDEX IF NOT EXISTS idx_df_reviews_doc_id ON df_reviews (document_id);
CREATE INDEX IF NOT EXISTS idx_df_comments_doc_id ON df_comments (document_id);
CREATE INDEX IF NOT EXISTS idx_df_documents_status ON df_documents (status);
