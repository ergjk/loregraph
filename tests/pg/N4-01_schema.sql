\set ON_ERROR_STOP on
-- N4-01: core data domain schema applied; basic invariants work.
DO $$
DECLARE n int;
BEGIN
  -- required schemas
  IF NOT EXISTS (SELECT 1 FROM information_schema.schemata WHERE schema_name='source') THEN RAISE EXCEPTION 'schema source missing'; END IF;
  IF NOT EXISTS (SELECT 1 FROM information_schema.schemata WHERE schema_name='evidence') THEN RAISE EXCEPTION 'schema evidence missing'; END IF;
  IF NOT EXISTS (SELECT 1 FROM information_schema.schemata WHERE schema_name='knowledge') THEN RAISE EXCEPTION 'schema knowledge missing'; END IF;
  IF NOT EXISTS (SELECT 1 FROM information_schema.schemata WHERE schema_name='narrative') THEN RAISE EXCEPTION 'schema narrative missing'; END IF;
  IF NOT EXISTS (SELECT 1 FROM information_schema.schemata WHERE schema_name='blueprint') THEN RAISE EXCEPTION 'schema blueprint missing'; END IF;
  IF NOT EXISTS (SELECT 1 FROM information_schema.schemata WHERE schema_name='governance') THEN RAISE EXCEPTION 'schema governance missing'; END IF;
  SELECT count(*) INTO n FROM information_schema.tables
   WHERE table_schema IN ('source','evidence','knowledge','narrative','blueprint','governance');
  IF n < 20 THEN RAISE EXCEPTION 'expected >=20 domain tables, got %', n; END IF;
  RAISE NOTICE 'N4-01 schemas/tables OK (%)', n;
END $$;

-- functional smoke: source -> span -> evidence -> assertion -> link -> candidate -> decision -> canonical -> reading position -> RKS
DO $$
DECLARE v_novel text := 'n1'; v_ver uuid; v_span uuid; v_ev uuid; v_ent uuid; v_event uuid;
        v_assert uuid := gen_random_uuid(); v_cand uuid; v_dec uuid; v_pos uuid;
BEGIN
  INSERT INTO source.novel(novel_id,title) VALUES (v_novel,'Test Novel') ON CONFLICT DO NOTHING;
  INSERT INTO source.source_version(novel_id, version_no, content_hash, imported_by)
  VALUES (v_novel, 1, 'hash-n4-01', 'n4-test') RETURNING version_id INTO v_ver;
  INSERT INTO source.span(version_id, start_offset, end_offset, fingerprint)
  VALUES (v_ver, 0, 10, 'fp-1') RETURNING span_id INTO v_span;
  INSERT INTO evidence.evidence(version_id, span_id, fingerprint, quote_hash, created_by)
  VALUES (v_ver, v_span, 'fp-1', 'qh-1', 'n4-test') RETURNING evidence_id INTO v_ev;
  INSERT INTO knowledge.entity(type, canonical_name) VALUES ('person','Alice') RETURNING entity_id INTO v_ent;
  INSERT INTO knowledge.event DEFAULT VALUES RETURNING event_id INTO v_event;
  INSERT INTO knowledge.assertion(subject_ref, predicate_id, object_kind, object_ref, modality, blueprint_version)
  VALUES ('entity:'||v_ent, 'knows', 'entity', 'entity:'||v_ent, 'world_fact', 'bp-default:1') RETURNING assertion_id INTO v_assert;
  INSERT INTO knowledge.evidence_assertion_link(evidence_id, assertion_id, is_primary) VALUES (v_ev, v_assert, true);
  INSERT INTO governance.candidate(kind, payload_ref, evidence_refs, run_id, blueprint_version)
  VALUES ('assertion', jsonb_build_object('assertion_id', v_assert::text), '[]'::jsonb, gen_random_uuid(), 'bp-default:1')
  RETURNING candidate_id INTO v_cand;
  INSERT INTO governance.review_decision(candidate_id, action, actor, reason)
  VALUES (v_cand,'accept','n4-test','smoke') RETURNING decision_id INTO v_dec;
  INSERT INTO governance.canonical_revision(target_kind,target_id,revision,decision_id,state)
  VALUES ('assertion', v_assert::text, 1, v_dec, 'active');
  INSERT INTO narrative.narrative_unit(nu_type, order_start, order_end, status)
  VALUES ('scene', 1, 5, 'accepted') RETURNING nu_id INTO v_pos; -- reuse variable for check below only
  INSERT INTO narrative.reading_position(version_id, order_index, span_id)
  VALUES (v_ver, 1, v_span) RETURNING position_id INTO v_pos;
  INSERT INTO narrative.rks_snapshot(position_id, proposition_key, epistemic_status, believed_value, rule_version)
  VALUES (v_pos, 'alice-knows-bob', 'BELIEVED_TRUE', '{"value":"true"}'::jsonb, 'rks-r1');
  RAISE NOTICE 'N4-01 functional smoke OK';
END $$;
SELECT 'N4-01 PASS' AS result;
