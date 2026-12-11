-- SQLModel create_all() does not alter existing tables, run this manually once if needed.
-- Menambahkan kolom instruction pada evaluation_criteria (rubric focus/instruction).
BEGIN;

ALTER TABLE evaluation_criteria
    ADD COLUMN IF NOT EXISTS instruction TEXT;

UPDATE evaluation_criteria
SET instruction = ''
WHERE instruction IS NULL;

ALTER TABLE evaluation_criteria
    ALTER COLUMN instruction SET NOT NULL;

COMMIT;
