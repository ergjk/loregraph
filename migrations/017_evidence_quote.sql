-- LoreGraph Next - M5: evidence quote validation (017).
-- Additive, idempotent; requires 001-016. Local isolated cluster only.
BEGIN;

-- A quote is valid only when it is the exact stored slice and its hash matches.
-- Missing full text keeps the quote pending; it is never silently accepted.
CREATE OR REPLACE FUNCTION contract.evidence_validation_status(
  p_version uuid,
  p_start integer,
  p_end integer,
  p_quote text,
  p_hash text
) RETURNS text LANGUAGE plpgsql STABLE AS $$
DECLARE
  v_content text;
  v_slice text;
BEGIN
  IF p_quote IS NULL OR p_quote = '' THEN
    RETURN 'pending';
  END IF;
  SELECT content INTO v_content
    FROM source.source_version WHERE version_id = p_version;
  IF v_content IS NULL THEN
    RETURN 'pending';
  END IF;
  IF p_start < 0 OR p_end <= p_start OR p_end > length(v_content) THEN
    RETURN 'invalid';
  END IF;
  v_slice := substr(v_content, p_start + 1, p_end - p_start);
  IF p_hash IS NULL
     OR lower(p_hash) <> 'sha256:' || encode(sha256(convert_to(v_slice, 'UTF8')), 'hex') THEN
    RETURN 'invalid';
  END IF;
  RETURN 'valid';
END $$;

CREATE OR REPLACE FUNCTION evidence.validate_quote()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
  s source.span%ROWTYPE;
  v_status text;
BEGIN
  SELECT * INTO s FROM source.span WHERE span_id = NEW.span_id;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'evidence span % not found', NEW.span_id;
  END IF;
  IF s.version_id <> NEW.version_id THEN
    RAISE EXCEPTION 'evidence version % does not match span version %',
      NEW.version_id, s.version_id;
  END IF;

  IF NEW.quote IS NULL OR NEW.quote = '' THEN
    NEW.validation_status := 'pending';
    NEW.validated_at := NULL;
    RETURN NEW;
  END IF;

  v_status := contract.evidence_validation_status(
    NEW.version_id, s.start_offset, s.end_offset, NEW.quote, NEW.quote_hash);

  IF v_status = 'invalid' THEN
    RAISE EXCEPTION 'evidence quote/hash does not match source slice (version=%, span=%, quote=%)',
      NEW.version_id, NEW.span_id, left(NEW.quote, 40);
  END IF;
  IF v_status = 'valid' THEN
    NEW.validation_status := 'valid';
    NEW.validated_at := now();
  ELSE
    NEW.validation_status := 'pending';
    NEW.validated_at := NULL;
  END IF;
  RETURN NEW;
END $$;

DROP TRIGGER IF EXISTS evidence_validate_quote ON evidence.evidence;
CREATE TRIGGER evidence_validate_quote
BEFORE INSERT OR UPDATE OF quote, quote_hash, span_id, version_id
ON evidence.evidence
FOR EACH ROW EXECUTE FUNCTION evidence.validate_quote();

COMMIT;
