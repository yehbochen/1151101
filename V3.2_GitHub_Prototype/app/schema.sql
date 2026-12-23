PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS branches (
  branch_id INTEGER PRIMARY KEY,
  branch_code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  timezone TEXT ,
  status TEXT NOT NULL,
  created_at TEXT ,
  updated_at TEXT 
);
CREATE TABLE IF NOT EXISTS rooms (
  room_id INTEGER PRIMARY KEY,
  branch_id INTEGER REFERENCES branches(branch_id) NOT NULL,
  room_type TEXT ,
  capacity INTEGER NOT NULL,
  billing_unit_min INTEGER ,
  status TEXT ,
  name TEXT NOT NULL DEFAULT '',
  version INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS membership_tiers (
  tier_id INTEGER PRIMARY KEY,
  tier_code TEXT UNIQUE,
  tier_name TEXT NOT NULL,
  min_spend_threshold INTEGER ,
  privileges_json TEXT ,
  status TEXT ,
  advance_days INTEGER NOT NULL DEFAULT 7,
  reschedule_limit INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS members (
  member_id INTEGER PRIMARY KEY,
  user_id INTEGER UNIQUE REFERENCES users(user_id) NOT NULL,
  home_branch_id INTEGER REFERENCES branches(branch_id),
  tier_id INTEGER REFERENCES membership_tiers(tier_id) NOT NULL,
  kyc_blue_badge INTEGER ,
  privacy_consent_at TEXT ,
  status TEXT ,
  display_name TEXT NOT NULL DEFAULT '',
  leaderboard_opt_in INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS membership_history (
  history_id INTEGER PRIMARY KEY,
  member_id INTEGER REFERENCES members(member_id) NOT NULL,
  old_tier_id INTEGER REFERENCES membership_tiers(tier_id),
  new_tier_id INTEGER REFERENCES membership_tiers(tier_id) NOT NULL,
  change_reason TEXT ,
  changed_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS staff (
  staff_id INTEGER PRIMARY KEY,
  user_id INTEGER UNIQUE REFERENCES users(user_id) NOT NULL,
  branch_id INTEGER REFERENCES branches(branch_id) NOT NULL,
  role_category TEXT NOT NULL,
  org_rank_level INTEGER NOT NULL,
  biometric_blue_badge INTEGER ,
  service_boundary_note TEXT ,
  status TEXT ,
  display_name TEXT NOT NULL DEFAULT '',
  current_branch_id INTEGER REFERENCES branches(branch_id),
  availability TEXT NOT NULL DEFAULT 'available',
  demo_hourly_minor INTEGER NOT NULL DEFAULT 35000
);
CREATE TABLE IF NOT EXISTS skills (
  skill_id INTEGER PRIMARY KEY,
  skill_code TEXT UNIQUE,
  category TEXT NOT NULL,
  requires_cert INTEGER ,
  status TEXT 
);
CREATE TABLE IF NOT EXISTS staff_skills (
  staff_skill_id INTEGER PRIMARY KEY,
  staff_id INTEGER REFERENCES staff(staff_id) NOT NULL,
  skill_id INTEGER REFERENCES skills(skill_id) NOT NULL,
  cert_number TEXT ,
  expires_at TEXT ,
  verified_status TEXT ,
  UNIQUE(staff_id,skill_id)
);
CREATE TABLE IF NOT EXISTS staff_state_transitions (
  transition_id INTEGER PRIMARY KEY,
  staff_id INTEGER REFERENCES staff(staff_id) NOT NULL,
  from_state TEXT ,
  to_state TEXT ,
  unit_minutes INTEGER ,
  lsa_check_snapshot TEXT NOT NULL,
  transitioned_at TEXT NOT NULL,
  service_record_id INTEGER REFERENCES service_records(record_id)
);
CREATE TABLE IF NOT EXISTS users (
  user_id INTEGER PRIMARY KEY,
  username TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  phone_e164 TEXT ,
  line_user_id TEXT ,
  is_locked INTEGER ,
  last_login_at TEXT 
);
CREATE TABLE IF NOT EXISTS roles (
  role_id INTEGER PRIMARY KEY,
  role_code TEXT UNIQUE NOT NULL,
  role_name TEXT NOT NULL,
  description TEXT 
);
CREATE TABLE IF NOT EXISTS permissions (
  perm_id INTEGER PRIMARY KEY,
  resource TEXT NOT NULL,
  action TEXT ,
  scope_policy TEXT 
);
CREATE TABLE IF NOT EXISTS user_roles (
  user_role_id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users(user_id) NOT NULL,
  role_id INTEGER REFERENCES roles(role_id) NOT NULL,
  branch_scope_id INTEGER REFERENCES branches(branch_id),
  UNIQUE(user_id,role_id,branch_scope_id)
);
CREATE TABLE IF NOT EXISTS role_permissions (
  role_perm_id INTEGER PRIMARY KEY,
  role_id INTEGER REFERENCES roles(role_id) NOT NULL,
  perm_id INTEGER REFERENCES permissions(perm_id) NOT NULL,
  UNIQUE(role_id,perm_id)
);
CREATE TABLE IF NOT EXISTS biometric_security_logs (
  bio_log_id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users(user_id) NOT NULL,
  staff_id INTEGER REFERENCES staff(staff_id),
  branch_id INTEGER REFERENCES branches(branch_id) NOT NULL,
  consecutive_failures INTEGER NOT NULL,
  verify_outcome TEXT ,
  sms_dispatched_at TEXT ,
  line_dispatched_at TEXT ,
  supervisor_user_id INTEGER REFERENCES users(user_id)
);
CREATE TABLE IF NOT EXISTS shifts (
  shift_id INTEGER PRIMARY KEY,
  staff_id INTEGER REFERENCES staff(staff_id) NOT NULL,
  branch_id INTEGER REFERENCES branches(branch_id) NOT NULL,
  shift_start TEXT NOT NULL,
  shift_end TEXT NOT NULL,
  scheduled_break_min INTEGER ,
  rest_since_last_shift_hr REAL ,
  night_work_compliant INTEGER NOT NULL,
  status TEXT 
);
CREATE TABLE IF NOT EXISTS bookings (
  booking_id INTEGER PRIMARY KEY,
  member_id INTEGER REFERENCES members(member_id) NOT NULL,
  branch_id INTEGER REFERENCES branches(branch_id) NOT NULL,
  room_id INTEGER REFERENCES rooms(room_id) NOT NULL,
  start_at TEXT NOT NULL,
  end_at TEXT NOT NULL,
  idempotency_key TEXT UNIQUE NOT NULL,
  status TEXT ,
  booking_no TEXT UNIQUE,
  booking_kind TEXT,
  policy_id INTEGER REFERENCES deposit_policies(id),
  version INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS booking_assignments (
  assign_id INTEGER PRIMARY KEY,
  booking_id INTEGER REFERENCES bookings(booking_id) NOT NULL,
  staff_id INTEGER REFERENCES staff(staff_id) NOT NULL,
  rotation_queue_pos INTEGER ,
  staff_consent INTEGER NOT NULL,
  override_reason TEXT ,
  status TEXT NOT NULL DEFAULT 'requested',
  requested_job TEXT REFERENCES job_catalog(code)
);
CREATE TABLE IF NOT EXISTS service_records (
  record_id INTEGER PRIMARY KEY,
  booking_id INTEGER REFERENCES bookings(booking_id) NOT NULL,
  staff_id INTEGER REFERENCES staff(staff_id) NOT NULL,
  member_id INTEGER REFERENCES members(member_id) NOT NULL,
  unit_duration_min INTEGER ,
  actual_start TEXT ,
  actual_end TEXT ,
  billed_units INTEGER NOT NULL,
  status TEXT 
);
CREATE TABLE IF NOT EXISTS vip_escort_gps_logs (
  gps_log_id INTEGER PRIMARY KEY,
  record_id INTEGER REFERENCES service_records(record_id) NOT NULL,
  staff_id INTEGER REFERENCES staff(staff_id) NOT NULL,
  latitude REAL ,
  longitude REAL ,
  ping_interval_sec INTEGER ,
  silence_elapsed_min INTEGER ,
  alert_triggered_15m INTEGER ,
  recorded_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
  order_id INTEGER PRIMARY KEY,
  order_no TEXT UNIQUE NOT NULL,
  member_id INTEGER REFERENCES members(member_id) NOT NULL,
  branch_id INTEGER REFERENCES branches(branch_id) NOT NULL,
  channel_type TEXT ,
  gross_amount INTEGER NOT NULL,
  idempotency_key TEXT UNIQUE,
  status TEXT 
);
CREATE TABLE IF NOT EXISTS order_items (
  item_id INTEGER PRIMARY KEY,
  order_id INTEGER REFERENCES orders(order_id) NOT NULL,
  service_record_id INTEGER REFERENCES service_records(record_id),
  item_category TEXT NOT NULL,
  quantity INTEGER NOT NULL,
  unit_price INTEGER NOT NULL,
  subtotal INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS payments (
  payment_id INTEGER PRIMARY KEY,
  order_id INTEGER REFERENCES orders(order_id) NOT NULL,
  parent_payment_id INTEGER REFERENCES payments(payment_id),
  gateway_tx_id TEXT UNIQUE NOT NULL,
  tx_type TEXT ,
  amount INTEGER NOT NULL,
  gateway_fee INTEGER NOT NULL,
  status TEXT ,
  method TEXT,
  currency TEXT NOT NULL DEFAULT 'TWD',
  is_simulated INTEGER NOT NULL DEFAULT 1,
  created_at TEXT,
  idempotency_key TEXT UNIQUE
);
CREATE TABLE IF NOT EXISTS tips (
  tip_id INTEGER PRIMARY KEY,
  member_id INTEGER REFERENCES members(member_id) NOT NULL,
  staff_id INTEGER REFERENCES staff(staff_id),
  payment_id INTEGER REFERENCES payments(payment_id) NOT NULL,
  gross_tip INTEGER NOT NULL,
  gateway_fee INTEGER NOT NULL,
  settlement_status TEXT ,
  order_id INTEGER REFERENCES orders(order_id),
  recipient_kind TEXT,
  receipt_mode TEXT,
  company_minor INTEGER NOT NULL DEFAULT 0,
  employee_minor INTEGER NOT NULL DEFAULT 0,
  policy_id INTEGER REFERENCES tip_policies(id)
);
CREATE TABLE IF NOT EXISTS revenue_settlement_splits (
  split_id INTEGER PRIMARY KEY,
  order_id INTEGER REFERENCES orders(order_id) NOT NULL,
  payment_id INTEGER REFERENCES payments(payment_id) NOT NULL,
  split_model TEXT ,
  reserve_5pct_amount INTEGER ,
  reserve_release_at TEXT ,
  allocation_json TEXT NOT NULL,
  dispute_status TEXT ,
  branch_id INTEGER REFERENCES branches(branch_id)
);
CREATE TABLE IF NOT EXISTS audit_logs (
  audit_id INTEGER PRIMARY KEY,
  actor_user_id INTEGER REFERENCES users(user_id) NOT NULL,
  branch_id INTEGER REFERENCES branches(branch_id),
  action_code TEXT NOT NULL,
  target_table TEXT ,
  target_pk TEXT ,
  diff_payload_json TEXT ,
  ip_address TEXT ,
  device_fingerprint TEXT ,
  created_at TEXT NOT NULL,
  request_id TEXT
);
CREATE TABLE IF NOT EXISTS job_catalog (code TEXT PRIMARY KEY, source_name TEXT NOT NULL, display_name TEXT NOT NULL, duty TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS staff_jobs (staff_id INTEGER REFERENCES staff(staff_id), job_code TEXT REFERENCES job_catalog(code), qualified INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(staff_id,job_code));
CREATE TABLE IF NOT EXISTS assets (id INTEGER PRIMARY KEY, branch_id INTEGER REFERENCES branches(branch_id) NOT NULL, room_id INTEGER REFERENCES rooms(room_id), asset_code TEXT UNIQUE NOT NULL, name TEXT NOT NULL, model TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('standby','in_use','fault','repairing','inspection')), version INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS maintenance_tickets (id INTEGER PRIMARY KEY, asset_id INTEGER REFERENCES assets(id) NOT NULL, reporter_user_id INTEGER REFERENCES users(user_id), assignee_id INTEGER REFERENCES staff(staff_id), inspector_user_id INTEGER REFERENCES users(user_id), issue TEXT NOT NULL, resolution TEXT, status TEXT NOT NULL CHECK(status IN ('open','assigned','repairing','inspection','closed')), created_at TEXT NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS one_open_maintenance ON maintenance_tickets(asset_id) WHERE status!='closed';
CREATE TABLE IF NOT EXISTS support_requests (id INTEGER PRIMARY KEY, staff_id INTEGER REFERENCES staff(staff_id), from_branch INTEGER REFERENCES branches(branch_id), to_branch INTEGER REFERENCES branches(branch_id), start_at TEXT NOT NULL,end_at TEXT NOT NULL, reason TEXT NOT NULL, status TEXT NOT NULL, consent INTEGER NOT NULL DEFAULT 0, approved_by INTEGER REFERENCES users(user_id));
CREATE TABLE IF NOT EXISTS deposit_policies (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, version TEXT NOT NULL, amount_minor INTEGER NOT NULL CHECK(amount_minor>=0), advance_days INTEGER NOT NULL, cancel_cutoff_hours INTEGER NOT NULL, active INTEGER NOT NULL, UNIQUE(kind,version));
CREATE TABLE IF NOT EXISTS booking_deposits (id INTEGER PRIMARY KEY,booking_id INTEGER REFERENCES bookings(booking_id) UNIQUE NOT NULL, payment_id INTEGER REFERENCES payments(payment_id), policy_id INTEGER REFERENCES deposit_policies(id), amount_minor INTEGER NOT NULL, status TEXT NOT NULL, reversed_payment_id INTEGER REFERENCES payments(payment_id));
CREATE TABLE IF NOT EXISTS tip_policies (id INTEGER PRIMARY KEY,version TEXT UNIQUE NOT NULL,employee_bps INTEGER NOT NULL CHECK(employee_bps BETWEEN 0 AND 10000),active INTEGER NOT NULL, approved INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS ledger_entries (id INTEGER PRIMARY KEY,payment_id INTEGER REFERENCES payments(payment_id) NOT NULL,account TEXT NOT NULL,amount_minor INTEGER NOT NULL,branch_id INTEGER REFERENCES branches(branch_id) NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS refund_requests (id INTEGER PRIMARY KEY,payment_id INTEGER REFERENCES payments(payment_id) NOT NULL, requested_by INTEGER REFERENCES users(user_id), approved_by INTEGER REFERENCES users(user_id),reason TEXT NOT NULL,status TEXT NOT NULL,reverse_payment_id INTEGER REFERENCES payments(payment_id),CHECK(approved_by IS NULL OR approved_by!=requested_by));
CREATE UNIQUE INDEX IF NOT EXISTS refund_one ON refund_requests(payment_id) WHERE status IN ('pending','approved');
CREATE TABLE IF NOT EXISTS risk_cases (id INTEGER PRIMARY KEY,branch_id INTEGER REFERENCES branches(branch_id), category TEXT NOT NULL,severity TEXT NOT NULL,description TEXT NOT NULL,status TEXT NOT NULL,source_ref TEXT,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS outbox_events (id INTEGER PRIMARY KEY,branch_id INTEGER REFERENCES branches(branch_id),event_type TEXT NOT NULL,entity_id INTEGER NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS budget_categories (code TEXT PRIMARY KEY,name TEXT NOT NULL,bps INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS demo_sessions (token_hash TEXT PRIMARY KEY,user_id INTEGER REFERENCES users(user_id) NOT NULL,expires_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS idempotency_records (user_id INTEGER REFERENCES users(user_id),key TEXT,body_hash TEXT NOT NULL,response_json TEXT NOT NULL,PRIMARY KEY(user_id,key));
CREATE TABLE IF NOT EXISTS expense_records (id INTEGER PRIMARY KEY,branch_id INTEGER REFERENCES branches(branch_id),category TEXT REFERENCES budget_categories(code),amount_minor INTEGER CHECK(amount_minor>=0),evidence_ref TEXT,status TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS policy_approvals (id INTEGER PRIMARY KEY,policy_type TEXT,policy_version TEXT,approved_by INTEGER REFERENCES users(user_id),status TEXT,created_at TEXT);
CREATE INDEX IF NOT EXISTS booking_window ON bookings(room_id,start_at,end_at,status);
CREATE INDEX IF NOT EXISTS tip_member ON tips(member_id,payment_id);
CREATE INDEX IF NOT EXISTS tip_staff ON tips(staff_id,payment_id);
CREATE INDEX IF NOT EXISTS events_branch ON outbox_events(branch_id,id);
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_logs BEGIN SELECT RAISE(ABORT,'immutable audit'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_logs BEGIN SELECT RAISE(ABORT,'immutable audit'); END;
CREATE TRIGGER IF NOT EXISTS ledger_no_delete BEFORE DELETE ON ledger_entries BEGIN SELECT RAISE(ABORT,'immutable ledger'); END;
CREATE TRIGGER IF NOT EXISTS ledger_no_update BEFORE UPDATE ON ledger_entries BEGIN SELECT RAISE(ABORT,'immutable ledger'); END;
