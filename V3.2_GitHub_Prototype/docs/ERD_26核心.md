# V3.2 26 核心 ERD 與 17 延伸表

以執行 schema.sql 的實際 FK 反向列出所有連線，PK 符合原規格。每張核心表一張實體關係圖；實際引用 NULL、唯一與非空從 SQL read-back 查詢。來源沒有明確欄位定義者列新增，不假定已完成真實資料遷移。

## 全域 ERD（43表）
```mermaid
erDiagram
  assets
  rooms ||--o{ assets : "room_id"
  branches ||--o{ assets : "branch_id"
  audit_logs
  branches ||--o{ audit_logs : "branch_id"
  users ||--o{ audit_logs : "actor_user_id"
  biometric_security_logs
  users ||--o{ biometric_security_logs : "supervisor_user_id"
  branches ||--o{ biometric_security_logs : "branch_id"
  staff ||--o{ biometric_security_logs : "staff_id"
  users ||--o{ biometric_security_logs : "user_id"
  booking_assignments
  job_catalog ||--o{ booking_assignments : "requested_job"
  staff ||--o{ booking_assignments : "staff_id"
  bookings ||--o{ booking_assignments : "booking_id"
  booking_deposits
  payments ||--o{ booking_deposits : "reversed_payment_id"
  deposit_policies ||--o{ booking_deposits : "policy_id"
  payments ||--o{ booking_deposits : "payment_id"
  bookings ||--o{ booking_deposits : "booking_id"
  bookings
  deposit_policies ||--o{ bookings : "policy_id"
  rooms ||--o{ bookings : "room_id"
  branches ||--o{ bookings : "branch_id"
  members ||--o{ bookings : "member_id"
  branches
  budget_categories
  demo_sessions
  users ||--o{ demo_sessions : "user_id"
  deposit_policies
  expense_records
  budget_categories ||--o{ expense_records : "category"
  branches ||--o{ expense_records : "branch_id"
  idempotency_records
  users ||--o{ idempotency_records : "user_id"
  job_catalog
  ledger_entries
  branches ||--o{ ledger_entries : "branch_id"
  payments ||--o{ ledger_entries : "payment_id"
  maintenance_tickets
  users ||--o{ maintenance_tickets : "inspector_user_id"
  staff ||--o{ maintenance_tickets : "assignee_id"
  users ||--o{ maintenance_tickets : "reporter_user_id"
  assets ||--o{ maintenance_tickets : "asset_id"
  members
  membership_tiers ||--o{ members : "tier_id"
  branches ||--o{ members : "home_branch_id"
  users ||--o{ members : "user_id"
  membership_history
  membership_tiers ||--o{ membership_history : "new_tier_id"
  membership_tiers ||--o{ membership_history : "old_tier_id"
  members ||--o{ membership_history : "member_id"
  membership_tiers
  order_items
  service_records ||--o{ order_items : "service_record_id"
  orders ||--o{ order_items : "order_id"
  orders
  branches ||--o{ orders : "branch_id"
  members ||--o{ orders : "member_id"
  outbox_events
  branches ||--o{ outbox_events : "branch_id"
  payments
  payments ||--o{ payments : "parent_payment_id"
  orders ||--o{ payments : "order_id"
  permissions
  policy_approvals
  users ||--o{ policy_approvals : "approved_by"
  refund_requests
  payments ||--o{ refund_requests : "reverse_payment_id"
  users ||--o{ refund_requests : "approved_by"
  users ||--o{ refund_requests : "requested_by"
  payments ||--o{ refund_requests : "payment_id"
  revenue_settlement_splits
  branches ||--o{ revenue_settlement_splits : "branch_id"
  payments ||--o{ revenue_settlement_splits : "payment_id"
  orders ||--o{ revenue_settlement_splits : "order_id"
  risk_cases
  branches ||--o{ risk_cases : "branch_id"
  role_permissions
  permissions ||--o{ role_permissions : "perm_id"
  roles ||--o{ role_permissions : "role_id"
  roles
  rooms
  branches ||--o{ rooms : "branch_id"
  service_records
  members ||--o{ service_records : "member_id"
  staff ||--o{ service_records : "staff_id"
  bookings ||--o{ service_records : "booking_id"
  shifts
  branches ||--o{ shifts : "branch_id"
  staff ||--o{ shifts : "staff_id"
  skills
  staff
  branches ||--o{ staff : "current_branch_id"
  branches ||--o{ staff : "branch_id"
  users ||--o{ staff : "user_id"
  staff_jobs
  job_catalog ||--o{ staff_jobs : "job_code"
  staff ||--o{ staff_jobs : "staff_id"
  staff_skills
  skills ||--o{ staff_skills : "skill_id"
  staff ||--o{ staff_skills : "staff_id"
  staff_state_transitions
  service_records ||--o{ staff_state_transitions : "service_record_id"
  staff ||--o{ staff_state_transitions : "staff_id"
  support_requests
  users ||--o{ support_requests : "approved_by"
  branches ||--o{ support_requests : "to_branch"
  branches ||--o{ support_requests : "from_branch"
  staff ||--o{ support_requests : "staff_id"
  tip_policies
  tips
  tip_policies ||--o{ tips : "policy_id"
  orders ||--o{ tips : "order_id"
  payments ||--o{ tips : "payment_id"
  staff ||--o{ tips : "staff_id"
  members ||--o{ tips : "member_id"
  user_roles
  branches ||--o{ user_roles : "branch_scope_id"
  roles ||--o{ user_roles : "role_id"
  users ||--o{ user_roles : "user_id"
  users
  vip_escort_gps_logs
  staff ||--o{ vip_escort_gps_logs : "staff_id"
  service_records ||--o{ vip_escort_gps_logs : "record_id"
```

## 01. branches — 分館主檔

來源規則（歷史依據）：不可隨意物理刪除；停用分館時須先結清未完成預約與準備金帳務。

```mermaid
erDiagram
  branches {
    integer branch_id PK
    text branch_code
    text name
    text timezone
    text status
    text created_at
    text updated_at
  }
  branches ||--o{ assets : "branch_id"
  branches ||--o{ audit_logs : "branch_id"
  branches ||--o{ biometric_security_logs : "branch_id"
  branches ||--o{ bookings : "branch_id"
  branches ||--o{ expense_records : "branch_id"
  branches ||--o{ ledger_entries : "branch_id"
  branches ||--o{ members : "home_branch_id"
  branches ||--o{ orders : "branch_id"
  branches ||--o{ outbox_events : "branch_id"
  branches ||--o{ revenue_settlement_splits : "branch_id"
  branches ||--o{ risk_cases : "branch_id"
  branches ||--o{ rooms : "branch_id"
  branches ||--o{ shifts : "branch_id"
  branches ||--o{ staff : "current_branch_id"
  branches ||--o{ staff : "branch_id"
  branches ||--o{ support_requests : "to_branch"
  branches ||--o{ support_requests : "from_branch"
  branches ||--o{ user_roles : "branch_scope_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|branch_id (UUID/INT, PK, NOT NULL)|branches.branch_id|INTEGER|保留；以 SQLite 相容型別實作|
|branch_code (VARCHAR(20), UNIQUE, NOT NULL)|branches.branch_code|TEXT|保留；以 SQLite 相容型別實作|
|name (VARCHAR(100), NOT NULL)|branches.name|TEXT|保留；以 SQLite 相容型別實作|
|timezone (VARCHAR(40), DEFAULT 'Asia/Taipei')|branches.timezone|TEXT|保留；以 SQLite 相容型別實作|
|status (ENUM: active/inactive, NOT NULL)|branches.status|TEXT|保留；以 SQLite 相容型別實作|
|created_at / updated_at (TIMESTAMP)|branches.created_at|TEXT|保留；以 SQLite 相容型別實作|
|created_at / updated_at (TIMESTAMP)|branches.updated_at|TEXT|保留；以 SQLite 相容型別實作|

## 02. rooms — 包廂與場地主檔

來源規則（歷史依據）：包廂支援 15 分鐘一節計費；轉場清消狀態期間禁止重複預約。

```mermaid
erDiagram
  rooms {
    integer room_id PK
    integer branch_id
    text room_type
    integer capacity
    integer billing_unit_min
    text status
    text name
    integer version
  }
  rooms ||--o{ assets : "room_id"
  rooms ||--o{ bookings : "room_id"
  branches ||--o{ rooms : "branch_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|room_id (INT, PK, NOT NULL)|rooms.room_id|INTEGER|保留；以 SQLite 相容型別實作|
|branch_id (INT, FK -> branches, NOT NULL)|rooms.branch_id|INTEGER|保留；以 SQLite 相容型別實作|
|room_type (ENUM: vip_suite/table/bar/stage/livestream)|rooms.room_type|TEXT|保留；以 SQLite 相容型別實作|
|capacity (INT, NOT NULL)|rooms.capacity|INTEGER|保留；以 SQLite 相容型別實作|
|billing_unit_min (INT, DEFAULT 15)|rooms.billing_unit_min|INTEGER|保留；以 SQLite 相容型別實作|
|status (ENUM: available/occupied/cleaning/maintenance)|rooms.status|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：name, version。

## 03. membership_tiers — 會員等級定義

來源規則（歷史依據）：權益異動須經管理端核准，不得由前端參數覆寫折扣率。

```mermaid
erDiagram
  membership_tiers {
    integer tier_id PK
    text tier_code
    text tier_name
    integer min_spend_threshold
    text privileges_json
    text status
    integer advance_days
    integer reschedule_limit
  }
  membership_tiers ||--o{ members : "tier_id"
  membership_tiers ||--o{ membership_history : "new_tier_id"
  membership_tiers ||--o{ membership_history : "old_tier_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|tier_id (INT, PK, NOT NULL)|membership_tiers.tier_id|INTEGER|保留；以 SQLite 相容型別實作|
|tier_code (VARCHAR(30), UNIQUE)|membership_tiers.tier_code|TEXT|保留；以 SQLite 相容型別實作|
|tier_name (VARCHAR(60), NOT NULL)|membership_tiers.tier_name|TEXT|保留；以 SQLite 相容型別實作|
|min_spend_threshold (DECIMAL(12,2))|membership_tiers.min_spend_threshold|INTEGER|保留但允許 NULL；未核准舊政策／公司直接支持不適用|
|privileges_json (JSON)|membership_tiers.privileges_json|TEXT|保留；以 SQLite 相容型別實作|
|status (ENUM: active/retired)|membership_tiers.status|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：advance_days, reschedule_limit。

## 04. members — 會員主檔

來源規則（歷史依據）：會員端僅能查閱本人資料；員工端僅於派工授權範圍內檢視必要稱謂與禁忌備註。

```mermaid
erDiagram
  members {
    integer member_id PK
    integer user_id
    integer home_branch_id
    integer tier_id
    integer kyc_blue_badge
    text privacy_consent_at
    text status
    text display_name
    integer leaderboard_opt_in
  }
  members ||--o{ bookings : "member_id"
  membership_tiers ||--o{ members : "tier_id"
  branches ||--o{ members : "home_branch_id"
  users ||--o{ members : "user_id"
  members ||--o{ membership_history : "member_id"
  members ||--o{ orders : "member_id"
  members ||--o{ service_records : "member_id"
  members ||--o{ tips : "member_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|member_id (INT, PK, NOT NULL)|members.member_id|INTEGER|保留；以 SQLite 相容型別實作|
|user_id (INT, FK -> users, UNIQUE, NOT NULL)|members.user_id|INTEGER|保留；以 SQLite 相容型別實作|
|home_branch_id (INT, FK -> branches)|members.home_branch_id|INTEGER|保留；以 SQLite 相容型別實作|
|tier_id (INT, FK -> membership_tiers, NOT NULL)|members.tier_id|INTEGER|保留；以 SQLite 相容型別實作|
|kyc_blue_badge (BOOLEAN, DEFAULT FALSE)|members.kyc_blue_badge|INTEGER|保留；以 SQLite 相容型別實作|
|privacy_consent_at (TIMESTAMP)|members.privacy_consent_at|TEXT|保留；以 SQLite 相容型別實作|
|status (ENUM: active/suspended/closed)|members.status|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：display_name, leaderboard_opt_in。

## 05. membership_history — 會員等級異動史

來源規則（歷史依據）：唯讀追加（Append-only），嚴禁修改或刪除歷史異動紀錄。

```mermaid
erDiagram
  membership_history {
    integer history_id PK
    integer member_id
    integer old_tier_id
    integer new_tier_id
    text change_reason
    text changed_at
  }
  membership_tiers ||--o{ membership_history : "new_tier_id"
  membership_tiers ||--o{ membership_history : "old_tier_id"
  members ||--o{ membership_history : "member_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|history_id (INT, PK, NOT NULL)|membership_history.history_id|INTEGER|保留；以 SQLite 相容型別實作|
|member_id (INT, FK -> members, NOT NULL)|membership_history.member_id|INTEGER|保留；以 SQLite 相容型別實作|
|old_tier_id (INT, FK -> membership_tiers)|membership_history.old_tier_id|INTEGER|保留；以 SQLite 相容型別實作|
|new_tier_id (INT, FK -> membership_tiers, NOT NULL)|membership_history.new_tier_id|INTEGER|保留；以 SQLite 相容型別實作|
|change_reason (VARCHAR(200))|membership_history.change_reason|TEXT|保留；以 SQLite 相容型別實作|
|changed_at (TIMESTAMP, NOT NULL)|membership_history.changed_at|TEXT|保留；以 SQLite 相容型別實作|

## 06. staff — 員工主檔 (15類職務)

來源規則（歷史依據）：職級(1-10)僅作組織架構參考，不直接等同資料庫權限；嚴禁以外貌或人氣作為唯一派單標準。

```mermaid
erDiagram
  staff {
    integer staff_id PK
    integer user_id
    integer branch_id
    text role_category
    integer org_rank_level
    integer biometric_blue_badge
    text service_boundary_note
    text status
    text display_name
    integer current_branch_id
    text availability
    integer demo_hourly_minor
  }
  staff ||--o{ biometric_security_logs : "staff_id"
  staff ||--o{ booking_assignments : "staff_id"
  staff ||--o{ maintenance_tickets : "assignee_id"
  staff ||--o{ service_records : "staff_id"
  staff ||--o{ shifts : "staff_id"
  branches ||--o{ staff : "current_branch_id"
  branches ||--o{ staff : "branch_id"
  users ||--o{ staff : "user_id"
  staff ||--o{ staff_jobs : "staff_id"
  staff ||--o{ staff_skills : "staff_id"
  staff ||--o{ staff_state_transitions : "staff_id"
  staff ||--o{ support_requests : "staff_id"
  staff ||--o{ tips : "staff_id"
  staff ||--o{ vip_escort_gps_logs : "staff_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|staff_id (INT, PK, NOT NULL)|staff.staff_id|INTEGER|保留；以 SQLite 相容型別實作|
|user_id (INT, FK -> users, UNIQUE, NOT NULL)|staff.user_id|INTEGER|保留；以 SQLite 相容型別實作|
|branch_id (INT, FK -> branches, NOT NULL)|staff.branch_id|INTEGER|保留所屬分館；目前分館 current_branch_id|
|role_category (ENUM: 15類職務代碼, NOT NULL)|staff.role_category|TEXT|保留主要職務代碼；多職務改 staff_jobs|
|org_rank_level (INT 1..10, NOT NULL)|staff.org_rank_level|INTEGER|保留；以 SQLite 相容型別實作|
|biometric_blue_badge (BOOLEAN, DEFAULT FALSE)|staff.biometric_blue_badge|INTEGER|保留；以 SQLite 相容型別實作|
|service_boundary_note (TEXT)|staff.service_boundary_note|TEXT|保留；以 SQLite 相容型別實作|
|status (ENUM: active/on_leave/resigned)|staff.status|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：display_name, current_branch_id, availability, demo_hourly_minor。

## 07. skills — 技能字典表

來源規則（歷史依據）：由管理端統一維護技能字典，確保輪值候選人池篩選口徑一致。

```mermaid
erDiagram
  skills {
    integer skill_id PK
    text skill_code
    text category
    integer requires_cert
    text status
  }
  skills ||--o{ staff_skills : "skill_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|skill_id (INT, PK, NOT NULL)|skills.skill_id|INTEGER|保留；以 SQLite 相容型別實作|
|skill_code (VARCHAR(40), UNIQUE)|skills.skill_code|TEXT|保留；以 SQLite 相容型別實作|
|category (VARCHAR(50), NOT NULL)|skills.category|TEXT|保留；以 SQLite 相容型別實作|
|requires_cert (BOOLEAN, DEFAULT FALSE)|skills.requires_cert|INTEGER|保留；以 SQLite 相容型別實作|
|status (ENUM: active/deprecated)|skills.status|TEXT|保留；以 SQLite 相容型別實作|

## 08. staff_skills — 員工技能與證照關聯

來源規則（歷史依據）：證照逾期時系統自動將 verified_status 標為 expired 並排除派工候選池。

```mermaid
erDiagram
  staff_skills {
    integer staff_skill_id PK
    integer staff_id
    integer skill_id
    text cert_number
    text expires_at
    text verified_status
  }
  skills ||--o{ staff_skills : "skill_id"
  staff ||--o{ staff_skills : "staff_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|staff_skill_id (INT, PK, NOT NULL)|staff_skills.staff_skill_id|INTEGER|保留；以 SQLite 相容型別實作|
|staff_id (INT, FK -> staff, NOT NULL)|staff_skills.staff_id|INTEGER|保留；以 SQLite 相容型別實作|
|skill_id (INT, FK -> skills, NOT NULL)|staff_skills.skill_id|INTEGER|保留；以 SQLite 相容型別實作|
|cert_number (VARCHAR(80))|staff_skills.cert_number|TEXT|保留；以 SQLite 相容型別實作|
|expires_at (DATE)|staff_skills.expires_at|TEXT|保留；以 SQLite 相容型別實作|
|verified_status (ENUM: valid/expired/pending)|staff_skills.verified_status|TEXT|保留；以 SQLite 相容型別實作|

## 09. staff_state_transitions — 15類職務量化狀態機

來源規則（歷史依據）：連續工時滿 240 分鐘強制轉入 BREAK_ART35 (30分鐘)，未滿期無法轉回 ASSIGNED。

```mermaid
erDiagram
  staff_state_transitions {
    integer transition_id PK
    integer staff_id
    text from_state
    text to_state
    integer unit_minutes
    text lsa_check_snapshot
    text transitioned_at
    integer service_record_id
  }
  service_records ||--o{ staff_state_transitions : "service_record_id"
  staff ||--o{ staff_state_transitions : "staff_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|transition_id (BIGINT, PK, NOT NULL)|staff_state_transitions.transition_id|INTEGER|保留；以 SQLite 相容型別實作|
|staff_id (INT, FK -> staff, NOT NULL)|staff_state_transitions.staff_id|INTEGER|保留；以 SQLite 相容型別實作|
|from_state (VARCHAR(30))|staff_state_transitions.from_state|TEXT|保留；以 SQLite 相容型別實作|
|to_state (ENUM: IDLE/ASSIGNED/IN_SERVICE/COOLDOWN/BREAK_ART35/OFF_SHIFT)|staff_state_transitions.to_state|TEXT|保留；以 SQLite 相容型別實作|
|unit_minutes (INT: 15/30/45/0)|staff_state_transitions.unit_minutes|INTEGER|保留；以 SQLite 相容型別實作|
|lsa_check_snapshot (JSON, NOT NULL)|staff_state_transitions.lsa_check_snapshot|TEXT|保留；以 SQLite 相容型別實作|
|transitioned_at (TIMESTAMP, NOT NULL)|staff_state_transitions.transitioned_at|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：service_record_id。

## 10. users — 系統登入帳號主檔

來源規則（歷史依據）：登入帳號與員工/會員業務資料分離；生物辨識 3 次失敗即設定 is_locked = TRUE。

```mermaid
erDiagram
  users {
    integer user_id PK
    text username
    text password_hash
    text phone_e164
    text line_user_id
    integer is_locked
    text last_login_at
  }
  users ||--o{ audit_logs : "actor_user_id"
  users ||--o{ biometric_security_logs : "supervisor_user_id"
  users ||--o{ biometric_security_logs : "user_id"
  users ||--o{ demo_sessions : "user_id"
  users ||--o{ idempotency_records : "user_id"
  users ||--o{ maintenance_tickets : "inspector_user_id"
  users ||--o{ maintenance_tickets : "reporter_user_id"
  users ||--o{ members : "user_id"
  users ||--o{ policy_approvals : "approved_by"
  users ||--o{ refund_requests : "approved_by"
  users ||--o{ refund_requests : "requested_by"
  users ||--o{ staff : "user_id"
  users ||--o{ support_requests : "approved_by"
  users ||--o{ user_roles : "user_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|user_id (INT, PK, NOT NULL)|users.user_id|INTEGER|保留；以 SQLite 相容型別實作|
|username (VARCHAR(80), UNIQUE, NOT NULL)|users.username|TEXT|保留；以 SQLite 相容型別實作|
|password_hash (VARCHAR(255), NOT NULL)|users.password_hash|TEXT|保留；以 SQLite 相容型別實作|
|phone_e164 (VARCHAR(20))|users.phone_e164|TEXT|保留；以 SQLite 相容型別實作|
|line_user_id (VARCHAR(64))|users.line_user_id|TEXT|保留；以 SQLite 相容型別實作|
|is_locked (BOOLEAN, DEFAULT FALSE)|users.is_locked|INTEGER|保留；以 SQLite 相容型別實作|
|last_login_at (TIMESTAMP)|users.last_login_at|TEXT|保留；以 SQLite 相容型別實作|

## 11. roles — RBAC 職能角色表

來源規則（歷史依據）：依最小權限原則設計，嚴禁將十級職稱硬編碼於前端或 API 條件判斷。

```mermaid
erDiagram
  roles {
    integer role_id PK
    text role_code
    text role_name
    text description
  }
  roles ||--o{ role_permissions : "role_id"
  roles ||--o{ user_roles : "role_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|role_id (INT, PK, NOT NULL)|roles.role_id|INTEGER|保留；以 SQLite 相容型別實作|
|role_code (VARCHAR(40), UNIQUE, NOT NULL)|roles.role_code|TEXT|保留；以 SQLite 相容型別實作|
|role_name (VARCHAR(80), NOT NULL)|roles.role_name|TEXT|保留；以 SQLite 相容型別實作|
|description (TEXT)|roles.description|TEXT|保留；以 SQLite 相容型別實作|

## 12. permissions — RBAC 功能權限字典

來源規則（歷史依據）：財務操作（建單）與核准（退款/結算）須拆分不同權限，落實職能分工。

```mermaid
erDiagram
  permissions {
    integer perm_id PK
    text resource
    text action
    text scope_policy
  }
  permissions ||--o{ role_permissions : "perm_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|perm_id (INT, PK, NOT NULL)|permissions.perm_id|INTEGER|保留；以 SQLite 相容型別實作|
|resource (VARCHAR(60), NOT NULL)|permissions.resource|TEXT|保留；以 SQLite 相容型別實作|
|action (ENUM: read/create/update/disable/approve)|permissions.action|TEXT|保留；以 SQLite 相容型別實作|
|scope_policy (ENUM: self/branch/region/global)|permissions.scope_policy|TEXT|保留；以 SQLite 相容型別實作|

## 13. user_roles — 帳號角色與分館授權

來源規則（歷史依據）：每次 API 請求皆由 FastAPI Dependency 即時驗證角色與 branch_scope_id。

```mermaid
erDiagram
  user_roles {
    integer user_role_id PK
    integer user_id
    integer role_id
    integer branch_scope_id
  }
  branches ||--o{ user_roles : "branch_scope_id"
  roles ||--o{ user_roles : "role_id"
  users ||--o{ user_roles : "user_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|user_role_id (INT, PK, NOT NULL)|user_roles.user_role_id|INTEGER|保留；以 SQLite 相容型別實作|
|user_id (INT, FK -> users, NOT NULL)|user_roles.user_id|INTEGER|保留；以 SQLite 相容型別實作|
|role_id (INT, FK -> roles, NOT NULL)|user_roles.role_id|INTEGER|保留；以 SQLite 相容型別實作|
|branch_scope_id (INT, FK -> branches, NULL=全區)|user_roles.branch_scope_id|INTEGER|保留；以 SQLite 相容型別實作|

## 14. role_permissions — 角色權限對照表

來源規則（歷史依據）：異動角色權限矩陣須強制寫入 audit_logs 並刷新 JWT 權限快取。

```mermaid
erDiagram
  role_permissions {
    integer role_perm_id PK
    integer role_id
    integer perm_id
  }
  permissions ||--o{ role_permissions : "perm_id"
  roles ||--o{ role_permissions : "role_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|role_perm_id (INT, PK, NOT NULL)|role_permissions.role_perm_id|INTEGER|保留；以 SQLite 相容型別實作|
|role_id (INT, FK -> roles, NOT NULL)|role_permissions.role_id|INTEGER|保留；以 SQLite 相容型別實作|
|perm_id (INT, FK -> permissions, NOT NULL)|role_permissions.perm_id|INTEGER|保留；以 SQLite 相容型別實作|

## 15. biometric_security_logs — 藍勾勾辨識與異常通報

來源規則（歷史依據）：第 3 次失敗同步鎖定帳號並透過非同步佇列呼叫 SMS 與 LINE Messaging API 通知主管。

```mermaid
erDiagram
  biometric_security_logs {
    integer bio_log_id PK
    integer user_id
    integer staff_id
    integer branch_id
    integer consecutive_failures
    text verify_outcome
    text sms_dispatched_at
    text line_dispatched_at
    integer supervisor_user_id
  }
  users ||--o{ biometric_security_logs : "supervisor_user_id"
  branches ||--o{ biometric_security_logs : "branch_id"
  staff ||--o{ biometric_security_logs : "staff_id"
  users ||--o{ biometric_security_logs : "user_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|bio_log_id (BIGINT, PK, NOT NULL)|biometric_security_logs.bio_log_id|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|user_id (INT, FK -> users, NOT NULL)|biometric_security_logs.user_id|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|staff_id (INT, FK -> staff)|biometric_security_logs.staff_id|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|branch_id (INT, FK -> branches, NOT NULL)|biometric_security_logs.branch_id|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|consecutive_failures (INT 0..3, NOT NULL)|biometric_security_logs.consecutive_failures|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|verify_outcome (ENUM: pass/fail/locked_3x)|biometric_security_logs.verify_outcome|TEXT|歷史相容欄位；正式敏感資料功能預設停用|
|sms_dispatched_at / line_dispatched_at (TIMESTAMP)|biometric_security_logs.sms_dispatched_at|TEXT|歷史相容欄位；正式敏感資料功能預設停用|
|sms_dispatched_at / line_dispatched_at (TIMESTAMP)|biometric_security_logs.line_dispatched_at|TEXT|歷史相容欄位；正式敏感資料功能預設停用|
|supervisor_user_id (INT, FK -> users)|biometric_security_logs.supervisor_user_id|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|

## 16. shifts — 排班與勞基法合規表

來源規則（歷史依據）：換班間隔 < 11h（第34條）或夜間未備保護檢核（第49條）時禁止建立班表。

```mermaid
erDiagram
  shifts {
    integer shift_id PK
    integer staff_id
    integer branch_id
    text shift_start
    text shift_end
    integer scheduled_break_min
    real rest_since_last_shift_hr
    integer night_work_compliant
    text status
  }
  branches ||--o{ shifts : "branch_id"
  staff ||--o{ shifts : "staff_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|shift_id (INT, PK, NOT NULL)|shifts.shift_id|INTEGER|保留；以 SQLite 相容型別實作|
|staff_id (INT, FK -> staff, NOT NULL)|shifts.staff_id|INTEGER|保留；以 SQLite 相容型別實作|
|branch_id (INT, FK -> branches, NOT NULL)|shifts.branch_id|INTEGER|保留；以 SQLite 相容型別實作|
|shift_start / shift_end (TIMESTAMP, NOT NULL)|shifts.shift_start|TEXT|保留；以 SQLite 相容型別實作|
|shift_start / shift_end (TIMESTAMP, NOT NULL)|shifts.shift_end|TEXT|保留；以 SQLite 相容型別實作|
|scheduled_break_min (INT, DEFAULT 30)|shifts.scheduled_break_min|INTEGER|保留；以 SQLite 相容型別實作|
|rest_since_last_shift_hr (DECIMAL(4,1))|shifts.rest_since_last_shift_hr|REAL|保留；以 SQLite 相容型別實作|
|night_work_compliant (BOOLEAN, NOT NULL)|shifts.night_work_compliant|INTEGER|保留；以 SQLite 相容型別實作|
|status (ENUM: scheduled/checked_in/completed/cancelled)|shifts.status|TEXT|保留；以 SQLite 相容型別實作|

## 17. bookings — 預約主檔

來源規則（歷史依據）：建立或修改預約時必須於 DB Transaction 內鎖定場地時段並檢查衝突。

```mermaid
erDiagram
  bookings {
    integer booking_id PK
    integer member_id
    integer branch_id
    integer room_id
    text start_at
    text end_at
    text idempotency_key
    text status
    text booking_no
    text booking_kind
    integer policy_id
    integer version
  }
  bookings ||--o{ booking_assignments : "booking_id"
  bookings ||--o{ booking_deposits : "booking_id"
  deposit_policies ||--o{ bookings : "policy_id"
  rooms ||--o{ bookings : "room_id"
  branches ||--o{ bookings : "branch_id"
  members ||--o{ bookings : "member_id"
  bookings ||--o{ service_records : "booking_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|booking_id (INT, PK, NOT NULL)|bookings.booking_id|INTEGER|保留；以 SQLite 相容型別實作|
|member_id (INT, FK -> members, NOT NULL)|bookings.member_id|INTEGER|保留；以 SQLite 相容型別實作|
|branch_id (INT, FK -> branches, NOT NULL)|bookings.branch_id|INTEGER|保留；以 SQLite 相容型別實作|
|room_id (INT, FK -> rooms, NOT NULL)|bookings.room_id|INTEGER|保留；以 SQLite 相容型別實作|
|start_at / end_at (TIMESTAMP, NOT NULL)|bookings.start_at|TEXT|保留；以 SQLite 相容型別實作|
|start_at / end_at (TIMESTAMP, NOT NULL)|bookings.end_at|TEXT|保留；以 SQLite 相容型別實作|
|idempotency_key (VARCHAR(64), UNIQUE, NOT NULL)|bookings.idempotency_key|TEXT|保留；以 SQLite 相容型別實作|
|status (ENUM: pending/confirmed/in_progress/completed/cancelled)|bookings.status|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：booking_no, booking_kind, policy_id, version。

## 18. booking_assignments — 輪值與多人派工表

來源規則（歷史依據）：完成服務後依規則移至輪值隊尾；任何人工插隊調整必須填寫原因並寫入稽核紀錄。

```mermaid
erDiagram
  booking_assignments {
    integer assign_id PK
    integer booking_id
    integer staff_id
    integer rotation_queue_pos
    integer staff_consent
    text override_reason
    text status
    text requested_job
  }
  job_catalog ||--o{ booking_assignments : "requested_job"
  staff ||--o{ booking_assignments : "staff_id"
  bookings ||--o{ booking_assignments : "booking_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|assign_id (INT, PK, NOT NULL)|booking_assignments.assign_id|INTEGER|保留；以 SQLite 相容型別實作|
|booking_id (INT, FK -> bookings, NOT NULL)|booking_assignments.booking_id|INTEGER|保留；以 SQLite 相容型別實作|
|staff_id (INT, FK -> staff, NOT NULL)|booking_assignments.staff_id|INTEGER|保留；以 SQLite 相容型別實作|
|rotation_queue_pos (INT)|booking_assignments.rotation_queue_pos|INTEGER|保留；以 SQLite 相容型別實作|
|staff_consent (BOOLEAN, NOT NULL)|booking_assignments.staff_consent|INTEGER|保留；以 SQLite 相容型別實作|
|override_reason (VARCHAR(200))|booking_assignments.override_reason|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：status, requested_job。

## 19. service_records — 計節與實際服務紀錄

來源規則（歷史依據）：服務結束時立即觸發計費結算至 order_items，並更新員工累計連續工時。

```mermaid
erDiagram
  service_records {
    integer record_id PK
    integer booking_id
    integer staff_id
    integer member_id
    integer unit_duration_min
    text actual_start
    text actual_end
    integer billed_units
    text status
  }
  service_records ||--o{ order_items : "service_record_id"
  members ||--o{ service_records : "member_id"
  staff ||--o{ service_records : "staff_id"
  bookings ||--o{ service_records : "booking_id"
  service_records ||--o{ staff_state_transitions : "service_record_id"
  service_records ||--o{ vip_escort_gps_logs : "record_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|record_id (INT, PK, NOT NULL)|service_records.record_id|INTEGER|保留；以 SQLite 相容型別實作|
|booking_id (INT, FK -> bookings, NOT NULL)|service_records.booking_id|INTEGER|保留；以 SQLite 相容型別實作|
|staff_id (INT, FK -> staff, NOT NULL)|service_records.staff_id|INTEGER|保留；以 SQLite 相容型別實作|
|member_id (INT, FK -> members, NOT NULL)|service_records.member_id|INTEGER|保留；以 SQLite 相容型別實作|
|unit_duration_min (INT: 15/30/45)|service_records.unit_duration_min|INTEGER|保留；以 SQLite 相容型別實作|
|actual_start / actual_end (TIMESTAMP)|service_records.actual_start|TEXT|保留；以 SQLite 相容型別實作|
|actual_start / actual_end (TIMESTAMP)|service_records.actual_end|TEXT|保留；以 SQLite 相容型別實作|
|billed_units (INT, NOT NULL)|service_records.billed_units|INTEGER|保留；以 SQLite 相容型別實作|
|status (ENUM: active/paused/finished/disputed)|service_records.status|TEXT|保留；以 SQLite 相容型別實作|

## 20. vip_escort_gps_logs — VIP 出場 GPS 遙測紀錄

來源規則（歷史依據）：依最小隱私原則僅於特殊出場任務期間啟用；逾 15 分鐘斷訊自動派發主管與安保緊急警報。

```mermaid
erDiagram
  vip_escort_gps_logs {
    integer gps_log_id PK
    integer record_id
    integer staff_id
    real latitude
    real longitude
    integer ping_interval_sec
    integer silence_elapsed_min
    integer alert_triggered_15m
    text recorded_at
  }
  staff ||--o{ vip_escort_gps_logs : "staff_id"
  service_records ||--o{ vip_escort_gps_logs : "record_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|gps_log_id (BIGINT, PK, NOT NULL)|vip_escort_gps_logs.gps_log_id|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|record_id (INT, FK -> service_records, NOT NULL)|vip_escort_gps_logs.record_id|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|staff_id (INT, FK -> staff, NOT NULL)|vip_escort_gps_logs.staff_id|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|latitude / longitude (DECIMAL(9,6))|vip_escort_gps_logs.latitude|REAL|歷史相容欄位；正式敏感資料功能預設停用|
|latitude / longitude (DECIMAL(9,6))|vip_escort_gps_logs.longitude|REAL|歷史相容欄位；正式敏感資料功能預設停用|
|ping_interval_sec (INT, DEFAULT 180)|vip_escort_gps_logs.ping_interval_sec|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|silence_elapsed_min (INT, DEFAULT 0)|vip_escort_gps_logs.silence_elapsed_min|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|alert_triggered_15m (BOOLEAN, DEFAULT FALSE)|vip_escort_gps_logs.alert_triggered_15m|INTEGER|歷史相容欄位；正式敏感資料功能預設停用|
|recorded_at (TIMESTAMP, NOT NULL)|vip_escort_gps_logs.recorded_at|TEXT|歷史相容欄位；正式敏感資料功能預設停用|

## 21. orders — 訂單主檔

來源規則（歷史依據）：金額僅能由後端依據核定目錄與計節紀錄計算，嚴禁信任前端傳入金額。

```mermaid
erDiagram
  orders {
    integer order_id PK
    text order_no
    integer member_id
    integer branch_id
    text channel_type
    integer gross_amount
    text idempotency_key
    text status
  }
  orders ||--o{ order_items : "order_id"
  branches ||--o{ orders : "branch_id"
  members ||--o{ orders : "member_id"
  orders ||--o{ payments : "order_id"
  orders ||--o{ revenue_settlement_splits : "order_id"
  orders ||--o{ tips : "order_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|order_id (INT, PK, NOT NULL)|orders.order_id|INTEGER|保留；以 SQLite 相容型別實作|
|order_no (VARCHAR(40), UNIQUE, NOT NULL)|orders.order_no|TEXT|保留；以 SQLite 相容型別實作|
|member_id (INT, FK -> members, NOT NULL)|orders.member_id|INTEGER|保留；以 SQLite 相容型別實作|
|branch_id (INT, FK -> branches, NOT NULL)|orders.branch_id|INTEGER|保留；以 SQLite 相容型別實作|
|channel_type (ENUM: physical_club/livestream_tip/ticket/commerce)|orders.channel_type|TEXT|保留；以 SQLite 相容型別實作|
|gross_amount (DECIMAL(12,2), NOT NULL)|orders.gross_amount|INTEGER|同名欄位改用整數最小貨幣單位（分），不使用浮點；舊資料遷移需乘100後核對|
|idempotency_key (VARCHAR(64), UNIQUE)|orders.idempotency_key|TEXT|保留；以 SQLite 相容型別實作|
|status (ENUM: unpaid/paid/partial_refund/refunded)|orders.status|TEXT|保留；以 SQLite 相容型別實作|

## 22. order_items — 訂單明細表

來源規則（歷史依據）：小費不得混入一般商品服務明細，須由 tips 表獨立列帳。

```mermaid
erDiagram
  order_items {
    integer item_id PK
    integer order_id
    integer service_record_id
    text item_category
    integer quantity
    integer unit_price
    integer subtotal
  }
  service_records ||--o{ order_items : "service_record_id"
  orders ||--o{ order_items : "order_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|item_id (INT, PK, NOT NULL)|order_items.item_id|INTEGER|保留；以 SQLite 相容型別實作|
|order_id (INT, FK -> orders, NOT NULL)|order_items.order_id|INTEGER|保留；以 SQLite 相容型別實作|
|service_record_id (INT, FK -> service_records, NULL)|order_items.service_record_id|INTEGER|保留；以 SQLite 相容型別實作|
|item_category (VARCHAR(40), NOT NULL)|order_items.item_category|TEXT|保留；以 SQLite 相容型別實作|
|quantity (INT, NOT NULL)|order_items.quantity|INTEGER|保留；以 SQLite 相容型別實作|
|unit_price / subtotal (DECIMAL(12,2), NOT NULL)|order_items.unit_price|INTEGER|同名欄位改用整數最小貨幣單位（分），不使用浮點；舊資料遷移需乘100後核對|
|unit_price / subtotal (DECIMAL(12,2), NOT NULL)|order_items.subtotal|INTEGER|同名欄位改用整數最小貨幣單位（分），不使用浮點；舊資料遷移需乘100後核對|

## 23. payments — 付款與反向退款表

來源規則（歷史依據）：退款或爭議退刷一律新增負向交易紀錄並關聯 parent_payment_id，絕不刪除原付款紀錄。

```mermaid
erDiagram
  payments {
    integer payment_id PK
    integer order_id
    integer parent_payment_id
    text gateway_tx_id
    text tx_type
    integer amount
    integer gateway_fee
    text status
    text method
    text currency
    integer is_simulated
    text created_at
    text idempotency_key
  }
  payments ||--o{ booking_deposits : "reversed_payment_id"
  payments ||--o{ booking_deposits : "payment_id"
  payments ||--o{ ledger_entries : "payment_id"
  payments ||--o{ payments : "parent_payment_id"
  orders ||--o{ payments : "order_id"
  payments ||--o{ refund_requests : "reverse_payment_id"
  payments ||--o{ refund_requests : "payment_id"
  payments ||--o{ revenue_settlement_splits : "payment_id"
  payments ||--o{ tips : "payment_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|payment_id (INT, PK, NOT NULL)|payments.payment_id|INTEGER|保留；以 SQLite 相容型別實作|
|order_id (INT, FK -> orders, NOT NULL)|payments.order_id|INTEGER|保留；以 SQLite 相容型別實作|
|parent_payment_id (INT, FK -> payments, NULL)|payments.parent_payment_id|INTEGER|保留；以 SQLite 相容型別實作|
|gateway_tx_id (VARCHAR(80), UNIQUE, NOT NULL)|payments.gateway_tx_id|TEXT|保留；以 SQLite 相容型別實作|
|tx_type (ENUM: charge/refund/chargeback_reversal)|payments.tx_type|TEXT|保留；以 SQLite 相容型別實作|
|amount (DECIMAL(12,2), NOT NULL)|payments.amount|INTEGER|同名欄位改用整數最小貨幣單位（分），不使用浮點；舊資料遷移需乘100後核對|
|gateway_fee (DECIMAL(10,2), NOT NULL)|payments.gateway_fee|INTEGER|同名欄位改用整數最小貨幣單位（分），不使用浮點；舊資料遷移需乘100後核對|
|status (ENUM: pending/succeeded/failed)|payments.status|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：method, currency, is_simulated, created_at, idempotency_key。

## 24. tips — 自願小費獨立帳務表

來源規則（歷史依據）：禁止將個人自願小費併入公司營業收入或股東分紅，亦不得使用未經核准之固定扣成比例。

```mermaid
erDiagram
  tips {
    integer tip_id PK
    integer member_id
    integer staff_id
    integer payment_id
    integer gross_tip
    integer gateway_fee
    text settlement_status
    integer order_id
    text recipient_kind
    text receipt_mode
    integer company_minor
    integer employee_minor
    integer policy_id
  }
  tip_policies ||--o{ tips : "policy_id"
  orders ||--o{ tips : "order_id"
  payments ||--o{ tips : "payment_id"
  staff ||--o{ tips : "staff_id"
  members ||--o{ tips : "member_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|tip_id (INT, PK, NOT NULL)|tips.tip_id|INTEGER|保留；以 SQLite 相容型別實作|
|member_id (INT, FK -> members, NOT NULL)|tips.member_id|INTEGER|保留；以 SQLite 相容型別實作|
|staff_id (INT, FK -> staff, NOT NULL)|tips.staff_id|INTEGER|保留但允許 NULL；未核准舊政策／公司直接支持不適用|
|payment_id (INT, FK -> payments, NOT NULL)|tips.payment_id|INTEGER|保留；以 SQLite 相容型別實作|
|gross_tip (DECIMAL(10,2), NOT NULL)|tips.gross_tip|INTEGER|同名欄位改用整數最小貨幣單位（分），不使用浮點；舊資料遷移需乘100後核對|
|gateway_fee (DECIMAL(10,2), NOT NULL)|tips.gateway_fee|INTEGER|同名欄位改用整數最小貨幣單位（分），不使用浮點；舊資料遷移需乘100後核對|
|settlement_status (ENUM: pending/settled)|tips.settlement_status|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：order_id, recipient_kind, receipt_mode, company_minor, employee_minor, policy_id。

## 25. revenue_settlement_splits — 四方拆帳、70/30分潤與5%準備金

來源規則（歷史依據）：每筆淨額強制先扣 5% 進入準備金託管週期（預設 T+45），無爭議後方可批次解凍分潤。

```mermaid
erDiagram
  revenue_settlement_splits {
    integer split_id PK
    integer order_id
    integer payment_id
    text split_model
    integer reserve_5pct_amount
    text reserve_release_at
    text allocation_json
    text dispute_status
    integer branch_id
  }
  branches ||--o{ revenue_settlement_splits : "branch_id"
  payments ||--o{ revenue_settlement_splits : "payment_id"
  orders ||--o{ revenue_settlement_splits : "order_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|split_id (BIGINT, PK, NOT NULL)|revenue_settlement_splits.split_id|INTEGER|保留；以 SQLite 相容型別實作|
|order_id (INT, FK -> orders, NOT NULL)|revenue_settlement_splits.order_id|INTEGER|保留；以 SQLite 相容型別實作|
|payment_id (INT, FK -> payments, NOT NULL)|revenue_settlement_splits.payment_id|INTEGER|保留；以 SQLite 相容型別實作|
|split_model (ENUM: physical_4way/live_70_30_hybrid)|revenue_settlement_splits.split_model|TEXT|保留；以 SQLite 相容型別實作|
|reserve_5pct_amount (DECIMAL(12,2), NOT NULL)|revenue_settlement_splits.reserve_5pct_amount|INTEGER|保留但允許 NULL；未核准舊政策／公司直接支持不適用|
|reserve_release_at (DATE, NOT NULL)|revenue_settlement_splits.reserve_release_at|TEXT|保留但允許 NULL；未核准舊政策／公司直接支持不適用|
|allocation_json (JSON, NOT NULL)|revenue_settlement_splits.allocation_json|TEXT|保留；以 SQLite 相容型別實作|
|dispute_status (ENUM: holding/disputed/released)|revenue_settlement_splits.dispute_status|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：branch_id。

## 26. audit_logs — 全系統不可變稽核軌跡

來源規則（歷史依據）：僅支援寫入（INSERT），禁止 UPDATE 與 DELETE；定期備份並執行還原驗證。

```mermaid
erDiagram
  audit_logs {
    integer audit_id PK
    integer actor_user_id
    integer branch_id
    text action_code
    text target_table
    text target_pk
    text diff_payload_json
    text ip_address
    text device_fingerprint
    text created_at
    text request_id
  }
  branches ||--o{ audit_logs : "branch_id"
  users ||--o{ audit_logs : "actor_user_id"
```

|V1.5 原始欄位|V3.2 欄位|型別|處置|
|---|---|---|---|
|audit_id (BIGINT, PK, NOT NULL)|audit_logs.audit_id|INTEGER|保留；以 SQLite 相容型別實作|
|actor_user_id (INT, FK -> users, NOT NULL)|audit_logs.actor_user_id|INTEGER|保留；以 SQLite 相容型別實作|
|branch_id (INT, FK -> branches)|audit_logs.branch_id|INTEGER|保留；以 SQLite 相容型別實作|
|action_code (VARCHAR(80), NOT NULL)|audit_logs.action_code|TEXT|保留；以 SQLite 相容型別實作|
|target_table / target_pk (VARCHAR(60))|audit_logs.target_table|TEXT|保留；以 SQLite 相容型別實作|
|target_table / target_pk (VARCHAR(60))|audit_logs.target_pk|TEXT|保留；以 SQLite 相容型別實作|
|diff_payload_json (JSON)|audit_logs.diff_payload_json|TEXT|保留；以 SQLite 相容型別實作|
|ip_address / device_fingerprint (VARCHAR(80))|audit_logs.ip_address|TEXT|保留；以 SQLite 相容型別實作|
|ip_address / device_fingerprint (VARCHAR(80))|audit_logs.device_fingerprint|TEXT|保留；以 SQLite 相容型別實作|
|created_at (TIMESTAMP, NOT NULL)|audit_logs.created_at|TEXT|保留；以 SQLite 相容型別實作|

新增欄位：request_id。

## 17 擴充實體

### assets
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|branch_id|INTEGER||
|room_id|INTEGER||
|asset_code|TEXT||
|name|TEXT||
|model|TEXT||
|status|TEXT||
|version|INTEGER||

FK：room_id→rooms.room_id, branch_id→branches.branch_id

### booking_deposits
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|booking_id|INTEGER||
|payment_id|INTEGER||
|policy_id|INTEGER||
|amount_minor|INTEGER||
|status|TEXT||
|reversed_payment_id|INTEGER||

FK：reversed_payment_id→payments.payment_id, policy_id→deposit_policies.id, payment_id→payments.payment_id, booking_id→bookings.booking_id

### budget_categories
|欄位|型別|主鍵|
|---|---|---|
|code|TEXT|PK|
|name|TEXT||
|bps|INTEGER||

FK：

### demo_sessions
|欄位|型別|主鍵|
|---|---|---|
|token_hash|TEXT|PK|
|user_id|INTEGER||
|expires_at|TEXT||

FK：user_id→users.user_id

### deposit_policies
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|kind|TEXT||
|version|TEXT||
|amount_minor|INTEGER||
|advance_days|INTEGER||
|cancel_cutoff_hours|INTEGER||
|active|INTEGER||

FK：

### expense_records
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|branch_id|INTEGER||
|category|TEXT||
|amount_minor|INTEGER||
|evidence_ref|TEXT||
|status|TEXT||
|created_at|TEXT||

FK：category→budget_categories.code, branch_id→branches.branch_id

### idempotency_records
|欄位|型別|主鍵|
|---|---|---|
|user_id|INTEGER|PK|
|key|TEXT|PK|
|body_hash|TEXT||
|response_json|TEXT||

FK：user_id→users.user_id

### job_catalog
|欄位|型別|主鍵|
|---|---|---|
|code|TEXT|PK|
|source_name|TEXT||
|display_name|TEXT||
|duty|TEXT||

FK：

### ledger_entries
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|payment_id|INTEGER||
|account|TEXT||
|amount_minor|INTEGER||
|branch_id|INTEGER||
|created_at|TEXT||

FK：branch_id→branches.branch_id, payment_id→payments.payment_id

### maintenance_tickets
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|asset_id|INTEGER||
|reporter_user_id|INTEGER||
|assignee_id|INTEGER||
|inspector_user_id|INTEGER||
|issue|TEXT||
|resolution|TEXT||
|status|TEXT||
|created_at|TEXT||

FK：inspector_user_id→users.user_id, assignee_id→staff.staff_id, reporter_user_id→users.user_id, asset_id→assets.id

### outbox_events
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|branch_id|INTEGER||
|event_type|TEXT||
|entity_id|INTEGER||
|created_at|TEXT||

FK：branch_id→branches.branch_id

### policy_approvals
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|policy_type|TEXT||
|policy_version|TEXT||
|approved_by|INTEGER||
|status|TEXT||
|created_at|TEXT||

FK：approved_by→users.user_id

### refund_requests
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|payment_id|INTEGER||
|requested_by|INTEGER||
|approved_by|INTEGER||
|reason|TEXT||
|status|TEXT||
|reverse_payment_id|INTEGER||

FK：reverse_payment_id→payments.payment_id, approved_by→users.user_id, requested_by→users.user_id, payment_id→payments.payment_id

### risk_cases
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|branch_id|INTEGER||
|category|TEXT||
|severity|TEXT||
|description|TEXT||
|status|TEXT||
|source_ref|TEXT||
|created_at|TEXT||

FK：branch_id→branches.branch_id

### staff_jobs
|欄位|型別|主鍵|
|---|---|---|
|staff_id|INTEGER|PK|
|job_code|TEXT|PK|
|qualified|INTEGER||

FK：job_code→job_catalog.code, staff_id→staff.staff_id

### support_requests
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|staff_id|INTEGER||
|from_branch|INTEGER||
|to_branch|INTEGER||
|start_at|TEXT||
|end_at|TEXT||
|reason|TEXT||
|status|TEXT||
|consent|INTEGER||
|approved_by|INTEGER||

FK：approved_by→users.user_id, to_branch→branches.branch_id, from_branch→branches.branch_id, staff_id→staff.staff_id

### tip_policies
|欄位|型別|主鍵|
|---|---|---|
|id|INTEGER|PK|
|version|TEXT||
|employee_bps|INTEGER||
|active|INTEGER||
|approved|INTEGER||

FK：
