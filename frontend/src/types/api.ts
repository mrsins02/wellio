// Shared API envelope + domain types mirroring the backend contract.

export interface DataResponse<T> {
  success: true;
  data: T;
}

export interface MessageResponse {
  success: true;
  message: string;
}

export interface ErrorDetail {
  code: string;
  message: string;
  details: Record<string, unknown>;
}

export interface ErrorResponse {
  success: false;
  error: ErrorDetail;
}

// ---- Enums (mirror app/core/constants.py) ----
export type Language = 'en' | 'fa';
export type UnitSystem = 'metric' | 'imperial';
export type BiologicalSex = 'male' | 'female' | 'intersex' | 'unknown';
export type ActivityLevel = 'sedentary' | 'light' | 'moderate' | 'active' | 'very_active' | 'unknown';
export type SmokingStatus = 'never' | 'former' | 'current' | 'unknown';
export type AlcoholUse = 'none' | 'occasional' | 'regular' | 'unknown';
export type ReminderType =
  | 'medication'
  | 'lab'
  | 'doctor_visit'
  | 'exercise'
  | 'sleep'
  | 'water'
  | 'vaccination'
  | 'custom';
export type ScheduleType =
  | 'one_time'
  | 'hourly'
  | 'daily'
  | 'weekly'
  | 'monthly'
  | 'yearly'
  | 'custom_interval';
export type Priority = 'low' | 'medium' | 'high' | 'urgent';
export type CalendarEventType = 'reminder' | 'appointment' | 'doctor_visit' | 'lab' | 'custom';
export type NotificationType =
  | 'reminder'
  | 'lab_follow_up'
  | 'medication'
  | 'doctor_visit'
  | 'ai_recommendation'
  | 'system';
export type MessageRole = 'user' | 'assistant' | 'system' | 'tool';

// ---- Auth ----
export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface RegisterRequest {
  full_name: string;
  username: string;
  password: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

// ---- User ----
export interface UserPublic {
  id: string;
  full_name: string;
  username: string;
  language: Language;
  country_code: string | null;
  is_active: boolean;
  is_admin: boolean;
  last_login_at: string | null;
  created_at: string;
}

export interface UserUpdate {
  full_name?: string | null;
  language?: Language | null;
  country_code?: string | null;
}

export interface UserSettingsPublic {
  timezone: string;
  units: UnitSystem;
  dark_mode: boolean;
  notification_settings: Record<string, unknown>;
  ai_preferences: Record<string, unknown>;
}

export interface UserSettingsUpdate {
  timezone?: string | null;
  units?: UnitSystem | null;
  dark_mode?: boolean | null;
  notification_settings?: Record<string, unknown> | null;
  ai_preferences?: Record<string, unknown> | null;
}

// ---- Health Passport ----
export interface AllergyPublic {
  id: string;
  allergy_type: string | null;
  allergen: string;
  severity: string | null;
  reaction: string | null;
  notes: string | null;
}

export interface ConditionPublic {
  id: string;
  disease_name: string;
  diagnosed_at: string | null;
  status: string | null;
  notes: string | null;
}

export interface MedicationPublic {
  id: string;
  medication_name: string;
  dose: string | null;
  unit: string | null;
  frequency: string | null;
  duration: string | null;
  prescribed_by: string | null;
  started_at: string | null;
  ended_at: string | null;
  active: boolean;
}

export interface GoalPublic {
  id: string;
  title: string;
  description: string | null;
  target_date: string | null;
  status: string;
}

export interface HealthPassportPublic {
  id: string;
  age: number | null;
  biological_sex: BiologicalSex;
  gender_identity: string | null;
  height_cm: number | null;
  weight_kg: number | null;
  bmi: number | null;
  occupation: string | null;
  work_type: string | null;
  activity_level: ActivityLevel;
  sleep_hours: number | null;
  smoking: SmokingStatus;
  alcohol: AlcoholUse;
  stress_level: number | null;
  diet: string | null;
  health_score: number | null;
  ai_summary: string | null;
  completed: boolean;
  updated_at: string;
  allergies: AllergyPublic[];
  conditions: ConditionPublic[];
  medications: MedicationPublic[];
  goals: GoalPublic[];
}

export interface HealthPassportUpdate {
  age?: number | null;
  biological_sex?: BiologicalSex | null;
  gender_identity?: string | null;
  height_cm?: number | null;
  weight_kg?: number | null;
  occupation?: string | null;
  work_type?: string | null;
  activity_level?: ActivityLevel | null;
  sleep_hours?: number | null;
  smoking?: SmokingStatus | null;
  alcohol?: AlcoholUse | null;
  stress_level?: number | null;
  diet?: string | null;
}

// ---- Reminders / Calendar ----
export interface ReminderCreate {
  title: string;
  description?: string | null;
  reminder_type?: ReminderType;
  schedule_type: ScheduleType;
  interval_seconds?: number | null;
  timezone?: string;
  start_at: string;
  end_at?: string | null;
  priority?: Priority;
  reason?: string | null;
  medical_context?: string | null;
}

export interface ReminderUpdate {
  title?: string | null;
  description?: string | null;
  reminder_type?: ReminderType | null;
  priority?: Priority | null;
  reason?: string | null;
  medical_context?: string | null;
  active?: boolean | null;
  end_at?: string | null;
}

export interface ReminderPublic {
  id: string;
  title: string;
  description: string | null;
  reminder_type: ReminderType;
  schedule_type: ScheduleType;
  interval_seconds: number | null;
  timezone: string;
  start_at: string;
  end_at: string | null;
  priority: Priority;
  reason: string | null;
  medical_context: string | null;
  active: boolean;
  created_at: string;
}

export interface OccurrencePublic {
  scheduled_for: string;
  executed_at: string | null;
  completed: boolean;
}

export interface CalendarEventCreate {
  title: string;
  event_type?: CalendarEventType;
  starts_at: string;
  ends_at?: string | null;
}

export interface CalendarEventPublic {
  id: string;
  reminder_id: string | null;
  title: string;
  event_type: CalendarEventType;
  starts_at: string;
  ends_at: string | null;
}

export interface CalendarItemPublic {
  source: string;
  title: string;
  event_type: string;
  starts_at: string;
  ends_at: string | null;
  reference_id: string;
}

// ---- Notifications ----
export interface NotificationPublic {
  id: string;
  title: string;
  body: string | null;
  type: NotificationType;
  read: boolean;
  read_at: string | null;
  created_at: string;
}

export interface UnreadCount {
  unread: number;
}

// ---- Chat (documented contract; may not be implemented yet) ----
export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  created_at: string;
}

export interface Conversation {
  id: string;
  title: string | null;
  created_at: string;
  updated_at?: string;
  messages?: ChatMessage[];
}

// ---- Uploads ----
export interface UploadItem {
  id: string;
  filename: string;
  content_type?: string | null;
  size?: number | null;
  status?: string | null;
  ocr_status?: string | null;
  analysis_status?: string | null;
  created_at: string;
  url?: string | null;
}

// ---- Labs / Imaging / Symptoms ----
export interface LabResult {
  id: string;
  marker: string;
  value: number | string;
  unit?: string | null;
  reference_range?: string | null;
  status?: string | null;
  taken_at?: string | null;
  created_at: string;
}

export interface LabTimelinePoint {
  taken_at: string;
  value: number;
  unit?: string | null;
  status?: string | null;
}

export interface ImagingResult {
  id: string;
  modality?: string | null;
  body_part?: string | null;
  summary?: string | null;
  status?: string | null;
  created_at: string;
}

export interface SymptomEntry {
  id: string;
  name: string;
  severity?: number | null;
  notes?: string | null;
  occurred_at?: string | null;
  created_at: string;
}

export interface SymptomCreate {
  name: string;
  severity?: number | null;
  notes?: string | null;
  occurred_at?: string | null;
}

// ---- Dashboard ----
export interface DashboardInsight {
  id?: string;
  title: string;
  body?: string | null;
  severity?: string | null;
}

export interface RiskAlert {
  id?: string;
  title: string;
  description?: string | null;
  level?: string | null;
}

export interface DashboardSummary {
  health_score: number | null;
  upcoming_reminders: ReminderPublic[];
  recent_uploads: UploadItem[];
  insights: DashboardInsight[];
  risk_alerts: RiskAlert[];
}

export interface TimelineEvent {
  id: string;
  type: string;
  title: string;
  description?: string | null;
  occurred_at: string;
}

export interface ChartSeriesPoint {
  x: string;
  y: number;
}

export interface ChartData {
  marker: string;
  unit?: string | null;
  points: ChartSeriesPoint[];
}

// ---- Doctor ----
export interface DoctorReport {
  id?: string;
  generated_at?: string;
  summary: string;
  sections?: { title: string; content: string }[];
}

export interface DoctorHistoryItem {
  id: string;
  generated_at: string;
  summary?: string | null;
}

// ---- Appointments ----
export interface Specialty {
  id?: string;
  name: string;
  slug?: string;
}

export interface Physician {
  id: string;
  name: string;
  specialty?: string | null;
  clinic?: string | null;
  city?: string | null;
  rating?: number | null;
  profile_url?: string | null;
}
