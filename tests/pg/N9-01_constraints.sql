\set ON_ERROR_STOP on
-- N9-01: data integrity constraints (dup entity/assertion/alias rejected; indexes exist).
DO $$
DECLARE dup_blocked boolean := false; a_blocked boolean := false; alias_blocked boolean := false;
BEGIN
  INSERT INTO knowledge.entity(type, canonical_name, status) VALUES ('person','唯一测试','candidate');
  BEGIN
    INSERT INTO knowledge.entity(type, canonical_name, status) VALUES ('person','唯一测试','candidate');
    RAISE EXCEPTION 'duplicate entity was allowed';
  EXCEPTION WHEN unique_violation THEN dup_blocked := true;
  END;

  INSERT INTO knowledge.assertion(subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
  VALUES ('entity:e1','knows','literal','o1','world_fact','TRUE',1,'accepted');
  BEGIN
    INSERT INTO knowledge.assertion(subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
    VALUES ('entity:e1','knows','literal','o1','world_fact','TRUE',1,'accepted');
    RAISE EXCEPTION 'duplicate accepted assertion was allowed';
  EXCEPTION WHEN unique_violation THEN a_blocked := true;
  END;

  INSERT INTO knowledge.entity(type, canonical_name, status) VALUES ('person','别名测试','candidate');
  BEGIN
    INSERT INTO knowledge.entity_alias(entity_id, alias) SELECT entity_id, '同名别名' FROM knowledge.entity WHERE canonical_name='别名测试' LIMIT 1;
    INSERT INTO knowledge.entity_alias(entity_id, alias) SELECT entity_id, '同名别名' FROM knowledge.entity WHERE canonical_name='别名测试' LIMIT 1;
    RAISE EXCEPTION 'duplicate alias allowed';
  EXCEPTION WHEN unique_violation THEN alias_blocked := true;
  END;

  IF NOT dup_blocked OR NOT a_blocked OR NOT alias_blocked THEN
    RAISE EXCEPTION 'constraint check failed dup=% assertion=% alias=%', dup_blocked, a_blocked, alias_blocked;
  END IF;
  IF to_regclass('knowledge.entity_type_name_uidx') IS NULL THEN RAISE EXCEPTION 'entity index missing'; END IF;
  IF to_regclass('knowledge.assertion_accepted_dedupe_uidx') IS NULL THEN RAISE EXCEPTION 'assertion index missing'; END IF;
  RAISE NOTICE 'N9-01 CONSTRAINTS OK';
END $$;
SELECT 'N9-01 PASS' AS result;
